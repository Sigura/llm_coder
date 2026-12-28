# 11. py_e_flatten

Set: 29 small tasks. Language: python. The model writes one file: `solution.py`.

## Prompt

System message:

```
You are an expert software engineer. Reply with the complete contents of the requested file in a single fenced code block. Do not omit any part of the file.
```

User message (the task text, exactly as the model gets it; a `\n` in the task file is a real line break here too):

```markdown
Implement `flatten(obj, sep=".") -> dict` and `unflatten(flat: dict, sep=".")`.

`flatten` turns nested dicts and lists into a flat dict with path keys: dict keys are joined with `sep`, list items use
their index (`a.0.b`). Empty dicts and empty lists are kept as leaf values (`{"a": {}}` -> `{"a": {}}`). Any other
value is a leaf. The top-level object must be a dict (else `TypeError`). Keys must be strings that don't contain `sep`
(else `ValueError`). Order: depth-first, in the input's order.

`unflatten` is the inverse: a path segment that is a non-negative integer without leading zeros (`0`, `12`) creates
a list. Lists must be dense: the indices of a list must be exactly `0..n-1` in any input order (else `ValueError`).
Conflicts such as `{"a": 1, "a.b": 2}` raise `ValueError`.
```

## What a correct result looks like

- The reply is one fenced code block with the whole `solution.py`.
- Put it in a folder with the files below and run `python3 -s -E test.py`.
- Pass: the last line is `6/6 passed` and the exit code is 0 (the reference solution prints exactly that).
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
- [pair-eval-report.md › Hidden-test audit (Nov 26)](../pair-eval-report.md#hidden-test-audit-nov-26)
- [prompt-repeat.md › D3: the reviewer and short prompts](../prompt-repeat.md#d3-the-reviewer-and-short-prompts)
- [rounds-study.md › A1: the 29 small tasks, 4 rounds](../rounds-study.md#a1-the-29-small-tasks-4-rounds)

## Test file `test.py`

```python
from solution import flatten, unflatten

NESTED = {"a": {"b": 1, "c": [10, {"d": None}, []]}, "e": {}, "f": "x"}
FLAT = {"a.b": 1, "a.c.0": 10, "a.c.1.d": None, "a.c.2": [], "e": {}, "f": "x"}


def raises(exc, fn, *args):
    try:
        fn(*args)
    except exc:
        return
    raise AssertionError(f"{fn.__name__}{args} did not raise {exc.__name__}")


def test_flatten():
    assert flatten(NESTED) == FLAT
    assert list(flatten(NESTED)) == list(FLAT)


def test_sep():
    assert flatten({"a": {"b": [1]}}, sep="/") == {"a/b/0": 1}


def test_unflatten():
    assert unflatten(FLAT) == NESTED
    assert unflatten({"x.1": "b", "x.0": "a"}) == {"x": ["a", "b"]}
    assert unflatten({"x.01": 1}) == {"x": {"01": 1}}


def test_roundtrip():
    obj = {"k": [[1, 2], [{"z": [3]}]], "m": {"n": {"o": True}}}
    assert unflatten(flatten(obj)) == obj


def test_errors():
    raises(TypeError, flatten, [1, 2])
    raises(ValueError, flatten, {"a.b": 1})
    raises(ValueError, unflatten, {"x.0": 1, "x.2": 2})
    raises(ValueError, unflatten, {"a": 1, "a.b": 2})
    raises(ValueError, unflatten, {"a.b": 2, "a": 1})



def test_more_conflicts():
    assert flatten({}) == {}
    for flat in ({"a.0": 1, "a": 2}, {"a": {}, "a.b": 1}, {"a": [], "a.0": 1}, {"a.0": 1, "a.0.b": 2}):
        raises(ValueError, unflatten, flat)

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
