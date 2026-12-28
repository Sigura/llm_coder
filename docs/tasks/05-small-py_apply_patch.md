# 05. py_apply_patch

Set: 29 small tasks. Language: python. The model writes one file: `solution.py`.

## Prompt

System message:

```
You are an expert software engineer. Reply with the complete contents of the requested file in a single fenced code block. Do not omit any part of the file.
```

User message (the task text, exactly as the model gets it; a `\n` in the task file is a real line break here too):

```markdown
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
```

## What a correct result looks like

- The reply is one fenced code block with the whole `solution.py`.
- Put it in a folder with the files below and run `python3 -s -E test.py`.
- Pass: the last line is `11/11 passed` and the exit code is 0 (the reference solution prints exactly that).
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
- [ff-study.md › Findings](../ff-study.md#findings)
- [hosted-compare.md › Per task](../hosted-compare.md#per-task)
- [pair-eval-report.md › Per task](../pair-eval-report.md#per-task)

## Test file `test.py`

```python
import difflib
from solution import apply_patch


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
