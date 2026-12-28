# 38. py_splitter

Set: 12 joined tasks. Language: python. The model writes one file: `solution.py`.

## Prompt

System message:

```
You are an expert software engineer. Reply with the complete contents of the requested file in a single fenced code block. Do not omit any part of the file.
```

User message (the task text, exactly as the model gets it; a `\n` in the task file is a real line break here too):

```markdown
Write one Python module for a small expense splitter. It consists of four parts; implement all of them in the
same file. The functions of parts 1-3 are tested on their own too, so keep their exact names and signatures.
Standard library only.

## Part 1

Implement two functions for money amounts kept as integer cents.

`parse_amount(s: str) -> int` returns the amount in cents.
- Surrounding whitespace is ignored. Then: an optional `-`, an integer part, an optional fraction.
- The integer part is either plain digits (`1234`) or digits grouped with commas: a first group of 1-3 digits,
  then groups of exactly 3 digits each preceded by a comma (`1,234,567`). Mixed forms (`12,34`, `1234,567`,
  `,123`) are invalid.
- The fraction is `.` followed by 1 or 2 digits (`12.5` is 1250 cents). `12.` and `.5` are invalid.
- `-0` and `-0.00` give 0. Anything else (empty input, other characters, a `+` sign, spaces inside) raises
  `ValueError`.

`format_amount(cents: int) -> str` is the inverse in canonical form: an optional `-`, the integer part with comma
thousands separators, `.` and exactly 2 digits, e.g. `-123456` -> `-1,234.56`, `5` -> `0.05`, `0` -> `0.00`.

## Part 2

Implement `read_csv(text: str) -> list[dict[str, str]]`, a CSV reader. Do not use the `csv` module.

- Fields are separated by `,`, records by `\n` or `\r\n` (a trailing line break after the last record is
  allowed).
- A field may be enclosed in double quotes; inside, `""` stands for one quote and commas and line breaks are
  literal. A quote inside an unquoted field, anything other than `,` or a line break after a closing quote, or an
  unterminated quoted field raise `ValueError`.
- The first record is the header. Header names must be non-empty and unique, else `ValueError`.
- Every other record becomes a dict mapping header names to field values (values are not stripped). A record with
  a different number of fields than the header raises `ValueError`. Empty lines (a record with no characters at
  all) are skipped anywhere. Input with no header record raises `ValueError`.

## Part 3

Implement `allocate(total: int, weights: list[int]) -> list[int]`, which splits an integer amount (may be
negative) into parts proportional to `weights`, summing exactly to `total`.

- Each part first gets `floor(|total| * w / W)` where `W` is the sum of the weights. The leftover units go one
  each to the parts with the largest remainders `|total| * w mod W`; ties go to the lower index. For a negative
  `total`, split `|total|` this way and negate every part.
- An empty list, a negative weight, or a zero weight sum raises `ValueError`. Zero weights are allowed otherwise.

## Part 4: `settle`

Implement `settle(csv_text: str) -> list[str]` using the functions above.

- `csv_text` is read with `read_csv`. It must have the columns `payer`, `amount` and `split` (other columns are
  ignored), else `ValueError`.
- Each record is one expense: `payer` (stripped, non-empty) paid `amount` (`parse_amount`). `split` lists who
  shares it, separated by `;`: each item is `name` or `name*weight` (weight a positive integer without sign,
  default 1); names are stripped and must be non-empty; a name may appear only once per record. The amount is
  split with `allocate` over these weights in the listed order.
- A person's balance is everything they paid minus every share they owe. Balances are kept as integer cents.
- Settle debts greedily: while some balance is not zero, take the person with the most negative balance (the
  debtor) and the person with the most positive balance (the creditor), ties broken by the alphabetically first
  name, and move `min(-debt, credit)` from the debtor to the creditor. Each move is one line
  `"<debtor> -> <creditor>: <format_amount(moved)>"`; return the lines in the order they were produced.
- Any invalid input raises `ValueError`.

Environment: Python 3.15 (CPython).
```

## What a correct result looks like

- The reply is one fenced code block with the whole `solution.py`.
- Put it in a folder with the files below and run `python3 -s -E test.py`.
- Pass: the last line is `21/21 passed` and the exit code is 0 (the reference solution prints exactly that).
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
- [pair-eval-report.md › Joined tasks 2, seed 1 (Nov 26-27)](../pair-eval-report.md#joined-tasks-2-seed-1-nov-26-27)
- [rounds-study.md › Task by task](../rounds-study.md#task-by-task)
- [rounds-study.md › What kind of failure the new rounds fixed](../rounds-study.md#what-kind-of-failure-the-new-rounds-fixed)
- [rounds-study.md › Task-runs that never improved](../rounds-study.md#task-runs-that-never-improved)
- [rounds-study.md › Keep-best guard](../rounds-study.md#keep-best-guard)
- [rounds-study.md › A2: only half of the tests as feedback](../rounds-study.md#a2-only-half-of-the-tests-as-feedback)
- [rounds-study.md › A3: pointing the model at its least confident lines](../rounds-study.md#a3-pointing-the-model-at-its-least-confident-lines)
- [rounds-study.md › B3: the marks in the full review setup, 4 rounds](../rounds-study.md#b3-the-marks-in-the-full-review-setup-4-rounds)
- [rounds-study.md › C1-C5: loop experiments (done, Dec 13-15)](../rounds-study.md#c1-c5-loop-experiments-done-dec-13-15)

## Test file `test.py`

```python
from solution import allocate, format_amount, parse_amount, read_csv, settle


def raises(fn, *args):
    try:
        fn(*args)
    except ValueError:
        return
    raise AssertionError(f"no ValueError for {fn.__name__}{args!r}")


# --- amounts
def test_parse_plain():
    assert parse_amount("12") == 1200
    assert parse_amount("12.5") == 1250
    assert parse_amount("12.05") == 1205
    assert parse_amount(" 0.99 ") == 99
    assert parse_amount("007") == 700


def test_parse_grouped_and_negative():
    assert parse_amount("1,234") == 123400
    assert parse_amount("1,234,567.89") == 123456789
    assert parse_amount("-1,000.1") == -100010
    assert parse_amount("-0") == 0
    assert parse_amount("-0.00") == 0


def test_parse_invalid():
    for s in ["", " ", "12.", ".5", "1.234", "12,34", "1234,567", ",123", "1,2345", "+5", "- 5", "1 000", "1e3",
              "12.5.0", "abc", "--1", "1,234."]:
        raises(parse_amount, s)


def test_format():
    assert format_amount(0) == "0.00"
    assert format_amount(5) == "0.05"
    assert format_amount(-5) == "-0.05"
    assert format_amount(123456) == "1,234.56"
    assert format_amount(-123456789) == "-1,234,567.89"
    assert format_amount(100000) == "1,000.00"
    assert format_amount(99999) == "999.99"


def test_roundtrip():
    for c in [0, 1, -1, 99, 100, 101, 999999, 1000000, -987654321]:
        assert parse_amount(format_amount(c)) == c


# --- csv
def test_csv_basic():
    assert read_csv("a,b\n1,2\n3,4\n") == [{"a": "1", "b": "2"}, {"a": "3", "b": "4"}]
    assert read_csv("a,b\r\n1,2\r\n3,4") == [{"a": "1", "b": "2"}, {"a": "3", "b": "4"}]
    assert read_csv("a\n") == []
    assert read_csv("a, b\n x ,\n") == [{"a": " x ", " b": ""}]


def test_csv_quotes():
    text = 'name,note\n"Smith, J","said ""hi""\nthen left"\n"",x\n'
    assert read_csv(text) == [{"name": "Smith, J", "note": 'said "hi"\nthen left'}, {"name": "", "note": "x"}]
    assert read_csv('a,b\n"x\r\ny",2\r\n') == [{"a": "x\r\ny", "b": "2"}]


def test_csv_empty_lines():
    assert read_csv("\n\na,b\n\n1,2\n\n\n3,4\n\n") == [{"a": "1", "b": "2"}, {"a": "3", "b": "4"}]
    assert read_csv('a\n""\n') == [{"a": ""}]


def test_csv_errors():
    for text in ["", "\n\n", "a,b\n1\n", "a,b\n1,2,3\n", "a,a\n1,2\n", "a,,b\n1,2,3\n", 'a\n"open\n',
                 'a\nx"y\n', 'a,b\n"x"y,2\n', 'a,b\n"x" ,2\n', ',\n1,2\n']:
        raises(read_csv, text)


# --- allocate
def test_allocate_even_and_remainders():
    assert allocate(100, [1, 1, 1]) == [34, 33, 33]
    assert allocate(101, [1, 1, 1]) == [34, 34, 33]
    assert allocate(10, [1, 2, 3]) == [2, 3, 5]
    assert allocate(7, [5, 5]) == [4, 3]
    assert allocate(0, [3, 1]) == [0, 0]


def test_allocate_largest_remainder_not_first():
    # 100 * [1, 3, 3] / 7 -> 14.28, 42.86, 42.86: the two larger remainders get the units
    assert allocate(100, [1, 3, 3]) == [14, 43, 43]
    assert allocate(5, [2, 1, 1, 1]) == [2, 1, 1, 1]
    assert allocate(3, [1, 1, 1, 1, 1]) == [1, 1, 1, 0, 0]


def test_allocate_negative_and_zero_weights():
    assert allocate(-100, [1, 1, 1]) == [-34, -33, -33]
    assert allocate(-10, [1, 2, 3]) == [-2, -3, -5]
    assert allocate(10, [0, 1, 0, 1]) == [0, 5, 0, 5]
    assert allocate(11, [0, 1, 0, 1]) == [0, 6, 0, 5]


def test_allocate_errors():
    for w in [[], [0], [0, 0], [1, -1], [-1, 2]]:
        raises(allocate, 10, w)


def test_allocate_sums():
    for total in [-1001, -7, 0, 1, 99, 1000003]:
        for w in [[1], [1, 2], [7, 0, 3], [1] * 9, [13, 17, 19, 23]]:
            parts = allocate(total, w)
            assert sum(parts) == total and len(parts) == len(w)


# --- integration
def test_settle_simple():
    text = "payer,amount,split\nann,30,ann;bob;cy\n"
    assert settle(text) == ["bob -> ann: 10.00", "cy -> ann: 10.00"]


def test_settle_greedy_order():
    text = ("date,payer,amount,split,memo\n"
            "d1,ann,90.00,ann;bob;cy,dinner\n"
            "d2,bob,1,200.5,bob*2;dan,\"hotel, 2 nights\"\n")
    try:
        settle(text)
    except ValueError:
        pass
    else:
        raise AssertionError("record with too many fields was accepted")
    text = ('date,payer,amount,split,memo\n'
            'd1,ann,90.00,ann;bob;cy,dinner\n'
            'd2,bob,"1,200.5",bob*2;dan,"hotel, 2 nights"\n')
    # ann +60, bob -30 + 1200.50 - 800.33 = 370.17, cy -30, dan -400.17
    assert settle(text) == ["dan -> bob: 370.17", "cy -> ann: 30.00", "dan -> ann: 30.00"]


def test_settle_ties_and_names():
    text = "payer,amount,split\n zed ,10, amy ; zed \nbea,10,amy;bea\n"
    # zed +5, amy -10, bea +5: ties between creditors go to the alphabetically first name
    assert settle(text) == ["amy -> bea: 5.00", "amy -> zed: 5.00"]


def test_settle_rounding_cents():
    text = "payer,amount,split\nann,0.10,ann;bob;cy\nbob,0.10,bob;cy;ann\n"
    # first: ann,bob,cy get 4,3,3; second: bob,cy,ann get 4,3,3 -> ann +10-4-3=3, bob +10-3-4=3, cy -6
    assert settle(text) == ["cy -> ann: 0.03", "cy -> bob: 0.03"]


def test_settle_weights_and_refund():
    text = "payer,amount,split\nann,100,ann*1;bob*3\nbob,-20,ann;bob\n"
    # ann +100-25+10 = 85, bob -75-20+10 = -85
    assert settle(text) == ["bob -> ann: 85.00"]


def test_settle_already_even():
    assert settle("payer,amount,split\nann,10,ann\nbob,5,ann;bob\nann,5,ann;bob\n") == []
    assert settle("payer,amount,split\n") == []


def test_settle_errors():
    for text in ["payer,amount\nann,1\n", "payer,amount,split\n,1,ann\n", "payer,amount,split\nann,1.234,ann\n",
                 "payer,amount,split\nann,1,ann;;bob\n", "payer,amount,split\nann,1,ann;ann\n",
                 "payer,amount,split\nann,1,ann*0\n", "payer,amount,split\nann,1,ann*-1\n",
                 "payer,amount,split\nann,1,ann*x\n", "payer,amount,split\nann,1,ann*+2\n",
                 "payer,amount\n", "payer,amount,split\nann,1,\n"]:
        raises(settle, text)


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
