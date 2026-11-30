#!/usr/bin/env python3
"""End-to-end view of answer selection (Nov 26): where the questions go from the agent's runs to the pick, and why
the judge does not do better. Offline, from judge samples already collected; q36fe8 is left out (an unread test set).

Sets: SQLite q36ex8 (8 runs) and BigQuery pass@8 (8 runs), bq17 (BigQuery, 4 runs, stored samples), SQLite q36e and
q36x (4 runs each, Nov 19 fresh samples). Judge: the production 35B with diff_cmp.

  1. waterfall: questions with no right answer / all right / mixed, and the judge's picks in the mixed ones
  2. per-comparison accuracy: P(right) on right-vs-wrong ordered calls, by the number of distinct answers in the pool
  3. other ways to combine the same votes (Monte Carlo over vote draws, every rule with the superset rule):
     production (lane-weighted soft round robin); hard pairwise wins (Copeland, lane-weighted); Condorcet winner else
     majority; majority unless an answer beats the largest one with combined vote >= t; lane prior x0.5 / x2;
     random answer, random run (pass@1), majority, pass@K
  4. overturns: pools where the judge's pick differs from the largest answer; who is right
  5. confidence: does the judge's own P(first) separate its right calls from its wrong ones (AUROC), and how much of
     the loss comes from comparisons it gets wrong in every sample
  6. persistence: is the judge's loss on a question repeated in another run of the same questions

usage: python3 e2e8.py [--draws 2000]
"""
import argparse
import json
import random
import sys
import zlib
from collections import defaultdict

from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import selection_eval as se  # noqa: E402

R = str(Path(__file__).resolve().parents[3] / "results")
SETS = [
    ("SQLite q36ex8 (8 runs)", f"{R}/pass8/pass8_evalset.json", f"{R}/pass8/judges/35B_dc.jsonl", None),
    ("BigQuery pass8 (8 runs)", f"{R}/bq_pass8/bq_pass8_evalset.json", f"{R}/bq_pass8/judges/35B_dc.jsonl", None),
    ("BigQuery bq17 (4 runs)", f"{R}/bq17/bq17_evalset.json", f"{R}/bq17/judges/35B_dc.jsonl", None),
    ("SQLite q36e (4 runs)", f"{R}/runsets_nov18/runsets_evalset.json", f"{R}/prod_nov19/fetched/runsets/calls_diff_cmp.jsonl", "q36e"),
    ("SQLite q36x (4 runs)", f"{R}/runsets_nov18/runsets_evalset.json", f"{R}/prod_nov19/fetched/runsets/calls_diff_cmp.jsonl", "q36x"),
]
RULES = ["production", "copeland", "condorcet else majority", "majority unless beaten 0.75",
         "majority unless beaten 1.0", "lane prior x0.5", "lane prior x2"]


def load(ev_path, calls, runset):
    ev = json.load(open(ev_path))["pools"]
    if runset:
        ev = {k: e for k, e in ev.items() if e.get("runset") == runset}
    samples, _ = se.load_samples([calls])
    return ev, samples


def combined(v, x, y):
    """x's share over both orders of the pair {x, y}."""
    return (v[(x, y)] + 1 - v[(y, x)]) / 2


def choose(rule, g, alive, v, contains):
    n = {a: g[a][0] for a in alive}
    if rule in ("production", "lane prior x0.5", "lane prior x2"):
        lam = {"production": 1.0, "lane prior x0.5": 0.5, "lane prior x2": 2.0}[rule]
        st = {a: lam * (n[a] - 1.0) for a in alive}
        for x in alive:
            for y in alive:
                if x != y:
                    st[x] += n[y] * v[(x, y)]
                    st[y] += n[x] * (1 - v[(x, y)])
    elif rule == "copeland":
        st = {a: n[a] - 1.0 for a in alive}
        for i, x in enumerate(alive):
            for y in alive[i + 1:]:
                w = combined(v, x, y)
                st[x] += n[y] * (1.0 if w > 0.5 else 0.5 if w == 0.5 else 0.0) * 2
                st[y] += n[x] * (1.0 if w < 0.5 else 0.5 if w == 0.5 else 0.0) * 2
    elif rule == "condorcet else majority":
        win = [x for x in alive if all(combined(v, x, y) > 0.5 for y in alive if y != x)]
        st = {a: (1e6 if win and a == win[0] else 0) + n[a] for a in alive}
    elif rule.startswith("majority unless beaten"):
        t = float(rule.split()[-1])
        top = max(alive, key=lambda a: (n[a], -a))
        beat = [x for x in alive if x != top and combined(v, x, top) >= t]
        best = max(beat, key=lambda x: (combined(v, x, top), n[x], -x)) if beat else top
        st = {a: (1e6 if a == best else 0) + n[a] for a in alive}
    return se.pick(g, st, ("U",), contains)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--draws", type=int, default=2000)
    args = ap.parse_args()
    per_q = {}
    for name, evp, calls, rs in SETS:
        ev, samples = load(evp, calls, rs)
        N = len(ev)
        strata = defaultdict(int)
        for e in ev.values():
            strata[e["stratum"]] += 1
        tot = defaultdict(float)
        base = {"pass@1": 0.0, "majority": 0.0, "random answer": 0.0, "pass@K": 0.0}
        acc_by_n = defaultdict(lambda: [0.0, 0])
        over = {"pools": 0.0, "judge right": 0.0, "majority right": 0.0}
        conf = []          # (P(right) from p_first, right?) per right-vs-wrong call
        unanimous_wrong_loss = 0.0
        loss_q = {}
        for k, e in ev.items():
            g = [tuple(x) for x in e["groups"]]
            alive = [a for a, x in enumerate(g) if x[0] > 0]
            if not alive:
                continue
            nl = sum(x[0] for x in g if x[0] > 0)
            base["pass@1"] += sum(x[0] * x[1] for x in g) / max(nl, 1)
            top = max(x[0] for x in g if x[0] > 0)
            tops = [x for x in g if x[0] == top]
            base["majority"] += sum(x[1] for x in tops) / len(tops)
            base["random answer"] += sum(g[a][1] for a in alive) / len(alive)
            base["pass@K"] += float(any(g[a][1] for a in alive))
            if e["stratum"] not in ("contested", "easy"):
                c = float(e["stratum"] == "all_correct")
                for r in RULES:
                    tot[r] += c
                continue
            ps = samples.get(k, {})
            dist = {(x, y): se.outcomes(ps.get((x, y), []), 2) for x in alive for y in alive if x != y}
            rng = random.Random(zlib.crc32(k.encode()))
            hits = defaultdict(float)
            maj_pick = max(alive, key=lambda a: (g[a][0], -a))
            for _ in range(args.draws):
                v = {p: rng.choices(list(d), list(d.values()))[0] for p, d in dist.items()}
                for r in RULES:
                    p = choose(r, g, alive, v, set(e.get("contains", ())))
                    hits[r] += g[p][1]
                    if r == "production" and p != maj_pick:
                        over["pools"] += 1 / args.draws
                        over["judge right"] += g[p][1] / args.draws
                        over["majority right"] += g[maj_pick][1] / args.draws
            for r in RULES:
                tot[r] += hits[r] / args.draws
            loss_q[e.get("iid") or k.split(":")[-1]] = 1 - hits["production"] / args.draws
            # per-comparison accuracy and confidence, right-vs-wrong ordered pairs
            for x in alive:
                for y in alive:
                    if x == y or g[x][1] == g[y][1]:
                        continue
                    vals = [0.5 if s is None else s for s in ps.get((x, y), [])]
                    if not vals:
                        continue
                    right_first = g[x][1] == 1
                    q = sum(vals) / len(vals) if right_first else 1 - sum(vals) / len(vals)
                    acc_by_n[min(len(alive), 6)][0] += q
                    acc_by_n[min(len(alive), 6)][1] += 1
                    for s in ps.get((x, y), []):
                        if s is not None:
                            conf.append((s if right_first else 1 - s))
            # loss from right-vs-wrong pairs the judge gets wrong in every sample: fix those alone
            fixed = {pp: list(vv) for pp, vv in ps.items()}
            for x in alive:
                for y in alive:
                    if x < y and g[x][1] != g[y][1]:
                        r_, w_ = (x, y) if g[x][1] else (y, x)
                        pooled = [s for s in ps.get((r_, w_), []) if s is not None] + \
                                 [1 - s for s in ps.get((w_, r_), []) if s is not None]
                        if pooled and max(pooled) == 0:
                            fixed[(r_, w_)], fixed[(w_, r_)] = [1], [0]
            b0 = se.pool_scores(g, ps, seed=zlib.crc32(k.encode()), rules=("U",), contains=e.get("contains", ()), votes=2)[0]
            b1 = se.pool_scores(g, fixed, seed=zlib.crc32(k.encode()), rules=("U",), contains=e.get("contains", ()), votes=2)[0]
            unanimous_wrong_loss += b1 - b0
        per_q[name] = loss_q
        mixed = strata["contested"] + strata["easy"]
        print(f"\n=== {name}: {N} questions")
        print(f"  1. waterfall: no right answer {strata['no_correct']}, all right {strata['all_correct']}, mixed {mixed}; "
              f"production picks {tot['production']:.1f} = {strata['all_correct']} + {tot['production'] - strata['all_correct']:.1f} of {mixed} mixed; "
              f"pass@K {base['pass@K']:.0f}; judge loss {base['pass@K'] - tot['production']:.1f}")
        print("  2. P(right) per right-vs-wrong call by distinct answers in the pool: " +
              ", ".join(f"{n_}{'+' if n_ == 6 else ''}: {a / c:.2f} ({c})" for n_, (a, c) in sorted(acc_by_n.items())))
        print(f"  3. pass@1 {base['pass@1']:.1f}, random answer {base['random answer']:.1f}, majority {base['majority']:.1f}, pass@K {base['pass@K']:.0f}")
        for r in RULES:
            d = tot[r] - tot["production"]
            print(f"     {r:30s} {tot[r]:7.1f}" + (f"  ({d:+.1f})" if r != "production" else ""))
        print(f"  4. overturns (pick differs from the largest answer): {over['pools']:.1f} pools; judge right "
              f"{over['judge right']:.1f}, the largest answer right {over['majority right']:.1f}")
        # the judge's own confidence in the side it chose (from p_first), on right-vs-wrong calls with a verdict
        cr, cw = [], []
        for line in open(calls):
            try:
                c = json.loads(line)
            except ValueError:
                continue
            if c.get("retry") or c.get("key") not in ev or c.get("verdict") not in ("A", "B") or c.get("p_first") is None:
                continue
            g = ev[c["key"]]["groups"]
            if ev[c["key"]]["stratum"] not in ("contested", "easy") or g[c["first"]][1] == g[c["second"]][1]:
                continue
            chose_first = c["verdict"] == "A"
            confd = c["p_first"] if chose_first else 1 - c["p_first"]
            right = (g[c["first"]][1] == 1) == chose_first
            (cr if right else cw).append(confd)
        auc = (sum(1.0 if a > b else 0.5 if a == b else 0.0 for a in cr for b in cw) / (len(cr) * len(cw))
               if cr and cw and len(cr) * len(cw) < 4e7 else float("nan"))
        hi = lambda xs: sum(x >= 0.99 for x in xs) / max(len(xs), 1)  # noqa: E731
        print(f"  5. right-vs-wrong calls with a verdict: {len(cr)} right, {len(cw)} wrong ({len(cr) / max(len(cr) + len(cw), 1):.1%} right); "
              f"confidence >= 0.99 on {hi(cr):.0%} of right and {hi(cw):.0%} of wrong calls; AUROC of confidence {auc:.2f}. "
              f"Fixing only the comparisons wrong in every sample adds {unanimous_wrong_loss:.1f} of the {base['pass@K'] - tot['production']:.1f} lost")
    # 6. persistence
    print("\n=== 6. persistence of the judge's loss across runs of the same questions")
    for a, b in (("BigQuery pass8 (8 runs)", "BigQuery bq17 (4 runs)"), ("SQLite q36e (4 runs)", "SQLite q36x (4 runs)")):
        la, lb = per_q[a], per_q[b]
        both = sorted(set(la) & set(lb))
        tot_a = sum(la.values())
        heavy_b = {q for q in both if lb[q] >= 0.5}
        share = sum(la[q] for q in heavy_b) / tot_a if tot_a else 0
        print(f"  {a} vs {b}: {len(la)} and {len(lb)} mixed questions, {len(both)} in both. Loss in A {tot_a:.1f}; "
              f"{share:.0%} of it is on the {len(heavy_b)} questions B also loses (loss >= 0.5); "
              f"of A's questions with loss >= 0.5 that are mixed in B too: "
              f"{sum(1 for q in both if la[q] >= 0.5 and lb[q] >= 0.5)} of {sum(1 for q in both if la[q] >= 0.5)} also lost in B")


if __name__ == "__main__":
    main()
