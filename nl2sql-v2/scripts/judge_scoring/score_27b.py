#!/usr/bin/env python3
"""The 27B judge (Qwen3.8-27B, thinking, diff_cmp; jev_variants.slurm stage 2) against the 35B on SQLite q36fe8
(Nov 27): all 8 runs (q36e lanes 0-3 + Julie's q36f lanes 4-7) and Julie's 4 runs alone (the lanes 4-7 sub-pool,
exact from the 8-lane samples). Same pools and comparisons as the 35B run (8,192 tokens, 1% cut off). The 27B
first ran at 8,192 tokens (about 19% cut off, and the kept records leaned short: calls lost to preemptions were
drawn again, and lost calls are the long ones). Those records are set aside (*.bak_nov27_8k on Babel); the run was
started over on Nov 27 at 32,768 tokens, with calls lost to preemption continued from text saved every 30 s
(rejudge_pools.py --extend-truncated --checkpoint 30), so every call is one draw at 32,768 tokens. A continued
call's record comes after the record it continues; the latest record per call is kept.

Fetches the two jobs' calls (2 samples each; job b's samples renumbered 2-3), keeps samples complete over all
ordered pairs, and scores exp1 per question for each judge under:
  new  the Nov 26 production rule: 8 runs @U@H2 (ask once, head start x2), 4 runs @U@V2@H2
  old  the Nov 19-26 rule @U@V2 (ask twice, head start x1)
Prints totals, 27B minus 35B paired by question (95% bootstrap), and the per-question movers.

usage: python3 score_27b.py [--no-fetch]
"""
import argparse
import glob
import json
import random
import subprocess
import sys
import zlib
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import selection_eval as se  # noqa: E402
from subpool_scores import restrict  # noqa: E402

D = Path(__file__).resolve().parents[3] / "results/pass8f"
RULES = {"new": ({"rules": ("U",), "votes": 1, "head": 2.0}, {"rules": ("U",), "votes": 2, "head": 2.0}),
         "old": ({"rules": ("U",), "votes": 2}, {"rules": ("U",), "votes": 2})}   # (8 runs, 4 runs)


def fetch():
    (D / "fetched").mkdir(exist_ok=True)
    rows = []
    for part, shift in (("a", 0), ("b", 2)):
        dst = D / "fetched" / f"27b_{part}.jsonl"
        subprocess.run(["scp", "-q", f"babel:judge-tmp/pass8f/27b_{part}/calls_diff_cmp.starts.jsonl",
                        str(D / "fetched" / f"27b_{part}.starts.jsonl")])
        r = subprocess.run(["scp", "-q", f"babel:judge-tmp/pass8f/27b_{part}/calls_diff_cmp.jsonl", str(dst)])
        if r.returncode or not dst.exists():
            print(f"27b_{part}: no calls yet")
            continue
        for line in open(dst):
            try:
                c = json.loads(line)
            except ValueError:
                continue
            c["sample"] = c["sample"] + shift
            rows.append(c)
    return rows


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--no-fetch", action="store_true")
    args = ap.parse_args()
    ev = json.load(open(D / "pass8f_evalset.json"))
    EV = ev["pools"]
    pairs_total = sum(len([g for g in e["groups"] if g[0] > 0]) * (len([g for g in e["groups"] if g[0] > 0]) - 1)
                      for e in EV.values() if e["stratum"] in ("contested", "easy"))
    if args.no_fetch:
        rows = [json.loads(l) for l in open(D / "fetched" / "27b_merged.jsonl")]
    else:
        rows = fetch()
        with open(D / "fetched" / "27b_merged.jsonl", "w") as f:
            for c in rows:
                f.write(json.dumps(c) + "\n")
    rs = {}
    for c in rows:
        if not c.get("retry"):
            rs[(c["key"], c["first"], c["second"], c["sample"])] = c
    per = Counter(c["sample"] for c in rs.values())
    keep = sorted(s for s, n in per.items() if n == pairs_total)
    kept = [c for c in rs.values() if c["sample"] in keep]
    nov = sum(1 for c in kept if c.get("p_first") is None and c.get("verdict") not in ("A", "B"))
    trunc = sum(1 for c in kept if c.get("truncated"))
    print(f"27B: ordered pairs {pairs_total}; calls per sample {dict(sorted(per.items()))} -> complete {keep}; "
          f"no verdict {nov}/{len(kept)} ({nov / max(len(kept), 1):.1%}), truncated {trunc}")
    budgets = Counter(c.get("max_tokens") or 8192 for c in kept)
    cont = sum((c.get("continued_from") or 0) > 0 for c in kept)
    fresh = Counter()  # starts that began a new draw (continue 0), per call
    for part, shift in (("a", 0), ("b", 2)):
        f = D / "fetched" / f"27b_{part}.starts.jsonl"
        for line in (open(f) if f.exists() else []):
            try:
                x = json.loads(line)
            except ValueError:
                continue
            if not x.get("continue"):
                fresh[(x["key"], x["first"], x["second"], x["sample"] + shift)] += 1
    again = sum(1 for c in kept if fresh[(c["key"], c["first"], c["second"], c["sample"])] > 1)
    print(f"     budgets {dict(budgets)}; continued from earlier text {cont}; drawn again after a loss {again} "
          f"(before Nov 27 a lost call was always drawn again; since then only one lost before its first checkpoint)")
    if not keep:
        return
    (D / "judges").mkdir(exist_ok=True)
    with open(D / "judges" / "27B_dc.jsonl", "w") as f:
        for c in kept:
            f.write(json.dumps(c) + "\n")
    S = {"35B": se.load_samples([str(D / "judges" / "35B_dc.jsonl")])[0],
         "27B": se.load_samples([str(D / "judges" / "27B_dc.jsonl")])[0]}
    ref = {}
    for f in glob.glob(str(D / "pools" / "sp_q36fe8_n12_s*.jsonl")):
        for line in open(f):
            it = json.loads(line)
            ref[se.pool_key(f, it["instance_id"])] = it
    ev4 = restrict(ev, {k: ref[k]["lanes"] for k in EV}, {4, 5, 6, 7})["pools"]

    def score(e, k, samples, rule):
        if e["stratum"] not in ("contested", "easy"):
            return float(e["stratum"] == "all_correct")
        g = [tuple(x) for x in e["groups"]]
        return se.pool_scores(g, {p: list(v) for p, v in samples.get(k, {}).items()}, seed=zlib.crc32(k.encode()),
                              contains=e.get("contains", ()), **rule)[0]

    keys = sorted(EV)
    print(f"\n{'correct of 135':34s} {'pass@1':>7s} {'majority':>8s} {'35B':>7s} {'27B':>7s} {'27B - 35B [95%]':>22s} "
          f"{'up/down':>8s} {'pass@K':>7s}")
    for label, evx, idx in (("all 8 runs (q36f + q36e)", EV, 0), ("Julie's q36f, 4 runs (lanes 4-7)", ev4, 1)):
        nl = 8 if idx == 0 else 4
        p1 = sum(sum(g[0] * g[1] for g in evx[k]["groups"]) / nl for k in keys)
        maj = 0.0
        for k in keys:
            alive = [g for g in evx[k]["groups"] if g[0] > 0]
            if alive:
                top = max(g[0] for g in alive)
                b = [g for g in alive if g[0] == top]
                maj += sum(g[1] for g in b) / len(b)
        pk = sum(any(g[0] > 0 and g[1] for g in evx[k]["groups"]) for k in keys)
        for rname, rule in RULES.items():
            r = rule[idx]
            s35 = {k: score(evx[k], k, S["35B"], r) for k in keys}
            s27 = {k: score(evx[k], k, S["27B"], r) for k in keys}
            d = [s27[k] - s35[k] for k in keys]
            rng = random.Random(0)
            bs = sorted(sum(rng.choice(d) for _ in d) for _ in range(10000))
            print(f"{label + ', ' + rname + ' rule':34s} {p1:7.2f} {maj:8.1f} {sum(s35.values()):7.2f} "
                  f"{sum(s27.values()):7.2f} {sum(d):+8.2f} [{bs[250]:+.1f}, {bs[9750]:+.1f}] "
                  f"{sum(x > 0.02 for x in d):4d}/{sum(x < -0.02 for x in d):<3d} {pk:7d}")
            if rname == "new":
                mv = sorted(((s27[k] - s35[k], evx[k]["iid"], s35[k], s27[k]) for k in keys
                             if abs(s27[k] - s35[k]) > 0.1), reverse=True)
                print("    movers (27B - 35B, 35B, 27B): " + ", ".join(f"{i} {x:+.2f} ({a:.2f}->{b:.2f})"
                                                                     for x, i, a, b in mv))
    # the 27B on the pairs the 35B leans wrong on (the readers' 87), new rule
    rd = [p for p in json.load(open(D.parent / "pass8_anatomy" / "sqlite_fe8" / "pairs.json")) if p["q"] <= 0.5]
    reads = {}
    byq = {}
    for p in rd:
        byq.setdefault(p["iid"], []).append(p)
    for f in glob.glob(str(D.parent / "pass8_anatomy" / "sqlite_fe8" / "readings" / "*.json")):
        for r in json.load(open(f)):
            p = byq[r["iid"]][int(r["pair"]) - 1]
            reads[(p["key"], p["right"], p["wrong"])] = r["cause"]

    def q_of(samples, k, r, w):
        ps = samples.get(k, {})
        vals = list(ps.get((r, w), [])) + [None if v is None else 1 - v for v in ps.get((w, r), [])]
        ok = [v for v in vals if v is not None]
        return sum(ok) / len(ok) if ok else 0.5
    by = {}
    for (k, r, w), cause in reads.items():
        by.setdefault(cause, []).append((q_of(S["35B"], k, r, w), q_of(S["27B"], k, r, w)))
    print("\nthe 87 pairs the 35B leans wrong on (readers' causes): mean P(right), 35B -> 27B; pairs the 27B gets "
          "right more often than not")
    for cause, v in sorted(by.items(), key=lambda x: -len(x[1])):
        print(f"  {cause:24s} {len(v):3d} pairs  {sum(a for a, _ in v) / len(v):.2f} -> {sum(b for _, b in v) / len(v):.2f}  "
              f"{sum(b > 0.5 for _, b in v)}")


if __name__ == "__main__":
    main()
