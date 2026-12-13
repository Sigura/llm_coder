#!/usr/bin/env bash
# Follow-ups to the rounds study (docs/rounds-study.md, docs/tasks-new.md). Usage: rounds-next.sh STUDY...
#   small:   continue the stored 29-task runs (KT solo, 3 attempts; DS + Qwen3.8 review, 2 attempts) to 4 rounds.
#   visible: the stored 2-attempt joined runs of the rounds study to 4 rounds, rounds 3-4 seeing only the visible half
#            of the tests (stack/eval/visible-split.json).
#   pointer: round 3 of the same runs twice, without (ctl) and with (ptr) a sentence naming the five least confident
#            lines of the round-2 code (scored first, stack/scripts/pointer_study.py).
#   pilot:   DeepSeek alone, seed 1, 4 rounds on stack/eval/tasks-new.
#   onfail:  (B2) DeepSeek alone rounds 1-2 replayed, then two live rounds in which Qwen3.8 first reviews the failed
#            file with the test output (--review-when test-fail); 12 harder tasks s1-2 and 29 small tasks s1-3,
#            two samples (sample 2 with seed + 100).
#   marks:   (B1) the round-1 draft of DeepSeek alone on the 12 harder tasks (s1-2) goes to one Qwen3.8 review and one
#            DeepSeek revision, without (ctl) and with (mrk) the writer's five least confident draft lines named at
#            the end of the reviewer's input (scored first, stack/scripts/reviewer_study.py); two samples per arm.
#   full:    (B3) the DS + Qwen3.8 review setup fresh over 4 rounds, without (ctl) and with (mrk) the writer's five
#            least confident lines of each live draft named to the reviewer (--review-marks 5, from the draft call's
#            own logprobs, requested in both arms; --test-draft tests each draft a review leads to revise); 12 harder
#            tasks s1-2 and 29 small tasks s1-3. FULL_SAMPLES (default "1 2", sample 2 with seed + 100) and FULL_SETS
#            (default "joined joined2 small") pick the cut.
#   loop:    (C1, C3) DeepSeek alone rounds 1-2 replayed, live rounds 3-4 in three arms per stored run, in this order:
#            control (sample 2, seed + 100), fresh start (--fresh-start) and regressed-test names (--regressed-tests),
#            two samples each (sample 2 with seed + 100); 12 harder tasks s1-2 and 29 small tasks s1-3.
#   six:     (C4) the stored 4-round solo runs on the 12 harder tasks (s1-4; s3-4 from results/rounds-seeds34) to 6
#            rounds, with --keep-best as stored.
#   sixrev:  (C4) the same for the stored 4-round DS + Qwen3.8 review runs.
#   whole:   (C5) DeepSeek alone fresh, compile gate (--feedback compile), 4 rounds, no keep-best; 12 harder tasks s1-2
#            and 29 small tasks s1-3.
#   probe:   (C2) the stored round-1 drafts of DeepSeek alone on the 12 harder tasks (s1-2); Qwen3.8 writes up to 8
#            inputs from the task text, DeepSeek sees what its file does on them for up to 4 rounds (--probe-url, no
#            hidden test output); two samples (sample 2 with seed + 100).
#   repeat:  (D1) DeepSeek alone, round 1 only, four arms per seed: control, the first prompt sent twice
#            (--repeat-prompt first), the prompt plus as many characters of unrelated filler (--pad-prompt, GFDL text),
#            control sample 2 (seed + 100); 12 harder tasks s1-2, 8 new tasks s1-2. REPEAT_SETS (default
#            "joined joined2 new") adds "small" for the 29 small tasks s1-3.
#   repsmoke:the three D1 arms on one small task, round 1: checks the flags before a long queue.
#   repshort:(D3) the 5 small tasks with the shortest prompt, seeds 1-5, round 1, control and repeat.
#   reprev:  (D3) the B1 design (marks) with the reviewer's input sent twice (--repeat-prompt review) against control,
#            two samples each.
# Stored attempts are replayed (re-tested with the current tests), the rest call the model; no keep-best guard.
# Studies and runs go one at a time. A finished run (result file present) is skipped. With AFTER=DIR:N the script
# first waits until DIR holds N result files (the previous job's runs); AFTER may list several DIR:N, space separated. SKIP=REGEX
# drops the runs whose label matches (a study cut early). DeepSeek's load is sampled every 30 s into
# each study's server-load.tsv.
set -euo pipefail

(( $# )) || { echo "usage: rounds-next.sh small|visible|pointer|pilot|onfail|marks|full|loop|six|sixrev|whole|probe|repeat|repsmoke|repshort|reprev ..." >&2; exit 1; }
HERE=$(cd "$(dirname "$0")" && pwd)
REPO=$(cd "$HERE/../.." && pwd)
LLM_ROOT=$(grep '^LLM_ROOT=' "$HERE/../config/global.env" | cut -d= -f2- | tr -d "'\"")
[[ $LLM_ROOT = /* ]] || LLM_ROOT="$REPO/$LLM_ROOT"
EVAL=${EVAL:-$HOME/burnish/eval/coding}
STORED=${STORED:-$EVAL/results}
DS_URL=${DS_URL:-http://172.17.0.1:8080}
Q8_URL=${Q8_URL:-http://172.17.0.1:8086}
DS_KEY=$LLM_ROOT/secrets/deepseek-v4.1-flash-1017.key
Q8_KEY=$LLM_ROOT/secrets/qwen3.8-27b.key
JOINED=$REPO/stack/eval

# the stored 2-attempt joined runs the rounds study continued: setup|set|seed|file
ROUNDS_STORED=(
    "solo|joined|1|20261126-102206-deepseek-v4.1-flash-joined-s1.json"
    "solo|joined2|1|20261126-201830-deepseek-v4.1-flash-joined2-s1.json"
    "solo|joined|2|20261128-214748-deepseek-v4.1-flash-joined-s2.json"
    "solo|joined2|2|20261129-083408-deepseek-v4.1-flash-joined2-s2.json"
    "rq8|joined|1|20261126-145845-deepseek-v4.1-flash-review-qwen3.8-27b-joined-s1.json"
    "rq8|joined2|1|20261126-235607-deepseek-v4.1-flash-review-qwen3.8-27b-joined2-s1.json"
    "rq8|joined|2|20261130-163738-deepseek-v4.1-flash-review-qwen3.8-27b-joined-s2.json"
    "rq8|joined2|2|20261130-225420-deepseek-v4.1-flash-review-qwen3.8-27b-joined2-s2.json"
)

# the stored solo runs of the 29 small tasks (3 attempts): setup|set|seed|file
SMALL_SOLO=(
    "solo|small|1|20261205-190022-deepseek-v4.1-flash-kt-solo-a3-s1.json"
    "solo|small|2|20261205-235233-deepseek-v4.1-flash-kt-solo-a3-s2.json"
    "solo|small|3|20261206-050313-deepseek-v4.1-flash-kt-solo-a3-s3.json"
)

# label|setup|task dir|langs|seed|stored result or -|replayed attempts|attempts|extra flags (space separated)
plan() {
    RUNS=()
    local s r setup set seed file
    case $1 in
    small)
        OUT=$REPO/results/rounds-small
        for s in "1|20261205-190022-deepseek-v4.1-flash-kt-solo-a3-s1.json" \
                 "2|20261205-235233-deepseek-v4.1-flash-kt-solo-a3-s2.json" \
                 "3|20261206-050313-deepseek-v4.1-flash-kt-solo-a3-s3.json"; do
            RUNS+=("rounds-small-solo-s${s%%|*}|solo|$EVAL/tasks|python,bash,kotlin|${s%%|*}|${s#*|}|3|4|--logprobs-from 3")
        done
        for s in "1|20261123-233357-deepseek-v4.1-flash-review-qwen3.8-27b-s1.json" \
                 "2|20261124-031048-deepseek-v4.1-flash-review-qwen3.8-27b-s2.json" \
                 "3|20261124-080655-deepseek-v4.1-flash-review-qwen3.8-27b-s3.json"; do
            RUNS+=("rounds-small-rq8-s${s%%|*}|rq8|$EVAL/tasks|python,bash,kotlin|${s%%|*}|${s#*|}|2|4|--logprobs-from 3")
        done
        ;;
    visible)
        OUT=$REPO/results/rounds-visible
        for r in "${ROUNDS_STORED[@]}"; do
            IFS='|' read -r setup set seed file <<<"$r"
            RUNS+=("rounds-visible-$setup-$set-s$seed|$setup|$JOINED/tasks-$set|python,bash,kotlin|$seed|$file|2|4|--visible-tests $JOINED/visible-split.json")
        done
        ;;
    pointer)
        OUT=$REPO/results/pointer-study
        for r in "${ROUNDS_STORED[@]}"; do
            IFS='|' read -r setup set seed file <<<"$r"
            RUNS+=("rounds-pointer-ctl-$setup-$set-s$seed|$setup|$JOINED/tasks-$set|python,bash,kotlin|$seed|$file|2|3|")
            RUNS+=("rounds-pointer-ptr-$setup-$set-s$seed|$setup|$JOINED/tasks-$set|python,bash,kotlin|$seed|$file|2|3|--feedback-extra $OUT/pointers-$setup-$set-s$seed.json")
        done
        ;;
    onfail)
        OUT=$REPO/results/review-on-failure
        for r in "${ROUNDS_STORED[@]}" "${SMALL_SOLO[@]}"; do
            IFS='|' read -r setup set seed file <<<"$r"
            [[ $setup = solo ]] || continue
            dir=$JOINED/tasks-$set
            [[ $set = small ]] && dir=$EVAL/tasks
            for k in 1 2; do
                RUNS+=("review-on-failure-$set-s$seed-r$k|rq8|$dir|python,bash,kotlin|$((seed + 100 * (k - 1)))|$file|2|4|--review-when test-fail")
            done
        done
        ;;
    marks)
        OUT=$REPO/results/reviewer-marks
        for r in "${ROUNDS_STORED[@]}"; do
            IFS='|' read -r setup set seed file <<<"$r"
            [[ $setup = solo ]] || continue
            for k in 1 2; do
                for arm in ctl mrk; do
                    extra="--replay-draft"
                    [[ $arm = mrk ]] && extra+=" --review-extra $OUT/marks-$set-s$seed.json"
                    RUNS+=("reviewer-marks-$arm-$set-s$seed-r$k|rq8|$JOINED/tasks-$set|python,bash,kotlin|$((seed + 100 * (k - 1)))|$file|0|1|$extra")
                done
            done
        done
        ;;
    full)
        OUT=$REPO/results/review-marks-full
        for k in ${FULL_SAMPLES:-1 2}; do
            for set in ${FULL_SETS:-joined joined2 small}; do
                dir=$JOINED/tasks-$set seeds="1 2"
                [[ $set = small ]] && dir=$EVAL/tasks seeds="1 2 3"
                for seed in $seeds; do
                    for arm in ctl mrk; do
                        extra="--logprobs-from 1 --test-draft"
                        [[ $arm = mrk ]] && extra+=" --review-marks 5"
                        RUNS+=("review-marks-full-$arm-$set-s$seed-r$k|rq8|$dir|python,bash,kotlin|$((seed + 100 * (k - 1)))|-|0|4|$extra")
                    done
                done
            done
        done
        ;;
    pilot)
        OUT=$REPO/results/tasks-new-pilot
        RUNS=("tasks-new-pilot-solo-s1|solo|$JOINED/tasks-new|javascript,c,cpp,glsl|1|-|0|4|--logprobs-from 1 --test-report")
        ;;
    loop)
        OUT=$REPO/results/fresh-start
        for r in "${ROUNDS_STORED[@]}" "${SMALL_SOLO[@]}"; do
            IFS='|' read -r setup set seed file <<<"$r"
            [[ $setup = solo ]] || continue
            dir=$JOINED/tasks-$set
            [[ $set = small ]] && dir=$EVAL/tasks
            base="solo|$dir|python,bash,kotlin"
            RUNS+=("fresh-start-ctl-$set-s$seed-r2|$base|$((seed + 100))|$file|2|4|--test-report")
            for k in 1 2; do
                s=$((seed + 100 * (k - 1)))
                RUNS+=("fresh-start-new-$set-s$seed-r$k|$base|$s|$file|2|4|--fresh-start --test-report")
                RUNS+=("fresh-start-reg-$set-s$seed-r$k|$base|$s|$file|2|4|--regressed-tests")
            done
        done
        ;;
    six|sixrev)
        OUT=$REPO/results/six-rounds
        want=solo
        [[ $1 = sixrev ]] && want=rq8
        for r in "${ROUNDS_STORED[@]}"; do
            IFS='|' read -r setup set seed _ <<<"$r"
            [[ $setup = "$want" ]] || continue
            file=$(compgen -G "$REPO/results/rounds-study/2*-rounds-$setup-$set-s$seed.json")
            RUNS+=("six-rounds-$setup-$set-s$seed|$setup|$JOINED/tasks-$set|python,bash,kotlin|$seed|$file|4|6|--keep-best")
        done
        for seed in 3 4; do
            for set in joined joined2; do
                file=$(compgen -G "$REPO/results/rounds-seeds34/2*-rounds-$want-$set-s$seed.json")
                RUNS+=("six-rounds-$want-$set-s$seed|$want|$JOINED/tasks-$set|python,bash,kotlin|$seed|$file|4|6|--keep-best")
            done
        done
        ;;
    whole)
        OUT=$REPO/results/whole-scenario
        for set in joined joined2 small; do
            dir=$JOINED/tasks-$set seeds="1 2"
            [[ $set = small ]] && dir=$EVAL/tasks seeds="1 2 3"
            for seed in $seeds; do
                RUNS+=("whole-scenario-$set-s$seed|solo|$dir|python,bash,kotlin|$seed|-|0|4|--feedback compile --test-report")
            done
        done
        ;;
    probe)
        OUT=$REPO/results/probe-feedback
        for r in "${ROUNDS_STORED[@]}"; do
            IFS='|' read -r setup set seed file <<<"$r"
            [[ $setup = solo ]] || continue
            for k in 1 2; do
                RUNS+=("probe-feedback-$set-s$seed-r$k|solo|$JOINED/tasks-$set|python,bash,kotlin|$((seed + 100 * (k - 1)))|$file|1|5|--probe-url $Q8_URL --probe-model qwen3.8-27b --probe-key-file $Q8_KEY")
            done
        done
        ;;
    repeat)
        OUT=$REPO/results/prompt-repeat
        local pad=/usr/share/common-licenses/GFDL-1.3 arm flags
        for set in ${REPEAT_SETS:-joined joined2 new}; do
            dir=$JOINED/tasks-$set seeds="1 2" langs=python,bash,kotlin
            [[ $set = new ]] && langs=javascript,c,cpp,glsl
            [[ $set = small ]] && dir=$EVAL/tasks seeds="1 2 3"
            for seed in $seeds; do
                for arm in ctl-r1 rep-r1 pad-r1 ctl-r2; do
                    flags="--test-report"
                    [[ $arm = rep-* ]] && flags+=" --repeat-prompt first"
                    [[ $arm = pad-* ]] && flags+=" --pad-prompt $pad"
                    s=$seed
                    [[ $arm = *-r2 ]] && s=$((seed + 100))
                    RUNS+=("prompt-repeat-$arm-$set-s$seed|solo|$dir|$langs|$s|-|0|1|$flags")
                done
            done
        done
        ;;
    repsmoke)
        OUT=$REPO/results/prompt-repeat/smoke
        for arm in ctl rep pad; do
            flags="--test-report --tasks py_e_config_merge"
            [[ $arm = rep ]] && flags+=" --repeat-prompt first"
            [[ $arm = pad ]] && flags+=" --pad-prompt /usr/share/common-licenses/GFDL-1.3"
            RUNS+=("prompt-repeat-smoke-$arm|solo|$EVAL/tasks|python|1|-|0|1|$flags")
        done
        ;;
    repshort)
        OUT=$REPO/results/prompt-repeat
        for seed in 1 2 3 4 5; do
            for arm in ctl rep; do
                flags="--test-report"
                [[ $arm = rep ]] && flags+=" --repeat-prompt first"
                RUNS+=("prompt-repeat-short-$arm-s$seed|solo|$OUT/short-tasks|python,bash,kotlin|$seed|-|0|1|$flags")
            done
        done
        ;;
    reprev)
        OUT=$REPO/results/prompt-repeat
        for r in "${ROUNDS_STORED[@]}"; do
            IFS='|' read -r setup set seed file <<<"$r"
            [[ $setup = solo ]] || continue
            for k in 1 2; do
                for arm in ctl rep; do
                    flags="--replay-draft --test-draft"
                    [[ $arm = rep ]] && flags+=" --repeat-prompt review"
                    RUNS+=("prompt-repeat-review-$arm-$set-s$seed-r$k|rq8|$JOINED/tasks-$set|python,bash,kotlin|$((seed + 100 * (k - 1)))|$file|0|1|$flags")
                done
            done
        done
        ;;
    *) echo "unknown study: $1" >&2; exit 1 ;;
    esac
}

for after in ${AFTER:-}; do
    echo "== waiting until ${after%:*} holds ${after##*:} result files ($(date '+%F %T'))"
    until (( $(find "${after%:*}" -maxdepth 1 -name '2*.json' 2>/dev/null | wc -l) >= ${after##*:} )); do
        sleep 60
    done
done

echo "== checks"
for f in "$EVAL/run_coding_eval.py" "$DS_KEY" "$Q8_KEY"; do [[ -e $f ]] || { echo "missing: $f" >&2; exit 1; }; done
for flag in --replay-attempts --visible-tests --feedback-extra --replay-draft --review-extra --review-marks --test-draft \
            --fresh-start --regressed-tests --probe-url --repeat-prompt --pad-prompt; do
    grep -q -- "$flag" "$EVAL/run_coding_eval.py" || { echo "burnish lacks $flag" >&2; exit 1; }
done
for u in "$DS_URL" "$Q8_URL"; do
    curl -s -m 10 -o /dev/null "$u/v1/models" || { echo "server not reachable: $u" >&2; exit 1; }
done
for study in "$@"; do
    plan "$study"
    for run in "${RUNS[@]}"; do
        IFS='|' read -r _ _ _ _ _ stored _ <<<"$run"
        [[ $stored = - || -f $stored || -f $STORED/$stored ]] || { echo "missing stored run: $stored" >&2; exit 1; }
    done
done

SAMPLER=
trap '[[ -n $SAMPLER ]] && kill $SAMPLER 2>/dev/null' EXIT
sample_load() {
    [[ -s $1/server-load.tsv ]] || printf 'time\tds_running\tds_queued\n' > "$1/server-load.tsv"
    while true; do
        m=$(curl -s -m 10 "$DS_URL/metrics" || true)
        run=$(awk '/^sglang:num_running_reqs/ {print $2; exit}' <<<"$m")
        que=$(awk '/^sglang:num_queue_reqs/ {print $2; exit}' <<<"$m")
        printf '%s\t%s\t%s\n' "$(date '+%F %T')" "${run:-NA}" "${que:-NA}" >> "$1/server-load.tsv"
        sleep 30
    done
}

for study in "$@"; do
    plan "$study"
    mkdir -p "$OUT"
    [[ -n $SAMPLER ]] && kill "$SAMPLER" 2>/dev/null
    sample_load "$OUT" &
    SAMPLER=$!
    echo "== study $study ($(date '+%F %T'))"
    if [[ $study = pointer ]]; then
        for r in "${ROUNDS_STORED[@]}"; do
            IFS='|' read -r setup set seed _ <<<"$r"
            out=$OUT/pointers-$setup-$set-s$seed.json
            [[ -s $out ]] && continue
            src=$(compgen -G "$REPO/results/rounds-study/2*-rounds-$setup-$set-s$seed.json")
            echo "== scoring round 2 of $src ($(date '+%F %T'))"
            python3 "$HERE/pointer_study.py" build "$src" "$out"
        done
    fi
    if [[ $study = repshort && ! -d $OUT/short-tasks ]]; then
        # the 5 shortest round-1 prompts of the stored small solo run s1 (prompt_tokens)
        mkdir -p "$OUT/short-tasks"
        for t in py_e_config_merge py_e_duration sh_e_ext_count py_e_flatten py_e_logstats; do
            ln -s "$EVAL/tasks/$t" "$OUT/short-tasks/$t"
        done
    fi
    if [[ $study = marks ]]; then
        for r in "${ROUNDS_STORED[@]}"; do
            IFS='|' read -r setup set seed file <<<"$r"
            out=$OUT/marks-$set-s$seed.json
            [[ $setup = solo && ! -s $out ]] || continue
            echo "== scoring the round-1 drafts of $file ($(date '+%F %T'))"
            python3 "$HERE/reviewer_study.py" marks "$STORED/$file" "$out"
        done
    fi
    for run in "${RUNS[@]}"; do
        IFS='|' read -r label setup task_dir langs seed stored replay attempts extra <<<"$run"
        if compgen -G "$OUT/2*-$label.json" > /dev/null; then
            echo "== $label: done, skipped"
            continue
        fi
        if [[ -n ${SKIP:-} && $label =~ $SKIP ]]; then
            echo "== $label: cut (SKIP), skipped"
            continue
        fi
        review=() replay_args=() extra_args=()
        [[ $setup = rq8 ]] && review=(--review-url "$Q8_URL" --review-model qwen3.8-27b --review-key-file "$Q8_KEY"
                                     --review-max-tokens 600 --review-temperature 0.2)
        src=$stored
        [[ $stored = /* ]] || src=$STORED/$stored
        [[ $stored != - ]] && replay_args=(--replay-first "$src" --replay-attempts "$replay")
        [[ -n $extra ]] && read -ra extra_args <<<"$extra"
        echo "== $label from $stored, $replay replayed ($(date '+%F %T'))"
        cmd=(python3 run_coding_eval.py --url "$DS_URL" --model deepseek-v4.1-flash --key-file "$DS_KEY"
             --label "$label" --task-dir "$task_dir" --langs "$langs"
             --attempts "$attempts" --seed "$seed" --temperature 1.0 --top-p 1.0 --max-tokens 32768 --no-think
             "${review[@]}" "${replay_args[@]}" "${extra_args[@]}"
             --meta study="rounds-$study" --meta engine=kt --meta build=fp8 --out-dir "$OUT")
        (cd "$EVAL" && "${cmd[@]}")
    done
done
echo "== all runs done ($(date '+%F %T'))"
