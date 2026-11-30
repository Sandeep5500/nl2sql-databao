#!/usr/bin/env python3
"""Nov 29 test of the results-first prompt (dc_rf) with the 35B at 8,192 tokens, against the production 35B (diff_cmp,
comparison version 2): (1) on Rohini's final BigQuery runs (bigquery_finalpass8; session j35rf against j35bqf8, judged
the same day) and (2) on SQLite q36fe8 (8 runs, and Julie's 4; the production calls of Nov 26-28 in their 8,192 view).
Plan and pass bar: judge_results.md §15 "Results first (dc_rf), judged again".

Scores the mixed questions that both arms have judged completely in at least one sample, each arm on its complete
samples for that question; once both arms are done this is the whole set. Totals add the questions every run gets
right. Also: the production 35B on the final runs against the Nov 24 runs (same 204 questions, other runs: generation
and judge together, paired by question).

usage: python3 score_rf.py [--no-fetch]
"""
import argparse
import glob
import json
import random
import subprocess
import sys
import zlib
from collections import defaultdict

from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import selection_eval as se  # noqa: E402
from subpool_scores import restrict  # noqa: E402
from score_v4 import D, R, NEW4, NEW8, local  # noqa: E402

T = "judge-tmp"
SRC = {  # (bench, arm) -> Babel calls file; the SQLite and Nov 24 production files were fetched and compressed earlier
    ("bqf", "base"): f"{T}/bq_finalpass8/35b/calls_diff_cmp.jsonl",
    ("bqf", "rf"): f"{T}/bq_finalpass8/35b_rf/calls_dc_rf.jsonl",
    ("sq", "base"): f"{T}/pass8f/35b/calls_diff_cmp.jsonl",
    ("sq", "rf"): f"{T}/pass8f/35b_rf/calls_dc_rf.jsonl",
    ("bq24", "base"): f"{T}/bq_pass8/35b/calls_diff_cmp.jsonl",
}
FETCH = []  # all done and compressed on Babel: ("bqf", "base") Nov 29 18:22 md5 bf3c07f3; ("bqf", "rf") 21:14 md5 9d8aacc4; ("sq", "rf") 23:57 md5 4b02e4a5
EVAL = {"bqf": R / "bq_finalpass8/bq_finalpass8_evalset.json", "sq": R / "pass8f/pass8f_evalset.json",
        "bq24": R / "bq_pass8/bq_pass8_evalset.json"}
NAME = {"bqf": "BigQuery, Rohini's final runs", "sq": "SQLite q36fe8", "bq24": "BigQuery, Nov 24 runs"}


def recs(src):
    """Latest non-retry record per call, 8,192 view (drops continuations to 32,768)."""
    rs = {}
    p = local(src)
    for line in (open(p) if p.exists() else []):
        try:
            c = json.loads(line)
        except ValueError:
            continue
        if c.get("retry") or (c.get("max_tokens") == 32768 and (c.get("continued_from") or 0) > 0):
            continue
        rs[(c["key"], c["first"], c["second"], c["sample"])] = c
    return rs


def boot(d):
    rng = random.Random(0)
    bs = sorted(sum(rng.choice(d) for _ in d) for _ in range(10000))
    return f"{sum(d):+6.2f} [{bs[250]:+.1f}, {bs[9750]:+.1f}] up/down {sum(x > .02 for x in d)}/{sum(x < -.02 for x in d)}"


def scorer(evp, arms, rule, tag):
    """Per question: score each arm on its complete samples; returns (questions scored, {arm: {key: score}}, info)."""
    mixed = [k for k, e in evp.items() if e["stratum"] in ("contested", "easy")]
    need = {}
    for k in mixed:
        alive = [i for i, g in enumerate(evp[k]["groups"]) if g[0] > 0]
        need[k] = {(a, b) for a in alive for b in alive if a != b}
    S, CS, n = {}, {}, {}
    for arm, rs in arms.items():
        done = defaultdict(set)
        for (k, a, b, s) in rs:
            done[(k, s)].add((a, b))
        CS[arm] = defaultdict(list)
        for (k, s), ps in done.items():
            if k in need and need[k] <= ps:
                CS[arm][k].append(s)
    Q = sorted(k for k in mixed if all(CS[a].get(k) for a in arms))
    for arm, rs in arms.items():
        p = D / "judges" / f"rf_{tag}_{arm}.jsonl"
        with open(p, "w") as f:
            for (k, a, b, s), c in rs.items():
                if k in Q and s in CS[arm][k]:
                    f.write(json.dumps(c) + "\n")
        S[arm] = se.load_samples([str(p)])[0]
        n[arm] = sum(len(CS[arm][k]) for k in Q) / max(1, len(Q))
    sc = {arm: {k: se.pool_scores([tuple(x) for x in evp[k]["groups"]],
                                  {p: list(v) for p, v in S[arm].get(k, {}).items()},
                                  seed=zlib.crc32(k.encode()), contains=evp[k].get("contains", ()), **rule)[0]
                for k in Q} for arm in arms}
    allc = sum(e["stratum"] == "all_correct" for e in evp.values())
    reach = sum(any(g[0] > 0 and g[1] for g in e["groups"]) for e in evp.values())
    return Q, sc, {"mixed": len(mixed), "all_correct": allc, "reach": reach, "nsamp": n}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--no-fetch", action="store_true")
    args = ap.parse_args()
    if not args.no_fetch:
        for key in FETCH:
            subprocess.run(["scp", "-q", f"babel:{SRC[key]}", str(local(SRC[key]))], stderr=subprocess.DEVNULL)
    (D / "judges").mkdir(exist_ok=True)
    ref = {}
    for f in glob.glob(str(R / "pass8f/pools/sp_q36fe8_n12_s*.jsonl")):
        for line in open(f):
            it = json.loads(line)
            ref[se.pool_key(f, it["instance_id"])] = it
    full = {}
    for bench in ("bqf", "sq"):
        ev = json.load(open(EVAL[bench]))
        sets = [("all 8 runs", ev["pools"], NEW8)]
        if bench == "sq":
            sets.append(("Julie's 4 runs", restrict(ev, {k: ref[k]["lanes"] for k in ev["pools"]}, {4, 5, 6, 7})["pools"], NEW4))
        arms = {a: recs(SRC[(bench, a)]) for a in ("base", "rf")}
        print(f"\n######## {NAME[bench]}: calls so far base {len(arms['base'])}, dc_rf {len(arms['rf'])}")
        for label, evp, rule in sets:
            Q, sc, info = scorer(evp, arms, rule, f"{bench}_{label[:3]}")
            if not Q:
                print(f"  {label}: no mixed question judged completely by both arms yet")
                continue
            whole = len(Q) == info["mixed"]
            line = (f"  {label}: {len(Q)} of {info['mixed']} mixed questions"
                    + (f" (whole set; + {info['all_correct']} all correct; reachable {info['reach']})" if whole else "")
                    + f"; samples per question base {info['nsamp']['base']:.1f}, dc_rf {info['nsamp']['rf']:.1f}")
            print(line)
            add = info["all_correct"] if whole else 0
            for a in ("base", "rf"):
                print(f"    {'production' if a == 'base' else 'dc_rf':10s} {sum(sc[a].values()) + add:7.2f}")
            print(f"    dc_rf minus production: {boot([sc['rf'][k] - sc['base'][k] for k in Q])}")
            if label == "all 8 runs" and whole:
                full[bench] = (evp, sc)
    # end to end: final runs + production 35B against Nov 24 runs + production 35B, paired by question
    if "bqf" in full:
        ev24 = json.load(open(EVAL["bq24"]))["pools"]
        Q24, sc24, info24 = scorer(ev24, {"base": recs(SRC[("bq24", "base")])}, NEW8, "bq24")
        evf, scf = full["bqf"]

        def tot(evp, sc, k):
            e = evp[k]
            return sc.get(k, float(e["stratum"] == "all_correct"))
        by24 = {e["iid"]: tot(ev24, sc24["base"], k) for k, e in ev24.items()}
        byf = {e["iid"]: tot(evf, scf["base"], k) for k, e in evf.items()}
        ids = sorted(set(by24) & set(byf))
        print(f"\n######## end to end, production 35B: final runs {sum(byf[i] for i in ids):.2f} vs Nov 24 runs "
              f"{sum(by24[i] for i in ids):.2f} of {len(ids)}: {boot([byf[i] - by24[i] for i in ids])}")


if __name__ == "__main__":
    main()
