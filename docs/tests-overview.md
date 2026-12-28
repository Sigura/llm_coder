# What we tested and what came out of it

A plain-language overview of every speed and quality test in this repo, Nov 13 to Dec 13, 2026. Each row
names what was tried, what it was compared with, and the result. The linked study docs have the details and
raw numbers. The bottom line comes first, then the tests by area.

## The setup in one paragraph

One machine runs local AI models that write and review code. It has 4 graphics cards (three RTX 4090 and one RTX
3090 Ti, 24 GB each), two CPU sockets with 8 memory nodes, and 503 GB of RAM. The main model, **DeepSeek V4.1 Flash**,
is far too large for the cards. Most of it, the "experts", stays in RAM and runs on the CPU, and only the busiest
parts run on a card. Two smaller models fit on one card each: **Qwen3.8-27B**, a solid coder at ~35 tok/s, and
**Qwen3.6-35B MTP**, a weak but very fast coder at ~210 tok/s. Two engines were tried for DeepSeek: **llama.cpp**
and **KT** (SGLang + KTransformers).

## How we measure

| Term | Meaning in simple words |
|---|---|
| prefill (pp), tok/s | how fast the model reads the prompt. It sets the wait before the first word |
| decode (tg), tok/s | how fast the model writes its answer |
| 29 tasks | the coding test set: 16 Python, 9 bash, 4 Kotlin tasks, each checked by hidden tests ([task cards](tasks/index.md)) |
| 12 joined tasks | a harder set of multi-part tasks, each with 18–71 hidden tests ([task cards](tasks/index.md)) |
| pass@1 / pass@2 | tasks solved on the first try / within two tries (the second try sees the failing test output) |
| quality | the share of hidden tests passed, averaged over tasks (1.0 = everything passes) |
| seed | one full repeat of the test set. Most rows are the mean of 3 seeds |
| net [95% CI] | tasks gained minus tasks lost against a baseline, run on the same tasks, with a confidence interval. `*` = the interval excludes 0, so the effect is real and not noise |

**Noise warning.** The same setup can score 2–4 tasks (of 29) apart between seeds, and quality moves by 0.02–0.04.
A one-seed gap of 1–3 tasks proves nothing. That's why most results below use 3 seeds and paired intervals.

## Bottom line: what runs now

| Role | What runs | Why (best evidence) |
|---|---|---|
| main model, port 8080 | DeepSeek V4.1 Flash FP8 on **KT**, GPU 0, 64 CPU threads, **2 requests at once**, prompts under 2,048 tokens read on the CPU | 2.6–3.5x faster prompt reading than llama.cpp at the same writing speed (pp 259 / 560 vs 99.9 / 126.2, tg 13.8 vs 14.1–14.5), and the same coding score (pass@2 20 vs 21, one seed) |
| coder model, port 8086 | Qwen3.8-27B Q6_K, one card | best of six local coders tested (pass@2 15.0 of 25); on GPU 1 since Dec 8 |
| default coding setup | DeepSeek writes, **Qwen3.8 reviews**, **compile gate** after the revision | highest quality of all setups (0.988–0.989). At 2 rounds pass@2 27.0 of 29 vs 22.3 for DeepSeek alone, net +4.7 [+2.0, +7.3] *. At 4 rounds DeepSeek alone reaches 27.0 and the review leads by +1.3 [−0.7, +3.3], noise (A1): the review wins clearly only at 2 rounds |
| Qwen-only coding (no DeepSeek) | Qwen3.8 + compile gate + writer rules2; tests first with a Qwen3.8 navigator for best score | gate: +2.7 of 29, never loses a task, +4% time |
| fast, cheap answers | Qwen3.6 MTP (configured; not running on Dec 8) | 205–215 tok/s, but only 9.3 of 29 tasks |

## Must-have findings (keep doing these)

| # | Finding | Compared with | Result |
|---|---|---|---|
| 1 | **A second look at the code** (a review, or a pair partner) | DeepSeek alone, KT | at 2 rounds, +4 to +5 tasks of 29 for every DeepSeek setup with a second look: review by Qwen3.8 +4.7 *, review by DeepSeek +4.0 *, DS+DS pair +3.3 *. Which model looks matters less: the top setups are within noise of each other. At 4 rounds DeepSeek alone reaches 27.0 and Qwen3.8's review leads by only +1.3 [−0.7, +3.3], noise (A1) |
| 2 | **Qwen3.8 as the reviewer** | DeepSeek reviewing itself | 27.0 / 0.988 vs 26.3 / 0.973 at 2 rounds, a tie on tasks, but cheaper: the reviewer runs on its own card, with no second call to the slow main model |
| 3 | **KT engine for DeepSeek** | llama.cpp, same model | prefill 259 vs 99.9 tok/s (8k prompt) and 560 vs 126.2 (44.5k); first token on a 44.5k prompt ~79 s vs ~352 s. Decode 13.8 vs 14.1–14.5. Repeat prompts: 7,151 tok/s from KT's prefix cache; llama.cpp has none across requests |
| 4 | **2 requests at once on KT** | 1, 3 and 4 | per request: 2 at once 10.7 tok/s each, 3 at once ~5, 4 at once ~3. Total output is best at 2 (~13 tok/s, falling to ~11 and ~10) |
| 5 | **Compile/syntax gate** (run `bash -n`, `py_compile`, `kotlinc` on the answer and let the model fix what fails) | no gate | Qwen3.8 alone: pass@2 17.3 vs 14.7, net +2.7, +4% time, never lost a task, no false alarms. On DeepSeek it almost never fires (0 of 79 attempts after review), so it's free |
| 6 | **CAP_SYS_NICE for the KT container** (lets KT pin memory to the right CPU socket) | no capability | without it, a start with full RAM gave decode 7.5–8.1 instead of ~15. With it, starts at 0.6–51 GB free per node gave pp 265 / 448, tg 16.2–17.2 / 15.8 |
| 7 | **Spread the model's pages over all memory nodes when warming the cache** (llama.cpp) | one `dd` read stream | decode 2.9 → 9.3 in the bench, 5.9 → 12.8–13.0 on the server. One stream puts everything on 1–2 of 8 memory nodes |
| 8 | **MoE expert cache in spare VRAM** (llama.cpp `--moe-cache-mib`) | no cache | decode 12.9 → 16.7–17.4 |
| 9 | **One model per card** | two models sharing | DeepSeek loses nothing (12.8–12.9 → 13.0–13.1); Qwen3.6 loses 12% when both run (153.6 → 134–136) |
| 10 | **MTP speculative decoding for Qwen3.6** | the same model without MTP | 153–154 → 205–215 tok/s (+39%), 91% of drafted tokens accepted, quality within noise |
| 11 | **Thinking off for the Qwen coders** | thinking on | Qwen3.6: 4 of 17 solved in 447 s without thinking vs 2 of 17 in 5,311 s with it (half the replies hit the 32k cap) |
| 12 | **Qwen3.8-27B as the local coder** | five other local models | pass@1 / pass@2 of 25: Qwen3.8 10.0 / 15.0, GSQ IQ3_S 7.0 / 13.7, Coder-Next IQ3_S 6.3 / 10.0, Qwen3.6 6.0 / 9.3, rco-37g-r2 5.3 / 8.7, Qwen3.6 MTP 6.7 / 8.3 |
| 13 | **Checks compare against real tests or literal task examples**, never against output a model predicted | model-predicted expected output | a model judging "is my code or my expectation wrong?" was right on 4 of 10 cases in one run and 9 of 17 overall; it let real bugs through |
| 14 | **The driver (the model that writes the file) decides the score** | weak driver with a strong planner | every pair with DeepSeek writing scores 23–26 of 29. Every pair with Qwen3.6 writing scores worse than Qwen3.8 alone (9–14 vs 15.7) |
| 15 | **KT reads prompts under 2,048 tokens on the CPU** (`KT_GPU_STREAM_PREFILL=2048`) | wrapper default 512: every prompt of 512+ tokens copies all experts to GPU 0 first | time to the first token, median: 512–1,023 tokens 30 → 8 s, 1,024–1,535 30 → 12.5 s, 1,536–2,047 30 → 18 s; 2,048+ unchanged at ~31 s. About 2/3 of salve's prompts are in the faster range |
| 16 | **Two more rounds with test feedback** (4 instead of 2) on the 12 joined tasks ([rounds-study.md](rounds-study.md)) | the stored 2-round runs | solved per seed: DeepSeek alone 5.0 → 9.5, DS + Qwen3.8 review 6.0 → 9.5. DeepSeek alone with 4 rounds beats review with 2 (9.5 vs 6.0) at 34 vs 76 min per solved task. Most of the gain comes in round 3. No test fitting in the 16 new solves. The keep-best guard fired 5 times and never led to a solve |

## Useless or worse (don't use)

| What | Compared with | Result | Verdict |
|---|---|---|---|
| **Smoke run** (the model runs one example and predicts the output) | default setup without it | quality 0.970 vs 0.988 at 1.45x the time; its rewrites broke tasks every no-smoke seed solves | worse |
| Smoke run judged by a model | without it | 22 / 26 / 0.981 vs 0.988; it passed 6 failing attempts | worse |
| "Check your work before replying" in the prompt of a model with no tools | without that line | Qwen3.8 pass@2 18 → 8: it wrote fake tool calls instead of code | much worse |
| First version of writer rules (rules v1) | no rules | 4 / 8 vs 13 / 15 (one seed), stopped | worse |
| Writer rules2 for DeepSeek | gate alone | 20 / 23 / 0.953 vs 18 / 28 / 0.989 (one seed) | worse or noise: rules stay Qwen-only |
| Compile gate before the review too | gate after the revision only | fired on 1 of 41 drafts; 17 / 23 / 0.949 | no effect |
| Review only when the checks fail | review every attempt | 21 / 27 on 29 tasks (no gain), 5 vs 11 of 12 on the hard set | worse: most review fixes come on attempts whose checks pass |
| Third try instead of a review | review | 25.7 vs 27.0, net −1.3 [−3.0, +0.3], not cheaper | worse |
| Placebo review ("a reviewer found problems, re-check", no real review) | real Qwen3.8 review and DeepSeek alone | 3 seeds: pass@2 25.7, quality 0.953 vs review 27.0 / 0.989; vs alone +3.3 [+0.3, +6.7] *. About 70% (3.3 of 4.7) of the review's task gain comes from the second pass itself, but quality is clearly lower. (Seed 3 is from `config_study.py`, newer than `config-study.md`) | keep the real review |
| Qwen3.6 as reviewer of Qwen3.8 | Qwen3.8 alone | 16.7 vs 15.7; the early +3.8 was noise | no effect |
| Qwen3.6 as navigator (planner) | Qwen3.8 alone / DeepSeek alone | 14.0 vs 15.7 for Qwen3.8; with DeepSeek driving 23.0 vs 22.3 | worse / no effect |
| Tests first (navigator writes tests, driver codes against them), DeepSeek writing | plain pair | pass@1 up (21.3 vs 19.7) but pass@2 not (24.0–26.0 vs 25.7–26.0) at ~2x the time | no gain at pass@2 |
| Keep the unrevised file when the revise reply has no code | plain pair | 25.3 vs 25.7; the rescue never triggered | no effect |
| Thinking on for the DeepSeek checker | thinking off | balanced accuracy 0.60 vs 0.50 on 20 drafts, ~10x the time (23 vs 2.3 min per draft) | not worth it |
| OpenCode free-running agent with DeepSeek | the eval harness | 0 of 4 builds passed; it looped on debugging (100 bash runs) | worse (small sample) |
| KT with 3 or 4 requests at once | 2 at once | total output ~11 and ~10 tok/s vs ~13 | worse |
| DeepSeek 2-bit (UD-Q2_K_XL) on llama.cpp over 3–4 cards, for faster prefill | KT on one card | 4 cards: pp 86–92 / 44–129 vs 265 / 448 | worse: KT is 2.9–3.4x faster |
| GSQ-RCO IQ2_XXS (smaller DeepSeek file) | unsloth UD-Q2_K_XL | decode 2.4–2.5 vs ~12 | much worse (its kernels are CPU-bound here) |
| DSpark draft model for DeepSeek | no draft | 11.2–12.2 → 9.1–10.1 | worse |
| Xolotl engine | llama.cpp | prefill 1.6–1.9x faster, decode 2–4x slower (4.0–7.3 vs 14.1) | worse for coding |
| 4 cards for DeepSeek on llama.cpp | 2 cards | 8.2 vs 11.2–12.2 | worse |
| More CPU threads (64–96) on llama.cpp | 48 threads | 96 → 8.3, 64 → 9.2, 48 → 9.6 | worse |
| Two DeepSeek servers instead of 2 slots in one | one server, 2 slots | +8% total, but takes two more cards | not worth it |
| One CPU socket per server | both sockets | single stream 11.5 → 9.7–10.9 | worse |
| `--load-mode none` | default | 7.1 → 4.9 | worse |
| `-ub 6144` / `-ub 8192` (bigger prompt batches) | `-ub 4096` | 6144: decode 11.9 vs 14.1–14.5 with no faster agent turn; 8192: runs out of memory | worse |
| MoE cache share 0.9 / 0.98 / 1.0 | 0.95 | 15.5 / 16.0–17.1 / 12.7 vs 16.7–17.4 | worse |
| `kernel.numa_balancing=0` | on | pp 78.6 vs 74.0, tg 16.3 vs 16.9 | no effect |
| Context 8k vs 131k | — | no decode change | no effect (so long context costs nothing) |
| Thinking on for the Qwen coders | off | see must-have #11 | much worse |
| Qwen3-Coder-Next with custom RCO quant | Qwen3.8 | better quant fidelity (KLD 0.1210 vs 0.1324) but no task gain for 2x the cards | not worth it |
| Qwen4-35B-A3B (Dec 5) | Qwen3.8-27B | pass@2 16.0 (Q4) and 14.7 (Q6) vs 15.7: a tie. Faster decode (40 / 55–60 vs 31), Q6 needs 2 cards | tie: Qwen3.8 stays, Qwen4 kept ready |
| New 3090 Ti in the DeepSeek pair (Nov 15) | two 4090s | decode 12.8–12.9 vs 12.8–13.0 | no effect (the cheaper card costs nothing) |
| Reviewer only after a failed round (DeepSeek alone in rounds 1-2, Qwen3.8 sees the failed file and test output in rounds 3-4; [rounds-study.md](rounds-study.md) B2) | stored 4-round solo and review | solved at N=4, two samples: harder 9.5 / 8.0 vs 9.5 solo and 9.5 review; small 27.0 / 26.0 vs 27.0 solo and 28.3 review. Costs what solo costs (30-37 vs 34 min per solved on the harder tasks) | no gain over solo; review before the tests stays ahead on the small tasks |
| Writer's 5 least confident lines named to the reviewer in the full review setup, 4 rounds ([rounds-study.md](rounds-study.md) B3) | the same review setup without marks | 12 harder tasks, seeds 1-2, one sample: solved 20 vs 19 of 24 at N=4, 14 vs 9 at N=2 (+2.5 [+0.0, +5.0]); 32 vs 38 min per solved | no gain by round 4; maybe faster, not shown |

## Tests by area

### 1. DeepSeek speed on llama.cpp (Nov 13–20)

DeepSeek V4.1 Flash, 2-bit file (UD-Q2_K_XL), experts in RAM. The question: how to make it write faster.
Details: [deepseek-tg-study](deepseek-tg-study-2026-11-13.md), [two-model](two-model-2026-11-13.md),
[token-speed §1–2](token-speed.md).

| Test | Baseline | Result | Verdict |
|---|---|---|---|
| Spread page-cache warm-up over all memory nodes | one read stream | decode 2.9 → 9.3 (bench) | adopted |
| Evict other models' pages before warming | no eviction | stops 50–80 GB re-reads per run | adopted |
| Expert placement per card (`-ot`) | `--n-cpu-moe` | 4 cards 6.6 → 11.75 | adopted, later replaced by the MoE cache |
| 2 cards, 48 threads, `--poll 0`, no draft | 4 cards, 64 threads | decode 8.2 → 11.2–12.2; frees 2 cards for the Qwens | adopted |
| `--poll 0` | `--poll 50` | 12.9 → 13.5 | adopted |
| 2 slots in one server | 1 slot | total 11.5 → 14.3 tok/s (+24%) | adopted |
| MoE expert cache 23,936 MiB, share 0.95 | no cache | decode 12.9 → 16.7–17.4 | adopted |
| `-ub 4096` (cache cut to 16,896 MiB) | `-ub 2048` | prefill 69.2 → 99.8 (8k), 78.6 → 122.1 (44.5k); decode 16.3 → 14.5–14.8; a 14.5k agent turn ~257 s → ~195 s | adopted (prefill dominates agent work) |
| Page cache even vs uneven across nodes | — | 12.8–13.0 vs 5.9 | the cache layout matters more than which card |
| Power changes Nov 20 (C2 off, undervolting) | Nov 19 | DeepSeek 6–21% slower | accepted for stability; the two changes were not separated |

### 2. DeepSeek on KT (Nov 20 – Dec 8)

Details: [speed-comparison](speed-comparison-2026-11-21.md), [token-speed §2–4](token-speed.md).

| Test | Baseline | Result | Verdict |
|---|---|---|---|
| KT, one 4090, 64 threads | llama.cpp on 2 cards | pp 259 / 560 vs 99.9 / 126.2; tg 13.8 vs 14.1–14.5 | adopted (default since Nov 22) |
| KT coding quality | llama.cpp | pass@2 20 vs 21, hidden tests passed 24.7 vs 25.1 (one seed); tool calls 4 of 4 | equal |
| KT prefix cache on a repeated 44.5k prompt | first read | 560 → 7,151 tok/s | big win for agent sessions |
| KT on 2 cards (GPUs 0,3) | 1 card | pp 387–396 / 734–746 but decode 10.4–13.1 | not adopted: decode drops, and the stack runs KT on one card |
| 3 or 4 requests at once (Dec 7) | 2 at once | per request 4.6–5.3 and 2.8–3.3 tok/s vs 10.6–10.8 | rejected, 2 stay |
| Restart with RAM full, before CAP_SYS_NICE (Dec 7) | start with 396 GB free | decode 7.5–8.1 vs 14.6 / 14.8 | fixed by CAP_SYS_NICE |
| Restart with CAP_SYS_NICE (Dec 7) | — | 0 binding errors (1,792 before); pp 265 / 448, tg 16.2–17.2 / 15.8 | adopted |
| Prefill threshold `KT_GPU_STREAM_PREFILL` (Dec 8, PR #23) | wrapper default 512 | from ~1,300 logged prompts: 512+ tokens cost a fixed ~30 s (30.0 s + 0.65 s per 1k tokens), below 512 the CPU path costs 3.9 s + 8.0 s per 1k tokens. Set to 2048 and measured on live judge traffic after the restart (Dec 8 11:52–12:18, 61 prompts under 2,048 tokens): 3.5 s + 7.35 s per 1k tokens; median 8 s at 512–1,023 tokens, 12.5 s at 1,024–1,535, 18 s at 1,536–2,047 (each 30 s before). 2,048+ tokens: still ~31 s | adopted |
| Hot-expert GPU cache stopping silently (Nov 22) | normal | decode 18–20 → ~14.8 until a restart | open, watched |

### 3. Qwen models and the choice of coder (Nov 13–16, Dec 5)

Details: [two-model](two-model-2026-11-13.md), PR #20 (Qwen4).

| Test | Baseline | Result | Verdict |
|---|---|---|---|
| Six local coders, 25 tasks, 3 seeds | each other | Qwen3.8-27B best: 10.0 / 15.0 | Qwen3.8 adopted |
| Qwen3.6 MTP | same model without MTP | 153–154 → 205–215 tok/s, quality within noise | adopted |
| Qwen3.6 thinking on (8k / 32k cap) | thinking off | 0 / 17 and 2 / 17 vs 4 / 17, 12x slower | off |
| Two models on separate cards at once | each alone | DeepSeek no loss, Qwen3.6 −12% | adopted |
| Coder-Next RCO quants (KLD vs bf16) | uniform quant | rco-37g 0.1230 vs 0.1324 (7% better) | not adopted: no task gain for 2x cards |
| Qwen4-35B-A3B Q4 / Q6 | Qwen3.8-27B | pass@2 16.0 / 14.7 vs 15.7; decode 40 / 55–60 vs 31; prefill at 29k 726 / 2,922–3,580 vs 2,131–2,165 | tie: kept ready, not switched |

### 4. Coding setups: solo, review, pair (Nov 15 – Dec 6)

A **review**: one model writes, another reads the code and asks for one revision. A **pair**: a navigator plans and
reviews, a driver writes the file. All on 29 tasks, 3 seeds, compared with DeepSeek alone on KT (pass@2 22.3,
quality 0.920). Details: [pair-eval-winners](pair-eval-winners.md), [report](pair-eval-report.md),
[findings](pair-eval-findings.md), [config-study](config-study.md).

| Setup | pass@2 of 29 | quality | net vs DeepSeek alone | Verdict |
|---|---|---|---|---|
| DeepSeek + Qwen3.8 review | 27.0 | 0.988 | +4.7 [+2.0, +7.3] * | **default** |
| DeepSeek + DeepSeek review | 26.3 | 0.973 | +4.0 [+1.0, +7.3] * | equal, costs a second main-model call |
| pair: nav Qwen3.8, driver DeepSeek | 26.0 | 0.968 | +3.7 [+0.3, +7.0] * | equal |
| pair: nav DeepSeek, driver DeepSeek | 25.7 | 0.971 | +3.3 [+0.3, +6.7] * | equal; alternative for large multi-part tasks |
| placebo review (no real review) | 25.7 | 0.953 | +3.3 [+0.3, +6.7] * | the second pass alone gives most of the gain, at lower quality |
| DeepSeek alone, 2-bit llama.cpp | 23.0 (seeds 2-3; 24.7 with the pieced-together seed 1) | 0.938 | +0.7 [−3.0, +4.3] | the 2-bit file costs nothing measurable |
| pair: nav Qwen3.6, driver DeepSeek | 23.0 | 0.930 | +0.7 [−2.3, +3.7] | no gain |
| DeepSeek alone, KT (baseline) | 22.3 | 0.920 | — | — |
| Qwen3.8 + DeepSeek review | 20.3 | 0.902 | −2.3 [−7.0, +1.8] | lifts Qwen3.8 (15.7 alone), but needs KT |
| pair: nav DeepSeek, driver Qwen3.8 | 21.0 | 0.897 | −1.3 [−5.3, +2.7] | helps Qwen3.8, not DeepSeek |
| pair: Qwen3.8 with itself | 18.3 | 0.843 | −4.0 [−9.0, +1.0] | small gain over Qwen3.8 alone at 2.4x time |
| Qwen3.8 + Qwen3.6 review | 16.7 | 0.831 | −5.7 [−9.7, −1.7] * | no gain over Qwen3.8 alone |
| Qwen3.8 alone | 15.7 | 0.825 | −7.2 [−10.8, −3.7] * | fast (2.7 min per solved task) |
| pair: nav Qwen3.6, driver Qwen3.8 | 14.0 | 0.803 | −8.3 [−12.0, −5.0] * | worse than Qwen3.8 alone |
| Qwen3.6 MTP alone | 9.3 | 0.690 | — | fastest (1.5 min per solved task), weakest |

The hard set (12 joined tasks, 2 seeds) confirms only one thing: DeepSeek alone is last (5 and 5 of 12). Every setup
with a second look scores 6.0–7.5 of 12, and no ranking between them holds up. Without fast feedback, [sh_ops](tasks/35-joined-sh_ops.md) is
solved by no setup. Rescored twice on Dec 9 after five test fixes ([joined-failures.md](joined-failures.md)).

### 5. Fast feedback: automatic checks before scoring (Nov 26 – Dec 1)

After the model answers, cheap checks run, and on failure the model gets up to 2 fix rounds (this study; the live cap is now four, see
[rounds-study](rounds-study.md)). Details:
[ff-study](ff-study.md), [claude-setup-review](claude-setup-review.md).

| Check | Writer | Result vs no checks | Verdict |
|---|---|---|---|
| Offline replay of 2,054 stored failures | all | a compile gate catches 14%: Kotlin 57%, bash 21%, Python 2%; DeepSeek 6%, Qwen3.8 15% | it helps weak writers and Kotlin, barely helps DeepSeek |
| Compile gate | Qwen3.8 | 17.3 vs 14.7, net +2.7, never lost a task, +4% time | **adopted** |
| Compile gate + writer rules2 (awk quoting, Kotlin pitfalls) | Qwen3.8 | 17.7 vs 14.7, pass@1 13.3 vs 11.0; seeds disagree | adopted for Qwen writers only |
| Compile gate | DeepSeek + Qwen3.8 review | 27.0 vs 27.0, fired on 0 of 79 attempts | adopted (free) |
| Smoke run | Qwen3.8 | +3.0, only +0.3 over the gate, at 1.6x the gate's time | not adopted |
| Smoke run | DeepSeek + Qwen3.8 review | 26.3 / 0.970 vs 27.0 / 0.988, 1.45x time | worse |
| Smoke run | DeepSeek pair | 27.0 vs 25.7 at 1.8x time; ~0.3 tasks really from the checks | not worth it |

### 6. Thinking mode (Nov 25–26)

Thinking means the model reasons at length before answering. Details: [thinking-check](thinking-check.md).

| Test | Baseline | Result | Verdict |
|---|---|---|---|
| DeepSeek navigator catching broken drafts | thinking off | balanced accuracy 0.60 vs 0.50 (20 drafts), 23.4 vs 2.3 min per draft | not adopted |
| DeepSeek reviewer catching broken drafts | thinking off | 0.60 vs 0.50, 22.1 vs 1.5 min | not adopted |
| Qwen3.8 writing valid tests | thinking off | 16.5 vs 6 of 29 valid test files, at 14.5 vs 1 min per task | big gain in isolation; end-to-end effect untested |

### 7. Engine work inside the KT wrapper

Measured on different hardware (2 × EPYC 7452, 2 × RTX 5070 Ti), so the numbers don't transfer
here one to one. Details: `llm/engines/alt/kt-wrapper/docs/optimizations.md`.

| Kept (examples) | Gain |
|---|---|
| FP8 split-K GEMM for decode | +40% decode |
| Hot experts on the GPU from recorded routing | decode 18 → 23.5 |
| GPU-streamed CPU experts for prefill | prefill ~74 → 270 tok/s |
| Prefill lend (borrow free KV memory during prefill) | 8k prompt 257 → 602 tok/s |
| Parallel load prefetch | ready in 243 s instead of 740 s |

| Rejected | Why |
|---|---|
| Deferred experts | faster (11.9 → 19.1) but the output fell apart |
| 10 resident experts per layer | halves the KV cache |
| Expert placement from 1017's own routing | slower (36.06 → 35.56) |
| Several CPU decode micro-optimisations | slower or no change |

### 8. More rounds and the reviewer (Dec 9 – 13)

Follow-ups to the rounds study, on DeepSeek V4.1 Flash (KT) with Qwen3.8 as the reviewer. Details:
[rounds-study](rounds-study.md), sections A1 to B3 and No-progress stop.

| Study | What was tried | Result | Verdict |
|---|---|---|---|
| A1 | 29 small tasks, 4 rounds instead of 2 | DeepSeek alone 22.3 → 27.0, review 27.3 → 28.3 of 29; review gain +5.0 [+2.3, +7.7] at 2 rounds, +1.3 [−0.7, +3.3] at 4 | with 4 rounds solo is level with the review |
| A2 | rounds 3-4 see only half of the tests | 9.0 / 9.5 of 12 vs 9.5 / 9.5 with all tests; held-out quality rises too | the fixes are real, not test fitting |
| A3 | round 3 told the 5 least confident lines | 8 of 26 solved with the pointer, 11 without | no gain |
| B1 | the reviewer told the writer's 5 least confident lines, one review of a round-1 draft | 6 vs 3 of 24 in both samples; mostly kept solved drafts solved (7 vs 3 of 8) | small gain in one review step |
| B2 | the reviewer joins only after a failed round | 9.5 / 8.0 of 12 vs 9.5 solo; 27.0 / 26.0 of 29 vs 27.0 solo | no gain over solo, at solo's cost |
| B3 | B1's marks in the full review setup, 4 rounds (one sample) | 20 vs 19 of 24 by round 4; 14 vs 9 by round 2 (+2.5 [+0.0, +5.0]) | no gain by round 4; maybe faster, not shown |
| NP | stop a task-run at the first round that repeats the last failing output (replay of all stored 4-round runs, no new calls) | exact match: 23 of 525 rounds saved, 11 later solves lost; looser matches lose 17-22 | not adopted |

### 9. Hosted models (Dec 28)

| Test | Compared with | Result | Verdict |
|---|---|---|---|
| GigaChat-4-37B-A4B API, solo, 2 attempts, 3 seeds | local Qwen3.8 / Qwen4 | pass@2 3.3 vs 15.7 / 14.7 | far below |
| GigaChat-4-708B-A41B API | local Qwen3.8 / Qwen4 | pass@2 15.0 vs 15.7 / 14.7; tests@2 24.42 vs 23.94 / 24.50 | a tie |
| deepseek-v4-flash API (thinks; weights maybe not V4.1 1017) | local DeepSeek V4.1 Flash, no thinking | pass@2 26.7 vs 22.3 | higher, but thinking and weights differ |

Details: [hosted-compare](hosted-compare.md).

## Open questions and untested

- **KT prefill threshold above 2048?** (PR #23): with 2048, prompts under 2,048 tokens are 2–4x faster (8–18 s instead of 30 s). The CPU fit predicts break-even with the 30 s copy at ~3,500 tokens, so 2,048–3,500-token prompts (about 1/3 of salve's) might gain too, but the CPU path above 2,048 tokens is not measured. Gain ~3 min an hour vs ~37 min down per restart: try only at a restart needed for something else.
- **Slow first prompt after a KT restart**: 14 min for 1,593 tokens on Dec 7, 290 s for 8k earlier, 12 min for 351 tokens on Dec 8 (RAM full, steady disk reads, GPU idle). Cause unknown; accepted as a one-off cost per restart, not investigated.
- **`-pin` / `-mlock` and `numactl` modes for llama.cpp**: possible since Dec 7 (SYS_NICE, MEMLOCK unlimited), not
  measured. Dropped Dec 8: Q2 prefills at 86 / 44 tok/s on 4 GPUs vs KT's 259 / 560 on one, so even 2x would not change the choice.
- **Joined placebo runs**: one run stopped after 3 tasks and was not rerun. Low value now: at 4 rounds the real
  review is itself within noise of DeepSeek alone.
- The remaining config-study experiments (IQ3_S reviewer, Qwen-only best setup, long context, sampling, given vs
  hidden tests, OpenCode loop): planned, waiting for the owner's go.
- **Rounds-study follow-ups** ([rounds-study](rounds-study.md)): more seeds (3-4) for solo and review at 4 rounds on
  the 12 hard tasks, where 1-2 tasks is noise at 2 seeds; a replication with Claude as the writer, since the four-attempt cap in ~/.claude rests on DeepSeek only. A no-progress stop (stop at the first repeated
  failure) was replayed: it saves 4% of rounds and loses 11 solves, so it is not adopted.
- **Escalation** (Qwen3.8 first, DeepSeek only when it fails): simulated at 27.7 of 29 and 6.6 vs 9.5 min per solved
  task, but the simulation used the hidden tests as the trigger, so it's an upper bound.
- **Host hangs** (Nov 13–22) and the Nov 20 power cost split (C2 vs undervolting): unresolved.
- **The 2.5x slower llama.cpp 2-card prefill on Dec 7** vs Nov 19 with the same settings: unexplained.
- **Statistical power**: about 100 tasks would be needed to resolve 3-point differences; more tasks help more than
  more seeds.
