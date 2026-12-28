# 26. sh_env_export

Set: 29 small tasks. Language: bash. The model writes one file: `solution.sh`.

## Prompt

System message:

```
You are an expert software engineer. Reply with the complete contents of the requested file in a single fenced code block. Do not omit any part of the file.
```

User message (the task text, exactly as the model gets it; a `\n` in the task file is a real line break here too):

```markdown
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

Environment: GNU bash 5.2, GNU coreutils, GNU sed/grep/find, and `awk` is mawk (POSIX awk: do not rely on gawk-only features such as `asort`, `PROCINFO`, `gensub`, `strftime`). No Python, Perl or jq.
```

## What a correct result looks like

- The reply is one fenced code block with the whole `solution.sh`.
- Put it in a folder with the files below and run `bash test.sh`.
- Pass: the last line is `25/25 passed` and the exit code is 0 (the reference solution prints exactly that).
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

- [config-study.md › Per-task discrimination, 29 tasks](../config-study.md#per-task-discrimination-29-tasks)
- [ff-study.md › Step 3: FF smoke on the DeepSeek setups, seed 1](../ff-study.md#step-3-ff-smoke-on-the-deepseek-setups-seed-1)
- [ff-study.md › Smoke follow-up](../ff-study.md#smoke-follow-up)
- [ff-study.md › Findings](../ff-study.md#findings)
- [hosted-compare.md › Per task](../hosted-compare.md#per-task)
- [pair-eval-report.md › Per task](../pair-eval-report.md#per-task)
- [pair-eval-report.md › Hidden-test audit (Nov 26)](../pair-eval-report.md#hidden-test-audit-nov-26)

## Test file `test.sh`

```bash
source ./assert.sh
out=$(bash solution.sh fixture.env); rc=$?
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
out=$(bash solution.sh bad1.env 2>err); rc=$?
check bad_rc 1 "$rc"
check bad_out "" "$out"
check bad_err "bad1.env:2: invalid line" "$(cat err)"
for bad in 'K = v' '1K=v' "K='open" 'K="open' "K='a' junk" 'K="a"b' 'K'; do
    printf 'A=1\n%s\n' "$bad" > bad.env
    check "bad[$bad]" 1 "$(bash solution.sh bad.env >/dev/null 2>&1; echo $?)"
done
printf 'K="a" # ok\nL=x # y # z\n' > ok.env
eval "$(bash solution.sh ok.env)"
check comment_after_quote "a" "$K"
check comment_unquoted "x" "$L"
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
