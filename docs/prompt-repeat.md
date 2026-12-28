# Prompt repetition (D1-D3)

Does it help to send the model its prompt twice? Done Dec 15: no. Round 1 on the 12 harder tasks: repeat 8 of 24
against 5 and 6 for two control samples (within noise); on the 5 shortest small tasks: repeat 14 of 25 against
control 16. D2 (full loop) cut, D3 reviewer arm cut.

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

D1 done (Dec 15, 12:19). Round 1, solved of 6 per set and seed, control 1 / control 2 / repeat / padding:

| set | seed 1 | seed 2 |
|---|---|---|
| joined | 2 / 1 / 2 / 1 | 1 / 1 / 1 / 2 |
| joined2 | 1 / 1 / 2 / 0 | 1 / 2 / 3 / 1 |
| total of 24 | 5 / 6 / 8 / 4 | |

Paired task-runs (only first / only second, sign test): control 1 vs control 2 4/4 (p = 1.00); control 1 vs repeat 2/5
(p = 0.45); control 2 vs repeat 3/6 (p = 0.51); padding vs repeat 2/6 (p = 0.29). By prompt length, solved of 8 per
third (control 1 / control 2 / repeat / padding): short (1040-1120 tokens) 2 / 3 / 5 / 1, middle 1 / 0 / 1 / 0,
long 2 / 2 / 2 / 3. Repeat doubles the prompt (1462 to 2885 tokens on joined, 1155 to 2273 on joined2).

D1 result: repeat leads the two controls by 2-3 task-runs of 24, at the noise line (rule 10); the two controls alone
differ in 8 of 24 task-runs. The lead is all on joined2 and on the shortest third; joined shows none (3 / 2 / 3 / 3).
Padding solves no more than the controls, so prompt length alone does not help. No gain beyond noise on the harder
tasks. Table: `python3 results/prompt-repeat/table.py`. Jobs `llm_coder-job-20261215-062204` and `-092355`.

## D2: repeat inside the full loop

Runs only if D1 shows a gain of 2 or more tasks on a set that holds against the noise (control 1 vs control 2).
Cut on Dec 15, 12:25: the D1 lead (joined2 5 against 2 and 3, p = 0.38 and 0.69) is within the spread of the two
controls, so a full-loop run would start from no round-1 gain. D3 short prompts runs instead, since the only sign
in D1 is on the shortest prompts.

## D3: the reviewer and short prompts

- Reviewer (cut Dec 14: review shows no gain in B1-B3 and is not the default, so this cannot change a decision):
  the B1 design (24 stored round-1 drafts of the harder tasks, one Qwen3.8 review and one DeepSeek
  revision), control and the reviewer's input twice, two samples each. Counts: solved after the revision, passing
  drafts broken by the review.
- Short prompts: the 5 small tasks with the shortest prompts (213-285 tokens in the stored solo run s1:
  [py_e_config_merge](tasks/08-small-py_e_config_merge.md), [py_e_duration](tasks/09-small-py_e_duration.md), [sh_e_ext_count](tasks/23-small-sh_e_ext_count.md), [py_e_flatten](tasks/11-small-py_e_flatten.md), [py_e_logstats](tasks/12-small-py_e_logstats.md)), seeds 1-5, control and repeat,
  round 1. In the stored solo runs s1-s3, round 1 passes 2-3 of these 5 per seed, so there is room for a gain. Conditional
  since Dec 14: runs only if D1 shows a sign of a gain (repeat 2+ task-runs over control, overall or in the
  shortest length group).

D3 short prompts done (Dec 15, 13:29). Round 1, solved of 5, control / repeat: seed 1 3 / 2, seed 2 2 / 3, seed 3
3 / 2, seed 4 4 / 4, seed 5 4 / 3. Total 16 / 14 of 25; only control 5, only repeat 3 (sign test p = 0.73). One
control sample only (rule 11). The server had no other request during these runs, unlike D1. D3 result: no gain on
short prompts either; the D1 lead on the shortest third of the harder tasks does not carry over. Table: `python3
results/prompt-repeat/table.py`. Job `llm_coder-job-20261215-092355`.

## Limits

- Seeds do not fix replies here (rules 10-11): one or two tasks is noise; control runs twice.
- The runs share DeepSeek with other jobs; load is in `results/prompt-repeat/server-load.tsv`.
- The padding text is English prose, the prompts are task text with code; equal characters do not give exactly
  equal tokens.

## Flag check (Dec 13, one task, one sample, under load)

[py_e_config_merge](tasks/08-small-py_e_config_merge.md), seed 1, round 1: control, repeat and padding all solved. Prompt tokens 213, 388 and 378 (the
padding is 3% shorter in tokens than the repeat). The server reports no cached tokens. Minutes 5.9, 3.9 and 8.5,
with three other jobs on DeepSeek. Files in `results/prompt-repeat/smoke`.

## Reproduce

```
EVAL=.../burnish-repeat/eval/coding STORED=~/burnish/eval/coding/results stack/scripts/rounds-next.sh repsmoke  # flag check
REPEAT_SETS="joined joined2" EVAL=... STORED=... stack/scripts/rounds-next.sh repeat  # D1 (harder tasks); `repshort` (D3 short prompts) if D1 shows a sign
REPEAT_SETS=small EVAL=... STORED=... stack/scripts/rounds-next.sh repeat  # D1 on the 29 small tasks (not run)
python3 results/prompt-repeat/table.py                                   # all D tables
```
