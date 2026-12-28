# 34. sh_log_report

Set: 12 joined tasks. Language: bash. The model writes one file: `solution.sh`.

## Prompt

System message:

```
You are an expert software engineer. Reply with the complete contents of the requested file in a single fenced code block. Do not omit any part of the file.
```

User message (the task text, exactly as the model gets it; a `\n` in the task file is a real line break here too):

````markdown
Write one bash script `solution.sh SUBCOMMAND ARGS...` with four subcommands. Parts 1-3 describe a script
`solution.sh ...`: implement each as the subcommand named in its heading, called as `solution.sh <subcommand>
ARGS...` with exactly the behaviour, output and exit codes described for the whole script. An unknown or missing
subcommand prints a usage message to stderr and exits 2.

## Part 1: subcommand `access`

Write `solution.sh LOGFILE...` that summarizes web server access logs in combined log format, e.g.

`203.0.113.9 - - [14/Nov/2026:10:02:03 +0300] "GET /api/v1/items?id=3 HTTP/1.1" 200 5120 "-" "curl/8.5"`

Files ending in `.gz` are read with `zcat`; `-` means stdin. Lines that don't match the format (wrong quoting,
non-numeric status) are counted as malformed and otherwise skipped. A size of `-` counts as 0 bytes.

Output exactly these sections:
```
requests: <number of valid lines>
malformed: <number of malformed lines>
status:
  <code> <count>          (one line per status code, ascending code)
top_ips:
  <ip> <total bytes>      (top 3 by total bytes, ties by ip ascending in byte order)
top_paths:
  <path> <count>          (top 3 request paths WITHOUT the query string, by count desc, ties path ascending)
```
A section with no entries still prints its header. Missing input files: message to stderr, exit 1, no output.

## Part 2: subcommand `words`

Write a bash script `solution.sh` that reads text on stdin and prints the N most frequent words.

Usage: `solution.sh [-n N] [-i]` (N defaults to 10). `-i` makes counting case-insensitive (words are
lowercased). A word is a maximal run of ASCII letters, digits and apostrophes, but leading/trailing apostrophes
are stripped and a token that is only apostrophes is ignored. Output lines are `COUNT WORD` (single space), sorted
by count descending, then word ascending in byte order (LC_ALL=C). Fewer than N distinct words prints all of them;
empty input prints nothing and exits 0. An invalid option or a non-positive/non-integer N prints a usage message to
stderr and exits 2.

## Part 3: subcommand `csv`

Write `solution.sh [-d DELIM] [-s] COLUMN [FILE]` that aggregates one column of an RFC 4180 CSV file with a header
row (reads stdin when FILE is absent).

- COLUMN is a header name (exact match) or `#N` for the 1-based column index.
- Fields may be quoted with `"`; quoted fields may contain the delimiter, `""` (an escaped quote) and newlines.
  Lines may end with `\n` or `\r\n`. DELIM is a single character (default `,`).
- Without `-s`, print the values of the column, one per line (embedded newlines in a value are printed as the
  two characters `\n`).
- With `-s`, print `count=C sum=S min=M max=X` over the numeric values (integers or decimals with optional
  sign, e.g. `-3`, `2.50`, `.5`); non-numeric and empty values are skipped and not counted. Numbers are printed
  with `%g` formatting. If there are no numeric values print `count=0`.
- A row with fewer fields than the header is treated as having empty fields. Unknown column: message to stderr,
  exit 3. Unterminated quote at end of input: message to stderr, exit 4, no stdout.

## Part 4: subcommand `report`

`solution.sh report [-n N] MANIFEST` summarizes the access logs listed in a manifest CSV, using the parts above.

- MANIFEST is a CSV file read with the rules of part 3 (default delimiter). Its column `log` lists log file paths
  (relative to the current directory, `.gz` allowed, in manifest order). An optional column `enabled`: only rows
  whose value is exactly `yes` are used; without that column every row is used. Rows with an empty `log` are skipped.
- Output: the `access` output (part 1) for all used logs together, followed by a section
  ```
  top_words:
    <count> <word>      (top N, default 3)
  ```
  over the request paths (without query string) of the valid log lines, counted with the rules of part 2 with `-i`.
  With no used logs, print the part 1 output for empty input followed by `top_words:`.
- Errors, all with a message on stderr and no stdout: N not a positive integer or an unknown option -> exit 2;
  no `log` column -> exit 3; unterminated quote in MANIFEST -> exit 4; MANIFEST or a used log missing -> exit 1.

Environment: GNU bash 5.2, GNU coreutils, GNU sed/grep/find, and `awk` is mawk (POSIX awk: do not rely on gawk-only features such as `asort`, `PROCINFO`, `gensub`, `strftime`). No Python, Perl or jq.
````

## What a correct result looks like

- The reply is one fenced code block with the whole `solution.sh`.
- Put it in a folder with the files below and run `bash test.sh`.
- Pass: the last line is `41/41 passed` and the exit code is 0 (the reference solution prints exactly that).
- Fail: any `FAIL <name>` line, a lower count, or a compile error. The FAIL line names the check and shows expected vs actual.
- The tests below hold the exact expected values: a few `check`/`assert`/`eq` lines are enough to spot-check a reply by hand.

## How to check

```bash
mkdir check && cd check
# save the model's code as solution.sh
# save from this card: test.sh, fixture.csv, fixture_a.log, fixture_b.log, assert.sh
bash test.sh
```

## Results that mention this task

- [config-study.md › Per-task discrimination, 12 joined tasks](../config-study.md#per-task-discrimination-12-joined-tasks)
- [ff-study.md › Step 3: FF smoke on the DeepSeek setups, seed 1](../ff-study.md#step-3-ff-smoke-on-the-deepseek-setups-seed-1)
- [ff-study.md › Seed 2 on the 12 joined tasks](../ff-study.md#seed-2-on-the-12-joined-tasks)
- [hosted-compare.md › Per task](../hosted-compare.md#per-task)
- [joined-failures.md › Inventory](../joined-failures.md#inventory)
- [joined-failures.md › Check a: the three tasks that almost never pass](../joined-failures.md#check-a-the-three-tasks-that-almost-never-pass)
- [joined-failures.md › Check b: tests that fail most often](../joined-failures.md#check-b-tests-that-fail-most-often)
- [joined-failures.md › Findings](../joined-failures.md#findings)
- [joined-failures.md › Rescore after two test fixes](../joined-failures.md#rescore-after-two-test-fixes)
- [joined-failures.md › Second rescore](../joined-failures.md#second-rescore)
- [joined-failures.md › Hidden tests against the task text](../joined-failures.md#hidden-tests-against-the-task-text)
- [joined-failures.md › Task text changes (new runs only)](../joined-failures.md#task-text-changes-new-runs-only)
- [joined-failures.md › Minimal fixes](../joined-failures.md#minimal-fixes)
- [joined-failures.md › Changed rows](../joined-failures.md#changed-rows)
- [joined-failures.md › Re-runs and limits](../joined-failures.md#re-runs-and-limits)
- [pair-eval-report.md › Joined tasks, seed 1 (Nov 26)](../pair-eval-report.md#joined-tasks-seed-1-nov-26)
- [pair-eval-report.md › Joined tasks 2, seed 1 (Nov 26-27)](../pair-eval-report.md#joined-tasks-2-seed-1-nov-26-27)
- [rounds-study.md › The same without sh_log_report](../rounds-study.md#the-same-without-sh_log_report)
- [rounds-study.md › Task by task](../rounds-study.md#task-by-task)
- [rounds-study.md › What kind of failure the new rounds fixed](../rounds-study.md#what-kind-of-failure-the-new-rounds-fixed)
- [rounds-study.md › Task-runs that never improved](../rounds-study.md#task-runs-that-never-improved)
- [rounds-study.md › Setup details](../rounds-study.md#setup-details)
- [rounds-study.md › Limits](../rounds-study.md#limits)
- [rounds-study.md › A3: pointing the model at its least confident lines](../rounds-study.md#a3-pointing-the-model-at-its-least-confident-lines)
- [rounds-study.md › C1-C5: loop experiments (done, Dec 13-15)](../rounds-study.md#c1-c5-loop-experiments-done-dec-13-15)

## Test file `test.sh`

```bash
source ./assert.sh

# --- access
gzip -c fixture_b.log > b.log.gz
check two_files "requests: 7
malformed: 2
status:
  200 4
  201 1
  304 1
  404 1
top_ips:
  203.0.113.9 5120
  10.0.0.1 1000
  198.51.100.2 300
top_paths:
  /api/v1/items 3
  /health 2
  /api/v1/items/7 1" "$(bash solution.sh access fixture_a.log b.log.gz)"
check stdin_and_ties "requests: 3
malformed: 0
status:
  200 2
  404 1
top_ips:
  10.0.0.3 122
  10.0.0.2 2
top_paths:
  /health 2
  /api/v1/items/7 1" "$(bash solution.sh access - < fixture_b.log)"
check only_malformed "requests: 0
malformed: 1
status:
top_ips:
top_paths:" "$(echo 'nope' | bash solution.sh access -)"
check missing_rc 1 "$(bash solution.sh access nope.log >/dev/null 2>&1; echo $?)"
check missing_out "" "$(bash solution.sh access fixture_a.log nope.log 2>/dev/null)"

# --- words
run() { bash solution.sh words "$@"; }

check basic "3 the
2 cat
1 a
1 sat" "$(printf 'the cat sat\nthe cat, a the\n' | run -n 4)"
check default_n "$(seq 1 12 | awk '{print 13-$1}' | sort -n | sed 's/^/1 /' | LC_ALL=C sort -k2,2 | head -10)" "$(seq 1 12 | run)"
check case "2 Foo
1 foo" "$(printf 'Foo foo Foo' | run)"
check case_i "3 foo" "$(printf 'Foo foo FOO' | run -i)"
check apostrophes "2 don't
1 rock
1 rock'n'roll" "$(printf "'don't' don't ''' rock'n'roll 'rock'" | run)"
check tie_order "1 B
1 a
1 b" "$(printf 'b a B' | run)"
check fewer "1 x" "$(printf 'x' | run -n 5)"
check empty "" "$(printf '' | run)"
check empty_rc 0 "$(printf '' | run >/dev/null; echo $?)"
check digits "2 42
1 x2" "$(printf '42 x2 42' | run)"
check bad_n 2 "$(echo a | run -n 0 >/dev/null 2>&1; echo $?)"
check bad_n2 2 "$(echo a | run -n abc >/dev/null 2>&1; echo $?)"
check bad_opt 2 "$(echo a | run -z >/dev/null 2>&1; echo $?)"
check bad_stderr 1 "$(echo a | run -z 2>&1 >/dev/null | grep -q . && echo 1)"

# --- csv
check names "alice
bob \"b\" smith
carol
dave
eve
x" "$(bash solution.sh csv name fixture.csv)"
check by_index_quoted_header "10
2.50

-3
abc
.5" "$(bash solution.sh csv '#3' fixture.csv)"
check sum "count=4 sum=10 min=-3 max=10" "$(bash solution.sh csv -s 'amount, EUR' fixture.csv)"
nv=$(bash solution.sh csv note < fixture.csv)
# the CRLF inside the quoted note may keep its CR: the task does not say whether it is part of the value
nv=${nv/$'multi\r\\nline'/'multi\nline'}
check newline_value 'plain
multi\nline
a,b


z' "$nv"
check none_numeric "count=0" "$(bash solution.sh csv -s name fixture.csv)"
printf 'a;b\n1;"x;y"\n2.5;z\n' > semi.csv
check delim "x;y
z" "$(bash solution.sh csv -d ';' b semi.csv)"
check delim_sum "count=2 sum=3.5 min=1 max=2.5" "$(bash solution.sh csv -d ';' -s a semi.csv)"
check unknown 3 "$(bash solution.sh csv nope fixture.csv >/dev/null 2>&1; echo $?)"
printf 'a\n"open\n' > bad.csv
check unterminated_rc 4 "$(bash solution.sh csv a bad.csv >/dev/null 2>&1; echo $?)"
check unterminated_out "" "$(bash solution.sh csv a bad.csv 2>/dev/null)"

# --- report
printf 'log,enabled\nfixture_a.log,yes\nb.log.gz,yes\nnope.log,no\n,yes\n' > m1.csv
check report "requests: 7
malformed: 2
status:
  200 4
  201 1
  304 1
  404 1
top_ips:
  203.0.113.9 5120
  10.0.0.1 1000
  198.51.100.2 300
top_paths:
  /api/v1/items 3
  /health 2
  /api/v1/items/7 1
top_words:
  4 api
  4 items
  4 v1" "$(bash solution.sh report m1.csv)"
printf 'name,log\nx,"fixture_b.log"\r\n' > m2.csv
check report_n_no_enabled_crlf "requests: 3
malformed: 0
status:
  200 2
  404 1
top_ips:
  10.0.0.3 122
  10.0.0.2 2
top_paths:
  /health 2
  /api/v1/items/7 1
top_words:
  2 health
  1 7
  1 api
  1 items
  1 v1" "$(bash solution.sh report -n 5 m2.csv)"
printf 'log,enabled\nfixture_b.log,no\n' > m3.csv
check report_none_used "requests: 0
malformed: 0
status:
top_ips:
top_paths:
top_words:" "$(bash solution.sh report m3.csv)"
printf 'file\nx\n' > m4.csv
check report_no_log_col 3 "$(bash solution.sh report m4.csv >/dev/null 2>&1; echo $?)"
printf 'log\n"x\n' > m5.csv
check report_unterminated 4 "$(bash solution.sh report m5.csv >/dev/null 2>&1; echo $?)"
printf 'log\nfixture_a.log\nmissing.log\n' > m6.csv
check report_missing_log 1 "$(bash solution.sh report m6.csv >/dev/null 2>&1; echo $?)"
check report_missing_log_out "" "$(bash solution.sh report m6.csv 2>/dev/null)"
check report_missing_manifest 1 "$(bash solution.sh report nope.csv >/dev/null 2>&1; echo $?)"
check report_bad_n 2 "$(bash solution.sh report -n 0 m1.csv >/dev/null 2>&1; echo $?)"
check report_bad_opt 2 "$(bash solution.sh report -z m1.csv >/dev/null 2>&1; echo $?)"
check bad_subcommand 2 "$(bash solution.sh bogus >/dev/null 2>&1; echo $?)"
check no_subcommand 2 "$(bash solution.sh >/dev/null 2>&1; echo $?)"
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

## Fixture `fixture_a.log`

```
203.0.113.9 - - [14/Nov/2026:10:02:03 +0300] "GET /api/v1/items?id=3 HTTP/1.1" 200 5120 "-" "curl/8.5"
198.51.100.2 - bob [14/Nov/2026:10:02:04 +0300] "POST /api/v1/items HTTP/1.1" 201 300 "https://x.test/a b" "Mozilla/5.0 (X11; Linux)"
203.0.113.9 - - [14/Nov/2026:10:02:05 +0300] "GET /static/app.js HTTP/2.0" 304 - "-" "Mozilla/5.0"
garbage line without format
10.0.0.1 - - [14/Nov/2026:10:02:06 +0300] "GET /api/v1/items?id=4&x=1 HTTP/1.1" 200 1000 "-" "curl/8.5"
10.0.0.1 - - [14/Nov/2026:10:02:07 +0300] "GET /health HTTP/1.1" 2OO 10 "-" "kube-probe"
```

## Fixture `fixture_b.log`

```
10.0.0.2 - - [14/Nov/2026:11:00:00 +0300] "GET /health HTTP/1.1" 200 2 "-" "kube-probe"
10.0.0.3 - - [14/Nov/2026:11:00:01 +0300] "GET /health HTTP/1.1" 200 2 "-" "kube-probe"
10.0.0.3 - - [14/Nov/2026:11:00:02 +0300] "DELETE /api/v1/items/7 HTTP/1.1" 404 120 "-" "curl/8.5"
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
