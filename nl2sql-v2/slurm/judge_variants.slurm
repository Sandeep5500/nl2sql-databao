#!/bin/bash
# Judge prompt-variant session (Nov 2026 selection eval): serves the untuned 35B judge on both GPUs
# (ports 8765, 8766; the judge_gpu_session flags) and runs the arms queued in $Q, oldest first:
# each $Q/<n>_<name>.args file holds rejudge_pools.py arguments (variants, --select, --samples,
# --out-dir); a $Q/<n>_<name>.lw file holds listwise_pools.py arguments instead (round 3). An arm
# is marked .done when it finishes with no failed calls left; failed calls are retried on the next
# pass. With every arm done the session waits for new arm files and exits when $Q/STOP exists. All
# arms resume, so a requeued or restarted session just continues. Copies of a session are matched by
# job name, so sessions with their own --job-name (one per queue) leave each other alone.
#
#   sbatch ~/slurm/judge_variants.slurm                                                (lilab)
#   sbatch --partition=preempt --qos=preempt_qos --constraint='A6000|6000Ada|L40S|A100_80GB' \
#       ~/slurm/judge_variants.slurm                                                   (preempt)
# A preempt copy that starts while a lilab copy runs exits at once; a lilab copy cancels the
# preempt copies once its servers answer, before it writes anything.
# EVALSET, BQ_POOLS, BQ_BASE, BQ_QUESTIONS, QUEUE and LOG point a session at another eval set (the
# full BigQuery pass@4, Nov 17); its arm files then add --bq-ref-prefix and --comparisons.
# An arm file may also name its own --evalset, --bq-pools, --bq-base and --bq-questions (they override the
# session's), so one session can run arms on different eval sets.
# MODEL serves another checkpoint (default the AWQ judge), TP=2 serves it as one engine over both GPUs
# (port 8765 only; for the bf16 35B, Nov 19). A TP=2 session checks the GPUs first (gpu_preflight.py;
# split bf16 models computed garbage on some allocations on Nov 13), and every session sends one
# obvious pair before its arms: the judge must reason and pick the right answer.
#
#SBATCH --job-name=judge_var
#SBATCH --partition=lilab
#SBATCH --qos=lilab_qos
#SBATCH --gres=gpu:2
#SBATCH --cpus-per-task=16
#SBATCH --mem=96G
#SBATCH --time=2-00:00:00
#SBATCH --requeue
#SBATCH --open-mode=append
#SBATCH --output=/home/%u/joblogs/judge_var_%j.out

set -u
U=/data/user_data/$USER
M=$U/nl2sql-databao                     # existing checkout: vLLM venv, Spider2 DBs, benchmark venv
W=$U/nl2sql-sel                         # pools and results
B=$U/bq_passk
Q=${QUEUE:-$W/results/variants/queue}
LOG=${LOG:-$W/logs/variants}
EV=${EVALSET:-$W/results/variants/selection_evalset.json}
BQP=${BQ_POOLS:-$B/pools}
BQB=${BQ_BASE:-$B/bigquery_passk_nov2026}
BQQ=${BQ_QUESTIONS:-$B/bq_questions.jsonl}
MODEL=${MODEL:-QuantTrio/Qwen3.6-35B-A3B-AWQ}
TP=${TP:-1}
export HF_HOME=$U/.cache/huggingface VLLM_MLA_DISABLE=1 NL2SQL_DATA_ROOT=$M
mkdir -p "$Q" "$LOG"
log() { echo "[$(date -Is)] $*"; }
log "node=$(hostname) job=$SLURM_JOB_ID partition=$SLURM_JOB_PARTITION gpus=${CUDA_VISIBLE_DEVICES:-}"
if [ "$SLURM_JOB_PARTITION" != lilab ] && \
        [ -n "$(squeue -h -u "$USER" -n "$SLURM_JOB_NAME" -p lilab -t RUNNING -o %i)" ]; then
    log "a lilab session is running; exiting"; exit 0
fi
# A finished session can come back: on Nov 28-29 both 35B sessions were marked PREEMPTED in the second they exited
# (batch step exit 0) and were requeued. A copy that starts with every arm done and STOP set exits here, before it
# starts the servers, and turns off its own requeue so it does not come back again.
queue_finished() {
    local f
    [ -e "$Q/STOP" ] || return 1
    for f in "$Q"/*.args "$Q"/*.lw; do
        [ -e "$f" ] || continue
        [ -e "$f.done" ] || return 1
    done
}
if queue_finished; then
    log "queue already finished (every arm done, STOP set); exiting without starting the servers"
    scontrol update JobId="$SLURM_JOB_ID" Requeue=0
    exit 0
fi
nvidia-smi --query-gpu=index,name,memory.total --format=csv,noheader
module load cuda-12.1 2>/dev/null || true
GPUS=(${CUDA_VISIBLE_DEVICES//,/ })
if [ "$TP" = 2 ]; then
    "$M/.vllm-venv/bin/python" -c "import sys; sys.path.insert(0, '$HOME/judge-code-staging/nl2sql-v2/scripts')
from gpu_preflight import gpu_preflight; gpu_preflight()" || exit 1
    SERVERS=("${GPUS[0]},${GPUS[1]}")
else
    SERVERS=("${GPUS[0]}" "${GPUS[1]}")
fi
PIDS=()
PORTS=()
for i in "${!SERVERS[@]}"; do
    CUDA_VISIBLE_DEVICES=${SERVERS[$i]} "$M/.vllm-venv/bin/python" -m vllm.entrypoints.openai.api_server \
        --model "$MODEL" --port $((8765 + i)) --host 0.0.0.0 --max-model-len 60000 \
        --gpu-memory-utilization 0.92 --dtype bfloat16 --enforce-eager --trust-remote-code \
        --tensor-parallel-size "$TP" \
        --enable-auto-tool-choice --tool-call-parser qwen3_coder --reasoning-parser qwen3 \
        --enable-prefix-caching --mamba-cache-mode align \
        > "$LOG/vllm_${SLURM_JOB_ID}_$i.log" 2>&1 &
    PIDS+=($!)
    PORTS+=($((8765 + i)))
done
trap 'kill ${PIDS[*]} 2>/dev/null' EXIT
up() { for p in "${PORTS[@]}"; do curl -sf "localhost:$p/v1/models" >/dev/null || return 1; done; }
for _ in $(seq 1 240); do
    up && break
    for p in "${PIDS[@]}"; do kill -0 "$p" 2>/dev/null || { log "a vLLM server died"; tail -30 "$LOG"/vllm_${SLURM_JOB_ID}_*.log; exit 1; }; done
    sleep 10
done
up || { log "vLLM not up after 40 min"; exit 1; }
EPS=$(printf 'http://localhost:%s/v1,' "${PORTS[@]}")
EPS=${EPS%,}
log "servers up: $EPS"
if [ "$SLURM_JOB_PARTITION" = lilab ]; then
    scancel -u "$USER" -n "$SLURM_JOB_NAME" -p preempt && log "cancelled any preempt session"
    sleep 30
fi
printf 'job=%s\nnode=%s\nendpoints=%s\nstarted=%s\n' \
    "$SLURM_JOB_ID" "$(hostname)" "${EPS//localhost/$(hostname)}" "$(date -Is)" > "$HOME/joblogs/judge_var_session.txt"

cd "$U/judge-code/nl2sql-v2"
PY=$M/nl2sql-v2/.venv/bin/python
# smoke: one obvious pair, sent as rejudge_pools.py sends calls; the judge must reason, then pick A (three
# tries per server, so one unlucky sample does not end a healthy session; broken output fails all three)
for p in "${PORTS[@]}"; do
    ok=0
    for _ in 1 2 3; do
        "$PY" - "$p" "$MODEL" <<'EOF' && { ok=1; break; }
import re, sys
import openai
port, model = sys.argv[1:]
prompt = ("You are judging two candidate SQL answers to a database question.\n\nQuestion: How many customers "
          "placed more than 5 orders?\n\nCandidate A SQL:\nSELECT COUNT(*) FROM (SELECT customer_id FROM orders "
          "GROUP BY customer_id HAVING COUNT(*) > 5)\nCandidate A execution result:\ncount\n12\n\nCandidate B SQL:\n"
          "SELECT COUNT(*) FROM orders\nCandidate B execution result:\ncount\n4000\n\nWhich candidate correctly "
          'answers the question? Reply with JSON only: {"winner": "A" or "B", "reason": "<one sentence>"}')
c = openai.OpenAI(base_url=f"http://localhost:{port}/v1", api_key="EMPTY", timeout=600)
r = c.chat.completions.create(model=model, temperature=0.6, max_tokens=4096,
                              messages=[{"role": "user", "content": prompt}],
                              extra_body={"chat_template_kwargs": {"enable_thinking": True}})
m = r.choices[0].message.model_dump()
reasoning = m.get("reasoning") or m.get("reasoning_content") or ""
content = m["content"] or ""
print(f"smoke {port}: {len(reasoning)} reasoning chars, {r.usage.completion_tokens} tokens, reply {content[-120:]!r}",
      flush=True)
assert reasoning, "no reasoning"
assert re.findall(r'"winner"\s*:\s*"([AB])"', content)[-1] == "A", "wrong or unparsable verdict"
EOF
    done
    [ $ok = 1 ] || { log "smoke failed on port $p"; exit 1; }
done
while true; do
    pending=0
    for f in $(ls "$Q"/*.args "$Q"/*.lw 2>/dev/null | sort); do
        [ -e "$f.done" ] && continue
        pending=1
        name=$(basename "$f"); name=${name%.*}
        script=scripts/rejudge_pools.py
        [ "${f##*.}" = lw ] && script=scripts/listwise_pools.py
        log "arm $name: start"
        # shellcheck disable=SC2046
        # the arm's arguments come last, so an arm file can point at its own eval set (--evalset, --bq-pools,
        # --bq-base, --bq-questions): the last occurrence wins. Nov 29: one session judged SQLite and BigQuery arms.
        "$PY" "$script" --evalset "$EV" \
            --pools "$W/results/pools" --bq-pools "$BQP" --bq-base "$BQB" \
            --bq-questions "$BQQ" --judge-model "$MODEL" \
            --judge-endpoint "$EPS" --resume $(cat "$f") \
            >> "$LOG/$name.log" 2>&1
        rc=$?
        left=$("$PY" "$script" --evalset "$EV" \
            --pools "$W/results/pools" --bq-pools "$BQP" --bq-base "$BQB" \
            --bq-questions "$BQQ" --judge-model "$MODEL" \
            --judge-endpoint "http://localhost:${PORTS[0]}/v1" --resume $(cat "$f") --count-only 2>/dev/null)
        log "arm $name: exit $rc, calls left: ${left:-?}"
        [ "$rc" = 0 ] && [ "${left:-1}" = 0 ] && touch "$f.done"
        # calls that keep failing on every server (retry records): give up after two passes without progress
        if [ -n "$left" ] && [ "$left" != 0 ] && [ "$left" = "$(cat "$f.left" 2>/dev/null)" ]; then
            n=$(( $(cat "$f.stuck" 2>/dev/null || echo 0) + 1 )); echo $n > "$f.stuck"
            [ $n -ge 2 ] && { log "arm $name: $left calls keep failing; marking done"; touch "$f.done"; }
        fi
        echo "${left:-}" > "$f.left"
        break   # re-scan the queue: a newer arm file may sort first
    done
    if [ $pending = 0 ]; then
        if [ -e "$Q/STOP" ]; then
            log "queue empty and STOP set; exiting"
            scancel -u "$USER" -n "$SLURM_JOB_NAME" -t PENDING   # copies of this session still queued
            scontrol update JobId="$SLURM_JOB_ID" Requeue=0     # see queue_finished above: no requeue at exit
            exit 0
        fi
        sleep 300
    fi
done
