# 36. kt_booking

Set: 12 joined tasks. Language: kotlin. The model writes one file: `solution.kt`.

## Prompt

System message:

```
You are an expert software engineer. Reply with the complete contents of the requested file in a single fenced code block. Do not omit any part of the file.
```

User message (the task text, exactly as the model gets it; a `\n` in the task file is a real line break here too):

````markdown
In Kotlin (JVM, standard library only, top-level declarations in the default package), write one file
`solution.kt` for a small room-booking service with four parts. The declarations of parts 1-3 are tested on their
own too, so keep their exact names and signatures. Invalid arguments throw `IllegalArgumentException`.

## Part 1

Implement `fun parseIsoDuration(s: String): Long` (seconds) and `fun formatIsoDuration(seconds: Long): String`.

- Accepted forms: `P<n>W` alone, or `P[<n>D][T[<n>H][<n>M][<n>S]]` with the components in this order, each at most
  once. Every `<n>` is one or more ASCII digits (no sign, no fraction). At least one component is required, and a
  `T` must be followed by at least one of H, M, S. Letters are uppercase only. Anything else (`P`, `PT`, `P1H`,
  `PT1D`, `P1W2D`, `p1d`, `PT1.5S`, `P-1D`, ...) throws. W is 7 days, D 24 hours.
- `formatIsoDuration` gives the canonical form: days, then `T` with hours, minutes and seconds, omitting zero
  components and `T` when it has none, e.g. `90061` -> `P1DT1H1M1S`, `86400` -> `P1D`, `5400` -> `PT1H30M`,
  `0` -> `PT0S`. Weeks are never used. A negative argument throws.

## Part 2

```kotlin
class IntervalSet {
    fun add(start: Long, end: Long)
    fun remove(start: Long, end: Long)
    operator fun contains(x: Long): Boolean
    fun overlaps(start: Long, end: Long): Boolean
    fun intervals(): List<Pair<Long, Long>>
    val total: Long
    fun gaps(from: Long, to: Long): List<Pair<Long, Long>>
}
```

A set of numbers kept as half-open intervals `[start, end)`.
- `add`, `remove` and `overlaps` require `start < end`, else throw. `add` joins overlapping and touching intervals
  (`[1,3)` and `[3,5)` become `[1,5)`); `remove` may split an interval.
- `intervals()` returns the disjoint intervals in ascending order as `start to end`; `total` is their summed
  length. `overlaps` is true when some number lies in both the set and `[start, end)`.
- `gaps(from, to)` returns the maximal parts of `[from, to)` not in the set, ascending; `from > to` throws, and
  `from == to` gives an empty list.

## Part 3

```kotlin
class TokenBucket(val capacity: Int, val refillMillis: Long, private val clock: () -> Long) {
    fun tryAcquire(n: Int = 1): Boolean
    fun available(): Int
}
```

A rate limiter with an integer token count. `capacity < 1` or `refillMillis < 1` throws.
- The bucket starts full; its refill reference time `t0` is `clock()` at construction.
- Every call to `tryAcquire` or `available` first refills: with `now = clock()`, let
  `k = (now - t0) / refillMillis` (integer division); add `k` tokens and advance `t0` by `k * refillMillis`. If the
  bucket is then full (tokens >= capacity), set the tokens to `capacity` and `t0 = now`.
- `tryAcquire(n)` throws if `n < 1` or `n > capacity`. If at least `n` tokens are available it takes them and
  returns true; otherwise it takes nothing and returns false. `available()` returns the token count.

## Part 4: `BookingSystem`

```kotlin
sealed class BookingResult {
    data class Booked(val id: Int) : BookingResult()
    data class Conflict(val withIds: List<Int>) : BookingResult()
    object RateLimited : BookingResult()
    data class Invalid(val reason: String) : BookingResult()
}

class BookingSystem(private val clock: () -> Long) {
    fun book(user: String, room: String, start: Long, duration: String): BookingResult
    fun cancel(user: String, id: Int): Boolean
    fun bookings(room: String): List<Triple<Int, Long, Long>>
    fun free(room: String, from: Long, to: Long): List<Pair<Long, Long>>
}
```

Built on the parts above. Times `start`, `from` and `to` are epoch seconds; `clock` gives milliseconds and is only
used for rate limiting.
- `book` checks, in this order:
  1. `duration` must parse (part 1) to more than 0 and at most one day, else `Invalid("duration")`.
  2. The user's `TokenBucket` (part 3; created on the user's first call that gets here, capacity 3, one token per
     60 000 ms) must give one token, else `RateLimited`. Calls that stop at step 1 use no token.
  3. The booking `[start, start + seconds)` must not overlap an existing booking of that room (one `IntervalSet` of
     part 2 per room), else `Conflict` with the ids of all overlapping bookings, ascending. A conflict still uses
     the token.
  4. Otherwise it is stored and gets the next id (1, 2, 3, ... across all rooms, only successful bookings count):
     `Booked(id)`.
- `cancel(user, id)` removes the booking and returns true only if it exists and belongs to `user`; otherwise it
  returns false and changes nothing. A cancelled id is never reused.
- `bookings(room)` lists the room's bookings as `Triple(id, start, end)` ordered by `start` (empty for an unknown
  room). `free(room, from, to)` returns the room's `gaps(from, to)` (part 2); for an unknown room the whole range,
  with the same argument checks.
````

## What a correct result looks like

- The reply is one fenced code block with the whole `solution.kt`.
- Put it in a folder with the files below and run `bash test.sh`.
- Pass: the last line is `19/19 passed` and the exit code is 0 (the reference solution prints exactly that).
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
- [ff-study.md › Step 3: FF smoke on the DeepSeek setups, seed 1](../ff-study.md#step-3-ff-smoke-on-the-deepseek-setups-seed-1)
- [ff-study.md › Seed 2 on the 12 joined tasks](../ff-study.md#seed-2-on-the-12-joined-tasks)
- [hosted-compare.md › Per task](../hosted-compare.md#per-task)
- [joined-failures.md › Inventory](../joined-failures.md#inventory)
- [joined-failures.md › Classes](../joined-failures.md#classes)
- [joined-failures.md › Hidden tests against the task text](../joined-failures.md#hidden-tests-against-the-task-text)
- [joined-failures.md › Minimal fixes](../joined-failures.md#minimal-fixes)
- [joined-failures.md › Changed rows](../joined-failures.md#changed-rows)
- [pair-eval-report.md › Joined tasks 2, seed 1 (Nov 26-27)](../pair-eval-report.md#joined-tasks-2-seed-1-nov-26-27)
- [rounds-study.md › Task by task](../rounds-study.md#task-by-task)
- [rounds-study.md › What kind of failure the new rounds fixed](../rounds-study.md#what-kind-of-failure-the-new-rounds-fixed)
- [rounds-study.md › Keep-best guard](../rounds-study.md#keep-best-guard)
- [rounds-study.md › No-progress stop (replay, Dec 13)](../rounds-study.md#no-progress-stop-replay-dec-13)
- [rounds-study.md › Token confidence (log-probabilities)](../rounds-study.md#token-confidence-log-probabilities)
- [rounds-study.md › A2: only half of the tests as feedback](../rounds-study.md#a2-only-half-of-the-tests-as-feedback)

## Test file `Test.kt`

```kotlin
class FakeClock(var now: Long = 1_000_000L) {
    val fn: () -> Long = { now }
}

fun main() {
    // --- duration
    check("parse forms") {
        eq(86400L, parseIsoDuration("P1D"))
        eq(3600L, parseIsoDuration("PT1H"))
        eq(90061L, parseIsoDuration("P1DT1H1M1S"))
        eq(5400L, parseIsoDuration("PT90M"))
        eq(1209600L, parseIsoDuration("P2W"))
        eq(0L, parseIsoDuration("PT0S"))
        eq(3601L, parseIsoDuration("PT1H1S"))
        eq(86460L, parseIsoDuration("P1DT1M"))
        eq(7L, parseIsoDuration("PT007S"))
    }
    check("parse invalid") {
        for (s in listOf("", "P", "PT", "P1H", "PT1D", "P1W2D", "P1WT1H", "p1d", "PT1.5S", "P-1D", "P1D1D", "PT1M1H",
                "1D", "P1DT", "PT1H ", " PT1H", "P1Y", "PT+1S", "P1DT1S1M")) {
            throws<IllegalArgumentException> { parseIsoDuration(s) }
        }
    }
    check("format") {
        eq("P1DT1H1M1S", formatIsoDuration(90061))
        eq("P1D", formatIsoDuration(86400))
        eq("PT1H30M", formatIsoDuration(5400))
        eq("PT0S", formatIsoDuration(0))
        eq("PT59S", formatIsoDuration(59))
        eq("P14D", formatIsoDuration(1209600))
        eq("P2DT5S", formatIsoDuration(172805))
        throws<IllegalArgumentException> { formatIsoDuration(-1) }
    }
    check("roundtrip") {
        for (n in listOf(1L, 60L, 61L, 3599L, 3600L, 86399L, 86401L, 999999L)) eq(n, parseIsoDuration(formatIsoDuration(n)))
    }

    // --- intervals
    check("add merges overlapping and touching") {
        val s = IntervalSet()
        s.add(10, 20); s.add(30, 40); s.add(20, 25); s.add(5, 8)
        eq(listOf(5L to 8L, 10L to 25L, 30L to 40L), s.intervals())
        s.add(7, 31)
        eq(listOf(5L to 40L), s.intervals())
        eq(35L, s.total)
        s.add(1, 2); s.add(0, 100)
        eq(listOf(0L to 100L), s.intervals())
    }
    check("remove splits") {
        val s = IntervalSet()
        s.add(0, 100)
        s.remove(10, 20)
        eq(listOf(0L to 10L, 20L to 100L), s.intervals())
        s.remove(5, 30); s.remove(90, 200); s.remove(-5, 1)
        eq(listOf(1L to 5L, 30L to 90L), s.intervals())
        s.remove(200, 300)
        eq(64L, s.total)
        s.remove(0, 1000)
        eq(emptyList<Pair<Long, Long>>(), s.intervals()); eq(0L, s.total)
    }
    check("contains and overlaps are half-open") {
        val s = IntervalSet()
        s.add(10, 20)
        eq(true, 10L in s); eq(true, 19L in s); eq(false, 20L in s); eq(false, 9L in s)
        eq(false, s.overlaps(20, 30)); eq(false, s.overlaps(0, 10)); eq(true, s.overlaps(19, 21))
        eq(true, s.overlaps(0, 11)); eq(true, s.overlaps(12, 13)); eq(true, s.overlaps(0, 100))
        s.add(30, 40)
        eq(false, s.overlaps(20, 30)); eq(true, s.overlaps(20, 31))
    }
    check("gaps") {
        val s = IntervalSet()
        s.add(10, 20); s.add(30, 40)
        eq(listOf(0L to 10L, 20L to 30L, 40L to 50L), s.gaps(0, 50))
        eq(listOf(20L to 30L), s.gaps(15, 35))
        eq(emptyList<Pair<Long, Long>>(), s.gaps(12, 18))
        eq(emptyList<Pair<Long, Long>>(), s.gaps(5, 5))
        eq(listOf(22L to 25L), s.gaps(22, 25))
        eq(listOf(40L to 41L), s.gaps(30, 41))
        throws<IllegalArgumentException> { s.gaps(5, 4) }
    }
    check("interval argument checks") {
        val s = IntervalSet()
        throws<IllegalArgumentException> { s.add(5, 5) }
        throws<IllegalArgumentException> { s.remove(6, 5) }
        throws<IllegalArgumentException> { s.overlaps(1, 1) }
    }

    // --- token bucket
    check("bucket basics") {
        val c = FakeClock()
        val b = TokenBucket(3, 1000, c.fn)
        eq(3, b.available())
        eq(true, b.tryAcquire()); eq(true, b.tryAcquire(2)); eq(false, b.tryAcquire())
        c.now += 999; eq(0, b.available())
        c.now += 1; eq(1, b.available())
        c.now += 2500; eq(3, b.available())
    }
    check("bucket keeps partial progress") {
        val c = FakeClock()
        val b = TokenBucket(5, 1000, c.fn)
        eq(true, b.tryAcquire(5))
        c.now += 1500; eq(1, b.available())
        c.now += 500; eq(2, b.available())
        c.now += 700; eq(true, b.tryAcquire(2)); eq(false, b.tryAcquire())
        c.now += 300; eq(1, b.available())
    }
    check("bucket full resets reference") {
        val c = FakeClock()
        val b = TokenBucket(2, 1000, c.fn)
        c.now += 10_500
        eq(true, b.tryAcquire())
        c.now += 600
        // the bucket was full at the last call: t0 moved to that call, so 600 ms are not enough
        eq(1, b.available())
        c.now += 400; eq(2, b.available())
    }
    check("bucket failed acquire takes nothing") {
        val c = FakeClock()
        val b = TokenBucket(3, 100, c.fn)
        eq(true, b.tryAcquire(2)); eq(false, b.tryAcquire(2)); eq(1, b.available())
        c.now += 100; eq(true, b.tryAcquire(2)); eq(0, b.available())
    }
    check("bucket argument checks") {
        val c = FakeClock()
        throws<IllegalArgumentException> { TokenBucket(0, 100, c.fn) }
        throws<IllegalArgumentException> { TokenBucket(1, 0, c.fn) }
        val b = TokenBucket(2, 100, c.fn)
        throws<IllegalArgumentException> { b.tryAcquire(0) }
        throws<IllegalArgumentException> { b.tryAcquire(3) }
        eq(2, b.available())
    }

    // --- integration
    val h = 3600L
    check("book and conflict") {
        val c = FakeClock()
        val sys = BookingSystem(c.fn)
        eq(BookingResult.Booked(1), sys.book("ann", "blue", 10 * h, "PT1H"))
        eq(BookingResult.Booked(2), sys.book("bob", "blue", 11 * h, "PT30M"))
        eq(BookingResult.Booked(3), sys.book("bob", "red", 10 * h, "PT2H"))
        eq(BookingResult.Conflict(listOf(1, 2)), sys.book("cy", "blue", 10 * h + 1800, "PT1H"))
        eq(BookingResult.Booked(4), sys.book("cy", "blue", 11 * h + 1800, "PT15M"))
        eq(listOf(Triple(1, 10 * h, 11 * h), Triple(2, 11 * h, 11 * h + 1800), Triple(4, 11 * h + 1800, 11 * h + 2700)),
            sys.bookings("blue"))
        eq(emptyList<Triple<Int, Long, Long>>(), sys.bookings("green"))
    }
    check("invalid durations use no token") {
        val c = FakeClock()
        val sys = BookingSystem(c.fn)
        for (d in listOf("PT0S", "P1DT1S", "P1W", "bogus", "PT", "P2D")) eq(BookingResult.Invalid("duration"), sys.book("ann", "r", 0, d))
        eq(BookingResult.Booked(1), sys.book("ann", "r", 0, "P1D"))
        eq(BookingResult.Booked(2), sys.book("ann", "r", 86400, "PT86400S"))
        eq(BookingResult.Booked(3), sys.book("ann", "r", 2 * 86400, "PT1S"))
        eq(BookingResult.RateLimited, sys.book("ann", "r", 5 * 86400, "PT1S"))
    }
    check("rate limit per user, conflicts use tokens") {
        val c = FakeClock()
        val sys = BookingSystem(c.fn)
        eq(BookingResult.Booked(1), sys.book("ann", "r", 0, "PT1H"))
        eq(BookingResult.Conflict(listOf(1)), sys.book("ann", "r", 0, "PT1H"))
        eq(BookingResult.Conflict(listOf(1)), sys.book("ann", "r", 1800, "PT1H"))
        eq(BookingResult.RateLimited, sys.book("ann", "r", 5 * h, "PT1H"))
        eq(BookingResult.Booked(2), sys.book("bob", "r", 5 * h, "PT1H"))
        c.now += 59_999
        eq(BookingResult.RateLimited, sys.book("ann", "r", 7 * h, "PT1H"))
        c.now += 1
        eq(BookingResult.Booked(3), sys.book("ann", "r", 7 * h, "PT1H"))
        eq(BookingResult.RateLimited, sys.book("ann", "r", 9 * h, "PT1H"))
    }
    check("cancel and free") {
        val c = FakeClock()
        val sys = BookingSystem(c.fn)
        sys.book("ann", "r", 10 * h, "PT1H"); sys.book("bob", "r", 11 * h, "PT1H"); sys.book("ann", "r", 14 * h, "PT2H")
        eq(listOf(8 * h to 10 * h, 12 * h to 14 * h, 16 * h to 18 * h), sys.free("r", 8 * h, 18 * h))
        eq(false, sys.cancel("ann", 2)); eq(false, sys.cancel("ann", 99))
        eq(true, sys.cancel("bob", 2)); eq(false, sys.cancel("bob", 2))
        eq(listOf(8 * h to 10 * h, 11 * h to 14 * h, 16 * h to 18 * h), sys.free("r", 8 * h, 18 * h))
        eq(listOf(Triple(1, 10 * h, 11 * h), Triple(3, 14 * h, 16 * h)), sys.bookings("r"))
        c.now += 120_000
        eq(BookingResult.Booked(4), sys.book("cy", "r", 11 * h, "PT2H"))
        eq(listOf(10 * h to 13 * h), listOf(sys.bookings("r")[0].second to sys.bookings("r")[1].third))
        eq(listOf(0L to 5L), sys.free("unknown", 0, 5))
        throws<IllegalArgumentException> { sys.free("unknown", 5, 0) }
        throws<IllegalArgumentException> { sys.free("r", 5, 0) }
    }
    check("cancel keeps neighbours booked") {
        val c = FakeClock()
        val sys = BookingSystem(c.fn)
        sys.book("ann", "r", 0, "PT1H"); sys.book("ann", "r", h, "PT1H"); sys.book("ann", "r", 2 * h, "PT1H")
        eq(true, sys.cancel("ann", 2))
        eq(listOf(h to 2 * h), sys.free("r", 0, 3 * h))
        eq(BookingResult.Conflict(listOf(1, 3)), sys.book("bob", "r", h - 1, "PT1H2S"))
        eq(BookingResult.Booked(4), sys.book("bob", "r", h, "PT1H"))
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
