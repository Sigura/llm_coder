# 35. sh_ops

Set: 12 joined tasks. Language: bash. The model writes one file: `solution.sh`.

## Prompt

System message:

```
You are an expert software engineer. Reply with the complete contents of the requested file in a single fenced code block. Do not omit any part of the file.
```

User message (the task text, exactly as the model gets it; a `\n` in the task file is a real line break here too):

```markdown
Write one bash script `solution.sh SUBCOMMAND ARGS...` with four subcommands. Parts 1-3 describe a script
`solution.sh ...`: implement each as the subcommand named in its heading, called as `solution.sh <subcommand>
ARGS...` with exactly the behaviour, output and exit codes described for the whole script. An unknown or missing
subcommand prints a usage message to stderr and exits 2.

## Part 1: subcommand `dotenv`

Write `solution.sh FILE` that converts a dotenv file into shell code that is safe to `eval` in bash.

Input rules, per line:
- Blank lines and lines whose first non-blank character is `#` are skipped.
- An optional leading `export ` is allowed. Then `KEY=VALUE`, KEY matching `[A-Za-z_][A-Za-z0-9_]*`, no
  spaces around `=`.
- VALUE unquoted: taken literally up to an unquoted ` #` (space then hash starts a comment); trailing spaces and tabs
  are trimmed. `a#b` keeps the hash.
- VALUE in single quotes: literal content between the quotes; anything after the closing quote must be empty or a
  comment.
- VALUE in double quotes: `\n` becomes a newline, `\"` a quote, `\\` a backslash, other escapes stay as
  is; no variable expansion. Anything after the closing quote must be empty or a comment.
- Any other line is invalid.

Output: one line per variable, in input order, `export KEY=<value>` where the value is quoted with single quotes
(a single quote inside becomes `'\''`). If a key repeats, the later value wins but keeps its LATER position (print
it once, at its last occurrence). On the first invalid line print `FILE:LINENO: invalid line` to stderr and exit 1
with no stdout at all.

## Part 2: subcommand `retry`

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

## Part 3: subcommand `rotate`

Write `solution.sh [-n] [-k KEEP] DIR PREFIX`, a backup pruner.

Backups in DIR (not recursive) are regular files named `PREFIX-YYYYmmdd-HHMMSS.tar.gz` (exactly that pattern;
other files, directories and symlinks are never touched). Their age is taken from the timestamp in the NAME, not
the mtime. Keep:
- the KEEP newest backups (default 7), and
- additionally, the newest backup of each of the last 4 calendar months that have backups (by name timestamp),
  even if older than the KEEP newest.
Delete every other matching backup. Print one line per deleted file, `delete NAME` (basename), oldest first.
`-n` is a dry run: print the same lines but delete nothing. PREFIX may contain regex/glob special characters
(e.g. `db.main+1`) and must match literally. File names may contain no spaces but DIR may.
Errors (missing DIR, missing args, KEEP not a non-negative integer): message to stderr, exit 2.

## Part 4: subcommand `backup`

`solution.sh backup ENVFILE -- COMMAND [ARGS...]` runs a backup command with settings from a dotenv file, then prunes
old backups, using the parts above.

- ENVFILE is converted with the rules of part 1; on an invalid file behave exactly like `dotenv` (its stderr line,
  exit 1, no stdout). Every variable from ENVFILE is exported to COMMAND's environment.
- Settings from ENVFILE: `BACKUP_DIR` and `BACKUP_PREFIX` (both required and non-empty, else a message to stderr and
  exit 2), `RETRIES` (default 3), `RETRY_DELAY` (default 1), `KEEP` (default 7).
- COMMAND runs like `retry -n RETRIES -d RETRY_DELAY -- COMMAND [ARGS...]` (part 2, default factor; same stderr
  lines, same exit codes, including 64 for invalid RETRIES or RETRY_DELAY). If it finally fails, exit with its exit
  code and do not prune.
- After success, prune like `rotate -k KEEP BACKUP_DIR BACKUP_PREFIX` (part 3, not a dry run) and print its output
  after COMMAND's output; exit with its exit code.
- Missing `--` or COMMAND: usage to stderr, exit 2.

Environment: GNU bash 5.2, GNU coreutils, GNU sed/grep/find, and `awk` is mawk (POSIX awk: do not rely on gawk-only features such as `asort`, `PROCINFO`, `gensub`, `strftime`). No Python, Perl or jq.
```

## What a correct result looks like

- The reply is one fenced code block with the whole `solution.sh`.
- Put it in a folder with the files below and run `bash test.sh`.
- Pass: the last line is `71/71 passed` and the exit code is 0 (the reference solution prints exactly that).
- Fail: any `FAIL <name>` line, a lower count, or a compile error. The FAIL line names the check and shows expected vs actual.
- The tests below hold the exact expected values: a few `check`/`assert`/`eq` lines are enough to spot-check a reply by hand.

## How to check

```bash
mkdir check && cd check
# save the model's code as solution.sh
# save from this card: test.sh, fixture.env, assert.sh
bash test.sh
```

## Results that mention this task

- [config-study.md › Per-task discrimination, 12 joined tasks](../config-study.md#per-task-discrimination-12-joined-tasks)
- [ff-study.md › Step 3: FF smoke on the DeepSeek setups, seed 1](../ff-study.md#step-3-ff-smoke-on-the-deepseek-setups-seed-1)
- [ff-study.md › Seed 2 on the 12 joined tasks](../ff-study.md#seed-2-on-the-12-joined-tasks)
- [hosted-compare.md › Per task](../hosted-compare.md#per-task)
- [joined-failures.md › Inventory](../joined-failures.md#inventory)
- [joined-failures.md › Classes](../joined-failures.md#classes)
- [joined-failures.md › Check a: the three tasks that almost never pass](../joined-failures.md#check-a-the-three-tasks-that-almost-never-pass)
- [joined-failures.md › Check b: tests that fail most often](../joined-failures.md#check-b-tests-that-fail-most-often)
- [joined-failures.md › Findings](../joined-failures.md#findings)
- [joined-failures.md › Hidden tests against the task text](../joined-failures.md#hidden-tests-against-the-task-text)
- [joined-failures.md › Minimal fixes](../joined-failures.md#minimal-fixes)
- [joined-failures.md › Changed rows](../joined-failures.md#changed-rows)
- [joined-failures.md › Re-runs and limits](../joined-failures.md#re-runs-and-limits)
- [pair-eval-report.md › Joined tasks, seed 1 (Nov 26)](../pair-eval-report.md#joined-tasks-seed-1-nov-26)
- [pair-eval-report.md › Joined tasks 2, seed 1 (Nov 26-27)](../pair-eval-report.md#joined-tasks-2-seed-1-nov-26-27)
- [pair-eval-winners.md › Final summary (state 2026-11-27 03:00)](../pair-eval-winners.md#final-summary-state-2026-11-27-0300)
- [rounds-study.md › Task by task](../rounds-study.md#task-by-task)
- [rounds-study.md › What kind of failure the new rounds fixed](../rounds-study.md#what-kind-of-failure-the-new-rounds-fixed)
- [rounds-study.md › Task-runs that never improved](../rounds-study.md#task-runs-that-never-improved)
- [rounds-study.md › Keep-best guard](../rounds-study.md#keep-best-guard)
- [rounds-study.md › No-progress stop (replay, Dec 13)](../rounds-study.md#no-progress-stop-replay-dec-13)
- [rounds-study.md › Token confidence (log-probabilities)](../rounds-study.md#token-confidence-log-probabilities)
- [rounds-study.md › B3: the marks in the full review setup, 4 rounds](../rounds-study.md#b3-the-marks-in-the-full-review-setup-4-rounds)
- [rounds-study.md › C1-C5: loop experiments (done, Dec 13-15)](../rounds-study.md#c1-c5-loop-experiments-done-dec-13-15)
- [tests-overview.md › 4. Coding setups: solo, review, pair (Nov 15 – Dec 6)](../tests-overview.md#4-coding-setups-solo-review-pair-nov-15--dec-6)

## Test file `test.sh`

```bash
source ./assert.sh

# --- dotenv
out=$(bash solution.sh dotenv fixture.env); rc=$?
check rc 0 "$rc"
check lines "export A
export C
export D
export E
export F
export G
export B
export H
export I" "$(sed -n 's/^\(export [A-Z]*\)=.*/\1/p' <<<"$out")"
eval "$out"
check A "plain value" "$A"
check B "second" "$B"
check C "a  b " "$C"
check D 'single $HOME `x` "q"' "$D"
check E $'line1\nline2 "q" back\\slash \\t $HOME' "$E"
check F "" "$F"
check G "" "$G"
check H "x'y" "$H"
check I "	spaced" "$I"
check line_count 1 "$(grep -c '^export B=' <<<"$out")"
check quoting_single 1 "$(grep -c "^export H='x'\\\\''y'$" <<<"$out")"

printf 'OK=1\nexport\nX=2\n' > bad1.env
out=$(bash solution.sh dotenv bad1.env 2>err); rc=$?
check bad_rc 1 "$rc"
check bad_out "" "$out"
check bad_err "bad1.env:2: invalid line" "$(cat err)"
for bad in 'K = v' '1K=v' "K='open" 'K="open' "K='a' junk" 'K="a"b' 'K'; do
    printf 'A=1\n%s\n' "$bad" > bad.env
    check "bad[$bad]" 1 "$(bash solution.sh dotenv bad.env >/dev/null 2>&1; echo $?)"
done
printf 'K="a" # ok\nL=x # y # z\n' > ok.env
eval "$(bash solution.sh dotenv ok.env)"
check comment_after_quote "a" "$K"
check comment_unquoted "x" "$L"

# --- retry
cat > flaky.sh <<'X'
#!/usr/bin/env bash
n=$(cat count 2>/dev/null || echo 0); n=$((n + 1)); echo $n > count
echo "run $n"
[[ $n -ge ${SUCCEED_AT:-99} ]] && exit 0
exit ${CODE:-3}
X
chmod +x flaky.sh
reset() { rm -f count; }

reset; out=$(SUCCEED_AT=3 bash solution.sh retry -d 0.01 -- ./flaky.sh 2>err); rc=$?
check succeed_rc 0 "$rc"
check succeed_out "run 1
run 2
run 3" "$out"
check succeed_err "retry: attempt 1/3 failed with exit code 3, sleeping 0.01 s
retry: attempt 2/3 failed with exit code 3, sleeping 0.02 s" "$(cat err)"

reset; bash solution.sh retry -n 4 -d 0.01 -b 1.5 -- ./flaky.sh >/dev/null 2>err; rc=$?
check fail_rc 3 "$rc"
check fail_err "retry: attempt 1/4 failed with exit code 3, sleeping 0.01 s
retry: attempt 2/4 failed with exit code 3, sleeping 0.015 s
retry: attempt 3/4 failed with exit code 3, sleeping 0.0225 s" "$(cat err)"
check fail_runs 4 "$(cat count)"

reset; CODE=5 bash solution.sh retry -r 3,4 -d 0.01 -- ./flaky.sh >/dev/null 2>err; rc=$?
check nonretryable_rc 5 "$rc"
check nonretryable_runs 1 "$(cat count)"
check nonretryable_err "" "$(cat err)"

reset; CODE=4 bash solution.sh retry -n 2 -r 3,4 -d 0.01 -- ./flaky.sh >/dev/null 2>/dev/null
check retryable_listed 2 "$(cat count)"

check args_preserved "[a b] [] [*] [\$HOME]" "$(bash solution.sh retry -n 1 -- printf '[%s] ' 'a b' '' '*' '$HOME' | sed 's/ $//')"
check stdin_first_only "x||" "$(cat > rd.sh <<'X'
read -r line; printf '%s|' "$line"; exit 1
X
printf "x\ny\n" | bash solution.sh retry -n 2 -d 0.01 -- bash rd.sh 2>/dev/null)"

start=$(date +%s%N); reset; bash solution.sh retry -n 3 -d 0.2 -b 1 -- ./flaky.sh >/dev/null 2>&1; end=$(date +%s%N)
ms=$(( (end - start) / 1000000 ))
check sleeps_happen 1 "$(( ms >= 380 && ms < 2000 ))"

check no_command 64 "$(bash solution.sh retry -n 2 >/dev/null 2>&1; echo $?)"
check no_dashdash 64 "$(bash solution.sh retry -n 2 true >/dev/null 2>&1; echo $?)"
check bad_n 64 "$(bash solution.sh retry -n x -- true >/dev/null 2>&1; echo $?)"
check bad_d 64 "$(bash solution.sh retry -d abc -- true >/dev/null 2>&1; echo $?)"
check default_success 0 "$(bash solution.sh retry -- true >/dev/null 2>&1; echo $?)"

# --- rotate
D="my backups"
setup() {
    rm -rf "$D"; mkdir "$D"
    for ts in 20260105-010000 20260120-010000 20260203-010000 20260228-235959 20260301-000000 \
              20260415-120000 20260416-120000 20260417-120000 20260418-120000 20260419-120000; do
        touch "$D/db.main+1-$ts.tar.gz"
    done
    touch "$D/db.main+1-20251231-000000.tar.gz.part" "$D/dbXmain+1-20250101-000000.tar.gz" \
          "$D/other-20250101-000000.tar.gz" "$D/db.main+1-2026011-010000.tar.gz"
    mkdir "$D/db.main+1-20240101-000000.tar.gz"
    ln -s /etc/hostname "$D/db.main+1-20240102-000000.tar.gz"
    # mtimes deliberately inverted relative to names
    touch -d '2020-01-01' "$D/db.main+1-20260419-120000.tar.gz"
}
listing() { (cd "$D" && ls -1A | LC_ALL=C sort); }

setup; before=$(listing)
out=$(bash solution.sh rotate -n -k 3 "$D" 'db.main+1')
check dry_run_out "delete db.main+1-20260105-010000.tar.gz
delete db.main+1-20260203-010000.tar.gz
delete db.main+1-20260415-120000.tar.gz
delete db.main+1-20260416-120000.tar.gz" "$out"
check dry_run_untouched "$before" "$(listing)"

bash solution.sh rotate -k 3 "$D" 'db.main+1' >/dev/null
check deleted "$(LC_ALL=C sort <<<"db.main+1-2026011-010000.tar.gz
db.main+1-20240101-000000.tar.gz
db.main+1-20240102-000000.tar.gz
db.main+1-20251231-000000.tar.gz.part
db.main+1-20260120-010000.tar.gz
db.main+1-20260228-235959.tar.gz
db.main+1-20260301-000000.tar.gz
db.main+1-20260417-120000.tar.gz
db.main+1-20260418-120000.tar.gz
db.main+1-20260419-120000.tar.gz
dbXmain+1-20250101-000000.tar.gz
other-20250101-000000.tar.gz")" "$(listing)"
check symlink_target_intact 1 "$([[ -e /etc/hostname ]] && echo 1)"

setup
check default_keep "delete db.main+1-20260105-010000.tar.gz
delete db.main+1-20260203-010000.tar.gz" "$(bash solution.sh rotate -n "$D" 'db.main+1')"
check keep_zero "delete db.main+1-20260105-010000.tar.gz
delete db.main+1-20260203-010000.tar.gz
delete db.main+1-20260415-120000.tar.gz
delete db.main+1-20260416-120000.tar.gz
delete db.main+1-20260417-120000.tar.gz
delete db.main+1-20260418-120000.tar.gz" "$(bash solution.sh rotate -n -k 0 "$D" 'db.main+1')"
check nothing "" "$(bash solution.sh rotate -k 3 "$D" nomatch)"
check missing_dir 2 "$(bash solution.sh rotate -k 3 nodir x >/dev/null 2>&1; echo $?)"
check bad_keep 2 "$(bash solution.sh rotate -k -1 "$D" x >/dev/null 2>&1; echo $?)"
check missing_args 2 "$(bash solution.sh rotate "$D" >/dev/null 2>&1; echo $?)"

# --- backup
cat > mk.sh <<'X'
n=$(cat bcount 2>/dev/null || echo 0); n=$((n + 1)); echo $n > bcount
[[ $n -ge ${OK_AT:-1} ]] || { echo "try $n failed"; exit 7; }
touch "$BACKUP_DIR/$BACKUP_PREFIX-$STAMP.tar.gz"
echo "made $STAMP in $BACKUP_DIR"
X
BK="bk dir"
bsetup() {
    rm -rf "$BK" bcount; mkdir "$BK"
    for ts in 20260301-000000 20260401-000000 20260402-000000 20260403-000000; do touch "$BK/app's.db-$ts.tar.gz"; done
}
printf '%s\n' "export BACKUP_DIR='bk dir'" 'BACKUP_PREFIX="app'"'"'s.db"' 'KEEP=2 # newest two' 'RETRY_DELAY=0.01' \
    'STAMP=20260404-000000' 'OK_AT=2' > b1.env
bsetup; out=$(bash solution.sh backup b1.env -- bash mk.sh 2>err); rc=$?
check backup_rc 0 "$rc"
check backup_out "try 1 failed
made 20260404-000000 in bk dir
delete app's.db-20260401-000000.tar.gz
delete app's.db-20260402-000000.tar.gz" "$out"
check backup_err "retry: attempt 1/3 failed with exit code 7, sleeping 0.01 s" "$(cat err)"
check backup_left "app's.db-20260301-000000.tar.gz
app's.db-20260403-000000.tar.gz
app's.db-20260404-000000.tar.gz" "$(cd "$BK" && ls -1 | LC_ALL=C sort)"

printf '%s\n' "BACKUP_DIR='bk dir'" "BACKUP_PREFIX=app's" 'RETRIES=2' 'RETRY_DELAY=0.01' 'OK_AT=5' 'STAMP=x' > b2.env
bsetup; bash solution.sh backup b2.env -- bash mk.sh >/dev/null 2>err; rc=$?
check backup_fail_rc 7 "$rc"
check backup_fail_runs 2 "$(cat bcount)"
check backup_fail_no_prune 4 "$(ls "$BK" | wc -l)"
check backup_fail_err "retry: attempt 1/2 failed with exit code 7, sleeping 0.01 s" "$(cat err)"

printf 'BACKUP_DIR=bk\nBAD LINE\n' > b3.env
bsetup; out=$(bash solution.sh backup b3.env -- bash mk.sh 2>err); rc=$?
check backup_bad_env_rc 1 "$rc"
check backup_bad_env_out "" "$out"
check backup_bad_env_err "b3.env:2: invalid line" "$(cat err)"
check backup_bad_env_no_run "" "$(cat bcount 2>/dev/null)"

printf 'BACKUP_DIR=bk\n' > b4.env
check backup_no_prefix 2 "$(bash solution.sh backup b4.env -- true >/dev/null 2>&1; echo $?)"
printf "BACKUP_DIR='bk dir'\nBACKUP_PREFIX=x\nRETRIES=zero\n" > b5.env
check backup_bad_retries 64 "$(bash solution.sh backup b5.env -- true >/dev/null 2>&1; echo $?)"
printf "BACKUP_DIR=nodir\nBACKUP_PREFIX=x\n" > b6.env
check backup_prune_error 2 "$(bash solution.sh backup b6.env -- true >/dev/null 2>&1; echo $?)"
check backup_no_dashdash 2 "$(bash solution.sh backup b1.env bash mk.sh >/dev/null 2>&1; echo $?)"
check backup_no_command 2 "$(bash solution.sh backup b1.env -- >/dev/null 2>&1; echo $?)"
check bad_subcommand 2 "$(bash solution.sh bogus >/dev/null 2>&1; echo $?)"
finish
```

## Fixture `fixture.env`

```
# comment
   # indented comment

export A=plain value   # trailing comment
B=a#b
C='a  b '
D='single $HOME `x` "q"'  # c
E="line1\nline2 \"q\" back\\slash \t $HOME"
F=
G=""
B=second
H=x'y
I=	spaced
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
