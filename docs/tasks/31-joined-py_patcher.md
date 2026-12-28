# 31. py_patcher

Set: 12 joined tasks. Language: python. The model writes one file: `solution.py`.

## Prompt

System message:

```
You are an expert software engineer. Reply with the complete contents of the requested file in a single fenced code block. Do not omit any part of the file.
```

User message (the task text, exactly as the model gets it; a `\n` in the task file is a real line break here too):

```markdown
Write one Python module for a small patch-recipe tool. It consists of four parts; implement all of them in the
same file. The functions of parts 1-3 are tested on their own too, so keep their exact names and signatures.

## Part 1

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

## Part 2

Implement `apply_patch(original: str, diff: str) -> str` that applies a unified diff (as produced by
`diff -u` / `git diff`, single file) to `original` and returns the patched text.

- Ignore any lines before the first `@@` hunk header (`---`, `+++`, `diff --git`, `index ...`).
- Hunk header: `@@ -l,s +l,s @@ optional section text`. A missing `,s` means a count of 1. A count of 0 with
  start l means "after line l" (l may be 0 for the start of the file).
- Hunk body lines start with ` ` (context), `-` (removed) or `+` (added). The line `\ No newline at end of file`
  refers to the preceding body line: that line has no trailing newline in its version (old for `-`/context,
  new for `+`/context).
- Apply hunks in order. Each hunk must match at exactly its stated old line number, taking into account the
  line-count changes of earlier hunks. If context or removed lines don't match the text exactly, or the counts in the
  header disagree with the body, raise `ValueError`.
- Lines are split keeping their newline characters; the result must preserve the presence/absence of the final
  newline correctly.

## Part 3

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

## Part 4: `apply_recipe`

Implement `apply_recipe(recipe: str, files: dict[str, str], patches: dict[str, str], env: dict[str, str]) ->
dict[str, str]` using the functions above. It returns the new file contents; `files` must not be mutated.

- `recipe` is INI text read with `load_ini` (its errors propagate). Every section except `""` is one step, applied
  in the order the sections first appear in the text. Keys of a step:
  - `file` (required): the target path. After the INI interpolation, the value is expanded with
    `split_command(value, env)` and must give exactly one word, else `ValueError`. INI interpolation runs
    first, so a shell expansion is written with `$$` in the recipe: `file = $${SRC:-src}/app.py`.
  - `patch` (required): a key of `patches`, the unified diff to apply; an unknown name raises `ValueError`.
  - `enabled` (optional, default `true`): `true` or `false`, case-insensitive; any other value raises `ValueError`.
    A disabled step is skipped entirely (its `file` and `patch` are still required but not checked further).
- A missing required key raises `ValueError`. The diff is applied with `apply_patch` to the file's current content
  (the result of earlier steps; a path not in `files` starts as `""`), and its `ValueError` propagates.

Environment: Python 3.15 (CPython).
```

## What a correct result looks like

- The reply is one fenced code block with the whole `solution.py`.
- Put it in a folder with the files below and run `python3 -s -E test.py`.
- Pass: the last line is `29/29 passed` and the exit code is 0 (the reference solution prints exactly that).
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

- [config-study.md › Per-task discrimination, 12 joined tasks](../config-study.md#per-task-discrimination-12-joined-tasks)
- [ff-study.md › Step 3: FF smoke on the DeepSeek setups, seed 1](../ff-study.md#step-3-ff-smoke-on-the-deepseek-setups-seed-1)
- [ff-study.md › Seed 2 on the 12 joined tasks](../ff-study.md#seed-2-on-the-12-joined-tasks)
- [hosted-compare.md › Per task](../hosted-compare.md#per-task)
- [joined-failures.md › Inventory](../joined-failures.md#inventory)
- [joined-failures.md › Hidden tests against the task text](../joined-failures.md#hidden-tests-against-the-task-text)
- [joined-failures.md › Changed rows](../joined-failures.md#changed-rows)
- [pair-eval-report.md › Joined tasks, seed 1 (Nov 26)](../pair-eval-report.md#joined-tasks-seed-1-nov-26)
- [rounds-study.md › Task by task](../rounds-study.md#task-by-task)
- [rounds-study.md › What kind of failure the new rounds fixed](../rounds-study.md#what-kind-of-failure-the-new-rounds-fixed)
- [rounds-study.md › Task-runs that never improved](../rounds-study.md#task-runs-that-never-improved)
- [rounds-study.md › Token confidence (log-probabilities)](../rounds-study.md#token-confidence-log-probabilities)
- [rounds-study.md › A2: only half of the tests as feedback](../rounds-study.md#a2-only-half-of-the-tests-as-feedback)
- [rounds-study.md › A3: pointing the model at its least confident lines](../rounds-study.md#a3-pointing-the-model-at-its-least-confident-lines)
- [rounds-study.md › C1-C5: loop experiments (done, Dec 13-15)](../rounds-study.md#c1-c5-loop-experiments-done-dec-13-15)

## Test file `test.py`

```python
import difflib

from solution import apply_patch, apply_recipe, load_ini, split_command
from solution import split_command as sp


# --- py_shell_split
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


# --- py_apply_patch
def mkdiff(a, b, n=3):
    lines = list(difflib.unified_diff(a.splitlines(True), b.splitlines(True), "a/f", "b/f", n=n))
    out = []
    for l in lines:
        if l.endswith("\n"):
            out.append(l)
        else:
            out.append(l + "\n\\ No newline at end of file\n")
    return "".join(out)


A = "".join(f"line {i}\n" for i in range(1, 31))


def roundtrip(a, b, n=3):
    assert apply_patch(a, mkdiff(a, b, n)) == b


def test_single_change():
    roundtrip(A, A.replace("line 10\n", "LINE TEN\n"))


def test_multiple_hunks_shift():
    b = A.replace("line 3\n", "x\ny\nz\n").replace("line 20\n", "").replace("line 28\n", "28a\n28b\n")
    roundtrip(A, b)
    roundtrip(A, b, n=1)
    roundtrip(A, b, n=0)


def test_insert_at_start_and_end():
    roundtrip(A, "new first\n" + A + "new last\n")
    roundtrip(A, "new first\n" + A + "new last\n", n=0)


def test_delete_everything():
    roundtrip("a\nb\n", "")
    roundtrip("", "a\nb\n")


def test_no_newline_at_eof():
    roundtrip("a\nb\nc", "a\nb\nc\n")
    roundtrip("a\nb\nc\n", "a\nb\nc")
    roundtrip("a\nb\nc", "a\nB\nc")
    roundtrip("a\nb\nc", "a\nb\nd")


def test_headers_and_section_text():
    diff = (
        "diff --git a/f b/f\nindex 123..456 100644\n--- a/f\n+++ b/f\n"
        "@@ -2,3 +2,3 @@ def foo():\n line 2\n-line 3\n+LINE 3\n line 4\n"
    )
    assert apply_patch(A, diff) == A.replace("line 3\n", "LINE 3\n")


def test_count_omitted():
    diff = "@@ -1 +1 @@\n-a\n+b\n"
    assert apply_patch("a\nc\n", diff) == "b\nc\n"


def test_context_mismatch():
    diff = mkdiff(A, A.replace("line 10\n", "X\n"))
    try:
        apply_patch(A.replace("line 9\n", "line nine\n"), diff)
    except ValueError:
        pass
    else:
        raise AssertionError("expected ValueError on context mismatch")


def test_wrong_position():
    diff = "@@ -5,1 +5,1 @@\n-line 4\n+X\n"
    try:
        apply_patch(A, diff)
    except ValueError:
        pass
    else:
        raise AssertionError("must not fuzz to another line")


def test_bad_counts():
    diff = "@@ -1,3 +1,3 @@\n line 1\n-line 2\n+X\n"
    try:
        apply_patch(A, diff)
    except ValueError:
        pass
    else:
        raise AssertionError("header counts disagree with body")


def test_crlf_preserved():
    a = "a\r\nb\r\nc\r\n"
    b = "a\r\nB\r\nc\r\n"
    roundtrip(a, b)


# --- py_ini_interp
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


def test_ini_errors():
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


# --- integration
APP = "import os\n\n\ndef main():\n    print('hi')\n"
APP2 = "import os\n\n\ndef main():\n    print('hello')\n"
APP3 = "import os\nimport sys\n\n\ndef main():\n    print('hello')\n"
PATCHES = {"greet": mkdiff(APP, APP2), "sys": mkdiff(APP2, APP3), "readme": mkdiff("", "# App\n"),
           "bad": mkdiff("x\n", "y\n")}


def test_recipe_in_order():
    recipe = "[greet]\nfile = $${SRC:-src}/app.py\npatch = greet\n\n[imports]\nfile = src/app.py\npatch = sys\n"
    files = {"src/app.py": APP}
    assert apply_recipe(recipe, files, PATCHES, {}) == {"src/app.py": APP3}
    assert files == {"src/app.py": APP}


def test_recipe_env_quotes_and_new_file():
    # fully double-quoted INI values lose their quotes, so the shell quoting is single quotes here
    recipe = "[r]\nfile = $$ROOT/'READ ME.md'\npatch = readme\n"
    assert apply_recipe(recipe, {}, PATCHES, {"ROOT": "docs"}) == {"docs/READ ME.md": "# App\n"}


def test_recipe_interpolation_and_disabled():
    recipe = ("[one]\nname = app.py\nfile = lib/${name}\npatch = greet\n"
              "[two]\nfile = ${one:file}\npatch = sys\nenabled = FALSE\n"
              "[three]\nfile = a b\npatch = missing\nenabled = false\n")
    assert apply_recipe(recipe, {"lib/app.py": APP}, PATCHES, {}) == {"lib/app.py": APP2}
    assert apply_recipe(recipe.replace("FALSE", "True"), {"lib/app.py": APP}, PATCHES, {}) == {"lib/app.py": APP3}


def test_recipe_order_of_first_appearance():
    recipe = "[b]\nfile = f\npatch = sys\n[a]\nfile = f\npatch = greet\n[b]\nenabled = true\n"
    try:
        apply_recipe(recipe, {"f": APP}, PATCHES, {})
    except ValueError:
        pass
    else:
        raise AssertionError("step b runs first, its context does not match APP")
    recipe = "[a]\nfile = f\npatch = greet\n[b]\nfile = f\npatch = sys\n[a]\nenabled = true\n"
    assert apply_recipe(recipe, {"f": APP}, PATCHES, {}) == {"f": APP3}


def test_recipe_errors():
    for recipe in ["[s]\npatch = greet\n", "[s]\nfile = f\n", "[s]\nfile = a b\npatch = greet\n",
                   "[s]\nfile = $$NONE\npatch = greet\n", "[s]\nfile = f\npatch = nope\n",
                   "[s]\nfile = f\npatch = greet\nenabled = yes\n", "[s]\nfile = f\npatch = bad\n",
                   "[s\nfile = f\n"]:
        try:
            apply_recipe(recipe, {"f": APP}, PATCHES, {})
        except ValueError:
            continue
        raise AssertionError(f"no ValueError for {recipe!r}")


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
