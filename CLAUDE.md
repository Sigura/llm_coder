# Rules for agents in this repo

This stand measured what makes a coding agent solve more tasks. The same results apply to work here.
Each rule names its number and the doc it comes from (all under docs/).

## Changing code and scripts

1. A tool decides, never your own reading. Before you call a change done, run something that can fail: the script,
   its table.py, a syntax check, a test. Say in the report what you ran and what it printed.
   (The DeepSeek reviewer flagged 33 of 39 failing drafts and 32 of 39 passing ones: thinking-check.md, Review.
   "Check your work" with no tool cut Qwen3.8 from 18 to 8 solved of 29: ff-study.md, Summary.)
2. Cheap check first: `python3 -m py_compile`, `bash -n`, kotlinc where installed, before the slow run.
   (Compile gate: +2.7 of 29 for Qwen3.8 at +4% time, never lost a task; on DeepSeek it fired on 0 of 79 attempts
   after the review, so it costs nothing there: ff-study.md, Summary.)
3. When a check fails, fix from its output. Expect more than one round; up to four is normal.
   (Between two and four rounds DeepSeek alone went 22.3 → 27.0 of 29 and 5.0 → 9.5 of 12: rounds-study.md, A1
   and Solved and quality.)
4. After each fix, run all checks again, not only the one that failed. Look for checks that passed before.
   (The keep-best guard fired 5 times in 41 live rounds: rounds-study.md, Keep-best guard. In 10 of 60 failed
   task-runs the rewrite broke tests that had passed: joined-failures.md, Classes.)
5. A second opinion is advice. If a review or another model says the code is wrong, confirm it with a run first.
   (Without marks, one review broke 5 of 8 passing drafts: rounds-study.md, B1. Over four rounds reviews fixed a
   failing draft directly in 4 of 45 cases: rounds-study.md, B3.)
6. Do not write expected values from memory. Get them by running a trusted version or from the task text.
   (Model-written tests were valid on the reference for 6 to 12 of 29 tasks: pair-eval-report.md, Tests-first.
   Of 56 smoke catches against a predicted output, 11 ended in a passing file: ff-study.md, Findings 4.)
7. Check on the real tool versions: Python 3.15.2, bash 5.2.21, mawk 1.3.4, kotlinc 2.4.255-SNAPSHOT (JRE 21.0.10).
   Mark a result from another version as such. (Under Python 3.12, 9 py_release task-runs fail more tests and 4 of
   them flip from solved to failed: joined-failures.md, Python version.)

## Reporting numbers

8. Recount from the result files, then write. Every table has a script that rebuilds it (table.py, *_study.py).
9. Give per-seed values next to every mean. Mark a single seed or a single sample as such.
10. A difference of one or two tasks, or a quality gap under about 0.03, is noise. Say so and do not rank on it.
    (One setup moves 2-4 tasks and 0.02-0.04 quality between seeds: pair-eval-winners.md, Winners; ff-study.md,
    Findings 7.)
11. Seeds do not fix replies on this server. A repeated run is a new sample. A claim about an effect needs two
    samples of the control arm to show the noise. (Same seed and prompt gave different replies: rounds-study.md,
    Limits. Two samples of one setup differed by 4 against 1 task-runs: rounds-study.md, B2.)
12. Say what differs between arms besides the thing under test: engine, guard, day, server load, task text.
    (Example: DeepSeek on llama.cpp Q2 against KT FP8 hid an engine effect in early gains: pair-eval-winners.md.)
13. If a new result reverses an older finding, rewrite it in every doc that states it, and name those docs in the
    report.

## Tried, no gain (reopen only with a new reason)

- A model's verdict as a gate (rule 1).
- A reviewer that joins only after a failed round: 9.5 / 8.0 vs 9.5 of 12 for solo (rounds-study.md, B2).
- The keep-best guard: fired 5 times, none solved later (rounds-study.md, Keep-best guard).
- Token confidence as a pass or fail signal: AUC 0.55-0.56 (rounds-study.md, Token confidence).
- Pointing the writer at its least confident lines: 8 vs 11 of 26 (rounds-study.md, A3). Naming them to the
  reviewer: 20 vs 19 of 24 after four rounds (rounds-study.md, B3).
- The smoke run with a predicted output, judged or not (ff-study.md, Summary).

## Owner's rules

- Do not switch the owner's working branch. Use a separate worktree for your own branch.
- No AI note in commits or PR text.
- Plain English, short sentences.
