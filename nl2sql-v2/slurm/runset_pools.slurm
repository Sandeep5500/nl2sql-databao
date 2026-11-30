#!/bin/bash
# Selection-eval pools for Spider2 run sets added after the Nov 12 eval set (Nov 18: Sandeep's q36e and
# q36x, 4 lanes each). CPU only. A run set's lanes are $R/csv/<rs>_pass4_k{1..4}.csv, or the comma-separated
# CSV paths in $R/csv/<rs>.runs when that file exists (Nov 26: q36ex8, the 8 lanes of q36e and q36x).
# Steps, each resumable:
#   1. install the staged judge scripts (~/judge-code-staging/$STAGE/*.py) into judge-code, originals kept
#      as *.bak_$STAGE;
#   2. judge_pools.py --no-judge: every lane's SQL re-run as the reference pools ran it, equal results
#      grouped, groups labelled by the scorer (12 shards per run set);
#   3. runset_evalset.py: the eval set, halves from the Nov 12 split by database, plus a label check;
#   4. build_compare_cache.py: diff_cmp's comparisons (8 shards, merged);
#   5. checks: calls each judge arm will make, and one dry-run prompt.
# The judge arms then run in judge_variants.slurm (35B: EVALSET, QUEUE, LOG set to $R) and
# jev_variants.slurm (27B: EVALSET, COMPARISONS, REF_PREFIX=groups/sp, OUT, LOG).
#
#   sbatch --partition=lilab --qos=lilab_qos --exclude=babel-w9-28 ~/slurm/runset_pools.slurm
#   sbatch --partition=preempt --qos=preempt_cpu_qos --export=ALL,R=$HOME/pass8,RUNSETS=q36ex8,STAGE=pass8 \
#       ~/slurm/runset_pools.slurm                                                      (pass@8, Nov 26)
# (preempt_qos requires at least one GPU and a CPU-only job under it is cancelled; use preempt_cpu_qos)
#
#SBATCH --job-name=runset_pools
#SBATCH --cpus-per-task=16
#SBATCH --mem=48G
#SBATCH --time=03:00:00
#SBATCH --open-mode=append
#SBATCH --output=/home/%u/joblogs/runset_pools_%j.out
set -u -o pipefail
U=/data/user_data/$USER
M=$U/nl2sql-databao                     # benchmark venv, Spider2 DBs and gold
W=$U/nl2sql-sel
R=${R:-$HOME/runsets}                   # inputs (csv/) and outputs, readable from the login node
RUNSETS=${RUNSETS:-q36e q36x}
STAGE=${STAGE:-runsets}
PREFIX=groups/sp
C=$U/judge-code/nl2sql-v2
PY=$M/nl2sql-v2/.venv/bin/python
export NL2SQL_DATA_ROOT=$M
log() { echo "[$(date -Is)] $*"; }
log "node=$(hostname) job=$SLURM_JOB_ID runsets=$RUNSETS stage=$STAGE"

for s in ~/judge-code-staging/$STAGE/*.py; do
    f=$(basename "$s")
    [ -e "$C/scripts/$f" ] && [ ! -e "$C/scripts/$f.bak_$STAGE" ] && cp -p "$C/scripts/$f" "$C/scripts/$f.bak_$STAGE"
    cp "$s" "$C/scripts/$f.tmp.$$" && mv -f "$C/scripts/$f.tmp.$$" "$C/scripts/$f" || exit 1
    md5sum "$C/scripts/$f"
done
cd "$C" || exit 1
mkdir -p "$W/results/pools/groups" "$R/pools" "$R/logs" "$R/cmp"

PIDS=()
for rs in $RUNSETS; do
    if [ -e "$R/csv/$rs.runs" ]; then
        runs=$(tr -d ' \n' < "$R/csv/$rs.runs")
    else
        runs="$R/csv/${rs}_pass4_k1.csv,$R/csv/${rs}_pass4_k2.csv,$R/csv/${rs}_pass4_k3.csv,$R/csv/${rs}_pass4_k4.csv"
    fi
    log "$rs lanes: $runs"
    for k in $(seq 0 11); do
        "$PY" scripts/judge_pools.py --no-judge --shard "$k/12" --resume --runs "$runs" \
            --output "$W/results/pools/${PREFIX}_${rs}_n12_s$k.jsonl" > "$R/logs/pools_${rs}_s$k.log" 2>&1 &
        PIDS+=($!)
    done
done
fail=0
for p in "${PIDS[@]}"; do wait "$p" || fail=$((fail+1)); done
log "pool shards finished, $fail failed"
[ $fail = 0 ] || exit 1
cp "$W/results/pools/groups/"sp_*_n12_s*.jsonl "$R/pools/"

"$PY" scripts/runset_evalset.py --pools "$W/results/pools" --ref-prefix "$PREFIX" --runsets "${RUNSETS// /,}" \
    --split-from "$W/results/variants/selection_evalset.json" --out "$R/runsets_evalset.json" \
    | tee "$R/evalset_summary.txt" || exit 1

PIDS=()
for k in $(seq 0 7); do
    "$PY" scripts/build_compare_cache.py --evalset "$R/runsets_evalset.json" --pools "$W/results/pools" \
        --ref-prefix "$PREFIX" --select "half=design|test" --shard "$k/8" --out "$R/cmp/compare_cache_s$k.jsonl" \
        > "$R/logs/cmp_s$k.log" 2>&1 &
    PIDS+=($!)
done
fail=0
for p in "${PIDS[@]}"; do wait "$p" || fail=$((fail+1)); done
log "comparison shards finished, $fail failed"
[ $fail = 0 ] || exit 1
cat "$R/cmp/"compare_cache_s*.jsonl > "$R/compare_cache.jsonl"
tail -n 3 "$R"/logs/cmp_s*.log

ARGS=(--evalset "$R/runsets_evalset.json" --pools "$W/results/pools" --ref-prefix "$PREFIX"
      --comparisons "$R/compare_cache.jsonl" --judge-endpoint http://localhost:1/v1 --judge-model x)
log "diff_cmp x4 calls per judge: $("$PY" scripts/rejudge_pools.py "${ARGS[@]}" --variants diff_cmp --samples 4 \
    --out-dir "$R/empty" --count-only)"
"$PY" scripts/rejudge_pools.py "${ARGS[@]}" --variants diff_cmp --out-dir "$R/empty" --dry-run > "$R/dryrun.txt" 2>&1
log "dry run: exit $?, $(wc -c < "$R/dryrun.txt") chars, comparison lines $(grep -c '^Shapes:' "$R/dryrun.txt")"
log "done"
