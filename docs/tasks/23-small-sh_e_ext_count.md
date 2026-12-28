# 23. sh_e_ext_count

Set: 29 small tasks. Language: bash. The model writes one file: `solution.sh`.

## Prompt

System message:

```
You are an expert software engineer. Reply with the complete contents of the requested file in a single fenced code block. Do not omit any part of the file.
```

User message (the task text, exactly as the model gets it; a `\n` in the task file is a real line break here too):

```markdown
Write `solution.sh DIR` that counts regular files under DIR recursively by extension and prints `EXT COUNT` lines
sorted by count descending, then extension ascending (byte order).

- The extension is the part after the last `.` of the basename, lowercased. Files with no dot, or whose only dot
  is the leading one (`.bashrc`), count as `(none)`. `archive.tar.gz` counts as `gz`.
- Skip anything inside directories named `.git` or `node_modules` (at any depth). Don't follow symlinks; symlinks
  are not counted.
- File names may contain spaces and newlines.
- Missing or non-directory DIR: message to stderr, exit 1.

Environment: GNU bash 5.2, GNU coreutils, GNU sed/grep/find, and `awk` is mawk (POSIX awk: do not rely on gawk-only features such as `asort`, `PROCINFO`, `gensub`, `strftime`). No Python, Perl or jq.
```

## What a correct result looks like

- The reply is one fenced code block with the whole `solution.sh`.
- Put it in a folder with the files below and run `bash test.sh`.
- Pass: the last line is `4/4 passed` and the exit code is 0 (the reference solution prints exactly that).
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
- [prompt-repeat.md › D3: the reviewer and short prompts](../prompt-repeat.md#d3-the-reviewer-and-short-prompts)

## Test file `test.sh`

```bash
source ./assert.sh
D="tree dir"
mkdir -p "$D/src/deep" "$D/.git/objects" "$D/web/node_modules/pkg" "$D/docs"
touch "$D/src/a.py" "$D/src/b.PY" "$D/src/deep/c.py" "$D/src/deep/x.tar.gz" "$D/docs/read me.md" \
      "$D/docs/notes.MD" "$D/Makefile" "$D/.bashrc" "$D/.git/objects/zz.py" "$D/web/node_modules/pkg/i.js" \
      "$D/web/app.js" "$D/docs/$(printf 'new\nline.txt')"
ln -s ../src/a.py "$D/docs/link.py"
mkdir "$D/dir.py"
check counts "py 3
(none) 2
md 2
gz 1
js 1
txt 1" "$(bash solution.sh "$D")"
check missing 1 "$(bash solution.sh nope >/dev/null 2>&1; echo $?)"
check file_arg 1 "$(bash solution.sh "$D/Makefile" >/dev/null 2>&1; echo $?)"
mkdir empty
check empty "" "$(bash solution.sh empty)"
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
