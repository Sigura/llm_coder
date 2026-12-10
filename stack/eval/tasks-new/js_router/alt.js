'use strict';

const PARAM_NAME = /^[A-Za-z_][A-Za-z0-9_]*$/;

function splitPath(path) {
  return path.split('/').filter((p) => p !== '');
}

function parsePattern(pattern) {
  if (typeof pattern !== 'string' || !pattern.startsWith('/')) {
    throw new TypeError('pattern must be a string starting with "/"');
  }
  const pieces = splitPath(pattern);
  const segments = [];
  const names = new Set();
  let tail = false;
  pieces.forEach((piece, i) => {
    if (piece === '*') {
      if (i !== pieces.length - 1) throw new TypeError(`"*" must be the last piece in ${pattern}`);
      tail = true;
      return;
    }
    if (piece.includes('*')) throw new TypeError(`invalid piece "${piece}" in ${pattern}`);
    if (piece.startsWith(':')) {
      const name = piece.slice(1);
      if (!PARAM_NAME.test(name)) throw new TypeError(`invalid parameter name "${name}" in ${pattern}`);
      if (names.has(name)) throw new TypeError(`duplicate parameter "${name}" in ${pattern}`);
      names.add(name);
      segments.push({ type: 'param', name });
      return;
    }
    segments.push({ type: 'literal', value: piece });
  });
  return { segments, tail };
}

function matchParsed(parsed, pieces) {
  const { segments, tail } = parsed;
  if (tail ? pieces.length < segments.length : pieces.length !== segments.length) return null;
  const params = {};
  for (let i = 0; i < segments.length; i++) {
    const seg = segments[i];
    if (seg.type === 'literal') {
      if (pieces[i] !== seg.value) return null;
    } else {
      params[seg.name] = pieces[i];
    }
  }
  if (tail) params['*'] = pieces.slice(segments.length).join('/');
  return params;
}

// Negative when a ranks above b; 0 on a full tie.
function comparePriority(a, b) {
  const n = Math.min(a.segments.length, b.segments.length);
  for (let i = 0; i < n; i++) {
    const ta = a.segments[i].type;
    const tb = b.segments[i].type;
    if (ta !== tb) return ta === 'literal' ? -1 : 1;
  }
  if (a.tail !== b.tail) return a.tail ? 1 : -1;
  if (a.tail && b.tail && a.segments.length !== b.segments.length) {
    return b.segments.length - a.segments.length;
  }
  return 0;
}

function bestMatch(entries, path) {
  const pieces = splitPath(path);
  let best = null;
  for (const entry of entries) {
    const params = matchParsed(entry.parsed, pieces);
    if (params === null) continue;
    if (best === null || comparePriority(entry.parsed, best.entry.parsed) < 0) {
      best = { entry, params };
    }
  }
  return best;
}

function matchPath(patterns, path) {
  const entries = patterns.map((pattern) => ({ pattern, parsed: parsePattern(pattern) }));
  const best = bestMatch(entries, path);
  return best === null ? null : { pattern: best.entry.pattern, params: best.params };
}

function errorResponse(err) {
  const status = err != null ? err.status : undefined;
  const body = err != null ? err.message : undefined;
  if (Number.isInteger(status) && status >= 400 && status <= 599) return { status, body };
  return { status: 500, body };
}

class Router {
  constructor() {
    this._middlewares = [];
    this._routes = [];
  }

  use(fn) {
    this._middlewares.push(fn);
    return this;
  }

  add(method, pattern, handler) {
    const parsed = parsePattern(pattern);
    this._routes.push({ method: String(method).toUpperCase(), pattern, parsed, handler });
    return this;
  }

  async handle(req) {
    try {
      const method = String(req.method).toUpperCase();
      const sameMethod = this._routes.filter((r) => r.method === method);
      const best = bestMatch(sameMethod, req.path);
      let final;
      let ctx;
      if (best !== null) {
        ctx = { params: best.params, state: {} };
        const handler = best.entry.handler;
        final = async () => ({ status: 200, body: await handler(req, ctx) });
      } else {
        ctx = { params: {}, state: {} };
        const other = bestMatch(this._routes, req.path);
        final = other !== null
          ? async () => ({ status: 405, body: 'method not allowed' })
          : async () => ({ status: 404, body: 'not found' });
      }
      const run = async (i) => {
        if (i === this._middlewares.length) return final();
        const mw = this._middlewares[i];
        let called = false;
        const next = async () => {
          if (called) throw new Error('next() called twice');
          called = true;
          return run(i + 1);
        };
        return mw(req, ctx, next);
      };
      return await run(0);
    } catch (err) {
      return errorResponse(err);
    }
  }
}

module.exports = { parsePattern, matchPath, Router };
