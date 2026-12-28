# 15. py_fix_merge_intervals

Set: 29 small tasks. Language: python. The model writes one file: `intervals.py`.

## Prompt

System message:

```
You are an expert software engineer. Reply with the complete contents of the requested file in a single fenced code block. Do not omit any part of the file.
```

User message (the task text, exactly as the model gets it; a `\n` in the task file is a real line break here too):

````markdown
This module is used by a calendar service. Users report wrong free/busy results. Find and fix all bugs; keep
the public API (`IntervalSet` with `add`, `remove`, `contains`, `free`, `__iter__`, `__len__`) and semantics:
intervals are half-open `[start, end)` of ints, stored merged (touching intervals like [1,3) and [3,5) merge into
[1,5)) and sorted. Empty intervals (start >= end) are ignored by `add` and `remove`. `free(lo, hi)` returns the gaps
inside `[lo, hi)` not covered by the set, as a list of tuples. `len()` is the number of stored intervals.

```python
import bisect


class IntervalSet:
    def __init__(self, intervals=()):
        self._iv = []
        for s, e in intervals:
            self.add(s, e)

    def add(self, start, end):
        if start > end:
            return
        i = bisect.bisect_left(self._iv, (start, end))
        if i > 0 and self._iv[i - 1][1] > start:
            i -= 1
        j = i
        while j < len(self._iv) and self._iv[j][0] < end:
            start = min(start, self._iv[j][0])
            end = max(end, self._iv[j][1])
            j += 1
        self._iv[i:j] = [(start, end)]

    def remove(self, start, end):
        out = []
        for s, e in self._iv:
            if e <= start or s >= end:
                out.append((s, e))
                continue
            if s < start:
                out.append((s, start))
            if e > end:
                out.append((end, e))
        self._iv = out

    def contains(self, x):
        i = bisect.bisect_left(self._iv, (x, x))
        return i < len(self._iv) and self._iv[i][0] <= x < self._iv[i][1]

    def free(self, lo, hi):
        gaps = []
        cur = lo
        for s, e in self._iv:
            if s > cur:
                gaps.append((cur, s))
            cur = max(cur, e)
        if cur < hi:
            gaps.append((cur, hi))
        return gaps

    def __iter__(self):
        return iter(self._iv)

    def __len__(self):
        return len(self._iv)
```
````

## What a correct result looks like

- The reply is one fenced code block with the whole `intervals.py`.
- Put it in a folder with the files below and run `python3 -s -E test.py`.
- Pass: the last line is `5/5 passed` and the exit code is 0 (the reference solution prints exactly that).
- Fail: any `FAIL <name>` line, a lower count, or a compile error. The FAIL line names the check and shows expected vs actual.
- The tests below hold the exact expected values: a few `check`/`assert`/`eq` lines are enough to spot-check a reply by hand.

## How to check

```bash
mkdir check && cd check
# save the model's code as intervals.py
# save from this card: test.py, _runner.py
python3 -s -E test.py
```

## Results that mention this task

- [config-study.md › Per-task discrimination, 29 tasks](../config-study.md#per-task-discrimination-29-tasks)
- [ff-study.md › Smoke follow-up](../ff-study.md#smoke-follow-up)
- [hosted-compare.md › Per task](../hosted-compare.md#per-task)
- [pair-eval-report.md › Per task](../pair-eval-report.md#per-task)
- [pair-eval-report.md › Hidden-test audit (Nov 26)](../pair-eval-report.md#hidden-test-audit-nov-26)

## Test file `test.py`

```python
import random

from intervals import IntervalSet


def brute(ops, lo, hi):
    cov = set()
    for op, s, e in ops:
        if op == "add":
            cov |= set(range(s, e))
        else:
            cov -= set(range(s, e))
    return cov


def runs(points):
    out = []
    for p in sorted(points):
        if out and out[-1][1] == p:
            out[-1][1] = p + 1
        else:
            out.append([p, p + 1])
    return [tuple(r) for r in out]


def test_touching_merge():
    s = IntervalSet([(1, 3), (3, 5)])
    assert list(s) == [(1, 5)]
    s.add(5, 7)
    assert list(s) == [(1, 7)]
    s.add(0, 1)
    assert list(s) == [(0, 7)]


def test_empty_ignored():
    s = IntervalSet([(1, 3)])
    s.add(5, 5)
    s.add(9, 2)
    assert list(s) == [(1, 3)]
    s.remove(2, 2)
    assert list(s) == [(1, 3)]


def test_contains():
    s = IntervalSet([(1, 3), (10, 20)])
    assert s.contains(1) and s.contains(2) and not s.contains(3)
    assert s.contains(10) and s.contains(19) and not s.contains(20) and not s.contains(0)


def test_free_clipped():
    s = IntervalSet([(0, 5), (8, 10), (20, 30)])
    assert s.free(3, 25) == [(5, 8), (10, 20)]
    assert s.free(-5, 2) == [(-5, 0)]
    assert s.free(11, 15) == [(11, 15)]
    assert s.free(21, 25) == []
    assert s.free(30, 30) == []


def test_random_against_bruteforce():
    rng = random.Random(7)
    for _ in range(300):
        s = IntervalSet()
        ops = []
        for _ in range(rng.randint(1, 12)):
            a, b = rng.randint(0, 40), rng.randint(0, 40)
            op = rng.choice(["add", "add", "remove"])
            getattr(s, op)(a, b)
            ops.append((op, a, b))
        cov = brute(ops, 0, 40)
        assert list(s) == runs(cov), (ops, list(s))
        assert len(s) == len(runs(cov))
        for x in range(-1, 42):
            assert s.contains(x) == (x in cov), (ops, x)
        lo, hi = sorted((rng.randint(-2, 42), rng.randint(-2, 42)))
        assert s.free(lo, hi) == runs(set(range(lo, hi)) - cov), (ops, lo, hi)


from _runner import main
main(globals())
```

## Helper `_runner.py`

```python
import os
import sys
import traceback


def main(namespace):
    tests = [(name, fn) for name, fn in namespace.items() if name.startswith("test_") and callable(fn)]
    if os.environ.get("CE_TESTS_ONLY"):
        with open(os.environ["CE_TESTS_ONLY"]) as f:
            only = set(f.read().splitlines())
        tests = [(name, fn) for name, fn in tests if name in only]
    report = open(os.environ["CE_TEST_REPORT"], "a") if os.environ.get("CE_TEST_REPORT") else None
    failed = 0
    for name, fn in tests:
        try:
            fn()
            ok = True
        except Exception:
            ok = False
            failed += 1
            tb = traceback.format_exc().strip().splitlines()
            print(f"FAIL {name}: " + "\n  ".join(tb[-4:]))
        if report:
            report.write(f"{'PASS' if ok else 'FAIL'}\t{name}\t0\n")
            report.flush()
    print(f"{len(tests) - failed}/{len(tests)} passed")
    sys.exit(1 if failed else 0)
```
