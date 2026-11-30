#!/usr/bin/env python3
"""Pass@4 scores from a pass@8 judge's samples (Nov 26): each pool restricted to a subset of its lanes, so
the samples judged on the 8-lane pools also score the 4-lane pools inside them, with no new calls and no
run-to-run judge noise between the two. Groups keep their indices and signatures; a group with no lane in
the subset gets n = 0, which selection_eval.py's scorer treats as absent. Caveat: a group's shown SQL came
from its first lane in the 8-lane pool, which may lie outside the subset (same result, other SQL text).

Per subset: pass@1, majority vote (ties at random), each judge's exp1, pass@K and the mixed pools, all of
the eval set's pools; then the full pool minus the subset per judge, paired by question (95% bootstrap).
--all-of K adds the mean over every K-lane subset.

Usage (from nl2sql-v2/):
    python scripts/subpool_scores.py --evalset pass8_evalset.json --pools '<dir>/sp_q36ex8_n12_s*.jsonl' \\
        --judge 35B_dc@U@V2=calls.jsonl --judge 35B_dc=calls.jsonl --subsets 0-3,4-7 --all-of 4
"""

import argparse
import glob
import itertools
import json
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from selection_eval import BQ_GREEDY_RUN, load_samples, pool_key, score_judge, stratum


def majority(groups):
    alive = [g for g in groups if g[0] > 0]
    if not alive:
        return 0.0
    top = max(g[0] for g in alive)
    best = [g for g in alive if g[0] == top]
    return sum(g[1] for g in best) / len(best)


def restrict(evalset, lanes_by_key, subset):
    """The eval set with every pool's group sizes counted over the lanes in subset only."""
    pools = {}
    for k, e in evalset["pools"].items():
        lanes = lanes_by_key[k]
        groups = [(sum(1 for l in lanes if l["group"] == a and l["lane"] in subset
                       and l.get("run") != BQ_GREEDY_RUN), g[1], g[2]) for a, g in enumerate(e["groups"])]
        s, ncorr = stratum(groups)
        pools[k] = {**e, "groups": groups, "stratum": s, "ncorr": ncorr}
    return {**evalset, "pools": pools}


def totals(ev, judged, size):
    gs = [e["groups"] for e in ev["pools"].values()]
    return {"pass@1": sum(sum(g[0] * g[1] for g in grp) for grp in gs) / size,
            "majority": sum(majority(grp) for grp in gs),
            **{j: sum(v[0] for v in r.values()) for j, r in judged.items()},
            f"pass@{size}": sum(any(g[0] > 0 and g[1] for g in grp) for grp in gs),
            "mixed": sum(e["stratum"] in ("contested", "easy") for e in ev["pools"].values())}


def bootstrap(diffs, n=10000):
    rng = random.Random(0)
    bs = sorted(sum(rng.choice(diffs) for _ in diffs) for _ in range(n))
    return sum(diffs), bs[int(0.025 * n)], bs[int(0.975 * n)]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--evalset", required=True)
    ap.add_argument("--pools", required=True, help="glob of the reference pool shards the eval set was built from")
    ap.add_argument("--judge", action="append", required=True, help="NAME[@U][@V<k>]=GLOB[,GLOB...]")
    ap.add_argument("--subsets", default="", help="comma-separated lane ranges, e.g. 0-3,4-7")
    ap.add_argument("--all-of", type=int, help="also the mean over every subset of this many lanes")
    args = ap.parse_args()

    evalset = json.loads(Path(args.evalset).read_text())
    lanes_by_key = {}
    for f in sorted(glob.glob(args.pools)):
        for line in open(f):
            it = json.loads(line)
            lanes_by_key[pool_key(f, it["instance_id"])] = it["lanes"]
    missing = set(evalset["pools"]) - set(lanes_by_key)
    if missing:
        raise SystemExit(f"{len(missing)} eval-set pools have no reference pool, e.g. {sorted(missing)[:3]}")
    nlanes = max(len(v) for v in lanes_by_key.values())
    judges = {}
    for spec in args.judge:
        name, globs = spec.split("=", 1)
        rules = tuple(name.split("@")[1:])
        votes = [int(r[1:]) for r in rules if r[:1] == "V" and r[1:].isdigit()]
        rules = tuple(r for r in rules if not (r[:1] == "V" and r[1:].isdigit()))
        heads = [float(r[1:]) for r in rules if r[:1] == "H" and r[1:].replace(".", "", 1).isdigit()]
        rules = tuple(r for r in rules if not (r[:1] == "H" and r[1:].replace(".", "", 1).isdigit()))
        if set(rules) - {"U", "T"} or len(votes) > 1 or len(heads) > 1:
            raise SystemExit(f"unknown rule in {name}; known: @U @T @V<k> @H<x>")
        judges[name] = (load_samples(globs.split(",")), rules, votes[0] if votes else 1, heads[0] if heads else 1.0)

    def score(subset):
        ev = restrict(evalset, lanes_by_key, set(subset))
        judged = {}
        for name, ((s, sg), rules, votes, head) in judges.items():
            judged[name], skipped = score_judge(ev, s, sg, rules, votes, head)
            if skipped:
                raise SystemExit(f"{name}: pools not scored {dict((r, len(v)) for r, v in skipped.items())}")
        return totals(ev, judged, len(subset)), judged

    full_t, full_j = score(range(nlanes))
    rows = [(f"all {nlanes} lanes", full_t)]
    subs = []
    for rng_ in filter(None, args.subsets.split(",")):
        a, b = map(int, rng_.split("-"))
        subs.append((f"lanes {a}-{b}", list(range(a, b + 1))))
    per_sub = {}
    for label, subset in subs:
        t, j = score(subset)
        rows.append((label, t))
        per_sub[label] = j
    if args.all_of:
        combos = list(itertools.combinations(range(nlanes), args.all_of))
        acc, acc_j = None, {name: {k: 0.0 for k in evalset["pools"]} for name in judges}
        for c in combos:
            t, j = score(c)
            acc = {m: (acc or {}).get(m, 0.0) + v / len(combos) for m, v in t.items()}
            for name in judges:
                for k, v in j[name].items():
                    acc_j[name][k] += v[0] / len(combos)
        rows.append((f"mean of {len(combos)} {args.all_of}-lane", acc))
        per_sub[f"mean of {len(combos)} {args.all_of}-lane"] = {n: {k: (v, v) for k, v in d.items()}
                                                                  for n, d in acc_j.items()}
    cols = list(dict.fromkeys(m for _, t in rows for m in t))
    print(f"{len(evalset['pools'])} pools, correct counts (judges: exp1)")
    print(f"{'':22s} " + " ".join(f"{c:>12s}" for c in cols))
    for label, t in rows:
        print(f"{label:22s} " + " ".join(f"{t[c]:12.1f}" if c in t else f"{'':>12s}" for c in cols))
    print("\nfull pool minus subset, same judge samples, paired by question (95% bootstrap)")
    for label, j in per_sub.items():
        for name in judges:
            diffs = [full_j[name][k][0] - j[name][k][0] for k in evalset["pools"]]
            tot, lo, hi = bootstrap(diffs)
            print(f"  {name:14s} all {nlanes} - {label:18s} {tot:+6.1f} [{lo:+.1f}, {hi:+.1f}]  up/down "
                  f"{sum(d > 1e-9 for d in diffs)}/{sum(d < -1e-9 for d in diffs)}")


if __name__ == "__main__":
    main()
