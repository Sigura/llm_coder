# Fast feedback (FF) study: results and findings (Nov 26 - Dec 1)

Files: [pair-eval-winners.md](pair-eval-winners.md) (winners), [pair-eval-report.md](pair-eval-report.md) (matrix,
joined tasks, practices), this file (FF). Final, 2026-12-01 15:00: all planned runs are done;
the outcomes are checked against the expectations written before them ("Open questions and expectations").

### Later runs (checked Dec 13)

The gate was on only in this study's runs. All later burnish runs (Dec 5 on: config study, rounds study, A1-B3,
pilot) had it off; none used writer rules or smoke. The devbox no longer gives them to OpenCode (Dec 13).

## Summary

- **Turn the compile gate on for every writer.** bash -n (+ shellcheck -S error), python -m py_compile (+ import),
  kotlinc; on failure the writer gets the error and up to 2 fix turns before the tests. Qwen3.8 alone: +2.7 tasks of
  29 on every seed (net [95% CI] +2.7 [+1.0, +4.3]), never loses a task, +4% time. No false alarms: every reference
  solution passes it.
- **The smoke run is not worth its time (smoke off confirmed).** A run of one example the writer plans itself adds
  +0.3 tasks over the gate on Qwen3.8 at 1.6x the gate's time. On the default coder (DS + Qwen3.8 review) 3 seeds give
  19.3 / 26.3 / 0.970 vs no FF 19.7 / 27.0 / 0.988 at 1.45x the time, and its rewrites lose tasks every no-FF seed
  solves ([py_shell_split](tasks/19-small-py_shell_split.md), [sh_rotate](tasks/28-small-sh_rotate.md)). On the DS>DS pair +1.3 tasks at 1.8x the time, about 0.3 of it from FF. The
  writer's own expected output is unreliable: most smoke catches end in a "fix" toward a wrong expectation or are
  false alarms.
- **Prevent the two big error classes in the prompt, check in the harness.** An apostrophe inside a single-quoted awk
  program causes 43% of Qwen's bash syntax errors; Kotlin fails on `\f`, missing imports and nullability. Two rules in
  the system prompt give the best first-attempt score (13.3 vs 11.0 of 29) at the gate's cost, but the seeds disagree.
- **Never tell a tool-less model to check its work.** "Before replying, check the file as bash -n / py_compile /
  kotlinc would" made Qwen3.8 answer with made-up tool calls instead of the file (pass@2 18 → 8).
- **FF does not change the winner.** DeepSeek + Qwen3.8 review stays the default, with the compile gate on: it fired
  on 0 of 79 attempts after the review (2 seeds, 18.5 / 27.0 / 0.984 vs no FF 0.988, inside seed noise) and costs
  nothing when it does not fire. Gating the draft before the review as well (compile-br) fired on 1 of 41 drafts and
  decided 1 task: keep the gate after the revision only. Smoke's seed-1 0.997 was seed noise (seeds 2-3: 0.969,
  0.946).
- **Single-seed joined-task results are noise-bound.** DS + DeepSeek review solved 5 of 12 joined tasks without FF and
  11 with FF, although FF changed only 2 attempts; a second no-FF seed then solved 9. The same setup moves by up to 4 of
  12 between seeds, so on the joined tasks only FF-changed attempts that then passed count as FF's effect.
- **A judge does not make smoke safe.** A judge call on each smoke mismatch ("is the code or the expectation wrong?")
  cuts the rewrites (failed checks 10 vs 20 on the pair, 14 vs 20-43 on the default) and the time (1.17x no FF vs
  1.45x for smoke on the default), but its "expectation wrong" verdicts were right on 5 of 7 (pair) and 4 of 10
  (default); on the default it waved through three failing attempts on tasks every no-FF seed solves. Judged smoke
  22 / 26 / 0.981 stays below no FF 0.988, so it is dropped with smoke.

### At a glance

tg = single-stream decode of the writer, tok/s (DeepSeek on KT shares two slots with other runs, about 12 tok/s each
when both are busy). min/task = eval wall time / tasks in the run, all attempts included. DeepSeek runs shared KT with
another run most of the time, so their times are pessimistic and noisy.

Best setup per practice, 29 tasks, 3 seeds, no FF ([pair-eval-winners.md](pair-eval-winners.md)):

| practice | best setup | quality | pass@2 | pass@1 | min per solved task | min/task | writer tg |
|---|---|---|---|---|---|---|---|
| solo + reviewer | DeepSeek + Qwen3.8 review | **0.988** | **27.0** | 19.7 | 9.5 | 8.8 | 18–20 (KT) |
| pair | nav DS + driver DS | 0.971 | 25.7 | 19.7 | 10.1 | 9.0 | 18–20 (KT) |
| pair, tests first | nav Qwen3.8 + driver DS | 0.966 | 26.0 | **21.3** | 18.6 | 16.7 | 18–20 (KT) |
| pair, keep the pre-review file | nav DS + driver DS | 0.965 | 25.3 | 18.7 | 12.7 | 11.1 | 18–20 (KT) |
| solo | DeepSeek alone | 0.938 | 24.7 | 19.0 | 6.6 | 5.6 | 14.1–14.5 (llama.cpp) |
| best Qwen-only | nav Qwen3.8 + driver Qwen3.8, tests first | 0.940 | 21.7 | 17.0 | 9.8 | 7.3 | 31–35 |
| solo, small writer | Qwen3.8 alone | 0.825 | 15.7 | 9.0 | 2.7 | 1.5 | 31–35 |

FF practices, 29 tasks, pass@1 / pass@2 / quality (* = the 95% CI of the net gain over off excludes 0); "fixes
passed" = FF-changed attempts that then passed the hidden tests:

| writer setup | FF | result | min/task | no FF | min/task, no FF | fixes passed | readout |
|---|---|---|---|---|---|---|---|
| Qwen3.8 alone, 3 seeds | compile gate | 11.0 / 17.3 / 0.864, net +2.7 * | 1.7 | 9.0 / 14.7 / 0.821 | 1.6 | 7 of 12 caught | real gain, never loses a task |
| Qwen3.8 alone, 3 seeds | smoke | 11.3 / 17.7 / 0.891, net +3.0 * | 2.6 | 9.0 / 14.7 / 0.821 | 1.6 | 11 of 56 caught | +0.3 over the gate at 1.6x its time |
| Qwen3.8 alone, 3 seeds | compile gate + rules2 | 13.3 / 17.7 / 0.886, net +3.0 | 1.5 | 9.0 / 14.7 / 0.821 | 1.6 | 5 of 12 caught | best pass@1, seeds disagree |
| DS + Qwen3.8 review, 3 seeds | smoke | 19.3 / 26.3 / 0.970 | 12.8 | 19.7 / 27.0 / 0.988 (mean) | 8.8 | 2 (s1), 0 (s2), 3 (s3) | below no FF at 1.45x the time: smoke off |
| DS + Qwen3.8 review, seed 1 | smoke-judged | 22 / 26 / 0.981 | 10.3 | 19.7 / 27.0 / 0.988 (mean) | 8.8 | 5 | cheaper than smoke (14 failed checks vs 20-43), still below no FF; judge right on 4 of 10 |
| DS + Qwen3.8 review, seed 1 | compile gate on the draft too (compile-br) | 17 / 23 / 0.949 | 6.2 | 19.7 / 27.0 / 0.988 (mean) | 8.8 | 1 (draft gate fired 1 of 41) | decided 1 task; the 6 losses had no gate fire: noise |
| DS + Qwen3.8 review, 2 seeds | compile gate | 18.5 / 27.0 / 0.984 | 11.1 | 19.7 / 27.0 / 0.988 (mean) | 8.8 | 0 (fired 0 of 40, 0 of 39) | no-op on DeepSeek |
| DS + Qwen3.8 review, seed 1 | compile gate + rules2 | 20 / 23 / 0.953 | 9.8 | 19.7 / 27.0 / 0.988 (mean) | 8.8 | 0 (fired 0 of 38) | worse; rules stay Qwen-only |
| DS + Qwen3.8 review, seed 1 | review only on FF fail | 21 / 27 / 0.981 | 9.6 | 19.7 / 27.0 / 0.988 (mean) | 8.8 | — | cheaper, loses the review's value |
| DS>DS pair, 3 seeds | smoke | 20.3 / 27.0 / 0.980 | 16.3 | 19.7 / 25.7 / 0.971 (mean) | 9.0 | 1 (s1), 2 (s2), 2 (s3) | +1.3 at 1.8x the time; about 0.3 of it from FF |
| DS>DS pair, seed 1 | smoke-judged | 19 / 26 / 0.977 | 16.5 | 19.7 / 25.7 / 0.971 (mean) | 9.0 | 3 | half the failed checks of smoke s1 (10 vs 20) |
| DS>DS pair, 2 seeds | compile gate | 18.5 / 23.0 / 0.946 | 10.6 | 19.7 / 25.7 / 0.971 (mean) | 9.0 | 0 (s1, fired 0), 1 (s2, fired 1) | near no-op; the loss is seed noise |
| Qwen3.8 + DeepSeek review, seed 1 | smoke | 17 / 24 / 0.962 | 5.4 | 12.3 / 20.3 / 0.902 (mean) | 5.6 | — | helps the small writer, 1 solve from FF |
| DeepSeek alone, seed 1 | smoke | 21 / 25 / 0.973 | 12.7 | 19.0 / 24.7 / 0.938 (mean) | 5.5 | — | 2.3x the time |

The compile-gate run on DS + Qwen3.8 review fired on 0 of 40 attempts, so its extra time most likely comes from
sharing KT with the other lanes, not from the gate.

The 12 joined tasks, pass@2 pooled over joined + joined2 ("from FF" = FF-changed attempts that then passed). Rescored
twice on Dec 9 after five test fixes ([joined-failures.md](joined-failures.md), "Second rescore"); this file's
joined-task numbers all use the rescored files:

| setup | no FF s1 | FF s1 | from FF | no FF s2 | FF s2 | min/task, no FF s1 | min/task, FF s1 |
|---|---|---|---|---|---|---|---|
| DS + Qwen3.8 review | 7 | **11** | 2 | 5 | not run | 41.0 | 46.5 |
| DS + Qwen3.8 review, compile gate only | 7 | 8 | 0 | 5 | 7 (0 from FF) | 41.0 | 35.9 |
| DS + DeepSeek review | 5 | **11** | 2 | 9 | not run | 32.3 | 44.9 |
| nav DS + driver DS (pair) | 9 | 9 | 1 | 6 | not run | 44.8 | 55.8 |
| DeepSeek alone | 5 | 5 | — | 5 | not run | 19.6 | 36.4 |

## What FF is

After each draft (and after review, if the setup has one) the harness runs checks that cannot leak the hidden tests and
hands a failure back to the writer, up to `--feedback-rounds` (2) fix turns, before the hidden tests score the attempt.

| level | flag | checks |
|---|---|---|
| off | `--feedback off` | none (the original protocol) |
| compile (FF0) | `--feedback compile` | Python: py_compile, then `import` of the module; bash: bash -n, then shellcheck -S error; Kotlin: kotlinc |
| smoke (FF1) | `--feedback smoke` | compile, then one example run: in a separate call the writer is shown the task and its file and answers with one shell command, the expected stdout and exit code; the harness runs it in an empty dir and compares stdout ignoring whitespace (Kotlin: compile only) |
| smoke-judged | `--feedback smoke-judged` | smoke, but on a mismatch a separate call of the writer model decides from the task text whether the code or the predicted output is wrong; only a code-wrong verdict goes back as a fix turn (recorded as `judge: expectation wrong` otherwise) |
| review on FF fail | `--review-when ff-fail` | no review up front; the reviewer runs only when a check fails and also sees the failure |
| rules | `--system-extra FILE` | text appended to the writer's system prompt (stack/eval/writer-rules2.txt) |

Code: burnish eval/coding/run_coding_eval.py (branch feat/coding-eval-review: 4138da0, ddc4a7d, ad09d39, b2581de; smoke-judged d88dccf),
stack/scripts/eval_pair.py `--feedback` (the driver plans the smoke example and gets the failures). Records: each
attempt's `feedback` list (stage, ok, output). Launchers: one-off queue scripts (tmp_ff_replay.py, tmp_ff_q8.sh,
tmp_ff_q8_rules2.sh, tmp_ff_ds.sh, tmp_ff_combo.sh, tmp_ff_next.sh, tmp_ff_smoke.sh), deleted after the study; each
run's flags are in its result file. Results: burnish results/*-ff-*.json
(since Nov 28 21:50 in the worktree LLM_ROOT/burnish-ff on feat/coding-eval-review; committed in burnish 4cbba83),
LLM_ROOT/results/ff-study/ (pair FF results and the queue logs; copy in [results/ff-study/](../results/ff-study/)).

## Step 1: offline replay (ceiling)

2,054 distinct failing attempts from all stored runs (29 tasks and both joined sets, every writer) run through the gate,
no model calls. Awk syntax errors pass bash -n but show on any run, so they are counted apart.

| failing attempts | n | caught by gate | + awk syntax on a run | share |
|---|---|---|---|---|
| Kotlin | 188 | 108 | — | 57% |
| bash | 720 | 116 | 38 | 21% |
| Python | 1,146 | 20 | — | 2% |
| DeepSeek writer | 360 | 15 | 7 | 6% |
| Qwen3.8 writer | 716 | 94 | 10 | 15% |
| Qwen3.6 MTP writer | 547 | 83 | 14 | 18% |
| all | 2,054 | 244 | 38 | 14% |

186 of the 244 catches were first attempts. Python failures are 85% wrong answers, which no gate can catch.

## Step 2: Qwen3.8 alone, 29 tasks, 3 seeds

Fresh no-FF baseline in the same session. pass@1 / pass@2 / quality (hidden-test share of the better attempt).

| setup | seed 1 | seed 2 | seed 3 | mean pass@1 | mean pass@2 | mean quality | min per run |
|---|---|---|---|---|---|---|---|
| off | 13 / 15 / 0.803 | 9 / 16 / 0.903 | 5 / 13 / 0.758 | 9.0 | 14.7 | 0.821 | 46 |
| compile | 15 / 18 / 0.862 | 10 / 18 / 0.919 | 8 / 16 / 0.813 | 11.0 | 17.3 | 0.864 | 48 |
| smoke | 14 / 20 / 0.900 | 12 / 18 / 0.916 | 8 / 15 / 0.857 | 11.3 | **17.7** | **0.891** | 75 |
| compile + rules2 | 10 / 15 / 0.860 | 15 / 19 / 0.897 | 15 / 19 / 0.902 | **13.3** | **17.7** | 0.886 | 44 |
| compile + rules v1 (stopped) | 4 / 8 / 0.609 | — | — | | | | 46 |

Paired per task against off (solve rate over 3 seeds, summed; net [95% bootstrap CI over tasks]):

| setup | tasks gained / lost | net |
|---|---|---|
| compile | +2.7 / −0.0 | +2.7 [+1.0, +4.3] |
| smoke | +3.7 / −0.7 | +3.0 [+0.3, +6.0] |
| compile + rules2 | +4.7 / −1.7 | +3.0 [+0.0, +6.0] |

What the checks did (3 seeds; attempts whose first check failed → fixed → then passed the hidden tests):

| setup | caught | fixed | then passed |
|---|---|---|---|
| compile | 12 | 12 | 7 |
| smoke | 56 | 29 | 11 |
| compile + rules2 | 12 | 12 | 5 |

## Step 3: FF smoke on the DeepSeek setups, seed 1

No-FF baselines: the 29-task 3-seed means of the matrix and the seed-1 joined runs (report, "Joined tasks"). pass@1 /
pass@2 / quality, time. "FF changed" = attempts where a check failed and a fix turn followed.

| setup | 29 tasks, FF | 29 tasks, no FF (mean) | 12 joined, FF | 12 joined, no FF | FF changed (29 / joined) |
|---|---|---|---|---|---|
| DeepSeek alone | 21 / 25 / 0.973, 367 min | 19.0 / 24.7 / 0.938, ~160 min | 1 / 5 / 0.930, 437 min | 2 / 5 / 0.907, 235 min | 12 / 9 |
| DS + DeepSeek review | 18 / 28 / 0.983, 468 min | 21.0 / 26.3 / 0.973, ~266 min | 4 / **11** / **0.978**, 539 min | 3 / 5 / 0.958, 387 min | 8 / 2 |
| DS + Qwen3.8 review | 20 / **28** / **0.997**, 357 min | 19.7 / 27.0 / 0.988, ~256 min | 4 / **11** / **0.995**, 558 min | 3 / 7 / 0.962, 492 min | 8 / 5 |
| nav DS + driver DS (pair) | 20 / 26 / 0.979, 567 min | 19.7 / 25.7 / 0.971, ~260 min | 6 / 9 / 0.985, 669 min | 3 / 9 / 0.975, 538 min | 8 / 7 |
| DS + Qwen3.8 review only on FF fail | 21 / 27 / 0.981, 279 min | 19.7 / 27.0 / 0.988, ~256 min | 0 / 5 / 0.952, 355 min | 3 / 7 / 0.962, 492 min | 12 / 3 |
| DS + Qwen3.8 review, compile gate only | 18 / 28 / 0.989, 410 min | 19.7 / 27.0 / 0.988, ~256 min | 5 / 8 / 0.969, 431 min | 3 / 7 / 0.962, 492 min | 0 / 1 |
| DS + Qwen3.8 review, compile gate + rules2 | 20 / 23 / 0.953, 285 min | 19.7 / 27.0 / 0.988, ~256 min | — | | 0 / — |
| Qwen3.8 + DeepSeek review | 17 / **24** / **0.962**, 158 min | 12.3 / 20.3 / 0.902, ~161 min | — | | 13 / — |

- On DeepSeek the checks change about 8-12 attempts per 29-task run and turn 1-3 of them into passes; the rest are
  false alarms (4-5 per run) or "fixes" that still fail. Gains are +0 to +1.3 tasks at 1.4-2.2x the time.
- The joined numbers move far more than FF can explain (DS + DeepSeek review: 11 vs 5 with 2 changed attempts), so
  joined-task rankings need more seeds before they mean anything.
- DS + Qwen3.8 review + FF on joined: 6 of 6 vs 3 of 6 without FF; FF changed 4 attempts and 2 of them then
  passed ([sh_log_report](tasks/34-joined-sh_log_report.md) attempt 2, [sh_ops](tasks/35-joined-sh_ops.md) attempt 1; without FF sh_ops failed on a fixture parse error). [py_release](tasks/32-joined-py_release.md)
  passed on attempt 2 with no FF change, so that gain is run-to-run variation. 1.23x the time.
- DS + Qwen3.8 review + FF on joined2: 5 of 6 vs 4 of 6 without FF, quality 0.991 vs 0.983, same time (218 vs 216
  min). FF changed 1 attempt ([py_table](tasks/39-joined-py_table.md) attempt 1, still failed; passed on attempt 2 as without FF). Gains [py_splitter](tasks/38-joined-py_splitter.md)
  and [sh_files](tasks/40-joined-sh_files.md) and the loss [py_build](tasks/37-joined-py_build.md) (17/18) had no FF change: run-to-run variation. Pooled over the 12 joined tasks:
  11 vs 7, quality 0.995 vs 0.962, 1.13x the time; 2 of the 4 extra solves come from FF fixes (sh_log_report, sh_ops),
  the rest is noise.
- DS>DS pair + FF on joined: 4 of 6 vs 4 of 6 without FF; FF changed 2 attempts and neither then passed. py_release
  passed on attempt 2 only with FF and sh_log_report on attempt 2 only without FF, neither from an FF change:
  run-to-run variation; sh_ops failed with and without FF. 1.19x the time.
- DS>DS pair + FF on joined2: 5 of 6 vs 5 of 6 without FF, pass@1 5 vs 3, quality 0.992 vs 0.964, 1.33x the time
  (278 vs 209 min). FF changed 5 attempts and 3 then passed: [sh_net](tasks/41-joined-sh_net.md) attempt 1 (failed both attempts without FF), sh_files
  attempt 1 (passed only on attempt 2 without FF) and [kt_booking](tasks/36-joined-kt_booking.md) attempt 1 (passed first try without FF too). py_table
  failed both attempts (19/20) after passing on attempt 2 without FF, with no FF change on attempt 2: noise. Pooled over
  the 12 joined tasks: 9 vs 9, pass@1 6 vs 4, quality 0.985 vs 0.975, 1.24x the time; one solve (sh_net) comes from FF.
- DS + Qwen3.8 review only on FF fail, 29 tasks: 21 / 27 / 0.981 in 279 min against the no-FF mean 19.7 / 27.0 /
  0.988 and smoke with review on every attempt 20 / 28 / 0.997 in 357 min. The reviewer ran on 12 attempts (those with
  a failed check); FF changed 12 attempts, 2 fixes then passed ([py_semver_range](tasks/18-small-py_semver_range.md), [sh_access_log](tasks/21-small-sh_access_log.md)), 3 attempts passed
  although the check still failed ([py_shell_split](tasks/19-small-py_shell_split.md), [sh_e_lowercase](tasks/24-small-sh_e_lowercase.md), [sh_retry](tasks/27-small-sh_retry.md): false alarms). Same pass@2 as no FF, quality within noise, +9% time; it saves 22% of the
  always-review smoke run's time but is not better than no FF. Failed: [sh_rotate](tasks/28-small-sh_rotate.md), [sh_wordfreq](tasks/29-small-sh_wordfreq.md).
- DS + Qwen3.8 review only on FF fail on the 12 joined tasks: 5 vs 7 without FF and 11 with review on every attempt;
  pass@1 0 vs 3 and 4, quality 0.952 vs 0.962 and 0.995, 355 vs 492 and 558 min. Joined 2 of 6 (no FF 3, always-review
  6), joined2 3 of 6 (no FF 4, always-review 5). The checks failed on only 3 attempts, so the reviewer ran on 3 of 24
  and the setup is close to DeepSeek alone (2 / 5 / 0.907 without FF). FF changed 3 attempts: [py_patcher](tasks/31-joined-py_patcher.md) attempt 2
  (fixed, passed; passed on attempt 2 without FF too) and py_build both attempts (still failed). Losses [py_scheduler](tasks/33-joined-py_scheduler.md),
  kt_booking and the gain sh_files had no FF change: noise. Readout: on the 29 tasks it ties no FF at +9% time; on
  the joined tasks it is 2 under no FF (noise-sized) and 6 under always-review, because most of the review's fixes
  come on attempts whose checks pass. Gating the review on FF drops the review's value; don't use it.
- DS + Qwen3.8 review + compile gate only on the 12 joined tasks: 8 vs 7 without FF and 11 with smoke; pass@1 5 vs
  3 and 4, quality 0.969 vs 0.962 and 0.995, 431 vs 492 and 558 min. Joined 4 of 6 (no FF 3), joined2 4 of 6 (no FF
  4). The gate fired on 1 of 19 attempts (sh_net attempt 1 on joined2, fixed, still failed; passed on attempt 2).
  Every other change against no FF had no FF change: joined gains py_release, sh_ops, loss py_patcher; joined2 gain
  py_splitter, loss py_table; kt_booking moved to a first-try pass. All noise. Readout: the compile gate
  is a no-op on DeepSeek's joined tasks; smoke's 4 extra solves there come from smoke (2 traced fixes) and noise.
- DS + Qwen3.8 review + compile gate + rules2, 29 tasks: 20 / 23 / 0.953 in 285 min against the compile gate alone
  (same seed) 18 / 28 / 0.989 in 410 min and the no-FF matrix mean 19.7 / 27.0 / 0.988 (burnish no-FF seeds Nov 23-24:
  pass@2 29, 27, 26). The gate fired on
  0 of 38 attempts, so the difference is the rules text or seed noise. The 6 failures (py_semver_range, py_shell_split,
  [py_typed_load](tasks/20-small-py_typed_load.md), [sh_csv_col](tasks/22-small-sh_csv_col.md), [sh_env_export](tasks/26-small-sh_env_export.md), sh_rotate; 3 of them passed first try with the gate alone) are logic and
  test-output errors, none of the quote-in-awk or Kotlin-escape kind the rules target. pass@2 23 is 3 under the lowest
  no-FF seed. Readout: the rules prevent nothing on DeepSeek (its gate-catchable share is ~6%) and may cost a few
  tasks; keep them Qwen-only.
- Qwen3.8 + DeepSeek review + FF smoke, 29 tasks: 17 / 24 / 0.962 in 158 min against the no-FF mean 12.3 / 20.3 /
  0.902 (seeds 21, 21, 19) in ~161 min. FF changed 13 attempts: 4 fixes then passed ([kt_fix_money](tasks/01-small-kt_fix_money.md), [kt_render](tasks/03-small-kt_render.md),
  [py_expr_eval](tasks/13-small-py_expr_eval.md), sh_retry, all attempt 1), 3 fixes still failed, 5 attempts passed although the check still failed
  (false alarms). Against seed 1 the run gains py_expr_eval (an FF fix; failed both attempts without FF),
  [py_e_logstats](tasks/12-small-py_e_logstats.md), py_semver_range, sh_csv_col and sh_e_lowercase (no FF change) and loses py_shell_split and
  sh_wordfreq (no FF change). kt_fix_money and kt_render passed on attempt 2 without FF, so FF moved them to pass@1.
  Readout: pass@2 is 3 over the best no-FF seed, but only 1 of those solves traces to FF, so most of the gap is
  seed noise; the pass@1 gain (+4.7) is partly FF (2-3 first-try passes). Same time: the checks are cheap next to
  Qwen3.8's own turns. Still well under DS + Qwen3.8 review (28 / 0.997).
- First solves by any setup: py_release and sh_ops (DS + DeepSeek review + FF, old joined set).

## Seed 2 on the 12 joined tasks

pass@1 / pass@2 / quality of the 6-task set; the 2-seed ranking is below the notes.

| setup | joined s1 | joined s2 | joined2 s1 | joined2 s2 |
|---|---|---|---|---|
| DeepSeek alone | 0 / 2 / 0.867, 131 min | 1 / 4 / 0.956, 150 min | 2 / 3 / 0.947, 104 min | 1 / 1 / 0.919, 89 min |
| DS + DeepSeek review | 2 / 2 / 0.978, 177 min | 3 / 4 / 0.904, 317 min | 1 / 3 / 0.939, 210 min | 3 / 5 / 0.895, 208 min |
| nav DS + driver DS (pair) | 1 / 4 / 0.986, 329 min | 2 / 4 / 0.939, 233 min | 3 / 5 / 0.964, 209 min | 1 / 2 / 0.807, 293 min |
| DS + Qwen3.8 review | 2 / 3 / 0.941, 276 min | 1 / 1 / 0.888, 209 min | 1 / 4 / 0.983, 216 min | 1 / 4 / 0.955, 209 min |
| DS + Qwen3.8 review, compile gate only | 4 / 4 / 0.960, 254 min | 1 / 3 / 0.964, 247 min | 1 / 4 / 0.977, 177 min | 0 / 4 / 0.950, 166 min |

- DeepSeek alone on joined, seed 2 vs seed 1: [py_patcher](tasks/31-joined-py_patcher.md) and [py_release](tasks/32-joined-py_release.md) now pass on attempt 2 and [py_scheduler](tasks/33-joined-py_scheduler.md) on
  attempt 1 (all failed in seed 1); [kt_cache_render](tasks/30-joined-kt_cache_render.md) passed on attempt 2 in seed 1 and fails both here; [sh_log_report](tasks/34-joined-sh_log_report.md)
  passes on attempt 2 in both; [sh_ops](tasks/35-joined-sh_ops.md) fails in both. 4 vs 2, with 4 of 6 tasks changing outcome between seeds:
  smaller joined-set gaps are noise.
- DS + DeepSeek review on joined, seed 2 vs seed 1: py_patcher now passes on attempt 2 and py_release first try (both
  failed in seed 1),
  the other four are the same (kt_cache_render and py_scheduler pass first try, sh_log_report and sh_ops fail).
  Quality drops (0.904 vs 0.978) because the failing bash tasks score lower; 1.8x the time.
- DS>DS pair on joined, seed 2 vs seed 1: 4 vs 4; py_release now passes on attempt 2, py_patcher fails both (passed
  on attempt 2 in seed 1); sh_log_report passes on attempt 2 in both; py_scheduler moves to attempt 1.
- DeepSeek alone on joined2, seed 2 vs seed 1: 1 vs 3; [kt_booking](tasks/36-joined-kt_booking.md) (first try in seed 1) and [py_splitter](tasks/38-joined-py_splitter.md) (attempt 2)
  now fail both attempts, [py_build](tasks/37-joined-py_build.md) passes first try in both, the other three fail in both. Over the 12 joined tasks
  DeepSeek alone solves 5 in both seeds (2 + 3, then 4 + 1): each 6-task set moves by 2 between seeds while the
  12-task total stays put.
- DS + DeepSeek review on joined2, seed 2 vs seed 1: 5 vs 3; kt_booking (attempt 2), py_build and py_splitter (first
  try) now pass, [sh_files](tasks/40-joined-sh_files.md) (first try in seed 1) fails both; [py_table](tasks/39-joined-py_table.md) and [sh_net](tasks/41-joined-sh_net.md) pass in both. Quality drops (0.895 vs
  0.939) because sh_files scores low. Over the 12 joined tasks: 9 in seed 2 vs 5 in seed 1, with no FF and the same
  setup. So a pooled 12-task gap of 4 can be pure seed noise; single-seed joined comparisons (including every Step 3
  joined cell) only count where an FF-changed attempt explains the difference, and setups are ranked on the 2-seed
  pool.
- DS>DS pair on joined2, seed 2 vs seed 1: 2 vs 5, pass@1 1 vs 3, quality 0.807 vs 0.964, 1.4x the time (293 vs 209
  min). py_build passes first try in both, py_splitter on attempt 2 (first try in seed 1); kt_booking (first try in seed
  1, 18/19 at best now), py_table (19/20) and sh_files (54/57) fail both after passing in seed 1; sh_net fails in both
  (its last attempt hung the tests past the 60 s limit). Over the 12 joined tasks: 6 in seed 2 vs 9 in seed 1, no FF.
  Pooled over both seeds (of 24): DS + DeepSeek review 14, pair 15, DeepSeek alone 10; DS + Qwen3.8 review 12 (7 +
  5, Nov 30; ranking below).
- DS + Qwen3.8 review + compile gate on joined, seed 2 vs seed 1: 3 vs 4, pass@1 1 vs 4, quality 0.964 vs 0.960, 247
  vs 254 min. The gate fired once (kt_cache_render attempt 1, a Kotlin type error, fixed, tests still failed; passed
  on attempt 2), as in seed 1 on joined2 (sh_net): a fixed compile error has not yet turned into a pass. sh_ops (first
  try in seed 1) now fails both (68/71), py_scheduler moves to attempt 2, py_release passes first try in both,
  py_patcher and sh_log_report fail in both. No FF change explains any difference: seed noise. Against no FF seed 1
  (3 of 6) it is 3 vs 3.
- DS + Qwen3.8 review, no FF, on joined, seed 2 vs seed 1: 1 vs 3, pass@1 1 vs 2, quality 0.888 vs 0.941, 209 vs 276
  min. Only kt_cache_render passes (first try in both); py_patcher (attempt 2 in seed 1) and py_scheduler (first try in
  seed 1) now fail both, at 28/29 and 27/28; py_release, sh_log_report and sh_ops fail in both. Against the compile gate
  on joined seed 2 it is 1 vs 3, but the gate fired only once there (kt_cache_render, fixed, still failed on that
  attempt) and none of the compile run's extra passes (py_release, py_scheduler) had an FF change behind them: seed
  noise, as is the 2-of-6 swing between the no-FF seeds.
- DS + Qwen3.8 review + compile gate on joined2, seed 2 vs seed 1: 4 vs 4, pass@1 0 vs 1, quality 0.950 vs 0.977, 166
  vs 177 min. The gate fired on 0 attempts. py_table now passes on attempt 2 (failed both in seed 1), py_build passes
  on attempt 2 in both,
  kt_booking (first try in seed 1) fails both at 14/19, py_splitter and sh_net pass on attempt 2 in both, sh_files
  fails in both (55/57). Against no FF seed 1 on joined2 (1 / 4 / 0.983) it is 4 vs 4. Compile over the 12 joined
  tasks: 7 in seed 2 (3 + 4) and 8 in seed 1 (4 + 4), 0 passes from FF in either seed.
- DS + Qwen3.8 review, no FF, on joined2, seed 2 vs seed 1: 4 vs 4, pass@1 1 vs 1, quality 0.955 vs 0.983, 209 vs 216
  min. kt_booking passes on attempt 2 in both, py_build moves from attempt 2 to first try; py_splitter now passes on attempt 2 (failed both in seed 1);
  py_table (attempt 2 in seed 1) fails both at 16/20; sh_net moves from first try to attempt 2; sh_files fails in
  both. Over the 12 joined tasks: 5 in seed 2 (1 + 4) vs 7 in seed 1, no FF in either.

### 2-seed joined ranking (Nov 30)

12 joined tasks, mean of seeds 1 and 2; pass@2 pooled over both seeds (of 24); min/task = eval wall time / 12, all
attempts; min per solved = total time of both seeds / pooled pass@2. Sorted by pooled pass@2, then quality.

| setup | pass@1 | pass@2 | quality | pass@2 s1 / s2 | pooled pass@2 of 24 | min/task | min per solved |
|---|---|---|---|---|---|---|---|
| DS + Qwen3.8 review, compile gate | 3.0 | **7.5** | **0.963** | 8 / 7 | **15** | 35.2 | **56** |
| nav DS + driver DS (pair) | 3.5 | **7.5** | 0.924 | 9 / 6 | **15** | 44.3 | 71 |
| DS + DeepSeek review | **4.5** | 7.0 | 0.929 | 5 / 9 | 14 | 38.0 | 65 |
| DS + Qwen3.8 review | 2.5 | 6.0 | 0.942 | 7 / 5 | 12 | 37.9 | 76 |
| DeepSeek alone | 2.0 | 5.0 | 0.923 | 5 / 5 | 10 | 19.7 | 47 |

- Over both compile runs (24 task runs) the gate fired twice ([sh_net](tasks/41-joined-sh_net.md) s1, [kt_cache_render](tasks/30-joined-kt_cache_render.md) s2), both fixed, neither
  then passed on that attempt: the compile runs behave as two more no-FF seeds of DS + Qwen3.8 review. Over all four runs
  that setup solves 7, 5, 8, 7 of 12 (mean 6.75, quality 0.952), three quarters of a task below the pair (7.5) and a
  quarter below DS + DeepSeek review (7.0).
- The three setups with a second look are within one seed's swing of each other (a setup moves by up to 4 of 12
  between seeds); only DeepSeek alone is clearly last (5 and 5, quality 0.923). On joined tasks the reviewer's model
  (Qwen3.8 vs DeepSeek) and review vs pair do not separate in two seeds.
- Readout: the joined tasks do not change the default. DS + Qwen3.8 review stays first on the 29 tasks over 3 seeds,
  is level on the joined tasks, and its reviewer runs on Qwen3.8's GPU instead of a second KT call. The pair is
  ahead on joined tasks by three quarters of a task per run, well inside one seed's swing (seed 1: 9 vs 7; 2 seeds:
  15 vs 12, or 7.5 vs 6.75 per run counting the compile runs).

## Smoke follow-up

Smoke's seed-1 0.997 on DS + Qwen3.8 review is 0.009 over the no-FF mean, inside the 0.02-0.04 seed spread. To
settle it, on the 29 tasks (tmp_ff_smoke.sh, two workers): smoke-judged seed 1, smoke seeds 2-3 and
compile seed 2 for DS + Qwen3.8 review (compile seed 1 is in tmp_ff_next.sh), and smoke-judged seed 1, smoke seeds
2-3 and compile seeds 1-2 for the DS>DS pair. Compile seed 3 was dropped to save ~11 h, so compile has 2 seeds per
setup and smoke 3. The pair worker starts when lane b exits and runs the pair first (KT only, no competition with lane
a for the single Qwen3.8 slot); the rq8 worker starts when both lanes have exited. Why a judged smoke: of 102 stored smoke failures
only 7 predicted an output that is written in the task text, and 40 were on attempts that passed the hidden tests
anyway, so most smoke catches are false alarms that cost a full rewrite. A judge call costs a word, not a file.

| setup, 29 tasks | FF | pass@1 / pass@2 / quality | time | failed checks | FF fixes then passed | false alarms (passed, check still failed) |
|---|---|---|---|---|---|---|
| DS>DS pair | off (3-seed mean) | 19.7 / 25.7 / 0.971 | ~260 min | — | — | — |
| DS>DS pair | smoke s1 | 20 / 26 / 0.979 | 567 min | 20 | 1 | 4 |
| DS>DS pair | smoke s2 | 21 / 28 / 0.986 | 442 min | 16 | 2 | 2 |
| DS>DS pair | smoke s3 | 20 / 27 / 0.979 | 413 min | 27 | 2 | 5 |
| DS + Qwen3.8 review | off (3-seed mean) | 19.7 / 27.0 / 0.988 | ~256 min | — | — | — |
| DS + Qwen3.8 review | smoke s1 | 20 / 28 / 0.997 | 357 min | 20 | 2 | 4 |
| DS + Qwen3.8 review | smoke s2 | 20 / 27 / 0.969 | 356 min | 21 | 0 | 3 |
| DS + Qwen3.8 review | smoke s3 | 18 / 24 / 0.946 | 404 min | 43 | 3 | 5 |
| DS + Qwen3.8 review | compile s1 | 18 / 28 / 0.989 | 410 min | 0 (fired 0 of 40) | 0 | 0 |
| DS + Qwen3.8 review | compile s2 | 19 / 26 / 0.980 | 233 min | 0 (fired 0 of 39) | 0 | 0 |
| DS>DS pair | smoke-judged s1 | 19 / 26 / 0.977 | 478 min | 10 | 3 | 1 |
| DS + Qwen3.8 review | compile-br s1 | 17 / 23 / 0.949 | 181 min | 2 (draft 1 of 41, post-review 1) | 1 | 0 |
| DS + Qwen3.8 review | smoke-judged s1 | 22 / 26 / 0.981 | 298 min | 14 | 5 | 1 |
| DS>DS pair | compile s1 | 15 / 21 / 0.925 | 326 min | 0 (fired 0 of 43) | 0 | 0 |
| DS>DS pair | compile s2 | 22 / 25 / 0.966 | 289 min | 1 | 1 | 0 |

- DS>DS pair smoke-judged s1: the judge said "expectation wrong" on 7 of 16 smoke mismatches (44%); 5 of those 7
  attempts passed the hidden tests (judge right, no rewrite), 2 failed ([py_fix_merge_intervals](tasks/15-small-py_fix_merge_intervals.md) attempt 1, [sh_wordfreq](tasks/29-small-sh_wordfreq.md)
  attempt 1). Code-wrong verdicts led to 4 fixes and 3 then passed ([sh_access_log](tasks/21-small-sh_access_log.md) attempt 2, [sh_env_export](tasks/26-small-sh_env_export.md) and [sh_retry](tasks/27-small-sh_retry.md)
  attempt 1). Against smoke s1: pass@2 26 vs 26, failed checks 10 vs 20, false alarms 1 vs 4, 0.84x the time (both
  shared KT). Ten tasks changed marks against smoke s1, nearly all attempt shifts with no FF change (gains
  [py_e_logstats](tasks/12-small-py_e_logstats.md), [py_typed_load](tasks/20-small-py_typed_load.md); losses [py_expr_eval](tasks/13-small-py_expr_eval.md), py_fix_merge_intervals): noise. Readout: judging halves the
  checks that trigger a rewrite at no loss in score; smoke seeds 2-3 decide whether either beats no FF.
- DS>DS pair smoke s2: 21 / 28 / 0.986 in 442 min, 2 over the best no-FF seed (pass@2 26, 26, 25). FF changed 7
  attempts: 2 fixes then passed ([kt_tokens](tasks/04-small-kt_tokens.md), [sh_e_lowercase](tasks/24-small-sh_e_lowercase.md), both attempt 1, both tasks passed in every no-FF seed), 2
  false alarms (py_typed_load, sh_retry), 3 still failed ([sh_e_ext_count](tasks/23-small-sh_e_ext_count.md) attempt 1, [sh_rotate](tasks/28-small-sh_rotate.md) both attempts). The only
  failure, sh_rotate, passed in all three no-FF seeds; the tasks that failed without FF ([py_semver_range](tasks/18-small-py_semver_range.md),
  sh_access_log, py_e_logstats and others) passed here with no FF change. So the +2 is seed noise, not FF. Smoke over
  2 seeds: 20.5 / 27.0 / 0.983 vs no FF 19.7 / 25.7 / 0.971; seed 3 pending.
- DS>DS pair compile s1: 15 / 21 / 0.925 in 326 min (11.2 min/task) vs no FF 19.7 / 25.7 / 0.971 (pass@2 26, 26, 25;
  220-330 min). The gate ran on all 43 attempts and passed every one, so FF changed nothing and the -4.7 is seed noise
  (or KT load: it shared KT with lane a throughout). Losses on tasks that passed in all three no-FF seeds:
  [py_async_limit](tasks/06-small-py_async_limit.md), [sh_csv_col](tasks/22-small-sh_csv_col.md), sh_e_lowercase, sh_rotate; gains [py_e_duration](tasks/09-small-py_e_duration.md), py_semver_range, sh_wordfreq. With smoke
  s2 at 28 on the same setup, the pair's seed spread on 29 tasks is now 21-28, wider than the 25-26 of the no-FF seeds.
  Readout: on DeepSeek the compile gate is a no-op (0 fires here, 0 of 40 on DS + Qwen3.8 review); compile s2 below.
- DS>DS pair compile s2: 22 / 25 / 0.966 in 289 min (10.0 min/task) vs no FF 19.7 / 25.7 / 0.971. The gate fired once
  ([kt_render](tasks/03-small-kt_render.md) attempt 1, a Kotlin unresolved reference `asList`, fixed, then passed; kt_render passed in all three no-FF
  seeds anyway). Against compile s1 (21) it gains py_async_limit, py_typed_load, sh_access_log, sh_csv_col,
  sh_e_lowercase, sh_env_export and sh_rotate and loses [py_ini_interp](tasks/17-small-py_ini_interp.md), py_semver_range and sh_e_ext_count, none of them
  with a gate fire: seed noise. Compile over 2 seeds: 18.5 / 23.0 / 0.946 vs no FF 19.7 / 25.7 / 0.971 and smoke
  20.5 / 27.0 / 0.983, at 1.2x the no-FF time (both shared KT). Readout: on the pair the gate fires on 1 of ~85
  attempts and changes no task outcome; the 2.7 pass@2 gap to no FF is seed noise (single pair seeds span 21-28).
- DS>DS pair smoke s3: 20 / 27 / 0.979 in 413 min (14.2 min/task) vs no FF 19.7 / 25.7 / 0.971. Smoke failed on 11
  attempts (27 failed checks): 2 fixes then passed (sh_access_log attempt 1, a task that failed in 2 of 3 no-FF seeds;
  sh_csv_col attempt 2), 1 fix still failed (py_expr_eval attempt 1, passed on attempt 2), 5 false alarms (the check
  still failed but the attempt passed: py_fix_merge_intervals, sh_e_lowercase attempt 2, [sh_e_replace](tasks/25-small-sh_e_replace.md), sh_retry,
  sh_rotate), 3 still failed (py_typed_load, sh_csv_col and sh_e_lowercase attempt 1). Other gains over the no-FF
  seeds (py_e_logstats, sh_wordfreq first try) have no FF change behind them. Smoke over 3 seeds: 20.3 / 27.0 / 0.980
  vs no FF 19.7 / 25.7 / 0.971, at 474 vs ~260 min per run (1.8x, both shared KT). FF fixes then passed: 1, 2, 2 (5
  in 87 task runs); only sh_access_log (s3) is on a task the no-FF seeds usually fail. The others (sh_csv_col s1 and
  s3, kt_tokens and sh_e_lowercase s2) are tasks every no-FF seed solved, so FF explains about 0.3 of the +1.3; the
  rest is seed noise. False alarms 4, 2, 5 and failed checks 20, 16, 27 per
  run: most of the extra time is rewrites the hidden tests did not need. Readout: on the pair, smoke buys a third of a
  task at 1.8x the time; judged smoke (failed checks 10 vs 20 in seed 1) is the cheaper form if an extra check runs.
- DS + Qwen3.8 review smoke s2: 20 / 27 / 0.969 in 356 min (12.3 min/task) vs no FF 19.7 / 27.0 / 0.988 (pass@2 29,
  26, 26; 215-295 min). FF changed 9 attempts and none then passed: 4 fixes still failed the tests on that attempt
  (py_expr_eval, [py_grid_route](tasks/16-small-py_grid_route.md), sh_access_log, and sh_csv_col after a compile-gate fix, all attempt 1, all passed on
  attempt 2), 3 false alarms (sh_e_ext_count, sh_e_lowercase, sh_env_export: check still failed, tests passed), and
  sh_rotate failed both attempts with the check failing after each fix (it passed in all three no-FF seeds). The other
  failure, [py_e_flatten](tasks/11-small-py_e_flatten.md), failed in 1 of 3 no-FF seeds and had no FF change. Smoke over 2 seeds: 20.0 / 27.5 / 0.983 vs
  no FF 19.7 / 27.0 / 0.988 at 1.4x the time; FF fixes then passed 2 and 0. Readout: the seed-1 0.997 was seed noise.
  Smoke missed the "keep it" bar (>= 0.995 on every seed) on seed 2, so "compile on, smoke off" holds for the default
  coder; seed 3 only sizes the gap.
- DS + Qwen3.8 review compile s2: 19 / 26 / 0.980 in 233 min (8.0 min/task) vs no FF 19.7 / 27.0 / 0.988. The gate
  ran on all 39 attempts and passed every one, so FF changed nothing. Losses against compile s1: py_e_duration and
  py_expr_eval (attempt 2 in s1) fail both; py_typed_load fails both, its attempt 2 a reply without a code block (the
  gate had no file to check); gains py_e_flatten and sh_csv_col. All seed noise. Compile over 2 seeds: 18.5 / 27.0 /
  0.984 vs no FF 19.7 / 27.0 / 0.988 and smoke 20.0 / 27.5 / 0.983; the gate fired 0 of 79 attempts on this setup.
  Readout: on DS + Qwen3.8 review the gate is a free no-op (233 min here, inside the no-FF 215-295 min when KT is not
  shared); keep it on for the writers it helps (Qwen3.8) and for the rare DeepSeek syntax slip.
- DS + Qwen3.8 review smoke s3: 18 / 24 / 0.946 in 404 min (13.9 min/task), the worst run of the setup (no FF pass@2
  29, 26, 26). FF changed 17 attempts (43 failed checks) and 3 then passed: [kt_fix_money](tasks/01-small-kt_fix_money.md) and py_e_duration attempt 1
  (each first-try in 1 of 3 no-FF seeds) and [py_cron_next](tasks/07-small-py_cron_next.md) attempt 2 (first-try in all 3 no-FF seeds, so no gain). 5
  false alarms (py_async_limit, py_ini_interp, sh_e_ext_count, sh_e_lowercase, sh_e_replace). Failures: [py_shell_split](tasks/19-small-py_shell_split.md)
  (first-try in all 3 no-FF seeds; the smoke fix on attempt 1 still failed, attempt 2 ended in an IndentationError after
  72 min), sh_rotate (passed in all 3 no-FF seeds; attempt 2 a reply without a code block, as in s2 it failed both
  attempts), py_semver_range, py_expr_eval and sh_retry (each failed in at least one no-FF seed). Smoke over 3 seeds:
  19.3 / 26.3 / 0.970 vs no FF 19.7 / 27.0 / 0.988, at 372 vs ~256 min per run (1.45x); FF fixes then passed 2, 0, 3
  (5 in 87 task runs, 1-2 of them on tasks the no-FF seeds miss on attempt 1). Readout: smoke off confirmed for the
  default coder; it does not pay for its rewrites, and on sh_rotate and py_shell_split the rewrites lose tasks no-FF
  solves.
- DS + Qwen3.8 review smoke-judged s1: 22 / 26 / 0.981 in 298 min (10.3 min/task) vs no FF 19.7 / 27.0 / 0.988 and
  smoke 19.3 / 26.3 / 0.970 (372 min). 19 smoke mismatches: the judge said "expectation wrong" on 10, the other 9 went
  to a fix (14 failed checks vs 20, 21, 43 in smoke s1-s3). FF fixes then passed 5: kt_fix_money and sh_access_log
  attempt 1 (first-try in 1 of 3 no-FF seeds), py_fix_merge_intervals (2 of 3), py_grid_route attempt 1 and sh_rotate
  attempt 2 (all 3 no-FF seeds, no gain); 1 false alarm. The judge was right on 4 of 10 (the attempt passed:
  [py_apply_patch](tasks/05-small-py_apply_patch.md), py_grid_route, sh_e_lowercase, sh_retry attempt 2) and let 6 failing attempts through, among them
  the three lost tasks sh_e_ext_count, sh_e_replace and sh_env_export (both attempts), which every no-FF seed solved.
  Readout: judging cuts the rewrites and the time (1.16x no FF vs 1.45x for smoke) and the pass@1 22 is the best of
  the setup, but pass@2 and quality stay below no FF; on this setup the judge is a coin flip (4 of 10 vs 5 of 7 on
  the pair), so it does not rescue smoke for the default coder.
- DS + Qwen3.8 review compile-br s1 (`--feedback-before-review`): 17 / 23 / 0.949 in 181 min (6.2 min/task, the only
  run on KT at the time) vs compile s1-2 18 / 28 / 0.989 and 19 / 26 / 0.980, no FF 19.7 / 27.0 / 0.988. The draft
  gate fired on 1 of 41 drafts: sh_e_replace (shellcheck error), fixed before the review, then passed first try
  (first-try in 1 of 3 no-FF seeds and 1 of 2 compile seeds). The post-review gate fired once: sh_csv_col attempt 1,
  fixed, still failed the tests; attempt 2 a reply without a code block. The other 5 losses (py_apply_patch,
  py_e_duration, py_e_flatten, py_expr_eval, py_semver_range) are Python logic failures where neither gate fired, so
  the run followed the plain compile flow there; 3 of them pass in every no-FF seed, so the low pass@2 is seed noise
  (tokens per attempt 1707 vs 2172 and 1422 in compile s1-2, no capped replies). Readout: gating the draft is cheap
  and harmless but decides about 1 task in 29; the gate stays after the revision only.

## Open questions and expectations (written Nov 29, before the results)

Stated up front so the final readout can be checked against them. Thresholds use the noise levels measured so far:
quality moves 0.02-0.04 between seeds on the 29 tasks, and a 6-task joined set moves by 2.

| question | runs that answer it | expectation | if confirmed | if not |
|---|---|---|---|---|
| Is smoke worth its time on the default (DS + Qwen3.8 review)? Seed 1: 0.997 / 28 vs no-FF mean 0.988 / 27.0 at 1.4x the time, inside seed noise | smoke s2-3, compile s1-2 | smoke s2-3 at 0.985-0.995; compile level with smoke at ~1.05x the no-FF time | "compile on, smoke off" becomes firm for every setup | smoke >= 0.995 on all 3 seeds and compile below: smoke becomes an opt-in for hard tasks |
| Does a judged smoke keep smoke's gains at less cost? | smoke-judged s1 (rQ8, pair) | "expectation wrong" on ~30-50% of mismatches; score like smoke; time between compile and smoke | smoke-judged replaces smoke as the extra-check level | judge clears real bugs (an "expectation wrong" attempt then fails the tests): judged smoke is dropped too |
| Joined-task ranking over 2 seeds | seed 2 on joined/joined2 for all four setups | DS + Qwen3.8 review first; pair and DS + DeepSeek review within 2 of 12 (a tie); DeepSeek alone last (4 of 12 in both seeds) | the default holds on harder tasks | the default loses by 3+ of 12: re-rank on the pooled 2-seed numbers |
| Does a gate on the draft before review help (compile-br)? | compile-br s1 (rQ8, 29) vs compile s1-2 | about +0: the gate fired on 0 of 40 post-review attempts on the 29 tasks, so few drafts fail it; time ~1.0x compile | the gate stays after the revision only; hooks keep checking after each edit | +2 or more pass@2 with a draft-gate fix behind it: gate the draft too, before asking for review |
| Do the writer rules help DeepSeek? | rules2 on DS + Qwen3.8 review (29) | about +0 (DeepSeek's gate-catchable share is 6%) | rules stay a Qwen-only suggestion | +2 or more pass@1 with an FF-free explanation: suggest them for every writer |

Already settled: review only on FF fail drops the review's value (Step 3); Qwen3.8 + DeepSeek review gains 1 solve
from FF, the rest is noise.

Outcomes (Dec 1):

| question | outcome | expectation met? |
|---|---|---|
| Smoke on the default | smoke s1-3: 0.997, 0.969, 0.946 (mean 19.3 / 26.3 / 0.970) vs no FF 0.988; compile s1-2: 0.989, 0.980 (mean 0.984) at 1.26x the no-FF time over both seeds, 0.91x on the seed that did not share KT | yes, and smoke did worse than expected (seeds 2-3 below 0.985): "compile on, smoke off" is firm |
| Judged smoke | "expectation wrong" on 44% (pair) and 53% (default) of mismatches; score: pair 0.977 vs smoke 0.980, default 0.981 vs smoke 0.970; time: default 298 min between compile and smoke, pair 478 min level with smoke | partly: verdict share and score as expected, but the judge cleared real bugs (6 of 10 cleared attempts failed on the default, 3 tasks lost): judged smoke is dropped too |
| Joined ranking, 2 seeds | DS + Qwen3.8 review + gate 15 of 24, pair 15, DS + DeepSeek review 14, DS + Qwen3.8 review no FF 12, DeepSeek alone 10 (second rescore Dec 9) | yes: the three second-look setups are within one task, DeepSeek alone last; the default holds |
| Draft gate before review (compile-br) | draft gate fired 1 of 41, decided 1 task; pass@2 23 vs compile 28 and 26, losses unrelated to the gate | yes, about +0: the gate stays after the revision only |
| Writer rules on DeepSeek | rules2 20 / 23 / 0.953 vs no FF 19.7 / 27.0 / 0.988, gate fired 0 of 38 | yes, about +0 on pass@1 and worse on pass@2: rules stay Qwen-only |

What may change in the recommendations (written Nov 29; the outcomes above settle each):
- Likely: "compile gate always on, smoke off" for every setup, not only Qwen3.8.
- Possible: smoke-judged replaces smoke as the extra-check option, or the smoke advice becomes "not worth it, even
  judged".
- Not expected to change: DeepSeek + Qwen3.8 review stays the default; the rules stay Qwen-specific.
- For CLAUDE.md and hooks: keep the syntax-check hook (the compile gate's counterpart) and "run the real check, don't
  predict it"; possibly add "when your own expected output disagrees with the code, check the spec before changing
  the code".

## Findings

1. **Compile errors are cheap to catch and the writer fixes them.** Kotlin: 6 of 6 caught attempts fixed and passed.
   Bash syntax errors are fixed less reliably (about half), because the writer often re-breaks the quoting.
2. **The awk apostrophe.** 74 of 102 bash syntax errors (all writers) are awk code parsed as shell because the
   single-quoted program closed early; in 48 of 111 Qwen bash -n failures an apostrophe in an awk comment
   ("doesn't") is the cause. Rule: no `'` anywhere inside a single-quoted awk/sed program; use `\047` or a quoted
   heredoc.
3. **Kotlin compile errors:** unresolved references (missing imports) 29, `'\f'` and other escapes Kotlin lacks 21,
   nullable class literals 13, type mismatches (V? vs V) 13, of 108.
4. **Model-predicted expected output is not a check.** Of 56 smoke catches on Qwen3.8 only 11 ended in a passing
   file. Checks must compare against tests or committed expected files, never against what the model thinks the
   output should be.
5. **"Check your work" without tools backfires.** The rule made Qwen3.8 switch into agent mode
   (`<tool_call><function=Bash>cat /app/solution.py`) with no tools available: 11 attempts without a code block.
   Prompts and CLAUDE.md/AGENTS.md files should name the check command only where the agent can run it; otherwise
   the harness (a gate, a Claude Code hook) runs it.
6. **Python failures are logic errors.** 85% of failing Python attempts run and return wrong answers; [py_apply_patch](tasks/05-small-py_apply_patch.md),
   [py_expr_eval](tasks/13-small-py_expr_eval.md) and [py_shell_split](tasks/19-small-py_shell_split.md) fail for Qwen3.8 in every seed and mode. Only tests catch these (tests first gave
   Qwen3.8 +4-5 first-attempt solves in the matrix).
7. **Seed noise is large.** Qwen3.8 off moved 15 → 16 → 13 pass@2 and 13 → 9 → 5 pass@1 between seeds; single-seed
   comparisons of 1-3 tasks are not evidence. On the 12 joined tasks one setup moves by up to 4 between seeds
   (DS + DeepSeek review 5 vs 9, no FF).
8. **A fixed compile error is not yet a pass on DeepSeek.** The gate fired on 2 of 30 joined-task attempts of DS +
   Qwen3.8 review ([sh_net](tasks/41-joined-sh_net.md), [kt_cache_render](tasks/30-joined-kt_cache_render.md)); both were fixed and both still failed the tests on that attempt, then
   passed on attempt 2. DeepSeek's failures are logic, not syntax.
9. **Judging the writer's expectation cuts rewrites but not mistakes.** A judge on smoke mismatches said "expectation
   wrong" on 7 of 16 (pair) and 10 of 19 (default) and was right on 5 and 4 of them; failed checks fell from 20 to 10
   (pair) and from 20-43 to 14 (default), but on the default it cleared failing attempts of [sh_e_ext_count](tasks/23-small-sh_e_ext_count.md),
   [sh_e_replace](tasks/25-small-sh_e_replace.md) and [sh_env_export](tasks/26-small-sh_env_export.md), which every no-FF seed solves. A model judging its own predicted output is about
   as reliable as the prediction.
10. **Smoke off confirmed.** On the default coder smoke over 3 seeds is 19.3 / 26.3 / 0.970 vs no FF 19.7 / 27.0 /
    0.988 at 1.45x the time; FF fixes that then passed: 2, 0, 3, of which only 1-2 are on tasks the no-FF seeds miss
    first try. On the pair it buys about 0.3 of a task at 1.8x the time. The gain on Qwen3.8 is +0.3 over the gate.
11. **Where the gate runs does not matter on DeepSeek.** After the revision it fired 0 of 79 attempts (2 seeds); on
    the draft before the review 1 of 41 (compile-br), deciding 1 task. Placement only matters for writers that break
    syntax often (Qwen3.8), where the gate after each edit already catches it.

## Recommendations

- Harness / agent setup: one check command per repo that runs the compile gate (and the tests when they exist), prints
  only failures and exits non-zero; run it after every edit (hook or gate), feed failures back, at most two fix rounds
  (superseded Dec 13: stop when a fix leaves the same failure, or after four rounds; [rounds-study](rounds-study.md)).
- Writer prompt / CLAUDE.md: the awk-apostrophe rule and the Kotlin rule (escapes, imports, nullability); no "check
  before replying" unless the agent has the tool.
- Default coder: DeepSeek + Qwen3.8 review plus the compile gate after the revision. Smoke off for every setup,
  judged or not; no draft gate before the review.
- Checks: compare against tests or literal examples written in the task, never against an output the model predicts;
  a judge call on the model's own prediction does not fix that (right on 9 of 17).
- Writer rules (rules2): for Qwen writers only.
