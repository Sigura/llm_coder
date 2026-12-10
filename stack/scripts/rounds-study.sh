#!/usr/bin/env bash
# Rounds study: continue the stored 2-attempt joined-task runs to 4 attempts (docs/rounds-study.md).
# Attempts 1-2 are replayed from the stored burnish result (re-tested with the current tests), attempts 3-4 call the
# model with the keep-best guard. One run at a time, solo first. A finished run (result file present) is skipped;
# an interrupted one resumes from its partial file. DeepSeek's load is sampled every 30 s into server-load.tsv.
set -euo pipefail

HERE=$(cd "$(dirname "$0")" && pwd)
REPO=$(cd "$HERE/../.." && pwd)
LLM_ROOT=$(grep '^LLM_ROOT=' "$HERE/../config/global.env" | cut -d= -f2- | tr -d "'\"")
[[ $LLM_ROOT = /* ]] || LLM_ROOT="$REPO/$LLM_ROOT"
EVAL=${EVAL:-$HOME/burnish/eval/coding}
STORED=$EVAL/results
OUT=${OUT:-$REPO/results/rounds-study}
DS_URL=${DS_URL:-http://172.17.0.1:8080}
Q8_URL=${Q8_URL:-http://172.17.0.1:8086}
DS_KEY=$LLM_ROOT/secrets/deepseek-v4.1-flash-1017.key
Q8_KEY=$LLM_ROOT/secrets/qwen3.8-27b.key

echo "== checks"
for f in "$EVAL/run_coding_eval.py" "$DS_KEY" "$Q8_KEY"; do [[ -e $f ]] || { echo "missing: $f" >&2; exit 1; }; done
grep -q -- '--replay-attempts' "$EVAL/run_coding_eval.py" || { echo "burnish lacks --replay-attempts (branch claude/rounds-study)" >&2; exit 1; }
for u in "$DS_URL" "$Q8_URL"; do
    curl -s -m 10 -o /dev/null "$u/v1/models" || { echo "server not reachable: $u" >&2; exit 1; }
done
mkdir -p "$OUT"

# setup|set|seed|stored result (burnish results/)
RUNS=(
    "solo|joined|1|20261126-102206-deepseek-v4.1-flash-joined-s1.json"
    "solo|joined2|1|20261126-201830-deepseek-v4.1-flash-joined2-s1.json"
    "solo|joined|2|20261128-214748-deepseek-v4.1-flash-joined-s2.json"
    "solo|joined2|2|20261129-083408-deepseek-v4.1-flash-joined2-s2.json"
    "rq8|joined|1|20261126-145845-deepseek-v4.1-flash-review-qwen3.8-27b-joined-s1.json"
    "rq8|joined2|1|20261126-235607-deepseek-v4.1-flash-review-qwen3.8-27b-joined2-s1.json"
    "rq8|joined|2|20261130-163738-deepseek-v4.1-flash-review-qwen3.8-27b-joined-s2.json"
    "rq8|joined2|2|20261130-225420-deepseek-v4.1-flash-review-qwen3.8-27b-joined2-s2.json"
)

sample_load() {
    [[ -s $OUT/server-load.tsv ]] || printf 'time\tds_running\tds_queued\n' > "$OUT/server-load.tsv"
    while true; do
        m=$(curl -s -m 10 "$DS_URL/metrics" || true)
        run=$(awk '/^sglang:num_running_reqs/ {print $2; exit}' <<<"$m")
        que=$(awk '/^sglang:num_queue_reqs/ {print $2; exit}' <<<"$m")
        printf '%s\t%s\t%s\n' "$(date '+%F %T')" "${run:-NA}" "${que:-NA}" >> "$OUT/server-load.tsv"
        sleep 30
    done
}
sample_load &
SAMPLER=$!
trap 'kill $SAMPLER 2>/dev/null' EXIT

for run in "${RUNS[@]}"; do
    IFS='|' read -r setup set seed stored <<<"$run"
    label="rounds-$setup-$set-s$seed"
    if compgen -G "$OUT/*-$label.json" > /dev/null; then
        echo "== $label: done, skipped"
        continue
    fi
    [[ -f $STORED/$stored ]] || { echo "missing stored run: $STORED/$stored" >&2; exit 1; }
    review=()
    [[ $setup = rq8 ]] && review=(--review-url "$Q8_URL" --review-model qwen3.8-27b --review-key-file "$Q8_KEY"
                                 --review-max-tokens 600 --review-temperature 0.2)
    echo "== $label from $stored ($(date '+%F %T'))"
    cmd=(python3 run_coding_eval.py --url "$DS_URL" --model deepseek-v4.1-flash --key-file "$DS_KEY"
         --label "$label" --task-dir "$REPO/stack/eval/tasks-$set" --langs python,bash,kotlin
         --attempts 4 --seed "$seed" --temperature 1.0 --top-p 1.0 --max-tokens 32768 --no-think "${review[@]}"
         --replay-first "$STORED/$stored" --replay-attempts 2 --keep-best --logprobs-from 3
         --meta study=rounds --meta engine=kt --meta build=fp8 --out-dir "$OUT")
    (cd "$EVAL" && "${cmd[@]}")
done
echo "== all runs done ($(date '+%F %T'))"
