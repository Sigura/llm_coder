# 08. py_e_config_merge

Set: 29 small tasks. Language: python. The model writes one file: `solution.py`.

## Prompt

System message:

```
You are an expert software engineer. Reply with the complete contents of the requested file in a single fenced code block. Do not omit any part of the file.
```

User message (the task text, exactly as the model gets it; a `\n` in the task file is a real line break here too):

```markdown
Implement `merge(base: dict, *overrides: dict) -> dict`, a deep merge for configuration layers (later wins).

- Dicts are merged recursively. Any other value in an override replaces the base value (lists are replaced, not
  concatenated).
- A key whose override value is `None` deletes that key from the result.
- A key ending in `+` appends: `{"plugins+": ["x"]}` appends the items to the base list `plugins` (missing base ->
  new list). If the base value exists and is not a list, raise `TypeError`. The `+` key itself never appears in
  the result.
- Inputs must not be mutated, and the result must not share mutable dicts/lists with the inputs (a deep copy).
```

## What a correct result looks like

- The reply is one fenced code block with the whole `solution.py`.
- Put it in a folder with the files below and run `python3 -s -E test.py`.
- Pass: the last line is `7/7 passed` and the exit code is 0 (the reference solution prints exactly that).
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
- [hosted-compare.md › Per task](../hosted-compare.md#per-task)
- [pair-eval-report.md › Per task](../pair-eval-report.md#per-task)
- [pair-eval-report.md › Hidden-test audit (Nov 26)](../pair-eval-report.md#hidden-test-audit-nov-26)
- [prompt-repeat.md › D3: the reviewer and short prompts](../prompt-repeat.md#d3-the-reviewer-and-short-prompts)
- [prompt-repeat.md › Flag check (Dec 13, one task, one sample, under load)](../prompt-repeat.md#flag-check-dec-13-one-task-one-sample-under-load)

## Test file `test.py`

```python
import copy

from solution import merge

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
