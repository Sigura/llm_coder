# 33. py_scheduler

Set: 12 joined tasks. Language: python. The model writes one file: `solution.py`.

## Prompt

System message:

```
You are an expert software engineer. Reply with the complete contents of the requested file in a single fenced code block. Do not omit any part of the file.
```

User message (the task text, exactly as the model gets it; a `\n` in the task file is a real line break here too):

```markdown
Write one Python module that implements a small job scheduler. It consists of four parts; implement all of them
in the same file. The functions of parts 1-3 are tested on their own too, so keep their exact names and
signatures.

## Part 1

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

## Part 2

Implement two functions for human-readable durations.

`parse_duration(s: str) -> int` returns seconds. Input is one or more `<integer><unit>` parts with units `d`, `h`, `m`,
`s` (in that order, each at most once, case-insensitive), optionally separated by single spaces, e.g. `1h30m`,
`2d 4h`, `90s`, `0s`. Values may exceed the next unit (`90m` is valid). Raise `ValueError` for empty input, unknown
units, wrong order, repeated units, missing numbers, or other characters.

`format_duration(seconds: int) -> str` is the inverse in canonical form: largest units first, zero parts omitted, no
spaces, e.g. `5400` -> `1h30m`, `0` -> `0s`, `86461` -> `1d1m1s`. Negative input raises `ValueError`.

## Part 3

Implement `merge(base: dict, *overrides: dict) -> dict`, a deep merge for configuration layers (later wins).

- Dicts are merged recursively. Any other value in an override replaces the base value (lists are replaced, not
  concatenated).
- A key whose override value is `None` deletes that key from the result.
- A key ending in `+` appends: `{"plugins+": ["x"]}` appends the items to the base list `plugins` (missing base ->
  new list). If the base value exists and is not a list, raise `TypeError`. The `+` key itself never appears in
  the result.
- Inputs must not be mutated, and the result must not share mutable dicts/lists with the inputs (a deep copy).

## Part 4: `plan_runs`

Implement `plan_runs(after: datetime.datetime, horizon: str, base: dict, *overrides: dict) -> list[str]` using the
functions above.

- The configuration is `merge(base, *overrides)`. Its key `jobs` (missing -> no jobs) maps job names to dicts with:
  `cron` (required cron expression), `timeout` (duration string, default `"1h"`), `enabled` (bool, default `True`).
  A job entry that is not a dict, a missing `cron`, or an `enabled` that is not a bool raises `ValueError`.
- `horizon` is a duration string (`parse_duration`). Return every fire time `t` of every enabled job with
  `after < t <= after + horizon`, as strings `"YYYY-MM-DD HH:MM <name> <timeout>"`, where `<timeout>` is the job's
  timeout in canonical form (`format_duration(parse_duration(timeout))`, so `"90m"` becomes `"1h30m"`).
- Sort by time, then by job name. Invalid cron expressions or durations raise `ValueError` (also for disabled jobs).

Environment: Python 3.15 (CPython).
```

## What a correct result looks like

- The reply is one fenced code block with the whole `solution.py`.
- Put it in a folder with the files below and run `python3 -s -E test.py`.
- Pass: the last line is `28/28 passed` and the exit code is 0 (the reference solution prints exactly that).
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

- [config-study.md › Per-task discrimination, 12 joined tasks](../config-study.md#per-task-discrimination-12-joined-tasks)
- [ff-study.md › Step 3: FF smoke on the DeepSeek setups, seed 1](../ff-study.md#step-3-ff-smoke-on-the-deepseek-setups-seed-1)
- [ff-study.md › Seed 2 on the 12 joined tasks](../ff-study.md#seed-2-on-the-12-joined-tasks)
- [hosted-compare.md › Per task](../hosted-compare.md#per-task)
- [joined-failures.md › Inventory](../joined-failures.md#inventory)
- [joined-failures.md › Hidden tests against the task text](../joined-failures.md#hidden-tests-against-the-task-text)
- [pair-eval-report.md › Joined tasks, seed 1 (Nov 26)](../pair-eval-report.md#joined-tasks-seed-1-nov-26)
- [rounds-study.md › Task by task](../rounds-study.md#task-by-task)
- [rounds-study.md › What kind of failure the new rounds fixed](../rounds-study.md#what-kind-of-failure-the-new-rounds-fixed)
- [rounds-study.md › A3: pointing the model at its least confident lines](../rounds-study.md#a3-pointing-the-model-at-its-least-confident-lines)
- [rounds-study.md › C1-C5: loop experiments (done, Dec 13-15)](../rounds-study.md#c1-c5-loop-experiments-done-dec-13-15)

## Test file `test.py`

```python
from datetime import datetime as D

from solution import format_duration, merge, next_fire, parse_duration, plan_runs
import copy


# --- py_cron_next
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


# --- py_e_duration
def raises_duration(s):
    try:
        parse_duration(s)
    except ValueError:
        return
    raise AssertionError(f"accepted {s!r}")


def test_parse():
    assert parse_duration("1h30m") == 5400
    assert parse_duration("2d 4h") == 187200
    assert parse_duration("90s") == 90
    assert parse_duration("0s") == 0
    assert parse_duration("90m") == 5400
    assert parse_duration("1D2H3M4S") == 93784


def test_parse_errors():
    for s in ["", "1x", "30m1h", "1h1h", "h", "1.5h", "1h  2m", " 1h", "1h-2m", "10"]:
        raises_duration(s)


def test_format():
    assert format_duration(5400) == "1h30m"
    assert format_duration(0) == "0s"
    assert format_duration(86461) == "1d1m1s"
    assert format_duration(59) == "59s"
    assert format_duration(172800) == "2d"


def test_roundtrip():
    for n in [0, 1, 59, 60, 61, 3599, 3600, 86399, 86400, 1234567]:
        assert parse_duration(format_duration(n)) == n


def test_format_negative():
    try:
        format_duration(-1)
    except ValueError:
        return
    raise AssertionError("negative accepted")


# --- py_e_config_merge
BASE = {"db": {"host": "localhost", "port": 5432, "opts": {"ssl": False}}, "plugins": ["a"], "debug": True}


def test_deep_merge():
    r = merge(BASE, {"db": {"port": 6543, "opts": {"ssl": True}}})
    assert r == {"db": {"host": "localhost", "port": 6543, "opts": {"ssl": True}}, "plugins": ["a"], "debug": True}


def test_replace_list_and_scalar_with_dict():
    r = merge(BASE, {"plugins": ["b"], "debug": {"level": 2}})
    assert r["plugins"] == ["b"] and r["debug"] == {"level": 2}


def test_delete():
    r = merge(BASE, {"debug": None, "db": {"opts": None}})
    assert "debug" not in r and r["db"] == {"host": "localhost", "port": 5432}


def test_append():
    r = merge(BASE, {"plugins+": ["b"]}, {"plugins+": ["c"], "extra+": [1]})
    assert r["plugins"] == ["a", "b", "c"] and r["extra"] == [1]
    assert "plugins+" not in r and "extra+" not in r


def test_append_type_error():
    try:
        merge(BASE, {"debug+": [1]})
    except TypeError:
        return
    raise AssertionError("expected TypeError")


def test_no_mutation_no_sharing():
    snap = copy.deepcopy(BASE)
    over = {"db": {"opts": {"x": [1]}}}
    r = merge(BASE, over)
    assert BASE == snap
    r["db"]["opts"]["x"].append(2)
    r["plugins"].append("z")
    assert over == {"db": {"opts": {"x": [1]}}} and BASE == snap


def test_no_overrides():
    r = merge(BASE)
    assert r == BASE and r is not BASE and r["db"] is not BASE["db"]


# --- integration
JOBS = {"jobs": {"backup": {"cron": "0 2 * * *", "timeout": "90m"}, "ping": {"cron": "*/30 * * * *"}}}


def test_plan_basic():
    assert plan_runs(D(2026, 5, 4, 1, 10), "1h", JOBS) == [
        "2026-05-04 01:30 ping 1h", "2026-05-04 02:00 backup 1h30m", "2026-05-04 02:00 ping 1h"]


def test_plan_horizon_inclusive_after_exclusive():
    assert plan_runs(D(2026, 5, 4, 1, 30), "30m", JOBS) == ["2026-05-04 02:00 backup 1h30m", "2026-05-04 02:00 ping 1h"]
    assert plan_runs(D(2026, 5, 4, 1, 30), "29m", JOBS) == []


def test_plan_overrides():
    over = {"jobs": {"ping": {"enabled": False}, "report": {"cron": "15 2 * * MON", "timeout": "1d 30s"}}}
    assert plan_runs(D(2026, 5, 4, 1, 59), "20m", JOBS, over) == [
        "2026-05-04 02:00 backup 1h30m", "2026-05-04 02:15 report 1d30s"]
    over2 = {"jobs": {"backup": None}}
    assert plan_runs(D(2026, 5, 4, 1, 59), "2m", JOBS, over2) == ["2026-05-04 02:00 ping 1h"]
    assert JOBS["jobs"]["ping"] == {"cron": "*/30 * * * *"}


def test_plan_long_horizon():
    r = plan_runs(D(2026, 5, 4), "2d", {"jobs": {"a": {"cron": "0 0 * * *"}}})
    assert r == ["2026-05-05 00:00 a 1h", "2026-05-06 00:00 a 1h"]
    assert plan_runs(D(2026, 5, 4), "0s", JOBS) == []
    assert plan_runs(D(2026, 5, 4), "1d", {}) == []


def test_plan_errors():
    for cfg, horizon in [({"jobs": {"x": {"timeout": "1h"}}}, "1h"), ({"jobs": {"x": "0 * * * *"}}, "1h"),
                         ({"jobs": {"x": {"cron": "0 * * *"}}}, "1h"), (JOBS, "1 h"),
                         ({"jobs": {"x": {"cron": "0 * * * *", "timeout": "5x"}}}, "1h"),
                         ({"jobs": {"x": {"cron": "0 * * * *", "enabled": "no"}}}, "1h"),
                         ({"jobs": {"x": {"cron": "61 * * * *", "enabled": False}}}, "1h")]:
        try:
            plan_runs(D(2026, 5, 4), horizon, cfg)
        except ValueError:
            continue
        raise AssertionError(f"no ValueError for {cfg} {horizon}")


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
