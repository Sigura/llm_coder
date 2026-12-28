# Hosted models against the local runs

Three hosted API models ran burnish's 29 coding tasks (16 Python, 9 bash, 4 Kotlin), solo, 2 attempts, seeds 1-3,
on 2026-12-28. They are set against the stored local runs, rescored the same day with the same tests.
Counted with `python3 results/hosted-compare/table.py`; runs with `scripts/hosted-compare.sh`.

## Result

Mean of seeds 1-3, per seed in brackets. pass@1 = solved on the first attempt, pass@2 = solved within two (the
second sees the first one's test failures), tests@2 = share of hidden tests passed by the better attempt, summed over
tasks. Seconds = request time of attempts 1-2, all tasks.

| model | seeds | pass@1 of 29 | pass@2 of 29 | tests@2 of 29 | seconds, 2 attempts |
|---|---|---|---|---|---|
| GigaChat-4-37B-A4B (API) | 3 | 3.0 (2.0 / 4.0 / 3.0) | 3.3 (2.0 / 4.0 / 4.0) | 12.52 (9.60 / 12.91 / 15.04) | 364 (356 / 340 / 397) |
| GigaChat-4-708B-A41B (API) | 3 | 10.7 (11.0 / 9.0 / 12.0) | 15.0 (17.0 / 13.0 / 15.0) | 24.42 (25.13 / 23.74 / 24.40) | 567 (582 / 551 / 569) |
| deepseek-v4-flash (API) | 3 | 22.7 (22.0 / 24.0 / 22.0) | 26.7 (26.0 / 27.0 / 27.0) | 27.31 (26.56 / 28.36 / 27.00) | 3072 (3263 / 3158 / 2794) |
| DeepSeek V4.1 Flash 1017 fp8 (local KT) | 3 | 16.7 (19.0 / 16.0 / 15.0) | 22.3 (21.0 / 23.0 / 23.0) | 26.69 (26.42 / 27.09 / 26.54) | 13612 (10851 / 13833 / 16151) |
| Qwen3.8-27B (local llama.cpp) | 3 | 9.0 (13.0 / 9.0 / 5.0) | 15.7 (17.0 / 16.0 / 14.0) | 23.94 (23.45 / 26.00 / 22.36) | 2544 (2504 / 2366 / 2763) |
| Qwen4-35B-A3B UD-Q6_K (local llama.cpp) | 3 | 9.7 (7.0 / 10.0 / 12.0) | 14.7 (15.0 / 13.0 / 16.0) | 24.50 (25.96 / 22.63 / 24.93) | 1409 (1164 / 1325 / 1737) |

| model | attempts made, first 2 | attempts capped at max_tokens | completion tokens, thousands |
|---|---|---|---|
| GigaChat-4-37B-A4B (API) | 55.0 (56.0 / 54.0 / 55.0) | 0.0 (0.0 / 0.0 / 0.0) | 91 (98 / 87 / 90) |
| GigaChat-4-708B-A41B (API) | 47.3 (47.0 / 49.0 / 46.0) | 0.0 (0.0 / 0.0 / 0.0) | 66 (65 / 62 / 70) |
| deepseek-v4-flash (API) | 35.3 (36.0 / 34.0 / 36.0) | 6.7 (9.0 / 4.0 / 7.0) | 665 (704 / 604 / 688) |
| DeepSeek V4.1 Flash 1017 fp8 (local KT) | 41.3 (39.0 / 42.0 / 43.0) | 0.0 (0.0 / 0.0 / 0.0) | 79 (73 / 90 / 73) |
| Qwen3.8-27B (local llama.cpp) | 48.0 (44.0 / 48.0 / 52.0) | 0.0 (0.0 / 0.0 / 0.0) | 84 (82 / 77 / 92) |
| Qwen4-35B-A3B UD-Q6_K (local llama.cpp) | 48.3 (51.0 / 48.0 / 46.0) | 0.0 (0.0 / 0.0 / 0.0) | 104 (90 / 101 / 121) |

- GigaChat-4-708B ties both local Qwens: pass@2 15.0 against 15.7 and 14.7, tests@2 24.42 against 23.94 and 24.50.
  Gaps under 1 task are noise.
- GigaChat-4-37B is far below every other row (pass@2 3.3). Every reply had a code block, so the failures are in
  the code: Kotlin did not compile, bash had awk and syntax errors, and most Python tests failed.
- Hosted deepseek-v4-flash solves 4.4 tasks more than local V4.1 Flash at pass@2 (26.7 against 22.3; every hosted
  seed is above every local one). The rows also differ in thinking, weights and engine (below), so the gap can't be
  put down to the weights.

## Per task

Unsolved runs per task: a run counts when neither of the first 2 attempts passes. Counted with
`python3 results/hosted-compare/table.py --tasks`. The tasks themselves, with their tests and expected values, are in
[tasks/](tasks/index.md) (written by `python3 stack/scripts/task_cards.py`).

29 small tasks, the six rows above, seeds 1-3 each (18 runs per task):

| task | Giga 37B | Giga 708B | DS API | DS KT | Qwen3.8 | Qwen4 | of 18 |
|---|---|---|---|---|---|---|---|
| [py_semver_range](tasks/18-small-py_semver_range.md) | 3 | 3 | 3 | 2 | 2 | 2 | 15 |
| [py_expr_eval](tasks/13-small-py_expr_eval.md) | 3 | 3 | 0 | 2 | 3 | 3 | 14 |
| [sh_access_log](tasks/21-small-sh_access_log.md) | 3 | 3 | 1 | 2 | 3 | 1 | 13 |
| [py_apply_patch](tasks/05-small-py_apply_patch.md) | 3 | 3 | 0 | 0 | 3 | 3 | 12 |
| [py_shell_split](tasks/19-small-py_shell_split.md) | 3 | 3 | 0 | 0 | 3 | 3 | 12 |
| [sh_env_export](tasks/26-small-sh_env_export.md) | 3 | 3 | 2 | 0 | 2 | 2 | 12 |
| [py_async_limit](tasks/06-small-py_async_limit.md) | 3 | 3 | 0 | 0 | 1 | 3 | 10 |
| [py_e_flatten](tasks/11-small-py_e_flatten.md) | 3 | 2 | 0 | 1 | 3 | 1 | 10 |
| [sh_csv_col](tasks/22-small-sh_csv_col.md) | 3 | 0 | 0 | 2 | 2 | 3 | 10 |
| [sh_e_replace](tasks/25-small-sh_e_replace.md) | 3 | 3 | 0 | 0 | 1 | 3 | 10 |
| [sh_retry](tasks/27-small-sh_retry.md) | 2 | 2 | 0 | 3 | 3 | 0 | 10 |
| [py_e_logstats](tasks/12-small-py_e_logstats.md) | 2 | 2 | 0 | 2 | 0 | 3 | 9 |
| [sh_wordfreq](tasks/29-small-sh_wordfreq.md) | 3 | 3 | 0 | 0 | 2 | 1 | 9 |
| [py_e_duration](tasks/09-small-py_e_duration.md) | 3 | 0 | 0 | 1 | 1 | 3 | 8 |
| [py_typed_load](tasks/20-small-py_typed_load.md) | 3 | 2 | 0 | 1 | 1 | 1 | 8 |
| [sh_rotate](tasks/28-small-sh_rotate.md) | 3 | 0 | 0 | 2 | 1 | 2 | 8 |
| [py_grid_route](tasks/16-small-py_grid_route.md) | 2 | 2 | 0 | 1 | 2 | 0 | 7 |
| [py_ini_interp](tasks/17-small-py_ini_interp.md) | 3 | 2 | 1 | 0 | 0 | 1 | 7 |
| [kt_fix_money](tasks/01-small-kt_fix_money.md) | 3 | 1 | 0 | 0 | 1 | 1 | 6 |
| [kt_lru](tasks/02-small-kt_lru.md) | 2 | 0 | 0 | 1 | 2 | 1 | 6 |
| [py_cron_next](tasks/07-small-py_cron_next.md) | 3 | 0 | 0 | 0 | 1 | 2 | 6 |
| [py_fix_merge_intervals](tasks/15-small-py_fix_merge_intervals.md) | 3 | 0 | 0 | 0 | 1 | 2 | 6 |
| [kt_tokens](tasks/04-small-kt_tokens.md) | 3 | 1 | 0 | 0 | 1 | 0 | 5 |
| [sh_e_ext_count](tasks/23-small-sh_e_ext_count.md) | 3 | 1 | 0 | 0 | 0 | 1 | 5 |
| [sh_e_lowercase](tasks/24-small-sh_e_lowercase.md) | 3 | 0 | 0 | 0 | 1 | 1 | 5 |
| [kt_render](tasks/03-small-kt_render.md) | 3 | 0 | 0 | 0 | 0 | 0 | 3 |
| [py_fix_lru](tasks/14-small-py_fix_lru.md) | 3 | 0 | 0 | 0 | 0 | 0 | 3 |
| [py_e_config_merge](tasks/08-small-py_e_config_merge.md) | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| [py_e_fix_paginate](tasks/10-small-py_e_fix_paginate.md) | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| all tasks | 77 | 42 | 7 | 20 | 40 | 43 | |

- Hardest: py_semver_range (15 of 18), py_expr_eval (14), sh_access_log (13). py_semver_range is the only task that
  hosted DeepSeek fails on every seed.
- py_e_config_merge and py_e_fix_paginate are solved in all 18 runs, and kt_render and py_fix_lru fail only with
  GigaChat-4-37B, so these four don't separate the models.

12 joined tasks. Only DeepSeek setups ran them (2 seeds each, 10 runs per task), so this table compares setups, not
models. Source: `results/joined-failures/failures.csv`, current tests (`solved_after_rescore`).

| task | DS alone | + Qwen3.8 review | + review + gate | + DS review | DS pair | of 10 |
|---|---|---|---|---|---|---|
| [sh_ops](tasks/35-joined-sh_ops.md) | 2 | 2 | 1 | 2 | 2 | 9 |
| [sh_files](tasks/40-joined-sh_files.md) | 2 | 2 | 2 | 1 | 1 | 8 |
| [py_patcher](tasks/31-joined-py_patcher.md) | 1 | 1 | 2 | 1 | 1 | 6 |
| [sh_log_report](tasks/34-joined-sh_log_report.md) | 0 | 2 | 2 | 2 | 0 | 6 |
| [py_release](tasks/32-joined-py_release.md) | 1 | 2 | 0 | 1 | 1 | 5 |
| [py_table](tasks/39-joined-py_table.md) | 2 | 1 | 1 | 0 | 1 | 5 |
| [kt_booking](tasks/36-joined-kt_booking.md) | 1 | 0 | 1 | 1 | 1 | 4 |
| [sh_net](tasks/41-joined-sh_net.md) | 2 | 0 | 0 | 0 | 2 | 4 |
| [py_splitter](tasks/38-joined-py_splitter.md) | 1 | 1 | 0 | 1 | 0 | 3 |
| [py_scheduler](tasks/33-joined-py_scheduler.md) | 1 | 1 | 0 | 0 | 0 | 2 |
| [kt_cache_render](tasks/30-joined-kt_cache_render.md) | 1 | 0 | 0 | 0 | 0 | 1 |
| [py_build](tasks/37-joined-py_build.md) | 0 | 0 | 0 | 1 | 0 | 1 |
| all tasks | 14 | 12 | 9 | 10 | 9 | |

- Hardest: sh_ops (9 of 10) and sh_files (8 of 10). DeepSeek alone has the most unsolved runs (14 of 24).
- A difference of 1-2 runs is noise.

## What differs between rows

| row | engine | weights, quantization | thinking | sampling | day run |
|---|---|---|---|---|---|
| GigaChat-4-37B-A4B (API) | hosted, api.aistudio.giga.chat | reply names `GigaChat-4-37B-A4B:4.0.20.11`; quant unknown | no reasoning_content in the reply | T 1.0, top_p 1.0, seed 1-3 | 2026-12-28 |
| GigaChat-4-708B-A41B (API) | hosted, api.aistudio.giga.chat | reply names `GigaChat-4-708B-A41B:4.0.17.11`; quant unknown | no reasoning_content in the reply | T 1.0, top_p 1.0, seed 1-3 | 2026-12-28 |
| deepseek-v4-flash (API) | hosted, api.deepseek.com, streamed | reply names `deepseek-flash`; may not be the local V4.1 Flash 1017 weights; quant unknown | on (API default): reasoning_content, 6.7 attempts per run used all 32768 tokens | T 1.0, top_p 1.0, seed 1-3 | 2026-12-28 |
| DeepSeek V4.1 Flash 1017 (local) | KT (SGLang 0.5.24.dev), 2 slots shared with other runs | FP8, KV cache fp8_e4m3 | off (`--no-think`) | T 1.0, top_p 1.0, seed 1-3 | 2026-12-05/06 |
| Qwen3.8-27B (local) | llama.cpp | UD-Q6_K (from the model config of that day; the result files have no meta) | off (`--no-think`) | T 0.7, top_p 0.8, top_k 20, presence 1.5 | 2026-11-15 |
| Qwen4-35B-A3B (local) | llama.cpp c1ba741 | UD-Q6_K | off (`--no-think`) | T 0.7, top_p 0.8, top_k 20, presence 1.5 | 2026-12-05 |

- Tests: all rows scored with the same tests (burnish main f545e3d). The local rows were rescored on 2026-12-28
  (`--rescore`); the stored code was not rerun.
- Attempts: the local DeepSeek runs made 3 attempts; only attempts 1-2 count here, also for seconds and tokens.
- Eval code: the GigaChat runs used burnish main f545e3d. The hosted DeepSeek runs used burnish branch
  `claude/eval-stream` (4d241ee: 1f4f072 plus `--stream`), because api.deepseek.com resets non-streaming requests
  after about 20 s (from this host as well as from the container). The writer prompts are the same in both.
- Seconds are not comparable between hosted and local rows: hosted time includes the network and the provider's
  load; local DeepSeek shared KT's two slots with other runs.
- Interruptions: GigaChat answered 502 and 504 at times, and one DNS outage at 03:00 stopped two runs. Each was
  resumed from the last finished task (37B s3: 2 resumes, 708B s1-s3: 1/2/3, DeepSeek s1: 1). A resumed task is
  run again from its start. No HTTP 429.
- Hosted APIs may ignore `seed`; a rerun may not repeat a reply.
