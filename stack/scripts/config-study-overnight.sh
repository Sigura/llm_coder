#!/usr/bin/env bash
# Unattended config study: the approved lanes solo and placebo in parallel on KT, then the lanes given as arguments,
# one after another, once solo has finished (v1 and thinkretry replay solo's attempt 1).
#   config-study-overnight.sh                     solo + placebo
#   config-study-overnight.sh v1 thinkretry       solo + placebo, then v1, then thinkretry
# Runs in the foreground until every lane ends: start it as `devbox job -- <this script> ...` or with setsid nohup.
# Picks the servers' address: 127.0.0.1 when it answers, else the docker bridge 172.17.0.1 (from a container).
# Each lane's console output (prerequisite errors) goes to queue-<lane>.out next to its log.
# Rerun-safe: config-study-queue.sh skips finished runs and resumes partial ones.
set -euo pipefail

HERE=$(cd "$(dirname "$0")" && pwd)
QUEUE=$HERE/config-study-queue.sh
OUT=$HERE/../../llm/results/config-study
LOG=$OUT/overnight.log
mkdir -p "$OUT"
say() { echo "== $(date '+%F %T') $*" | tee -a "$LOG"; }

say "check prerequisites"
[[ -x $QUEUE ]] || { say "missing $QUEUE"; exit 1; }
for lane in "$@"; do
    case $lane in
    v1 | thinkretry | q8temp | q8tdd) ;;
    *) say "unknown lane after solo: $lane (v1 thinkretry q8temp q8tdd)"; exit 1 ;;
    esac
done
pick() { # <port> -> base URL that answers (401 without a key counts)
    local host code
    for host in 127.0.0.1 172.17.0.1; do
        code=$(curl -s -m 20 -o /dev/null -w '%{http_code}' "http://$host:$1/v1/models" || true)
        [[ $code == 200 || $code == 401 ]] && { echo "http://$host:$1"; return; }
    done
    return 1
}
DS_URL=$(pick 8080) || { say "DeepSeek KT (:8080) does not answer on 127.0.0.1 or 172.17.0.1"; exit 1; }
export DS_URL
if Q8_URL=$(pick 8086); then
    export Q8_URL
else
    say "Qwen3.8 (:8086) does not answer: lanes v1, q8temp and q8tdd will fail"
fi
say "DS_URL=$DS_URL Q8_URL=${Q8_URL:-none}"
if pgrep -f 'config-study-queue\.sh (solo|placebo)' >/dev/null; then
    say "solo or placebo already running: $(pgrep -af 'config-study-queue\.sh' | tr '\n' ';')"
    exit 1
fi

say "start solo and placebo (logs: $OUT/queue-solo.log, queue-placebo.log)"
"$QUEUE" solo >>"$OUT/queue-solo.out" 2>&1 &
solo=$!
"$QUEUE" placebo >>"$OUT/queue-placebo.out" 2>&1 &
placebo=$!

rc=0
if wait "$solo"; then
    say "solo done"
    for lane in "$@"; do
        say "start $lane (log: $OUT/queue-$lane.log)"
        if "$QUEUE" "$lane" >>"$OUT/queue-$lane.out" 2>&1; then say "$lane done"; else say "$lane FAILED, see its log"; rc=1; fi
    done
else
    say "solo FAILED (see queue-solo.log): lanes after it not started: ${*:-none}"
    rc=1
fi
if wait "$placebo"; then say "placebo done"; else say "placebo FAILED, see queue-placebo.log"; rc=1; fi
say "all lanes ended, exit $rc"
exit "$rc"
