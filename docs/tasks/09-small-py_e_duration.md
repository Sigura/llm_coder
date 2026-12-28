# 09. py_e_duration

Set: 29 small tasks. Language: python. The model writes one file: `solution.py`.

## Prompt

System message:

```
You are an expert software engineer. Reply with the complete contents of the requested file in a single fenced code block. Do not omit any part of the file.
```

User message (the task text, exactly as the model gets it; a `\n` in the task file is a real line break here too):

```markdown
Implement two functions for human-readable durations.

`parse_duration(s: str) -> int` returns seconds. Input is one or more `<integer><unit>` parts with units `d`, `h`, `m`,
`s` (in that order, each at most once, case-insensitive), optionally separated by single spaces, e.g. `1h30m`,
`2d 4h`, `90s`, `0s`. Values may exceed the next unit (`90m` is valid). Raise `ValueError` for empty input, unknown
units, wrong order, repeated units, missing numbers, or other characters.

`format_duration(seconds: int) -> str` is the inverse in canonical form: largest units first, zero parts omitted, no
spaces, e.g. `5400` -> `1h30m`, `0` -> `0s`, `86461` -> `1d1m1s`. Negative input raises `ValueError`.
```

## What a correct result looks like

- The reply is one fenced code block with the whole `solution.py`.
- Put it in a folder with the files below and run `python3 -s -E test.py`.
- Pass: the last line is `5/5 passed` and the exit code is 0 (the reference solution prints exactly that).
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
- [config-study.md › 3. Review only after failed tests, V1 (`v1`, replay)](../config-study.md#3-review-only-after-failed-tests-v1-v1-replay)
- [ff-study.md › Smoke follow-up](../ff-study.md#smoke-follow-up)
- [hosted-compare.md › Per task](../hosted-compare.md#per-task)
- [pair-eval-report.md › Per task](../pair-eval-report.md#per-task)
- [prompt-repeat.md › D3: the reviewer and short prompts](../prompt-repeat.md#d3-the-reviewer-and-short-prompts)

## Test file `test.py`

```python
from solution import format_duration, parse_duration


def raises(s):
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
        raises(s)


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
