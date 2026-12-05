#!/usr/bin/env bash
# Config study runs (docs/config-study.md), one lane per call; the lanes on KT share its two slots.
#   config-study-queue.sh solo       DeepSeek KT FP8 alone, no FF, 3 attempts, 29 tasks s1-3 (confound + exp 2)
#   config-study-queue.sh placebo    DeepSeek KT + placebo review, no FF: 29 tasks s1-3, joined s1-2 (exp 1)
#   config-study-queue.sh v1         replay of the solo runs' attempt 1, Qwen3.8 review only after failed tests (exp 3)
#   config-study-queue.sh thinkretry replay of the solo runs' attempt 1, thinking on for attempt 2 (exp 7)
#   config-study-queue.sh q8temp     Qwen3.8 alone + compile gate at temperature 0.3 and 1.0, s1-3 (exp 7)
#   config-study-queue.sh q8tdd      Qwen3.8 pair tests first + compile gate + rules2, plain and tests-kept-if-run (exp 5)
# DS_URL / Q8_URL override the servers (from a container: http://172.17.0.1:8080 and :8086).
# A run whose result file exists is skipped; an interrupted one resumes from its partial file (rerun the same lane).
# Every run's flags and the servers' model path / build are in its result file (args, meta).
set -euo pipefail

REPO=$(cd "$(dirname "$0")/../.." && pwd)
LLM_ROOT=$REPO/llm
B=$HOME/burnish/eval/coding
RCE=$B/run_coding_eval.py
PAIR=$REPO/stack/scripts/eval_pair.py
OUT=$LLM_ROOT/results/config-study
DS_URL=${DS_URL:-http://127.0.0.1:8080}
Q8_URL=${Q8_URL:-http://127.0.0.1:8086}
DS_KEY=$LLM_ROOT/secrets/deepseek-v4.1-flash-1017.key
Q8_KEY=$LLM_ROOT/secrets/qwen3.8-27b.key
JOINED=("$REPO/stack/eval/tasks-joined" "$REPO/stack/eval/tasks-joined2")
DS_ARGS=(--url "$DS_URL" --model deepseek-v4.1-flash --key-file "$DS_KEY" --temperature 1.0 --top-p 1.0 --no-think
         --langs "python,bash,kotlin" --meta engine=kt --meta build=fp8)
Q8_ARGS=(--url "$Q8_URL" --model qwen3.8-27b --key-file "$Q8_KEY" --temperature 0.7 --top-p 0.8 --top-k 20
         --presence-penalty 1.5 --no-think --langs "python,bash,kotlin" --meta engine=llama.cpp --meta build=UD-Q6_K)
RQ8_ARGS=(--review-url "$Q8_URL" --review-model qwen3.8-27b --review-key-file "$Q8_KEY")

lane=${1:-}
log=$OUT/queue-$lane.log
step() { echo "== $(date '+%F %T') $*" | tee -a "$log"; }

result() { # <label> -> newest finished burnish result file of that label, or nothing
    find "$B/results" -maxdepth 1 -name "*-$1.json" ! -name '*-rescored.json' | sort | tail -1
}

run() { # <label> <run_coding_eval args...>: skipped when finished, resumed from its partial file otherwise
    local label=$1
    shift
    if [[ -n $(result "$label") ]]; then
        step "skip $label: $(result "$label")"
        return
    fi
    step "run $label"
    python3 "$RCE" --label "$label" "$@" 2>&1 | tee -a "$log"
}

pair_run() { # <label> <eval_pair args...>: same, for eval_pair.py (results in $OUT)
    local label=$1
    shift
    if compgen -G "$OUT/*-$label.json" >/dev/null; then
        step "skip $label"
        return
    fi
    step "run $label"
    python3 "$PAIR" --label "$label" --out-dir "$OUT" "$@" 2>&1 | tee -a "$log"
}

need_server() { # <url>: up when it answers at all (401 without a key counts)
    local code
    code=$(curl -s -m 20 -o /dev/null -w '%{http_code}' "$1/v1/models" || true)
    [[ $code == 200 || $code == 401 ]] || { echo "no server at $1 (HTTP $code)" >&2; exit 1; }
}

echo "== check prerequisites"
[[ -n $lane ]] || { sed -n '2,10p' "$0"; exit 1; }
for tool in python3 bash kotlinc shellcheck curl; do
    command -v "$tool" >/dev/null || { echo "missing $tool on PATH" >&2; exit 1; }
done
for f in "$RCE" "$PAIR" "$DS_KEY" "$Q8_KEY" "${JOINED[@]}"; do
    [[ -e $f ]] || { echo "missing $f" >&2; exit 1; }
done
mkdir -p "$OUT"
if ! pgrep -f 'telemetry\.sh' >/dev/null; then
    echo "== telemetry not running: starting it"
    setsid nohup "$REPO/stack/scripts/telemetry.sh" "$LLM_ROOT/logs/telemetry-$(date +%Y%m%d-%H%M).log" >/dev/null 2>&1 &
fi

case $lane in
solo)
    need_server "$DS_URL"
    for s in 1 2 3; do
        run "deepseek-v4.1-flash-kt-solo-a3-s$s" "${DS_ARGS[@]}" --attempts 3 --seed "$s"
    done
    ;;
placebo)
    need_server "$DS_URL"
    for s in 1 2 3; do
        run "deepseek-v4.1-flash-kt-placebo-s$s" "${DS_ARGS[@]}" --review-placebo --seed "$s"
    done
    for s in 1 2; do
        run "deepseek-v4.1-flash-kt-placebo-joined-s$s" "${DS_ARGS[@]}" --review-placebo --seed "$s" --task-dir "${JOINED[0]}"
        run "deepseek-v4.1-flash-kt-placebo-joined2-s$s" "${DS_ARGS[@]}" --review-placebo --seed "$s" --task-dir "${JOINED[1]}"
    done
    ;;
v1 | thinkretry)
    need_server "$DS_URL"
    if [[ $lane == v1 ]]; then
        need_server "$Q8_URL"
        extra=("${RQ8_ARGS[@]}" --review-when test-fail)
    else
        extra=(--think-retry)
    fi
    for s in 1 2 3; do
        src=$(result "deepseek-v4.1-flash-kt-solo-a3-s$s")
        [[ -n $src ]] || { echo "solo seed $s not finished: run the solo lane first" >&2; exit 1; }
        run "deepseek-v4.1-flash-kt-replay-$lane-s$s" "${DS_ARGS[@]}" "${extra[@]}" --replay-first "$src" --seed "$s"
    done
    ;;
q8temp)
    need_server "$Q8_URL"
    for t in 0.3 1.0; do
        for s in 1 2 3; do
            run "qwen3.8-27b-compile-t$t-s$s" "${Q8_ARGS[@]}" --feedback compile --temperature "$t" --seed "$s"
        done
    done
    ;;
q8tdd)
    need_server "$Q8_URL"
    q8pair=(--nav-url "$Q8_URL" --nav-model qwen3.8-27b --nav-key-file "$Q8_KEY" --driver-url "$Q8_URL"
            --driver-model qwen3.8-27b --driver-key-file "$Q8_KEY" --nav-temperature 0.7 --nav-top-p 0.8 --nav-top-k 20
            --nav-presence-penalty 1.5 --tests-first --feedback compile
            --driver-system-extra "$REPO/stack/eval/writer-rules2.txt" --meta engine=llama.cpp --meta build=UD-Q6_K)
    for s in 1 2 3; do
        pair_run "pair-qwen3.8-nav-qwen3.8-tdd-ff-compile-rules2-s$s" "${q8pair[@]}" --seed "$s"
        pair_run "pair-qwen3.8-nav-qwen3.8-tddrun-ff-compile-rules2-s$s" "${q8pair[@]}" --nav-tests-keep run --seed "$s"
    done
    ;;
*)
    echo "unknown lane $lane" >&2
    sed -n '2,10p' "$0"
    exit 1
    ;;
esac
step "lane $lane done"
