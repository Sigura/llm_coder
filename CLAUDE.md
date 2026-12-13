# Rules for agents in this repo

Drawn from this stand's results; sources in brackets (docs/).

## Changing code and scripts

1. A tool decides, not your reading. Run something that can fail before calling a change done; report what ran
   and what it printed. (Reviewer flagged 33/39 failing and 32/39 passing drafts: thinking-check)
2. Cheap check first: `python3 -m py_compile`, `bash -n`, kotlinc. (Gate +2.7 of 29 at +4% time: ff-study)
3. Fix from the check's output; up to four rounds is normal. (Solo 22.3 → 27.0 of 29: rounds-study A1)
4. After a fix, rerun all checks. (Rewrites broke passing tests in 10 of 60 failed runs: joined-failures)
5. A review is advice; confirm it with a run. (One review broke 5 of 8 passing drafts: rounds-study B1)
6. Expected values come from a trusted run or the task text, never memory. (Model tests valid on 6-12 of 29:
   pair-eval-report)
7. Use the host's tools: Python 3.15.2, bash 5.2, mawk 1.3.4, kotlinc 2.4; mark other versions.
   (Python 3.12 flips 4 py_release runs: joined-failures)

## Reporting numbers

8. Recount from the result files with the table script, then write.
9. Per-seed values next to every mean; mark single seeds or samples.
10. 1-2 tasks or under 0.03 quality is noise; don't rank on it. (pair-eval-winners)
11. Seeds don't fix replies here; an effect needs two control samples. (rounds-study Limits, B2)
12. Name what else differs between arms: engine, guard, day, load, task text.
13. If a result reverses a finding, fix every doc that states it and list them in the report.

## Tried, no gain

Model verdict as a gate; reviewer only after a failed round (B2); keep-best guard; token confidence as pass/fail;
least confident lines for the writer (A3) or reviewer (B3); smoke run with a predicted output (ff-study);
stop at the first repeated failure (11 solves lost: rounds-study).

## Owner's rules

Don't switch the owner's working branch (use a worktree). No AI note in commits or PRs. Plain English, short sentences.
