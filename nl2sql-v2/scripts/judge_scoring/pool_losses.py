"""Where the two top judges lose on bq17's 65 mixed pools, question by question: the loss (1 - exp1) of the
35B (diff_cmp, both runs pooled, 8 samples) and the 27B (diff_cmp, 4 samples), the readers' cause for the 22
questions read on Nov 18 (the cause of the comparison with the largest single gain), and for every pool the
share of the 27B's calls without a verdict. Unread questions are not read here (round 2 tests on them).
usage (from repo root): python3 nl2sql-v2/scripts/judge_scoring/pool_losses.py"""
import glob
import json
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
B = ROOT / "results/bq17"
H = B / "anatomy"
sys.path.insert(0, str(ROOT / "nl2sql-v2/scripts"))
from selection_eval import load_samples

ev = json.load(open(B / "bq17_evalset.json"))["pools"]
pools = json.load(open(B / "pools_vs_35B_pooled8.json"))
pairs = json.load(open(H / "pairs_bq17.json"))
byq = defaultdict(list)
for p in pairs:
    if p["q"] <= 0.5:
        byq[p["iid"]].append(p)
cause = {}
for f in sorted(glob.glob(str(H / "readings_*.json"))):
    for r in json.load(open(f)):
        p = byq[r["iid"]][int(r["pair"]) - 1]
        cause.setdefault(r["iid"], []).append((p["gain_if_fixed"], r["cause"]))
qcause = {i: max(c)[1] for i, c in cause.items()}
calls = defaultdict(lambda: [0, 0])
for line in open(B / "judges/27b_dc.jsonl"):
    r = json.loads(line)
    if r.get("retry"):
        continue
    calls[r["key"]][0] += 1
    calls[r["key"]][1] += r.get("p_first") is None and r.get("verdict") not in ("A", "B")
mixed = sorted((k for k, e in ev.items() if e["stratum"] in ("contested", "easy")),
               key=lambda k: -(2 - pools["35B_pooled8"][k][0] - pools["27b_dc"][k][0]))
tot = defaultdict(lambda: [0.0, 0.0, 0])
print(f"{'question':9s} {'stratum':9s} {'35B loss':>8s} {'27B loss':>8s} {'27B no verdict':>14s}  cause (read questions)")
for k in mixed:
    l35, l27 = 1 - pools["35B_pooled8"][k][0], 1 - pools["27b_dc"][k][0]
    n, miss = calls[k]
    c = qcause.get(ev[k]["iid"], "unread")
    t = tot[c]; t[0] += l35; t[1] += l27; t[2] += 1
    if l35 > 0.05 or l27 > 0.05:
        print(f"{ev[k]['iid']:9s} {ev[k]['stratum']:9s} {l35:8.2f} {l27:8.2f} {miss:5d}/{n:<4d} {miss / max(n, 1):5.0%}  {c}")
print("\nloss by cause (pools):")
for c, (a, b, n) in sorted(tot.items(), key=lambda x: -x[1][0]):
    print(f"  {c:24s} {n:3d} pools  35B {a:5.1f}  27B {b:5.1f}")
print(f"  {'all':24s} {sum(t[2] for t in tot.values()):3d} pools  35B {sum(t[0] for t in tot.values()):5.1f}  "
      f"27B {sum(t[1] for t in tot.values()):5.1f}")
