# 30. kt_cache_render

Set: 12 joined tasks. Language: kotlin. The model writes one file: `solution.kt`.

## Prompt

System message:

```
You are an expert software engineer. Reply with the complete contents of the requested file in a single fenced code block. Do not omit any part of the file.
```

User message (the task text, exactly as the model gets it; a `\n` in the task file is a real line break here too):

````markdown
In Kotlin (JVM, standard library only, no JSON libraries, top-level declarations in the default package), write one
file `solution.kt` with four parts. The declarations of parts 1-3 are tested on their own too, so keep their
exact names and signatures.

## Part 1

In Kotlin (JVM, standard library only, top-level declarations in the default package), implement

```kotlin
class LruCache<K, V>(val capacity: Int, private val onEvict: (K, V) -> Unit = { _, _ -> })
```

- `capacity` must be >= 1, else `IllegalArgumentException` from the constructor.
- `operator fun get(key: K): V?` returns the value and marks the key most recently used; `null` if absent.
- `operator fun set(key: K, value: V)` inserts or updates (an update also marks it most recently used). When an
  insert makes the size exceed `capacity`, evict the least recently used entry and call `onEvict(key, value)` for it.
  Updating an existing key never evicts.
- `fun remove(key: K): V?` removes without calling `onEvict`.
- `val size: Int`, `fun keys(): List<K>` from least to most recently used, `operator fun contains(key: K): Boolean`
  which does NOT change recency.
- `null` values are allowed when `V` is nullable; `get` returning `null` is then ambiguous, which is acceptable,
  but `contains` must report `true` for a key stored with a null value.

## Part 2

In Kotlin (JVM, standard library only, top-level declarations in the default package), write a tokenizer for a small
filter language like `status == "open" && (priority >= 2 || tag != 'x\'y')`.

```kotlin
sealed class Token {
    abstract val pos: Int  // 0-based index of the token's first character
    data class Ident(val name: String, override val pos: Int) : Token()
    data class Str(val value: String, override val pos: Int) : Token()
    data class Num(val value: Double, override val pos: Int) : Token()
    data class Op(val symbol: String, override val pos: Int) : Token()
    data class Paren(val open: Boolean, override val pos: Int) : Token()
}
class TokenizeException(message: String, val pos: Int) : Exception(message)
fun tokenize(input: String): List<Token>
```
Declare these exactly as shown.

- Identifiers: `[A-Za-z_][A-Za-z0-9_.]*` (dots allowed after the first char, e.g. `user.name`).
- Numbers: optional leading `-` only when the previous token is absent, an `Op`, or an opening paren; digits with an
  optional fraction (`3`, `2.5`); `.5` and `5.` are errors. A `-` elsewhere is an error (there is no minus operator).
- Strings: single or double quotes; backslash escapes the next character (`\n` becomes a newline, any other escaped
  character stands for itself). Unterminated strings are errors.
- Operators: `== != <= >= < > && || !` (longest match first). Parentheses `(` `)`.
- Whitespace (space, tab, newline) separates tokens and is skipped.
- Anything else throws `TokenizeException` whose `pos` is the index of the offending character (for an
  unterminated string, the index of its opening quote; for a malformed number such as `5.`, the index of its first
  character).

## Part 3

In Kotlin (JVM, standard library only, no JSON libraries, top-level declarations in the default package), implement
`fun toJson(value: Any?, indent: Int = 0): String` that serializes:

- `null`, `Boolean`, `String`, `Int`, `Long`, `Double` (also `Float`), `Map<*, *>` with `String` keys, `List<*>` /
  `Array<*>`, and Kotlin `enum` values (as their `name` string). Anything else, a non-String map key, or a
  non-finite double (NaN, infinity) throws `IllegalArgumentException`.
- Doubles: a whole number prints without a fraction only if it is an integer type; a `Double` like `2.0` prints `2.0`.
  Use Kotlin's `toString()` for doubles (e.g. `1.0E-5` stays as Kotlin prints it).
- Strings escape `"`, `\\`, and control characters below 0x20: `\b \f \n \r \t` by name, others as `\u00XX`
  (lowercase hex). Non-ASCII characters are written as is.
- `indent = 0`: compact output with no spaces at all (`{"a":1,"b":[1,2]}`).
- `indent > 0`: pretty output; each nested element on its own line indented by `indent` spaces per level, a space
  after `:`, empty maps/lists as `{}` / `[]`. Map entries keep their iteration order.

## Part 4: `TokenJsonCache`

```kotlin
class TokenJsonCache(capacity: Int) {
    val evicted: List<String>   // filters evicted from the cache, oldest eviction first
    val misses: Int             // number of json() calls that were not served from the cache
    fun json(filter: String, indent: Int = 0): String
}
```

Built on the parts above:
- It keeps an `LruCache` (part 1) of `capacity` entries keyed by the exact filter text; `capacity < 1` throws
  `IllegalArgumentException`. When the cache evicts a filter, append it to `evicted`.
- `json(filter, indent)` tokenizes `filter` (part 2) on a cache miss and stores the result; a hit uses the cache
  (and marks the filter most recently used). It returns `toJson(result, indent)` (part 3), so one cached entry serves
  every `indent`.
- The result for a valid filter is a list with one map per token, keys in this order: `"type"` (`"ident"`, `"str"`,
  `"num"`, `"op"` or `"paren"`), `"pos"` (Int), `"value"` (the name, the string value, the number as a Double, the
  operator symbol, or `"("` / `")"` for parentheses).
- If tokenizing throws `TokenizeException`, the result is the map `{"error": "tokenize", "pos": <its pos>}`; it is
  cached like any other result.
````

## What a correct result looks like

- The reply is one fenced code block with the whole `solution.kt`.
- Put it in a folder with the files below and run `bash test.sh`.
- Pass: the last line is `29/29 passed` and the exit code is 0 (the reference solution prints exactly that).
- Fail: any `FAIL <name>` line, a lower count, or a compile error. The FAIL line names the check and shows expected vs actual.
- The tests below hold the exact expected values: a few `check`/`assert`/`eq` lines are enough to spot-check a reply by hand.

## How to check

```bash
mkdir check && cd check
# save the model's code as solution.kt
# save from this card: Test.kt, test.sh, TestKit.kt
bash test.sh
```

## Results that mention this task

- [config-study.md › Per-task discrimination, 12 joined tasks](../config-study.md#per-task-discrimination-12-joined-tasks)
- [ff-study.md › Seed 2 on the 12 joined tasks](../ff-study.md#seed-2-on-the-12-joined-tasks)
- [ff-study.md › 2-seed joined ranking (Nov 30)](../ff-study.md#2-seed-joined-ranking-nov-30)
- [ff-study.md › Findings](../ff-study.md#findings)
- [hosted-compare.md › Per task](../hosted-compare.md#per-task)
- [joined-failures.md › Inventory](../joined-failures.md#inventory)
- [joined-failures.md › Hidden tests against the task text](../joined-failures.md#hidden-tests-against-the-task-text)
- [joined-failures.md › Changed rows](../joined-failures.md#changed-rows)
- [pair-eval-report.md › Joined tasks, seed 1 (Nov 26)](../pair-eval-report.md#joined-tasks-seed-1-nov-26)
- [rounds-study.md › Task by task](../rounds-study.md#task-by-task)
- [rounds-study.md › What kind of failure the new rounds fixed](../rounds-study.md#what-kind-of-failure-the-new-rounds-fixed)
- [rounds-study.md › A3: pointing the model at its least confident lines](../rounds-study.md#a3-pointing-the-model-at-its-least-confident-lines)

## Test file `Test.kt`

```kotlin
enum class Color { RED, GREEN }

fun main() {
    // --- kt_lru
    check("basic") {
        val c = LruCache<String, Int>(2)
        c["a"] = 1; c["b"] = 2
        eq(1, c["a"]); eq(2, c.size); eq(listOf("b", "a"), c.keys())
    }
    check("eviction order and callback") {
        val evicted = mutableListOf<Pair<String, Int>>()
        val c = LruCache<String, Int>(2) { k, v -> evicted.add(k to v) }
        c["a"] = 1; c["b"] = 2; c["a"]; c["c"] = 3
        eq(listOf("b" to 2), evicted); eq(listOf("a", "c"), c.keys())
        eq(null, c["b"])
    }
    check("update marks recent, no eviction") {
        val evicted = mutableListOf<String>()
        val c = LruCache<String, Int>(2) { k, _ -> evicted.add(k) }
        c["a"] = 1; c["b"] = 2; c["a"] = 10
        eq(emptyList<String>(), evicted); eq(listOf("b", "a"), c.keys()); eq(10, c["a"])
        c["c"] = 3
        eq(listOf("b"), evicted)
    }
    check("contains does not touch recency") {
        val c = LruCache<String, Int>(2)
        c["a"] = 1; c["b"] = 2
        eq(true, "a" in c); eq(listOf("a", "b"), c.keys())
        c["c"] = 3
        eq(false, "a" in c)
    }
    check("remove without callback") {
        var calls = 0
        val c = LruCache<Int, String>(3) { _, _ -> calls++ }
        c[1] = "x"; c[2] = "y"
        eq("x", c.remove(1)); eq(null, c.remove(1)); eq(1, c.size); eq(0, calls)
    }
    check("nullable values") {
        val c = LruCache<String, String?>(2)
        c["n"] = null
        eq(true, "n" in c); eq(1, c.size)
    }
    check("capacity one") {
        val c = LruCache<Int, Int>(1)
        c[1] = 1; c[2] = 2
        eq(listOf(2), c.keys())
    }
    check("bad capacity") { throws<IllegalArgumentException> { LruCache<Int, Int>(0) } }
    // --- kt_tokens
    check("example") {
        val t = tokenize("status == \"open\" && (priority >= 2 || tag != 'x\\'y')")
        eq(listOf(
            Token.Ident("status", 0), Token.Op("==", 7), Token.Str("open", 10), Token.Op("&&", 17),
            Token.Paren(true, 20), Token.Ident("priority", 21), Token.Op(">=", 30), Token.Num(2.0, 33),
            Token.Op("||", 35), Token.Ident("tag", 38), Token.Op("!=", 42), Token.Str("x'y", 45), Token.Paren(false, 51)
        ), t)
    }
    check("negative numbers") {
        eq(listOf(Token.Num(-1.5, 0)), tokenize("-1.5"))
        eq(listOf(Token.Ident("a", 0), Token.Op("<", 2), Token.Num(-3.0, 4)), tokenize("a < -3"))
        eq(listOf(Token.Paren(true, 0), Token.Num(-2.0, 1), Token.Paren(false, 3)), tokenize("(-2)"))
    }
    check("minus not allowed after value") {
        val e = runCatching { tokenize("a -1") }.exceptionOrNull()
        eq(true, e is TokenizeException); eq(2, (e as TokenizeException).pos)
    }
    check("ops longest match") {
        eq(listOf("!", "!=", "<", "<=", ">", ">="), tokenize("! != < <= > >=").map { (it as Token.Op).symbol })
    }
    check("escapes and newline") {
        eq(listOf(Token.Str("a\nb\\c\"", 0)), tokenize("\"a\\nb\\\\c\\\"\""))
    }
    check("dotted ident and whitespace") {
        eq(listOf(Token.Ident("user.name_2", 1), Token.Op("==", 14), Token.Ident("x", 18)), tokenize("\tuser.name_2 \n== \tx"))
    }
    check("empty") { eq(emptyList<Token>(), tokenize("  ")) }
    check("errors") {
        for ((src, pos) in listOf("a = b" to 2, "a & b" to 2, "'open" to 0, "x == .5" to 5, "x == 5." to 5, "a#" to 1)) {
            val e = runCatching { tokenize(src) }.exceptionOrNull()
            if (e !is TokenizeException) throw AssertionError("$src: expected TokenizeException, got $e")
            if (e.pos != pos) throw AssertionError("$src: expected pos $pos, got ${e.pos}")
        }
    }
    // --- kt_render
    check("scalars") {
        eq("null", toJson(null)); eq("true", toJson(true)); eq("42", toJson(42)); eq("9000000000", toJson(9000000000L))
        eq("2.0", toJson(2.0)); eq("1.5", toJson(1.5f)); eq("\"RED\"", toJson(Color.RED))
    }
    check("escapes") {
        eq("\"a\\\"b\\\\c\\nd\\te\\u0001é\"", toJson("a\"b\\c\nd\te\u0001é"))
        eq("\"\\b\\f\\r\\u001f\"", toJson("\b\u000c\r\u001f"))
    }
    check("compact nested") {
        val v = linkedMapOf("a" to 1, "b" to listOf(1, null, "x"), "c" to mapOf<String, Any>(), "d" to emptyList<Int>())
        eq("{\"a\":1,\"b\":[1,null,\"x\"],\"c\":{},\"d\":[]}", toJson(v))
    }
    check("array") { eq("[1,2]", toJson(arrayOf(1, 2))) }
    check("pretty") {
        val v = linkedMapOf("name" to "x", "tags" to listOf("a", "b"), "empty" to emptyMap<String, Int>(),
                            "nested" to mapOf("k" to listOf(mapOf("z" to 1))))
        val expected = """
{
  "name": "x",
  "tags": [
    "a",
    "b"
  ],
  "empty": {},
  "nested": {
    "k": [
      {
        "z": 1
      }
    ]
  }
}""".trimStart('\n')
        eq(expected, toJson(v, 2))
    }
    check("bad key") { throws<IllegalArgumentException> { toJson(mapOf(1 to 2)) } }
    check("nan") { throws<IllegalArgumentException> { toJson(Double.NaN) } }
    check("unsupported") { throws<IllegalArgumentException> { toJson(Any()) } }
    // --- integration
    check("token json") {
        val c = TokenJsonCache(2)
        eq("[{\"type\":\"ident\",\"pos\":0,\"value\":\"a.b\"},{\"type\":\"op\",\"pos\":4,\"value\":\">=\"}," +
           "{\"type\":\"num\",\"pos\":7,\"value\":-2.0},{\"type\":\"op\",\"pos\":10,\"value\":\"&&\"}," +
           "{\"type\":\"paren\",\"pos\":13,\"value\":\"(\"},{\"type\":\"str\",\"pos\":14,\"value\":\"x\\n\\\"\"}," +
           "{\"type\":\"paren\",\"pos\":21,\"value\":\")\"}]",
           c.json("a.b >= -2 && (\"x\\n\\\"\")"))
        eq(1, c.misses)
    }
    check("pretty and cached across indents") {
        val c = TokenJsonCache(2)
        eq("[\n  {\n    \"type\": \"op\",\n    \"pos\": 0,\n    \"value\": \"!\"\n  }\n]", c.json("!", 2))
        eq("[{\"type\":\"op\",\"pos\":0,\"value\":\"!\"}]", c.json("!"))
        eq(1, c.misses)
        eq("[]", c.json(" "))
        eq(2, c.misses)
    }
    check("errors cached") {
        val c = TokenJsonCache(3)
        eq("{\"error\":\"tokenize\",\"pos\":2}", c.json("a = b"))
        eq("{\n    \"error\": \"tokenize\",\n    \"pos\": 2\n}", c.json("a = b", 4))
        eq(1, c.misses)
    }
    check("lru eviction") {
        val c = TokenJsonCache(2)
        c.json("a"); c.json("b"); c.json("a"); c.json("c")
        eq(listOf("b"), c.evicted)
        c.json("b")
        eq(listOf("b", "a"), c.evicted)
        eq(4, c.misses)
        c.json("c")
        eq(4, c.misses)
    }
    check("cache capacity") { throws<IllegalArgumentException> { TokenJsonCache(0) } }
    finish()
}
```

## Test file `test.sh`

```bash
kotlinc solution.kt TestKit.kt Test.kt -include-runtime -nowarn -d t.jar 2>&1
[[ -f t.jar ]] || { echo "0/1 passed (compile error)"; exit 1; }
java -jar t.jar
```

## Helper `TestKit.kt`

```kotlin
var passed = 0
var failed = 0
val ceOnly: Set<String>? = System.getenv("CE_TESTS_ONLY")?.takeIf { it.isNotEmpty() }?.let { java.io.File(it).readLines().toSet() }
val ceReport: java.io.File? = System.getenv("CE_TEST_REPORT")?.takeIf { it.isNotEmpty() }?.let { java.io.File(it) }

fun check(name: String, block: () -> Unit) {
    if (ceOnly != null && name !in ceOnly) return
    try {
        block()
        passed++
        ceReport?.appendText("PASS\t$name\t0\n")
    } catch (e: Throwable) {
        failed++
        ceReport?.appendText("FAIL\t$name\t0\n")
        println("FAIL $name: $e")
    }
}

fun eq(expected: Any?, actual: Any?) {
    if (expected != actual) throw AssertionError("expected <$expected> but was <$actual>")
}

inline fun <reified T : Throwable> throws(block: () -> Unit) {
    try {
        block()
    } catch (e: Throwable) {
        if (e is T) return
        throw AssertionError("expected ${T::class.simpleName} but got $e")
    }
    throw AssertionError("expected ${T::class.simpleName}")
}

fun finish() {
    println("$passed/${passed + failed} passed")
    kotlin.system.exitProcess(if (failed == 0) 0 else 1)
}
```
