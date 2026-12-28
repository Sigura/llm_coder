# 24. sh_e_lowercase

Set: 29 small tasks. Language: bash. The model writes one file: `solution.sh`.

## Prompt

System message:

```
You are an expert software engineer. Reply with the complete contents of the requested file in a single fenced code block. Do not omit any part of the file.
```

User message (the task text, exactly as the model gets it; a `\n` in the task file is a real line break here too):

```markdown
Write `solution.sh [-n] DIR` that renames every regular file directly in DIR (not recursive) to its lowercase name
(ASCII letters only; other characters unchanged).

- Files already lowercase are left alone. Directories and symlinks are not renamed.
- Never overwrite: if the lowercase name already exists (a file, dir or another rename target), skip that file and
  print `skip: NAME (exists)` to stderr. When two files would map to the same new name, the one that comes first in
  byte order (LC_ALL=C) of the ORIGINAL names is renamed and the other is skipped.
- Print `OLD -> NEW` (basenames) for each rename, in byte order of the original names. `-n`: print the same but
  rename nothing.
- Exit 0 normally, 1 if any file was skipped, 2 for a missing DIR (message on stderr).

Environment: GNU bash 5.2, GNU coreutils, GNU sed/grep/find, and `awk` is mawk (POSIX awk: do not rely on gawk-only features such as `asort`, `PROCINFO`, `gensub`, `strftime`). No Python, Perl or jq.
```

## What a correct result looks like

- The reply is one fenced code block with the whole `solution.sh`.
- Put it in a folder with the files below and run `bash test.sh`.
- Pass: the last line is `7/7 passed` and the exit code is 0 (the reference solution prints exactly that).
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
- [ff-study.md › Step 3: FF smoke on the DeepSeek setups, seed 1](../ff-study.md#step-3-ff-smoke-on-the-deepseek-setups-seed-1)
- [ff-study.md › Smoke follow-up](../ff-study.md#smoke-follow-up)
- [hosted-compare.md › Per task](../hosted-compare.md#per-task)
- [pair-eval-report.md › Per task](../pair-eval-report.md#per-task)

## Test file `test.sh`

```bash
source ./assert.sh
setup() {
    rm -rf d; mkdir d
    touch d/README.md "d/My File.TXT" d/already.txt d/Dup.txt d/DUP.txt d/Taken.log d/taken.log d/ÄBC.Txt
    mkdir d/SubDir; ln -s README.md d/Link.MD
}
setup
out=$(bash solution.sh -n d 2>err); rc=$?
check dry_out "DUP.txt -> dup.txt
My File.TXT -> my file.txt
README.md -> readme.md
ÄBC.Txt -> Äbc.txt" "$out"
check dry_rc 1 "$rc"
check dry_err "skip: Dup.txt (exists)
skip: Taken.log (exists)" "$(LC_ALL=C sort err)"
check dry_nothing_renamed 1 "$([[ -e d/README.md && ! -e d/readme.md ]] && echo 1)"
bash solution.sh d >/dev/null 2>&1
check listing "Dup.txt
Link.MD
SubDir
Taken.log
already.txt
dup.txt
my file.txt
readme.md
taken.log
Äbc.txt" "$(cd d && ls -1A | LC_ALL=C sort)"
rm -rf e; mkdir e; touch e/A
check clean_rc 0 "$(bash solution.sh e >/dev/null; echo $?)"
check missing 2 "$(bash solution.sh nodir >/dev/null 2>&1; echo $?)"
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
