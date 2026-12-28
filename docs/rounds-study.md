# More rounds with test feedback (rounds study)

## Best scenario so far

One strong writer (DeepSeek), compile gate, test output as feedback, up to four rounds; a Qwen3.8 reviewer only
when rounds are few (+5.0 of 29 at two rounds, +1.3 noise at four; A1). Leave out smoke runs, verdict gates,
keep-best, a stop on the first repeated failure (No-progress stop), review on failure (B2), confidence marks (A3, B3) and writer rules for DeepSeek. Measured separately;
C5 runs them as one setup.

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

The task text of [sh_log_report](tasks/34-joined-sh_log_report.md) changed between round 2 and round 3 (see [Limits](#limits)). Without that task (11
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
| [kt_booking](tasks/36-joined-kt_booking.md) | 1 | **4** | 2 | 2 |
| [kt_cache_render](tasks/30-joined-kt_cache_render.md) | 2 | **3** | 1 | 1 |
| [py_build](tasks/37-joined-py_build.md) | 1 | 1 | 2 | 1 |
| [py_patcher](tasks/31-joined-py_patcher.md) | **4** | 2 | 2 | — |
| [py_release](tasks/32-joined-py_release.md) | — | 2 | **3** | **3** |
| [py_scheduler](tasks/33-joined-py_scheduler.md) | **3** | 1 | 1 | **3** |
| [py_splitter](tasks/38-joined-py_splitter.md) | 2 | — | **3** | 2 |
| [py_table](tasks/39-joined-py_table.md) | **3** | — | 2 | **4** |
| [sh_files](tasks/40-joined-sh_files.md) | **3** | — | **3** | — |
| [sh_log_report](tasks/34-joined-sh_log_report.md) | 2 | 2 | **3** | — |
| [sh_net](tasks/41-joined-sh_net.md) | **3** | **4** | 1 | 2 |
| [sh_ops](tasks/35-joined-sh_ops.md) | **4** | — | — | — |

- 16 task-runs were solved only in the new rounds: 9 for DeepSeek alone, 7 for the review setup.
- sh_ops stays the hardest task: unsolved in 3 of 4 task-runs. sh_files is unsolved in 2.
- Every task was solved by at least one task-run.

### What kind of failure the new rounds fixed

Failure class from [joined-failures.md](joined-failures.md) (`results/joined-failures/failures.csv`), for the 16
newly solved task-runs:

| setup | seed | task | solved in round | hidden tests passed at N=2 | failure class |
|---|---|---|---|---|---|
| DeepSeek alone | 1 | [py_patcher](tasks/31-joined-py_patcher.md) | 4 | 0.862 | 2 edge case (high) |
| DeepSeek alone | 1 | [py_scheduler](tasks/33-joined-py_scheduler.md) | 3 | 0.643 | 3 wrong logic (high) |
| DeepSeek alone | 1 | [sh_ops](tasks/35-joined-sh_ops.md) | 4 | 0.732 | 3 wrong logic (high) |
| DeepSeek alone | 1 | [py_table](tasks/39-joined-py_table.md) | 3 | 0.950 | 2 edge case (high) |
| DeepSeek alone | 1 | [sh_files](tasks/40-joined-sh_files.md) | 3 | 0.912 | 3 wrong logic (high) |
| DeepSeek alone | 1 | [sh_net](tasks/41-joined-sh_net.md) | 3 | 0.817 | 3 wrong logic (high) |
| DeepSeek alone | 2 | [kt_cache_render](tasks/30-joined-kt_cache_render.md) | 3 | 0.931 | 2 edge case (high) |
| DeepSeek alone | 2 | [kt_booking](tasks/36-joined-kt_booking.md) | 4 | 0.947 | 2 edge case (high) |
| DeepSeek alone | 2 | [sh_net](tasks/41-joined-sh_net.md) | 4 | 0.950 | 6 format or harness (high) |
| DS + Qwen3.8 review | 1 | [py_release](tasks/32-joined-py_release.md) | 3 | 0.893 | 2 edge case (low) |
| DS + Qwen3.8 review | 1 | [sh_log_report](tasks/34-joined-sh_log_report.md) | 3 | 0.951 | 6 format or harness (high) |
| DS + Qwen3.8 review | 1 | [py_splitter](tasks/38-joined-py_splitter.md) | 3 | 0.952 | 2 edge case (high) |
| DS + Qwen3.8 review | 1 | [sh_files](tasks/40-joined-sh_files.md) | 3 | 0.947 | 3 wrong logic (high) |
| DS + Qwen3.8 review | 2 | [py_release](tasks/32-joined-py_release.md) | 3 | 0.929 | 2 edge case (low) |
| DS + Qwen3.8 review | 2 | [py_scheduler](tasks/33-joined-py_scheduler.md) | 3 | 0.964 | 2 edge case (high) |
| DS + Qwen3.8 review | 2 | [py_table](tasks/39-joined-py_table.md) | 4 | 0.800 | 3 wrong logic (high) |

Edge cases (8) and wrong logic (6) both get fixed. Even programs that passed only 64–80% of the tests at round 2
were fixed. The sh_log_report solve (review, seed 1) came right after its task text was fixed, so it may be the text
fix and not the extra round.

### Task-runs that never improved

Not solved after 4 rounds, and the best quality after 4 rounds is no higher than after 2:

| setup | seed | task | quality N=2 | quality N=4 | failure class |
|---|---|---|---|---|---|
| DeepSeek alone | 1 | [py_release](tasks/32-joined-py_release.md) | 0.964 | 0.964 | 1 missed requirement (high) |
| DeepSeek alone | 2 | [sh_files](tasks/40-joined-sh_files.md) | 0.912 | 0.912 | 3 wrong logic (high) |
| DS + Qwen3.8 review | 1 | [sh_ops](tasks/35-joined-sh_ops.md) | 0.803 | 0.803 | 2 edge case (high) |
| DS + Qwen3.8 review | 2 | [py_patcher](tasks/31-joined-py_patcher.md) | 0.966 | 0.966 | 2 edge case (high) |
| DS + Qwen3.8 review | 2 | [sh_files](tasks/40-joined-sh_files.md) | 0.930 | 0.930 | 2 edge case (high) |

The other 5 unsolved task-runs (DeepSeek alone s2: [py_splitter](tasks/38-joined-py_splitter.md), [py_table](tasks/39-joined-py_table.md), sh_ops; review s2: [sh_log_report](tasks/34-joined-sh_log_report.md), sh_ops)
did pass more tests in rounds 3–4, but not all of them.

## Keep-best guard

If a new round passed fewer tests than the best earlier round, the guard rolled the conversation back to that best
round before the next try. (On a tie the latest round counts as best.)

| setup | seed | live rounds | guard fired | where (fired after round, back to round) |
|---|---|---|---|---|
| DeepSeek alone | 1 | 10 | 0 | — |
| DeepSeek alone | 2 | 13 | 3 | [sh_ops](tasks/35-joined-sh_ops.md) (after 3, back to 2), [py_splitter](tasks/38-joined-py_splitter.md) (after 2, back to 1), [py_table](tasks/39-joined-py_table.md) (after 3, back to 2) |
| DS + Qwen3.8 review | 1 | 6 | 0 | — |
| DS + Qwen3.8 review | 2 | 12 | 2 | [sh_ops](tasks/35-joined-sh_ops.md) (after 2, back to 1), [sh_files](tasks/40-joined-sh_files.md) (after 3, back to 2) |

The guard fired 5 times in 41 live rounds. None of those 5 task-runs was solved afterwards. The sample is small, but
there is no sign that the guard helps.

Repeated replies: after a rollback the model gets the same messages and the same seed as before. If the seed fixed
the reply, it would write the same answer again. None of the 5 replies after a rollback repeated an earlier reply.
One live reply was a copy for another reason: DeepSeek alone, seed 2, [kt_booking](tasks/36-joined-kt_booking.md) round 3 is word for word the same
as round 2 (2,556 tokens, mean token log-probability −0.001). Its prompt was different (it had the round-2 test
output), so the model copied its own code. Round 4 then solved it.

## No-progress stop (replay, Dec 13)

Question: if a task-run stopped as soon as a failing round left the same test output as the round before, how many
rounds would it save, and would it cut any run that solved later?

How: replayed on the stored runs, with no new model calls: this study, A1 (29 small tasks, 3 seeds) and A2 (half
the tests visible; the model's own feedback, `visible_output`, is compared). The stop can fire after round 2, 3 or 4.
"Same" is checked three ways: **exact** text; **normalised** (temp dir names, line numbers, times and hex addresses
blanked); **failing tests** (the same set of `FAIL <name>` lines). Saved = rounds after the stop that did run. Lost =
the task-run was solved in one of those rounds. Script: `results/no-progress/replay.py` (`--list` for each stop).

| tasks | setup | seed | rounds run | exact: saved / lost | normalised: saved / lost | failing tests: saved / lost |
|---|---|---|---|---|---|---|
| 12 hard, all tests | DeepSeek alone | 1 | 32 | 1 / 1 | 3 / 2 | 3 / 2 |
| 12 hard, all tests | DeepSeek alone | 2 | 35 | 6 / 3 | 8 / 3 | 8 / 3 |
| 12 hard, all tests | DS + Qwen3.8 review | 1 | 27 | 3 / 1 | 3 / 1 | 3 / 1 |
| 12 hard, all tests | DS + Qwen3.8 review | 2 | 34 | 0 / 0 | 1 / 1 | 5 / 2 |
| 12 hard, half visible (A2) | DeepSeek alone | 1 | 31 | 0 / 0 | 0 / 0 | 0 / 0 |
| 12 hard, half visible (A2) | DeepSeek alone | 2 | 32 | 1 / 1 | 1 / 1 | 1 / 1 |
| 12 hard, half visible (A2) | DS + Qwen3.8 review | 1 | 26 | 1 / 0 | 1 / 0 | 1 / 0 |
| 12 hard, half visible (A2) | DS + Qwen3.8 review | 2 | 31 | 0 / 0 | 0 / 0 | 2 / 2 |
| 29 small (A1) | DeepSeek alone | 1 | 51 | 6 / 1 | 8 / 2 | 10 / 3 |
| 29 small (A1) | DeepSeek alone | 2 | 51 | 2 / 1 | 5 / 2 | 7 / 3 |
| 29 small (A1) | DeepSeek alone | 3 | 52 | 1 / 1 | 5 / 3 | 5 / 3 |
| 29 small (A1) | DS + Qwen3.8 review | 1 | 36 | 0 / 0 | 0 / 0 | 0 / 0 |
| 29 small (A1) | DS + Qwen3.8 review | 2 | 43 | 0 / 0 | 2 / 0 | 2 / 0 |
| 29 small (A1) | DS + Qwen3.8 review | 3 | 44 | 2 / 2 | 2 / 2 | 4 / 2 |
| all | both | all | 525 | 23 / 11 | 39 / 17 | 51 / 22 |

In plain words:
- **The rule would cut solves.** Exact comparison: 17 stops, 11 of them in task-runs that were solved later. It saves
  23 of 525 rounds (4%) and loses 11 solves. Looser comparisons stop more often and lose more (17 and 22 solves).
- Most stops come after round 2 (12 of 17 exact). The same output twice did not mean the model was stuck: in 11
  of 17 cases the next round or the one after it passed.
- Example: DeepSeek alone, seed 2, [kt_booking](tasks/36-joined-kt_booking.md). Round 3 copied round 2's code word for word, so the output was the
  same, and round 4 solved it. [sh_retry](tasks/27-small-sh_retry.md) (A1, all 3 DeepSeek-alone seeds) and [sh_net](tasks/41-joined-sh_net.md) were also solved after a
  repeat.
- Of the five task-runs that never improved (above), exact comparison stops only 2 (review s1 [sh_ops](tasks/35-joined-sh_ops.md), DeepSeek alone
  s2 [sh_files](tasks/40-joined-sh_files.md)), saving 3 rounds.
- Verdict: don't stop on the first repeat. The four-round cap alone is better here. Without a stop, ~4% more rounds
  run; with it, solves are lost on every task set (0-3 per seed).

Limits: rounds 1-2 (1-3 for A1 DeepSeek alone) are stored rounds, tested again with today's tests, so their output can
differ from what the model saw at the time. The keep-best guard (this study only) rolled 5 conversations back. After
a rollback the model saw the best round's output, but the replay compares with the round just before. One stored
pass of runs, no seeds 3-4 on the hard tasks.

## Test fitting

For each of the 16 newly solved task-runs we compared the solving code with the best earlier round (unified diff,
`rounds_study.py --diffs`). We looked for string or number literals that appear in the hidden tests but not in the
task text, and read the added conditions.

- No solve hard-codes a hidden test's input or expected output.
- The only literals the scan matched are common code: shell idioms (`$dir`, `%s\n`), IPv4 constants (256,
  4294967295), the `\001` field separator in a comment, and a variable name (`comps`).
- One borderline case: DeepSeek alone, seed 2, [sh_net](tasks/41-joined-sh_net.md) round 4 adds a special branch for the full address range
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
| DeepSeek alone | 1 | [py_patcher](tasks/31-joined-py_patcher.md) | 3 | 508 | 41 | 4 | 0.34 |
| DeepSeek alone | 1 | [sh_ops](tasks/35-joined-sh_ops.md) | 3 | 402 | 218 | 5 | 0.98 |
| DeepSeek alone | 2 | [kt_booking](tasks/36-joined-kt_booking.md) | 3 | 275 | 71 | 3 | 0.78 |
| DeepSeek alone | 2 | [sh_net](tasks/41-joined-sh_net.md) | 3 | 341 | 12 | 3 | 0.16 |
| DS + Qwen3.8 review | 2 | [py_table](tasks/39-joined-py_table.md) | 3 | 253 | 26 | 5 | 0.42 |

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
  - [py_build](tasks/37-joined-py_build.md): test `test_plan_errors` dropped.
  - [sh_log_report](tasks/34-joined-sh_log_report.md): the `newline_value` check loosened (a CR may stay).
  - [py_release](tasks/32-joined-py_release.md): the `~>1` case dropped.
  - [py_table](tasks/39-joined-py_table.md): the test that a header line ending in `\|` is rejected stays. The task text says "cells are the parts
    between unescaped `|` characters" and "`\|` inside a cell stands for a literal `|`", so such a line has no
    closing pipe.
- Baseline: N=2 is the second rescore of the stored runs (`results/joined-failures/rescored`). It matches the
  other docs: DeepSeek alone 10 of 24, review 12 of 24.
- Harness (burnish PR #13): `--replay-attempts 2` replays the stored rounds, `--keep-best` is the guard,
  `--logprobs-from 3` saves token probabilities for rounds 3–4, and a task-run stops when it is solved.

## Limits

- **Task text changed between round 2 and round 3** (see [joined-failures.md](joined-failures.md#task-text-changes-new-runs-only)):
  [sh_log_report](tasks/34-joined-sh_log_report.md) now shows `\n` and `\r\n` instead of real line breaks, and the six Python tasks end with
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
  task-run: [py_e_flatten](tasks/11-small-py_e_flatten.md), review seed 2. The stored run passed round 1 under the old 5 tests and stopped. On Nov 26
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
  [py_splitter](tasks/38-joined-py_splitter.md) 0.90, review s2 [py_patcher](tasks/31-joined-py_patcher.md) 0.93, DeepSeek alone s1 [py_table](tasks/39-joined-py_table.md) 0.90, DeepSeek alone s2 [kt_booking](tasks/36-joined-kt_booking.md) 0.89,
  held-out share). The run stops there because the visible half passes, so these count as not solved.

Limits:
- **Uneven halves for two bash tasks.** A bash loop's checks stay in one half, so [sh_files](tasks/40-joined-sh_files.md) splits 37/20 and [sh_net](tasks/41-joined-sh_net.md)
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
| DeepSeek alone | 1 | 7 | 1 ([sh_net](tasks/41-joined-sh_net.md)) | 3 ([py_patcher](tasks/31-joined-py_patcher.md), [py_release](tasks/32-joined-py_release.md), sh_net) |
| DeepSeek alone | 2 | 7 | 3 ([kt_cache_render](tasks/30-joined-kt_cache_render.md), [sh_files](tasks/40-joined-sh_files.md), [sh_net](tasks/41-joined-sh_net.md)) | 1 (sh_net) |
| DS + Qwen3.8 review | 1 | 5 | 3 ([py_release](tasks/32-joined-py_release.md), [sh_log_report](tasks/34-joined-sh_log_report.md), [py_splitter](tasks/38-joined-py_splitter.md)) | 4 (py_release, sh_log_report, py_splitter, [sh_files](tasks/40-joined-sh_files.md)) |
| DS + Qwen3.8 review | 2 | 7 | 4 ([py_patcher](tasks/31-joined-py_patcher.md), [py_release](tasks/32-joined-py_release.md), [py_scheduler](tasks/33-joined-py_scheduler.md), [sh_files](tasks/40-joined-sh_files.md)) | 0 (-) |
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
- **Scorer fix during the run.** The first try stopped on [py_table](tasks/39-joined-py_table.md) (em dashes split over byte tokens); fixed before
  the runs (commit 5d8de21), so all 16 runs used the same pointers.

## B1: the writer's least confident lines for the reviewer

Question: the reviewer reads a first draft before any test has run. Does it help to tell it which lines the writer
was least sure about?

How: the drafts are the stored round-1 replies of DeepSeek alone on the 12 harder tasks, seeds 1 and 2 (24 drafts).
DeepSeek scored each draft afterwards in the context it had when writing it (`stack/scripts/score_logprobs.py`,
`reviewer_study.py marks`). The marks are the 5 lines of the last code block with the lowest mean token
log-probability. Blank lines and lines holding only a comment are left out (unlike A3). Both arms start from the same
draft:
- Control: Qwen3.8 reviews the draft (task text and numbered code, as in the review setup), DeepSeek revises, then
  the hidden tests run.
- Marks: the same, with one sentence at the end of the reviewer's input: "The writer was least sure about these 5
  lines when writing the file. Check them first, then the rest: line 12: `...`; ...". The writer's revision prompt is
  the same in both arms; the writer does not see the marks.

No test output reaches any model. Each arm ran twice per draft; sample 2 uses seed + 100, so the reviewer
(temperature 0.2) does not repeat sample 1 word for word. Harness: burnish `--replay-draft` (the stored draft is the
first reply of a live attempt) and `--review-extra` (the marks sentence). Job `llm_coder-job-20261211-220346`, Dec 12
02:47 to 09:17 (after B2). DeepSeek was not restarted during B1. Results: `results/reviewer-marks/`.

Solved of the 6 tasks in each set and seed. The draft column is the stored round 1, as re-tested in the rounds study.

| set | seed | draft | control 1 | control 2 | marks 1 | marks 2 |
|---|---|---|---|---|---|---|
| joined | 1 | 0 | 1 | 0 | 1 | 0 |
| joined | 2 | 1 | 1 | 0 | 2 | 1 |
| joined2 | 1 | 2 | 1 | 2 | 2 | 4 |
| joined2 | 2 | 1 | 0 | 1 | 1 | 1 |
| all (24 drafts) | | 4 | 3 | 3 | 6 | 6 |

Pairs per draft (sign test on the discordant pairs):

| comparison | pairs | both | neither | only first | only second | sign test p |
|---|---|---|---|---|---|---|
| control vs marks, sample 1 | 24 | 3 | 18 | 0 | 3 | 0.25 |
| control vs marks, sample 2 | 24 | 3 | 18 | 0 | 3 | 0.25 |
| control 1 vs control 2 (noise) | 24 | 1 | 19 | 2 | 2 | 1.00 |
| marks 1 vs marks 2 (noise) | 24 | 4 | 16 | 2 | 2 | 1.00 |

Per draft, solves summed over both samples: marks ahead on 6 drafts, control ahead on 0, tied on 18 (sign test
p = 0.03). Where the solves come from:

| arm | solved drafts still solved after the review (4 drafts × 2 samples) | unsolved drafts solved (20 × 2) |
|---|---|---|
| control | 3 of 8 | 3 of 40 |
| marks | 7 of 8 | 5 of 40 |

How often the reviewer used the marks (the same 5 lines per draft are counted in both arms; a review "names" a line
when a defect line starts with it, a range covers it, or the text says "line N"):

| arm | sample | reviews | verdict OK | reviews naming a marked line | marked lines named | revisions changing a marked line | marked lines changed (of 120) |
|---|---|---|---|---|---|---|---|
| control | 1 | 24 | 0 | 2 | 2 | 18 | 40 |
| control | 2 | 24 | 0 | 2 | 2 | 20 | 40 |
| marks | 1 | 24 | 0 | 14 | 17 | 22 | 46 |
| marks | 2 | 24 | 0 | 12 | 21 | 21 | 47 |

Minutes (review + revision; the drafts' own time not counted): control 102 and 94, marks 97 and 92. The reviewer's
share is 3-6 minutes per arm and sample.

In plain words:
- With the marks the review step ends with 6 of 24 solved in both samples, without them 3 of 24 in both. The draft
  alone had 4.
- The difference goes one way only: 6 drafts do better with the marks, none do better without. The noise between two
  samples of the same arm is 2 against 2. So this is more than noise, but it rests on 6 drafts.
- Most of it is not new solves. The review step often breaks a draft that already passed: without marks 3 of 8 stay
  solved, with marks 7 of 8. New solves are 5 against 3 of 40, which is noise.
- The reviewer does use the marks: about half of its reviews name a marked line (14 and 12 of 24), against 2 of 24
  without them. Revisions change the marked lines about as often in both arms, because DeepSeek rewrites large parts
  of the file either way (about 80 changed lines per revision).
- Why marks protect solved drafts is not clear from this data. Reviews with marks are not shorter (4.2 defect lines
  against 3.6).
- The review step itself barely helps a round-1 draft on these tasks: control ends below the draft (3 against 4).
  The review setup's lead on the small tasks (A1) does not show here.

Limits:
- **24 drafts, 6 discordant ones.** p = 0.03 comes from 6 against 0; one or two drafts the other way would make it
  noise. One task set (the harder 12 tasks), one writer, one reviewer.
- **The marks come from a second scoring call.** On this server the scored log-probabilities are not exactly
  repeatable: a trial scoring of joined seed 1 before the job picked the same 5 lines for 3 of 6 drafts and 4 of
  the 5 for the other 3. All runs used the marks in `results/reviewer-marks/marks-*.json`.
- **"Names a marked line" is a text match.** A range like "lines 285-290" counts for a mark on 287.
- Server load: samples with more than one request or a queue: 3 of 49 in one run (control, joined2 seed 2, sample
  1), none in the others. No request was rejected. Tools: Python 3.15.2, kotlinc 2.4.255-SNAPSHOT (JRE 21.0.10).

## B2: the reviewer joins only after a failed round

Question: DeepSeek works alone for rounds 1 and 2. Where tests still fail, Qwen3.8 joins for rounds 3 and 4. Do we
get the solved count of the review setup at the cost of solo?

What the reviewer sees in the normal review setup (the stored "DS + Qwen3.8 review" runs): in every round, before
the tests, it gets the task text and the writer's file with line numbers. It never sees test output, also not from
round 2 on. In B2 the reviewer sees the task text, the failed file and the failing test output. So B2 differs from
the review setup in two ways: when the reviewer comes in (after tests, not before) and what it reads (also the
test output).

How: rounds 1-2 of DeepSeek alone are replayed from the stored runs (re-tested with today's tests). Then up to two
live rounds. In a live round, Qwen3.8 first reviews the last failed file with its test output (burnish
`--review-when test-fail`). DeepSeek then gets the usual test output plus the reviewer's comments and writes the next
file. Tests run after each round; a task-run stops when all pass. Task sets: the 12 harder tasks (seeds 1-2) and the
29 small tasks (seeds 1-3). The live part ran twice; sample 2 uses seed + 100. Job
`llm_coder-job-20261211-190446` (Dec 11 19:04), resumed as `llm_coder-job-20261211-220346` after a DeepSeek crash;
done Dec 12 02:25. Results: `results/review-on-failure/`.

Compared with the stored four-round runs: DeepSeek alone (harder: `results/rounds-study`, small: A1) and DS +
Qwen3.8 review (the same files). No new runs for those.

Solved (mean over seeds) and minutes. Minutes cover the whole pipeline: rounds 1-2 (their stored times), review and
rounds 3-4. "Reviewed" counts the task-runs that needed the reviewer at all.

| tasks | setup | solved N=2 | N=3 | N=4 | quality N=4 | reviewed | reviewer min | min per solved N=4 |
|---|---|---|---|---|---|---|---|---|
| 12 harder | DeepSeek alone (stored) | 5.0 | 7.5 | 9.5 | 0.985 | — | — | 33.9 |
| 12 harder | DS + Qwen3.8 review (stored) | 6.0 | 9.0 | 9.5 | 0.983 | 24 of 24 | — | 57.6 |
| 12 harder | review on failure, sample 1 | 5.0 | 7.0 | 9.5 | 0.964 | 14 of 24 | 4.7 | 30.0 |
| 12 harder | review on failure, sample 2 | 5.0 | 6.5 | 8.0 | 0.960 | 14 of 24 | 4.1 | 37.0 |
| 29 small | DeepSeek alone (stored) | 22.3 | 25.7 | 27.0 | 0.982 | — | — | 10.8 |
| 29 small | DS + Qwen3.8 review (stored) | 27.3 | 28.0 | 28.3 | 0.997 | 87 of 87 | — | 10.4 |
| 29 small | review on failure, sample 1 | 22.3 | 25.7 | 27.0 | 0.989 | 20 of 87 | 2.7 | 9.6 |
| 29 small | review on failure, sample 2 | 22.3 | 25.0 | 26.0 | 0.974 | 20 of 87 | 2.6 | 9.8 |

Per seed (solved at N=3 / N=4):

| tasks | seed | solo (stored) | review (stored) | on failure, sample 1 | on failure, sample 2 |
|---|---|---|---|---|---|
| 12 harder | 1 | 9 / 11 | 11 / 11 | 7 / 9 | 6 / 8 |
| 12 harder | 2 | 6 / 8 | 7 / 8 | 7 / 10 | 7 / 8 |
| 29 small | 1 | 25 / 26 | 29 / 29 | 25 / 27 | 24 / 25 |
| 29 small | 2 | 26 / 27 | 27 / 28 | 25 / 27 | 24 / 26 |
| 29 small | 3 | 26 / 28 | 28 / 28 | 27 / 27 | 27 / 27 |

Paired gain of review on failure (both samples) over each stored setup, as in A1 (sum over tasks of the difference
in solve rate; 95% bootstrap interval over tasks; * = excludes 0):

| tasks | N | solved: on failure − solo | solved: on failure − review | quality: on failure − solo | quality: on failure − review |
|---|---|---|---|---|---|
| 12 harder | 3 | −0.8 [−2.5, +0.8] | −2.2 [−4.0, −0.2] * | −0.3 [−0.7, +0.0] | −0.3 [−0.7, +0.1] |
| 12 harder | 4 | −0.8 [−2.5, +1.0] | −0.8 [−2.8, +1.2] | −0.3 [−0.7, +0.0] | −0.3 [−0.7, +0.0] |
| 29 small | 3 | −0.3 [−1.5, +0.8] | −2.7 [−5.0, −0.5] * | −0.2 [−0.5, +0.1] | −1.0 [−1.9, −0.3] * |
| 29 small | 4 | −0.5 [−2.2, +1.0] | −1.8 [−4.0, +0.2] | −0.0 [−0.5, +0.5] | −0.4 [−0.9, −0.1] * |

The same task-runs, with the same rounds 1-2, solved in rounds 3-4 (pairs; sign test on the discordant pairs). The
stored solo rounds 3-4 are the solo arm:

| tasks | comparison | task-runs | both | neither | only first | only second | sign test p |
|---|---|---|---|---|---|---|---|
| harder | on failure 1 vs solo | 14 | 6 | 2 | 3 | 3 | 1.00 |
| harder | on failure 2 vs solo | 14 | 4 | 3 | 2 | 5 | 0.45 |
| harder | on failure 1 vs on failure 2 (noise) | 14 | 5 | 4 | 4 | 1 | 0.38 |
| small | on failure 1 vs solo | 20 | 12 | 4 | 2 | 2 | 1.00 |
| small | on failure 2 vs solo | 20 | 9 | 4 | 2 | 5 | 0.45 |
| small | on failure 1 vs on failure 2 (noise) | 20 | 10 | 5 | 4 | 1 | 0.38 |

In plain words:
- The cost is that of solo. The reviewer was needed in 14 of 24 harder task-runs and 20 of 87 small ones. Its own
  time is small: 4-5 minutes per sample on the harder tasks, under 3 on the small. Minutes per solved task: 30 and
  37 against 34 for solo and 58 for the review setup on the harder tasks; 9.6 and 9.8 against 10.8 and 10.4 on the
  small ones.
- The solved count is that of solo, not more. Of the task-runs that failed round 2, review on failure solved 23 and
  17 of 34 in rounds 3-4 (sample 1, sample 2), solo solved 23 of the same 34.
- On the small tasks it does not reach the review setup. Review alone is ahead from round 2 on (27.3 against 22.3),
  because it catches defects before the first tests run. Rounds 3-4 with a reviewer do not make up that gap:
  −1.8 [−4.0, +0.2] at N=4, and the quality gap excludes 0.
- On the harder tasks all three end at 9.5 of 12 in the better sample. Differences are noise.
- The two samples differ by 1.5 tasks per seed on the harder tasks (9.5 against 8.0). Sample 1 vs sample 2 on the
  same task-runs: 4 against 1. That is the noise level of one sample.

Test fitting: for all 40 task-runs solved in round 3 or 4 we wrote the diff against the best earlier round
(`table.py --diffs DIR`), scanned the added lines for string and number literals that occur in the hidden tests but
not in the task text, and read every added comparison and `case` branch. No change writes
a test input or an expected output into the code. The literals the scan found are common code: 256 (IPv4), `%s\n`
(shell printf). The `1024` branch in [sh_files](tasks/40-joined-sh_files.md), seed 2, is the rule from the task text ("If that integer is 1024 and U
is not T, print the next unit").

Limits:
- **Two samples, noise of 1-3 tasks.** A difference of one or two tasks is noise.
- **Keep-best guard differs.** The stored harder-task runs (solo and review) used `--keep-best`; B2 did not. The
  stored small-task runs (A1) did not either. On the small tasks the comparison is clean on this point.
- **Stored arms ran on other days.** The solo and review rounds 3-4 ran Dec 10; B2 ran Dec 11-12. Same server build
  (KT FP8), different load.
- **DeepSeek restarted once.** It crashed on Dec 11 21:54 (CUDA out of memory on GPU 0, with another process holding
  1.4 GB there) during harder joined seed 2, sample 1. The run resumed at 22:03 with 5 of 6 tasks done.
- **Server load.** DeepSeek's load was sampled every 30 s. Samples with more than one request or a queue: 12 of 45
  (joined s2 sample 1), 16 of 54 (joined2 s1 sample 1), 54 of 138 (joined s1 sample 2), 7 of 43 (joined2 s1 sample 2),
  25 of 113 (small s2 sample 1); none in the other runs. These raise minutes, not solves.
- Tools: Python 3.15.2, kotlinc 2.4.255-SNAPSHOT (JRE 21.0.10), as in the earlier runs. No request was rejected.

## B3: the marks in the full review setup, 4 rounds

Question: B1 found that the writer's 5 least confident lines, named to the reviewer, helped one review of a round-1
draft. Does that gain hold in the full DS + Qwen3.8 review setup over 4 rounds?

How: both arms run the review setup fresh: in every round DeepSeek writes the file, Qwen3.8 reviews it (task text
and numbered code, no test output), DeepSeek revises, then the hidden tests run; up to 4 rounds, no keep-best guard.
In the marks arm the reviewer's input ends with the B1 sentence, built from the token log-probabilities of that
round's own writer call (burnish `--review-marks 5`; same measure as B1: lowest mean log-probability over the last
code block, blank and comment-only lines left out). The writer never sees the marks. Both arms request the
log-probabilities, so the control's would-be marks are known too, and both test each draft before its revision
(`--test-draft`, not shown to any model) to count drafts the review broke. The marks were found for all 60 drafts of
the marks arm.

Task set: the 12 harder tasks, seeds 1-2, one sample per arm (cut A: the full design with the 29 small tasks and two
samples would have taken about 100 hours). Job `llm_coder-job-20261212-102009`, Dec 12 10:20 to Dec 13 09:18. Results:
`results/review-marks-full/`.

Solved of the 6 tasks per set and seed, by round 2 / by round 4, and minutes over all rounds:

| set | seed | control | marks | minutes control | minutes marks |
|---|---|---|---|---|---|
| joined | 1 | 2 / 5 | 4 / 4 | 187 | 139 |
| joined | 2 | 2 / 5 | 3 / 4 | 249 | 245 |
| joined2 | 1 | 2 / 3 | 4 / 6 | 154 | 95 |
| joined2 | 2 | 3 / 6 | 3 / 6 | 129 | 169 |

All 24 task-runs:

| arm | solved N=1 | solved N=2 | solved N=4 | quality N=4 | reviews | minutes | min per solved N=4 |
|---|---|---|---|---|---|---|---|
| control | 5 | 9 | 19 | 0.977 | 63 | 718 | 37.8 |
| marks | 5 | 14 | 20 | 0.987 | 60 | 648 | 32.4 |

For scale, the stored review setup on the same tasks (with keep-best) had 6.0 at N=2 and 9.5 at N=4 per seed; here
control has 4.5 and 9.5, marks 7.0 and 10.0.

Paired gain of the marks, as in A1 (sum over tasks of marks − control in solve rate over seeds; 95% bootstrap
interval over tasks; * = excludes 0):

| N | solved | quality |
|---|---|---|
| 2 | +2.5 [+0.0, +5.0] | +0.2 [−0.5, +0.8] |
| 4 | +0.5 [−1.5, +2.5] | +0.1 [−0.2, +0.5] |

The same task-run (task and seed) in both arms (sign test on the discordant pairs):

| N | pairs | both | neither | only control | only marks | sign test p |
|---|---|---|---|---|---|---|
| 2 | 24 | 7 | 8 | 2 | 7 | 0.18 |
| 4 | 24 | 17 | 2 | 2 | 3 | 1.00 |

What the reviews did over all rounds. The draft is tested before the revision; no review answered OK on a passing
draft:

| arm | reviews | OK on a failing draft | passing draft revised | of these broken | failing draft revised | of these fixed |
|---|---|---|---|---|---|---|
| control | 63 | 2 | 16 | 1 | 45 | 4 |
| marks | 60 | 0 | 19 | 2 | 41 | 3 |

Use of the marked lines (control: the 5 lines the same writer call would have marked; "names" as in B1):

| arm | reviews with a defect | naming a marked line | marked lines named | revisions changing a marked line |
|---|---|---|---|---|
| control | 61 | 15 | 20 | 32 |
| marks | 60 | 30 | 53 | 38 |

In plain words:
- After 4 rounds the marks change nothing: 20 against 19 of 24 solved. That is noise.
- They may speed things up: by round 2, 14 against 9 solved; 7 task-runs were solved by round 2 only with the
  marks, 2 only without. The interval only just touches 0 (+2.5 [+0.0, +5.0]) and the sign test gives p = 0.18, so
  this is a hint, not a result. It rests on one sample per arm, and the noise between two samples of one setup was
  4 against 1 task-runs in B2.
- Minutes per solved task are lower with the marks (32 against 38), probably because earlier solves end task-runs
  sooner. Both joined seed 2 runs, the two longest, had other load on DeepSeek (see limits), so this is soft.
- B1's mechanism does not show up here. In B1 the review broke 5 of 8 solved drafts without marks and 1 of 8 with
  them. In the full setup the review almost never breaks a passing draft in either arm: 1 of 16 without, 2 of 19
  with. Over 4 rounds the reviews rarely fix a failing draft directly (4 of 45, 3 of 41). The tests and the next
  round do most of the work.
- The reviewer does use the marks: half its reviews name a marked line, against a quarter without them. The control
  share is higher than in B1 (2 of 24), perhaps because over several rounds the defects left are more often on the
  least confident lines.
- Test fitting: none. For all 16 task-runs solved in round 3 or 4 we wrote the diff against the best earlier round,
  scanned the added lines for literals that occur in the hidden tests but not in the task text, and read the added
  comparisons and `case` branches. The literals found are common code: 16 and 24 (IPv4 byte shifts), powers of 1024
  (the task's units) and 13/17/53/63/64 in comments about integer size ([sh_files](tasks/40-joined-sh_files.md)), 10 and 12 (`substr` positions in
  a timestamp, [sh_ops](tasks/35-joined-sh_ops.md)), 100000 (a digit-count estimate, [py_splitter](tasks/38-joined-py_splitter.md)). One [py_table](tasks/39-joined-py_table.md) revision added
  `print(wrap("ab 日本語", 4))`, a test input, to its demo `__main__` block. It only prints and is never reached by
  the tests.

Limits:
- **One sample per arm, 24 task-runs.** A difference of one or two tasks is noise. There is no control-vs-control
  noise measure for B3 itself; the noise numbers come from B1 and B2.
- **Only the harder tasks.** The small tasks were cut for time. On them the review setup already solves about 27 of
  29 at N=2 (A1), so there is little room left.
- **Keep-best differs from the stored review runs.** Those used `--keep-best`; B3 did not, in either arm. The
  comparison is between the two fresh arms.
- **Server load.** DeepSeek's load was sampled every 30 s. Samples with more than one request or a queue: 12 of 374
  (control joined s1), 110 of 497 (control joined s2), 195 of 490 (marks joined s2), 16 of 339 (marks joined2 s2),
  none in the others. These raise minutes, not solves. DeepSeek did not restart; no request was rejected.
- Tools: Python 3.15.2, kotlinc 2.4.255-SNAPSHOT (JRE 21.0.10), as in the earlier runs.

## C1-C5: loop experiments (done, Dec 13-15)

C1 fresh start, C3 regressed tests named in the feedback, C4 six rounds (with and without review), C5 the best
scenario as one setup, C2 a probe run as feedback. Jobs `llm_coder-job-20261213-115241` (C1, C3: 35 runs) and
`-115243` (C4, C5, C2 after the seeds 3-4 job `-114236`). All three share DeepSeek, so every run is under load.
A DeepSeek OOM on Dec 14 stopped the first and the seeds 3-4 job; they resumed as `-20261214-130128` and `-130131`.

Harder tasks, seeds 1-2, all arms done (Dec 14, 09:59). Solved of 12 by round 4, seed 1 / seed 2:

| arm | sample 1 | sample 2 |
|---|---|---|
| control | 11 / 8 (stored) | 11 / 9 |
| fresh start | 8 / 9 | 9 / 9 |
| regressed names | 10 / 9 | 9 / 7 |

Of the 14 task-runs that failed round 2, against control sample 2 (only arm / only control, sign test): fresh
start 2/5 (p = 0.45) and 2/4 (p = 0.69); regressed names 1/2 (p = 1.00) and 2/6 (p = 0.29). Noise, control sample
1 against sample 2: 1/2 (p = 1.00). No arm is beyond noise on the harder tasks (rule 10). Table:
`python3 results/fresh-start/table.py`.

Small tasks, seed 1, all arms done (Dec 14, 16:03). Solved of 29 by round 4, sample 1 / sample 2: control 26 / 26
(sample 1 stored), fresh start 26 / 26, regressed names 29 / 27. Of the 8 task-runs that failed round 2, against
control sample 2: fresh start 2/2 (p = 1.00) and 1/1 (p = 1.00); regressed names 3/0 (p = 0.25) and 1/0 (p = 1.00).
The regressed-names gain is not from C3: no small run had a regression to name (0 blocks after rounds 2 and 3), so
those prompts were the control's.

Small tasks, seeds 1-2, all arms done (Dec 15, 00:14; seed 3 cut, see below). Solved of 29 by round 4, seed 1 / seed 2:

| arm | sample 1 | sample 2 |
|---|---|---|
| control | 26 / 27 (stored) | 26 / 27 |
| fresh start | 26 / 28 | 26 / 27 |
| regressed names | 29 / 27 | 27 / 28 |

Of the 14 task-runs that failed round 2, against control sample 2 (only arm / only control): fresh start 4/3 and 1/1
(p = 1.00); regressed names 4/1 (p = 0.38) and 2/0 (p = 0.50). Noise, control sample 1 against sample 2: 3/3. C3 sent
a block in 5 of 37 fed rounds; a named test passed again 3 of 4 times after round 2, the control got the same
tests back 4 of 4 times without a block.

C1 and C3 result: no gain beyond noise on either task set (rule 10). A fresh start does not beat continuing the
conversation, and naming regressed tests does not bring them back more often than the next round does by itself.

Cut on Dec 14, 21:31: C1 small seed 3. Seeds 1-2 against control sample 2 are 4/3 and 1/1; even 6/0 on seed 3
gives p = 0.09 and 0.07, so the result cannot change (rule 10). C3 small seed 3 and its control were cut at 21:46:
C3 sent 3 blocks in 22 small task-runs, and a named test passed again no more often than without a block (after
round 2: small 1 of 2 against the control's 2 of 2; harder 3 of 4 and 2 of 4 against 2 of 4). C2 now runs before C4
and C5. C5 small tasks cut at 22:45: the control solves 26-28 of 29, so C5 can gain at most 6 task-runs over 3
seeds, and the gate's effect there is known (ff-study); the harder tasks decide C5. C5 cut completely at 23:40: on the harder
tasks the gate acts only on crash or syntax failures (2 of 60 classified), so C5 can differ from control by about
one task, below the noise. C4 with review cut at 22:50: review shows no gain (B1-B3,
seeds 3-4) and is not the default, so its rounds 5-6 cannot change a decision; C4 without review stays, now on seeds 1-4 (seeds 3-4 added at
23:28: 9 task-runs unsolved at round 4 go live instead of 5). C2 sample 2 is conditional (23:35): sample 1 runs first, and
sample 2 runs only if sample 1 shows a gain of 3+ task-runs, since it can only confirm an effect.

C2 sample 1 done (Dec 15, 07:16). Solved of 12 by the last file (what one would ship without tests), seed 1 / seed 2:
round-1 draft alone 2 / 2; probe inputs 5 / 1; real test output (stored control, round 4) 11 / 8. Probes gained 3
task-runs and lost 1 ([py_build](tasks/37-joined-py_build.md) passed in round 1 and failed after a probe round): 3/1, p = 0.63. Four files near
passing were broken by probe rounds (hidden-test share 0.93 to 0.00, 0.85 to 0.00, 1.00 to 0.00, 0.86 to 0.52), and
nothing catches that without tests. Sample 2 was cut (net gain +2, below the 3+ trigger). C2 result: probe output
is no substitute for test output (6 against 19 of 24), and an unguarded probe loop can make a passing file fail.
C2 counts the last file of each task: `final_pass` in the burnish summary (added Dec 25). The stored `pass@5`
also counts a solve that a later probe round lost: joined2 4 and 1 against 3 and 0 by the last file.
Table: `python3 results/probe-feedback/table.py`. Jobs:
`llm_coder-job-20261214-213116` (C3, control), `-213118` (C2, C4, C5). Notes: `results/fresh-start/queue-notes.md`.

Seeds 3-4 (`results/rounds-seeds34`, done Dec 14, 22:05), solved of 6 at N=1-4, one sample each:
DeepSeek alone seed 3: 2, 3, 4, 5 (joined) and 2, 2, 5, 5 (joined2); seed 4: 1, 4, 4, 4 and 2, 3, 5, 6. With
Qwen3.8 review seed 3: 1, 2, 3, 4 (joined) and 1, 3, 6, 6 (joined2); seed 4: 1, 3, 5, 6 and 2, 4, 5, 5. Summed over
the 24 task-runs at N=2 / N=4: alone 12 / 20, with review 12 / 21. Review is within noise here too (rule 10).

C4 (six rounds, DeepSeek alone, seeds 1-2 done Dec 15, 08:34; seeds 3-4 cut). Rounds 1-4 replayed from the stored
runs, 5-6 live. Solved of 12 by round N, N = 1-6, and minutes per solved task at N = 4 / N = 6:

| seed | N=1 | N=2 | N=3 | N=4 | N=5 | N=6 | quality N=4 / N=6 | min/solved N=4 / N=6 |
|---|---|---|---|---|---|---|---|---|
| 1 | 2 | 5 | 9 | 11 | 11 | 11 | 0.997 / 0.997 | 32.3 / 34.4 |
| 2 | 2 | 5 | 6 | 8 | 9 | 9 | 0.972 / 0.990 | 36.0 / 37.6 |
| mean | 2.0 | 5.0 | 7.5 | 9.5 | 10.0 | 10.0 | 0.985 / 0.993 | 33.9 / 35.9 |

Rounds 5-6 solved 1 of the 5 task-runs unsolved at round 4 ([py_table](tasks/39-joined-py_table.md) seed 2, round 5); [py_release](tasks/32-joined-py_release.md), [sh_ops](tasks/35-joined-sh_ops.md),
[py_splitter](tasks/38-joined-py_splitter.md) and [sh_files](tasks/40-joined-sh_files.md) stayed at 0.90-0.96 of the hidden tests. Decision rule: 0-2 of 9 solved
means 4 rounds are enough, 6+ argues for 6. Seeds 3-4 were cut at 08:36: they add only 4 task-runs unsolved at round
4 ([py_patcher](tasks/31-joined-py_patcher.md), py_table, [py_scheduler](tasks/33-joined-py_scheduler.md), [sh_log_report](tasks/34-joined-sh_log_report.md)), so the total stays at most 5 of 9, below 6. C4 result: keep 4
rounds. Rounds 5-6 add one solve in 5 task-runs (noise, rule 10) and raise minutes per solved task by about 6%.
Table: `python3 results/six-rounds/table.py`. Job `llm_coder-job-20261215-012101`.

## D1-D3: prompt repetition

The prompt sent twice: [prompt-repeat.md](prompt-repeat.md). No gain: round 1 on the harder tasks repeat 8 of 24 against controls 5 and 5; on short prompts 14 against 16 of 25.

## Reproduce

```
stack/scripts/rounds-study.sh                     # the runs (uses DeepSeek on :8080 and Qwen3.8 on :8086)
python3 stack/scripts/rounds_study.py              # all tables above, from results/rounds-study
python3 stack/scripts/rounds_study.py --diffs DIR  # plus the diffs for the test-fitting check
python3 stack/scripts/logprob_study.py             # token confidence
stack/scripts/rounds-next.sh small visible pointer  # A1, A2, A3 (results/rounds-small, rounds-visible, pointer-study)
python3 results/no-progress/replay.py --list       # no-progress stop replay, all stored 4-round runs
python3 results/rounds-small/table.py              # A1 table; the same for rounds-visible (A2) and pointer-study (A3)
stack/scripts/rounds-next.sh onfail marks           # B2, then B1 (scores the marks first; needs burnish --replay-draft)
python3 results/review-on-failure/table.py --diffs DIR  # B2 tables, plus the diffs for the test-fitting check
python3 results/reviewer-marks/table.py            # B1 tables
FULL_SAMPLES=1 FULL_SETS="joined joined2" stack/scripts/rounds-next.sh full  # B3 (burnish --review-marks, --test-draft)
python3 results/review-marks-full/table.py --diffs DIR  # B3 tables, plus the diffs for the test-fitting check
EVAL=... STORED=... stack/scripts/rounds-next.sh loop  # C1, C3 (burnish --fresh-start, --regressed-tests)
EVAL=... STORED=... stack/scripts/rounds-next.sh six whole probe sixrev  # C4, C5, C2
python3 results/fresh-start/table.py               # C1, C3 tables; the same for six-rounds, whole-scenario, probe-feedback
```

Result files: `results/rounds-study/*-rounds-*.json` (one per setup, task set and seed), `*-logprobs.jsonl` (token
probabilities of rounds 3–4) and `server-load.tsv` (DeepSeek load every 30 s).
