const NAME = /^[A-Za-z_][A-Za-z0-9_]*$/;

function pieces(s) {
  return s.split("/").filter((p) => p !== "");
}

function parsePattern(pattern) {
  if (typeof pattern !== "string" || !pattern.startsWith("/")) throw new TypeError("pattern must start with /");
  const parts = pieces(pattern);
  const segments = [];
  const names = new Set();
  let tail = false;
  parts.forEach((p, i) => {
    if (p === "*") {
      if (i !== parts.length - 1) throw new TypeError("* must be last");
      tail = true;
    } else if (p.includes("*")) {
      throw new TypeError(`bad segment ${p}`);
    } else if (p.startsWith(":")) {
      const name = p.slice(1);
      if (!NAME.test(name)) throw new TypeError(`bad parameter name ${p}`);
      if (names.has(name)) throw new TypeError(`duplicate parameter ${name}`);
      names.add(name);
      segments.push({ type: "param", name });
    } else {
      segments.push({ type: "literal", value: p });
    }
  });
  return { segments, tail };
}

function matchOne(parsed, parts) {
  const n = parsed.segments.length;
  if (parsed.tail ? parts.length < n : parts.length !== n) return null;
  const params = {};
  for (let i = 0; i < n; i++) {
    const s = parsed.segments[i];
    if (s.type === "literal") {
      if (s.value !== parts[i]) return null;
    } else {
      params[s.name] = parts[i];
    }
  }
  if (parsed.tail) params["*"] = parts.slice(n).join("/");
  return params;
}

function better(a, b) {
  const n = Math.min(a.segments.length, b.segments.length);
  for (let i = 0; i < n; i++) {
    if (a.segments[i].type !== b.segments[i].type) return a.segments[i].type === "literal";
  }
  if (a.tail !== b.tail) return !a.tail;
  if (a.tail && a.segments.length !== b.segments.length) return a.segments.length > b.segments.length;
  return false;
}

function bestMatch(entries, path) {
  const parts = pieces(path);
  let best = null;
  for (const e of entries) {
    const params = matchOne(e.parsed, parts);
    if (params && (!best || better(e.parsed, best.entry.parsed))) best = { entry: e, params };
  }
  return best;
}

function matchPath(patterns, path) {
  const entries = patterns.map((pattern) => ({ pattern, parsed: parsePattern(pattern) }));
  const best = bestMatch(entries, path);
  return best ? { pattern: best.entry.pattern, params: best.params } : null;
}

class Router {
  constructor() {
    this.middlewares = [];
    this.routes = [];
  }

  use(fn) {
    this.middlewares.push(fn);
  }

  add(method, pattern, handler) {
    this.routes.push({ method: method.toUpperCase(), pattern, parsed: parsePattern(pattern), handler });
  }

  async handle(req) {
    const method = req.method.toUpperCase();
    const best = bestMatch(this.routes.filter((r) => r.method === method), req.path);
    const ctx = { params: best ? best.params : {}, state: {} };
    let final;
    if (best) {
      final = async () => ({ status: 200, body: await best.entry.handler(req, ctx) });
    } else if (bestMatch(this.routes, req.path)) {
      final = async () => ({ status: 405, body: "method not allowed" });
    } else {
      final = async () => ({ status: 404, body: "not found" });
    }
    const run = async (i) => {
      if (i === this.middlewares.length) return final();
      let called = false;
      const next = () => {
        if (called) return Promise.reject(new Error("next() called twice"));
        called = true;
        return run(i + 1);
      };
      return this.middlewares[i](req, ctx, next);
    };
    try {
      return await run(0);
    } catch (err) {
      const s = err && err.status;
      return { status: Number.isInteger(s) && s >= 400 && s <= 599 ? s : 500, body: err && err.message };
    }
  }
}

module.exports = { parsePattern, matchPath, Router };
