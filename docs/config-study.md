# Config study: closing the gaps before naming the best configuration (Dec 1 -)

Files: [pair-eval-winners.md](pair-eval-winners.md) (winners), [ff-study.md](ff-study.md) (fast feedback), this file.
State 2026-12-06 09:15: `solo` done (confound C and experiment 2 answered); `placebo` seeds 1-2 of 3 done, seed 3
and the 4 joined runs running (to ~Mon Dec 7 evening); `v1` done (experiment 3 answered). Everything
else waits for the owner's go ("Proposed queue"). Handoff: "Still running / handoff" at the end.

> **Two rounds only.** With four rounds DeepSeek alone is level with the review: 27.0 vs 28.3 of 29 (+1.3
> [−0.7, +3.3], noise), 9.5 of 12 both. See [rounds-study.md](rounds-study.md).

## Summary

- **The confound is only on the 29 tasks.** DeepSeek alone on the 12 joined tasks already ran on KT FP8 without FF
  (Nov 26 and Nov 28-29: 5 and 5 of 12), so the joined "a second look beats solo" result is engine-matched. On the 29
  tasks, DeepSeek alone ran on llama.cpp UD-Q2_K_XL (Nov 15) and every setup with a second look on KT FP8. The FF solo
  smoke run (21 / 25 / 0.973) ran on KT FP8: the KT FP8 server was up on :8080 from Nov 25 16:50 to Nov 29 20:56
  (llm/logs/serve-ds-20261125-1650.log) and the run is from Nov 27 15:09. The confound run is 3 seeds on 29 tasks only.
- **One run answers two questions.** The confound run uses 3 attempts: attempts 1-2 follow the 2-attempt protocol
  (attempt 3 happens only after attempt 2 failed), so pass@2 compares with every earlier seed, and pass@3 against
  DS + Qwen3.8 review at equal wall time answers experiment 2 (a third try vs a review).
- **Replays make experiments 3 and 7 cheap and paired.** `--replay-first` reuses each confound seed's attempt 1 and
  calls the model only for attempt 2. Variant V1 (review only after the real tests fail) and thinking on the retry are
  then measured on the same first attempts as plain solo, so a difference is the retry practice, not seed noise.
- **6 of the 29 tasks carry no information at the top:** every DeepSeek setup solves [kt_lru](tasks/02-small-kt_lru.md), [kt_tokens](tasks/04-small-kt_tokens.md), [py_cron_next](tasks/07-small-py_cron_next.md),
  [py_e_config_merge](tasks/08-small-py_e_config_merge.md), [py_fix_lru](tasks/14-small-py_fix_lru.md) and [py_grid_route](tasks/16-small-py_grid_route.md) in every seed (25 setups, 74 runs). A canary of 8 tasks ([sh_retry](tasks/27-small-sh_retry.md),
  [py_e_logstats](tasks/12-small-py_e_logstats.md), [py_e_duration](tasks/09-small-py_e_duration.md), [sh_rotate](tasks/28-small-sh_rotate.md), [py_e_flatten](tasks/11-small-py_e_flatten.md), [py_ini_interp](tasks/17-small-py_ini_interp.md), [sh_access_log](tasks/21-small-sh_access_log.md), [sh_csv_col](tasks/22-small-sh_csv_col.md)) ranks the stored
  setups like the full 29 (Spearman 0.91 over all setups, 0.92 over the 13 DeepSeek setups; picked from the same data,
  so optimistic). Add [kt_fix_money](tasks/01-small-kt_fix_money.md) when a build or prompt change touches Kotlin.
- **Escalation looks good, but only with an oracle trigger.** Qwen3.8 + compile gate first, DS + Qwen3.8 review for
  the tasks Qwen fails: 27.7 (26-29) of 29, quality 0.994, 6.6 min per solved task, against the default's 27.0 / 0.989 /
  9.5. The trigger is the hidden tests' verdict, which a real session does not have; the realistic trigger is the
  given tests of experiment 8, so this is an upper bound until experiment 8 runs.
- **Finding 7 of ff-study.md was wrong:** Qwen3.8 off moved 15 → 16 → 13 pass@2 (the Step 2 table), not 13 → 16 → 13.
  Fixed.

### At a glance

| # | question | state | expectation (written Dec 1, before the runs) | outcome |
|---|---|---|---|---|
| C | Does the second look still clear zero against DeepSeek alone on KT FP8? | done | KT solo pass@2 24-26 (FP8 > Q2 by 0-1.5 tasks); DS + Qwen3.8 review net +2 to +3 with the lower end near 0 | **yes, and wider**: KT solo 22.3 / 0.920 (Q2 not worse: +0.7 [-3.0, +4.3]); review +4.7 [+2.0, +7.3] * |
| 1 | Reviewer's text or only the second look? | 2 of 3 seeds | placebo between solo and review: about half the review's gain | interim: ~80% of the gain; +3.7 [+0.2, +7.3] * vs solo, -1.0 [-2.8, +0.7] vs review, quality -0.021 * |
| 2 | Review vs a third try at equal time | done | pass@3 of solo 25.5-27 at about 1.1x solo time; level with review within noise | pass@3 25.7 vs review 27.0: -1.3 [-3.0, +0.3], 10.6 vs 9.5 min per solved task; review stays |
| 3 | Review only after failed tests (V1) | done | +0.5 to +1.5 over plain solo retries on the same first attempts | +1.0 [-2.0, +4.0] (22/21, 25/23, 23/23); 10 gains with named fixes ([sh_retry](tasks/27-small-sh_retry.md) in all 3 seeds), 7 losses from retry noise; passes the rule, not significant |
| 4 | IQ3_S as the reviewer | needs go | within noise of Q6_K as reviewer | — |
| 5 | Best setup without DeepSeek | needs go (`q8tdd`) | tests first + gate + rules2: pass@2 22-24, pass@1 18-20 | — |
| 6 | Long context (20k / 40k padding) | needs go | DS KT FP8 loses 0-1 of 12; Qwen3.8 Q6_K 1-2; IQ3_S 2-3 | — |
| 7 | Sampling: temperature, thinking on the retry | needs go (`q8temp`, `thinkretry`) | Qwen3.8 T 0.3 vs 0.7: same mean, smaller spread; thinking retry +0.5 to +1 | — |
| 8 | Given vs hidden tests | needs code (task split) | solo gains most; the review's gain over solo halves | — |
| 9 | OpenCode agent loop | needs diagnosis first (CPU) | build failures from the harness, not the model | — |

## Stored-results analyses (no GPU)

Code: [stack/scripts/config_study.py](../stack/scripts/config_study.py) (`runs`, `discrim`, `escalate`, `vs-solo REF`).
Setups are keyed from each result file's args: writer and engine | practice | checks. A DeepSeek run before Nov 22
is llama.cpp UD-Q2_K_XL (ds-l), from Nov 22 on KT FP8 (ds-kt). A joined seed is the joined and joined2 files of one
label pooled into 12 tasks. All solve rates are pass@2 on the rescored files where they exist; joined-task numbers
use the second Dec 9 rescore in results/joined-failures/rescored/ (five test fixes, [joined-failures.md](joined-failures.md)),
which `config_study.py` reads in place of the stored file.

### Per-task discrimination, 29 tasks

25 setups with at least 2 seeds, 74 runs. Writer columns: mean of that writer's per-setup solve rates. Spread: standard
deviation of the per-setup rates. DS-all: solved in every seed of every DeepSeek setup.

| task | DeepSeek KT | DeepSeek llama.cpp Q2 (1 setup, 2 seeds) | Qwen3.6 MTP | Qwen3.8 | all | DeepSeek setups min-max | spread | DS-all |
|---|---|---|---|---|---|---|---|---|
| [kt_fix_money](tasks/01-small-kt_fix_money.md) | 1.00 | 0.50 | 0.67 | 0.73 | 0.85 | 0.50-1.00 | 0.24 | |
| [kt_lru](tasks/02-small-kt_lru.md) | 1.00 | 1.00 | 0.67 | 0.71 | 0.86 | 1.00-1.00 | 0.26 | yes |
| [kt_render](tasks/03-small-kt_render.md) | 0.97 | 1.00 | 0.67 | 0.82 | 0.89 | 0.67-1.00 | 0.18 | |
| [kt_tokens](tasks/04-small-kt_tokens.md) | 1.00 | 1.00 | 0.67 | 0.85 | 0.92 | 1.00-1.00 | 0.14 | yes |
| [py_apply_patch](tasks/05-small-py_apply_patch.md) | 0.94 | 0.50 | 0.00 | 0.21 | 0.57 | 0.50-1.00 | 0.45 | |
| [py_async_limit](tasks/06-small-py_async_limit.md) | 0.96 | 1.00 | 0.00 | 0.73 | 0.82 | 0.50-1.00 | 0.25 | |
| [py_cron_next](tasks/07-small-py_cron_next.md) | 1.00 | 1.00 | 1.00 | 0.79 | 0.91 | 1.00-1.00 | 0.18 | yes |
| [py_e_config_merge](tasks/08-small-py_e_config_merge.md) | 1.00 | 1.00 | 1.00 | 0.97 | 0.99 | 1.00-1.00 | 0.07 | yes |
| [py_e_duration](tasks/09-small-py_e_duration.md) | 0.82 | 0.00 | 0.00 | 0.64 | 0.67 | 0.00-1.00 | 0.29 | |
| [py_e_fix_paginate](tasks/10-small-py_e_fix_paginate.md) | 0.97 | 1.00 | 1.00 | 1.00 | 0.99 | 0.67-1.00 | 0.07 | |
| [py_e_flatten](tasks/11-small-py_e_flatten.md) | 0.54 | 0.50 | 0.00 | 0.15 | 0.35 | 0.00-1.00 | 0.32 | |
| [py_e_logstats](tasks/12-small-py_e_logstats.md) | 0.67 | 1.00 | 1.00 | 0.58 | 0.65 | 0.00-1.00 | 0.28 | |
| [py_expr_eval](tasks/13-small-py_expr_eval.md) | 0.88 | 0.50 | 0.00 | 0.26 | 0.55 | 0.50-1.00 | 0.39 | |
| [py_fix_lru](tasks/14-small-py_fix_lru.md) | 1.00 | 1.00 | 0.33 | 1.00 | 0.97 | 1.00-1.00 | 0.13 | yes |
| [py_fix_merge_intervals](tasks/15-small-py_fix_merge_intervals.md) | 0.97 | 1.00 | 0.00 | 0.71 | 0.82 | 0.67-1.00 | 0.26 | |
| [py_grid_route](tasks/16-small-py_grid_route.md) | 1.00 | 1.00 | 1.00 | 0.68 | 0.86 | 1.00-1.00 | 0.22 | yes |
| [py_ini_interp](tasks/17-small-py_ini_interp.md) | 0.76 | 0.50 | 0.33 | 0.68 | 0.70 | 0.33-1.00 | 0.29 | |
| [py_semver_range](tasks/18-small-py_semver_range.md) | 0.76 | 1.00 | 0.00 | 0.47 | 0.61 | 0.33-1.00 | 0.30 | |
| [py_shell_split](tasks/19-small-py_shell_split.md) | 0.89 | 1.00 | 0.00 | 0.15 | 0.53 | 0.33-1.00 | 0.43 | |
| [py_typed_load](tasks/20-small-py_typed_load.md) | 0.86 | 0.50 | 0.33 | 0.76 | 0.78 | 0.50-1.00 | 0.25 | |
| [sh_access_log](tasks/21-small-sh_access_log.md) | 0.76 | 1.00 | 0.33 | 0.47 | 0.63 | 0.33-1.00 | 0.30 | |
| [sh_csv_col](tasks/22-small-sh_csv_col.md) | 0.79 | 0.50 | 0.33 | 0.26 | 0.53 | 0.33-1.00 | 0.32 | |
| [sh_e_ext_count](tasks/23-small-sh_e_ext_count.md) | 0.85 | 1.00 | 1.00 | 0.91 | 0.89 | 0.33-1.00 | 0.21 | |
| [sh_e_lowercase](tasks/24-small-sh_e_lowercase.md) | 0.93 | 1.00 | 0.33 | 0.82 | 0.86 | 0.50-1.00 | 0.20 | |
| [sh_e_replace](tasks/25-small-sh_e_replace.md) | 0.97 | 1.00 | 0.67 | 0.82 | 0.89 | 0.67-1.00 | 0.18 | |
| [sh_env_export](tasks/26-small-sh_env_export.md) | 0.76 | 0.50 | 0.33 | 0.30 | 0.53 | 0.33-1.00 | 0.34 | |
| [sh_retry](tasks/27-small-sh_retry.md) | 0.81 | 0.00 | 0.33 | 0.62 | 0.67 | 0.00-1.00 | 0.38 | |
| [sh_rotate](tasks/28-small-sh_rotate.md) | 0.71 | 1.00 | 1.00 | 0.64 | 0.70 | 0.33-1.00 | 0.27 | |
| [sh_wordfreq](tasks/29-small-sh_wordfreq.md) | 0.97 | 1.00 | 1.00 | 0.52 | 0.77 | 0.67-1.00 | 0.32 | |

- The llama.cpp Q2 column is DeepSeek alone only (no second look), so it is not a quantization comparison; the
  confound run gives the KT FP8 solo column to set against it. Tasks where it differs most from the KT setups:
  py_e_duration and sh_retry (0.00 vs 0.82, 0.81), py_apply_patch, py_expr_eval, kt_fix_money (0.50 vs 0.88-1.00).
- Canary (29 tasks): ranked by the spread of the per-setup rates over the 13 DeepSeek setups, then over all setups.
  Top 6 / 8 / 10 give Spearman 0.80 / 0.92 / 0.93 against the full 29 over the DeepSeek setups (0.79 / 0.91 / 0.95
  over all 25). Proposed: the top 8 (above) plus kt_fix_money = 9 tasks, about a third of a full run. Use it to catch a
  broken build or prompt in an hour, never to rank setups; it was chosen on the data it is checked against.

### Per-task discrimination, 12 joined tasks

Only DeepSeek KT setups have 2 or more joined seeds (5 setups, 10 runs). No task is solved by every setup in every
seed; [sh_ops](tasks/35-joined-sh_ops.md) is solved least (0.10), then [sh_files](tasks/40-joined-sh_files.md) (0.20) and [sh_log_report](tasks/34-joined-sh_log_report.md) (0.40). Most spread: sh_log_report and
[sh_net](tasks/41-joined-sh_net.md) (0.49), [py_release](tasks/32-joined-py_release.md) and [py_table](tasks/39-joined-py_table.md) (0.32). With 12 tasks and 2 seeds per setup there is no subset worth calling a canary: the whole set is the
quick check.

| task | DeepSeek KT, mean over setups | setups min-max |
|---|---|---|
| [kt_booking](tasks/36-joined-kt_booking.md) | 0.60 | 0.50-1.00 |
| [kt_cache_render](tasks/30-joined-kt_cache_render.md) | 0.90 | 0.50-1.00 |
| [py_build](tasks/37-joined-py_build.md) | 0.90 | 0.50-1.00 |
| [py_patcher](tasks/31-joined-py_patcher.md) | 0.40 | 0.00-0.50 |
| [py_release](tasks/32-joined-py_release.md) | 0.50 | 0.00-1.00 |
| [py_scheduler](tasks/33-joined-py_scheduler.md) | 0.80 | 0.50-1.00 |
| [py_splitter](tasks/38-joined-py_splitter.md) | 0.70 | 0.50-1.00 |
| [py_table](tasks/39-joined-py_table.md) | 0.50 | 0.00-1.00 |
| [sh_files](tasks/40-joined-sh_files.md) | 0.20 | 0.00-0.50 |
| [sh_log_report](tasks/34-joined-sh_log_report.md) | 0.40 | 0.00-1.00 |
| [sh_net](tasks/41-joined-sh_net.md) | 0.60 | 0.00-1.00 |
| [sh_ops](tasks/35-joined-sh_ops.md) | 0.10 | 0.00-0.50 |

### Escalation simulation

Every pairing of a stored Qwen3.8 + compile gate seed (3) with a stored DS + Qwen3.8 review seed: a task Qwen solves
costs Qwen's time; a task it fails costs Qwen's time plus the DeepSeek run's time on it and takes the DeepSeek run's
outcome (fresh start, Qwen's attempts not shown). Quality: the better of the two runs on an escalated task.

| escalation to | pairings | pass@2 (range) | quality | min per run | min per solved | tasks escalated | default alone: pass@2 / quality / min per run / min per solved |
|---|---|---|---|---|---|---|---|
| DS + Qwen3.8 review, no FF | 9 | 27.7 (26-29) | 0.994 | 182 | 6.6 | 11.7 | 27.0 / 0.989 / 256 / 9.5 |
| DS + Qwen3.8 review, compile gate | 6 | 27.8 (27-29) | 0.994 | 201 | 7.2 | 11.7 | 27.0 / 0.984 / 321 / 11.9 |

Caveats, in order of weight:
1. The trigger is the hidden tests, an oracle. In a session the trigger is a test the user or the task supplies, a
   failed build, or the writer giving up. With the compile gate as the only trigger escalation would almost never fire
   (the gate caught 12 attempts in 3 seeds of 29 tasks, and 7 of those then passed after the fix). Experiment 8 (given tests) measures the
   realistic trigger: how many of Qwen's wrong files fail the given tests.
2. Seeds are paired as if independent; DeepSeek times come from runs that shared KT, so the time saving is rough.
3. The escalated DeepSeek run starts fresh. Passing Qwen's failure along might help or anchor; not measured.

Readout: worth a real run only after experiment 8, as "Qwen3.8 + gate, escalate when the given tests fail". If it
holds, it is the cheapest row within noise of the best (11.7 of 29 tasks reach DeepSeek, the rest finish on one 4090).

## The confound run (`solo`)

DeepSeek alone on KT FP8, no FF, `--attempts 3`, 29 tasks, seeds 1-3; the same flags as the DeepSeek review runs
(temperature 1.0, top-p 1.0, thinking off, max tokens 32768). Joined tasks: not needed (already on KT FP8, no FF, 2
seeds). After it: `config_study.py vs-solo 'ds-kt|solo|off'` recomputes every "vs DeepSeek alone" column against
it; pair_matrix.py gets the KT solo setup as a second reference row (the llama.cpp Q2 row stays, labelled as such).

Expectation: KT FP8 solo pass@2 24-26 and quality 0.94-0.96 (the 2-bit build costs 0-1.5 tasks); the second look's
net gain shrinks from +4.0 [+1.3, +7.0] to about +2 to +3.

Decision rule:
- The review's net interval against KT solo excludes 0: the headline stands, restated against the KT row.
- It includes 0 but the point estimate is >= +1.5: "the second look helps by about N tasks, not significant in 3
  seeds"; experiment 1 decides whether the reviewer GPU is needed.
- Point estimate < +1: the second look is not shown to help on the 29 tasks; the joined-task result (engine-matched,
  solo last at 5 and 5 of 12) carries the recommendation alone.
- KT solo vs llama.cpp Q2 solo: reported as what the 2-bit build costs a writer, with its paired interval (2 Q2 seeds
  with per-task data, 3 KT seeds).

Result (Dec 6, 05:03; seeds 1-3 pass@2 21, 23, 23, pass@1 19, 16, 15, quality 0.920, pass^3 17): below the
expectation. Q2 vs KT solo net +0.7 [-3.0, +4.3], so the 2-bit build costs nothing measurable. First rule applies:
DS + Qwen3.8 review net +4.7 [+2.0, +7.3] * (was +4.0 against Q2), DS + DeepSeek review +4.0 [+1.0, +7.3] *, and
both DS pairs and the Qwen3.8 tests-first pair now exclude 0. The second look's gain grew instead of shrinking; the
headline stands, restated against the KT row in [pair-eval-winners.md](pair-eval-winners.md). Full table:
`llm/results/config-study/vs-solo-ds-kt.txt`.

## Experiments: expectations and decision rules (written Dec 1, before the runs)

Thresholds use the noise measured so far: quality moves 0.02-0.04 between seeds on the 29 tasks, pass@2 by up to 3;
a 12-task joined seed moves by up to 4. A gain counts only when attempts it changed can be named (a review that
named the defect, a third attempt that passed, a dropped test file).

### 1. Placebo review (`placebo`)

DeepSeek writes; instead of a reviewer, every reviewed attempt gets "A reviewer found problems. Re-check the file
against the task and resubmit the complete file." inside the same revision message the real review uses
(`--review-placebo`). 29 tasks s1-3, joined s1-2. Compared with DS + Qwen3.8 review (3 no-FF seeds, plus the 2
compile seeds where the gate never fired) and the KT solo row.

- Expectation: placebo between solo and review, about half the review's gain; on attempts where the real review said
  OK (no revision) placebo forces a rewrite that sometimes breaks a passing file.
- Placebo within 1 task (pass@2 mean) and 0.01 quality of real review, and above KT solo: the second look, not the
  reviewer model, carries the gain; the recommended review becomes a self re-check (no reviewer GPU), pending a timing
  run.
- Placebo level with KT solo: the reviewer's content matters; keep the reviewer and run experiment 4.
- Placebo below KT solo: forced rewrites hurt; report which passing first drafts it broke.
- In between: "partly the second look"; no change to the default.

Interim result (seeds 1-2, Dec 6): pass@2 25 and 27 (mean 26.0), pass@1 20 and 20, quality 0.968 / 0.966. Against
KT solo +3.7 [+0.2, +7.3] *; against DS + Qwen3.8 review -1.0 [-2.8, +0.7] tasks and quality -0.6 [-1.4, -0.1] *
(0.967 vs 0.988). Within 1 task of the review but 0.02 quality below it, so the "in between" rule applies for now:
mostly the second look itself (~80% of the review's +4.7), the reviewer's text adds ~1 task and ~0.02 quality. Not yet
checked: passing first drafts that the forced rewrite broke. Time: 18.1 min per solved task, which isn't comparable
because the lane shared KT with two others. Final call after seed 3 (the joined runs are a separate check).

### 2. A third try vs a review (in `solo`)

From the confound run: pass@3 and the time of attempts 1-3, against DS + Qwen3.8 review's pass@2 and time.
- Expectation: pass@3 25.5-27 at about 1.1x the solo time, level with the review within noise and cheaper.
- Rule: pass@3 >= review's pass@2 - 1 at lower min per solved task: "retry on test failure" is the stronger baseline
  and the review must beat it at equal time to stay; otherwise the review stays.

Result (Dec 6): solo pass@3 25 / 26 / 26 (25.7), against DS + Qwen3.8 review's pass@2 27.0: paired -1.3 [-3.0, +0.3]
tasks. Time of attempts 1-3: 10.6 min per solved task vs the review's 9.5 (both on a shared KT, so noisy). 25.7 is
below the 26.0 bar and costs no less: **the review stays**. pass@3 lands inside the expected 25.5-27, but the third
try doesn't save time.

### 3. Review only after failed tests, V1 (`v1`, replay)

Attempt 1 replayed from each solo seed (same code, re-tested); on a failure the Qwen3.8 reviewer sees the code and the
test output and its verdict goes into the retry message (`--review-when test-fail --replay-first`). Paired against the
solo seed's own attempt 2 on the same first attempts.
- Expectation: +0.5 to +1.5 tasks over the plain retry, at ~1 min of review per failing task.
- Rule: >= +1 with named fixes, summed over 3 seeds: V1 becomes the cheap option (review only when tests exist and
  fail); < +1: dropped, the retry message alone is enough.

Result (Dec 6, 3 seeds): pass@2 22 / 25 / 23 against the solo seeds' own retries 21 / 23 / 23: +3 summed, paired
+1.0 [-2.0, +4.0]. Gained 10 task-seeds, lost 7. Nearly every gain is a named fix in `review_after_tests`. [sh_retry](tasks/27-small-sh_retry.md) in
all three seeds ("getopts stops at the first non-option, `--` never consumed": the solo retry never found this). Also
[py_e_duration](tasks/09-small-py_e_duration.md) (concatenated `1h30m`), [py_e_logstats](tasks/12-small-py_e_logstats.md) (strip() empties a spaces-only message), [py_semver_range](tasks/18-small-py_semver_range.md) (`~>`
accepted), [sh_csv_col](tasks/22-small-sh_csv_col.md) (empty field flushed), [py_expr_eval](tasks/13-small-py_expr_eval.md) (`||` doesn't short-circuit), [sh_access_log](tasks/21-small-sh_access_log.md) (mawk syntax
error). The [sh_rotate](tasks/28-small-sh_rotate.md) verdict was muddled. The 7 losses are tasks the solo retry happened to solve and V1's didn't
(py_e_duration lost in s2 and s3 after being gained in s1). That's temperature-1.0 retry noise, not the review's
doing. Cost: ~15-20 s of Qwen3.8 per failing task.
Rule: >= +1 with named fixes, so **V1 is kept as the cheap option** (review only when tests exist and fail). The gain
is ~1 task and not significant over 3 seeds; it is a cheap add-on to retry, not a replacement for the full review (+4.7).

### 4. IQ3_S as the reviewer

DS + Qwen3.8 GSQ-RCO IQ3_S review + compile gate, 3 seeds, 29 tasks (model file already in llm/models/burnish, 11.8
GB). Needs a llama-server on a free GPU; at 18:15 the 4090s were taken (GPU 0 KT, GPU 2 Qwen3.8
Q6_K, GPU 3 a 20 GB llama-server on port 34361 that this study did not start), so the proposal is the 3090 Ti (GPU 1):
fine for quality, not for timing.
- Expectation: within noise of the Q6_K reviewer (pass@2 26-28, quality 0.975-0.99).
- Rule: within 1 task and 0.015 quality: the reviewer needs 12 GB, not 22 GB (one 4090 holds reviewer + more).

### 5. Best setup without DeepSeek (`q8tdd`)

Qwen3.8 navigating Qwen3.8, tests first + compile gate + rules2 (`--driver-system-extra`), and the same with
`--nav-tests-keep run` (the navigator's tests are dropped, and the driver told so, when they print no k/n result on
the first draft that passes the gate). 3 seeds each, 29 tasks. Baselines: tests first alone 21.7 / 17.0 / 0.940;
Qwen3.8 + gate + rules2 17.7 / 13.3 / 0.886.
- Expectation: 22-24 pass@2, pass@1 18-20; the tests-kept-if-run variant +0 to +1 (most broken test files are wrong,
  not unrunnable: 6-7 of 29 pass the reference per seed).
- Rule: the better of the two becomes the one-4090 row if it beats tests first alone by >= 1.5 pass@2 or 0.02
  quality; otherwise tests first alone stays (simpler).

### 6. Long context

`--context-pad 20000 / 40000 --pad-dir llm/engines/alt/xolotl/src` (xolotl at 2cbded3: C++/CUDA source, unrelated to
the tasks, same filler in every run). 12 joined tasks. Builds: DeepSeek KT FP8; Qwen3.8 UD-Q6_K and GSQ-RCO IQ3_S
(both with q8_0 KV, as served); DeepSeek llama.cpp Q2 only if the owner wants it (it needs KT stopped: one DeepSeek
server at a time, ~400 GB RAM each). Qwen3.8 has no joined baseline at all: padding 0 runs first for both Qwen builds.
- Expectation: DeepSeek KT FP8 loses 0-1 of 12 at 40k; Qwen3.8 Q6_K 1-2; IQ3_S 2-3.
- Rule: a build that loses >= 3 of 12 (2-seed mean) at 40k, or quality 0.05+, is not recommended for OpenCode
  sessions (a turn starts at ~14.5k); for Qwen, a q8_0 KV loss triggers one f16-KV point before blaming the weights.

### 7. Sampling (`q8temp`, `thinkretry`)

Qwen3.8 alone + compile gate at temperature 0.3 and 1.0 (0.7 is the stored 3 seeds), 3 seeds each; then two points
on the DeepSeek writer (proposed: 0.6, and 0.3 only if 0.6 moves the spread); thinking on the retry only
(`--think-retry`, replay of the solo seeds' attempt 1, so paired).
- Expectation: Qwen3.8 T 0.3 same mean as 0.7 and a smaller seed spread; T 1.0 lower. Thinking retry +0.5 to +1 for
  DeepSeek at 2-3x the retry's time.
- Rule: a temperature that keeps the mean and halves the pass@2 spread over 3 seeds becomes the default (it makes
  every later comparison cheaper); thinking retry kept only with >= +1 and named fixes.

### 8. Given and hidden tests (needs code)

Each task's tests split into given (shown, and run by the harness before scoring, the failure going back to the
writer as a check) and hidden (score). Plan: a `given` list per task in task.toml (test names for Python, check names
for bash and Kotlin), with the reference passing both halves and every planted bug caught by the hidden half; a
`--given-tests` flag that runs only the given half as an FF stage. Solo and review on the joined tasks, 2 seeds.
- Expectation: solo gains most (it gets real failures before scoring); review's gain over solo halves; escalation's
  trigger fires on 60-80% of Qwen's wrong files.
- Rule: if the review's gain over solo falls below 1 of 12 with given tests, the recommendation for a repo with tests
  becomes "run the tests, retry", with review optional.

### 9. OpenCode (needs diagnosis first)

eval_opencode.py stopped at 0 of 4 builds and was never diagnosed. First a CPU-only pass over its logs and one task by
hand, recording why each build fails (tool call format, file path, timeout, harness). Only then the 12 joined tasks
with and without the devbox plugin (gate + Qwen3.8 review), 1 seed each.

### Alongside

- More joined tasks: grow from 12 toward 40, built and checked like tasks-joined2 (reference passes; every planted
  behaviour-changing bug is caught), with at least 4 more Kotlin tasks. Authoring is CPU work; each new task costs about
  40 min per DeepSeek seed.
- One dedicated timing run per finalist (nothing else on KT), and a fixed 10-turn OpenCode script per engine to time
  prefill (the session bottleneck).

## Proposed queue (needs the owner's go after `solo` and `placebo`)

ETAs from the stored runs (DeepSeek on KT shared by two lanes runs ~1.3-1.5x slower per lane). GPU-hours are wall
hours of the serving GPU.

| order | lane / run | needs | runs | ETA | GPU |
|---|---|---|---|---|---|
| 1 | `solo` (confound + exp 2) | KT | 3 | ~9 h | KT |
| 1 | `placebo` (exp 1) | KT | 3 + 2 joined | ~12 h + ~16 h | KT, parallel with `solo` |
| 2 | `v1` (exp 3, replay) | KT + Qwen3.8 | 3 | ~2 h | KT + GPU 2 |
| 2 | `thinkretry` (exp 7, replay) | KT | 3 | ~4 h | KT |
| 2 | `q8temp` (exp 7) | Qwen3.8 | 6 | ~5 h | GPU 2 |
| 3 | exp 4 IQ3_S reviewer | KT + IQ3_S server on GPU 1 | 3 | ~12 h | KT + GPU 1 |
| 3 | `q8tdd` (exp 5) | Qwen3.8 | 6 | ~21 h | GPU 2 |
| 4 | exp 6 Qwen3.8 Q6_K + IQ3_S, pad 0 / 20k / 40k, joined | Qwen3.8 | 12 | ~14 h | GPU 2 + GPU 1 |
| 4 | exp 6 DeepSeek KT FP8, pad 20k / 40k, joined | KT | 4 | ~20 h | KT |
| 5 | exp 7 DeepSeek writer at T 0.6 (DS + Qwen3.8 review + gate) | KT + Qwen3.8 | 3 | ~12 h | KT |
| 5 | exp 8 given tests (after the task split) | KT + Qwen3.8 | 4 | ~24 h | KT |
| 6 | timing runs, 3 finalists | KT alone | 3 | ~12 h | KT |
| — | exp 6 DeepSeek llama.cpp Q2 | Q2 server, KT stopped | 3 | ~18 h + swap | KT host |
| — | exp 9 OpenCode | after diagnosis | 2 | ~10-16 h | KT |

KT-bound total after the first two lanes: ~106 h without the dashed rows, ~140 h with them; the Qwen-only lanes
run beside KT. To stay near 5 days of GPU time, drop first: exp 6 on llama.cpp Q2 (a retired build, 18 h plus a server
swap), then the second DeepSeek temperature point, then exp 9 until its diagnosis says the loop works.

## Harness changes (opt-in, the default protocol is unchanged)

burnish eval/coding/run_coding_eval.py:
- `--review-placebo`: the fixed placebo text replaces the reviewer's verdict (no reviewer call).
- `--review-when test-fail`: no review before the tests; after a failed attempt the reviewer sees code and test output.
- `--replay-first RESULT_JSON`: attempt 1 is taken from a stored solo run (re-tested on the current tests).
- `--context-pad TOKENS --pad-dir DIR`: unrelated text in front of the task; `prompt_tokens` recorded per attempt.
- `--think-retry`: thinking on for the first writer call of attempts 2+ (both template keys).
- `--meta KEY=VALUE`; every run records `meta` with the start time, the servers' model path / build / quantization /
  KV dtype as the server reports them, and each resume.
- Resume: results/<label>.partial.json after each task; a rerun with the same label and args resumes, other args are
  refused.

stack/scripts/eval_pair.py: `--driver-system-extra`, `--nav-tests-keep run`, `--meta` and the same `meta` record.
stack/scripts/config-study-queue.sh: the lanes above; skips finished runs, resumes partial ones, starts telemetry.sh
if it is not running. Results: burnish results/ (solo/review) and LLM_ROOT/results/config-study/ (pairs, queue
logs); copied to [results/config-study/](../results/config-study/) when the study ends.

Checked without a model: each flag against a local stub server (placebo text in the revision turn, ~2k-token padding,
thinking keys only on attempt 2, replay re-tests attempt 1 and reviews only after the failure, a crashed run resumes
and records it, other args refused, broken navigator tests dropped with the reason recorded). Not yet run against the
real servers.

## Claims this work changes

| where | old | new |
|---|---|---|
| ff-study.md finding 7 | Qwen3.8 off moved 13 → 16 → 13 pass@2 | 15 → 16 → 13 (the Step 2 table was right) |
| proposal / winners "vs DeepSeek alone" | the headline gain mixes practice with engine and quantization on both task sets | only on the 29 tasks; the joined solo runs were already KT FP8, no FF |

| winners "vs DeepSeek alone" (all rows) | against llama.cpp Q2 solo, seeds 2-3 | against KT FP8 solo, seeds 1-3; DS + Qwen3.8 review +4.0 [+1.3, +7.0] → +4.7 [+2.0, +7.3]; 5 DeepSeek-writer setups now exclude 0 (commit 17edebe) |
| proposal: KT FP8 solo beats the 2-bit build by 0-1.5 tasks | expected | not seen: Q2 vs KT solo +0.7 [-3.0, +4.3] |
| "a second look" = the reviewer's findings | implied | interim (placebo 2 seeds): ~80% of the gain is the second pass itself |

More rows follow the runs (the tier table).

## Still running / handoff

State 2026-12-06 09:15. Branch `claude/config-study`, PR #19 (body has "Results so far"). Worktree:
`llm/worktrees/config-study`. The container has no push credentials: push with the devbox-gh bridge's `push` tool
(detach the worktree first, since the bridge doesn't see a branch checked out in a worktree:
`git checkout --detach; push; git checkout claude/config-study`). Edit the PR body with its `update_pr` tool.

Running on the host, started by `config-study-overnight.sh v1` (Dec 5 15:25; it was started twice 25 s apart, but
only one queue runs):
- `placebo`: s3 (started ~07:10), then joined-s1, joined2-s1, joined-s2, joined2-s2. About 8 h per run on a shared KT,
  so it ends around Mon Dec 7 evening. The owner may drop the joined runs.
- `v1`: done 09:17. The launcher starts no more lanes (only `v1` was given), so KT now runs only `placebo`.

Logs: `llm/results/config-study/overnight.log`, `queue-<lane>.log` (one line per task, a summary and `wrote <file>`
per run). Results: `~/burnish/eval/coding/results/*-kt-{solo-a3,placebo,replay-v1}-s*.json`.

Next steps:
1. (done) V1: experiment 3 answered.
2. When `placebo` s3 is done: `config_study.py vs-solo 'ds-kt|solo|off'` (rplacebo row) plus a paired comparison
   with `ds-kt|rq8|off`. Apply the experiment 1 rule, and count the passing first drafts the placebo rewrite broke
   (attempt 1 `review` = placebo text, `passed` false after a revision). Update At a glance row 1, the winners'
   placebo bullet and the PR body.
3. Joined placebo runs: compare with the joined DS + review and solo rows (`config_study.py runs`, set joined).
4. Owner's go needed for the rest of the queue (`thinkretry`, `q8temp`, IQ3_S reviewer, `q8tdd`, long context,
   sampling, given tests). Start with `config-study-queue.sh <lane>` on the host, or the overnight launcher with
   lanes after solo.
5. Telegram progress reports (every 30 min, devbox bot, `llm_coder` topic) come from a Copilot session script.
   They stop when that session ends.
