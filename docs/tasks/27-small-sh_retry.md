# 27. sh_retry

Set: 29 small tasks. Language: bash. The model writes one file: `solution.sh`.

## Prompt

System message:

```
You are an expert software engineer. Reply with the complete contents of the requested file in a single fenced code block. Do not omit any part of the file.
```

User message (the task text, exactly as the model gets it; a `\n` in the task file is a real line break here too):

```markdown
Write `solution.sh [-n ATTEMPTS] [-d DELAY] [-b FACTOR] [-r CODES] -- COMMAND [ARGS...]`, a retry wrapper.

- Runs COMMAND with its arguments exactly as given (spaces, globs, empty arguments preserved; no eval).
- Retries while COMMAND exits non-zero, up to ATTEMPTS total runs (default 3). Exit with COMMAND's last exit
  code; exit 0 as soon as it succeeds.
- `-d DELAY` seconds before the first retry (default 1, may be fractional like 0.2), multiplied by FACTOR after each
  retry (`-b`, default 2, may be fractional). Use `sleep`.
- `-r CODES`: comma-separated exit codes that are retryable; any other non-zero code stops immediately. Default:
  every non-zero code is retryable.
- Before each retry print to stderr exactly: `retry: attempt K/N failed with exit code C, sleeping S s` where K is
  the attempt that just failed (1-based), N is ATTEMPTS, and S is the delay formatted with `%g` semantics (e.g.
  `0.2`, `1`, `0.4`). Print nothing on the last failed attempt.
- COMMAND's own stdout/stderr pass through unchanged. stdin is passed to the first run only (later runs get
  /dev/null). Missing `--` or COMMAND, or invalid option values: usage to stderr, exit 64.

Environment: GNU bash 5.2, GNU coreutils, GNU sed/grep/find, and `awk` is mawk (POSIX awk: do not rely on gawk-only features such as `asort`, `PROCINFO`, `gensub`, `strftime`). No Python, Perl or jq.
```

## What a correct result looks like

- The reply is one fenced code block with the whole `solution.sh`.
- Put it in a folder with the files below and run `bash test.sh`.
- Pass: the last line is `18/18 passed` and the exit code is 0 (the reference solution prints exactly that).
- Fail: any `FAIL <name>` line, a lower count, or a compile error. The FAIL line names the check and shows expected vs actual.
- The tests below hold the exact expected values: a few `check`/`assert`/`eq` lines are enough to spot-check a reply by hand.

## How to check

```bash
mkdir check && cd check
# save the model's code as solution.sh
# save from this card: test.sh, assert.sh
bash test.sh
```

## Results that mention this task

- [config-study.md › Summary](../config-study.md#summary)
- [config-study.md › At a glance](../config-study.md#at-a-glance)
- [config-study.md › Per-task discrimination, 29 tasks](../config-study.md#per-task-discrimination-29-tasks)
- [config-study.md › 3. Review only after failed tests, V1 (`v1`, replay)](../config-study.md#3-review-only-after-failed-tests-v1-v1-replay)
- [ff-study.md › Step 3: FF smoke on the DeepSeek setups, seed 1](../ff-study.md#step-3-ff-smoke-on-the-deepseek-setups-seed-1)
- [ff-study.md › Smoke follow-up](../ff-study.md#smoke-follow-up)
- [hosted-compare.md › Per task](../hosted-compare.md#per-task)
- [pair-eval-report.md › Per task](../pair-eval-report.md#per-task)
- [rounds-study.md › No-progress stop (replay, Dec 13)](../rounds-study.md#no-progress-stop-replay-dec-13)

## Test file `test.sh`

```bash
source ./assert.sh
cat > flaky.sh <<'X'
#!/usr/bin/env bash
n=$(cat count 2>/dev/null || echo 0); n=$((n + 1)); echo $n > count
echo "run $n"
[[ $n -ge ${SUCCEED_AT:-99} ]] && exit 0
exit ${CODE:-3}
X
chmod +x flaky.sh
reset() { rm -f count; }

reset; out=$(SUCCEED_AT=3 bash solution.sh -d 0.01 -- ./flaky.sh 2>err); rc=$?
check succeed_rc 0 "$rc"
check succeed_out "run 1
run 2
run 3" "$out"
check succeed_err "retry: attempt 1/3 failed with exit code 3, sleeping 0.01 s
retry: attempt 2/3 failed with exit code 3, sleeping 0.02 s" "$(cat err)"

reset; bash solution.sh -n 4 -d 0.01 -b 1.5 -- ./flaky.sh >/dev/null 2>err; rc=$?
check fail_rc 3 "$rc"
check fail_err "retry: attempt 1/4 failed with exit code 3, sleeping 0.01 s
retry: attempt 2/4 failed with exit code 3, sleeping 0.015 s
retry: attempt 3/4 failed with exit code 3, sleeping 0.0225 s" "$(cat err)"
check fail_runs 4 "$(cat count)"

reset; CODE=5 bash solution.sh -r 3,4 -d 0.01 -- ./flaky.sh >/dev/null 2>err; rc=$?
check nonretryable_rc 5 "$rc"
check nonretryable_runs 1 "$(cat count)"
check nonretryable_err "" "$(cat err)"

reset; CODE=4 bash solution.sh -n 2 -r 3,4 -d 0.01 -- ./flaky.sh >/dev/null 2>/dev/null
check retryable_listed 2 "$(cat count)"

check args_preserved "[a b] [] [*] [\$HOME]" "$(bash solution.sh -n 1 -- printf '[%s] ' 'a b' '' '*' '$HOME' | sed 's/ $//')"
check stdin_first_only "x||" "$(cat > rd.sh <<'X'
read -r line; printf '%s|' "$line"; exit 1
X
printf "x\ny\n" | bash solution.sh -n 2 -d 0.01 -- bash rd.sh 2>/dev/null)"

start=$(date +%s%N); reset; bash solution.sh -n 3 -d 0.2 -b 1 -- ./flaky.sh >/dev/null 2>&1; end=$(date +%s%N)
ms=$(( (end - start) / 1000000 ))
check sleeps_happen 1 "$(( ms >= 380 && ms < 2000 ))"

check no_command 64 "$(bash solution.sh -n 2 >/dev/null 2>&1; echo $?)"
check no_dashdash 64 "$(bash solution.sh -n 2 true >/dev/null 2>&1; echo $?)"
check bad_n 64 "$(bash solution.sh -n x -- true >/dev/null 2>&1; echo $?)"
check bad_d 64 "$(bash solution.sh -d abc -- true >/dev/null 2>&1; echo $?)"
check default_success 0 "$(bash solution.sh -- true >/dev/null 2>&1; echo $?)"
finish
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
