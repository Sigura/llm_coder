# 10. py_e_fix_paginate

Set: 29 small tasks. Language: python. The model writes one file: `paginate.py`.

## Prompt

System message:

```
You are an expert software engineer. Reply with the complete contents of the requested file in a single fenced code block. Do not omit any part of the file.
```

User message (the task text, exactly as the model gets it; a `\n` in the task file is a real line break here too):

````markdown
`paginate` is used by an API to slice result lists. Users report a missing last item on some pages, wrong
`total_pages`, and crashes on empty lists. Fix the bugs without changing the API.

Intended behaviour: `page` is 1-based; `per_page` >= 1 (else `ValueError`); `page` >= 1 (else `ValueError`).
`total_pages` is the number of pages needed for all items, but at least 1 (an empty list has one empty page).
A page beyond `total_pages` returns an empty `items` list (not an error). `has_next` / `has_prev` say whether a
page exists after / before this one within `1..total_pages`.

```python
def paginate(items, page, per_page):
    if per_page < 0:
        raise ValueError("per_page")
    total_pages = len(items) // per_page
    start = page * per_page
    end = start + per_page - 1
    return {
        "items": items[start:end],
        "page": page,
        "total_pages": total_pages,
        "has_next": page < total_pages - 1,
        "has_prev": page > 0,
    }
```
````

## What a correct result looks like

- The reply is one fenced code block with the whole `paginate.py`.
- Put it in a folder with the files below and run `python3 -s -E test.py`.
- Pass: the last line is `6/6 passed` and the exit code is 0 (the reference solution prints exactly that).
- Fail: any `FAIL <name>` line, a lower count, or a compile error. The FAIL line names the check and shows expected vs actual.
- The tests below hold the exact expected values: a few `check`/`assert`/`eq` lines are enough to spot-check a reply by hand.

## How to check

```bash
mkdir check && cd check
# save the model's code as paginate.py
# save from this card: test.py, _runner.py
python3 -s -E test.py
```

## Results that mention this task

- [config-study.md › Per-task discrimination, 29 tasks](../config-study.md#per-task-discrimination-29-tasks)
- [hosted-compare.md › Per task](../hosted-compare.md#per-task)
- [pair-eval-report.md › Per task](../pair-eval-report.md#per-task)
- [pair-eval-report.md › Hidden-test audit (Nov 26)](../pair-eval-report.md#hidden-test-audit-nov-26)

## Test file `test.py`

```python
from paginate import paginate

ITEMS = list(range(1, 11))


def raises(*args):
    try:
        paginate(*args)
    except ValueError:
        return
    raise AssertionError(f"no ValueError for {args[1:]}")


def test_first_page():
    assert paginate(ITEMS, 1, 3) == {"items": [1, 2, 3], "page": 1, "total_pages": 4, "has_next": True, "has_prev": False}


def test_last_partial_page():
    assert paginate(ITEMS, 4, 3) == {"items": [10], "page": 4, "total_pages": 4, "has_next": False, "has_prev": True}


def test_exact_fit():
    r = paginate(ITEMS, 2, 5)
    assert r["items"] == [6, 7, 8, 9, 10] and r["total_pages"] == 2 and not r["has_next"] and r["has_prev"]


def test_beyond():
    r = paginate(ITEMS, 9, 3)
    assert r["items"] == [] and r["total_pages"] == 4 and not r["has_next"] and r["has_prev"]


def test_empty():
    assert paginate([], 1, 10) == {"items": [], "page": 1, "total_pages": 1, "has_next": False, "has_prev": False}


def test_invalid():
    raises(ITEMS, 0, 3)
    raises(ITEMS, 1, 0)
    raises(ITEMS, -1, 3)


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
