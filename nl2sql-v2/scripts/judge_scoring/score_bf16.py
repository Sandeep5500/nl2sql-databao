"""bf16 judge test (Nov 19; documents/judge_results.md §14, written before any call): the 35B in bf16 against the fresh
AWQ samples of the production check, same five sets, 4 samples per ordered pair each.

Gate: production rule (@U@V2), both BigQuery sets' mixed pools (102): bf16 - AWQ >= +2.0 with the 97.5% paired question
bootstrap above 0; SQLite run sets' mixed pools (146) not below -1.5. One-call numbers and call health alongside.
usage (from repo root): python3 nl2sql-v2/scripts/judge_scoring/score_bf16.py
"""
import json
import sys
import zlib
from collections import defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from score_production_rule import SETS, H, health
from selection_eval import bootstrap, load_samples, pool_scores


def bf16_files(d):
    return sorted((H / "fetched" / "bf16" / d).glob("calls_diff_cmp.jsonl"))


def awq_files(d):
    return sorted((H / "fetched" / d).glob("calls_diff_cmp.jsonl"))


def main():
    rows = {}  # (set, pool) -> dict
    for name, (evp, keep, nq, _, fdir) in SETS.items():
        fa, fb = awq_files(fdir), bf16_files(fdir)
        if not fa or not fb:
            print(f"{name:10s} not fetched yet (AWQ {len(fa)}, bf16 {len(fb)} files)")
            continue
        ev = json.loads(Path(evp).read_text())["pools"]
        sa, sb = load_samples([str(p) for p in fa])[0], load_samples([str(p) for p in fb])[0]
        tot = defaultdict(float)
        missing = 0
        for k, e in ev.items():
            if not keep(e):
                continue
            g = [tuple(x) for x in e["groups"]]
            if e["stratum"] not in ("contested", "easy"):
                c = float(e["stratum"] == "all_correct")
                for arm in ("awq1", "awq", "bf1", "bf"):
                    tot[arm] += c
                continue
            if k not in sa or k not in sb:
                missing += 1
                continue
            seed, con = zlib.crc32(k.encode()), e.get("contains", ())
            v = {"awq1": pool_scores(g, sa[k], seed=seed)[0],
                 "awq": pool_scores(g, sa[k], seed=seed, rules=("U",), contains=con, votes=2)[0],
                 "bf1": pool_scores(g, sb[k], seed=seed)[0],
                 "bf": pool_scores(g, sb[k], seed=seed, rules=("U",), contains=con, votes=2)[0]}
            for arm, x in v.items():
                tot[arm] += x
            rows[(name, k)] = dict(iid=e["iid"], bq=name in ("bq17", "earlier BQ"), **v)
        print(f"{name:10s} of {nq}: AWQ one call {tot['awq1']:6.1f} | AWQ production {tot['awq']:6.1f} | "
              f"bf16 one call {tot['bf1']:6.1f} | bf16 production {tot['bf']:6.1f}"
              + (f"  ({missing} mixed pools without samples left out)" if missing else ""))

    def diff(bq, a, b, level):
        by_q = defaultdict(float)
        for r in rows.values():
            if r["bq"] == bq:
                by_q[r["iid"]] += r[a] - r[b]
        lo, hi = bootstrap(by_q, level=level)
        return sum(by_q.values()), lo, hi, len([r for r in rows.values() if r["bq"] == bq])

    print()
    d, lo, hi, n = diff(True, "bf", "awq", 0.975)
    print(f"gate, BigQuery mixed pools ({n}), production rule, bf16 - AWQ: {d:+.1f} [{lo:+.1f}, {hi:+.1f}] (97.5%) -> "
          + ("PASS" if d >= 2.0 and lo > 0 else "fail"))
    d2, lo2, hi2, n2 = diff(False, "bf", "awq", 0.95)
    print(f"guard, SQLite mixed pools ({n2}), production rule, bf16 - AWQ: {d2:+.1f} [{lo2:+.1f}, {hi2:+.1f}] (95%) -> "
          + ("ok" if d2 >= -1.5 else "fail"))
    for bq, lab in ((True, "BigQuery"), (False, "SQLite")):
        d, lo, hi, n = diff(bq, "bf1", "awq1", 0.95)
        print(f"one call per pair, {lab} mixed pools ({n}), bf16 - AWQ: {d:+.1f} [{lo:+.1f}, {hi:+.1f}] (95%)")
    print("\ncall health (AWQ, then bf16):")
    for d in sorted({v[4] for v in SETS.values()}):
        for line in health(d) + health(f"bf16/{d}"):
            print("  " + line)


if __name__ == "__main__":
    main()
