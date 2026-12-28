# 25. sh_e_replace

Set: 29 small tasks. Language: bash. The model writes one file: `solution.sh`.

## Prompt

System message:

```
You are an expert software engineer. Reply with the complete contents of the requested file in a single fenced code block. Do not omit any part of the file.
```

User message (the task text, exactly as the model gets it; a `\n` in the task file is a real line break here too):

```markdown
Write `solution.sh [-n] [-b] OLD NEW FILE...` that replaces every occurrence of the literal string OLD with the
literal string NEW in each FILE, in place.

- OLD and NEW are literal: characters like `/ . * [ ] & \ $ ^` have no special meaning. OLD must be non-empty
  and contain no newline.
- `-b` keeps a backup `FILE.bak` of each changed file. Unchanged files are not rewritten and get no backup.
- `-n` is a dry run: change nothing, only report.
- Print one line per changed file: `FILE: N` where N is the number of replacements. Files without matches print
  nothing. Preserve file permissions and the presence/absence of a trailing newline.
- Exit 0 if at least one file changed (or would change with -n), 1 if none, 2 on errors (missing file, bad usage)
  with a message on stderr. Check all files exist before changing any.

Environment: GNU bash 5.2, GNU coreutils, GNU sed/grep/find, and `awk` is mawk (POSIX awk: do not rely on gawk-only features such as `asort`, `PROCINFO`, `gensub`, `strftime`). No Python, Perl or jq.
```

## What a correct result looks like

- The reply is one fenced code block with the whole `solution.sh`.
- Put it in a folder with the files below and run `bash test.sh`.
- Pass: the last line is `15/15 passed` and the exit code is 0 (the reference solution prints exactly that).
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

- [config-study.md › Per-task discrimination, 29 tasks](../config-study.md#per-task-discrimination-29-tasks)
- [ff-study.md › Smoke follow-up](../ff-study.md#smoke-follow-up)
- [ff-study.md › Findings](../ff-study.md#findings)
- [hosted-compare.md › Per task](../hosted-compare.md#per-task)
- [pair-eval-report.md › Per task](../pair-eval-report.md#per-task)
- [pair-eval-report.md › Hidden-test audit (Nov 26)](../pair-eval-report.md#hidden-test-audit-nov-26)

## Test file `test.sh`

```bash
source ./assert.sh
printf 'path a/b.c and a/b.c\nprice $5 & [x]\n' > one.txt
printf 'nothing here\n' > two.txt
printf 'no newline a/b.c' > three.txt
chmod 640 one.txt
out=$(bash solution.sh -b 'a/b.c' 'X&\1' one.txt two.txt three.txt); rc=$?
check rc 0 "$rc"
check out "one.txt: 2
three.txt: 1" "$out"
check one "path X&\\1 and X&\\1
price \$5 & [x]" "$(cat one.txt)"

check three_bytes "15" "$(wc -c < three.txt | tr -d ' ')"
check backup "path a/b.c and a/b.c" "$(head -1 one.txt.bak)"
check no_backup_unchanged 0 "$(ls two.txt.bak 2>/dev/null | wc -l)"
check perms 640 "$(stat -c %a one.txt)"
check special_old "1" "$(bash solution.sh '$5 & [x]' 'ok' one.txt | sed 's/.*: //')"
check special_res "price ok" "$(sed -n 2p one.txt)"
printf 'aaa\n' > dry.txt
check dry_out "dry.txt: 3" "$(bash solution.sh -n a b dry.txt)"
check dry_unchanged "aaa" "$(cat dry.txt)"
check none_rc 1 "$(bash solution.sh zzz y two.txt >/dev/null 2>&1; echo $?)"
check missing_rc 2 "$(bash solution.sh a b dry.txt nofile >/dev/null 2>&1; echo $?)"
check missing_untouched "aaa" "$(cat dry.txt)"
check empty_old 2 "$(bash solution.sh '' b dry.txt >/dev/null 2>&1; echo $?)"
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
