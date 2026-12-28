# 19. py_shell_split

Set: 29 small tasks. Language: python. The model writes one file: `solution.py`.

## Prompt

System message:

```
You are an expert software engineer. Reply with the complete contents of the requested file in a single fenced code block. Do not omit any part of the file.
```

User message (the task text, exactly as the model gets it; a `\n` in the task file is a real line break here too):

```markdown
Implement `split_command(line: str, env: dict[str, str]) -> list[str]`, a subset of POSIX shell word splitting
and parameter expansion. Do not use `shlex`.

- Words are separated by unquoted spaces, tabs and newlines.
- Single quotes: everything literal up to the next `'`.
- Double quotes: literal except `\` escapes only `$`, `"`, `\` and newline (backslash-newline is removed);
  any other backslash stays as is. `$` expansion happens inside double quotes.
- Unquoted backslash escapes the next character (backslash-newline is removed entirely).
- Expansion: `$NAME` (longest `[A-Za-z_][A-Za-z0-9_]*`), `${NAME}`, `${NAME:-default}` (default if unset or
  empty; the default text itself undergoes `$` expansion), `${NAME-default}` (default only if unset).
  Unset variables expand to an empty string. A `$` not followed by a name or `{` is literal.
- Field splitting: the result of an UNQUOTED expansion is split on spaces/tabs/newlines into multiple words; quoted
  expansions are not split. A word that is entirely an unquoted expansion that becomes empty is removed, but `""`
  or `''` produce an empty word.
- Adjacent quoted/unquoted parts join into one word (`a"b c"'d'` is `ab cd`).
- Raise `ValueError` for an unterminated quote, an unterminated `${`, or a trailing unescaped backslash.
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
- [ff-study.md › Summary](../ff-study.md#summary)
- [ff-study.md › Step 3: FF smoke on the DeepSeek setups, seed 1](../ff-study.md#step-3-ff-smoke-on-the-deepseek-setups-seed-1)
- [ff-study.md › Smoke follow-up](../ff-study.md#smoke-follow-up)
- [ff-study.md › Findings](../ff-study.md#findings)
- [hosted-compare.md › Per task](../hosted-compare.md#per-task)
- [pair-eval-report.md › Per task](../pair-eval-report.md#per-task)
- [pair-eval-report.md › Hidden-test audit (Nov 26)](../pair-eval-report.md#hidden-test-audit-nov-26)

## Test file `test.py`

```python
from solution import split_command as sp

ENV = {"HOME": "/home/u", "EMPTY": "", "MANY": "a  b\tc", "SP": " x ", "N": "1"}


def raises(line):
    try:
        sp(line, ENV)
    except ValueError:
        return
    raise AssertionError(f"no ValueError for {line!r}")


def test_basic():
    assert sp("ls  -la\t/tmp\n", ENV) == ["ls", "-la", "/tmp"]
    assert sp("", ENV) == []
    assert sp("   ", ENV) == []


def test_quotes():
    assert sp("echo 'a b' \"c d\"", ENV) == ["echo", "a b", "c d"]
    assert sp("a\"b c\"'d'", ENV) == ["ab cd"]
    assert sp("'' \"\" x", ENV) == ["", "", "x"]
    assert sp("'$HOME' \"$HOME\"", ENV) == ["$HOME", "/home/u"]


def test_backslashes():
    assert sp(r"a\ b c", ENV) == ["a b", "c"]
    assert sp(r'"a\"b" "\n" "\$x" "\\"', ENV) == ['a"b', r"\n", "$x", "\\"]
    assert sp(r"'a\b'", ENV) == [r"a\b"]
    assert sp("ab\\\ncd", ENV) == ["abcd"]
    assert sp('"ab\\\ncd"', ENV) == ["abcd"]
    assert sp(r"\$HOME", ENV) == ["$HOME"]


def test_expansion():
    assert sp("$HOME/x ${HOME}y $HOMEy", ENV) == ["/home/u/x", "/home/uy"]
    assert sp("${NOPE:-$HOME} ${EMPTY:-d} ${EMPTY-d} ${NOPE-d}", ENV) == ["/home/u", "d", "d"]
    assert sp("\"${EMPTY-d}\"", ENV) == [""]
    assert sp("${NOPE:-a b}", ENV) == ["a", "b"]
    assert sp("\"${NOPE:-a b}\"", ENV) == ["a b"]


def test_literal_dollar():
    assert sp("$ a$ $1x \"$\"", ENV) == ["$", "a$", "$1x", "$"]


def test_field_splitting():
    assert sp("x $MANY y", ENV) == ["x", "a", "b", "c", "y"]
    assert sp("x \"$MANY\" y", ENV) == ["x", "a  b\tc", "y"]
    assert sp("pre${SP}post", ENV) == ["pre", "x", "post"]
    assert sp("$EMPTY $NOPE z", ENV) == ["z"]
    assert sp("\"$EMPTY\" z", ENV) == ["", "z"]
    assert sp("a$EMPTY", ENV) == ["a"]
    assert sp("$SP", ENV) == ["x"]


def test_errors():
    for bad in ["'abc", "\"abc", "${HOME", "abc\\", "\"a\\\""]:
        raises(bad)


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
