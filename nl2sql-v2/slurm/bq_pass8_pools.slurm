#!/bin/bash
# Selection-eval pools for Rohini's BigQuery pass@8 (Nov 26: bigquery_pass8, 8 temperature-0.7 lanes over all 204
# questions). CPU only, no BigQuery: every lane's result is read from its trace preview. Steps, each resumable:
#   1. install the staged judge scripts (~/judge-code-staging/$STAGE/*.py) into judge-code, originals kept
#      as *.bak_$STAGE;
#   2. bq_judge_pools.py --no-judge: equal results grouped, groups labelled with each lane's recorded score
#      (16 shards);
#   3. selection_eval.py build: the BigQuery-only eval set;
#   4. build_compare_cache.py: diff_cmp's comparisons (8 shards, merged; production version 2);
#   5. checks: calls the 35B diff_cmp arm will make (4 samples), and one dry-run prompt.
# The judge arm then runs in judge_variants.slurm with EVALSET, BQ_POOLS, BQ_BASE, BQ_QUESTIONS, QUEUE and LOG
# pointed at $R (as for bq17 on Nov 17).
# Another run package: BASE (its lane dirs) and EVOUT (the eval set) with its own R, e.g. Nov 29:
#   sbatch --partition=preempt --qos=preempt_cpu_qos --job-name=bqf8_pools --export=ALL,R=$HOME/bq_finalpass8,\
#       BASE=$HOME/bq_finalpass8/bigquery_finalpass8,EVOUT=$HOME/bq_finalpass8/bq_finalpass8_evalset.json,STAGE=fp8 \
#       ~/slurm/bq_pass8_pools.slurm
#
#   sbatch --partition=preempt --qos=preempt_cpu_qos ~/slurm/bq_pass8_pools.slurm
# (preempt_qos requires at least one GPU and a CPU-only job under it is cancelled; use preempt_cpu_qos)
#
#SBATCH --job-name=bq8_pools
#SBATCH --cpus-per-task=16
#SBATCH --mem=48G
#SBATCH --time=03:00:00
#SBATCH --open-mode=append
#SBATCH --output=/home/%u/joblogs/bq8_pools_%j.out
set -u -o pipefail
U=/data/user_data/$USER
M=$U/nl2sql-databao                     # benchmark venv
W=$U/nl2sql-sel                         # Spider2 reference pools (build_compare_cache.py and rejudge_pools.py want the dir)
R=${R:-$HOME/bq_pass8}                  # inputs (bigquery_pass8/, bq_questions.jsonl) and outputs, login-node readable
BASE=${BASE:-$R/bigquery_pass8}         # the runs (Nov 29: BASE=$R/bigquery_finalpass8 for Rohini's final pass@8)
EVOUT=${EVOUT:-$R/bq_pass8_evalset.json}
STAGE=${STAGE:-bq_pass8}
C=$U/judge-code/nl2sql-v2
PY=$M/nl2sql-v2/.venv/bin/python
export NL2SQL_DATA_ROOT=$M
log() { echo "[$(date -Is)] $*"; }
log "node=$(hostname) job=$SLURM_JOB_ID base=$BASE stage=$STAGE"

for s in ~/judge-code-staging/$STAGE/*.py; do
    [ -e "$s" ] || continue             # an empty stage installs nothing
    f=$(basename "$s")
    [ -e "$C/scripts/$f" ] && [ ! -e "$C/scripts/$f.bak_$STAGE" ] && cp -p "$C/scripts/$f" "$C/scripts/$f.bak_$STAGE"
    cp "$s" "$C/scripts/$f.tmp.$$" && mv -f "$C/scripts/$f.tmp.$$" "$C/scripts/$f" || exit 1
    md5sum "$C/scripts/$f"
done
cd "$C" || exit 1
mkdir -p "$R/pools" "$R/logs" "$R/cmp"

PIDS=()
for k in $(seq 0 15); do
    "$PY" scripts/bq_judge_pools.py --no-judge --shard "$k/16" --resume --base "$BASE" \
        --questions "$R/bq_questions.jsonl" --output "$R/pools/groups_n16_s$k.jsonl" > "$R/logs/pools_s$k.log" 2>&1 &
    PIDS+=($!)
done
fail=0
for p in "${PIDS[@]}"; do wait "$p" || fail=$((fail+1)); done
log "pool shards finished, $fail failed"
[ $fail = 0 ] || exit 1

"$PY" scripts/selection_eval.py build --bq-pools "$R/pools" --bq-ref-prefix groups --out "$EVOUT" \
    | tee "$R/evalset_summary.txt" || exit 1

PIDS=()
for k in $(seq 0 7); do
    "$PY" scripts/build_compare_cache.py --evalset "$EVOUT" --pools "$W/results/pools" \
        --bq-pools "$R/pools" --bq-ref-prefix groups --bq-base "$BASE" --shard "$k/8" \
        --out "$R/cmp/compare_cache_s$k.jsonl" > "$R/logs/cmp_s$k.log" 2>&1 &
    PIDS+=($!)
done
fail=0
for p in "${PIDS[@]}"; do wait "$p" || fail=$((fail+1)); done
log "comparison shards finished, $fail failed"
[ $fail = 0 ] || exit 1
cat "$R/cmp/"compare_cache_s*.jsonl > "$R/compare_cache.jsonl"
tail -n 2 "$R"/logs/cmp_s*.log

ARGS=(--evalset "$EVOUT" --pools "$W/results/pools" --bq-pools "$R/pools" --bq-ref-prefix groups
      --bq-base "$BASE" --bq-questions "$R/bq_questions.jsonl" --comparisons "$R/compare_cache.jsonl"
      --judge-endpoint http://localhost:1/v1 --judge-model x)
log "diff_cmp x4 calls: $("$PY" scripts/rejudge_pools.py "${ARGS[@]}" --variants diff_cmp --samples 4 \
    --out-dir "$R/empty" --count-only)"
"$PY" scripts/rejudge_pools.py "${ARGS[@]}" --variants diff_cmp --out-dir "$R/empty" --dry-run > "$R/dryrun.txt" 2>&1
log "dry run: exit $?, $(wc -c < "$R/dryrun.txt") chars, schema lines $(grep -c 'Full database schema' "$R/dryrun.txt"), comparison sections $(grep -c '^--- Result comparison' "$R/dryrun.txt"), unavailable $(grep -c '^Comparison unavailable' "$R/dryrun.txt")"
log "done"
