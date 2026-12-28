# 22. sh_csv_col

Set: 29 small tasks. Language: bash. The model writes one file: `solution.sh`.

## Prompt

System message:

```
You are an expert software engineer. Reply with the complete contents of the requested file in a single fenced code block. Do not omit any part of the file.
```

User message (the task text, exactly as the model gets it; a `\n` in the task file is a real line break here too):

```markdown
Write `solution.sh [-d DELIM] [-s] COLUMN [FILE]` that aggregates one column of an RFC 4180 CSV file with a header
row (reads stdin when FILE is absent).

- COLUMN is a header name (exact match) or `#N` for the 1-based column index.
- Fields may be quoted with `"`; quoted fields may contain the delimiter, `""` (an escaped quote) and newlines.
  Lines may end with `
` or `
`. DELIM is a single character (default `,`).
- Without `-s`, print the values of the column, one per line (embedded newlines in a value are printed as the
  two characters `
`).
- With `-s`, print `count=C sum=S min=M max=X` over the numeric values (integers or decimals with optional
  sign, e.g. `-3`, `2.50`, `.5`); non-numeric and empty values are skipped and not counted. Numbers are printed
  with `%g` formatting. If there are no numeric values print `count=0`.
- A row with fewer fields than the header is treated as having empty fields. Unknown column: message to stderr,
  exit 3. Unterminated quote at end of input: message to stderr, exit 4, no stdout.

Environment: GNU bash 5.2, GNU coreutils, GNU sed/grep/find, and `awk` is mawk (POSIX awk: do not rely on gawk-only features such as `asort`, `PROCINFO`, `gensub`, `strftime`). No Python, Perl or jq.
```

## What a correct result looks like

- The reply is one fenced code block with the whole `solution.sh`.
- Put it in a folder with the files below and run `bash test.sh`.
- Pass: the last line is `10/10 passed` and the exit code is 0 (the reference solution prints exactly that).
- Fail: any `FAIL <name>` line, a lower count, or a compile error. The FAIL line names the check and shows expected vs actual.
- The tests below hold the exact expected values: a few `check`/`assert`/`eq` lines are enough to spot-check a reply by hand.

## How to check

```bash
mkdir check && cd check
# save the model's code as solution.sh
# save from this card: test.sh, fixture.csv, assert.sh
bash test.sh
```

## Results that mention this task

- [config-study.md › Summary](../config-study.md#summary)
- [config-study.md › Per-task discrimination, 29 tasks](../config-study.md#per-task-discrimination-29-tasks)
- [config-study.md › 3. Review only after failed tests, V1 (`v1`, replay)](../config-study.md#3-review-only-after-failed-tests-v1-v1-replay)
- [ff-study.md › Step 3: FF smoke on the DeepSeek setups, seed 1](../ff-study.md#step-3-ff-smoke-on-the-deepseek-setups-seed-1)
- [ff-study.md › Smoke follow-up](../ff-study.md#smoke-follow-up)
- [hosted-compare.md › Per task](../hosted-compare.md#per-task)
- [pair-eval-report.md › Per task](../pair-eval-report.md#per-task)

## Test file `test.sh`

```bash
source ./assert.sh
check names "alice
bob \"b\" smith
carol
dave
eve
x" "$(bash solution.sh name fixture.csv)"
check by_index_quoted_header "10
2.50

-3
abc
.5" "$(bash solution.sh '#3' fixture.csv)"
check sum "count=4 sum=10 min=-3 max=10" "$(bash solution.sh -s 'amount, EUR' fixture.csv)"
check newline_value 'plain
multi\nline
a,b


z' "$(bash solution.sh note < fixture.csv)"
check none_numeric "count=0" "$(bash solution.sh -s name fixture.csv)"
printf 'a;b\n1;"x;y"\n2.5;z\n' > semi.csv
check delim "x;y
z" "$(bash solution.sh -d ';' b semi.csv)"
check delim_sum "count=2 sum=3.5 min=1 max=2.5" "$(bash solution.sh -d ';' -s a semi.csv)"
check unknown 3 "$(bash solution.sh nope fixture.csv >/dev/null 2>&1; echo $?)"
printf 'a\n"open\n' > bad.csv
check unterminated_rc 4 "$(bash solution.sh a bad.csv >/dev/null 2>&1; echo $?)"
check unterminated_out "" "$(bash solution.sh a bad.csv 2>/dev/null)"
finish
```

## Fixture `fixture.csv`

```
id,name,"amount, EUR",note
1,alice,10,plain
2,"bob ""b"" smith",2.50,"multi
line"
3,carol,,"a,b"
4,dave,-3,
5,eve,abc
6,"x",.5,"z"
```

## Helper `assert.sh`

```bash
PASSED=0
FAILED=0
if [[ -n ${CE_TESTS_ONLY:-} ]]; then
    declare -A CE_ONLY=()
    while IFS= read -r _ce_name; do CE_ONLY[$_ce_name]=1; done < "$CE_TESTS_ONLY"
fi

check() {
    local name="$1" expected="$2" actual="$3"
    [[ -n ${CE_TESTS_ONLY:-} && -z ${CE_ONLY[$name]:-} ]] && return 0
    if [[ "$expected" == "$actual" ]]; then
        PASSED=$((PASSED + 1))
        [[ -n ${CE_TEST_REPORT:-} ]] && printf 'PASS\t%s\t%s\n' "$name" "${BASH_LINENO[0]}" >> "$CE_TEST_REPORT"
    else
        FAILED=$((FAILED + 1))
        [[ -n ${CE_TEST_REPORT:-} ]] && printf 'FAIL\t%s\t%s\n' "$name" "${BASH_LINENO[0]}" >> "$CE_TEST_REPORT"
        printf 'FAIL %s\n  expected: %q\n  actual:   %q\n' "$name" "$expected" "$actual"
    fi
    return 0
}

finish() {
    echo "$PASSED/$((PASSED + FAILED)) passed"
    [[ $FAILED -eq 0 ]]
}
```
