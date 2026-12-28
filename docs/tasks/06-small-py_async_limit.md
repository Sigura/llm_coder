# 06. py_async_limit

Set: 29 small tasks. Language: python. The model writes one file: `solution.py`.

## Prompt

System message:

```
You are an expert software engineer. Reply with the complete contents of the requested file in a single fenced code block. Do not omit any part of the file.
```

User message (the task text, exactly as the model gets it; a `\n` in the task file is a real line break here too):

```markdown
Implement `async def gather_limited(factories, limit: int, timeout: float | None = None) -> list` using asyncio.

- `factories` is a list of zero-argument callables, each returning a coroutine (or other awaitable).
- Run them with at most `limit` running at the same time; start them in list order as slots free up.
  Do not call a factory before its task is about to start.
- Return the results in the same order as `factories`.
- If any task raises, cancel all running tasks, start no new ones, wait until the cancelled tasks have finished
  their cleanup (e.g. `finally` blocks have run), then re-raise the first exception (the one that happened first in
  time).
- `timeout` (seconds) applies to each task individually; a task exceeding it counts as raising
  `asyncio.TimeoutError` (`TimeoutError`).
- If `gather_limited` itself is cancelled, cancel all running tasks, wait for them, and propagate the cancellation.
- `limit < 1` raises `ValueError`. An empty list returns `[]`.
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

- [config-study.md › Per-task discrimination, 29 tasks](../config-study.md#per-task-discrimination-29-tasks)
- [ff-study.md › Smoke follow-up](../ff-study.md#smoke-follow-up)
- [hosted-compare.md › Per task](../hosted-compare.md#per-task)
- [pair-eval-report.md › Per task](../pair-eval-report.md#per-task)

## Test file `test.py`

```python
import asyncio
import time

from solution import gather_limited


def run(coro):
    return asyncio.run(coro)


def test_order_and_limit():
    running = 0
    peak = 0
    started = []

    def make(i, delay):
        async def job():
            nonlocal running, peak
            started.append(i)
            running += 1
            peak = max(peak, running)
            await asyncio.sleep(delay)
            running -= 1
            return i * 10
        return job

    delays = [0.05, 0.01, 0.03, 0.02, 0.01, 0.04, 0.01]
    res = run(gather_limited([make(i, d) for i, d in enumerate(delays)], 3))
    assert res == [i * 10 for i in range(7)]
    assert peak == 3, peak
    assert started[:3] == [0, 1, 2]


def test_lazy_factories():
    called = []

    def make(i):
        def f():
            called.append(i)
            async def job():
                await asyncio.sleep(0.02)
                return i
            return job()
        return f

    async def main():
        t = asyncio.create_task(gather_limited([make(i) for i in range(4)], 2))
        await asyncio.sleep(0.005)
        snapshot = list(called)
        return await t, snapshot

    res, snapshot = run(main())
    assert res == [0, 1, 2, 3]
    assert snapshot == [0, 1], snapshot


def test_first_error_cancels_and_cleans_up():
    cleaned = []
    started = []

    def slow(i):
        async def job():
            started.append(i)
            try:
                await asyncio.sleep(1)
            finally:
                await asyncio.sleep(0.01)
                cleaned.append(i)
        return job

    def boom(msg, delay):
        async def job():
            await asyncio.sleep(delay)
            raise RuntimeError(msg)
        return job

    fs = [slow(0), boom("second", 0.05), boom("first", 0.02), slow(3), slow(4)]
    t0 = time.monotonic()
    try:
        run(gather_limited(fs, 4))
    except RuntimeError as e:
        assert str(e) == "first", str(e)
    else:
        raise AssertionError("expected RuntimeError")
    assert time.monotonic() - t0 < 0.5
    assert sorted(cleaned) == [0, 3], cleaned
    assert 4 not in started


def test_timeout_per_task():
    def make(d):
        async def job():
            await asyncio.sleep(d)
            return d
        return job

    assert run(gather_limited([make(0.01), make(0.02)], 1, timeout=0.1)) == [0.01, 0.02]
    try:
        run(gather_limited([make(0.01), make(0.3)], 2, timeout=0.05))
    except TimeoutError:
        pass
    else:
        raise AssertionError("expected TimeoutError")


def test_timeout_is_per_task_not_total():
    def make():
        async def job():
            await asyncio.sleep(0.04)
            return 1
        return job

    assert run(gather_limited([make() for _ in range(5)], 1, timeout=0.1)) == [1] * 5


def test_outer_cancel():
    cleaned = []

    def make(i):
        async def job():
            try:
                await asyncio.sleep(1)
            finally:
                cleaned.append(i)
        return job

    async def main():
        t = asyncio.create_task(gather_limited([make(i) for i in range(3)], 2))
        await asyncio.sleep(0.02)
        t.cancel()
        try:
            await t
        except asyncio.CancelledError:
            return "cancelled"
        return "not cancelled"

    assert run(main()) == "cancelled"
    assert sorted(cleaned) == [0, 1], cleaned


def test_edge_cases():
    assert run(gather_limited([], 3)) == []
    try:
        run(gather_limited([], 0))
    except ValueError:
        pass
    else:
        raise AssertionError("limit 0 must raise ValueError")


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
