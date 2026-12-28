# 02. kt_lru

Set: 29 small tasks. Language: kotlin. The model writes one file: `solution.kt`.

## Prompt

System message:

```
You are an expert software engineer. Reply with the complete contents of the requested file in a single fenced code block. Do not omit any part of the file.
```

User message (the task text, exactly as the model gets it; a `\n` in the task file is a real line break here too):

````markdown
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
````

## What a correct result looks like

- The reply is one fenced code block with the whole `solution.kt`.
- Put it in a folder with the files below and run `bash test.sh`.
- Pass: the last line is `9/9 passed` and the exit code is 0 (the reference solution prints exactly that).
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

- [config-study.md › Summary](../config-study.md#summary)
- [config-study.md › Per-task discrimination, 29 tasks](../config-study.md#per-task-discrimination-29-tasks)
- [hosted-compare.md › Per task](../hosted-compare.md#per-task)
- [pair-eval-report.md › Per task](../pair-eval-report.md#per-task)
- [pair-eval-report.md › Hidden-test audit (Nov 26)](../pair-eval-report.md#hidden-test-audit-nov-26)

## Test file `Test.kt`

```kotlin
fun main() {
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
    check("null values evict and update") {
        val evicted = mutableListOf<Pair<String, String?>>()
        val c = LruCache<String, String?>(1) { k, v -> evicted.add(k to v) }
        c["n"] = null; c["n"] = null; c["m"] = "x"
        eq(listOf<Pair<String, String?>>("n" to null), evicted); eq(listOf("m"), c.keys())
    }
    check("capacity one") {
        val c = LruCache<Int, Int>(1)
        c[1] = 1; c[2] = 2
        eq(listOf(2), c.keys())
    }
    check("bad capacity") { throws<IllegalArgumentException> { LruCache<Int, Int>(0) } }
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
