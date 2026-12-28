# 40. sh_files

Set: 12 joined tasks. Language: bash. The model writes one file: `solution.sh`.

## Prompt

System message:

```
You are an expert software engineer. Reply with the complete contents of the requested file in a single fenced code block. Do not omit any part of the file.
```

User message (the task text, exactly as the model gets it; a `\n` in the task file is a real line break here too):

```markdown
Write one bash script `solution.sh SUBCOMMAND ARGS...` with four subcommands. An unknown or missing subcommand
prints a usage message to stderr and exits 2. Wrong arguments of a subcommand (missing, extra or invalid ones, a
DIR that is not a directory) print a message to stderr and exit 2. File names may contain spaces but no newlines.
All sorting is by byte order (`LC_ALL=C`).

## Part 1: subcommand `human`

`solution.sh human BYTES` prints a byte count in human-readable form, one line.

- BYTES is 1 to 16 decimal digits (leading zeros allowed: `007` is 7); anything else is an invalid argument.
- Below 1024 print `<n>B` (`0B`, `1023B`). Otherwise pick the largest unit U of K = 1024, M = 1024^2,
  G = 1024^3, T = 1024^4 with BYTES >= U and let v = BYTES / U. If v rounded half up to one decimal is below 10,
  print it with one decimal (`1.0K`, `1.5K`, `9.9K`); otherwise print v rounded half up to an integer (`10K`,
  `1000K`). If that integer is 1024 and U is not T, print the next unit instead (`1048575` -> `1.0M`).

## Part 2: subcommand `dupes`

`solution.sh dupes DIR` finds groups of regular files under DIR (recursively) with identical content.

- Only non-empty regular files count; symlinks are neither followed nor counted. Hidden files and directories
  count like any others.
- A group is two or more files with the same content. Print each file of a group as a line `SIZE PATH`, SIZE in
  bytes and PATH relative to DIR (no `./` prefix), paths sorted within the group. Order the groups by SIZE
  descending, then by their first path, with one empty line between groups. No groups: no output. Exit 0.

## Part 3: subcommand `tree`

`solution.sh tree [-L DEPTH] DIR` prints a directory tree.

- The first line is DIR exactly as given. Then the entries of each directory, sorted by name, skipping names that
  start with `.`, each on its own line: a prefix, then `├── ` (or `└── ` for the last entry of its directory),
  then the name. The prefix holds, for each enclosing directory level below DIR, `│   ` if that directory was not
  the last entry of its parent, else four spaces.
- A directory is shown as `name/` and its entries follow it. A symlink is shown as `name -> TARGET` (the link
  text, not resolved) and never followed, even if it points to a directory. Everything else is shown as `name`.
- `-L DEPTH` (a positive integer) shows entries down to DEPTH levels (1 = only DIR's own entries); deeper
  directories are still shown but not opened. Without `-L` there is no limit.
- After the tree print an empty line and `D directories, F files`, counting the shown entries (DIR itself not
  included; symlinks count as files).

## Part 4: subcommand `report`

`solution.sh report [-L DEPTH] DIR` combines the parts above.

- First the output of `tree` with the same arguments, then an empty line.
- Then `duplicates: none` if `dupes DIR` finds no group. Otherwise `duplicates:` followed by one line per group, in
  the order of part 2: two spaces, `<count> x <size>:` and then the group's paths, each preceded by one space and
  separated by `,`, e.g. `  2 x 1.5K: a.bin, sub/b.bin`. `<size>` is the file size formatted as in part 1.
- Last, `reclaimable: <human>`, the bytes saved by keeping one file per group (size times count minus one, summed
  over all groups), formatted as in part 1.

Environment: GNU bash 5.2, GNU coreutils (`sha256sum`, `stat`, `sort`, ...), GNU find/sed/grep, and `awk` is mawk (POSIX awk: do not rely on gawk-only features such as `asort`, `PROCINFO`, `gensub`, `strftime`). No Python, Perl or jq.
```

## What a correct result looks like

- The reply is one fenced code block with the whole `solution.sh`.
- Put it in a folder with the files below and run `bash test.sh`.
- Pass: the last line is `57/57 passed` and the exit code is 0 (the reference solution prints exactly that).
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

- [config-study.md › Per-task discrimination, 12 joined tasks](../config-study.md#per-task-discrimination-12-joined-tasks)
- [ff-study.md › Step 3: FF smoke on the DeepSeek setups, seed 1](../ff-study.md#step-3-ff-smoke-on-the-deepseek-setups-seed-1)
- [ff-study.md › Seed 2 on the 12 joined tasks](../ff-study.md#seed-2-on-the-12-joined-tasks)
- [hosted-compare.md › Per task](../hosted-compare.md#per-task)
- [joined-failures.md › Inventory](../joined-failures.md#inventory)
- [joined-failures.md › Classes](../joined-failures.md#classes)
- [joined-failures.md › Check a: the three tasks that almost never pass](../joined-failures.md#check-a-the-three-tasks-that-almost-never-pass)
- [joined-failures.md › Check b: tests that fail most often](../joined-failures.md#check-b-tests-that-fail-most-often)
- [joined-failures.md › Hidden tests against the task text](../joined-failures.md#hidden-tests-against-the-task-text)
- [joined-failures.md › Minimal fixes](../joined-failures.md#minimal-fixes)
- [joined-failures.md › Checking the rows](../joined-failures.md#checking-the-rows)
- [joined-failures.md › Changed rows](../joined-failures.md#changed-rows)
- [joined-failures.md › Re-runs and limits](../joined-failures.md#re-runs-and-limits)
- [pair-eval-report.md › Joined tasks 2, seed 1 (Nov 26-27)](../pair-eval-report.md#joined-tasks-2-seed-1-nov-26-27)
- [rounds-study.md › Task by task](../rounds-study.md#task-by-task)
- [rounds-study.md › What kind of failure the new rounds fixed](../rounds-study.md#what-kind-of-failure-the-new-rounds-fixed)
- [rounds-study.md › Task-runs that never improved](../rounds-study.md#task-runs-that-never-improved)
- [rounds-study.md › Keep-best guard](../rounds-study.md#keep-best-guard)
- [rounds-study.md › No-progress stop (replay, Dec 13)](../rounds-study.md#no-progress-stop-replay-dec-13)
- [rounds-study.md › A2: only half of the tests as feedback](../rounds-study.md#a2-only-half-of-the-tests-as-feedback)
- [rounds-study.md › A3: pointing the model at its least confident lines](../rounds-study.md#a3-pointing-the-model-at-its-least-confident-lines)
- [rounds-study.md › B2: the reviewer joins only after a failed round](../rounds-study.md#b2-the-reviewer-joins-only-after-a-failed-round)
- [rounds-study.md › B3: the marks in the full review setup, 4 rounds](../rounds-study.md#b3-the-marks-in-the-full-review-setup-4-rounds)
- [rounds-study.md › C1-C5: loop experiments (done, Dec 13-15)](../rounds-study.md#c1-c5-loop-experiments-done-dec-13-15)

## Test file `test.sh`

```bash
source ./assert.sh

# --- human
for pair in 0:0B 1:1B 1023:1023B 1024:1.0K 1075:1.0K 1076:1.1K 1536:1.5K 10188:9.9K 10189:10K 10239:10K \
    10240:10K 1023487:999K 1048063:1023K 1048064:1.0M 1048575:1.0M 1048576:1.0M 1572864:1.5M \
    1073741824:1.0G 1099511627776:1.0T 1125899906842624:1024T 2251799813685248:2048T 007:7B 0001024:1.0K; do
    check "human ${pair%%:*}" "${pair#*:}" "$(bash solution.sh human "${pair%%:*}" 2>&1)"
done
for bad in -1 1.5 '' 1K ' 12' 12345678901234567 0x10; do
    check "human bad [$bad]" 2 "$(bash solution.sh human "$bad" >/dev/null 2>&1; echo $?)"
done
check human_no_arg 2 "$(bash solution.sh human >/dev/null 2>&1; echo $?)"
check human_two_args 2 "$(bash solution.sh human 1 2 >/dev/null 2>&1; echo $?)"

# --- fixture
mk() { mkdir -p "$(dirname "$1")"; printf '%s' "$2" > "$1"; }
rm -rf proj && mkdir proj
mk proj/a.txt "hello"
mk "proj/my docs/b copy.txt" "hello"
mk proj/sub/deep/c.txt "hello"
mk proj/sub/x.bin "$(head -c 1536 /dev/zero | tr '\0' 'x')"
mk proj/y.bin "$(head -c 1536 /dev/zero | tr '\0' 'x')"
mk proj/z.bin "$(head -c 1536 /dev/zero | tr '\0' 'y')"
mk proj/.hidden/h.txt "hello"
mk proj/sub/empty1 ""
mk proj/empty2 ""
mk proj/uniq.txt "unique"
ln -s a.txt proj/link
ln -s sub proj/sublink
mkdir -p proj/emptydir

# --- dupes
expected="1536 sub/x.bin
1536 y.bin

5 .hidden/h.txt
5 a.txt
5 my docs/b copy.txt
5 sub/deep/c.txt"
out=$(bash solution.sh dupes proj); rc=$?
check dupes_rc 0 "$rc"
check dupes "$expected" "$out"
check dupes_trailing_slash "$expected" "$(bash solution.sh dupes proj/)"
rm -rf solo && mkdir solo && mk solo/a "1" && mk solo/b "2" && mk solo/e1 "" && mk solo/e2 ""
out=$(bash solution.sh dupes solo); rc=$?
check dupes_none "0:" "$rc:$out"
rm -rf ord && mkdir ord && mk ord/q "ab" && mk ord/r "ab" && mk ord/b "cd" && mk ord/p "cd" && mk ord/B "cd"
check dupes_group_order "2 B
2 b
2 p

2 q
2 r" "$(bash solution.sh dupes ord)"
check dupes_missing 2 "$(bash solution.sh dupes nope >/dev/null 2>&1; echo $?)"
check dupes_file_arg 2 "$(bash solution.sh dupes proj/a.txt >/dev/null 2>&1; echo $?)"

# --- tree
expected="proj
├── a.txt
├── empty2
├── emptydir/
├── link -> a.txt
├── my docs/
│   └── b copy.txt
├── sub/
│   ├── deep/
│   │   └── c.txt
│   ├── empty1
│   └── x.bin
├── sublink -> sub
├── uniq.txt
├── y.bin
└── z.bin

4 directories, 11 files"
check tree "$expected" "$(bash solution.sh tree proj)"
expected="proj
├── a.txt
├── empty2
├── emptydir/
├── link -> a.txt
├── my docs/
├── sub/
├── sublink -> sub
├── uniq.txt
├── y.bin
└── z.bin

3 directories, 7 files"
check tree_L1 "$expected" "$(bash solution.sh tree -L 1 proj)"
check tree_L2_count "4 directories, 10 files" "$(bash solution.sh tree -L 2 proj | tail -n 1)"
rm -rf t2 && mkdir -p t2/a/b t2/c && mk t2/a/b/f "1" && mk t2/a/g "1" && mk t2/c/h "1"
expected="./t2
├── a/
│   ├── b/
│   │   └── f
│   └── g
└── c/
    └── h

3 directories, 3 files"
check tree_last_prefix "$expected" "$(bash solution.sh tree ./t2)"
mkdir -p t3
check tree_empty "t3

0 directories, 0 files" "$(bash solution.sh tree t3)"
for bad in "-L 0 proj" "-L x proj" "-L proj" "nope" "proj/a.txt" ""; do
    check "tree bad [$bad]" 2 "$(bash solution.sh tree $bad >/dev/null 2>&1; echo $?)"
done

# --- report
expected="$(bash solution.sh tree -L 1 proj)

duplicates:
  2 x 1.5K: sub/x.bin, y.bin
  4 x 5B: .hidden/h.txt, a.txt, my docs/b copy.txt, sub/deep/c.txt
reclaimable: 1.5K"
check report "$expected" "$(bash solution.sh report -L 1 proj)"
check report_none "$(bash solution.sh tree solo)

duplicates: none
reclaimable: 0B" "$(bash solution.sh report solo)"
rm -rf big && mkdir big && head -c 700000 /dev/urandom > big/r1 && cp big/r1 big/r2 && cp big/r1 big/r3
check report_reclaim_sum "reclaimable: 1.3M" "$(bash solution.sh report big | tail -n 1)"
check report_bad 2 "$(bash solution.sh report -L 0 proj >/dev/null 2>&1; echo $?)"
check report_missing 2 "$(bash solution.sh report nope >/dev/null 2>&1; echo $?)"
check bad_subcommand 2 "$(bash solution.sh bogus >/dev/null 2>&1; echo $?)"
check no_subcommand 2 "$(bash solution.sh >/dev/null 2>&1; echo $?)"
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
