class TtlCache {
  constructor({ maxSize, ttlMs, now = Date.now } = {}) {
    if (!Number.isInteger(maxSize) || maxSize < 1) throw new RangeError("maxSize must be an integer >= 1");
    if (typeof ttlMs !== "number" || !(ttlMs > 0)) throw new RangeError("ttlMs must be > 0");
    this.maxSize = maxSize;
    this.ttlMs = ttlMs;
    this.now = now;
    this.map = new Map();
  }

  live(key) {
    const e = this.map.get(key);
    if (!e) return null;
    if (this.now() - e.t >= this.ttlMs) {
      this.map.delete(key);
      return null;
    }
    return e;
  }

  get(key) {
    const e = this.live(key);
    if (!e) return undefined;
    this.map.delete(key);
    this.map.set(key, e);
    return e.v;
  }

  set(key, value) {
    this.map.delete(key);
    this.map.set(key, { v: value, t: this.now() });
    if (this.map.size > this.maxSize) {
      for (const k of [...this.map.keys()]) this.live(k);
      while (this.map.size > this.maxSize) this.map.delete(this.map.keys().next().value);
    }
    return this;
  }

  has(key) {
    return this.live(key) !== null;
  }

  delete(key) {
    return this.live(key) !== null && this.map.delete(key);
  }

  get size() {
    for (const k of [...this.map.keys()]) this.live(k);
    return this.map.size;
  }
}

function memoizeAsync(fn, { cache }) {
  const pending = new Map();
  return function load(key) {
    if (cache.has(key)) return Promise.resolve(cache.get(key));
    if (pending.has(key)) return pending.get(key);
    const p = (async () => fn(key))().then(
      (v) => { pending.delete(key); cache.set(key, v); return v; },
      (e) => { pending.delete(key); throw e; },
    );
    pending.set(key, p);
    return p;
  };
}

class BatchLoader {
  constructor(batchFn, { cache, maxBatch = Infinity }) {
    this.batchFn = batchFn;
    this.maxBatch = maxBatch;
    this.queue = [];
    this.waiters = new Map();
    this.load = memoizeAsync((key) => this.enqueue(key), { cache });
  }

  enqueue(key) {
    return new Promise((resolve, reject) => {
      if (this.queue.length === 0) process.nextTick(() => this.dispatch());
      this.queue.push(key);
      this.waiters.set(key, { resolve, reject });
    });
  }

  dispatch() {
    const keys = this.queue;
    this.queue = [];
    for (let i = 0; i < keys.length; i += this.maxBatch) this.send(keys.slice(i, i + this.maxBatch));
  }

  async send(chunk) {
    const ws = chunk.map((k) => this.waiters.get(k));
    chunk.forEach((k) => this.waiters.delete(k));
    let results;
    try {
      results = await this.batchFn(chunk);
      if (!Array.isArray(results) || results.length !== chunk.length) throw new Error("batchFn returned a wrong number of results");
    } catch (e) {
      ws.forEach((w) => w.reject(e));
      return;
    }
    chunk.forEach((k, i) => (results[i] instanceof Error ? ws[i].reject(results[i]) : ws[i].resolve(results[i])));
  }
}

module.exports = { TtlCache, memoizeAsync, BatchLoader };
