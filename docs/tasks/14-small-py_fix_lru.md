# 14. py_fix_lru

Set: 29 small tasks. Language: python. The model writes one file: `cache.py`.

## Prompt

System message:

```
You are an expert software engineer. Reply with the complete contents of the requested file in a single fenced code block. Do not omit any part of the file.
```

User message (the task text, exactly as the model gets it; a `\n` in the task file is a real line break here too):

````markdown
`ttl_lru` is a memoizing decorator used across a service. It has several bugs reported by users: values that are
`None` or falsy are recomputed every call, calls with the same keyword arguments in a different order miss the cache,
recently read entries get evicted first, expired entries are sometimes returned, and `cache_info()` counts are
wrong. Fix all bugs while keeping the API.

Intended semantics:
- `@ttl_lru(maxsize=128, ttl=None, clock=time.monotonic)`. Cache key: positional args plus keyword args regardless
  of keyword order. `f(1, b=2)` and `f(1, 2)` are different keys (no signature binding).
- At most `maxsize` entries; when full, evict the least recently USED entry (a hit counts as use).
- With `ttl` (seconds), an entry older than `ttl` since it was stored is expired: a lookup of an expired entry is a
  miss, the function is called again and the new value replaces it. An entry is expired when
  `clock() - stored_at >= ttl`.
- Exceptions raised by the function are not cached.
- `wrapper.cache_info()` returns `(hits, misses, currsize)`; `wrapper.cache_clear()` empties the cache and resets
  the counters.

```python
import functools
import time
from collections import OrderedDict


def ttl_lru(maxsize=128, ttl=None, clock=time.monotonic):
    def deco(fn):
        data = OrderedDict()
        hits = misses = 0

        @functools.wraps(fn)
        def wrapper(*args, **kwargs):
            nonlocal hits, misses
            key = args + tuple(kwargs.items())
            entry = data.get(key)
            if entry and entry[0]:
                value, stored = entry
                if ttl is None or clock() - stored <= ttl:
                    hits += 1
                    return value
            misses += 1
            value = fn(*args, **kwargs)
            data[key] = (value, clock())
            if len(data) > maxsize:
                data.popitem(last=True)
            return value

        def cache_info():
            return hits, misses, len(data)

        def cache_clear():
            data.clear()

        wrapper.cache_info = cache_info
        wrapper.cache_clear = cache_clear
        return wrapper
    return deco
```
````

## What a correct result looks like

- The reply is one fenced code block with the whole `cache.py`.
- Put it in a folder with the files below and run `python3 -s -E test.py`.
- Pass: the last line is `7/7 passed` and the exit code is 0 (the reference solution prints exactly that).
- Fail: any `FAIL <name>` line, a lower count, or a compile error. The FAIL line names the check and shows expected vs actual.
- The tests below hold the exact expected values: a few `check`/`assert`/`eq` lines are enough to spot-check a reply by hand.

## How to check

```bash
mkdir check && cd check
# save the model's code as cache.py
# save from this card: test.py, _runner.py
python3 -s -E test.py
```

## Results that mention this task

- [config-study.md › Summary](../config-study.md#summary)
- [config-study.md › Per-task discrimination, 29 tasks](../config-study.md#per-task-discrimination-29-tasks)
- [hosted-compare.md › Per task](../hosted-compare.md#per-task)
- [pair-eval-report.md › Per task](../pair-eval-report.md#per-task)

## Test file `test.py`

```python
from cache import ttl_lru


class Clock:
    def __init__(self):
        self.t = 0.0

    def __call__(self):
        return self.t


def counting():
    calls = []

    def f(*args, **kwargs):
        calls.append((args, tuple(sorted(kwargs.items()))))
        return args[0] if args else None
    return f, calls


def test_falsy_values_cached():
    f, calls = counting()
    g = ttl_lru()(f)
    for v in (None, 0, "", None, 0, ""):
        g(v)
    assert len(calls) == 3, calls
    assert g.cache_info() == (3, 3, 3)


def test_kwargs_order():
    f, calls = counting()
    g = ttl_lru()(f)
    g(1, a=1, b=2)
    g(1, b=2, a=1)
    assert len(calls) == 1
    g(1, 2)
    g(1, b=2)
    assert len(calls) == 3


def test_lru_eviction_uses_recency():
    f, calls = counting()
    g = ttl_lru(maxsize=2)(f)
    g(1); g(2); g(1); g(3)
    assert g.cache_info()[2] == 2
    n = len(calls)
    g(1)
    assert len(calls) == n, "1 was used recently and must still be cached"
    g(2)
    assert len(calls) == n + 1, "2 was least recently used and must have been evicted"


def test_ttl():
    clk = Clock()
    f, calls = counting()
    g = ttl_lru(ttl=10, clock=clk)(f)
    g(1)
    clk.t = 9.99
    g(1)
    assert len(calls) == 1
    clk.t = 10.0
    g(1)
    assert len(calls) == 2
    clk.t = 19.0
    g(1)
    assert len(calls) == 2, "refreshed entry restarts its ttl"
    assert g.cache_info() == (2, 2, 1)


def test_exceptions_not_cached():
    n = 0

    @ttl_lru()
    def h(x):
        nonlocal n
        n += 1
        if n == 1:
            raise RuntimeError("boom")
        return x

    try:
        h(5)
    except RuntimeError:
        pass
    assert h(5) == 5 and h(5) == 5
    assert n == 2
    assert h.cache_info() == (1, 2, 1)


def test_clear_resets():
    f, calls = counting()
    g = ttl_lru()(f)
    g(1); g(1)
    g.cache_clear()
    assert g.cache_info() == (0, 0, 0)
    g(1)
    assert len(calls) == 2


def test_wraps():
    @ttl_lru()
    def named(x):
        "doc"
        return x
    assert named.__name__ == "named" and named.__doc__ == "doc"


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
