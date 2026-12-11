const { test, run, assert } = require("./testkit.js");
const { TtlCache, memoizeAsync, BatchLoader } = require("./loader.js");

function clock(t = 1000) {
  const c = () => c.t;
  c.t = t;
  return c;
}
const cache = (opts = {}) => new TtlCache({ maxSize: 100, ttlMs: 1000, now: clock(), ...opts });
const tick = () => new Promise((r) => setImmediate(r));

test("s1 get set has delete", () => {
  const c = cache();
  assert.strictEqual(c.get("a"), undefined);
  assert.strictEqual(c.set("a", 1), c);
  assert.strictEqual(c.get("a"), 1);
  assert.strictEqual(c.has("a"), true);
  assert.strictEqual(c.delete("a"), true);
  assert.strictEqual(c.delete("a"), false);
  assert.strictEqual(c.has("a"), false);
});
test("s1 Map-like keys", () => {
  const c = cache();
  const k = { id: 1 };
  c.set(k, "obj").set(1, "num").set("1", "str");
  assert.strictEqual(c.get(k), "obj");
  assert.strictEqual(c.get({ id: 1 }), undefined);
  assert.strictEqual(c.get(1), "num");
  assert.strictEqual(c.get("1"), "str");
});
test("s1 expiry boundary", () => {
  const now = clock(0);
  const c = new TtlCache({ maxSize: 5, ttlMs: 100, now });
  c.set("a", 1);
  now.t = 99;
  assert.strictEqual(c.get("a"), 1);
  now.t = 100;
  assert.strictEqual(c.get("a"), undefined);
  assert.strictEqual(c.has("a"), false);
});
test("s1 set renews time, get does not", () => {
  const now = clock(0);
  const c = new TtlCache({ maxSize: 5, ttlMs: 100, now });
  c.set("a", 1);
  now.t = 60;
  c.get("a");
  c.set("b", 2);
  now.t = 120;
  assert.strictEqual(c.has("a"), false);
  assert.strictEqual(c.get("b"), 2);
  c.set("b", 3);
  now.t = 219;
  assert.strictEqual(c.get("b"), 3);
});
test("s1 size counts live entries", () => {
  const now = clock(0);
  const c = new TtlCache({ maxSize: 5, ttlMs: 100, now });
  c.set("a", 1);
  now.t = 50;
  c.set("b", 2);
  assert.strictEqual(c.size, 2);
  now.t = 100;
  assert.strictEqual(c.size, 1);
  assert.strictEqual(c.delete("a"), false);
});
test("s1 LRU eviction, get refreshes, has does not", () => {
  const c = cache({ maxSize: 3 });
  c.set("a", 1).set("b", 2).set("c", 3);
  c.get("a");
  c.has("b");
  c.set("d", 4);
  assert.deepStrictEqual(["a", "b", "c", "d"].map((k) => c.has(k)), [true, false, true, true]);
  c.set("c", 33).set("e", 5);
  assert.deepStrictEqual(["a", "c", "d", "e"].map((k) => c.has(k)), [false, true, true, true]);
});
test("s1 expired entries go before LRU", () => {
  const now = clock(0);
  const c = new TtlCache({ maxSize: 2, ttlMs: 100, now });
  c.set("old", 1);
  now.t = 50;
  c.set("mid", 2);
  c.get("old");
  now.t = 110;
  c.set("new", 3);
  assert.strictEqual(c.has("mid"), true);
  assert.strictEqual(c.has("new"), true);
  assert.strictEqual(c.size, 2);
});
test("s1 constructor checks", () => {
  for (const o of [{ maxSize: 0, ttlMs: 1 }, { maxSize: 1.5, ttlMs: 1 }, { maxSize: 1, ttlMs: 0 }, { maxSize: 1, ttlMs: -5 }, { maxSize: 1, ttlMs: "9" }]) {
    assert.throws(() => new TtlCache(o), RangeError, JSON.stringify(o));
  }
  assert.strictEqual(new TtlCache({ maxSize: 1, ttlMs: 10 }).size, 0);
});

test("s2 returns a promise and caches", async () => {
  let calls = 0;
  const load = memoizeAsync(async (k) => { calls++; return k * 2; }, { cache: cache() });
  const p = load(2);
  assert.ok(p instanceof Promise);
  assert.strictEqual(await p, 4);
  assert.strictEqual(await load(2), 4);
  assert.strictEqual(calls, 1);
});
test("s2 cache hit skips fn", async () => {
  const c = cache();
  c.set("x", "cached");
  const load = memoizeAsync(() => { throw new Error("should not be called"); }, { cache: c });
  assert.strictEqual(await load("x"), "cached");
});
test("s2 one pending call per key", async () => {
  const calls = [];
  let release;
  const gate = new Promise((r) => { release = r; });
  const load = memoizeAsync(async (k) => { calls.push(k); await gate; return k.toUpperCase(); }, { cache: cache() });
  const ps = [load("a"), load("a"), load("b")];
  release();
  assert.deepStrictEqual(await Promise.all(ps), ["A", "A", "B"]);
  assert.deepStrictEqual(calls, ["a", "b"]);
});
test("s2 rejection shared and not cached", async () => {
  let calls = 0;
  const c = cache();
  const load = memoizeAsync(async () => { calls++; throw new Error(`fail ${calls}`); }, { cache: c });
  const results = await Promise.allSettled([load("k"), load("k")]);
  assert.deepStrictEqual(results.map((r) => r.reason.message), ["fail 1", "fail 1"]);
  assert.strictEqual(c.has("k"), false);
  await assert.rejects(load("k"), /fail 2/);
});
test("s2 synchronous throw becomes rejection", async () => {
  const load = memoizeAsync(() => { throw new TypeError("sync"); }, { cache: cache() });
  let p;
  assert.doesNotThrow(() => { p = load(1); });
  await assert.rejects(p, TypeError);
});
test("s2 expired value is loaded again", async () => {
  const now = clock(0);
  const c = new TtlCache({ maxSize: 5, ttlMs: 100, now });
  let n = 0;
  const load = memoizeAsync(async () => ++n, { cache: c });
  assert.strictEqual(await load("k"), 1);
  now.t = 99;
  assert.strictEqual(await load("k"), 1);
  now.t = 100;
  assert.strictEqual(await load("k"), 2);
});

test("s3 keys of one tick in one batch", async () => {
  const batches = [];
  const bl = new BatchLoader(async (keys) => { batches.push(keys); return keys.map((k) => k * 10); }, { cache: cache() });
  const ps = [bl.load(1), bl.load(2), bl.load(3)];
  assert.deepStrictEqual(await Promise.all(ps), [10, 20, 30]);
  assert.deepStrictEqual(batches, [[1, 2, 3]]);
});
test("s3 sent on nextTick, not before", async () => {
  const batches = [];
  const bl = new BatchLoader(async (keys) => { batches.push(keys); return keys; }, { cache: cache() });
  bl.load("a");
  assert.deepStrictEqual(batches, []);
  await Promise.resolve();
  bl.load("b");
  await tick();
  assert.deepStrictEqual(batches, [["a", "b"]]);
  bl.load("c");
  await tick();
  assert.deepStrictEqual(batches, [["a", "b"], ["c"]]);
});
test("s3 duplicate keys sent once", async () => {
  const batches = [];
  const bl = new BatchLoader(async (keys) => { batches.push(keys); return keys.map((k) => `v${k}`); }, { cache: cache() });
  assert.deepStrictEqual(await Promise.all([bl.load(1), bl.load(2), bl.load(1)]), ["v1", "v2", "v1"]);
  assert.deepStrictEqual(batches, [[1, 2]]);
});
test("s3 cached keys skip the batch, results are cached", async () => {
  const c = cache();
  c.set("hot", "H");
  const batches = [];
  const bl = new BatchLoader(async (keys) => { batches.push(keys); return keys.map((k) => k + "!"); }, { cache: c });
  assert.deepStrictEqual(await Promise.all([bl.load("hot"), bl.load("cold")]), ["H", "cold!"]);
  assert.strictEqual(c.get("cold"), "cold!");
  assert.strictEqual(await bl.load("cold"), "cold!");
  assert.deepStrictEqual(batches, [["cold"]]);
});
test("s3 key in flight is shared", async () => {
  const batches = [];
  let release;
  const gate = new Promise((r) => { release = r; });
  const bl = new BatchLoader(async (keys) => { batches.push(keys); await gate; return keys; }, { cache: cache() });
  const p1 = bl.load("x");
  await tick();
  const p2 = bl.load("x");
  await tick();
  release();
  assert.deepStrictEqual(await Promise.all([p1, p2]), ["x", "x"]);
  assert.deepStrictEqual(batches, [["x"]]);
});
test("s3 maxBatch chunks in order", async () => {
  const batches = [];
  const bl = new BatchLoader(async (keys) => { batches.push(keys); return keys; }, { cache: cache(), maxBatch: 2 });
  await Promise.all([1, 2, 3, 4, 5].map((k) => bl.load(k)));
  assert.deepStrictEqual(batches, [[1, 2], [3, 4], [5]]);
});
test("s3 Error result rejects that key only, not cached", async () => {
  const c = cache();
  const bl = new BatchLoader(async (keys) => keys.map((k) => (k === "bad" ? new Error("no bad") : k)), { cache: c });
  const [a, b] = await Promise.allSettled([bl.load("ok"), bl.load("bad")]);
  assert.strictEqual(a.value, "ok");
  assert.strictEqual(b.reason.message, "no bad");
  assert.strictEqual(c.has("bad"), false);
  assert.strictEqual(c.has("ok"), true);
});
test("s3 batchFn rejects or throws", async () => {
  const bl = new BatchLoader(async () => { throw new Error("down"); }, { cache: cache(), maxBatch: 1 });
  const rs = await Promise.allSettled([bl.load(1), bl.load(2)]);
  assert.deepStrictEqual(rs.map((r) => r.reason && r.reason.message), ["down", "down"]);
  const bl2 = new BatchLoader(() => { throw new Error("sync down"); }, { cache: cache() });
  await assert.rejects(bl2.load(1), /sync down/);
});
test("s3 wrong result length rejects the chunk", async () => {
  const bl = new BatchLoader(async (keys) => (keys.length === 2 ? [1] : keys), { cache: cache(), maxBatch: 2 });
  const rs = await Promise.allSettled([bl.load("a"), bl.load("b"), bl.load("c")]);
  assert.ok(rs[0].reason instanceof Error && rs[1].reason instanceof Error, "first chunk must reject");
  assert.strictEqual(rs[2].value, "c");
});
test("s3 load after a failure tries again", async () => {
  let n = 0;
  const bl = new BatchLoader(async (keys) => { n++; return keys.map((k) => (n === 1 ? new Error("first") : k)); }, { cache: cache() });
  await assert.rejects(bl.load("k"), /first/);
  assert.strictEqual(await bl.load("k"), "k");
  assert.strictEqual(n, 2);
});

run();
