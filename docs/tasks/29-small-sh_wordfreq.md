# 29. sh_wordfreq

Set: 29 small tasks. Language: bash. The model writes one file: `solution.sh`.

## Prompt

System message:

```
You are an expert software engineer. Reply with the complete contents of the requested file in a single fenced code block. Do not omit any part of the file.
```

User message (the task text, exactly as the model gets it; a `\n` in the task file is a real line break here too):

```markdown
Write a bash script `solution.sh` that reads text on stdin and prints the N most frequent words.

Usage: `solution.sh [-n N] [-i]` (N defaults to 10). `-i` makes counting case-insensitive (words are
lowercased). A word is a maximal run of ASCII letters, digits and apostrophes, but leading/trailing apostrophes
are stripped and a token that is only apostrophes is ignored. Output lines are `COUNT WORD` (single space), sorted
by count descending, then word ascending in byte order (LC_ALL=C). Fewer than N distinct words prints all of them;
empty input prints nothing and exits 0. An invalid option or a non-positive/non-integer N prints a usage message to
stderr and exits 2.

Environment: GNU bash 5.2, GNU coreutils, GNU sed/grep/find, and `awk` is mawk (POSIX awk: no gawk extensions such as `asort`, `PROCINFO`, `gensub`, `length(array)` may work but do not rely on gawk-only features). No Python, Perl or jq.
```

## What a correct result looks like

- The reply is one fenced code block with the whole `solution.sh`.
- Put it in a folder with the files below and run `bash test.sh`.
- Pass: the last line is `14/14 passed` and the exit code is 0 (the reference solution prints exactly that).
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
- [pair-eval-report.md › Hidden-test audit (Nov 26)](../pair-eval-report.md#hidden-test-audit-nov-26)

## Test file `test.sh`

```bash
source ./assert.sh
run() { bash solution.sh "$@"; }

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
check bad_stderr 1 "$(echo a | run -z 2>&1 >/dev/null | grep -c .)"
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
