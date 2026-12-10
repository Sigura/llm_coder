'use strict';

class TtlCache {
  constructor({ maxSize, ttlMs, now = Date.now } = {}) {
    if (!Number.isInteger(maxSize) || maxSize < 1) {
      throw new RangeError('maxSize must be an integer >= 1');
    }
    if (typeof ttlMs !== 'number' || !(ttlMs > 0)) {
      throw new RangeError('ttlMs must be a number > 0');
    }
    this._maxSize = maxSize;
    this._ttlMs = ttlMs;
    this._now = now;
    this._map = new Map();
  }

  _expired(entry, t) {
    return t - entry.time >= this._ttlMs;
  }

  _live(key) {
    const entry = this._map.get(key);
    if (entry === undefined) return undefined;
    if (this._expired(entry, this._now())) {
      this._map.delete(key);
      return undefined;
    }
    return entry;
  }

  get(key) {
    const entry = this._live(key);
    if (entry === undefined) return undefined;
    this._map.delete(key);
    this._map.set(key, entry);
    return entry.value;
  }

  set(key, value) {
    const t = this._now();
    this._map.delete(key);
    this._map.set(key, { value, time: t });
    if (this._map.size > this._maxSize) {
      for (const [k, e] of this._map) {
        if (this._expired(e, t)) this._map.delete(k);
      }
      while (this._map.size > this._maxSize) {
        this._map.delete(this._map.keys().next().value);
      }
    }
    return this;
  }

  has(key) {
    return this._live(key) !== undefined;
  }

  delete(key) {
    if (this._live(key) === undefined) return false;
    this._map.delete(key);
    return true;
  }

  get size() {
    const t = this._now();
    for (const [k, e] of this._map) {
      if (this._expired(e, t)) this._map.delete(k);
    }
    return this._map.size;
  }
}

function memoizeAsync(fn, { cache } = {}) {
  const pending = new Map();
  return function load(key) {
    if (cache.has(key)) return Promise.resolve(cache.get(key));
    const existing = pending.get(key);
    if (existing) return existing;
    const p = new Promise((resolve) => resolve(fn(key))).then(
      (value) => {
        pending.delete(key);
        cache.set(key, value);
        return value;
      },
      (err) => {
        pending.delete(key);
        throw err;
      },
    );
    pending.set(key, p);
    return p;
  };
}

class BatchLoader {
  constructor(batchFn, { cache, maxBatch = Infinity } = {}) {
    this._batchFn = batchFn;
    this._cache = cache;
    this._maxBatch = maxBatch;
    this._queue = [];
    this._pending = new Map();
  }

  load(key) {
    if (this._cache.has(key)) return Promise.resolve(this._cache.get(key));
    const existing = this._pending.get(key);
    if (existing) return existing.promise;
    let resolve;
    let reject;
    const promise = new Promise((res, rej) => {
      resolve = res;
      reject = rej;
    });
    this._pending.set(key, { promise, resolve, reject });
    if (this._queue.length === 0) process.nextTick(() => this._dispatch());
    this._queue.push(key);
    return promise;
  }

  _dispatch() {
    const keys = this._queue;
    this._queue = [];
    for (let i = 0; i < keys.length; i += this._maxBatch) {
      this._sendChunk(keys.slice(i, i + this._maxBatch));
    }
  }

  _settle(key, ok, value) {
    const entry = this._pending.get(key);
    this._pending.delete(key);
    if (ok) entry.resolve(value);
    else entry.reject(value);
  }

  _sendChunk(chunk) {
    let result;
    try {
      result = Promise.resolve(this._batchFn(chunk));
    } catch (err) {
      result = Promise.reject(err);
    }
    result.then(
      (values) => {
        if (!Array.isArray(values) || values.length !== chunk.length) {
          const err = new Error(
            `batchFn returned ${Array.isArray(values) ? values.length : 'a non-array'} results for ${chunk.length} keys`,
          );
          for (const key of chunk) this._settle(key, false, err);
          return;
        }
        chunk.forEach((key, i) => {
          const v = values[i];
          if (v instanceof Error) {
            this._settle(key, false, v);
          } else {
            this._cache.set(key, v);
            this._settle(key, true, v);
          }
        });
      },
      (err) => {
        for (const key of chunk) this._settle(key, false, err);
      },
    );
  }
}

module.exports = { TtlCache, memoizeAsync, BatchLoader };
