# 01. kt_fix_money

Set: 29 small tasks. Language: kotlin. The model writes one file: `solution.kt`.

## Prompt

System message:

```
You are an expert software engineer. Reply with the complete contents of the requested file in a single fenced code block. Do not omit any part of the file.
```

User message (the task text, exactly as the model gets it; a `\n` in the task file is a real line break here too):

````markdown
This Kotlin ledger (JVM, standard library only) has bugs: totals drift by a cent, a failed transfer leaves money
debited, splitting a bill loses cents, and two accounts with the same id can be created. Fix all bugs, keeping the
public API.

Intended semantics: amounts are `BigDecimal` with exactly 2 decimal places (inputs with more decimals are rejected
with `IllegalArgumentException`; fewer are fine, `5` means `5.00`). Balances never go negative: a transfer that would
overdraw throws `IllegalStateException` and changes nothing. Amounts must be positive. `split(total, n)` divides
`total` into `n` parts that differ by at most one cent, sum exactly to `total`, with the larger parts first.
`openAccount` with an existing id throws `IllegalArgumentException`. `balance` of an unknown id throws
`NoSuchElementException`. `history(id)` lists the signed amounts applied to that account in order.

```kotlin
import java.math.BigDecimal
import java.math.RoundingMode

class Ledger {
    private val balances = HashMap<String, Double>()
    private val log = HashMap<String, MutableList<Double>>()

    fun openAccount(id: String, initial: BigDecimal = BigDecimal.ZERO) {
        balances[id] = initial.toDouble()
        log[id] = mutableListOf()
    }

    fun balance(id: String): BigDecimal =
        BigDecimal(balances[id] ?: 0.0).setScale(2, RoundingMode.HALF_UP)

    fun transfer(from: String, to: String, amount: BigDecimal) {
        val a = amount.toDouble()
        balances[from] = balances.getValue(from) - a
        log.getValue(from).add(-a)
        if (balances.getValue(from) < 0) throw IllegalStateException("insufficient funds")
        balances[to] = balances.getValue(to) + a
        log.getValue(to).add(a)
    }

    fun history(id: String): List<BigDecimal> = log.getValue(id).map { BigDecimal(it).setScale(2, RoundingMode.HALF_UP) }

    companion object {
        fun split(total: BigDecimal, n: Int): List<BigDecimal> {
            val part = total.divide(BigDecimal(n), 2, RoundingMode.DOWN)
            return List(n) { part }
        }
    }
}
```
````

## What a correct result looks like

- The reply is one fenced code block with the whole `solution.kt`.
- Put it in a folder with the files below and run `bash test.sh`.
- Pass: the last line is `7/7 passed` and the exit code is 0 (the reference solution prints exactly that).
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
- [ff-study.md › Step 3: FF smoke on the DeepSeek setups, seed 1](../ff-study.md#step-3-ff-smoke-on-the-deepseek-setups-seed-1)
- [ff-study.md › Smoke follow-up](../ff-study.md#smoke-follow-up)
- [hosted-compare.md › Per task](../hosted-compare.md#per-task)
- [pair-eval-report.md › Per task](../pair-eval-report.md#per-task)

## Test file `Test.kt`

```kotlin
import java.math.BigDecimal

fun bd(s: String) = BigDecimal(s)

fun main() {
    check("no drift") {
        val l = Ledger()
        l.openAccount("a", bd("1.00")); l.openAccount("b")
        repeat(10) { l.transfer("a", "b", bd("0.10")) }
        eq(bd("0.00"), l.balance("a")); eq(bd("1.00"), l.balance("b"))
    }
    check("scale normalized") {
        val l = Ledger()
        l.openAccount("a", bd("5")); eq(bd("5.00"), l.balance("a"))
        eq("5.00", l.balance("a").toPlainString())
    }
    check("overdraft atomic") {
        val l = Ledger()
        l.openAccount("a", bd("10.00")); l.openAccount("b")
        throws<IllegalStateException> { l.transfer("a", "b", bd("10.01")) }
        eq(bd("10.00"), l.balance("a")); eq(bd("0.00"), l.balance("b")); eq(emptyList<BigDecimal>(), l.history("a"))
    }
    check("exact balance allowed") {
        val l = Ledger()
        l.openAccount("a", bd("10.00")); l.openAccount("b")
        l.transfer("a", "b", bd("10.00"))
        eq(bd("0.00"), l.balance("a"))
    }
    check("history") {
        val l = Ledger()
        l.openAccount("a", bd("3.00")); l.openAccount("b")
        l.transfer("a", "b", bd("1.25")); l.transfer("b", "a", bd("0.05"))
        eq(listOf(bd("-1.25"), bd("0.05")), l.history("a"))
    }
    check("validation") {
        val l = Ledger()
        l.openAccount("a", bd("3.00")); l.openAccount("b")
        throws<IllegalArgumentException> { l.transfer("a", "b", bd("0.001")) }
        throws<IllegalArgumentException> { l.transfer("a", "b", bd("0")) }
        throws<IllegalArgumentException> { l.transfer("a", "b", bd("-1")) }
        throws<IllegalArgumentException> { l.openAccount("a") }
        throws<NoSuchElementException> { l.balance("zzz") }
        throws<NoSuchElementException> { l.transfer("a", "zzz", bd("1")) }
        eq(bd("3.00"), l.balance("a"))
    }
    check("split") {
        eq(listOf(bd("3.34"), bd("3.33"), bd("3.33")), Ledger.split(bd("10.00"), 3))
        eq(listOf(bd("0.01"), bd("0.01"), bd("0.00")), Ledger.split(bd("0.02"), 3))
        eq(listOf(bd("2.50"), bd("2.50")), Ledger.split(bd("5"), 2))
        throws<IllegalArgumentException> { Ledger.split(bd("1.00"), 0) }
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
