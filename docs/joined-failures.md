# Why the joined tasks fail

Analysis of stored results only (2026-12-09). Rows: `results/joined-failures/failures.csv`.
A row is one failed task-run: a task not solved in either of the two attempts of one run.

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

## Inventory

All 20 expected runs exist (5 setups, 2 seeds, 2 task sets of 6 tasks). No run is missing. Per-run pass@2
matched the table in ff-study.md ("Seed 2 on the 12 joined tasks") for all 20 runs. The per-task solve rates in
config-study.md (sh_log_report 0 of 10, sh_ops 1 of 10, sh_files 2 of 10) matched too. Both files were checked
before the rescore below; they now show the rescored numbers.

Burnish files are in `~/burnish/eval/coding/results/`; pair files are in `llm/results/pair-eval-joined*/`.

| setup | seed | set | file | tasks | failed |
|---|---|---|---|---|---|
| DeepSeek alone | 1 | joined | `20261126-102206-deepseek-v4.1-flash-joined-s1.json` | 6 | 5: py_patcher, py_release, py_scheduler, sh_log_report, sh_ops |
| DeepSeek alone | 1 | joined2 | `20261126-201830-deepseek-v4.1-flash-joined2-s1.json` | 6 | 3: py_table, sh_files, sh_net |
| DeepSeek alone | 2 | joined | `20261128-214748-deepseek-v4.1-flash-joined-s2.json` | 6 | 3: kt_cache_render, sh_log_report, sh_ops |
| DeepSeek alone | 2 | joined2 | `20261129-083408-deepseek-v4.1-flash-joined2-s2.json` | 6 | 5: kt_booking, py_splitter, py_table, sh_files, sh_net |
| DS + Qwen3.8 review | 1 | joined | `20261126-145845-deepseek-v4.1-flash-review-qwen3.8-27b-joined-s1.json` | 6 | 3: py_release, sh_log_report, sh_ops |
| DS + Qwen3.8 review | 1 | joined2 | `20261126-235607-deepseek-v4.1-flash-review-qwen3.8-27b-joined2-s1.json` | 6 | 2: py_splitter, sh_files |
| DS + Qwen3.8 review | 2 | joined | `20261130-163738-deepseek-v4.1-flash-review-qwen3.8-27b-joined-s2.json` | 6 | 5: py_patcher, py_release, py_scheduler, sh_log_report, sh_ops |
| DS + Qwen3.8 review | 2 | joined2 | `20261130-225420-deepseek-v4.1-flash-review-qwen3.8-27b-joined2-s2.json` | 6 | 3: py_build, py_table, sh_files |
| DS + Qwen3.8 review + compile gate | 1 | joined | `20261129-174359-deepseek-v4.1-flash-review-qwen3.8-27b-ff-compile-joined-s1.json` | 6 | 2: py_patcher, sh_log_report |
| DS + Qwen3.8 review + compile gate | 1 | joined2 | `20261130-010056-deepseek-v4.1-flash-review-qwen3.8-27b-ff-compile-joined2-s1.json` | 6 | 3: py_build, py_table, sh_files |
| DS + Qwen3.8 review + compile gate | 2 | joined | `20261130-130819-deepseek-v4.1-flash-review-qwen3.8-27b-ff-compile-joined-s2.json` | 6 | 3: py_patcher, sh_log_report, sh_ops |
| DS + Qwen3.8 review + compile gate | 2 | joined2 | `20261130-192438-deepseek-v4.1-flash-review-qwen3.8-27b-ff-compile-joined2-s2.json` | 6 | 2: kt_booking, sh_files |
| DS + DeepSeek review | 1 | joined | `20261127-025342-deepseek-v4.1-flash-review-deepseek-v4.1-flash-joined-s1.json` | 6 | 4: py_patcher, py_release, sh_log_report, sh_ops |
| DS + DeepSeek review | 1 | joined2 | `20261127-013615-deepseek-v4.1-flash-review-deepseek-v4.1-flash-joined2-s1.json` | 6 | 3: kt_booking, py_build, py_splitter |
| DS + DeepSeek review | 2 | joined | `20261129-030747-deepseek-v4.1-flash-review-deepseek-v4.1-flash-joined-s2.json` | 6 | 2: sh_log_report, sh_ops |
| DS + DeepSeek review | 2 | joined2 | `20261129-120403-deepseek-v4.1-flash-review-deepseek-v4.1-flash-joined2-s2.json` | 6 | 1: sh_files |
| DS>DS pair | 1 | joined | `20261126-134259-pair-deepseek-kt-nav-deepseek-kt-s1.json` | 6 | 3: py_release, sh_log_report, sh_ops |
| DS>DS pair | 1 | joined2 | `20261126-220524-pair-deepseek-kt-nav-deepseek-kt-s1.json` | 6 | 1: sh_net |
| DS>DS pair | 2 | joined | `20261129-070435-pair-deepseek-kt-nav-deepseek-kt-s2.json` | 6 | 3: py_patcher, sh_log_report, sh_ops |
| DS>DS pair | 2 | joined2 | `20261129-170402-pair-deepseek-kt-nav-deepseek-kt-s2.json` | 6 | 4: kt_booking, py_table, sh_files, sh_net |

Total: 60 failed task-runs out of 120.

Joined-task files that exist but are not classified, because they are other setups or have one seed only: DeepSeek
alone + smoke, DS + DeepSeek review + smoke, DS + Qwen3.8 review + smoke, the same with review only on a failed
check ("onfail"), all in burnish; the pair with smoke check (`results/ff-study/*-ff-smoke-joined*-s1.json`); the
pair with a Qwen3.8 navigator (`pair-eval-joined/…-nav-qwen3.8-s1.json`); and a placebo run that stopped after 3
tasks (`deepseek-v4.1-flash-kt-placebo-joined-s1.partial.json`).

## Classes

| setup | rows | 1 missed | 2 edge | 3 logic | 4 integr. | 5 crash | 6 format | 7 cut off | 8 task/test | low conf. |
|---|---|---|---|---|---|---|---|---|---|---|
| DeepSeek alone | 16 | 1 | 6 | 6 | 0 | 0 | 1 | 0 | 2 | 0 |
| DS + Qwen3.8 review | 13 | 0 | 8 | 2 | 0 | 1 | 1 | 0 | 1 | 3 |
| DS + Qwen3.8 review + compile gate | 10 | 1 | 3 | 3 | 2 | 0 | 0 | 0 | 1 | 1 |
| DS + DeepSeek review | 10 | 1 | 4 | 3 | 0 | 1 | 0 | 1 | 0 | 3 |
| DS>DS pair | 11 | 1 | 4 | 4 | 0 | 0 | 0 | 0 | 2 | 2 |
| all | 60 | 4 | 25 | 18 | 2 | 2 | 2 | 1 | 6 | 9 |

| language | rows | 1 missed | 2 edge | 3 logic | 4 integr. | 5 crash | 6 format | 7 cut off | 8 task/test | low conf. |
|---|---|---|---|---|---|---|---|---|---|---|
| python | 24 | 3 | 14 | 4 | 0 | 1 | 0 | 0 | 2 | 4 |
| bash | 31 | 1 | 9 | 11 | 2 | 1 | 2 | 1 | 4 | 3 |
| kotlin | 5 | 0 | 2 | 3 | 0 | 0 | 0 | 0 | 0 | 2 |

9 rows have low confidence. Their second class: 2 in 3 rows, 8 in 3 rows (py_release × 2: the `*` and prerelease
wording; py_table: a line that ends in an escaped `|`), and 1, 5 and 6 in one row each.

Attempt 1 compared with the final attempt: in 15 rows the final attempt fails exactly the same tests as attempt 1.
In 30 rows it fixed some tests and still fails the rest. In 10 rows the rewrite broke tests that passed in attempt 1.
In 5 rows attempt 1 crashed or timed out, so there is no test list to compare.

Reviews and navigators (44 rows): 7 named the defect but the fix failed; 37 did not name it. In 5 of those 37, the
reviewer or navigator asked for the change that caused the failure: py_release Qwen3.8 s1 and s2 ("remove the
prerelease check for `*`"), sh_ops compile gate s2 ("run cmd_retry without the subshell"), kt_booking pair s2 (a
correct merge condition called a bug, after which `add` was rewritten and broken), and py_table compile gate s1
(low confidence).

## Check a: the three tasks that almost never pass

**sh_log_report (0 of 10 runs).** The main blocker is a test of something the task text does not state.
- `bad_stderr` checks that `words -z` prints exactly one line on stderr. The task says only "prints a usage
  message to stderr". 8 of 10 final attempts fail it, because they print a multi-line usage for all four
  subcommands. The reference prints one line. Attempt 2 sees "expected: 1, actual: 6" and still cannot tell what
  is wanted.
- In 2 runs (DeepSeek alone s1, pair s1) `bad_stderr` is the only failing test. In 2 more (DeepSeek alone s2, pair
  s2) the only other failure is `newline_value`: a CRLF inside a quoted CSV value must become `\n`. The task says
  that lines may end with `\r\n`, but not what happens to a CRLF inside a quoted value (low confidence).
- The other failures are model errors on stated behaviour: CRLF after a closing quote, `top_words` lines without
  the two-space indent, a manifest column read wrongly, and one mawk syntax error.

**sh_ops (1 of 10 runs).** Every failing behaviour is stated. The reference passes for reasons a reader could know.
The failures come from bash traps, not from unclear text:
- `getopts` removes `--`, and the code then checks for `--` and exits 64 on every valid `retry` call (2 runs).
- `'\\'` in single quotes is two characters, so the dotenv parser never sees an escaped character (3 runs).
- `retry` ends with `exit 0`, and `backup` calls it as a function, so the prune never runs (3 runs). In one run
  the reviewer asked for this change.
- `retry` without `--` must exit 64 (pair s1: the only failing test, 70/71).

**sh_files (2 of 10 runs).** Every failing behaviour is stated.
- The rounding rule of `human` near 10 and 1024 (4 runs): the code rounds to one decimal and then rounds that
  number again (`1023487` gives `1000K`, expected `999K`), or carries wrongly. In 1 more run `human` prints
  `0.0K` for every value.
- `dupes` broken or groups in the wrong order (4 runs), and `tree -L` going one level too deep (1 run).

Task or test problems in other tasks:
- py_build `test_rules_continuation`: a backslash before `\r\n` must continue the line. The task never mentions
  CRLF. It is the only failing test in DS + Qwen3.8 review s2 (17/18).
- py_build `plan("", {}, [])` must raise `ValueError`. The task does not say what happens with no rules and no
  goals (low confidence).
- py_release: `~>1` must be an invalid range, but npm accepts `~>` (low confidence; never the main failure).
- py_release: "An empty set or `*` matches any release" was read by the Qwen3.8 reviewer as "also prereleases".
  The prerelease rule in the text says otherwise, but the wording invites the mistake (low confidence).
- py_table: a line that ends in an escaped `\|` must be rejected as "not wrapped in `|`". This can be derived from
  the text, but it is not said directly (low confidence).

## Check b: tests that fail most often

Counted over the final attempts of the 60 rows, from the re-run (full test lists).

| task | test | rows | setups |
|---|---|---|---|
| sh_log_report | bad_stderr | 8 | 5 |
| sh_ops | backup_left | 7 | 5 |
| sh_ops | backup_out | 7 | 5 |
| sh_log_report | newline_value | 6 | 5 |
| sh_log_report | report_n_no_enabled_crlf | 6 | 3 |
| sh_ops | E (dotenv `\\` escape) | 5 | 4 |
| sh_log_report | report | 4 | 3 |
| sh_ops | backup_prune_error | 4 | 4 |
| sh_files | dupes | 4 | 3 |
| sh_files | dupes_trailing_slash | 4 | 3 |

Next with 4 rows each are sh_ops dotenv tests A, B, C and D, which fail together whenever the dotenv parser fails.

## Check c: how far off

| hidden tests failed in the final attempt | rows | classes |
|---|---|---|
| 1 or 2 | 28 | edge 16, task/test 6, missed 4, crash 1, logic 1 |
| 3 to 5 | 17 | edge 7, logic 6, format 2, integration 2 |
| 6 or more | 15 | logic 11, edge 2, cut off 1, crash 1 |

Near misses are mostly edge cases and stand problems. Far misses are mostly wrong logic, usually one broken
subcommand or function that many tests use.

## Findings

1. **Class 8 is small, but it decides one task.** It is the main class in 6 of 60 rows (sh_log_report 4,
   py_build 2). With those tests fixed, 3 task-runs would pass for sure and 3 more probably (out of 120). That does
   not change the pooled ranking of setups, but "sh_log_report is solved by no setup" is mostly one test,
   `bad_stderr`. *Supports: task fixes* (state "one line" or drop the line count; state CRLF in py_build or drop
   that assertion).
2. **Most failures are stated details at a boundary, not misunderstood tasks.** Edge cases are 25 of 60 rows,
   missed requirements 4, and 28 rows are 1 or 2 tests short. The failing behaviour is stated in the text in every row
   except the 6 class-8 rows (and a few secondary failures). *Supports: guarded polish loop* (checking the code against test inputs finds these).
3. **A second try can make things worse.** In 10 of 60 rows the last rewrite broke tests that had passed. In 15
   rows the same tests failed again, even though attempt 2 saw the failing test output. *Supports: guarded polish
   loop*, with a guard that keeps the better version and rejects a rewrite that breaks passing checks.
4. **Reviews rarely find the defect, and sometimes cause it.** Of 44 rows with a reviewer or navigator, 7 named
   the defect (and the fix still failed), and 5 asked for the change that broke the code (one of them low
   confidence). The two py_release
   reviews made claims about the task that the text contradicts. *Supports: requirement checklist in the review*,
   if each finding must quote the sentence of the task it relies on. Without the quote, the checklist would repeat
   the wrong claims.
5. **Bash is where most of it happens.** Bash is 31 of 60 rows (4 of 12 tasks). The same bash traps repeat across
   setups: `getopts` and `--`, `'\\'` quoting, `exit` inside a function that another subcommand calls, and
   mawk-only syntax. Integration (class 4) is rare: 2 rows as the main class, all in sh_ops `backup`.
   *Supports: guarded polish loop* (a smoke run of each subcommand on the task's own examples catches most of
   these traps); not the other two experiments.

## Rescore after two test fixes

The task text is unchanged. Two tests changed:
- sh_log_report `bad_stderr` now accepts any non-empty stderr; before, it required exactly one line.
- py_build `test_rules_continuation` no longer checks a backslash before `\r\n`.
Both references still pass (41/41, 18/18).

I re-ran these two tasks on the stored code of all 31 joined-task result files with
`stack/scripts/rescore_joined.py`, with no model calls. The output is in `results/joined-failures/rescored/`. Four
task-runs now pass, all on attempt 2, so pass@1 does not change anywhere:

| setup | seed | set | task | pass@2 before | pass@2 after |
|---|---|---|---|---|---|
| DeepSeek alone | 1 | joined | sh_log_report | 1 | 2 |
| DS>DS pair | 1 | joined | sh_log_report | 3 | 4 |
| DS + Qwen3.8 review | 2 | joined2 | py_build | 3 | 4 |
| DS + DeepSeek review + smoke | 1 | joined | sh_log_report | 5 | 6 |

The other 27 files keep their pass@2. Quality (tests@2) rises by at most 0.06 per 6-task run. The two "probable"
rows from finding 1 stay failed: they also fail `newline_value` (sh_log_report) or `plan("", {}, [])` (py_build),
and I did not change those tests. Over the 20 classified runs, sh_log_report is now solved in 2 of 10 runs (before:
0 of 10). config-study.md and ff-study.md now show these rescored numbers.

## Re-runs and limits

- Re-ran the hidden tests on attempt 1 and the final attempt of all 60 rows (120 runs). I copied the harness
  method: the same helper files and a 60 s limit. Every stored score matched the re-run, except one attempt that
  timed out in the re-run, so the tests have not changed in a way that matters. The 5 differences:
  - sh_log_report DS + DeepSeek review s2 final: the stored output is only error lines; the re-run gives 37/41
    failed.
  - sh_net pair s1 and sh_files pair s2, attempt 1: the stored score was cut off; the re-run gives 18/60 and 8/57.
  - sh_ops DS + Qwen3.8 review s2, attempt 1: the stored score is 24/71 failed, but the re-run timed out here. The
    row uses the stored count.
  - sh_net pair s2: both attempts time out in the stored run and in the re-run.
- I also ran small probes of single functions (duration parser, `wrap`, `split_command`, `max_satisfying`,
  `parse_rules`, the sh_ops `retry` and `dotenv` subcommands) to find the cause of a failure.
- Classified all 60 rows. One row has no real code: in sh_log_report DS + DeepSeek review s2, attempt 2 is 64k
  characters of visible reasoning, and its last code block is 7 lines of CSV data. I put it in class 7 (low
  confidence, second class 6).
