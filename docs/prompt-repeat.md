# Prompt repetition (D1-D3)

Does it help to send the model its prompt twice? Status Dec 14: starts when the C1/C3 job ends (job `llm_coder-job-20261215-062204`), first results below.

## The idea and the paper

Leviathan, Kalman, Matias, "Prompt Repetition Improves Non-Reasoning LLMs", Google Research, arXiv 2512.14982
(Dec 17, 2025). They send `<QUERY> <QUERY>` instead of `<QUERY>`. Without a reasoning step it wins 47 of 70
model-benchmark pairs and loses none (McNemar, p < 0.1); with step-by-step reasoning 5 wins, 1 loss, 22 ties.
DeepSeek V3 is one of the seven models. Their length control pads the query with periods to the same length
("Ignore these periods ..."); it does not help. Output length and latency stay the same, except slower prefill on
very long requests. The benchmarks are multiple choice and math, not code with tests.

On this stand: the writer (DeepSeek V4.1 Flash on KT) runs without thinking (`--no-think`; thinking is off by
default on this server), so it is the paper's case.

## Harness change (burnish, branch claude/prompt-repeat)

- `--repeat-prompt first`: the writer's first user message is sent twice, a blank line apart. The system message is
  not repeated. Later rounds keep the repeated first message in the history.
- `--repeat-prompt all`: every writer user message is sent twice. Each round's new message is repeated once, the
  history is not repeated again, so the input grows about twofold, not fourfold.
- `--repeat-prompt review`: the reviewer's input (task and numbered code) is sent twice.
- `--pad-prompt FILE`: after the first prompt, the note "The text below is unrelated filler. Ignore it and do the
  task above." and the start of FILE, cut so the added characters equal what `--repeat-prompt first` adds. The
  filler is the GFDL 1.3 licence text (`/usr/share/common-licenses/GFDL-1.3`), plain English with no code. The
  token counts of both arms are in the cost table.
- Each attempt also stores `cached_tokens` when the server reports reused prompt tokens.

The time to the first token is not measured: the harness does not stream. The cost table gives total minutes and
prompt tokens.

## D1: round 1 only, all three task sets

Question: does a repeated prompt solve more tasks in round 1, and does the effect depend on prompt length?

Design: DeepSeek alone, the settings of the stored solo runs (temperature 1.0, top-p 1.0, no thinking), one round,
hidden tests. Arms per set and seed, in this order: control sample 1 (seed), repeat, padding, control sample 2
(seed + 100). Sets: the 12 harder tasks (joined, joined2) seeds 1-2 and the 8 new tasks (JavaScript, C, C++,
GLSL) seeds 1-2; the new tasks were cut on Dec 14 (pilot round 1 solved 6 of 8, so at most 2 per seed to gain, at
the noise line). The 29 small tasks are cut for time (about 28 h); `REPEAT_SETS="small"` runs them later if the
result calls for it. Since Dec 15, 06:22, padding and control sample 2 on the remaining runs are conditional: they run only if repeat
leads control 1 by 2+ task-runs (after joined s1-2 both have 3). Repeat and padding get a second sample only where round 1 differs from
control by 3 or more tasks on a set. Length groups: all tasks sorted by the control-1 prompt tokens, three groups of
equal size; the table gives the borders.

Control 1 and repeat done on joined and joined2, seeds 1-2 (Dec 15, 09:23). Round 1, solved of 6, control 1 /
repeat: joined seed 1 2 / 2, seed 2 1 / 1; joined2 seed 1 1 / 2, seed 2 1 / 3. Total 5 / 8 of 24 task-runs; discordant
pairs 2 / 5 (sign test p = 0.45). The gain sits in the shortest third of the prompts (1040-1120 tokens): 2 / 5 of 8;
middle 1 / 1, long 2 / 2. Mean hidden-test share is higher with repeat on three of four set-seeds (0.866 vs 0.803,
0.705 vs 0.595, 0.891 vs 0.807) and equal on one (0.898). Control 2 and padding so far (joined seed 1 only): 1 and 1.
A lead of 3 is above the 2+ trigger but not beyond noise yet (rule 10): the two controls on joined seed 1 share no
solved task (2/1). So padding and control 2 now run on the other three set-seeds (6 runs) and D3 short prompts runs
after them: job `llm_coder-job-20261215-092355`. Table: `python3 results/prompt-repeat/table.py`.

## D2: repeat inside the full loop

Runs only if D1 shows a gain of 2 or more tasks on a set that holds against the noise (control 1 vs control 2).
Not queued yet.

## D3: the reviewer and short prompts

- Reviewer (cut Dec 14: review shows no gain in B1-B3 and is not the default, so this cannot change a decision):
  the B1 design (24 stored round-1 drafts of the harder tasks, one Qwen3.8 review and one DeepSeek
  revision), control and the reviewer's input twice, two samples each. Counts: solved after the revision, passing
  drafts broken by the review.
- Short prompts: the 5 small tasks with the shortest prompts (213-285 tokens in the stored solo run s1:
  py_e_config_merge, py_e_duration, sh_e_ext_count, py_e_flatten, py_e_logstats), seeds 1-5, control and repeat,
  round 1. In the stored solo runs s1-s3, round 1 passes 2-3 of these 5 per seed, so there is room for a gain. Conditional
  since Dec 14: runs only if D1 shows a sign of a gain (repeat 2+ task-runs over control, overall or in the
  shortest length group).

Tables: pending.

## Limits

- Seeds do not fix replies here (rules 10-11): one or two tasks is noise; control runs twice.
- The runs share DeepSeek with other jobs; load is in `results/prompt-repeat/server-load.tsv`.
- The padding text is English prose, the prompts are task text with code; equal characters do not give exactly
  equal tokens.

## Flag check (Dec 13, one task, one sample, under load)

py_e_config_merge, seed 1, round 1: control, repeat and padding all solved. Prompt tokens 213, 388 and 378 (the
padding is 3% shorter in tokens than the repeat). The server reports no cached tokens. Minutes 5.9, 3.9 and 8.5,
with three other jobs on DeepSeek. Files in `results/prompt-repeat/smoke`.

## Reproduce

```
EVAL=.../burnish-repeat/eval/coding STORED=~/burnish/eval/coding/results stack/scripts/rounds-next.sh repsmoke  # flag check
REPEAT_SETS="joined joined2" EVAL=... STORED=... stack/scripts/rounds-next.sh repeat  # D1 (harder tasks); `repshort` (D3 short prompts) if D1 shows a sign
REPEAT_SETS=small EVAL=... STORED=... stack/scripts/rounds-next.sh repeat  # D1 on the 29 small tasks (not run)
python3 results/prompt-repeat/table.py                                   # all D tables
```
