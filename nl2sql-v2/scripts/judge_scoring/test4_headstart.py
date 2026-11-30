#!/usr/bin/env python3
"""Pre-registered test 4 (judge_results.md §15 plan): a doubled majority head start, st[a] = 2(n_a - 1) + sum n_y v,
against production, st[a] = (n_a - 1) + sum n_y v. Both with two asks per ordered pair and the superset rule.
Adopt only if it is positive on q36fe8 AND the paired question bootstrap over all six sets together leaves out 0 (95%).

Per pool, the two rules are scored on the same Monte Carlo vote draws (e2e8.py's method and rule code), so the
difference has no draw noise between rules. Also prints a bootstrap that resamples question ids (all sets' entries for
an id move together), since the six sets share questions.

usage: python3 test4_headstart.py [--draws 4000]
"""
import argparse
import json
import random
import sys
import zlib
from collections import defaultdict

from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(Path(__file__).resolve().parent))
import selection_eval as se  # noqa: E402
from e2e8 import SETS, choose, load  # noqa: E402

R = str(Path(__file__).resolve().parents[3] / "results")
ALL = SETS + [("SQLite q36fe8 (8 runs)", f"{R}/pass8f/pass8f_evalset.json", f"{R}/pass8f/judges/35B_dc.jsonl", None)]
RULES = ("production", "lane prior x2", "unweighted")


def choose_any(r, g, alive, v, contains):
    """e2e8's rules plus "unweighted", what select_answer.py does: each distinct answer counts once (wins over both
    orders of every pair), lane counts only break ties (in se.pick), then the superset rule."""
    if r != "unweighted":
        return choose(r, g, alive, v, contains)
    st = {a: 0.0 for a in alive}
    for x in alive:
        for y in alive:
            if x != y:
                st[x] += v[(x, y)]
                st[y] += 1 - v[(x, y)]
    return se.pick(g, st, ("U",), contains)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--draws", type=int, default=4000)
    ap.add_argument("--votes", type=int, default=2, help="asks per ordered pair (1: ask once)")
    ap.add_argument("--sets", default="", help="comma-separated name prefixes to keep (default all six)")
    args = ap.parse_args()
    rows = []   # (set, iid, production, x2)
    sets = [x for x in ALL if not args.sets or any(x[0].startswith(p) for p in args.sets.split(","))]
    for name, evp, calls, rs in sets:
        ev, samples = load(evp, calls, rs)
        for k, e in ev.items():
            g = [tuple(x) for x in e["groups"]]
            alive = [a for a, x in enumerate(g) if x[0] > 0]
            iid = e.get("iid") or k.split(":")[-1]
            if e["stratum"] not in ("contested", "easy") or not alive:
                c = float(e["stratum"] == "all_correct")
                rows.append((name, iid, c, c, c))
                continue
            ps = samples.get(k, {})
            dist = {(x, y): se.outcomes(ps.get((x, y), []), args.votes) for x in alive for y in alive if x != y}
            rng = random.Random(zlib.crc32(k.encode()))
            hits = defaultdict(float)
            for _ in range(args.draws):
                v = {p: rng.choices(list(d), list(d.values()))[0] for p, d in dist.items()}
                for r in RULES:
                    hits[r] += g[choose_any(r, g, alive, v, set(e.get("contains", ())))][1]
            rows.append((name, iid, hits["production"] / args.draws, hits["lane prior x2"] / args.draws,
                         hits["unweighted"] / args.draws))

    print(f"asks per ordered pair: {args.votes}")
    for base, col in (("production (lane-weighted, as scored since Nov 19)", 2), ("unweighted (what select_answer.py does)", 4)):
        print(f"\nhead start x2 against {base}")
        report(rows, sets, col)


def report(rows, sets, col):
    print(f"{'set':26s} {'base':>8s} {'head x2':>8s} {'change':>7s}  95% bootstrap   up/down")
    for name, *_ in sets:
        r = [x for x in rows if x[0] == name]
        d = [x[3] - x[col] for x in r]
        rng = random.Random(0)
        bs = sorted(sum(rng.choice(d) for _ in d) for _ in range(10000))
        print(f"{name:26s} {sum(x[col] for x in r):8.1f} {sum(x[3] for x in r):8.1f} {sum(d):+7.2f}  "
              f"[{bs[250]:+.2f}, {bs[9750]:+.2f}]  {sum(x > 1e-9 for x in d)}/{sum(x < -1e-9 for x in d)}")
    d = [x[3] - x[col] for x in rows]
    rng = random.Random(0)
    bs = sorted(sum(rng.choice(d) for _ in d) for _ in range(10000))
    lo, hi = bs[250], bs[9750]
    print(f"{'all sets together':26s} {sum(x[col] for x in rows):8.1f} {sum(x[3] for x in rows):8.1f} "
          f"{sum(d):+7.2f}  [{lo:+.2f}, {hi:+.2f}]  questions {len(d)}")
    by_id = defaultdict(float)
    for x in rows:
        by_id[(x[0].split()[0], x[1])] += x[3] - x[col]
    ids = list(by_id.values())
    rng = random.Random(0)
    bc = sorted(sum(rng.choice(ids) for _ in ids) for _ in range(10000))
    print(f"{'  clustered by question id':26s} {'':8s} {'':8s} {sum(ids):+7.2f}  [{bc[250]:+.2f}, {bc[9750]:+.2f}]  "
          f"ids {len(ids)}")
    fe = sum(x[3] - x[col] for x in rows if x[0].startswith("SQLite q36fe8"))
    ok = fe > 0 and lo > 0
    print(f"criterion (pre-registered with all six sets, ask twice): q36fe8 change {fe:+.2f} (> 0: {'yes' if fe > 0 else 'no'}); "
          f"interval leaves out 0: {'yes' if lo > 0 else 'no'} -> {'ADOPT' if ok else 'base stays'}")

if __name__ == "__main__":
    main()
