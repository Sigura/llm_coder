# llm_coder

Local coding models on one host (2x EPYC 7601, 503 GB RAM, 3x RTX 4090 + RTX 3090 Ti): build and serve them,
point OpenCode at them, and measure which model or pipeline writes the best code. The default setup is DeepSeek
V4.1 Flash on SGLang + KTransformers (port 8080) as the main model, and Qwen3.8-27B (8086) as the fast one, the
reviewer and the small model.

| path | what |
|---|---|
| `stack/` | scripts and per-model config to build llama.cpp, download pinned weights, tune, serve and health-check ([stack/README.md](stack/README.md)) |
| `stack/config/models/<id>.env` | everything model-specific; `ENGINE=kt` serves it with KTransformers instead of llama.cpp |
| `stack/scripts/eval_*.py`, `pair_matrix.py` | coding evals on burnish's tasks (below) |
| `quant/` | Qwen3-Coder-Next RCO quantisation pipeline (`quant/run_rco.sh`) |
| `docs/` | measurements and study reports (below) |

Runtime data (engines, weights, keys, logs, results) lives outside the repo in `LLM_ROOT` (`llm/` next to
`stack/` in the devbox, `/srv/llm` on a systemd host). Every script has `--help`, and the ones that change
something have `--dry-run`.

## Serving

```bash
cd stack
make check M=qwen3.8-27b                         # pre-flight: tools, GPUs, RAM, disk, port
make build                                       # llama.cpp pinned in versions.lock
make download M=qwen3.8-27b                      # resumable, sha256-verified
make bench M=qwen3.8-27b                         # tunes the .env for this machine
sudo make install M=qwen3.8-27b                  # systemd unit + health check

scripts/llm-serve.sh --dry-run deepseek-v4.1-flash-1017-fp8   # print the command: KTransformers on GPU 0, port 8080
scripts/llm-serve.sh deepseek-v4.1-flash-1017-fp8             # run it in the foreground (~8 min to load)
scripts/llm-status.sh qwen3.8-27b                # what a served model is doing now
scripts/llm-panel.sh                             # console panel: models, RAM per NUMA node, GPUs
scripts/telemetry.sh "$LLM_ROOT/logs/telemetry-$(date +%Y%m%d).log"   # one line a second, survives a host hang
```

## Using the models

```bash
stack/scripts/opencode-local.sh                  # OpenCode here: DeepSeek default, Tab switches to Qwen3.8
stack/scripts/opencode-local.sh --auto           # through the router: Qwen3.8 up to 48k prompt tokens, then DeepSeek
stack/scripts/llm-router.sh                      # the router alone on :8090 (model "auto")
stack/scripts/llm-review.sh --task "parse INI with interpolation" src/ini.py   # independent review: OK or path:line: problem -> fix
stack/scripts/llm-review.sh --diff --task "fix the off-by-one in paging"       # review the uncommitted diff
```

## Other devbox projects: OpenCode on the local models

Any devbox project can run OpenCode on this host's models instead of Claude, with the setup that won the coding
eval ([winners](docs/pair-eval-winners.md)): DeepSeek writes, Qwen3.8 reviews every turn's diff. devbox's side is
documented in `/usr/local/share/devbox/docs/opencode.md`.

**1. The servers run as shared devbox services of llm_coder** (`--shared` publishes the port to other containers;
without it they can't reach it). The two running now (`devbox serve ls` in `~/llm_coder`):

| service | port | model | started with |
|---|---|---|---|
| `judge` | 8080 | DeepSeek V4.1 Flash on KT | `bash -lc 'cd ~/llm_coder && stack/scripts/llm-serve.sh deepseek-v4.1-flash-1017-fp8'` |
| `qwen38` | 8086 | Qwen3.8-27B | `bash -lc 'cd ~/llm_coder && CUDA_VISIBLE_DEVICES=GPU-65981e45-88b8-a28c-de00-90dd2b063c3d stack/scripts/llm-serve.sh qwen3.8-27b'` |

Qwen3.6 MTP (8085) is not a standing service and is commented out in the provider file. To use it as the small
model, serve it on a free GPU (`stack/scripts/llm-serve.sh qwen3.6-35b-a3b-mtp`), restore its line and set
`LLM_SMALL_MODEL=qwen3.6-35b-a3b-mtp`.

**2. The provider file**, once per machine (on the host):

```bash
mkdir -p ~/.config/devbox/llm && ln -s ~/llm_coder/stack/devbox/local.conf ~/.config/devbox/llm/local.conf
devbox llm                                       # each server and whether it answers, the config and tools folders
```

**3. Per project** (on the host):

```bash
cd ~/some-project && devbox llm use --keep local # OpenCode on these models, LLM_PROVIDER=local in .devbox.conf
devbox attach                                    # OpenCode in tmux; devbox llm off goes back to Claude
```

What the project's OpenCode gets:

| | from | what |
|---|---|---|
| main model | `LLM_MODEL` | DeepSeek V4.1 Flash (:8080), 655k context |
| `fast` agent (Tab) | `LLM_AGENTS` | Qwen3.8 (:8086) |
| review after each turn | `LLM_REVIEWER` + devbox's gate plugin | Qwen3.8 gets the task and the diff, answers `OK` or `path:line: problem -> fix`; the coder fixes, at most twice per message |
| syntax check after each edit | gate plugin | `bash -n` + shellcheck, Python's compiler, JSON |
| project check after each turn | gate plugin | the project's `scripts/check.sh`, if it has one (5 min at most); failures go back to the model |
| writer rules | `LLM_CONFIG_DIR` | `stack/devbox/opencode/AGENTS.md` (a copy of `stack/eval/writer-rules2.txt`) |
| `researcher` subagent | `LLM_CONFIG_DIR` | `stack/devbox/opencode/agent/researcher.md`: read-only lookups on Qwen3.8 (edits denied, read-only bash) |
| `/review` | `LLM_CONFIG_DIR` + `LLM_TOOLS_DIR` | `llm-review.sh` on demand |
| your Claude setup | devbox | `~/.claude/CLAUDE.md`, the project's `CLAUDE.md` and `~/.claude/skills` load; `~/.claude/agents` and Claude's hooks don't (the gate replaces the hooks), and skills that call Claude-only tools (sub-agents, `code-review`) don't work as written |
| MCP | devbox | `devbox-gh` (push, PRs), `devbox-jobs`, `telegram` |

### Cookbook: problems seen in practice

Settings in a project's `.devbox.conf` win over the provider file; apply any change with `devbox restart`.

| symptom | cause | fix |
|---|---|---|
| no review findings ever, `devbox llm` shows no reviewer | provider file without `LLM_REVIEWER`/`LLM_CONFIG_DIR`/`LLM_TOOLS_DIR`: DeepSeek alone, the eval's #11 instead of #1 | `devbox llm use --keep local`, or add the three lines from `local.conf` |
| `Unexpected server error` + `AbortError`, then `opencode stopped` | the config folder is mounted read-only and has no `.gitignore`; OpenCode fails to create one (EROFS in its log) | keep `stack/devbox/opencode/.gitignore` in the repo |
| the gate never runs a check | the project has no `scripts/check.sh` | add one (syntax, lint, tests; non-zero exit on failure) |
| `check.sh` runs but no review ever (no `devbox review` child in `/sessions`) | the project is not a git repo: the reviewer gets `git diff HEAD` plus untracked files, empty outside git, and the plugin skips the review silently | `git init`, a `.gitignore` for caches and outputs, `git add -A && git commit -m baseline` (without a commit every turn sends the whole project) |
| `check.sh`: `No module named pytest` | pytest is not in the project's env | add it to the project's `environment.yaml` |
| 40+ `duplicate skill name` warnings at start | the same skills sit in `~/.claude/skills/synced` and `.trash` | empty `~/.claude/skills/.trash` |
| a `~/.claude/agents` agent is missing | OpenCode doesn't read Claude's agents | port it to `stack/devbox/opencode/agent/NAME.md` (`model: ID/ID`) |
| `ECONNRESET` / `model … failed to load` | the `judge` or `qwen38` service is down or reloading (KT takes ~8 min) | `devbox llm`, then `devbox serve ls` in `~/llm_coder` |
| `Failed to fetch models.dev` | OpenCode's online model list, blocked by the firewall | harmless |

OpenCode's log is in the project container's own volume. Copy today's part to `.devbox/logs` (on the host):

```bash
cd ~/some-project && devbox run -- bash -c 'd="${XDG_DATA_HOME:-$HOME/.local/share}/opencode/log"; f=$(ls -t "$d"/*.log | head -1); grep "timestamp=$(date -u +%F)" "$f"'
```

### DeepSeek's API instead of (or next to) the local DeepSeek

For a project that should not depend on this host's GPUs, or when KT is down. The project's code is then sent to
DeepSeek's servers. Put the key in a file, never in `.devbox.conf` or the environment:

```bash
install -m 600 /dev/null ~/.config/devbox/llm/deepseek-api.key && $EDITOR ~/.config/devbox/llm/deepseek-api.key
```

Then a provider file of its own, e.g. `~/.config/devbox/llm/deepseek-api.conf` (it can share llm_coder's folders
and the local Qwen3.8 as reviewer):

```bash
LLM_SERVERS=(
  "deepseek-v4-flash https://api.deepseek.com/v1 key=~/.config/devbox/llm/deepseek-api.key ctx=131072 out=32768"
  "qwen3.8-27b       http://llm-local:8086/v1    key=~/llm_coder/llm/secrets/qwen3.8-27b.key ctx=65536 out=32768"
)
LLM_MODEL=deepseek-v4-flash
LLM_SMALL_MODEL=qwen3.8-27b
LLM_REVIEWER=qwen3.8-27b
LLM_CONFIG_DIR=~/llm_coder/stack/devbox/opencode
LLM_TOOLS_DIR=~/llm_coder/stack/scripts
```

and `devbox llm use --keep deepseek-api` in the project. Model IDs (`deepseek-v4-flash`, `deepseek-v4-pro`) and
limits are DeepSeek's ([API docs](https://api-docs.deepseek.com/)); check them there, the `ctx`/`out` above are a
conservative choice, not measured. To keep the local DeepSeek as the default and have the API one as an agent to
switch to (Tab), use a provider file of your own that copies `local.conf` and adds
`LLM_SERVERS+=( "deepseek-v4-flash https://api.deepseek.com/v1 key=… ctx=… out=…" )` and
`LLM_AGENTS+=(api=deepseek-v4-flash)`; don't edit `local.conf` itself, it is this repo's file. The researcher agent
names `qwen3.8-27b` as its model, so a provider without that server can't run it.

## Measuring

The evals use burnish's coding tasks (`~/burnish/eval/coding`: 29 single-file tasks in Python, bash and
Kotlin with hidden tests), so pass@k and tests@k compare directly with burnish's own solo and review runs.

```bash
# pair programming: DeepSeek (KT) plans and reviews, Qwen3.8 writes the code, seed 1
python3 stack/scripts/eval_pair.py \
    --nav-url http://127.0.0.1:8080/v1 --nav-model deepseek-v4.1-flash \
    --nav-key-file "$LLM_ROOT/secrets/deepseek-v4.1-flash-1017.key" \
    --driver-url http://127.0.0.1:8086/v1 --driver-model qwen3.8-27b \
    --driver-key-file "$LLM_ROOT/secrets/qwen3.8-27b.key" \
    --seed 1 --label pair-qwen3.8-nav-deepseek-kt-s1
# same, but the navigator writes tests first and the driver fixes against them
python3 stack/scripts/eval_pair.py ... --tests-first --label pair-qwen3.8-nav-deepseek-kt-tdd-s1

python3 stack/scripts/pair_matrix.py             # print the report tables from all result files
python3 stack/scripts/pair_matrix.py --write     # update them in docs/pair-eval-report.md

python3 stack/scripts/eval_opencode.py --help    # OpenCode as an agent on the same tasks: build, review, one fix turn
```

A run writes `<label>.partial.json` as it goes and resumes from it, so it can be restarted after a hang.
Inside devbox, `stack/scripts/run-eval-pair.sh` runs the seeds as a `devbox serve` service.

KTransformers expert placement from a routing histogram (the server ran with `KT_ROUTING_DUMP=<prefix>`):

```bash
llm/engines/alt/kt-wrapper/.venv/bin/python stack/scripts/kt_placement_from_dump.py \
    <prefix>-rank0.pt llm/engines/alt/kt-wrapper/placements/dsv41-expert-placement-hot64.json <out.json>
```

## Docs

- [docs/tests-overview.md](docs/tests-overview.md): start here: every test in plain words, what we use now
  and why, and what turned out useless or worse.
- [stack/README.md](stack/README.md): the serving stack in detail: layout, scripts, adding a model, upgrades and
  rollback, tuning, troubleshooting.
- [docs/token-speed.md](docs/token-speed.md): what decode and prefill speed each model and engine reaches on this
  host, and why.
- Study reports (raw results stay in `LLM_ROOT/results`):
  pair programming vs solo and review: [winners](docs/pair-eval-winners.md), [report](docs/pair-eval-report.md),
  [findings per run](docs/pair-eval-findings.md),
  [fast feedback: compile gate, smoke runs, writer rules](docs/ff-study.md)
  (and [what it means for ~/.claude](docs/claude-setup-review.md)),
  [DeepSeek token-generation study](docs/deepseek-tg-study-2026-11-13.md),
  [two-model setup](docs/two-model-2026-11-13.md),
  [speed comparison of models and engines](docs/speed-comparison-2026-11-21.md).
- [docs/rounds-study.md](docs/rounds-study.md): more rounds with test feedback, and the reviewer follow-ups. Top
  section: the best scenario so far. One line each:
  - Rounds study: on 12 harder tasks 4 rounds instead of 2 take DeepSeek alone 5.0 → 9.5 and the review setup
    6.0 → 9.5 per seed.
  - A1: on the 29 small tasks DeepSeek alone goes 22.3 → 27.0, the review setup 27.3 → 28.3 (gain +1.3, noise).
  - A2: with only half of the tests shown, rounds 3-4 still help (9.0 / 9.5 of 12); held-out tests improve too.
  - A3: telling the writer its 5 least confident lines: 8 vs 11 of 26 solved, no gain.
  - B1: telling the reviewer those lines in one review step: 6 vs 3 of 24, a small gain.
  - B2: a reviewer only after a failed round: level with DeepSeek alone, no gain.
  - B3: B1's marks in the full 4-round review setup: 20 vs 19 of 24 by round 4, no gain.
- [docs/joined-failures.md](docs/joined-failures.md) (why the harder tasks fail) and
  [docs/tasks-new.md](docs/tasks-new.md) (new JavaScript, C, C++ and GLSL tasks).
- [CLAUDE.md](CLAUDE.md): rules for coding agents in this repo, drawn from these results.
- `stack/config/opencode-plan.md`, `stack/config/opencode-reviewer.md`, `stack/config/opencode-review.md`: the plan
  and reviewer prompts OpenCode gets, and the instruction to run `llm-review.sh` where the gate plugin isn't there;
  `stack/eval/writer-rules2.txt`: the writer rules, for the eval and OpenCode alike.
