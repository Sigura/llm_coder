# More rounds with test feedback (rounds study)

Question: on the 12 harder ("joined") tasks, do more rounds with test feedback solve more tasks?

How: we took the stored 2-round runs and continued every failed task-run for two more rounds (rounds 3 and 4).
Rounds 1 and 2 were not run again: the harness replays the stored replies and test output, then asks the model for
round 3. Each new round sees the failing test output of the round before, like round 2 did.

Two setups, two seeds each (the same stored runs as in the second rescore):
- **DeepSeek alone**: DeepSeek V4.1 Flash writes, sees the test output, writes again.
- **DS + Qwen3.8 review**: DeepSeek writes, Qwen3.8-27B reviews, DeepSeek revises (no compile gate).

Same sampling as the stored runs (temperature 1.0, top-p 1.0, 32k reply cap, thinking off), one job, solo runs first.
Runs: Dec 9 23:35 to Dec 10 06:02, job `llm_coder-job-20261209-233552`.

## Short answer

- **Yes, more rounds help a lot.** Over both setups, round 3 added 2.5–3 solved tasks per seed. Round 4 added 2 more
  for DeepSeek alone and 0.5 for the review setup.
- **DeepSeek alone with 4 rounds beats the review setup with 2 rounds**: 9.5 vs 6.0 of 12 per seed (seed 1: 11 vs
  7, seed 2: 8 vs 5). It also needs less time per solved task (34 vs 76 minutes).
- **After 4 rounds both setups tie** at 9.5 of 12. The review's head start at round 2 is gone by round 4.
- **The keep-best guard never helped.** It fired 5 times and none of those task-runs was solved later.
- **No test fitting**: none of the 16 new solves hard-codes a test input or output.
- **Token confidence says little about pass or fail** (AUC 0.55–0.56), but the lines a later fix changed were often
  among the least confident lines (small sample). Naming those lines in the round-3 feedback did not help (A3:
  8 of 26 solved with the pointer, 11 without).

## Solved and quality, before and after

"N=2" is the stored result (before). "N=3" and "N=4" add the new rounds (after). Solved = tasks of 12 that pass all
hidden tests in the first N rounds. Quality = share of hidden tests passed by the best round so far, mean over the
12 tasks (1.0 = all pass).

| setup | seed | solved N=2 (before) | solved N=3 | solved N=4 (after) | quality N=2 | quality N=3 | quality N=4 | minutes per solved task N=2 | minutes per solved task N=4 |
|---|---|---|---|---|---|---|---|---|---|
| DeepSeek alone | 1 | 5 | 9 | 11 | 0.907 | 0.983 | 0.997 | 46 | 32 |
| DeepSeek alone | 2 | 5 | 6 | 8 | 0.938 | 0.947 | 0.972 | 46 | 36 |
| DeepSeek alone | mean | 5.0 | 7.5 | 9.5 | 0.922 | 0.965 | 0.985 | 46 | 34 |
| DS + Qwen3.8 review | 1 | 7 | 11 | 11 | 0.962 | 0.984 | 0.984 | 70 | 51 |
| DS + Qwen3.8 review | 2 | 5 | 7 | 8 | 0.921 | 0.954 | 0.983 | 81 | 67 |
| DS + Qwen3.8 review | mean | 6.0 | 9.0 | 9.5 | 0.942 | 0.969 | 0.983 | 76 | 59 |

In plain words:
- DeepSeek alone almost doubles its solved count: 5.0 → 9.5 of 12.
- The review setup gains less from the extra rounds: 6.0 → 9.5. Nearly all of its gain comes in round 3.
- Minutes per solved task go down with more rounds. The extra rounds are short, because they fix a nearly working
  program, and every new solve spreads the time already spent.
- Seed 1 solves 3 tasks more than seed 2 in both setups (11 vs 8). With 12 tasks and 2 seeds, a difference of 1–2
  tasks between setups is noise. So "tie at N=4" is the honest reading, not "one is better".

### The same without sh_log_report

The task text of sh_log_report changed between round 2 and round 3 (see [Limits](#limits)). Without that task (11
tasks):

| setup | seed | solved N=2 (before) | solved N=3 | solved N=4 (after) | quality N=2 | quality N=3 | quality N=4 | minutes per solved task N=2 | minutes per solved task N=4 |
|---|---|---|---|---|---|---|---|---|---|
| DeepSeek alone | 1 | 4 | 8 | 10 | 0.898 | 0.982 | 0.997 | 50 | 33 |
| DeepSeek alone | 2 | 4 | 5 | 7 | 0.932 | 0.942 | 0.970 | 48 | 36 |
| DeepSeek alone | mean | 4.0 | 6.5 | 8.5 | 0.915 | 0.962 | 0.983 | 49 | 34 |
| DS + Qwen3.8 review | 1 | 7 | 10 | 10 | 0.963 | 0.982 | 0.982 | 63 | 49 |
| DS + Qwen3.8 review | 2 | 5 | 7 | 8 | 0.932 | 0.963 | 0.985 | 70 | 57 |
| DS + Qwen3.8 review | mean | 6.0 | 8.5 | 9.0 | 0.948 | 0.973 | 0.984 | 66 | 53 |

The picture does not change: DeepSeek alone 4.0 → 8.5, review 6.0 → 9.0, and solo at N=4 (8.5) is above review at
N=2 (6.0).

## Task by task

The round in which each task-run was first solved. **Bold** = solved only in the new rounds 3 or 4. "—" = still not
solved after 4 rounds.

| task | DeepSeek alone s1 | DeepSeek alone s2 | DS + Qwen3.8 review s1 | DS + Qwen3.8 review s2 |
|---|---|---|---|---|
| kt_booking | 1 | **4** | 2 | 2 |
| kt_cache_render | 2 | **3** | 1 | 1 |
| py_build | 1 | 1 | 2 | 1 |
| py_patcher | **4** | 2 | 2 | — |
| py_release | — | 2 | **3** | **3** |
| py_scheduler | **3** | 1 | 1 | **3** |
| py_splitter | 2 | — | **3** | 2 |
| py_table | **3** | — | 2 | **4** |
| sh_files | **3** | — | **3** | — |
| sh_log_report | 2 | 2 | **3** | — |
| sh_net | **3** | **4** | 1 | 2 |
| sh_ops | **4** | — | — | — |

- 16 task-runs were solved only in the new rounds: 9 for DeepSeek alone, 7 for the review setup.
- sh_ops stays the hardest task: unsolved in 3 of 4 task-runs. sh_files is unsolved in 2.
- Every task was solved by at least one task-run.

### What kind of failure the new rounds fixed

Failure class from [joined-failures.md](joined-failures.md) (`results/joined-failures/failures.csv`), for the 16
newly solved task-runs:

| setup | seed | task | solved in round | hidden tests passed at N=2 | failure class |
|---|---|---|---|---|---|
| DeepSeek alone | 1 | py_patcher | 4 | 0.862 | 2 edge case (high) |
| DeepSeek alone | 1 | py_scheduler | 3 | 0.643 | 3 wrong logic (high) |
| DeepSeek alone | 1 | sh_ops | 4 | 0.732 | 3 wrong logic (high) |
| DeepSeek alone | 1 | py_table | 3 | 0.950 | 2 edge case (high) |
| DeepSeek alone | 1 | sh_files | 3 | 0.912 | 3 wrong logic (high) |
| DeepSeek alone | 1 | sh_net | 3 | 0.817 | 3 wrong logic (high) |
| DeepSeek alone | 2 | kt_cache_render | 3 | 0.931 | 2 edge case (high) |
| DeepSeek alone | 2 | kt_booking | 4 | 0.947 | 2 edge case (high) |
| DeepSeek alone | 2 | sh_net | 4 | 0.950 | 6 format or harness (high) |
| DS + Qwen3.8 review | 1 | py_release | 3 | 0.893 | 2 edge case (low) |
| DS + Qwen3.8 review | 1 | sh_log_report | 3 | 0.951 | 6 format or harness (high) |
| DS + Qwen3.8 review | 1 | py_splitter | 3 | 0.952 | 2 edge case (high) |
| DS + Qwen3.8 review | 1 | sh_files | 3 | 0.947 | 3 wrong logic (high) |
| DS + Qwen3.8 review | 2 | py_release | 3 | 0.929 | 2 edge case (low) |
| DS + Qwen3.8 review | 2 | py_scheduler | 3 | 0.964 | 2 edge case (high) |
| DS + Qwen3.8 review | 2 | py_table | 4 | 0.800 | 3 wrong logic (high) |

Edge cases (8) and wrong logic (6) both get fixed. Even programs that passed only 64–80% of the tests at round 2
were fixed. The sh_log_report solve (review, seed 1) came right after its task text was fixed, so it may be the text
fix and not the extra round.

### Task-runs that never improved

Not solved after 4 rounds, and the best quality after 4 rounds is no higher than after 2:

| setup | seed | task | quality N=2 | quality N=4 | failure class |
|---|---|---|---|---|---|
| DeepSeek alone | 1 | py_release | 0.964 | 0.964 | 1 missed requirement (high) |
| DeepSeek alone | 2 | sh_files | 0.912 | 0.912 | 3 wrong logic (high) |
| DS + Qwen3.8 review | 1 | sh_ops | 0.803 | 0.803 | 2 edge case (high) |
| DS + Qwen3.8 review | 2 | py_patcher | 0.966 | 0.966 | 2 edge case (high) |
| DS + Qwen3.8 review | 2 | sh_files | 0.930 | 0.930 | 2 edge case (high) |

The other 5 unsolved task-runs (DeepSeek alone s2: py_splitter, py_table, sh_ops; review s2: sh_log_report, sh_ops)
did pass more tests in rounds 3–4, but not all of them.

## Keep-best guard

If a new round passed fewer tests than the best earlier round, the guard rolled the conversation back to that best
round before the next try. (On a tie the latest round counts as best.)

| setup | seed | live rounds | guard fired | where (fired after round, back to round) |
|---|---|---|---|---|
| DeepSeek alone | 1 | 10 | 0 | — |
| DeepSeek alone | 2 | 13 | 3 | sh_ops (after 3, back to 2), py_splitter (after 2, back to 1), py_table (after 3, back to 2) |
| DS + Qwen3.8 review | 1 | 6 | 0 | — |
| DS + Qwen3.8 review | 2 | 12 | 2 | sh_ops (after 2, back to 1), sh_files (after 3, back to 2) |

The guard fired 5 times in 41 live rounds. None of those 5 task-runs was solved afterwards. The sample is small, but
there is no sign that the guard helps.

Repeated replies: after a rollback the model gets the same messages and the same seed as before. If the seed fixed
the reply, it would write the same answer again. None of the 5 replies after a rollback repeated an earlier reply.
One live reply was a copy for another reason: DeepSeek alone, seed 2, kt_booking round 3 is word for word the same
as round 2 (2,556 tokens, mean token log-probability −0.001). Its prompt was different (it had the round-2 test
output), so the model copied its own code. Round 4 then solved it.

## Test fitting

For each of the 16 newly solved task-runs we compared the solving code with the best earlier round (unified diff,
`rounds_study.py --diffs`). We looked for string or number literals that appear in the hidden tests but not in the
task text, and read the added conditions.

- No solve hard-codes a hidden test's input or expected output.
- The only literals the scan matched are common code: shell idioms (`$dir`, `%s\n`), IPv4 constants (256,
  4294967295), the `\001` field separator in a comment, and a variable name (`comps`).
- One borderline case: DeepSeek alone, seed 2, sh_net round 4 adds a special branch for the full address range
  (`0.0.0.0-255.255.255.255` → `0.0.0.0/0`). This example is in the task text itself. The same diff also fixes the
  general block-size loop, so it is not test fitting.

## Token confidence (log-probabilities)

For rounds 3 and 4 the server returned the probability of every token. We used only the code tokens: the tokens of
the last fenced code block, which is the code the tests ran. All 41 live rounds have them (all calls returned
probabilities). Script: `stack/scripts/logprob_study.py`.

**1. Does confidence predict pass or fail?** AUC = chance that a random passed attempt is more confident than a
random failed one (0.5 = no signal, 1.0 = perfect).

| score | passed (16): mean | failed (25): mean | AUC |
|---|---|---|---|
| mean token log-probability | −0.022 | −0.037 | 0.56 |
| mean of the least confident line | −0.925 | −1.015 | 0.55 |
| share of tokens below −2.3 (p < 0.1) | 0.003 | 0.004 | 0.56 |

Hardly. Failed code is only a little less confident than passing code.

**2. Do the least confident lines point to the bug?** For the 5 failed live rounds that a later round solved, we
took the lines that the fix replaced or deleted, and asked how many of them were among the 5 least confident lines
of the failed code.

| setup | seed | task | round | code lines | lines the fix changed | changed lines among the 5 least confident | chance of at least one |
|---|---|---|---|---|---|---|---|
| DeepSeek alone | 1 | py_patcher | 3 | 508 | 41 | 4 | 0.34 |
| DeepSeek alone | 1 | sh_ops | 3 | 402 | 218 | 5 | 0.98 |
| DeepSeek alone | 2 | kt_booking | 3 | 275 | 71 | 3 | 0.78 |
| DeepSeek alone | 2 | sh_net | 3 | 341 | 12 | 3 | 0.16 |
| DS + Qwen3.8 review | 2 | py_table | 3 | 253 | 26 | 5 | 0.42 |

- In all 5 rounds at least one changed line was among the 5 least confident (2.7 expected by chance).
- 20 of these 25 least confident lines were later changed. Chance would give 5.1.
- This is a hint, not proof. There are only 5 rounds, and sh_ops changed more than half of its lines. If it holds,
  pointing the model at its least confident lines could help a retry.

## Server and runs

| run | start | end | load samples | samples with DeepSeek shared | max prompt tokens | capped | server rejected | live reply equal to an earlier one | token probabilities |
|---|---|---|---|---|---|---|---|---|---|
| solo joined s1 | 12-09 23:35 | 12-10 01:28 | 225 | 156 | 21422 | 0 | 0 | 0 | 7 of 7 calls |
| solo joined2 s1 | 12-10 01:28 | 12-10 01:44 | 31 | 0 | 13451 | 0 | 0 | 0 | 3 of 3 calls |
| solo joined s2 | 12-10 01:44 | 12-10 02:04 | 40 | 0 | 10906 | 0 | 0 | 0 | 3 of 3 calls |
| solo joined2 s2 | 12-10 02:04 | 12-10 02:42 | 76 | 0 | 13593 | 0 | 0 | 1 | 10 of 10 calls |
| rq8 joined s1 | 12-10 02:42 | 12-10 03:33 | 101 | 0 | 18518 | 0 | 0 | 0 | 8 of 8 calls |
| rq8 joined2 s1 | 12-10 03:33 | 12-10 03:51 | 36 | 0 | 10193 | 0 | 0 | 0 | 4 of 4 calls |
| rq8 joined s2 | 12-10 03:51 | 12-10 05:18 | 174 | 0 | 27988 | 0 | 0 | 0 | 16 of 16 calls |
| rq8 joined2 s2 | 12-10 05:18 | 12-10 06:02 | 88 | 0 | 12440 | 0 | 0 | 0 | 8 of 8 calls |

- DeepSeek was shared with other work (another request running, or one queued) in 156 of 225 load samples (every
  30 s) during the first run only. The other runs had the server to themselves.
- The longest prompt was 28k tokens, far below the server's limit. No reply hit the 32k cap and the server rejected
  no request.
- Time for the new rounds: DeepSeek alone 3 h 7 min (23 live rounds), review setup 3 h 20 min (18 live rounds plus
  their reviews).

## Setup details

- Tools (recorded in every result file): Python 3.15.2 (conda env), GNU bash 5.2.21, mawk 1.3.4, kotlinc 2.4.255-SNAPSHOT,
  OpenJDK 21.0.10.
- Four test decisions, made on Dec 9 before the runs (see [joined-failures.md](joined-failures.md)):
  - py_build: test `test_plan_errors` dropped.
  - sh_log_report: the `newline_value` check loosened (a CR may stay).
  - py_release: the `~>1` case dropped.
  - py_table: the test that a header line ending in `\|` is rejected stays. The task text says "cells are the parts
    between unescaped `|` characters" and "`\|` inside a cell stands for a literal `|`", so such a line has no
    closing pipe.
- Baseline: N=2 is the second rescore of the stored runs (`results/joined-failures/rescored`). It matches the
  other docs: DeepSeek alone 10 of 24, review 12 of 24.
- Harness (burnish PR #13): `--replay-attempts 2` replays the stored rounds, `--keep-best` is the guard,
  `--logprobs-from 3` saves token probabilities for rounds 3–4, and a task-run stops when it is solved.

## Limits

- **Task text changed between round 2 and round 3** (see [joined-failures.md](joined-failures.md#task-text-changes-new-runs-only)):
  sh_log_report now shows `\n` and `\r\n` instead of real line breaks, and the six Python tasks end with
  "Environment: Python 3.15 (CPython).". The tables above are given with and without sh_log_report. The Python line
  states a fact the tests already assumed, so we expect no effect, but we cannot separate it.
- **Replayed review rounds have no review in the history.** The stored runs keep only the final (revised) reply and
  its test output, not the draft or the review. So in rounds 3–4 the review setup's model sees its earlier final
  replies and test output, but not the earlier reviews.
- **Two seeds, 12 tasks.** Differences of 1–2 tasks between setups are noise. Seed 1 and seed 2 differ by 3 tasks
  within each setup.
- **The seed does not fix the reply.** A probe with the same seed and prompt gave different replies under load. So
  each seed is one sample, not a repeatable run.
- **Minutes mix old and new runs.** Rounds 1–2 are the stored times (November, other server load); rounds 3–4 are
  new. Minutes per solved task are a rough guide only.
- **Token confidence (line level) rests on 5 rounds.**

## A1: the 29 small tasks, 4 rounds

Question: on the 29 small tasks (python, bash, kotlin), is the review setup still ahead of DeepSeek alone when both
get 4 rounds?

How: the same idea as above, on the stored small-task runs, 3 seeds each. DeepSeek alone already had 3 stored
rounds (KT FP8, Dec 5-6), so only round 4 is new. The review setup had 2 stored rounds (KT FP8, Nov 23-24), so rounds 3 and 4
are new. A task-run stops when it is solved. Stored rounds are tested again with today's tests. Job `llm_coder-job-20261210-105609`, Dec 10 10:56 to 14:07.

Solved = tasks of 29 that pass all hidden tests in the first N rounds. Quality = share of hidden tests passed by
the best round so far, mean over the 29 tasks.

| setup | seed | solved N=2 | solved N=3 | solved N=4 | quality N=2 | quality N=3 | quality N=4 | live rounds | minutes per solved task N=4 |
|---|---|---|---|---|---|---|---|---|---|
| DeepSeek alone | 1 | 21 | 25 | 26 | 0.911 | 0.957 | 0.959 | 4 | 9.3 |
| DeepSeek alone | 2 | 23 | 26 | 27 | 0.934 | 0.964 | 0.990 | 3 | 11.6 |
| DeepSeek alone | 3 | 23 | 26 | 28 | 0.915 | 0.988 | 0.997 | 3 | 11.5 |
| DeepSeek alone | mean | 22.3 | 25.7 | 27.0 | 0.920 | 0.970 | 0.982 | 10 | 10.8 |
| DS + Qwen3.8 review | 1 | 29 | 29 | 29 | 1.000 | 1.000 | 1.000 | 0 | 8.9 |
| DS + Qwen3.8 review | 2 | 27 | 27 | 28 | 0.992 | 0.992 | 0.994 | 5 | 9.4 |
| DS + Qwen3.8 review | 3 | 26 | 28 | 28 | 0.979 | 0.996 | 0.996 | 4 | 12.9 |
| DS + Qwen3.8 review | mean | 27.3 | 28.0 | 28.3 | 0.990 | 0.996 | 0.997 | 9 | 10.4 |

Paired gain of the review over DeepSeek alone: per task, the difference in solve rate over the 3 seeds, summed over
the 29 tasks. The interval is a 95% bootstrap over tasks.

| N | solved: review - alone | quality: review - alone |
|---|---|---|
| 2 | +5.0 [+2.3, +7.7] | +2.0 [+0.7, +3.9] |
| 3 | +2.3 [+0.3, +4.3] | +0.8 [+0.2, +1.5] |
| 4 | +1.3 [-0.7, +3.3] | +0.4 [-0.0, +1.0] |

In plain words:
- With 2 rounds the review setup is clearly ahead: 5 tasks of 29.
- DeepSeek alone catches up in rounds 3 and 4: 22.3 → 27.0. The review setup goes 27.3 → 28.3.
- With 4 rounds the review setup is still ahead by about 1 task of 29, but the interval includes 0. This is noise,
  not a win.
- Minutes per solved task are about equal at N=4 (10.8 vs 10.4).
- Seeds differ by 1-2 tasks within each setup, as large as the gap between the setups at N=4.

Limits:
- **Old and new rounds ran weeks apart.** All rounds ran on DeepSeek KT FP8 on :8080. The review's stored rounds
  ran on the server started Nov 22 23:30 (`llm/logs/kt-serve-20261122-2330.log`, model
  `deepseek-v4.1-flash-1017-fp8`, port 8080, requests through Nov 23 23:00 to Nov 24 13:00). The KT wrapper got
  patches since then, so it is the same model and weights, not the same server build.
- **N=2 for the review setup is 27.3 here, 27.0 in [config-study.md](config-study.md).** The difference is one
  task-run: py_e_flatten, review seed 2. The stored run passed round 1 under the old 5 tests and stopped. On Nov 26
  a sixth hidden test was added (burnish 37e229e: `test_more_conflicts`, `flatten({}) == {}`). Under that test round 1
  fails, so the rescored file counts it as unsolved. A1 replays round 1 (it fails the same way), then runs round 2
  live on Dec 10, and that round passes. So this is a changed test, not a test that varies between runs. It is also
  the only live round inside N=2.
- **DeepSeek was shared.** During solo seed 1 (10:58-11:20) my scorer check also used DeepSeek. Across A1, most load
  samples saw another request running or queued. This changes the minutes, not which tasks pass.
- **The replayed review rounds have no review in the history**, the same as on the joined tasks above.
- **Few live rounds**: 10 for DeepSeek alone, 9 for the review setup. Review seed 1 solved everything in its stored
  rounds and ran no new round.
- **Minutes mix old and new runs**, as above.

## A2: only half of the tests as feedback

Question: do rounds 3 and 4 still help when the model sees only half of the hidden tests? And do their fixes also pass
the other half, which the model never sees?

How: the same 8 runs as the joined-task study above (2 setups, 2 seeds, joined and joined2). Rounds 1-2 are replayed
as before. Before round 3, each task's hidden tests are split into a visible half and a held-out half
(`stack/scripts/visible_split.py`; split in `stack/eval/visible-split.json`). From round 3 the model gets
only the visible half's output, and a task-run stops when the visible half passes. Scoring still uses all tests, and
also each half alone. Job `llm_coder-job-20261210-114705` (Dec 10 14:07 to 19:15), resumed as
`llm_coder-job-20261210-195144` (19:51 to Dec 11 00:39).

Solved = tasks of 12 that pass all tests. Quality = share of tests passed by the best round so far, mean over the 12
tasks.

| setup | seed | solved N=2 | solved N=3 | solved N=4 | solved N=4, all tests as feedback (above) | held-out quality N=2 | held-out quality N=4 | visible quality N=2 | visible quality N=4 |
|---|---|---|---|---|---|---|---|---|---|
| DeepSeek alone | 1 | 5 | 8 | 10 | 11 | 0.879 | 0.966 | 0.929 | 0.980 |
| DeepSeek alone | 2 | 5 | 7 | 8 | 8 | 0.932 | 0.958 | 0.942 | 0.984 |
| DeepSeek alone | mean | 5.0 | 7.5 | 9.0 | 9.5 | 0.906 | 0.962 | 0.935 | 0.982 |
| DS + Qwen3.8 review | 1 | 7 | 10 | 10 | 11 | 0.964 | 0.979 | 0.958 | 0.982 |
| DS + Qwen3.8 review | 2 | 5 | 8 | 9 | 8 | 0.932 | 0.971 | 0.913 | 0.966 |
| DS + Qwen3.8 review | mean | 6.0 | 9.0 | 9.5 | 9.5 | 0.948 | 0.975 | 0.935 | 0.974 |

In plain words:
- The extra rounds help about as much with half the tests as with all of them: DeepSeek alone 5.0 → 9.0 (9.5 with
  all tests), the review setup 6.0 → 9.5 (9.5). A difference of 0.5 task is noise.
- The fixes carry over to tests the model never saw. Held-out quality rises about as much as visible quality
  (DeepSeek alone 0.906 → 0.962, review 0.948 → 0.975). So rounds 3-4 fix real bugs; they do not fit the shown tests.
- 12 of the 16 round-3/4 solves above happen again with the visible half only.
- The cost of hiding tests: 4 task-runs passed the whole visible half but not the held-out half (review s1
  py_splitter 0.90, review s2 py_patcher 0.93, DeepSeek alone s1 py_table 0.90, DeepSeek alone s2 kt_booking 0.89,
  held-out share). The run stops there because the visible half passes, so these count as not solved.

Limits:
- **Uneven halves for two bash tasks.** A bash loop's checks stay in one half, so sh_files splits 37/20 and sh_net
  40/20 tests.
- **One DeepSeek restart.** At 19:15 the DeepSeek server was killed during review joined s1 (cause not confirmed). The
  run resumed from its partial file; the task cut mid-reply was run again from its start.
- **Two seeds, 12 tasks.** Differences of 1-2 tasks are noise.
- Same as above: the replayed review rounds have no review in the history, and minutes mix old and new runs.

## A3: pointing the model at its least confident lines

Question: the token-confidence section found that the lines a later fix changed were often among the 5 least
confident lines. Does round 3 solve more if the feedback names those lines?

How: the same 8 runs (2 setups, 2 seeds, joined and joined2), rounds 1-2 replayed, one live round 3. Round 2 had no
stored token probabilities, so DeepSeek scored each failed round-2 reply afterwards, in the context the writer had
(`stack/scripts/score_logprobs.py`, `pointer_study.py build`). The 5 lines of the last code block with the lowest
mean token log-probability go into the round-3 feedback, after the test output: "Check these 5 lines of your previous
file first, the ones you were least sure about when writing it: line 12: `...`; ...". Each run is done twice: once
without the pointer (control) and once with it. Job `llm_coder-job-20261211-074804` (Dec 11 07:48 to 15:08; DeepSeek
was not restarted during it).

Counted: task-runs that still failed after round 2 (26), and how many round 3 solved.

| setup | seed | task-runs | solved in round 3 without pointer | with pointer |
|---|---|---|---|---|
| DeepSeek alone | 1 | 7 | 1 (sh_net) | 3 (py_patcher, py_release, sh_net) |
| DeepSeek alone | 2 | 7 | 3 (kt_cache_render, sh_files, sh_net) | 1 (sh_net) |
| DS + Qwen3.8 review | 1 | 5 | 3 (py_release, sh_log_report, py_splitter) | 4 (py_release, sh_log_report, py_splitter, sh_files) |
| DS + Qwen3.8 review | 2 | 7 | 4 (py_patcher, py_release, py_scheduler, sh_files) | 0 (-) |
| all | | 26 | 11 | 8 |

In plain words:
- The pointer does not help. Without it round 3 solved 11 of 26, with it 8 of 26. The original round 3 of the
  rounds study (also without pointer) solved 11 of the same 26.
- Pairs: 5 task-runs were solved both ways, 12 neither way, 6 only without the pointer and 3 only with it. 6 against
  3 is noise (sign test p ≈ 0.5), and the seeds go both ways (DeepSeek alone s1 +2, s2 −2).
- The one large gap, review s2 (4 against 0), is three near misses in one run: py_patcher 28/29, py_release 27/28,
  py_scheduler 26/28 tests with the pointer.
- So the hint from the token-confidence section does not turn into more solves. Low-confidence lines may sit near the
  bug, but naming them does not make the model fix it.

Limits:
- **One live round 3 per arm, 26 task-runs.** A different sample changes 1-3 solves per setup and seed, as large as
  the differences here.
- **Round 2 scored afterwards.** Its probabilities come from scoring the stored reply, not from the call that wrote
  it. For the review setup, round 2 is scored as the writer's direct output (the review is not in the context).
- **Lines include comments,** the same measure as the token-confidence section; a comment line can be among the 5.
- **Scorer fix during the run.** The first try stopped on py_table (em dashes split over byte tokens); fixed before
  the runs (commit 5d8de21), so all 16 runs used the same pointers.

## Reproduce

```
stack/scripts/rounds-study.sh                     # the runs (uses DeepSeek on :8080 and Qwen3.8 on :8086)
python3 stack/scripts/rounds_study.py              # all tables above, from results/rounds-study
python3 stack/scripts/rounds_study.py --diffs DIR  # plus the diffs for the test-fitting check
python3 stack/scripts/logprob_study.py             # token confidence
stack/scripts/rounds-next.sh small visible pointer  # A1, A2, A3 (results/rounds-small, rounds-visible, pointer-study)
python3 results/rounds-small/table.py              # A1 table; the same for rounds-visible (A2) and pointer-study (A3)
```

Result files: `results/rounds-study/*-rounds-*.json` (one per setup, task set and seed), `*-logprobs.jsonl` (token
probabilities of rounds 3–4) and `server-load.tsv` (DeepSeek load every 30 s).
