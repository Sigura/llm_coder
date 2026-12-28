# 12. py_e_logstats

Set: 29 small tasks. Language: python. The model writes one file: `solution.py`.

## Prompt

System message:

```
You are an expert software engineer. Reply with the complete contents of the requested file in a single fenced code block. Do not omit any part of the file.
```

User message (the task text, exactly as the model gets it; a `\n` in the task file is a real line break here too):

```markdown
Implement `summarize(lines: Iterable[str]) -> dict` for application log lines of the form
`2026-11-14T10:02:03Z LEVEL [component] message` (single spaces between the first three fields; message may
contain anything). LEVEL is one of `DEBUG INFO WARN ERROR`.

Return:
- `"counts"`: dict LEVEL -> count, including all four levels (zero if absent).
- `"errors_by_component"`: dict component -> number of ERROR lines, only components with at least one error.
- `"busiest_hour"`: the hour as `"2026-11-14T10"` with the most lines (any level); ties -> the earliest hour;
  `None` when there are no valid lines.
- `"first_error"`: the message of the earliest ERROR line by timestamp (input may be out of order); ties -> first
  in input order; `None` if no errors.
- `"invalid"`: number of lines that don't match the format (wrong timestamp, unknown level, missing brackets).
  Blank lines are ignored entirely (not invalid).
```

## What a correct result looks like

- The reply is one fenced code block with the whole `solution.py`.
- Put it in a folder with the files below and run `python3 -s -E test.py`.
- Pass: the last line is `8/8 passed` and the exit code is 0 (the reference solution prints exactly that).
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
- [ff-study.md › Step 3: FF smoke on the DeepSeek setups, seed 1](../ff-study.md#step-3-ff-smoke-on-the-deepseek-setups-seed-1)
- [ff-study.md › Smoke follow-up](../ff-study.md#smoke-follow-up)
- [hosted-compare.md › Per task](../hosted-compare.md#per-task)
- [pair-eval-report.md › Per task](../pair-eval-report.md#per-task)
- [pair-eval-report.md › Hidden-test audit (Nov 26)](../pair-eval-report.md#hidden-test-audit-nov-26)
- [prompt-repeat.md › D3: the reviewer and short prompts](../prompt-repeat.md#d3-the-reviewer-and-short-prompts)

## Test file `test.py`

```python
from solution import summarize

LOG = """2026-11-14T10:02:03Z INFO [api] started
2026-11-14T10:05:00Z ERROR [db] connection lost: timeout [retry 1]
2026-11-14T09:59:59Z ERROR [api] early failure
2026-11-14T10:30:00Z WARN [db] slow query

garbage line
2026-11-14T11:00:00Z ERROR [db] connection lost again
2026-11-14T11:01:00Z FATAL [db] unknown level
2026-11-14T11:02:00Z INFO api missing brackets
2026-13-14T11:02:00Z INFO [api] bad month
2026-11-14T09:00:00Z DEBUG [cache] warm
""".splitlines()


def test_counts():
    r = summarize(LOG)
    assert r["counts"] == {"DEBUG": 1, "INFO": 1, "WARN": 1, "ERROR": 3}


def test_errors_by_component():
    assert summarize(LOG)["errors_by_component"] == {"db": 2, "api": 1}


def test_busiest_hour():
    assert summarize(LOG)["busiest_hour"] == "2026-11-14T10"
    tie = ["2026-11-14T12:00:00Z INFO [a] x", "2026-11-14T08:00:00Z INFO [a] y"]
    assert summarize(tie)["busiest_hour"] == "2026-11-14T08"


def test_first_error():
    assert summarize(LOG)["first_error"] == "early failure"


def test_invalid():
    assert summarize(LOG)["invalid"] == 4


def test_empty():
    r = summarize([])
    assert r == {"counts": {"DEBUG": 0, "INFO": 0, "WARN": 0, "ERROR": 0}, "errors_by_component": {},
                 "busiest_hour": None, "first_error": None, "invalid": 0}


def test_generator_input():
    r = summarize(l for l in LOG)
    assert r["counts"]["ERROR"] == 3



def test_edge_lines():
    r = summarize(["2026-11-14T10:00:00Z ERROR [api] ", "   ", "2026-02-30T10:02:03Z INFO [app] bad day"])
    assert r["first_error"] == ""
    assert r["invalid"] == 1
    assert r["counts"]["ERROR"] == 1 and r["counts"]["INFO"] == 0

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
