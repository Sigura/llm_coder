const { test, run, assert } = require("./testkit.js");
const { parsePattern, matchPath, Router } = require("./router.js");

const lit = (value) => ({ type: "literal", value });
const par = (name) => ({ type: "param", name });

test("s1 literals and params", () => {
  assert.deepStrictEqual(parsePattern("/users/:id/posts"), { segments: [lit("users"), par("id"), lit("posts")], tail: false });
});
test("s1 empty pieces ignored", () => {
  assert.deepStrictEqual(parsePattern("/a//b/"), { segments: [lit("a"), lit("b")], tail: false });
  assert.deepStrictEqual(parsePattern("/"), { segments: [], tail: false });
});
test("s1 tail", () => {
  assert.deepStrictEqual(parsePattern("/static/*"), { segments: [lit("static")], tail: true });
  assert.deepStrictEqual(parsePattern("/*"), { segments: [], tail: true });
});
test("s1 param name rules", () => {
  assert.deepStrictEqual(parsePattern("/:_a9/:B").segments, [par("_a9"), par("B")]);
  for (const p of ["/:9a", "/:", "/:a-b"]) assert.throws(() => parsePattern(p), TypeError, p);
});
test("s1 not starting with slash", () => {
  for (const p of ["a/b", "", 42, null]) assert.throws(() => parsePattern(p), TypeError, String(p));
});
test("s1 misplaced star", () => {
  for (const p of ["/*/a", "/a*", "/**", "/a/*x"]) assert.throws(() => parsePattern(p), TypeError, p);
});
test("s1 duplicate param", () => {
  assert.throws(() => parsePattern("/:id/x/:id"), TypeError);
});

test("s2 exact match and params", () => {
  assert.deepStrictEqual(matchPath(["/users/:id"], "/users/42"), { pattern: "/users/:id", params: { id: "42" } });
  assert.strictEqual(matchPath(["/users/:id"], "/users/42/x"), null);
  assert.strictEqual(matchPath(["/users/:id"], "/users"), null);
});
test("s2 path pieces not decoded, case-sensitive", () => {
  assert.deepStrictEqual(matchPath(["/f/:name"], "/f/a%20b"), { pattern: "/f/:name", params: { name: "a%20b" } });
  assert.strictEqual(matchPath(["/Users"], "/users"), null);
  assert.deepStrictEqual(matchPath(["/a/b"], "//a///b/"), { pattern: "/a/b", params: {} });
});
test("s2 tail params", () => {
  assert.deepStrictEqual(matchPath(["/static/*"], "/static/css/a.css"), { pattern: "/static/*", params: { "*": "css/a.css" } });
  assert.deepStrictEqual(matchPath(["/static/*"], "/static"), { pattern: "/static/*", params: { "*": "" } });
  assert.strictEqual(matchPath(["/static/*"], "/"), null);
});
test("s2 literal beats param", () => {
  const pats = ["/users/:id", "/users/me"];
  assert.strictEqual(matchPath(pats, "/users/me").pattern, "/users/me");
  assert.strictEqual(matchPath(pats, "/users/7").pattern, "/users/:id");
});
test("s2 first differing position decides", () => {
  const pats = ["/:a/b/c", "/x/:b/:c"];
  assert.strictEqual(matchPath(pats, "/x/b/c").pattern, "/x/:b/:c");
});
test("s2 no tail beats tail, longer tail beats shorter", () => {
  assert.strictEqual(matchPath(["/a/*", "/a/:x"], "/a/b").pattern, "/a/:x");
  assert.strictEqual(matchPath(["/a/*", "/a/b/*"], "/a/b/c").pattern, "/a/b/*");
  assert.strictEqual(matchPath(["/*", "/a/*"], "/a").pattern, "/a/*");
});
test("s2 tie goes to the first", () => {
  assert.strictEqual(matchPath(["/:x", "/:y"], "/q").pattern, "/:x");
  assert.deepStrictEqual(matchPath(["/:y", "/:x"], "/q").params, { y: "q" });
});
test("s2 parse errors propagate, no match is null", () => {
  assert.throws(() => matchPath(["/ok", "/*/bad"], "/ok"), TypeError);
  assert.strictEqual(matchPath([], "/"), null);
});

test("s3 handler result and params", async () => {
  const r = new Router();
  r.add("GET", "/users/:id", (req, ctx) => `user ${ctx.params.id}`);
  assert.deepStrictEqual(await r.handle({ method: "GET", path: "/users/5" }), { status: 200, body: "user 5" });
});
test("s3 method case and async handler", async () => {
  const r = new Router();
  r.add("post", "/x", async () => ({ ok: true }));
  assert.deepStrictEqual(await r.handle({ method: "Post", path: "/x" }), { status: 200, body: { ok: true } });
});
test("s3 404 and 405", async () => {
  const r = new Router();
  r.add("GET", "/a", () => 1);
  assert.deepStrictEqual(await r.handle({ method: "GET", path: "/b" }), { status: 404, body: "not found" });
  assert.deepStrictEqual(await r.handle({ method: "PUT", path: "/a" }), { status: 405, body: "method not allowed" });
});
test("s3 route priority within method", async () => {
  const r = new Router();
  r.add("GET", "/u/:id", () => "param");
  r.add("POST", "/u/me", () => "post");
  r.add("GET", "/u/me", () => "literal");
  r.add("GET", "/u/me", () => "second");
  assert.strictEqual((await r.handle({ method: "GET", path: "/u/me" })).body, "literal");
  assert.strictEqual((await r.handle({ method: "POST", path: "/u/x" })).status, 405);
});
test("s3 middleware order and state", async () => {
  const r = new Router();
  const seen = [];
  r.use(async (req, ctx, next) => { seen.push("m1"); ctx.state.user = "ann"; const res = await next(); seen.push("m1 after"); return res; });
  r.use((req, ctx, next) => { seen.push("m2"); return next(); });
  r.add("GET", "/", (req, ctx) => { seen.push("h"); return ctx.state.user; });
  assert.deepStrictEqual(await r.handle({ method: "GET", path: "/" }), { status: 200, body: "ann" });
  assert.deepStrictEqual(seen, ["m1", "m2", "h", "m1 after"]);
});
test("s3 middleware changes the response", async () => {
  const r = new Router();
  r.use(async (req, ctx, next) => { const res = await next(); return { status: res.status, body: `[${res.body}]` }; });
  r.add("GET", "/a", () => "x");
  assert.deepStrictEqual(await r.handle({ method: "GET", path: "/a" }), { status: 200, body: "[x]" });
  assert.deepStrictEqual(await r.handle({ method: "GET", path: "/zz" }), { status: 404, body: "[not found]" });
});
test("s3 middleware answers without next", async () => {
  const r = new Router();
  let ran = false;
  r.use(() => ({ status: 401, body: "no" }));
  r.add("GET", "/a", () => { ran = true; return "x"; });
  assert.deepStrictEqual(await r.handle({ method: "GET", path: "/a" }), { status: 401, body: "no" });
  assert.strictEqual(ran, false);
});
test("s3 params empty on 404", async () => {
  const r = new Router();
  let params;
  r.use((req, ctx, next) => { params = ctx.params; return next(); });
  r.add("GET", "/a/:x", () => 1);
  await r.handle({ method: "GET", path: "/b/c" });
  assert.deepStrictEqual(params, {});
  await r.handle({ method: "GET", path: "/a/c" });
  assert.deepStrictEqual(params, { x: "c" });
});
test("s3 errors become responses", async () => {
  const r = new Router();
  r.add("GET", "/a", () => { throw new Error("boom"); });
  r.add("GET", "/b", async () => { const e = new Error("gone"); e.status = 410; throw e; });
  r.add("GET", "/c", () => { const e = new Error("odd"); e.status = 302; throw e; });
  assert.deepStrictEqual(await r.handle({ method: "GET", path: "/a" }), { status: 500, body: "boom" });
  assert.deepStrictEqual(await r.handle({ method: "GET", path: "/b" }), { status: 410, body: "gone" });
  assert.deepStrictEqual(await r.handle({ method: "GET", path: "/c" }), { status: 500, body: "odd" });
});
test("s3 middleware catches an error", async () => {
  const r = new Router();
  r.use(async (req, ctx, next) => { try { return await next(); } catch (e) { return { status: 503, body: `caught ${e.message}` }; } });
  r.use(() => { throw new Error("inner"); });
  r.add("GET", "/", () => 1);
  assert.deepStrictEqual(await r.handle({ method: "GET", path: "/" }), { status: 503, body: "caught inner" });
});
test("s3 next called twice", async () => {
  const r = new Router();
  let calls = 0;
  r.use(async (req, ctx, next) => { await next(); return next(); });
  r.add("GET", "/", () => { calls++; return 1; });
  assert.deepStrictEqual(await r.handle({ method: "GET", path: "/" }), { status: 500, body: "next() called twice" });
  assert.strictEqual(calls, 1);
});
test("s3 add parses at once", () => {
  const r = new Router();
  assert.throws(() => r.add("GET", "no-slash", () => 1), TypeError);
});

run();
