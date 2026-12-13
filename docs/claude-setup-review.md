# ~/.claude after the FF study: remove, add, keep

Checked against [ff-study.md](ff-study.md) (Summary, Findings 1-11, Recommendations) and the
`setup-feedback/reference.md` evidence table. Covers the host files sent on Dec 1: `CLAUDE.md`, the `settings.json`
hooks block, `hooks/syntax_check.py`, `hooks/check_gate.py`, `skills/quick-win`, `skills/setup-feedback`. Other
hooks, agents and commands were not sent and are not reviewed here.

`[diff]` = in `claude-ff.diff` (Dec 1). Both `claude-ff.diff` and `claude-config.diff` (Dec 6) were applied to
~/.claude on Dec 13 and then deleted, except the `diagnosing-bugs` hunk ("a fix that fails the loop twice: stop"),
dropped because it contradicts the four-attempt cap below. `[L]` = measured in llm_coder on local models (DeepSeek, Qwen); for Claude it
is a reasonable default, not proven.

## 1. Remove

| what | where | why | status |
|---|---|---|---|
| awk rule: no `'` inside a single-quoted awk/sed/jq program | `CLAUDE.md`, Code, Shell line | `[L]` measured on Qwen only: 13.3 vs 11.0 of 29 first-attempt, and the seeds disagree; DeepSeek's failures are logic errors, not syntax (Finding 8). Rules in the always-loaded file cost tokens on every turn (`[P]` +20% cost, no gain), and the syntax hook already catches the error after the edit | `[diff]`; "run new or changed shell scripts once" stays |
| "or a real run" as something to verify against | `CLAUDE.md`, Quality, Verify line | A real run checked against the output you expect is the smoke step. `[L]` Finding 4: of 56 smoke catches only 11 ended in a passing file; Finding 10: smoke off, 0.970 vs 0.988 at 1.45x the time | `[diff]`: tests, literal task examples or a committed file only |
| "blocks the stop once on failure" | `setup-feedback/SKILL.md` | Wrong: `check_gate.py` blocks up to `MAX_BLOCKS` times (2 then, 4 since Dec 13) | `[diff]` |
| `SKILL.md.bak-20261128-164141` | `skills/quick-win/` | Leftover backup next to the live skill | delete by hand |

## 2. Add

| what | where | why | status |
|---|---|---|---|
| A without-tests check is judged against the task's literal examples or what the user stated, never against predicted output | `quick-win/SKILL.md`, Rules | "One command with before/after output" left it open who decides whether the after output is right; `[L]` Finding 4 | `[diff]` |
| Never let a model judge a mismatch between a run and a predicted output | `CLAUDE.md` Verify line, `setup-feedback` step 2, `reference.md` | `[L]` Finding 9: judge "expectation wrong" was right on 9 of 17 and cleared failing attempts on tasks every no-FF seed solves; judged smoke 0.981 vs no FF 0.988 | `[diff]` |
| `check.sh` gets no smoke step, judged or not | `setup-feedback/SKILL.md` step 2 | Keeps the skill from building one when a repo has no tests; expected values come only from tests, committed files or literal task examples | `[diff]` |
| Name a check command only for agents that can run it; no "check your work" line for tool-less models | `setup-feedback/SKILL.md` step 4 | `[L]` Finding 5: the line made Qwen3.8 send made-up tool calls instead of the file, pass@2 18 to 8. Matters for `AGENTS.md` files that local models also read | `[diff]` |
| awk and Kotlin rules only where Qwen writes code | `setup-feedback` step 4, `reference.md` row | The rules move to Qwen writer prompts / that repo's `AGENTS.md`, not global files. Kotlin: no `\f` or other escapes Kotlin lacks, import what you use, handle `V?` vs `V` (Finding 3) | `[diff]` |
| Final numbers in the evidence table | `reference.md` | Gate fired 0 of 79 after the review on DeepSeek + Qwen3.8 review (costs nothing when silent); draft gate before the review decided 1 task of 41; smoke 0.970 vs 0.988 at 1.45x; judge 9 of 17 | `[diff]` |
| Kotlin compile in a repo's `scripts/check.sh` | per repo, via `setup-feedback` | `[L]` the gate can catch 57% of stored Kotlin failures, and 6 of 6 caught attempts were fixed. Not in `syntax_check.py`: a per-file `kotlinc` cannot resolve project dependencies (false alarms) and adds JVM start-up to every edit (not measured here). `setup-feedback` already says "the compiler for the rest"; just make sure Kotlin repos get it | no edit needed; check when running setup-feedback on a Kotlin repo |

Not added: review only after a failed test run. It ran as B2 in [rounds-study](rounds-study.md): no gain over
solo, at solo's cost. `reference.md` now lists it under "Stays off".

## 3. Good, left untouched

| what | where | matches |
|---|---|---|
| Syntax check after each Edit/Write: bash/sh (`-n` + `shellcheck -S error`), Python compile, JSON, TOML, YAML, JS; exit 2 sends the error to the model; a timeout does not block | `hooks/syntax_check.py`, PostToolUse after `format.py` | Finding 1, Summary "compile gate on for every writer": +2.7 of 29, never lost a task, +4% time, no false alarms |
| Stop hook runs `scripts/check.sh` only when the turn changed files, blocks at most 4 times (2 before Dec 13), and lets the stop through with a warning at once when a fix leaves the same failure | `hooks/check_gate.py`, Stop (320 s) + UserPromptSubmit snapshot | Recommendations: one check command, failing output fed back; the cap follows [rounds-study](rounds-study.md) A1; compares against the repo's tests, not a predicted output |
| Keep fixing while each attempt changes the failing output; same failure again, or four attempts, stop and report | `CLAUDE.md` Quality (Dec 13; was two) | [rounds-study](rounds-study.md): rounds 3 and 4 take DeepSeek alone 22.3 → 27.0 of 29. The same-failure stop is not supported: replayed on DeepSeek it loses 11 solves for 4% of rounds (No-progress stop) |
| A review is a reason to look again, not a pass or fail; the check decides | `CLAUDE.md` Quality | `[L]` reviewer flagged 33 of 39 failing and 32 of 39 passing drafts |
| Feedback comes from a program: syntax hook and `scripts/check.sh` decide | `CLAUDE.md` Quality | Recommendations, first point |
| Never weaken tests; fix root causes; say how you know it works | `CLAUDE.md` Quality | Checks only against tests (Finding 4, 6) |
| Behaviour change: test failing before, passing after | `quick-win/SKILL.md` | Finding 6: Python failures are 85% wrong answers that run; only tests catch them |
| Verify step: `scripts/check.sh`, then tests; same failure again, or four rounds, stop | `quick-win/SKILL.md` step 5 | Gate after the final edit, not on drafts (Finding 11) |
| Review step 5b: one low-effort code-review, at most 2 rounds | `quick-win/SKILL.md` | Same role as Qwen3.8 review in the default coder (DS + Qwen3.8 review stays the winner); findings are a reason to look, the check decides. Unmeasured for Claude |
| `check.sh`: seconds, only failures, non-zero exit; expected files change only when the user confirms | `setup-feedback/SKILL.md` step 2 | Recommendations "one check command"; Finding 4 |
| Cut the always-loaded file to rules that change behaviour | `setup-feedback/SKILL.md` step 4 | `[P]` context files +20% cost, no gain |
| "Done when": break a file in place, both hooks report it unprompted | `setup-feedback/SKILL.md` | Checks the harness runs the check, not the prompt (Finding 5) |
| Hooks block order and time limits | `settings.json` | `format.py` before `syntax_check.py`; Stop 320 s above `check.sh`'s 280 s |
