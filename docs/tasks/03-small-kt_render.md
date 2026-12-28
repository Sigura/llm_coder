# 03. kt_render

Set: 29 small tasks. Language: kotlin. The model writes one file: `solution.kt`.

## Prompt

System message:

```
You are an expert software engineer. Reply with the complete contents of the requested file in a single fenced code block. Do not omit any part of the file.
```

User message (the task text, exactly as the model gets it; a `\n` in the task file is a real line break here too):

```markdown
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
```

## What a correct result looks like

- The reply is one fenced code block with the whole `solution.kt`.
- Put it in a folder with the files below and run `bash test.sh`.
- Pass: the last line is `8/8 passed` and the exit code is 0 (the reference solution prints exactly that).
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

- [config-study.md › Per-task discrimination, 29 tasks](../config-study.md#per-task-discrimination-29-tasks)
- [ff-study.md › Step 3: FF smoke on the DeepSeek setups, seed 1](../ff-study.md#step-3-ff-smoke-on-the-deepseek-setups-seed-1)
- [ff-study.md › Smoke follow-up](../ff-study.md#smoke-follow-up)
- [hosted-compare.md › Per task](../hosted-compare.md#per-task)
- [pair-eval-report.md › Per task](../pair-eval-report.md#per-task)
- [pair-eval-report.md › Hidden-test audit (Nov 26)](../pair-eval-report.md#hidden-test-audit-nov-26)

## Test file `Test.kt`

```kotlin
enum class Color { RED, GREEN }

fun main() {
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
