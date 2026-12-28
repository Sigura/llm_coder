# 04. kt_tokens

Set: 29 small tasks. Language: kotlin. The model writes one file: `solution.kt`.

## Prompt

System message:

```
You are an expert software engineer. Reply with the complete contents of the requested file in a single fenced code block. Do not omit any part of the file.
```

User message (the task text, exactly as the model gets it; a `\n` in the task file is a real line break here too):

````markdown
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
````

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

- [config-study.md › Summary](../config-study.md#summary)
- [config-study.md › Per-task discrimination, 29 tasks](../config-study.md#per-task-discrimination-29-tasks)
- [ff-study.md › Smoke follow-up](../ff-study.md#smoke-follow-up)
- [hosted-compare.md › Per task](../hosted-compare.md#per-task)
- [pair-eval-report.md › Per task](../pair-eval-report.md#per-task)
- [pair-eval-report.md › Hidden-test audit (Nov 26)](../pair-eval-report.md#hidden-test-audit-nov-26)

## Test file `Test.kt`

```kotlin
fun main() {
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
