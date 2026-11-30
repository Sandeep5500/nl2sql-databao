"""Every (judge, arm) against the 35B production setup (base, 8,192 tokens), 8 runs, rule @U@H2 (Nov 26), on
SQLite q36fe8 (sq) or BigQuery pass@8 (bq), paired by question; reads the per-arm sample files that
score_v4.py writes to results/v4test/judges/. Behind the 27B-vs-35B table in judge_results.md §15.

usage: python3 cross_judges.py [sq|bq]
"""
import json, random, sys, zlib
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import selection_eval as se
from score_v4 import D, EVAL, NEW8
BENCH = sys.argv[1] if len(sys.argv) > 1 else "sq"
ev = json.load(open(EVAL[BENCH]))["pools"]; keys = sorted(ev)
def score(k, S):
    e = ev[k]
    if e["stratum"] not in ("contested", "easy"):
        return float(e["stratum"] == "all_correct")
    return se.pool_scores([tuple(x) for x in e["groups"]], {p: list(v) for p, v in S.get(k, {}).items()},
                          seed=zlib.crc32(k.encode()), contains=e.get("contains", ()), **NEW8)[0]
combos = [("35B", "base", "8k"), ("35B", "v4", "8k"), ("35B", "v4fl", "8k"),
          ("27B", "base", "32k"), ("27B", "v4", "32k"), ("27B", "v4fl", "32k")]
sc = {}
for j, a, b in combos:
    S = se.load_samples([str(D / "judges" / f"{BENCH}_{j}_{a}_{b}.jsonl")])[0]
    sc[(j, a)] = {k: score(k, S) for k in keys}
ref = sc[("35B", "base")]
# context: mean single run and the ceiling (some run right)
singles = sum(sum(g[0] * g[1] for g in ev[k]["groups"]) / max(1, sum(g[0] for g in ev[k]["groups"])) for k in keys)
print(f"ceiling (some run right): {sum(any(g[0] > 0 and g[1] for g in ev[k]['groups']) for k in keys)}; average single run ~{singles:.1f}")
for (j, a), s in sc.items():
    d = [s[k] - ref[k] for k in keys]
    rng = random.Random(0)
    bs = sorted(sum(rng.choice(d) for _ in d) for _ in range(10000))
    print(f"{j} {a:5s} {sum(s.values()):6.2f}  vs 35B base {sum(d):+6.2f} [{bs[250]:+.1f}, {bs[9750]:+.1f}] up/down {sum(x > .02 for x in d)}/{sum(x < -.02 for x in d)}")
