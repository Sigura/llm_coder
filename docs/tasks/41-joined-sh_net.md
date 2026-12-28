# 41. sh_net

Set: 12 joined tasks. Language: bash. The model writes one file: `solution.sh`.

## Prompt

System message:

```
You are an expert software engineer. Reply with the complete contents of the requested file in a single fenced code block. Do not omit any part of the file.
```

User message (the task text, exactly as the model gets it; a `\n` in the task file is a real line break here too):

````markdown
Write one bash script `solution.sh SUBCOMMAND ARGS...` with four subcommands for IPv4 address ranges. An unknown or
missing subcommand prints a usage message to stderr and exits 2.

Common rules:
- An address is four decimal octets 0-255 separated by `.`, without leading zeros (`0` itself is fine, `01` is
  not), e.g. `10.0.0.1`. A prefix is 0-32, also without leading zeros.
- A SPEC is one of: `ADDR/PREFIX` (a CIDR block; host bits may be set, `10.1.2.3/8` means `10.0.0.0/8`), `A-B`
  (an address range from A to B inclusive, A <= B, no spaces), or a single `ADDR`.
- Ranges are printed as `A-B`, or as just `A` when A = B.

## Part 1: subcommand `cidr`

`solution.sh cidr ADDR/PREFIX` prints five lines:
```
network N/PREFIX
broadcast B
first F
last L
hosts H
```
N and B are the first and last address of the block. For prefixes up to 30, F = N + 1, L = B - 1 and
H = 2^(32-PREFIX) - 2. For /31, F = N, L = B, H = 2. For /32, F = L = N and H = 1. An invalid argument (or a
missing or extra one) prints a message to stderr and exits 2.

## Part 2: subcommand `merge`

`solution.sh merge` reads SPECs from stdin, one per line (leading and trailing spaces and tabs are ignored; blank
lines and lines starting with `#` are skipped), and prints the smallest list of ranges covering exactly the same
addresses: overlapping or adjacent ranges (`10.0.0.0-10.0.0.9` and `10.0.0.10-10.0.0.20`) are joined. Print them
in ascending order, one per line. On the first invalid line print `line N: invalid` (N is the 1-based line number)
to stderr and exit 1 with no stdout.

## Part 3: subcommand `tocidr`

`solution.sh tocidr SPEC` prints the smallest list of CIDR blocks covering exactly the SPEC's addresses, as
`NETWORK/PREFIX`, in ascending order, one per line (`10.0.0.1-10.0.0.6` gives `10.0.0.1/32`, `10.0.0.2/31`,
`10.0.0.4/31`, `10.0.0.6/32`; `0.0.0.0-255.255.255.255` gives `0.0.0.0/0`). An invalid argument (or a missing
or extra one) prints a message to stderr and exits 2.

## Part 4: subcommand `acl`

`solution.sh acl RULES [ADDR...]` evaluates a firewall rule file.

- RULES holds one rule per line: `allow SPEC`, `deny SPEC`, `allow any` or `deny any`, the two words separated by
  spaces or tabs. Leading and trailing spaces and tabs are ignored; blank lines and lines starting with `#` are
  skipped. On the first invalid line print `RULES:N: invalid rule` (RULES as given, N the 1-based line number) to
  stderr and exit 1 with no stdout. A missing RULES file or an invalid ADDR argument: message to stderr, exit 2.
- The first rule whose SPEC contains an address decides; if none does, the address is denied.
- With ADDR arguments: print one line per ADDR in argument order: `ADDR allow N` or `ADDR deny N`, N being the line
  number of the deciding rule, or `ADDR deny default`.
- Without ADDR arguments: print every allowed address as the smallest list of CIDR blocks, ascending, one per line
  (no output if nothing is allowed). Merge the allowed ranges first (as in part 2), then split each merged range into
  CIDR blocks (as in part 3).

Environment: GNU bash 5.2 (64-bit integer arithmetic), GNU coreutils, GNU sed/grep, and `awk` is mawk (POSIX awk: do not rely on gawk-only features such as `asort`, `PROCINFO`, `gensub`, `strftime`). No Python, Perl, jq, `ipcalc` or `sipcalc`.
````

## What a correct result looks like

- The reply is one fenced code block with the whole `solution.sh`.
- Put it in a folder with the files below and run `bash test.sh`.
- Pass: the last line is `60/60 passed` and the exit code is 0 (the reference solution prints exactly that).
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
- [ff-study.md › 2-seed joined ranking (Nov 30)](../ff-study.md#2-seed-joined-ranking-nov-30)
- [ff-study.md › Findings](../ff-study.md#findings)
- [hosted-compare.md › Per task](../hosted-compare.md#per-task)
- [joined-failures.md › Inventory](../joined-failures.md#inventory)
- [joined-failures.md › Hidden tests against the task text](../joined-failures.md#hidden-tests-against-the-task-text)
- [joined-failures.md › Re-runs and limits](../joined-failures.md#re-runs-and-limits)
- [pair-eval-report.md › Joined tasks 2, seed 1 (Nov 26-27)](../pair-eval-report.md#joined-tasks-2-seed-1-nov-26-27)
- [rounds-study.md › Task by task](../rounds-study.md#task-by-task)
- [rounds-study.md › What kind of failure the new rounds fixed](../rounds-study.md#what-kind-of-failure-the-new-rounds-fixed)
- [rounds-study.md › No-progress stop (replay, Dec 13)](../rounds-study.md#no-progress-stop-replay-dec-13)
- [rounds-study.md › Test fitting](../rounds-study.md#test-fitting)
- [rounds-study.md › Token confidence (log-probabilities)](../rounds-study.md#token-confidence-log-probabilities)
- [rounds-study.md › A2: only half of the tests as feedback](../rounds-study.md#a2-only-half-of-the-tests-as-feedback)
- [rounds-study.md › A3: pointing the model at its least confident lines](../rounds-study.md#a3-pointing-the-model-at-its-least-confident-lines)

## Test file `test.sh`

```bash
source ./assert.sh

# --- cidr
check cidr_24 "network 192.168.1.0/24
broadcast 192.168.1.255
first 192.168.1.1
last 192.168.1.254
hosts 254" "$(bash solution.sh cidr 192.168.1.77/24)"
check cidr_odd "network 10.4.0.0/14
broadcast 10.7.255.255
first 10.4.0.1
last 10.7.255.254
hosts 262142" "$(bash solution.sh cidr 10.5.6.7/14)"
check cidr_31 "network 10.0.0.2/31
broadcast 10.0.0.3
first 10.0.0.2
last 10.0.0.3
hosts 2" "$(bash solution.sh cidr 10.0.0.3/31)"
check cidr_32 "network 1.2.3.4/32
broadcast 1.2.3.4
first 1.2.3.4
last 1.2.3.4
hosts 1" "$(bash solution.sh cidr 1.2.3.4/32)"
check cidr_0 "network 0.0.0.0/0
broadcast 255.255.255.255
first 0.0.0.1
last 255.255.255.254
hosts 4294967294" "$(bash solution.sh cidr 200.1.1.1/0)"
check cidr_30_hosts "hosts 2" "$(bash solution.sh cidr 10.0.0.9/30 | tail -n 1)"
for bad in 10.0.0.1 10.0.0.1/33 10.0.0.1/08 256.0.0.1/8 10.0.0/8 10.0.0.01/8 10.0.0.1/ /8 1.2.3.4.5/8 a.b.c.d/8 \
    "10.0.0.1/24 " 10.0.0.0-10.0.0.5 " 1.2.3.4/8" 1.2.3.-4/8; do
    check "cidr bad [$bad]" 2 "$(bash solution.sh cidr "$bad" >/dev/null 2>&1; echo $?)"
done
check cidr_extra 2 "$(bash solution.sh cidr 1.2.3.4/8 x >/dev/null 2>&1; echo $?)"

# --- merge
out=$(printf '%s\n' "# office" "10.0.0.10-10.0.0.20" "  10.0.0.0-10.0.0.9	" "" "10.0.1.0/24" \
    "10.0.0.255" "192.168.0.5" "192.168.0.7" "10.0.0.5" "172.16.0.0/12" "172.20.1.1-172.20.1.9" | bash solution.sh merge)
check merge "10.0.0.0-10.0.0.20
10.0.0.255-10.0.1.255
172.16.0.0-172.31.255.255
192.168.0.5
192.168.0.7" "$out"
check merge_numeric_order "1.0.0.0
9.0.0.0-9.0.0.1
10.0.0.0
100.0.0.0" "$(printf '100.0.0.0\n10.0.0.0\n9.0.0.1\n1.0.0.0\n9.0.0.0\n' | bash solution.sh merge)"
check merge_contained "1.0.0.0-1.0.0.100" "$(printf '1.0.0.0-1.0.0.100\n1.0.0.5-1.0.0.6\n1.0.0.7\n' | bash solution.sh merge)"
check merge_full "0.0.0.0-255.255.255.255" "$(printf '0.0.0.0/1\n128.0.0.0/1\n' | bash solution.sh merge)"
check merge_no_final_newline "1.1.1.1-1.1.1.2" "$(printf '1.1.1.1\n1.1.1.2' | bash solution.sh merge)"
check merge_empty "0:" "$(printf '# none\n\n' | bash solution.sh merge; echo "$?:")"
out=$(printf '1.1.1.1\n# x\n1.1.1.9-1.1.1.2\n2.2.2.2\n' | bash solution.sh merge 2>err); rc=$?
check merge_bad "1::line 3: invalid" "$rc:$out:$(cat err)"
for bad in "1.2.3.4 - 1.2.3.5" "1.2.3.4-" "300.1.1.1" "1.2.3.4/33" "1.2.3.4-1.2.3.5-1.2.3.6" "any"; do
    check "merge bad [$bad]" 1 "$(printf '%s\n' "$bad" | bash solution.sh merge >/dev/null 2>&1; echo $?)"
done

# --- tocidr
check tocidr_example "10.0.0.1/32
10.0.0.2/31
10.0.0.4/31
10.0.0.6/32" "$(bash solution.sh tocidr 10.0.0.1-10.0.0.6)"
check tocidr_all "0.0.0.0/0" "$(bash solution.sh tocidr 0.0.0.0-255.255.255.255)"
check tocidr_block "10.0.0.0/8" "$(bash solution.sh tocidr 10.20.30.40/8)"
check tocidr_single "8.8.8.8/32" "$(bash solution.sh tocidr 8.8.8.8)"
check tocidr_cross "10.0.0.255/32
10.0.1.0/24
10.0.2.0/23
10.0.4.0/32" "$(bash solution.sh tocidr 10.0.0.255-10.0.4.0)"
check tocidr_top "255.255.255.254/31" "$(bash solution.sh tocidr 255.255.255.254-255.255.255.255)"
check tocidr_bad 2 "$(bash solution.sh tocidr 1.2.3.5-1.2.3.4 >/dev/null 2>&1; echo $?)"
check tocidr_none 2 "$(bash solution.sh tocidr >/dev/null 2>&1; echo $?)"

# --- acl
cat > rules.txt <<'EOF'
# office network
deny 10.0.0.13
allow	10.0.0.0/28
  allow 10.0.0.16-10.0.0.20

deny 192.168.0.0/16
allow 192.168.1.1
allow 172.16.0.0/31
EOF
out=$(bash solution.sh acl rules.txt 10.0.0.13 10.0.0.1 10.0.0.20 10.0.0.21 192.168.1.1 172.16.0.1 8.8.8.8); rc=$?
check acl_rc 0 "$rc"
check acl_addrs "10.0.0.13 deny 2
10.0.0.1 allow 3
10.0.0.20 allow 4
10.0.0.21 deny default
192.168.1.1 deny 6
172.16.0.1 allow 8
8.8.8.8 deny default" "$out"
check acl_set "10.0.0.0/29
10.0.0.8/30
10.0.0.12/32
10.0.0.14/31
10.0.0.16/30
10.0.0.20/32
172.16.0.0/31" "$(bash solution.sh acl rules.txt)"
printf 'allow 1.0.0.0/8\ndeny any\nallow 2.0.0.0/8\n' > r2.txt
check acl_any "1.0.0.0/8" "$(bash solution.sh acl r2.txt)"
check acl_any_addr "2.3.4.5 deny 2" "$(bash solution.sh acl r2.txt 2.3.4.5)"
printf 'deny 0.0.0.0-9.255.255.255\nallow any\n' > r3.txt
check acl_allow_rest "10.0.0.0/7
12.0.0.0/6
16.0.0.0/4
32.0.0.0/3
64.0.0.0/2
128.0.0.0/1" "$(bash solution.sh acl r3.txt)"
printf 'allow 10.0.0.0-10.0.0.1\nallow 10.0.0.2/31\nallow 255.255.255.255\n' > r4.txt
check acl_adjacent_merge "10.0.0.0/30
255.255.255.255/32" "$(bash solution.sh acl r4.txt)"
printf 'deny any\n' > r5.txt
check acl_nothing "0:" "$(bash solution.sh acl r5.txt; echo "$?:")"
printf 'allow 1.1.1.1\npermit 2.2.2.2\n' > bad1.txt
out=$(bash solution.sh acl bad1.txt 1.1.1.1 2>err); rc=$?
check acl_bad_rule "1::bad1.txt:2: invalid rule" "$rc:$out:$(cat err)"
for bad in "allow" "allow 1.2.3.4 extra" "deny 1.2.3.4/40" "allow any 1.2.3.4" "Allow 1.2.3.4" "allow anything"; do
    printf '%s\n' "$bad" > bad.txt
    check "acl bad [$bad]" 1 "$(bash solution.sh acl bad.txt >/dev/null 2>&1; echo $?)"
done
check acl_bad_addr 2 "$(bash solution.sh acl rules.txt 10.0.0.1 10.0.0.256 >/dev/null 2>&1; echo $?)"
check acl_missing 2 "$(bash solution.sh acl nope.txt 1.1.1.1 >/dev/null 2>&1; echo $?)"
check bad_subcommand 2 "$(bash solution.sh bogus >/dev/null 2>&1; echo $?)"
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
