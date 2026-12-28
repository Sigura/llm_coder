# 39. py_table

Set: 12 joined tasks. Language: python. The model writes one file: `solution.py`.

## Prompt

System message:

```
You are an expert software engineer. Reply with the complete contents of the requested file in a single fenced code block. Do not omit any part of the file.
```

User message (the task text, exactly as the model gets it; a `\n` in the task file is a real line break here too):

```markdown
Write one Python module for a plain-text table renderer. It consists of four parts; implement all of them in the
same file. The functions of parts 1-3 are tested on their own too, so keep their exact names and signatures.
Standard library only (`unicodedata` is allowed; `textwrap` is not).

## Part 1

Implement `display_width(s: str) -> int`, the number of terminal columns `s` takes:
- characters whose `unicodedata.east_asian_width` is `W` or `F` take 2 columns;
- combining marks (`unicodedata.combining(c) != 0`) and the zero-width characters U+200B, U+200C, U+200D and
  U+FE0F take 0 columns;
- every other character takes 1 column. Control characters (below U+0020, and U+007F) raise `ValueError`.

## Part 2

Implement `wrap(text: str, width: int) -> list[str]`, greedy word wrapping by display width (part 1).

- `width < 1` raises `ValueError`. Words are the runs of non-space characters, separated by one or more ASCII
  spaces; leading, trailing and repeated spaces are dropped. Text without words gives `[]`.
- Lines are filled greedily: a word goes on the current line (after one space) if the line then still fits in
  `width`; otherwise it starts a new line.
- A word wider than `width` is broken into pieces: the first piece fills the rest of the current line if at least
  one character fits after the separating space (the current line is empty, or it has room for the space and at
  least one more character), otherwise it starts on a new line; each piece takes as many characters as fit, and
  the last piece continues like an ordinary word. A wide (2-column) character never splits: if it does not fit,
  it moves to the next line; a character wider than `width` (a 2-column character with `width` 1) takes a line of
  its own. Characters of width 0 stay attached to the character before them.

## Part 3

Implement `parse_table(text: str) -> tuple[list[str], list[str], list[list[str]]]`, a parser for Markdown pipe
tables, returning `(header, aligns, rows)`.

- Non-blank lines only (blank lines are skipped). Every line must start and end with `|` after stripping
  surrounding spaces; cells are the parts between unescaped `|` characters, stripped of spaces. `\|` inside a cell
  stands for a literal `|` (no other escapes exist; a backslash elsewhere is literal).
- The first line is the header, the second the delimiter line, the rest are rows. Each delimiter cell is one or
  more `-`, optionally with a `:` at either or both ends: `:--` or `---` is `"left"`, `--:` is `"right"`, `:-:`
  is `"center"`.
- The delimiter line must have the same number of cells as the header. A row with fewer cells is padded with
  `""`; a row with more cells raises `ValueError`. Fewer than two lines, a line not wrapped in `|`, or a bad
  delimiter cell raise `ValueError`.

## Part 4: `render`

Implement `render(text: str, max_width: int) -> str` using the functions above: it parses a Markdown table with
`parse_table` and draws it as a boxed text table no wider than `max_width` display columns.

- Layout: every line is `| c1 | c2 | ... | cN |`, where each cell is padded to its column width `w_i`, so a line
  takes `sum(w_i) + 3 * N + 1` columns. Under the header comes a rule line `|-...-+-...-|`: `|`, then for each
  column `w_i + 2` dashes, joined by `+`, then `|`. No other rule lines, no trailing newline.
- Column widths: start with the natural width of each column (the widest cell, header included, by
  `display_width`, at least 1). A column's minimum width is the width of its widest single character (at least 1).
  While the table is wider than `max_width`, reduce by one the widest column that is still above its minimum (ties:
  the rightmost one). If no column can shrink and the table still does not fit, raise `ValueError`.
- Cells are wrapped with `wrap(cell, w_i)`; an empty cell is one empty line. A row (or the header) takes as many
  lines as its tallest cell; shorter cells are filled with blank lines at the bottom.
- Alignment within the column uses `aligns` for header and body alike: `left` pads on the right, `right` on the
  left, `center` puts the extra space on the right when the padding is odd.

Environment: Python 3.15 (CPython).
```

## What a correct result looks like

- The reply is one fenced code block with the whole `solution.py`.
- Put it in a folder with the files below and run `python3 -s -E test.py`.
- Pass: the last line is `20/20 passed` and the exit code is 0 (the reference solution prints exactly that).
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
- [joined-failures.md › Classes](../joined-failures.md#classes)
- [joined-failures.md › Check a: the three tasks that almost never pass](../joined-failures.md#check-a-the-three-tasks-that-almost-never-pass)
- [joined-failures.md › Hidden tests against the task text](../joined-failures.md#hidden-tests-against-the-task-text)
- [joined-failures.md › Minimal fixes](../joined-failures.md#minimal-fixes)
- [joined-failures.md › Changed rows](../joined-failures.md#changed-rows)
- [pair-eval-report.md › Joined tasks 2, seed 1 (Nov 26-27)](../pair-eval-report.md#joined-tasks-2-seed-1-nov-26-27)
- [rounds-study.md › Task by task](../rounds-study.md#task-by-task)
- [rounds-study.md › What kind of failure the new rounds fixed](../rounds-study.md#what-kind-of-failure-the-new-rounds-fixed)
- [rounds-study.md › Task-runs that never improved](../rounds-study.md#task-runs-that-never-improved)
- [rounds-study.md › Keep-best guard](../rounds-study.md#keep-best-guard)
- [rounds-study.md › Token confidence (log-probabilities)](../rounds-study.md#token-confidence-log-probabilities)
- [rounds-study.md › Setup details](../rounds-study.md#setup-details)
- [rounds-study.md › A2: only half of the tests as feedback](../rounds-study.md#a2-only-half-of-the-tests-as-feedback)
- [rounds-study.md › A3: pointing the model at its least confident lines](../rounds-study.md#a3-pointing-the-model-at-its-least-confident-lines)
- [rounds-study.md › B3: the marks in the full review setup, 4 rounds](../rounds-study.md#b3-the-marks-in-the-full-review-setup-4-rounds)
- [rounds-study.md › C1-C5: loop experiments (done, Dec 13-15)](../rounds-study.md#c1-c5-loop-experiments-done-dec-13-15)

## Test file `test.py`

```python
from solution import display_width, parse_table, render, wrap


def raises(fn, *args):
    try:
        fn(*args)
    except ValueError:
        return
    raise AssertionError(f"no ValueError for {fn.__name__}{args!r}")


# --- width
def test_width_basic():
    assert display_width("") == 0
    assert display_width("abc") == 3
    assert display_width("日本") == 4
    assert display_width("ｈｉ") == 4  # fullwidth
    assert display_width("ﾊ") == 1  # halfwidth katakana


def test_width_zero():
    assert display_width("e\u0301") == 1
    assert display_width("a\u200bb") == 2
    assert display_width("\u2764\ufe0f") == 1
    assert display_width("\u200d\u200c") == 0


def test_width_control():
    for s in ["a\tb", "\n", "x\x7f", "\x00"]:
        raises(display_width, s)


# --- wrap
def test_wrap_greedy():
    assert wrap("the quick brown fox", 10) == ["the quick", "brown fox"]
    assert wrap("  a   b  ", 5) == ["a b"]
    assert wrap("one two", 7) == ["one two"]
    assert wrap("one two", 6) == ["one", "two"]
    assert wrap("", 3) == [] and wrap("   ", 3) == []


def test_wrap_long_word():
    assert wrap("abcdefghij", 4) == ["abcd", "efgh", "ij"]
    assert wrap("ab cdefghij", 5) == ["ab cd", "efghi", "j"]
    assert wrap("ab cdefghij xy", 5) == ["ab cd", "efghi", "j xy"]
    # no room for the space plus one character: the long word starts a new line
    assert wrap("abcd efghijk", 5) == ["abcd", "efghi", "jk"]
    assert wrap("abc efghijk", 5) == ["abc e", "fghij", "k"]


def test_wrap_wide():
    assert wrap("日本語テキスト", 5) == ["日本", "語テ", "キス", "ト"]
    assert wrap("a 日本語", 4) == ["a 日", "本語"]
    assert wrap("ab 日本語", 4) == ["ab", "日本", "語"]
    assert wrap("日本", 1) == ["日", "本"]
    assert wrap("a日b", 1) == ["a", "日", "b"]


def test_wrap_zero_width_attached():
    assert wrap("cafe\u0301s", 4) == ["cafe\u0301", "s"]
    assert wrap("ab\u200bcd", 2) == ["ab\u200b", "cd"]


def test_wrap_errors():
    raises(wrap, "abc", 0)
    raises(wrap, "a\tb", 5)


# --- parse
def test_parse_basic():
    text = "| Name | Qty |\n|:-----|----:|\n| apple | 3 |\n|pear|10|\n"
    assert parse_table(text) == (["Name", "Qty"], ["left", "right"], [["apple", "3"], ["pear", "10"]])


def test_parse_aligns_and_padding():
    text = "\n  | a | b | c | d |  \n|---|:-:|-:|:--|\n\n| 1 |\n| | x | | |\n"
    assert parse_table(text) == (["a", "b", "c", "d"], ["left", "center", "right", "left"],
                                 [["1", "", "", ""], ["", "x", "", ""]])


def test_parse_escapes():
    text = r"| expr | note |" + "\n|-|-|\n" + r"| a \| b | back\slash |" + "\n" + r"| \\| x |"
    assert parse_table(text) == (["expr", "note"], ["left", "left"], [["a | b", "back\\slash"], ["\\| x", ""]])


def test_parse_header_only():
    assert parse_table("|x|\n|-|") == (["x"], ["left"], [])


def test_parse_errors():
    for text in ["", "| a |", "| a |\n| - | - |", "| a | b |\n| - |", "a | b\n|-|-|", "| a | b\n|-|-|",
                 "| a |\n| x |", "| a |\n| : |", "| a |\n| -:- |", "| a |\n|-|\n| 1 | 2 |",
                 "| a |\n|-|\nrow", "| a \\|\n|-|"]:
        raises(parse_table, text)


# --- integration
def test_render_natural():
    text = "| Name | Qty |\n|:-----|----:|\n| apple | 3 |\n| fig | 10 |"
    assert render(text, 80) == ("| Name  | Qty |\n"
                                "|-------+-----|\n"
                                "| apple |   3 |\n"
                                "| fig   |  10 |")


def test_render_center_and_empty():
    text = "| a | b |\n|:-:|:-:|\n| x |  |\n| wide | yy |"
    assert render(text, 80) == ("|  a   | b  |\n"
                                "|------+----|\n"
                                "|  x   |    |\n"
                                "| wide | yy |")


def test_render_shrinks_widest_rightmost():
    text = "| k | description |\n|---|---|\n| id | the unique key of a row |"
    # natural widths 2 and 23 (32 cols): shrink only the description column down to 14 -> 2+14+7 = 23
    assert render(text, 23) == ("| k  | description    |\n"
                                "|----+----------------|\n"
                                "| id | the unique key |\n"
                                "|    | of a row       |")
    # ties: two columns of width 4 -> the rightmost shrinks first
    text = "| aaaa | bbbb |\n|-|-|"
    assert render(text, 14) == ("| aaaa | bbb |\n"
                                "|      | b   |\n"
                                "|------+-----|")


def test_render_multiline_header_alignment():
    text = "| unit price | n |\n|--:|:-:|\n| 5 | 12 |"
    # natural 10 and 2 -> 19 cols; at 15 the price column shrinks to 6
    assert render(text, 15) == ("|   unit | n  |\n"
                                "|  price |    |\n"
                                "|--------+----|\n"
                                "|      5 | 12 |")


def test_render_wide_chars():
    text = "| 名前 | x |\n|-|-|\n| 日本語 | 1 |"
    assert render(text, 80) == ("| 名前   | x |\n"
                                "|--------+---|\n"
                                "| 日本語 | 1 |")
    # minimum of the CJK column is 2, of x is 1: 2 + 1 + 7 = 10
    assert render(text, 10) == ("| 名 | x |\n"
                                "| 前 |   |\n"
                                "|----+---|\n"
                                "| 日 | 1 |\n"
                                "| 本 |   |\n"
                                "| 語 |   |")
    raises(render, text, 9)


def test_render_escaped_pipe_and_padding_row():
    text = "| a | b |\n|-|-|\n| x\\|y |"
    assert render(text, 80) == ("| a   | b |\n"
                                "|-----+---|\n"
                                "| x|y |   |")


def test_render_errors():
    raises(render, "| a |\n| x |", 80)
    raises(render, "| a | b |\n|-|-|", 8)
    raises(render, "| a\tb |\n|-|", 80)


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
