# 13. py_expr_eval

Set: 29 small tasks. Language: python. The model writes one file: `solution.py`.

## Prompt

System message:

```
You are an expert software engineer. Reply with the complete contents of the requested file in a single fenced code block. Do not omit any part of the file.
```

User message (the task text, exactly as the model gets it; a `\n` in the task file is a real line break here too):

```markdown
Implement `evaluate(expr: str, env: dict[str, float] | None = None) -> int | float` for a small expression
language. Do not use `eval`, `exec`, `compile` or the `ast` module.

Grammar, lowest to highest precedence:
1. `a ? b : c` conditional, right-associative; `a` is true when non-zero. Only the chosen branch is evaluated
   (so `1 ? 2 : 1/0` is 2).
2. `||` then `&&` (short-circuit; result is 1 or 0).
3. comparisons `== != < <= > >=`, non-associative: `1 < 2 < 3` is an error. Result 1 or 0.
4. `+ -` left-associative.
5. `* / %` left-associative. `/` on two ints gives an int when it divides exactly, else a float. `%` follows
   Python semantics.
6. unary `-`, `+`, `!` (`!x` is 1 if x == 0 else 0).
7. `^` power, right-associative, binds tighter than unary minus on its left: `-2^2` is -4, `2^-1` is 0.5,
   `2^3^2` is 512.
8. atoms: integer literals (`42`), decimal literals (`1.5`, `.5`, `2.`), identifiers `[A-Za-z_][A-Za-z0-9_]*`
   looked up in `env`, function calls `min(...)`, `max(...)` (1 or more args), `abs(x)`, and parentheses.

Whitespace is ignored between tokens. Errors: raise `ZeroDivisionError` for division or modulo by zero,
`NameError` for unknown variables or functions, and `SyntaxError` for anything malformed (including wrong
argument counts for `abs`, empty input, trailing tokens, a lone `=`, `&`, `|`).
```

## What a correct result looks like

- The reply is one fenced code block with the whole `solution.py`.
- Put it in a folder with the files below and run `python3 -s -E test.py`.
- Pass: the last line is `9/9 passed` and the exit code is 0 (the reference solution prints exactly that).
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
- [ff-study.md › Findings](../ff-study.md#findings)
- [hosted-compare.md › Per task](../hosted-compare.md#per-task)
- [pair-eval-report.md › Per task](../pair-eval-report.md#per-task)

## Test file `test.py`

```python
from solution import evaluate as ev


def raises(exc, expr, env=None):
    try:
        ev(expr, env)
    except exc:
        return
    except Exception as e:
        raise AssertionError(f"{expr!r}: expected {exc.__name__}, got {type(e).__name__}")
    raise AssertionError(f"{expr!r}: expected {exc.__name__}")


def test_arith():
    assert ev("1 + 2 * 3") == 7
    assert ev("(1 + 2) * 3") == 9
    assert ev("10 - 4 - 3") == 3
    assert ev("7 % 3") == 1 and ev("-7 % 3") == 2
    assert ev("100 / 10 / 5") == 2


def test_division_types():
    r = ev("6 / 3")
    assert r == 2 and type(r) is int
    r = ev("7 / 2")
    assert r == 3.5 and type(r) is float
    r = ev("6.0 / 3")
    assert type(r) is float


def test_power_and_unary():
    assert ev("-2^2") == -4
    assert ev("2^-1") == 0.5
    assert ev("2^3^2") == 512
    assert ev("(-2)^2") == 4
    assert ev("--3") == 3
    assert ev("-+-3") == 3
    assert ev("!0 + !5") == 1


def test_decimals():
    assert ev(".5 + 2.") == 2.5
    assert ev("1.25*4") == 5.0


def test_compare_logic():
    assert ev("1 < 2 && 3 >= 3") == 1
    assert ev("1 == 2 || 2 != 2") == 0
    assert ev("0 || 7") == 1
    assert ev("1 + 1 == 2") == 1
    raises(SyntaxError, "1 < 2 < 3")


def test_short_circuit():
    assert ev("0 && 1/0") == 0
    assert ev("1 || x") == 1
    assert ev("1 ? 2 : 1/0") == 2
    assert ev("0 ? 1/0 : 3") == 3


def test_ternary_assoc():
    assert ev("0 ? 1 : 0 ? 2 : 3") == 3
    assert ev("1 ? 0 ? 5 : 6 : 7") == 6
    assert ev("1 + 1 ? 10 : 20") == 10


def test_vars_and_functions():
    env = {"x": 3, "y_2": 4.5}
    assert ev("x * y_2", env) == 13.5
    assert ev("max(1, x, 2) + min(x)", env) == 6
    assert ev("abs(-x) + abs(2 - 5)", env) == 6
    assert ev("max(min(1, 2), abs(-7)) ^ 2") == 49


def test_errors():
    raises(ZeroDivisionError, "1 / 0")
    raises(ZeroDivisionError, "5 % (2 - 2)")
    raises(NameError, "a + 1")
    raises(NameError, "foo(1)")
    for bad in ["", "1 +", "(1", "1)", "1 2", "abs()", "abs(1, 2)", "max()", "1 = 1", "1 & 1", "1 | 0",
                "? 1 : 2", "1 ? 2", "3..4", "min(1,)"]:
        raises(SyntaxError, bad)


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
