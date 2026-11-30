#!/bin/bash
# usage: score_pass8f.sh OUT
# Note (Nov 30): the Babel calls file is zstd-compressed since Nov 28, so its fetch below fails ("no calls yet")
# and leaves the local copy, results/pass8f/fetched/35b.jsonl, which is final.
# The 35B diff_cmp judge on the SQLite pass@8 run set q36fe8 (Nov 26): Sandeep's q36e (lanes 0-3) and Julie's q36f
# (lanes 4-7; local356 missing from her run, added as a no-answer row), pooled into 8 lanes per question. Julie's
# pass@4 is the lanes 4-7 sub-pool, scored from the same samples (subpool_scores.py). Adapted from score_pass8.sh.
# Fetches the eval set and the calls from Babel (~/pass8f, ~/judge-tmp/pass8f/35b), keeps complete samples (every ordered pair of every mixed pool), scores the production
# rule (35B_dc@U@V2: each ordered pair asked twice, superset upgrade) and the one-ask rule (35B_dc) with
# selection_eval.py, and prints pass@1, majority vote (ties at random), the judges and pass@8. The 4-lane
# baselines are the same judge and rule on q36e and q36x alone, from the Nov 19 fresh samples
# (results/prod_nov19/fetched/runsets); the pass@8 minus 4-lane differences are paired by question, with a 95%
# bootstrap over questions.
ROOT=$(cd "$(dirname "$0")/../../.." && pwd)
D=$ROOT/results/pass8f
R4=$ROOT/results/runsets_nov18
F4=$ROOT/results/prod_nov19/fetched/runsets
OUT=$(cd "$(dirname "$1")" && pwd)/$(basename "$1")
mkdir -p "$D/fetched" "$D/judges" "$D/pools"
scp -q babel:pass8f/runsets_evalset.json "$D/pass8f_evalset.json"
scp -q "babel:pass8f/pools/sp_q36fe8_n12_s*.jsonl" "$D/pools/"
scp -q babel:pass8f/evalset_summary.txt "$D/"
scp -q "babel:judge-tmp/pass8f/35b/calls_diff_cmp.jsonl" "$D/fetched/35b.jsonl" 2>/dev/null || echo "35B: no calls yet"
python3 - "$D" <<'PYEOF'
import json, sys
from collections import Counter
from pathlib import Path
D = Path(sys.argv[1])
ev = json.load(open(D / "pass8f_evalset.json"))["pools"]
PAIRS = sum(len([g for g in e["groups"] if g[0] > 0]) * (len([g for g in e["groups"] if g[0] > 0]) - 1)
            for e in ev.values() if e["stratum"] in ("contested", "easy"))
rs = {}
p = D / "fetched" / "35b.jsonl"
for line in open(p) if p.exists() else []:
    try:
        r = json.loads(line)
    except ValueError:
        continue
    if not r.get("retry"):
        rs[(r["key"], r["first"], r["second"], r["sample"])] = r
per = Counter(r["sample"] for r in rs.values())
keep = sorted(s for s, n in per.items() if n == PAIRS)
kept = [r for r in rs.values() if r["sample"] in keep]
miss = sum(1 for r in kept if r.get("p_first") is None and r.get("verdict") not in ("A", "B"))
trunc = sum(1 for r in kept if r.get("truncated"))
tmo = sum(r.get("timeouts", 0) for r in rs.values())
with open(D / "judges" / "35B_dc.jsonl", "w") as f:
    for r in kept:
        f.write(json.dumps(r) + "\n")
print(f"ordered pairs per sample {PAIRS}; calls per sample {dict(sorted(per.items()))} -> complete {keep}; "
      f"no verdict {miss}/{len(kept)} ({miss / max(len(kept), 1):.1%}), truncated {trunc}, client timeouts {tmo}")
PYEOF
[ -s "$D/judges/35B_dc.jsonl" ] || { echo "no complete samples yet"; exit 0; }
cd "$ROOT/nl2sql-v2"
J="$D/judges/35B_dc.jsonl"
python3 scripts/selection_eval.py score --evalset "$D/pass8f_evalset.json" --judge "35B_dc@U@V2=$J" \
    --judge "35B_dc@U=$J" --judge "35B_dc=$J" --stats --dump "$D/pools_pass8f.json" > "$OUT" 2>&1
echo "score exit $?"
python3 scripts/selection_eval.py score --evalset "$R4/runsets_evalset.json" \
    --judge "35B_dc@U@V2=$F4/calls_diff_cmp.jsonl" --judge "35B_dc@U=$F4/calls_diff_cmp.jsonl" --judge "35B_dc=$F4/calls_diff_cmp.jsonl" \
    --dump "$D/pools_pass4_fresh.json" > "$D/score_pass4_fresh.txt" 2>&1
echo "4-lane score exit $?"
python3 - "$D/pass8f_evalset.json" "$D/pools_pass8f.json" "$R4/runsets_evalset.json" "$D/pools_pass4_fresh.json" <<'PYEOF' | tee -a "$OUT"
import json, random, sys
ev8 = json.load(open(sys.argv[1]))["pools"]; d8 = json.load(open(sys.argv[2]))
ev4 = json.load(open(sys.argv[3]))["pools"]; d4 = json.load(open(sys.argv[4]))
def majority(groups):
    alive = [g for g in groups if g[0] > 0]
    if not alive:
        return 0.0
    top = max(g[0] for g in alive); best = [g for g in alive if g[0] == top]
    return sum(g[1] for g in best) / len(best)
def table(ev, d, nl):
    for rs in sorted({e["runset"] for e in ev.values()}):
        ks = [k for k, e in ev.items() if e["runset"] == rs]
        p1 = sum(sum(g[0] * g[1] for g in ev[k]["groups"]) / nl for k in ks)
        mj = sum(majority(ev[k]["groups"]) for k in ks)
        pk = sum(any(g[0] > 0 and g[1] for g in ev[k]["groups"]) for k in ks)
        mixed = sum(ev[k]["stratum"] in ("contested", "easy") for k in ks)
        print(f"{rs:7s} {nl:5d} {p1:7.2f} {mj:8.1f} " + " ".join(f"{sum(d[j][k][0] for k in ks):12.1f}" for j in d)
              + f" {pk:7d} {mixed:6d}")
print("\nper run set, correct of 135 (judges: exp1, the exact expected accuracy over the samples)")
print(f"{'set':7s} {'lanes':>5s} {'pass@1':>7s} {'majority':>8s} " + " ".join(f"{j:>12s}" for j in d8)
      + f" {'pass@K':>7s} {'mixed':>6s}")
table(ev8, d8, 8)
table(ev4, d4, 4)
print("\npass@8 minus 4-lane, same judge and rule, paired by question (95% bootstrap over the 135 questions)")
for j in d8:
    by8 = {ev8[k]["iid"]: d8[j][k][0] for k in ev8}
    for rs in ("q36e",):
        by4 = {ev4[k]["iid"]: d4[j][k][0] for k in ev4 if ev4[k]["runset"] == rs}
        diffs = [by8[i] - by4[i] for i in by8]
        rng = random.Random(0)
        bs = sorted(sum(rng.choice(diffs) for _ in diffs) for _ in range(10000))
        print(f"  {j:12s} pass@8 - {rs}: {sum(diffs):+.1f} [{bs[250]:+.1f}, {bs[9750]:+.1f}]  "
              f"up/down {sum(x > 1e-9 for x in diffs)}/{sum(x < -1e-9 for x in diffs)}")
PYEOF
# the same comparison from the pass@8 samples alone (no run-to-run judge noise): lanes 0-3 are q36e, 4-7 q36f
echo -e "\n4-lane pools inside the 8-lane ones, scored from the pass@8 samples (lanes 0-3 = q36e, 4-7 = q36f (Julie))" | tee -a "$OUT"
python3 scripts/subpool_scores.py --evalset "$D/pass8f_evalset.json" --pools "$D/pools/sp_q36fe8_n12_s*.jsonl" \
    --judge "35B_dc@U@V2=$J" --judge "35B_dc@U=$J" --judge "35B_dc=$J" --subsets 0-3,4-7 --all-of 4 | tee -a "$OUT"
