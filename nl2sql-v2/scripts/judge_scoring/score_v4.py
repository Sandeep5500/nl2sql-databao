#!/usr/bin/env python3
"""Nov 28 test of the version 4 result comparison (arm v4) and of v4 plus the form and length rules (arm v4fl,
prompt dc_fl), against each judge's baseline (diff_cmp with the version 2 comparison), on SQLite q36fe8 (8 runs:
Sandeep's q36e lanes 0-3 + Julie's q36f lanes 4-7; also Julie's 4 alone) and BigQuery pass@8 (8 runs).

Judges: the 35B (8,192 tokens; the calls cut off there were later continued to 32,768 from their saved text, in the
baseline and both arms, so both budgets are scored: "8k" drops those continuation records) and the 27B (32,768
tokens, preempted calls continued, as in score_27b.py; its BigQuery baseline is a new run, b27v2).

Per (bench, judge, budget): totals for base / v4 / v4fl, each arm minus base paired by question (95% bootstrap),
questions up/down, and the movers. Arms whose samples are not all complete are scored on their complete samples
(and say so). Rules: 8 runs @U@H2 (production since Nov 26) and @U@V2 (before); Julie's 4 @U@V2@H2.

usage: python3 score_v4.py [--no-fetch] [--movers]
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

R = Path(__file__).resolve().parents[3] / "results"
D = R / "v4test"
NEW8 = {"rules": ("U",), "votes": 1, "head": 2.0}
OLD = {"rules": ("U",), "votes": 2}
NEW4 = {"rules": ("U",), "votes": 2, "head": 2.0}
# (bench, judge, arm) -> [(Babel calls file, sample shift)]
T = "judge-tmp"
ARMS = {
    ("sq", "35B", "base"): [(f"{T}/pass8f/35b/calls_diff_cmp.jsonl", 0)],
    ("sq", "35B", "v4"): [(f"{T}/pass8f/35b_v4/calls_diff_cmp.jsonl", 0)],
    ("sq", "35B", "v4fl"): [(f"{T}/pass8f/35b_v4fl/calls_dc_fl.jsonl", 0)],
    ("sq", "27B", "base"): [(f"{T}/pass8f/27b_a/calls_diff_cmp.jsonl", 0), (f"{T}/pass8f/27b_b/calls_diff_cmp.jsonl", 2)],
    ("sq", "27B", "v4"): [(f"{T}/pass8f/27b_v4_a/calls_diff_cmp.jsonl", 0), (f"{T}/pass8f/27b_v4_b/calls_diff_cmp.jsonl", 2)],
    ("sq", "27B", "v4fl"): [(f"{T}/pass8f/27b_v4fl_a/calls_dc_fl.jsonl", 0), (f"{T}/pass8f/27b_v4fl_b/calls_dc_fl.jsonl", 2)],
    ("bq", "35B", "base"): [(f"{T}/bq_pass8/35b/calls_diff_cmp.jsonl", 0)],
    ("bq", "35B", "v4"): [(f"{T}/bq_pass8/35b_v4/calls_diff_cmp.jsonl", 0)],
    ("bq", "35B", "v4fl"): [(f"{T}/bq_pass8/35b_v4fl/calls_dc_fl.jsonl", 0)],
    ("bq", "27B", "base"): [(f"{T}/bq_pass8/27b_v2_a/calls_diff_cmp.jsonl", 0), (f"{T}/bq_pass8/27b_v2_b/calls_diff_cmp.jsonl", 2)],
    ("bq", "27B", "v4"): [(f"{T}/bq_pass8/27b_v4_a/calls_diff_cmp.jsonl", 0), (f"{T}/bq_pass8/27b_v4_b/calls_diff_cmp.jsonl", 2)],
    ("bq", "27B", "v4fl"): [(f"{T}/bq_pass8/27b_v4fl_a/calls_dc_fl.jsonl", 0), (f"{T}/bq_pass8/27b_v4fl_b/calls_dc_fl.jsonl", 2)],
}
EVAL = {"sq": R / "pass8f/pass8f_evalset.json", "bq": R / "bq_pass8/bq_pass8_evalset.json"}
# Finished arms, compressed on Babel (zstd) on Nov 28 23:05 after md5 matched these local copies: never re-fetched.
FINAL = {f"{T}/pass8f/27b_a/calls_diff_cmp.jsonl", f"{T}/pass8f/27b_b/calls_diff_cmp.jsonl",
         f"{T}/pass8f/35b/calls_diff_cmp.jsonl", f"{T}/pass8f/35b_v4/calls_diff_cmp.jsonl",
         f"{T}/bq_pass8/35b/calls_diff_cmp.jsonl", f"{T}/bq_pass8/35b_v4/calls_diff_cmp.jsonl",
         f"{T}/pass8f/35b_v4fl/calls_dc_fl.jsonl",  # + 23:20 (35B SQLite rules arm, md5 checked)
         f"{T}/pass8f/27b_v4fl_a/calls_dc_fl.jsonl",  # + Nov 29 00:21 (27B SQLite rules arm, half a, md5 checked)
         f"{T}/bq_pass8/35b_v4fl/calls_dc_fl.jsonl",  # + Nov 29 01:06 (35B BigQuery rules arm, md5 checked)
         f"{T}/pass8f/27b_v4_a/calls_diff_cmp.jsonl",  # + Nov 29 01:50 (27B SQLite v4, half a, md5 checked)
         f"{T}/pass8f/27b_v4_b/calls_diff_cmp.jsonl", f"{T}/pass8f/27b_v4fl_b/calls_dc_fl.jsonl",  # + 02:35 (md5 checked)
         f"{T}/bq_pass8/27b_v4fl_a/calls_dc_fl.jsonl",  # + 15:08 (27B BigQuery rules arm, half a, md5 checked)
         f"{T}/bq_pass8/27b_v4_a/calls_diff_cmp.jsonl",  # + 15:38 (27B BigQuery v4, half a, md5 checked)
         f"{T}/bq_pass8/27b_v4fl_b/calls_dc_fl.jsonl",  # + 16:05 (27B BigQuery rules arm, half b, md5 checked)
         f"{T}/bq_pass8/27b_v4_b/calls_diff_cmp.jsonl",  # + 17:23 (27B BigQuery v4, half b, md5 checked)
         f"{T}/bq_pass8/27b_v2_a/calls_diff_cmp.jsonl",  # + 17:44 (27B BigQuery baseline, half a, md5 checked)
         f"{T}/bq_pass8/27b_v2_b/calls_diff_cmp.jsonl"}  # + 17:55 (27B BigQuery baseline, half b, md5 checked)


def local(src):
    return D / "fetched" / src.replace("judge-tmp/", "").replace("/", "__")


def fetch():
    (D / "fetched").mkdir(parents=True, exist_ok=True)
    srcs = sorted({s for v in ARMS.values() for s, _ in v} - FINAL)
    # one scp per file; missing files (arms not started) are skipped
    for s in srcs:
        subprocess.run(["scp", "-q", f"babel:{s}", str(local(s))], stderr=subprocess.DEVNULL)


def records(arm, budget):
    """Latest non-retry record per call; budget '8k' drops the 35B's continuations to 32,768."""
    rs = {}
    for src, shift in ARMS[arm]:
        p = local(src)
        for line in (open(p) if p.exists() else []):
            try:
                c = json.loads(line)
            except ValueError:
                continue
            if c.get("retry"):
                continue
            if budget == "8k" and c.get("max_tokens") == 32768 and (c.get("continued_from") or 0) > 0:
                continue
            c["sample"] = c["sample"] + shift
            rs[(c["key"], c["first"], c["second"], c["sample"])] = c
    return rs


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--no-fetch", action="store_true")
    ap.add_argument("--movers", action="store_true")
    args = ap.parse_args()
    if not args.no_fetch:
        fetch()
    ref = {}
    for f in glob.glob(str(R / "pass8f/pools/sp_q36fe8_n12_s*.jsonl")):
        for line in open(f):
            it = json.loads(line)
            ref[se.pool_key(f, it["instance_id"])] = it
    (D / "judges").mkdir(exist_ok=True)
    for bench in ("sq", "bq"):
        ev = json.load(open(EVAL[bench]))
        EV = ev["pools"]
        mixed = [k for k, e in EV.items() if e["stratum"] in ("contested", "easy")]
        npairs = sum(len([g for g in EV[k]["groups"] if g[0] > 0]) * (len([g for g in EV[k]["groups"] if g[0] > 0]) - 1)
                     for k in mixed)
        sets = [("all 8 runs", EV, NEW8, OLD)]
        if bench == "sq":
            ev4 = restrict(ev, {k: ref[k]["lanes"] for k in EV}, {4, 5, 6, 7})["pools"]
            sets.append(("Julie's 4 runs", ev4, NEW4, None))
        keys = sorted(EV)
        print(f"\n######## {'SQLite q36fe8' if bench == 'sq' else 'BigQuery pass@8'}: {len(keys)} questions, "
              f"{len(mixed)} mixed, {npairs} ordered pairs per sample")
        for judge in ("35B", "27B"):
            for budget in (("8k", "32k") if judge == "35B" else ("32k",)):
                S, info = {}, {}
                for arm in ("base", "v4", "v4fl"):
                    rs = records((bench, judge, arm), budget)
                    per = Counter(c["sample"] for c in rs.values())
                    keep = sorted(s for s, n in per.items() if n == npairs)
                    kept = [c for c in rs.values() if c["sample"] in keep]
                    nov = sum(1 for c in kept if c.get("verdict") not in ("A", "B"))
                    info[arm] = (len(rs), keep, nov, len(kept))
                    if not keep:
                        continue
                    p = D / "judges" / f"{bench}_{judge}_{arm}_{budget}.jsonl"
                    with open(p, "w") as f:
                        for c in kept:
                            f.write(json.dumps(c) + "\n")
                    S[arm] = se.load_samples([str(p)])[0]
                print(f"\n=== {judge}, {budget}: " + "; ".join(
                    f"{a} {n} calls, complete samples {k or 'none'}, no verdict {nv}/{m}" for a, (n, k, nv, m) in info.items()))
                if "base" not in S:
                    continue

                def score(e, k, samples, rule):
                    if e["stratum"] not in ("contested", "easy"):
                        return float(e["stratum"] == "all_correct")
                    return se.pool_scores([tuple(x) for x in e["groups"]], {p: list(v) for p, v in samples.get(k, {}).items()},
                                          seed=zlib.crc32(k.encode()), contains=e.get("contains", ()), **rule)[0]
                for label, evx, rule, old in sets:
                    for rname, r in (("rule from Nov 26", rule), ("rule to Nov 26", old)):
                        if r is None:
                            continue
                        sc = {a: {k: score(evx[k], k, S[a], r) for k in keys} for a in S}
                        pk = sum(any(g[0] > 0 and g[1] for g in evx[k]["groups"]) for k in keys)
                        line = f"  {label + ', ' + rname:34s} base {sum(sc['base'].values()):7.2f}"
                        for a in ("v4", "v4fl"):
                            if a not in sc:
                                line += f" | {a} -"
                                continue
                            d = [sc[a][k] - sc["base"][k] for k in keys]
                            rng = random.Random(0)
                            bs = sorted(sum(rng.choice(d) for _ in d) for _ in range(10000))
                            line += (f" | {a} {sum(sc[a].values()):7.2f} {sum(d):+6.2f} [{bs[250]:+.1f}, {bs[9750]:+.1f}] "
                                     f"{sum(x > 0.02 for x in d)}/{sum(x < -0.02 for x in d)}")
                        print(line + f" | pass@K {pk}")
                        if args.movers and rname == "rule from Nov 26":
                            for a in ("v4", "v4fl"):
                                if a in sc:
                                    mv = sorted(((sc[a][k] - sc["base"][k], evx[k]["iid"]) for k in keys
                                                 if abs(sc[a][k] - sc["base"][k]) > 0.1), reverse=True)
                                    print(f"    movers {a}: " + ", ".join(f"{i} {x:+.2f}" for x, i in mv))


if __name__ == "__main__":
    main()
