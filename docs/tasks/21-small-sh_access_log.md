# 21. sh_access_log

Set: 29 small tasks. Language: bash. The model writes one file: `solution.sh`.

## Prompt

System message:

```
You are an expert software engineer. Reply with the complete contents of the requested file in a single fenced code block. Do not omit any part of the file.
```

User message (the task text, exactly as the model gets it; a `\n` in the task file is a real line break here too):

````markdown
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

Environment: GNU bash 5.2, GNU coreutils, GNU sed/grep/find, and `awk` is mawk (POSIX awk: do not rely on gawk-only features such as `asort`, `PROCINFO`, `gensub`, `strftime`). No Python, Perl or jq.
````

## What a correct result looks like

- The reply is one fenced code block with the whole `solution.sh`.
- Put it in a folder with the files below and run `bash test.sh`.
- Pass: the last line is `5/5 passed` and the exit code is 0 (the reference solution prints exactly that).
- Fail: any `FAIL <name>` line, a lower count, or a compile error. The FAIL line names the check and shows expected vs actual.
- The tests below hold the exact expected values: a few `check`/`assert`/`eq` lines are enough to spot-check a reply by hand.

## How to check

```bash
mkdir check && cd check
# save the model's code as solution.sh
# save from this card: test.sh, fixture_a.log, fixture_b.log, assert.sh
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
  /api/v1/items/7 1" "$(bash solution.sh fixture_a.log b.log.gz)"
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
  /api/v1/items/7 1" "$(bash solution.sh - < fixture_b.log)"
check only_malformed "requests: 0
malformed: 1
status:
top_ips:
top_paths:" "$(echo 'nope' | bash solution.sh -)"
check missing_rc 1 "$(bash solution.sh nope.log >/dev/null 2>&1; echo $?)"
check missing_out "" "$(bash solution.sh fixture_a.log nope.log 2>/dev/null)"
finish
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
