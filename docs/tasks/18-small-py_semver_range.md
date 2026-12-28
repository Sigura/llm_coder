# 18. py_semver_range

Set: 29 small tasks. Language: python. The model writes one file: `solution.py`.

## Prompt

System message:

```
You are an expert software engineer. Reply with the complete contents of the requested file in a single fenced code block. Do not omit any part of the file.
```

User message (the task text, exactly as the model gets it; a `\n` in the task file is a real line break here too):

```markdown
Implement npm-style semantic version ranges.

`parse(v: str) -> Version`: SemVer 2.0.0 `MAJOR.MINOR.PATCH[-PRERELEASE][+BUILD]`; no leading zeros in numeric
parts or numeric prerelease identifiers; identifiers `[0-9A-Za-z-]+`, non-empty. A leading `v` or `=` is allowed and
ignored. Invalid input raises `ValueError`. `Version` objects must be totally ordered by SemVer precedence (build
metadata ignored; prerelease < release; prerelease identifiers compared numerically when both numeric, numeric <
alphanumeric, ASCII order otherwise, a shorter prefix list is smaller) and `==` must follow precedence too.

`satisfies(version: str, rng: str) -> bool` and `max_satisfying(versions: list[str], rng: str) -> str | None`
(return the original string). Range grammar:
- A range is one or more comparator sets joined by `||`; it matches if any set matches. A set is
  whitespace-separated comparators that must all match. An empty set or `*` matches any release.
- Comparators: `<`, `<=`, `>`, `>=`, `=` or none, followed by a (possibly partial) version.
- Partial versions / X-ranges: `1`, `1.x`, `1.2.*`, `X`. `1.2.x` means `>=1.2.0 <1.3.0`; `1` means `>=1.0.0 <2.0.0`.
  With operators: `>1.2` means `>=1.3.0`, `<=1.2` means `<1.3.0`, `<1.2` means `<1.2.0`, `>=1.2` means `>=1.2.0`.
- Tilde: `~1.2.3` is `>=1.2.3 <1.3.0`; `~1.2` is `>=1.2.0 <1.3.0`; `~1` is `>=1.0.0 <2.0.0`.
- Caret: `^1.2.3` is `>=1.2.3 <2.0.0`; `^0.2.3` is `>=0.2.3 <0.3.0`; `^0.0.3` is `>=0.0.3 <0.0.4`; `^1.2.x` is
  `>=1.2.0 <2.0.0`; `^0.0.x` is `>=0.0.0 <0.1.0`; `^0.x` is `>=0.0.0 <1.0.0`.
- Hyphen: `1.2.3 - 2.3.4` is `>=1.2.3 <=2.3.4`; a partial upper bound is exclusive of the next: `1.2.3 - 2.3` is
  `>=1.2.3 <2.4.0`; a partial lower bound fills zeros.
- Prereleases: a version with a prerelease only satisfies a set if some comparator in that set has a version with the
  same `MAJOR.MINOR.PATCH` and a prerelease (e.g. `1.2.3-alpha.7` satisfies `>1.2.3-alpha.3` but `3.4.5-alpha.9` does
  not), and it must still satisfy all comparators.
- An invalid range raises `ValueError`.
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

- [config-study.md › Per-task discrimination, 29 tasks](../config-study.md#per-task-discrimination-29-tasks)
- [config-study.md › 3. Review only after failed tests, V1 (`v1`, replay)](../config-study.md#3-review-only-after-failed-tests-v1-v1-replay)
- [ff-study.md › Step 3: FF smoke on the DeepSeek setups, seed 1](../ff-study.md#step-3-ff-smoke-on-the-deepseek-setups-seed-1)
- [ff-study.md › Smoke follow-up](../ff-study.md#smoke-follow-up)
- [hosted-compare.md › Per task](../hosted-compare.md#per-task)
- [pair-eval-report.md › Per task](../pair-eval-report.md#per-task)

## Test file `test.py`

```python
from solution import max_satisfying, parse, satisfies


def test_parse_and_order():
    order = ["1.0.0-alpha", "1.0.0-alpha.1", "1.0.0-alpha.beta", "1.0.0-beta", "1.0.0-beta.2", "1.0.0-beta.11",
             "1.0.0-rc.1", "1.0.0", "1.0.1", "1.1.0", "2.0.0"]
    vs = [parse(v) for v in order]
    for a, b in zip(vs, vs[1:]):
        assert a < b and b > a and not a == b
    assert sorted(reversed(vs)) == vs
    assert parse("v1.2.3+build.5") == parse("=1.2.3")
    assert parse("1.0.0-1") < parse("1.0.0-a")
    assert parse("1.0.0-a.b") > parse("1.0.0-a")


def test_parse_invalid():
    for bad in ["1.2", "01.2.3", "1.02.3", "1.2.3-01", "1.2.3-", "1.2.3+", "1.2.3-a..b", "a.b.c", "1.2.3.4", ""]:
        try:
            parse(bad)
        except ValueError:
            continue
        raise AssertionError(f"accepted {bad!r}")
    parse("1.2.3-0a")


CASES = [
    ("1.2.3", "1.2.3", True), ("1.2.4", "1.2.3", False), ("1.2.3", "=v1.2.3", True),
    ("1.9.9", "1.x", True), ("2.0.0", "1", False), ("1.2.9", "1.2.*", True), ("1.3.0", "1.2.x", False),
    ("5.0.0", "*", True), ("5.0.0", "", True), ("5.0.0-a", "*", False),
    ("1.3.0", ">1.2", True), ("1.2.9", ">1.2", False), ("1.2.9", "<=1.2", True), ("1.3.0", "<=1.2", False),
    ("1.1.9", "<1.2", True), ("1.2.0", "<1.2", False), ("1.2.0", ">=1.2", True),
    ("1.2.9", "~1.2.3", True), ("1.3.0", "~1.2.3", False), ("1.2.2", "~1.2.3", False), ("1.9.0", "~1", True),
    ("1.9.9", "^1.2.3", True), ("2.0.0", "^1.2.3", False), ("0.2.9", "^0.2.3", True), ("0.3.0", "^0.2.3", False),
    ("0.0.3", "^0.0.3", True), ("0.0.4", "^0.0.3", False), ("1.9.0", "^1.2.x", True), ("0.0.9", "^0.0.x", True),
    ("0.1.0", "^0.0.x", False), ("0.9.0", "^0.x", True), ("1.0.0", "^0.x", False),
    ("2.3.4", "1.2.3 - 2.3.4", True), ("2.3.5", "1.2.3 - 2.3.4", False), ("2.3.9", "1.2.3 - 2.3", True),
    ("2.4.0", "1.2.3 - 2.3", False), ("1.2.0", "1.2 - 2", True), ("2.9.9", "1.2 - 2", True), ("3.0.0", "1.2 - 2", False),
    ("1.5.0", ">=1.2.3 <1.5.0 || >=2", False), ("2.1.0", ">=1.2.3 <1.5.0 || >=2", True),
    ("1.2.3-alpha.7", ">1.2.3-alpha.3", True), ("3.4.5-alpha.9", ">1.2.3-alpha.3", False),
    ("1.2.3-alpha.2", ">1.2.3-alpha.3", False), ("1.2.3-beta", "^1.2.3-alpha", True), ("1.2.4-beta", "^1.2.3-alpha", False),
    ("1.2.3-alpha.7", ">=1.0.0 <2.0.0", False), ("1.2.3-rc.1", "1.2.3-rc.1 || 9", True),
]


def test_satisfies_table():
    bad = [(v, r, exp) for v, r, exp in CASES if satisfies(v, r) != exp]
    assert not bad, bad


def test_max_satisfying():
    vs = ["1.2.3", "v1.2.4", "1.3.0-beta", "1.3.0", "2.0.0-rc.1", "0.9.0"]
    assert max_satisfying(vs, "~1.2") == "v1.2.4"
    assert max_satisfying(vs, "^1.0.0") == "1.3.0"
    assert max_satisfying(vs, ">=2.0.0-rc.0") == "2.0.0-rc.1"
    assert max_satisfying(vs, ">3") is None


def test_invalid_ranges():
    for bad in [">>1.2.3", "~>1", "1.2.3 -", "^", "1.2.3 - 2 - 3", "<a"]:
        try:
            satisfies("1.0.0", bad)
        except ValueError:
            continue
        raise AssertionError(f"accepted range {bad!r}")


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
