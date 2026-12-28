# Why the joined tasks fail

Analysis of stored results only (2026-12-09). Rows: `results/joined-failures/failures.csv`.
A row is one failed task-run: a task not solved in either of the two attempts of one run.

Second pass (same day): after an outside review the CSV was corrected, four hidden tests were checked against the
task text, the stored runs were rescored again, and `stack/scripts/verify_failures.py` now re-checks every row (see
[Checking the rows](#checking-the-rows)). The tables below are counted from the corrected CSV with
`python3 stack/scripts/verify_failures.py --tables`. Every changed row is listed in
[Changed rows](#changed-rows); the CSV before this pass is `git show 148c64c:results/joined-failures/failures.csv`.

Later rounds ([rounds-study.md](rounds-study.md)): of the 29 rows continued to 4 rounds (solo, review), 19 pass:
3 via the rescore, 16 new (edge case 8 of 13, logic 6 of 9, format 2 of 2). The other 31 rows were not continued.

## How the rows were made

- For each row I read the task text, the final code (the last fenced block, as the harness extracts it) and the
  failing hidden-test output. I re-ran the hidden tests on the code of attempt 1 and the final attempt. The stored
  output keeps only its last 3000 characters, so the stored test lists are incomplete when many tests fail.
- One class per row: the class of the failure that blocks the most tests, or that remains if the others were fixed.
  Other failures of the same row are in the column `other_failures`.
- Class 1 against class 2: class 1 when the code has no handling for a sentence of the task; class 2 when the code
  handles it but is wrong on a boundary or an unusual input.
- "First draft" is attempt 1. In the review setups, burnish stores attempt 1 only after the review fix, so the
  draft from before the review is not available. Attempt 2 sees the failing hidden-test output of attempt 1.
- `hidden_failed`, `final_failing_tests` and the classes are for the tests the rows were classified with (commit
  `9fc6577^`). `rescore_failed` and `solved_after_rescore` are for the current tests (after both rescores).
- `evidence_task_quote` is a word-for-word quote of the task text the model saw (fragments joined by ` ... `);
  `evidence_note` is my comment. `minimal_fix` names a diff in `results/joined-failures/minimal-fixes/` that
  repairs only the named defect, and `minimal_fix_failed` is the number of tests that still fail with it.

## Inventory

All 20 expected runs exist (5 setups, 2 seeds, 2 task sets of 6 tasks). No run is missing. Per-run pass@2
matched the table in ff-study.md ("Seed 2 on the 12 joined tasks") for all 20 runs. The per-task solve rates in
config-study.md ([sh_log_report](tasks/34-joined-sh_log_report.md) 0 of 10, [sh_ops](tasks/35-joined-sh_ops.md) 1 of 10, [sh_files](tasks/40-joined-sh_files.md) 2 of 10) matched too. Both files were checked
before the rescore below; they now show the rescored numbers.

Burnish files are in `~/burnish/eval/coding/results/`; pair files are in `llm/results/pair-eval-joined*/`.

| setup | seed | set | file | tasks | failed |
|---|---|---|---|---|---|
| DeepSeek alone | 1 | joined | `20261126-102206-deepseek-v4.1-flash-joined-s1.json` | 6 | 5: [py_patcher](tasks/31-joined-py_patcher.md), [py_release](tasks/32-joined-py_release.md), [py_scheduler](tasks/33-joined-py_scheduler.md), [sh_log_report](tasks/34-joined-sh_log_report.md), [sh_ops](tasks/35-joined-sh_ops.md) |
| DeepSeek alone | 1 | joined2 | `20261126-201830-deepseek-v4.1-flash-joined2-s1.json` | 6 | 3: [py_table](tasks/39-joined-py_table.md), [sh_files](tasks/40-joined-sh_files.md), [sh_net](tasks/41-joined-sh_net.md) |
| DeepSeek alone | 2 | joined | `20261128-214748-deepseek-v4.1-flash-joined-s2.json` | 6 | 3: [kt_cache_render](tasks/30-joined-kt_cache_render.md), [sh_log_report](tasks/34-joined-sh_log_report.md), [sh_ops](tasks/35-joined-sh_ops.md) |
| DeepSeek alone | 2 | joined2 | `20261129-083408-deepseek-v4.1-flash-joined2-s2.json` | 6 | 5: [kt_booking](tasks/36-joined-kt_booking.md), [py_splitter](tasks/38-joined-py_splitter.md), [py_table](tasks/39-joined-py_table.md), [sh_files](tasks/40-joined-sh_files.md), [sh_net](tasks/41-joined-sh_net.md) |
| DS + Qwen3.8 review | 1 | joined | `20261126-145845-deepseek-v4.1-flash-review-qwen3.8-27b-joined-s1.json` | 6 | 3: [py_release](tasks/32-joined-py_release.md), [sh_log_report](tasks/34-joined-sh_log_report.md), [sh_ops](tasks/35-joined-sh_ops.md) |
| DS + Qwen3.8 review | 1 | joined2 | `20261126-235607-deepseek-v4.1-flash-review-qwen3.8-27b-joined2-s1.json` | 6 | 2: [py_splitter](tasks/38-joined-py_splitter.md), [sh_files](tasks/40-joined-sh_files.md) |
| DS + Qwen3.8 review | 2 | joined | `20261130-163738-deepseek-v4.1-flash-review-qwen3.8-27b-joined-s2.json` | 6 | 5: [py_patcher](tasks/31-joined-py_patcher.md), [py_release](tasks/32-joined-py_release.md), [py_scheduler](tasks/33-joined-py_scheduler.md), [sh_log_report](tasks/34-joined-sh_log_report.md), [sh_ops](tasks/35-joined-sh_ops.md) |
| DS + Qwen3.8 review | 2 | joined2 | `20261130-225420-deepseek-v4.1-flash-review-qwen3.8-27b-joined2-s2.json` | 6 | 3: [py_build](tasks/37-joined-py_build.md), [py_table](tasks/39-joined-py_table.md), [sh_files](tasks/40-joined-sh_files.md) |
| DS + Qwen3.8 review + compile gate | 1 | joined | `20261129-174359-deepseek-v4.1-flash-review-qwen3.8-27b-ff-compile-joined-s1.json` | 6 | 2: [py_patcher](tasks/31-joined-py_patcher.md), [sh_log_report](tasks/34-joined-sh_log_report.md) |
| DS + Qwen3.8 review + compile gate | 1 | joined2 | `20261130-010056-deepseek-v4.1-flash-review-qwen3.8-27b-ff-compile-joined2-s1.json` | 6 | 3: [py_build](tasks/37-joined-py_build.md), [py_table](tasks/39-joined-py_table.md), [sh_files](tasks/40-joined-sh_files.md) |
| DS + Qwen3.8 review + compile gate | 2 | joined | `20261130-130819-deepseek-v4.1-flash-review-qwen3.8-27b-ff-compile-joined-s2.json` | 6 | 3: [py_patcher](tasks/31-joined-py_patcher.md), [sh_log_report](tasks/34-joined-sh_log_report.md), [sh_ops](tasks/35-joined-sh_ops.md) |
| DS + Qwen3.8 review + compile gate | 2 | joined2 | `20261130-192438-deepseek-v4.1-flash-review-qwen3.8-27b-ff-compile-joined2-s2.json` | 6 | 2: [kt_booking](tasks/36-joined-kt_booking.md), [sh_files](tasks/40-joined-sh_files.md) |
| DS + DeepSeek review | 1 | joined | `20261127-025342-deepseek-v4.1-flash-review-deepseek-v4.1-flash-joined-s1.json` | 6 | 4: [py_patcher](tasks/31-joined-py_patcher.md), [py_release](tasks/32-joined-py_release.md), [sh_log_report](tasks/34-joined-sh_log_report.md), [sh_ops](tasks/35-joined-sh_ops.md) |
| DS + DeepSeek review | 1 | joined2 | `20261127-013615-deepseek-v4.1-flash-review-deepseek-v4.1-flash-joined2-s1.json` | 6 | 3: [kt_booking](tasks/36-joined-kt_booking.md), [py_build](tasks/37-joined-py_build.md), [py_splitter](tasks/38-joined-py_splitter.md) |
| DS + DeepSeek review | 2 | joined | `20261129-030747-deepseek-v4.1-flash-review-deepseek-v4.1-flash-joined-s2.json` | 6 | 2: [sh_log_report](tasks/34-joined-sh_log_report.md), [sh_ops](tasks/35-joined-sh_ops.md) |
| DS + DeepSeek review | 2 | joined2 | `20261129-120403-deepseek-v4.1-flash-review-deepseek-v4.1-flash-joined2-s2.json` | 6 | 1: [sh_files](tasks/40-joined-sh_files.md) |
| DS>DS pair | 1 | joined | `20261126-134259-pair-deepseek-kt-nav-deepseek-kt-s1.json` | 6 | 3: [py_release](tasks/32-joined-py_release.md), [sh_log_report](tasks/34-joined-sh_log_report.md), [sh_ops](tasks/35-joined-sh_ops.md) |
| DS>DS pair | 1 | joined2 | `20261126-220524-pair-deepseek-kt-nav-deepseek-kt-s1.json` | 6 | 1: [sh_net](tasks/41-joined-sh_net.md) |
| DS>DS pair | 2 | joined | `20261129-070435-pair-deepseek-kt-nav-deepseek-kt-s2.json` | 6 | 3: [py_patcher](tasks/31-joined-py_patcher.md), [sh_log_report](tasks/34-joined-sh_log_report.md), [sh_ops](tasks/35-joined-sh_ops.md) |
| DS>DS pair | 2 | joined2 | `20261129-170402-pair-deepseek-kt-nav-deepseek-kt-s2.json` | 6 | 4: [kt_booking](tasks/36-joined-kt_booking.md), [py_table](tasks/39-joined-py_table.md), [sh_files](tasks/40-joined-sh_files.md), [sh_net](tasks/41-joined-sh_net.md) |

Total: 60 failed task-runs out of 120.

Joined-task files that exist but are not classified, because they are other setups or have one seed only: DeepSeek
alone + smoke, DS + DeepSeek review + smoke, DS + Qwen3.8 review + smoke, the same with review only on a failed
check ("onfail"), all in burnish; the pair with smoke check (`results/ff-study/*-ff-smoke-joined*-s1.json`); the
pair with a Qwen3.8 navigator (`pair-eval-joined/…-nav-qwen3.8-s1.json`); and a placebo run that stopped after 3
tasks (`deepseek-v4.1-flash-kt-placebo-joined-s1.partial.json`).

## Classes

| setup | rows | 1 missed | 2 edge | 3 logic | 4 integr. | 5 crash | 6 format | 7 cut off | 8 task/test | low conf. | solved after rescore |
|---|---|---|---|---|---|---|---|---|---|---|---|
| DeepSeek alone | 16 | 1 | 6 | 6 | 0 | 0 | 1 | 0 | 2 | 0 | 2 |
| DS + Qwen3.8 review | 13 | 0 | 7 | 3 | 0 | 1 | 1 | 0 | 1 | 2 | 1 |
| DS + Qwen3.8 review + compile gate | 10 | 1 | 3 | 3 | 2 | 0 | 0 | 0 | 1 | 1 | 1 |
| DS + DeepSeek review | 10 | 1 | 4 | 3 | 0 | 1 | 0 | 1 | 0 | 3 | 0 |
| DS>DS pair | 11 | 1 | 4 | 4 | 0 | 0 | 0 | 0 | 2 | 1 | 2 |
| all | 60 | 4 | 24 | 19 | 2 | 2 | 2 | 1 | 6 | 7 | 6 |

| language | rows | 1 missed | 2 edge | 3 logic | 4 integr. | 5 crash | 6 format | 7 cut off | 8 task/test | low conf. | solved after rescore |
|---|---|---|---|---|---|---|---|---|---|---|---|
| python | 24 | 3 | 14 | 4 | 0 | 1 | 0 | 0 | 2 | 4 | 2 |
| bash | 31 | 1 | 8 | 12 | 2 | 1 | 2 | 1 | 4 | 1 | 4 |
| kotlin | 5 | 0 | 2 | 3 | 0 | 0 | 0 | 0 | 0 | 2 | 0 |
| all | 60 | 4 | 24 | 19 | 2 | 2 | 2 | 1 | 6 | 7 | 6 |

Before this pass: edge 25, logic 18, low confidence 9. The [sh_files](tasks/40-joined-sh_files.md) row moved from edge to logic (its cause was
wrong, see [Changed rows](#changed-rows)), and two rows got high confidence after a minimal fix. 7 rows have low
confidence. Their second class: 2 in 3 rows ([kt_booking](tasks/36-joined-kt_booking.md) × 2: wrong logic or edge case; [py_build](tasks/37-joined-py_build.md): crash or edge case),
8 in 3 rows ([py_release](tasks/32-joined-py_release.md) × 2: the `*` and prerelease wording; [py_table](tasks/39-joined-py_table.md): a line that ends in an escaped `|`), 6 in one
row. "Solved after rescore" counts rows whose task-run passes the current tests in some attempt; all 6 class-8 rows
are among them.

Attempt 1 compared with the final attempt: in 15 rows the final attempt fails exactly the same tests as attempt 1.
In 30 rows it fixed some tests and still fails the rest. In 10 rows the rewrite broke tests that passed in attempt 1.
In 5 rows attempt 1 crashed or timed out, so there is no test list to compare.

Reviews and navigators (44 rows): 7 named the defect but the fix failed; 37 did not name it. In 5 of those 37, the
reviewer or navigator may have asked for the change that caused the failure. 3 are clear: py_release Qwen3.8 s1
and s2 (both reviews: "remove the prerelease check for `*`"; a 1-line minimal fix undoes it) and [sh_ops](tasks/35-joined-sh_ops.md) compile
gate s2 ("run cmd_retry without the subshell"). 2 are weak:
- kt_booking pair s2: the attempt-1 navigator called the merge condition wrong and then wrote "No defect there" in
  the same note, so it did not ask for a change. The attempt-2 navigator claimed a false defect in `add`
  ("intervals with ce<s are appended after insertion, unsorted"), and the attempt-2 rewrite broke `add`. The draft
  it reviewed is not stored, so the link rests on the line it quotes.
- py_table compile gate s1: the attempt-1 review asked for the rule `cur_w + 1 < width`, which is the task's rule
  for words wider than the width; the code then applied piece-breaking to every word that does not fit.

## Check a: the three tasks that almost never pass

**[sh_log_report](tasks/34-joined-sh_log_report.md) (0 of 10 runs; 4 of 10 after both rescores).** The main blocker was a test of something the
task text does not state.
- `bad_stderr` checks that `words -z` prints exactly one line on stderr. The task says only "prints a usage
  message to stderr". 8 of 10 final attempts fail it, because they print a multi-line usage for all four
  subcommands. The reference prints one line. Attempt 2 sees "expected: 1, actual: 6" and still cannot tell what
  is wanted.
- In 2 runs (DeepSeek alone s1, pair s1) `bad_stderr` is the only failing test. In 2 more (DeepSeek alone s2, pair
  s2) the only other failure is `newline_value`: a CRLF inside a quoted CSV value must become `\n`. The task says
  that lines may end with `\r\n`, but not what happens to a CRLF inside a quoted value. The test now accepts the
  CR kept in the value (second rescore below), and these 2 runs pass too.
- The other failures are model errors on stated behaviour: CRLF after a closing quote, `top_words` lines without
  the two-space indent, a manifest column read wrongly, and one mawk syntax error.

**[sh_ops](tasks/35-joined-sh_ops.md) (1 of 10 runs).** Every failing behaviour is stated. The reference passes for reasons a reader could know.
The failures come from bash traps, not from unclear text:
- `getopts` removes `--`, and the code then checks for `--` and exits 64 on every valid `retry` call (2 runs).
- `'\\'` in single quotes is two characters, so the dotenv parser never sees an escaped character (3 runs).
- `retry` ends with `exit 0`, and `backup` calls it as a function, so the prune never runs (3 runs). In one run
  the reviewer asked for this change.
- `retry` without `--` must exit 64 (pair s1: the only failing test, 70/71).

**[sh_files](tasks/40-joined-sh_files.md) (2 of 10 runs).** Every failing behaviour is stated.
- The rounding rule of `human` near 10 and 1024 (4 runs): the code rounds to one decimal and then rounds that
  number again (`1023487` gives `1000K`, expected `999K`), or carries wrongly. In 1 more run `human` prints
  `0.0K` for every value.
- `dupes` broken or groups in the wrong order (4 runs), and `tree -L` going one level too deep (1 run).

Task or test problems in other tasks (decisions in [Hidden tests against the task text](#hidden-tests-against-the-task-text)):
- [py_build](tasks/37-joined-py_build.md) `test_rules_continuation`: a backslash before `\r\n` must continue the line. The task never mentions
  CRLF. It is the only failing test in DS + Qwen3.8 review s2 (17/18). Dropped on Dec 9.
- py_build `plan("", {}, [])` must raise `ValueError`. The task does not say what happens with no rules and no
  goals. Dropped in the second pass.
- [py_release](tasks/32-joined-py_release.md): `~>1` must be an invalid range, but npm accepts `~>` (never the main failure). Dropped in the second
  pass.
- py_release: "An empty set or `*` matches any release" was read by the Qwen3.8 reviewer as "also prereleases".
  The prerelease rule in the text says otherwise, but the wording invites the mistake (low confidence). Kept.
- [py_table](tasks/39-joined-py_table.md): a line that ends in an escaped `\|` must be rejected as "not wrapped in `|`". This can be derived from
  the text, but it is not said directly (low confidence). Kept.

## Check b: tests that fail most often

Counted over the final attempts of the 60 rows, from the re-run (full test lists).

| task | test | rows | setups |
|---|---|---|---|
| [sh_log_report](tasks/34-joined-sh_log_report.md) | bad_stderr | 8 | 5 |
| [sh_ops](tasks/35-joined-sh_ops.md) | backup_left | 7 | 5 |
| [sh_ops](tasks/35-joined-sh_ops.md) | backup_out | 7 | 5 |
| [sh_log_report](tasks/34-joined-sh_log_report.md) | newline_value | 6 | 5 |
| [sh_log_report](tasks/34-joined-sh_log_report.md) | report_n_no_enabled_crlf | 6 | 3 |
| [sh_ops](tasks/35-joined-sh_ops.md) | E | 5 | 4 |
| [sh_files](tasks/40-joined-sh_files.md) | dupes | 4 | 3 |
| [sh_files](tasks/40-joined-sh_files.md) | dupes_trailing_slash | 4 | 3 |
| [sh_log_report](tasks/34-joined-sh_log_report.md) | report | 4 | 3 |
| [sh_ops](tasks/35-joined-sh_ops.md) | A | 4 | 3 |
| [sh_ops](tasks/35-joined-sh_ops.md) | B | 4 | 3 |
| [sh_ops](tasks/35-joined-sh_ops.md) | C | 4 | 3 |

`E` is the sh_ops dotenv `\\` escape; A, B, C and D are the other dotenv values, which fail together whenever the
dotenv parser fails. Next with 4 rows is `sh_files report` (it uses `dupes`). This table counts the tests the rows
were classified with; `bad_stderr` and `newline_value` pass in 4 of their rows after the rescores.

## Check c: how far off

| hidden tests failed in the final attempt | rows | classes |
|---|---|---|
| 1 or 2 | 28 | edge 16, task/test 6, missed 4, logic 1, crash 1 |
| 3 to 5 | 17 | logic 7, edge 6, integr 2, format 2 |
| 6 or more | 15 | logic 11, edge 2, crash 1, cut 1 |

Near misses are mostly edge cases and stand problems. Far misses are mostly wrong logic, usually one broken
subcommand or function that many tests use.

## Findings

1. **Class 8 is small, but it decides one task.** It is the main class in 6 of 60 rows ([sh_log_report](tasks/34-joined-sh_log_report.md) 4,
   [py_build](tasks/37-joined-py_build.md) 2). With those tests fixed (Dec 9 and the second pass), all 6 task-runs pass (out of 120). The pooled
   pass@2 order of the setups changes a little (see [Second rescore](#second-rescore)), and "sh_log_report is solved
   by no setup" was mostly one test, `bad_stderr`. *Supports: task fixes* (done: the tests no longer check the
   unstated details; the task texts are fixed for new runs).
2. **Most failures are stated details at a boundary, not misunderstood tasks.** Edge cases are 24 of 60 rows,
   missed requirements 4, and 28 rows are 1 or 2 tests short. The failing behaviour is stated in the text in every row
   except the 6 class-8 rows (and a few secondary failures). *Supports: guarded polish loop* (checking the code against test inputs finds these).
3. **A second try can make things worse.** In 10 of 60 rows the last rewrite broke tests that had passed. In 15
   rows the same tests failed again, even though attempt 2 saw the failing test output. *Supports: guarded polish
   loop*, with a guard that keeps the better version and rejects a rewrite that breaks passing checks.
4. **Reviews rarely find the defect, and sometimes cause it.** Of 44 rows with a reviewer or navigator, 7 named
   the defect (and the fix still failed), and 3 clearly asked for the change that broke the code (2 more are weak
   cases). The two [py_release](tasks/32-joined-py_release.md)
   reviews made claims about the task that the text contradicts. *Supports: requirement checklist in the review*,
   if each finding must quote the sentence of the task it relies on. Without the quote, the checklist would repeat
   the wrong claims.
5. **Bash is where most of it happens.** Bash is 31 of 60 rows (4 of 12 tasks). The same bash traps repeat across
   setups: `getopts` and `--`, `'\\'` quoting, `exit` inside a function that another subcommand calls, and
   mawk-only syntax. Integration (class 4) is rare: 2 rows as the main class, all in [sh_ops](tasks/35-joined-sh_ops.md) `backup`.
   *Supports: guarded polish loop* (a smoke run of each subcommand on the task's own examples catches most of
   these traps); not the other two experiments.

## Rescore after two test fixes

The task text is unchanged. Two tests changed:
- [sh_log_report](tasks/34-joined-sh_log_report.md) `bad_stderr` now accepts any non-empty stderr; before, it required exactly one line.
- [py_build](tasks/37-joined-py_build.md) `test_rules_continuation` no longer checks a backslash before `\r\n`.
Both references still pass (41/41, 18/18).

I re-ran these two tasks on the stored code of all 31 joined-task result files with
`stack/scripts/rescore_joined.py`, with no model calls. The output is in `results/joined-failures/rescored/`. Four
task-runs now pass, all on attempt 2, so pass@1 does not change anywhere:

| setup | seed | set | task | pass@2 before | pass@2 after |
|---|---|---|---|---|---|
| DeepSeek alone | 1 | joined | [sh_log_report](tasks/34-joined-sh_log_report.md) | 1 | 2 |
| DS>DS pair | 1 | joined | [sh_log_report](tasks/34-joined-sh_log_report.md) | 3 | 4 |
| DS + Qwen3.8 review | 2 | joined2 | [py_build](tasks/37-joined-py_build.md) | 3 | 4 |
| DS + DeepSeek review + smoke | 1 | joined | [sh_log_report](tasks/34-joined-sh_log_report.md) | 5 | 6 |

The other 27 files keep their pass@2. Quality (tests@2) rises by at most 0.06 per 6-task run. The two "probable"
rows from finding 1 stay failed: they also fail `newline_value` (sh_log_report) or `plan("", {}, [])` (py_build),
and I did not change those tests. Over the 20 classified runs, sh_log_report is now solved in 2 of 10 runs (before:
0 of 10). config-study.md and ff-study.md now show these rescored numbers. After the second rescore below it
is 4 of 10.

## Second rescore

Three more test changes (see the next section), then the same rescore as on Dec 9, again from the stored code of
the 31 original files, with no model calls:

```
xargs -d '\n' python3 stack/scripts/rescore_joined.py --out results/joined-failures/rescored \
    --tasks sh_log_report,py_build,py_release < list-of-31-result-files
```

The rescored files now also record `rescore_tools` (the versions of python3, bash, awk, kotlinc and java). All 12
references still pass. Changes against the Dec 9 rescore:

| setup | seed | set | task | attempts Dec 9 | attempts now |
|---|---|---|---|---|---|
| DeepSeek alone | 2 | joined | [sh_log_report](tasks/34-joined-sh_log_report.md) | -- | -+ |
| DS>DS pair | 2 | joined | [sh_log_report](tasks/34-joined-sh_log_report.md) | -- | -+ |
| DS + Qwen3.8 review + compile gate | 1 | joined2 | [py_build](tasks/37-joined-py_build.md) | -- | -+ |
| DS + Qwen3.8 review | 2 | joined2 | [py_build](tasks/37-joined-py_build.md) | -+ | ++ |
| DeepSeek alone | 1 | joined2 | [py_build](tasks/37-joined-py_build.md) | -+ | ++ |
| DeepSeek alone | 2 | joined2 | [py_build](tasks/37-joined-py_build.md) | -+ | ++ |
| DS>DS pair | 1 | joined2 | [py_build](tasks/37-joined-py_build.md) | -+ | ++ |
| DS>DS pair | 2 | joined2 | [py_build](tasks/37-joined-py_build.md) | -+ | ++ |
| DS + DeepSeek review | 2 | joined2 | [py_build](tasks/37-joined-py_build.md) | -+ | ++ |
| DS + DeepSeek review | 2 | joined | [py_release](tasks/32-joined-py_release.md) | -+ | ++ |
| DS + DeepSeek review + smoke | 1 | joined2 | [py_build](tasks/37-joined-py_build.md) | -+ | ++ |
| DS>DS pair + smoke | 1 | joined2 | [py_build](tasks/37-joined-py_build.md) | -+ | ++ |

`-` is a failed attempt, `+` a passed one. 3 more task-runs of the 20 classified runs pass (pass@2), and attempt 1
now passes in 9 task-runs (8 of them py_build: attempt 1 failed only on `plan("", {}, [])`). Solved task-runs per
setup over the 20 classified runs (24 task-runs per setup):

| setup | pass@2 classified | pass@2 Dec 9 | pass@2 now | pass@1 classified | pass@1 Dec 9 | pass@1 now |
|---|---|---|---|---|---|---|
| DeepSeek alone | 8 | 9 | 10 | 2 | 2 | 4 |
| DS + Qwen3.8 review | 11 | 12 | 12 | 4 | 4 | 5 |
| DS + Qwen3.8 review + compile gate | 14 | 14 | 15 | 6 | 6 | 6 |
| DS + DeepSeek review | 14 | 14 | 14 | 7 | 7 | 9 |
| DS>DS pair | 13 | 14 | 15 | 5 | 5 | 7 |
| all | 60 | 63 | 66 | 24 | 24 | 31 |

The 60 rows stay rows: they failed under the tests they were classified with. 6 of them are solved after the
rescores (`solved_after_rescore`). config-study.md, ff-study.md, pair-eval-report.md,
pair-eval-winners.md and tests-overview.md now show these numbers.

## Hidden tests against the task text

Rule: every hidden assertion must follow from the task text. I read all hidden tests of the 12 tasks against their
task text. Every assertion not listed here follows from a sentence of the text ([sh_ops](tasks/35-joined-sh_ops.md), [sh_files](tasks/40-joined-sh_files.md), [sh_net](tasks/41-joined-sh_net.md),
[py_patcher](tasks/31-joined-py_patcher.md), [py_scheduler](tasks/33-joined-py_scheduler.md), [py_splitter](tasks/38-joined-py_splitter.md), [kt_cache_render](tasks/30-joined-kt_cache_render.md) and [kt_booking](tasks/36-joined-kt_booking.md) have no open case). The cases:

| task | test | assertion | decision | supporting sentence or reason |
|---|---|---|---|---|
| [sh_log_report](tasks/34-joined-sh_log_report.md) | bad_stderr | `words -z` prints exactly one line on stderr | loosened on Dec 9: any text on stderr; kept like that | "An invalid option or a non-positive/non-integer N prints a usage message to stderr and exits 2." A usage message is some text; its length is not stated. |
| [sh_log_report](tasks/34-joined-sh_log_report.md) | newline_value | a CRLF inside a quoted value prints as `\n` | loosened: the CR may stay in the value (`multi`, CR, `\n`, `line` also passes) | The task says lines may end with `\r\n` and that embedded newlines print as `\n`; it does not say whether the CR of an embedded CRLF belongs to the value. 3 of the 6 final attempts that fail it print `multi`, CR, `\n`, `line`. |
| [py_build](tasks/37-joined-py_build.md) | test_rules_continuation | a backslash before `\r\n` continues the line | dropped on Dec 9 | The task never mentions CRLF. |
| [py_build](tasks/37-joined-py_build.md) | test_plan_errors | `plan("", {}, [])` raises `ValueError` | dropped | "With no goals, the goal is the first target of the rules." With no rules there is no first target, and the text does not say what happens then. |
| [py_release](tasks/32-joined-py_release.md) | test_invalid_ranges | `~>1` is an invalid range | dropped | The grammar has no `~>`, but the task asks for "npm-style" ranges and npm accepts `~>` as `~`. The text points both ways. |
| [py_release](tasks/32-joined-py_release.md) | test_satisfies_table, test_resolve_prerelease_rules | `*` does not match `5.0.0-a`; `jest: "*"` picks 29.7.0, not 30.0.0-rc.1 | kept | "a version with a prerelease only satisfies a set if some comparator in that set has a version with the same `MAJOR.MINOR.PATCH` and a prerelease" applies to every set; `*` has no such comparator. |
| [py_table](tasks/39-joined-py_table.md) | test_parse_errors | a header line that ends in a backslash before its last pipe raises | kept | "cells are the parts between unescaped [pipe] characters" and "[backslash-pipe] inside a cell stands for a literal [pipe]": the last pipe is escaped, so the line has no closing unescaped pipe. |

Smaller cases that follow from the text and stay: sh_net `merge_no_final_newline` (a last line without a newline
is still a line), py_splitter header names are not stripped (only "values are not stripped" is said, and nothing
strips), py_patcher a recipe step may have extra keys (the text lists keys but does not forbid others).

## Task text changes (new runs only)

The stored runs were written against the old text, so these changes do not change any stored score:
- The six Python tasks end with "Environment: Python 3.15 (CPython).", as the bash tasks state their environment.
- [sh_log_report](tasks/34-joined-sh_log_report.md): `task.toml` wrote `` `\n` `` and `` `\r\n` `` with single backslashes inside a TOML string, so the
  model saw a real line break (and CR LF) between the backticks, e.g. "printed as the two characters `<line
  break>`". They are now `\\n` and `\\r\\n` in the file, so the model sees `\n` and `\r\n`. No other task text had
  this problem.

## Python version

The hidden tests run with `python3` on PATH. In the container that is Python 3.15.2 (conda env `llm_coder`,
installed 2026-11-10, before all joined runs; there is no other python3 on PATH). The result files do not record
it, so for the stored runs this is inferred. New result files record it: `eval_pair.py` writes `meta.tools`, and
the rescored files `rescore_tools` (python3, bash, awk, kotlinc, java). burnish's `run_coding_eval.py` is
read-only in this container, so its result files do not record it yet.

On Python 3.15, `typing.get_origin(str | int)` is `typing.Union`; on 3.13 and older it is `types.UnionType`. Code
that checks only `typing.Union` fails 4 more [py_release](tasks/32-joined-py_release.md) tests there (test_good, test_none_optional,
test_union_and_dict_key_path, test_union_order: "unsupported annotation"). I re-ran every attempt of every Python
task-run of the 31 joined files under Python 3.12.3 (`/usr/bin/python3.12`; there is no 3.13 here), with the
current tests:

```
xargs -d '\n' python3 stack/scripts/rescore_joined.py --out /tmp/py312 --python python3.12 \
    --tasks py_patcher,py_release,py_scheduler,py_splitter,py_table,py_build < list-of-31-result-files
```

Of 93 Python task-runs (60 in the 20 classified runs), 9 fail more tests under 3.12, all py_release with the
`str | int` check. 4 of them change from solved to failed: DeepSeek alone s2 (the only one in the classified runs),
DS + DeepSeek review + smoke s1, DS + Qwen3.8 review + smoke s1 and DS>DS pair + smoke s1. None changes from failed
to solved. The scores stay the 3.15 scores.

## Minimal fixes

For the low-confidence rows I patched only the named defect in a copy of the final code and re-ran the tests the
rows were classified with. The diffs are in `results/joined-failures/minimal-fixes/`; `verify_failures.py` applies
them and checks the result.

| row | defect fixed | changed lines | tests failing after the fix | result |
|---|---|---|---|---|
| [kt_booking](tasks/36-joined-kt_booking.md), DS + DeepSeek review, s1 | after `T`, H, M and S in order, any subset | 18 -> 6 | 0 of 19 | cause confirmed |
| [kt_booking](tasks/36-joined-kt_booking.md), DS + Qwen3.8 review + compile gate, s2 | the same | 21 -> 7 | 0 of 19 | cause confirmed |
| [py_build](tasks/37-joined-py_build.md), DS + DeepSeek review, s1 | run toposort before the up-to-date check | 1 moved | 0 of 18 | cause confirmed, evidence reworded |
| [py_release](tasks/32-joined-py_release.md), DS + Qwen3.8 review, s1 | prerelease rule also for a set without comparators | 1 | 1 of 28 (test_container_types, listed in other_failures) | cause confirmed |
| [py_release](tasks/32-joined-py_release.md), DS + Qwen3.8 review, s2 | the `any` branch returns `not v.prerelease` | 1 | 0 of 28 | cause confirmed |
| [py_table](tasks/39-joined-py_table.md), DS>DS pair, s2 | reject a line that ends in `\|` | 1 | 0 of 20 | cause confirmed |
| [sh_files](tasks/40-joined-sh_files.md), DS + Qwen3.8 review, s1 | the three `printf` calls of `flush_group` write to `>&3` | 3 | 0 of 57 | cause corrected |
| [sh_ops](tasks/35-joined-sh_ops.md), DS>DS pair, s2 | dotenv duplicate-key bookkeeping | 3 -> 2 | 1 of 71 (no_dashdash, listed in other_failures) | cause corrected |

The ninth low-confidence row ([sh_log_report](tasks/34-joined-sh_log_report.md), DS + DeepSeek review, s2) has no solution code in its final attempt,
so there is nothing to patch.

## Checking the rows

`python3 stack/scripts/verify_failures.py` re-runs, for each CSV row, the hidden tests on the stored final-attempt
code: with the tests of `9fc6577^` it compares `hidden_failed`/`hidden_total` and the failing test names, and with
the current tests `rescore_failed` and `solved_after_rescore`. It applies the minimal-fix diffs, and checks that
every fragment of `evidence_task_quote` is in the task text of `9fc6577^` word for word (runs of whitespace count
as one space). It prints the tool versions first. Last run: 60 of 60 rows match, the 5 Kotlin rows included. It
takes about 4 minutes with `--jobs 6`.

The test names in `final_failing_tests` are the names the harness prints: `FAIL human 1023487` is one check of
[sh_files](tasks/40-joined-sh_files.md) (the `human` checks run in a loop, one named check per value, which is how sh_files has 57 tests).

## Changed rows

The CSV before this pass: `git show 148c64c:results/joined-failures/failures.csv`.

- All rows: `evidence_task_text` is split into `evidence_task_quote` and `evidence_note`; quotes that were not word
  for word were corrected ([kt_cache_render](tasks/30-joined-kt_cache_render.md) s2: "only when"; [py_table](tasks/39-joined-py_table.md) DeepSeek alone s1: "A wide (2-column)
  character"; [py_patcher](tasks/31-joined-py_patcher.md) compile gate s1: the empty-word sentence; and others that mixed quote and comment). New
  columns: `rescore_failed`, `solved_after_rescore`, `minimal_fix`, `minimal_fix_failed`, `minimal_fix_note`.
- [sh_files](tasks/40-joined-sh_files.md), DS + Qwen3.8 review, s1. Old: class 2 (edge case), low, second class 1; evidence_test "dupes: group of
  size 5 printed before group of size 1536"; evidence_code "l.220 'sort -z -t "$SEP" -k1,1n -k2,2' on NEGSIZE key
  still gives ascending sizes". New: class 3 (wrong logic), high; the sort is correct, but `flush_group` prints to
  stdout and fd 3 (opened on the temp file) is never written, so the size sort gets no input.
- [sh_ops](tasks/35-joined-sh_ops.md), DS>DS pair, s2. Old: low, second class 5; evidence_code "awk dotenv parser returns empty output under
  mawk (out= ''), no error". New: high; `emit()` only ever sets `keys[k]` to "" and END skips every key with
  `keys[k] == ""`, so dotenv prints nothing under any awk.
- [py_build](tasks/37-joined-py_build.md), DS + DeepSeek review, s1. Old evidence_code: "plan walks the reachable targets recursively with no
  visited set (RecursionError in _is_pattern)". New: the up-to-date check recurses before toposort runs.
- [kt_booking](tasks/36-joined-kt_booking.md), DS>DS pair, s2. Old review_named_defect: "no (att-1 navigator wrongly called the merge condition a
  bug; the rewrite broke add)". New: the attempt-1 navigator retracted the claim in the same note ("No defect
  there"); the attempt-2 navigator claimed a false defect in `add`, and the draft it reviewed is not stored.
- [sh_log_report](tasks/34-joined-sh_log_report.md), DS + DeepSeek review, s2: `rescore_failed` is 36; the stored rescore output is cut before the
  `x/y passed` line (stderr comes last), so the number is from the re-run.

## Re-runs and limits

- Second pass: `verify_failures.py` re-ran the final attempt of all 60 rows (the 5 Kotlin rows included) with the
  tests of `9fc6577^`; failed/total and the failing test names match the CSV in every row.
- Re-ran the hidden tests on attempt 1 and the final attempt of all 60 rows (120 runs). I copied the harness
  method: the same helper files and a 60 s limit. Every stored score matched the re-run, except one attempt that
  timed out in the re-run, so the tests have not changed in a way that matters. The 5 differences:
  - [sh_log_report](tasks/34-joined-sh_log_report.md) DS + DeepSeek review s2 final: the stored output is only error lines; the re-run gives 37/41
    failed.
  - [sh_net](tasks/41-joined-sh_net.md) pair s1 and [sh_files](tasks/40-joined-sh_files.md) pair s2, attempt 1: the stored score was cut off; the re-run gives 18/60 and 8/57.
  - [sh_ops](tasks/35-joined-sh_ops.md) DS + Qwen3.8 review s2, attempt 1: the stored score is 24/71 failed, but the re-run timed out here. The
    row uses the stored count.
  - sh_net pair s2: both attempts time out in the stored run and in the re-run.
- I also ran small probes of single functions (duration parser, `wrap`, `split_command`, `max_satisfying`,
  `parse_rules`, the sh_ops `retry` and `dotenv` subcommands) to find the cause of a failure.
- Classified all 60 rows. One row has no real code: in sh_log_report DS + DeepSeek review s2, attempt 2 is 64k
  characters of visible reasoning, and its last code block is 7 lines of CSV data. I put it in class 7 (low
  confidence, second class 6).
