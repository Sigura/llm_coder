# 28. sh_rotate

Set: 29 small tasks. Language: bash. The model writes one file: `solution.sh`.

## Prompt

System message:

```
You are an expert software engineer. Reply with the complete contents of the requested file in a single fenced code block. Do not omit any part of the file.
```

User message (the task text, exactly as the model gets it; a `\n` in the task file is a real line break here too):

```markdown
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
# save from this card: test.sh, assert.sh
bash test.sh
```

## Results that mention this task

- [config-study.md › Summary](../config-study.md#summary)
- [config-study.md › Per-task discrimination, 29 tasks](../config-study.md#per-task-discrimination-29-tasks)
- [config-study.md › 3. Review only after failed tests, V1 (`v1`, replay)](../config-study.md#3-review-only-after-failed-tests-v1-v1-replay)
- [ff-study.md › Summary](../ff-study.md#summary)
- [ff-study.md › Step 3: FF smoke on the DeepSeek setups, seed 1](../ff-study.md#step-3-ff-smoke-on-the-deepseek-setups-seed-1)
- [ff-study.md › Smoke follow-up](../ff-study.md#smoke-follow-up)
- [hosted-compare.md › Per task](../hosted-compare.md#per-task)
- [pair-eval-report.md › Per task](../pair-eval-report.md#per-task)

## Test file `test.sh`

```bash
source ./assert.sh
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
out=$(bash solution.sh -n -k 3 "$D" 'db.main+1')
check dry_run_out "delete db.main+1-20260105-010000.tar.gz
delete db.main+1-20260203-010000.tar.gz
delete db.main+1-20260415-120000.tar.gz
delete db.main+1-20260416-120000.tar.gz" "$out"
check dry_run_untouched "$before" "$(listing)"

bash solution.sh -k 3 "$D" 'db.main+1' >/dev/null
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
delete db.main+1-20260203-010000.tar.gz" "$(bash solution.sh -n "$D" 'db.main+1')"
check keep_zero "delete db.main+1-20260105-010000.tar.gz
delete db.main+1-20260203-010000.tar.gz
delete db.main+1-20260415-120000.tar.gz
delete db.main+1-20260416-120000.tar.gz
delete db.main+1-20260417-120000.tar.gz
delete db.main+1-20260418-120000.tar.gz" "$(bash solution.sh -n -k 0 "$D" 'db.main+1')"
check nothing "" "$(bash solution.sh -k 3 "$D" nomatch)"
check missing_dir 2 "$(bash solution.sh -k 3 nodir x >/dev/null 2>&1; echo $?)"
check bad_keep 2 "$(bash solution.sh -k -1 "$D" x >/dev/null 2>&1; echo $?)"
check missing_args 2 "$(bash solution.sh "$D" >/dev/null 2>&1; echo $?)"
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
