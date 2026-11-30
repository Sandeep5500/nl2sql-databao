#!/usr/bin/env python3
"""The Nov 26 bug fixes applied to the pools the judge already saw, without re-running any SQL (§15 plan, step 1).
Rebuilding SQLite pools re-runs every query, and 35 groups of q36ex8 came back with different content (row picks
among ties, float digits), so a rebuild would test that noise too. Here only the fixes change:
  - SQLite groups whose first lane was a fallback and whose SQL is a submitted lane's get the rebuilt preview, label
    and containment (the fixed builder's output for that group);
  - comparisons: the old text without the "Within" lines the fixed tool no longer prints (one-row results, empty
    columns), and the rebuilt text for pairs with a fixed group;
  - BigQuery: no group changed (BigQuery pools are not re-run), the rebuilt comparisons are used as they are.
Writes, under --out: sqlite_pools/sp_q36ex8_n12_s*.jsonl (same file names, so the same pool keys and the old samples
apply), fix_evalset.json (SQLite q36ex8 + BigQuery pass@8), compare_cache.jsonl, changed_pairs.jsonl.
"""
import argparse
import glob
import json
import os
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import selection_eval as se  # noqa: E402

R = str(Path(__file__).resolve().parents[3] / "results")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=f"{R}/pass8_fix/hybrid")
    args = ap.parse_args()
    out = Path(args.out)
    (out / "sqlite_pools").mkdir(parents=True, exist_ok=True)

    ev_old = json.load(open(f"{R}/pass8/pass8_evalset.json"))
    new_by_iid = {}
    for f in glob.glob(f"{R}/pass8_fix/sqlite/pools/sp_q36ex8fix_n12_s*.jsonl"):
        for line in open(f):
            it = json.loads(line)
            new_by_iid[it["instance_id"]] = it
    cmp_old = {(r["key"], r["first"], r["second"]): r["text"] for r in map(json.loads, open(f"{R}/pass8/fetched/compare_cache.jsonl"))}
    cmp_new = {(r["key"].replace("q36ex8fix", "q36ex8"), r["first"], r["second"]): r["text"]
               for r in map(json.loads, open(f"{R}/pass8_fix/sqlite/compare_cache.jsonl"))}

    fixed_groups = {}   # key -> set of group indices changed by the builder fix
    log = Counter()
    for f in sorted(glob.glob(f"{R}/pass8/pools/sp_q36ex8_n12_s*.jsonl")):
        lines = []
        for line in open(f):
            it = json.loads(line)
            k = se.pool_key(f, it["instance_id"])
            nw = new_by_iid[it["instance_id"]]
            st = {l["lane"]: l["status"] for l in it["lanes"]}
            for a, g in enumerate(it["groups"]):
                if st[g["lanes"][0]] != "submitted" and any(st[x] == "submitted" for x in g["lanes"]):
                    ng = nw["groups"][a] if a < len(nw["groups"]) else None
                    if ng is None or ng["lanes"] != g["lanes"] or ng["sql"] != g["sql"]:
                        log["fixed group without a matching rebuilt group"] += 1
                        continue
                    g["preview"], g["correct"] = ng["preview"], ng["correct"]
                    fixed_groups.setdefault(k, set()).add(a)
                    log["fixed groups"] += 1
            if k in fixed_groups:
                fx = fixed_groups[k]
                keep = [c for c in it.get("contains", []) if not ({int(x) for x in c.split(">")} & fx)]
                add = [c for c in nw.get("contains", []) if {int(x) for x in c.split(">")} & fx]
                it["contains"] = sorted(set(keep + add))
                e = ev_old["pools"][k]
                e["groups"] = [[x[0], int(bool(it["groups"][a]["correct"])), x[2]] for a, x in enumerate(e["groups"])]
                e["sig"] = json.loads(json.dumps(se.signature(it)))
                e["contains"] = it["contains"]
                nc = sum(x[0] for x in e["groups"] if x[1])
                tot = sum(x[0] for x in e["groups"])
                e["ncorr"] = nc
                e["stratum"] = ("no_correct" if nc == 0 else "all_correct" if nc == tot else
                                "contested" if nc <= 2 else "easy")
            lines.append(json.dumps(it))
        (out / "sqlite_pools" / os.path.basename(f)).write_text("\n".join(lines) + "\n")

    changed = []
    cache = []
    for k, e in ev_old["pools"].items():
        if e["stratum"] not in ("contested", "easy"):
            continue
        alive = [a for a, x in enumerate(e["groups"]) if x[0] > 0]
        for a in alive:
            for b in alive:
                if a == b:
                    continue
                old = cmp_old.get((k, a, b), "Comparison unavailable.")
                if fixed_groups.get(k, set()) & {a, b}:
                    text = cmp_new.get((k, a, b), "Comparison unavailable.")
                else:
                    new_within = {l for l in cmp_new.get((k, a, b), "").splitlines() if l.startswith("Within")}
                    text = "\n".join(l for l in old.splitlines() if not l.startswith("Within") or l in new_within)
                cache.append({"key": k, "first": a, "second": b, "text": text})
                if text != old or fixed_groups.get(k, set()) & {a, b}:
                    changed.append({"key": k, "first": a, "second": b})
    n_sql = len(changed)
    # BigQuery: rebuilt pools are the same groups; use the rebuilt comparisons and their changed pairs
    ev_bq = json.load(open(f"{R}/pass8_fix/bq/evalset.json"))
    ev_bq_old = json.load(open(f"{R}/bq_pass8/bq_pass8_evalset.json"))
    assert {k: (e["groups"], e["sig"]) for k, e in ev_bq["pools"].items()} == \
           {k: (e["groups"], e["sig"]) for k, e in ev_bq_old["pools"].items()}, "BigQuery groups changed"
    cache += list(map(json.loads, open(f"{R}/pass8_fix/bq/compare_cache.jsonl")))
    changed += list(map(json.loads, open(f"{R}/pass8_fix/changed_pairs_bq.jsonl")))
    merged = {"pools": {**ev_old["pools"], **ev_bq["pools"]}}
    for key in ev_old:
        if key != "pools":
            merged[key] = ev_old[key]
    (out / "fix_evalset.json").write_text(json.dumps(merged))
    with open(out / "compare_cache.jsonl", "w") as f:
        for r in cache:
            f.write(json.dumps(r) + "\n")
    with open(out / "changed_pairs.jsonl", "w") as f:
        for r in changed:
            f.write(json.dumps(r) + "\n")
    print(dict(log), "fixed pools:", {k: sorted(v) for k, v in fixed_groups.items()})
    print(f"changed ordered pairs: SQLite {n_sql}, BigQuery {len(changed) - n_sql}; total {len(changed)} "
          f"({4 * len(changed)} calls at 4 samples)")


if __name__ == "__main__":
    main()
