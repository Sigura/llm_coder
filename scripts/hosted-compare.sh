#!/usr/bin/env bash
# Hosted models on burnish's 29 coding tasks (docs/hosted-compare.md).
#   scripts/hosted-compare.sh probe            one request per model; exit 1 unless every model answers 200
#   scripts/hosted-compare.sh run [MODEL...]   solo eval, seeds 1-3, one run at a time; resumes after HTTP 429
#                                              and after up to 5 transient errors (5xx, reset) per run
# Keys are read here and passed in env, never printed. A key file may hold the bare key or NAME=key.
set -euo pipefail
cd "$(dirname "$0")/.."

GIGA_URL=https://api.aistudio.giga.chat
GIGA_KEY=~/.config/devbox/llm/giga-api.key
DS_URL=https://api.deepseek.com
DS_KEY=~/.config/devbox/llm/deepseek-api.key
EVAL=~/burnish/eval/coding/run_coding_eval.py
# api.deepseek.com resets non-streaming requests after ~20 s; --stream is on burnish branch claude/eval-stream
EVAL_STREAM=$PWD/llm/worktrees/burnish-stream/eval/coding/run_coding_eval.py
OUT=$PWD/results/hosted-compare
ALL=(GigaChat-4-37B-A4B GigaChat-4-708B-A41B deepseek-v4-flash)
EXTRA=()

command -v python3 >/dev/null || { echo "python3 not found" >&2; exit 1; }
[[ -f $EVAL ]] || { echo "missing $EVAL" >&2; exit 1; }
mkdir -p "$OUT"

endpoint() {  # model -> "url keyfile"
    case $1 in
        GigaChat-*) echo "$GIGA_URL $GIGA_KEY" ;;
        deepseek-*) echo "$DS_URL $DS_KEY" ;;
        *) echo "unknown model $1" >&2; exit 1 ;;
    esac
}

load_key() {
    [[ -s $1 ]] || { echo "key file $1 missing or empty (mounted? devbox mount ~/.config/devbox/llm)" >&2; exit 1; }
    local k
    k=$(tr -d '\r\n' <"$1")
    [[ $k =~ ^[A-Za-z_][A-Za-z0-9_]*=[^=] ]] && k=${k#*=}
    CODING_EVAL_API_KEY=$k
    export CODING_EVAL_API_KEY
}

probe() {
    local fail=0
    for m in "${ALL[@]}"; do
        read -r url keyf < <(endpoint "$m")
        load_key "$keyf"
        echo "== probe $m"
        python3 - "$url" "$m" "$OUT/probe-$m.json" <<'EOF' || fail=1
import json, os, sys, time, urllib.request, urllib.error
url, model, out = sys.argv[1:]
body = {"model": model, "temperature": 1.0, "top_p": 1.0, "seed": 1, "max_tokens": 32768,
        "messages": [{"role": "user", "content": "Write a Python function that returns the n-th Fibonacci number."}]}
req = urllib.request.Request(f"{url}/v1/chat/completions", json.dumps(body).encode(),
                             {"Content-Type": "application/json",
                              "Authorization": f"Bearer {os.environ['CODING_EVAL_API_KEY']}"})
start = time.monotonic()
try:
    with urllib.request.urlopen(req, timeout=600) as resp:
        status, data = resp.status, json.load(resp)
except urllib.error.HTTPError as e:
    status, data = e.code, {"error": e.read().decode(errors="replace")[:500]}
rec = {"model": model, "url": url, "status": status, "seconds": round(time.monotonic() - start, 1)}
if status == 200:
    msg = data["choices"][0]["message"]
    rec.update(reply_model=data.get("model"), finish_reason=data["choices"][0].get("finish_reason"),
               has_reasoning_content=bool(msg.get("reasoning_content")),
               reasoning_chars=len(msg.get("reasoning_content") or ""), content_chars=len(msg.get("content") or ""),
               usage=data.get("usage"))
else:
    rec["error"] = data["error"]
open(out, "w").write(json.dumps(rec, indent=1))
print(json.dumps(rec))
sys.exit(0 if status == 200 else 1)
EOF
    done
    exit $fail
}

run() {
    local models=("$@")
    ((${#models[@]})) || models=("${ALL[@]}")
    for m in "${models[@]}"; do
        read -r url keyf < <(endpoint "$m")
        load_key "$keyf"
        local eval=$EVAL
        EXTRA=()
        if [[ $m == deepseek-* ]]; then
            eval=$EVAL_STREAM EXTRA=(--stream)
            [[ -f $eval ]] || { echo "missing $eval" >&2; exit 1; }
        fi
        for seed in 1 2 3; do
            local label=$m-api-s$seed
            if compgen -G "$OUT/2*-$label.json" >/dev/null; then echo "== $label done, skip"; continue; fi
            local transient=0
            while :; do
                echo "== $label $(date '+%F %T')"
                local log=$OUT/$label.log
                if python3 "$eval" --url "$url" --model "$m" --langs python,bash,kotlin --attempts 2 --seed "$seed" \
                    --temperature 1.0 --top-p 1.0 --max-tokens 32768 --label "$label" --meta engine=hosted-api \
                    "${EXTRA[@]}" --out-dir "$OUT" 2>&1 | tee -a "$log"; then
                    break
                fi
                if tail -20 "$log" | grep -q 'HTTP Error 429'; then
                    echo "== 429, wait 60 s and resume"; sleep 60
                elif ((transient < 5)) && tail -20 "$log" | grep -q -E \
                    'HTTP Error 50[234]|ConnectionResetError|RemoteDisconnected|IncompleteRead|TimeoutError|name resolution'; then
                    transient=$((transient + 1))
                    echo "== transient error $transient/5, wait 60 s and resume"; sleep 60
                else
                    echo "== $label failed, see $log" >&2; exit 1
                fi
            done
        done
    done
}

case ${1:-} in
    probe) probe ;;
    run) shift; run "$@" ;;
    *) echo "usage: $0 probe | run [MODEL...]" >&2; exit 1 ;;
esac
