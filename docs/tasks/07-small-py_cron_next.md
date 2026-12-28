# 07. py_cron_next

Set: 29 small tasks. Language: python. The model writes one file: `solution.py`.

## Prompt

System message:

```
You are an expert software engineer. Reply with the complete contents of the requested file in a single fenced code block. Do not omit any part of the file.
```

User message (the task text, exactly as the model gets it; a `\n` in the task file is a real line break here too):

```markdown
Implement `next_fire(expr: str, after: datetime.datetime) -> datetime.datetime` for standard 5-field cron
expressions: `minute hour day-of-month month day-of-week`.

Field rules:
- minute 0-59, hour 0-23, day-of-month 1-31, month 1-12, day-of-week 0-7 (0 and 7 are both Sunday).
- Each field is a comma-separated list of items. An item is `*`, a number `N`, a range `A-B`, or any of those
  followed by `/S` (step). `*/S` steps over the whole field range; `A/S` means from A to the field maximum.
- Month names `JAN`..`DEC` and day names `SUN`..`SAT` are accepted case-insensitively, also inside ranges.
- Day matching follows Vixie cron: if both day-of-month and day-of-week are restricted (neither field is
  exactly `*`), a day matches when EITHER matches. Otherwise both must match (a `*` always matches).
- Return the earliest datetime strictly after `after` (seconds and microseconds of the result are 0) that matches.
  `after` is naive. Never return `after` itself even if it matches exactly on a whole minute.
- Raise `ValueError` for a wrong field count, out-of-range values, a range with A > B, a zero step, or unknown
  names. If no time matches within the next 5 years (e.g. `0 0 30 2 *`), raise `ValueError`.
```

## What a correct result looks like

- The reply is one fenced code block with the whole `solution.py`.
- Put it in a folder with the files below and run `python3 -s -E test.py`.
- Pass: the last line is `11/11 passed` and the exit code is 0 (the reference solution prints exactly that).
- Fail: any `FAIL <name>` line, a lower count, or a compile error. The FAIL line names the check and shows expected vs actual.
- The tests below hold the exact expected values: a few `check`/`assert`/`eq` lines are enough to spot-check a reply by hand.

## How to check

```bash
mkdir check && cd check
# save the model's code as solution.py
# save from this card: test.py, _runner.py
python3 -s -E test.py
```

## Results that mention this task

- [config-study.md › Summary](../config-study.md#summary)
- [config-study.md › Per-task discrimination, 29 tasks](../config-study.md#per-task-discrimination-29-tasks)
- [ff-study.md › Smoke follow-up](../ff-study.md#smoke-follow-up)
- [hosted-compare.md › Per task](../hosted-compare.md#per-task)
- [pair-eval-report.md › Per task](../pair-eval-report.md#per-task)

## Test file `test.py`

```python
from datetime import datetime as D
from solution import next_fire


def raises(expr, after=D(2026, 1, 1)):
    try:
        next_fire(expr, after)
    except ValueError:
        return
    raise AssertionError(f"no ValueError for {expr!r}")


def test_every_minute():
    assert next_fire("* * * * *", D(2026, 3, 1, 10, 5, 30)) == D(2026, 3, 1, 10, 6)
    assert next_fire("* * * * *", D(2026, 3, 1, 10, 5)) == D(2026, 3, 1, 10, 6)


def test_rollover_year():
    assert next_fire("0 0 1 1 *", D(2026, 12, 31, 23, 59)) == D(2027, 1, 1)


def test_steps_and_lists():
    assert next_fire("*/15 9-17 * * *", D(2026, 5, 4, 17, 46)) == D(2026, 5, 5, 9, 0)
    assert next_fire("5,35 */6 * * *", D(2026, 5, 4, 6, 35)) == D(2026, 5, 4, 12, 5)
    assert next_fire("10/20 * * * *", D(2026, 5, 4, 6, 51)) == D(2026, 5, 4, 7, 10)
    assert next_fire("0 1-10/3 * * *", D(2026, 5, 4, 7, 0)) == D(2026, 5, 4, 10, 0)


def test_names():
    assert next_fire("0 12 * feb MON", D(2026, 1, 1)) == D(2026, 2, 2, 12)
    assert next_fire("0 0 * * mon-WED", D(2026, 5, 7)) == D(2026, 5, 11)
    assert next_fire("0 0 1 JUN-aug *", D(2026, 8, 2)) == D(2027, 6, 1)


def test_sunday_7():
    assert next_fire("30 8 * * 7", D(2026, 5, 4)) == D(2026, 5, 10, 8, 30)
    assert next_fire("30 8 * * 0", D(2026, 5, 4)) == D(2026, 5, 10, 8, 30)
    assert next_fire("0 0 * * 5-7", D(2026, 5, 4)) == D(2026, 5, 8)


def test_dom_dow_or():
    # 2026-05-04 is a Monday; the 13th or any Friday
    assert next_fire("0 0 13 * 5", D(2026, 5, 4)) == D(2026, 5, 8)
    assert next_fire("0 0 13 * 5", D(2026, 5, 9)) == D(2026, 5, 13)


def test_dom_restricted_dow_star():
    assert next_fire("0 0 31 * *", D(2026, 4, 1)) == D(2026, 5, 31)


def test_dow_step_restricts():
    # */2 on day-of-week is a restriction, so OR semantics with dom apply
    assert next_fire("0 0 1 * */2", D(2026, 5, 4, 1)) == D(2026, 5, 5)


def test_leap_day():
    assert next_fire("0 0 29 2 *", D(2026, 3, 1)) == D(2028, 2, 29)


def test_impossible():
    raises("0 0 30 2 *")


def test_errors():
    for e in ["* * * *", "60 * * * *", "* 24 * * *", "* * 0 * *", "* * * 13 *", "* * * * 8",
              "5-1 * * * *", "*/0 * * * *", "* * * FOO *", "a * * * *", "1,,2 * * * *"]:
        raises(e)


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
