# 17. py_ini_interp

Set: 29 small tasks. Language: python. The model writes one file: `solution.py`.

## Prompt

System message:

```
You are an expert software engineer. Reply with the complete contents of the requested file in a single fenced code block. Do not omit any part of the file.
```

User message (the task text, exactly as the model gets it; a `\n` in the task file is a real line break here too):

```markdown
Implement `load_ini(text: str) -> dict[str, dict[str, str]]`. Do not use `configparser`.

- Sections: `[name]` (name trimmed, case-sensitive). Keys before any section go to section `""`, which appears in the result only if it has keys. A repeated section
  header continues the same section.
- Entries: `key = value` or `key: value` (first `=` or `:` splits). Keys are trimmed and lowercased; values trimmed.
  A key without a separator is an error. Repeated keys: last wins.
- Comments: lines starting with `#` or `;` (after optional whitespace). Inline comments: ` ;` or ` #` (whitespace
  before the marker) end the value, unless inside double quotes.
- Quoted values: a value fully wrapped in double quotes has the quotes removed and keeps inner whitespace;
  `\"` inside quotes is a literal quote.
- Continuation: a non-empty line that starts with whitespace and follows an entry is appended to that entry's value
  with a single `\n` between (the continuation line is trimmed). Blank lines end a continuation.
- Interpolation (after the whole file is read): `${key}` refers to a key in the same section, `${section:key}` to
  another section; `$$` is a literal `$`. References are resolved recursively. Raise `ValueError` for undefined
  references and for reference cycles (the message must contain the word `cycle` for cycles).
- Raise `ValueError` with the 1-based line number in the message (`line N`) for syntax errors: missing separator,
  unclosed `[`, a continuation line with no preceding entry, an unterminated quote.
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

## Test file `test.py`

```python
from solution import load_ini

TEXT = r"""
top = 1
[paths]
Root = /srv/app   ; inline comment
logs: ${root}/logs
cache = ${root}/cache#notacomment
price = $$5
# full comment
  ; indented comment
[db]
host = db.local
url = postgres://${host}/${paths:root}
desc = "  spaced ; not comment  "  # comment
quote = "say \"hi\""
multi = first
  second line
	third
after = x

[paths]
extra = ${logs}/extra
"""


def err(text, needle):
    try:
        load_ini(text)
    except ValueError as e:
        assert needle in str(e), (str(e), needle)
        return
    raise AssertionError(f"no ValueError ({needle})")


def test_full():
    d = load_ini(TEXT)
    assert d[""] == {"top": "1"}
    assert d["paths"] == {"root": "/srv/app", "logs": "/srv/app/logs", "cache": "/srv/app/cache#notacomment",
                          "price": "$5", "extra": "/srv/app/logs/extra"}
    assert d["db"]["url"] == "postgres://db.local//srv/app"
    assert d["db"]["desc"] == "  spaced ; not comment  "
    assert d["db"]["quote"] == 'say "hi"'
    assert d["db"]["multi"] == "first\nsecond line\nthird"
    assert d["db"]["after"] == "x"


def test_last_wins_and_case():
    d = load_ini("[S]\nA=1\na=2\n[s]\na=3\n")
    assert d == {"S": {"a": "2"}, "s": {"a": "3"}}


def test_separators():
    d = load_ini("[x]\nurl = http://h:80/a=b\nk: v=w\n")
    assert d["x"] == {"url": "http://h:80/a=b", "k": "v=w"}


def test_empty_value():
    assert load_ini("[x]\nk =\n")["x"] == {"k": ""}


def test_errors():
    err("[x]\nnovalue\n", "line 2")
    err("[x\n", "line 1")
    err("  indented = 1\n", "line 1")
    err("[x]\nk = \"open\n", "line 2")
    err("[x]\na = ${b}\n", "")
    err("[x]\na = ${y:a}\n", "")
    err("[x]\na = ${b}\nb = ${c}\nc = ${a}\n", "cycle")
    err("[x]\na = ${a}\n", "cycle")


def test_blank_ends_continuation():
    err("[x]\na = 1\n\n  b\n", "line 4")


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
