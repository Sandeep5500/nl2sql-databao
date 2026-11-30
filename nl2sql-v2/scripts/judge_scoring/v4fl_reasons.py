#!/usr/bin/env python3
"""Where the rules arm (v4fl) loses against v4 and the baseline, per call, on pairs where exactly one side is right
(mixed questions only). Two splits:
  1. by the judge's short reason: does it talk about output form (format, percentages, scaling, one column ...) or
     about one query being simpler / longer; share of calls, and the wrong-verdict rate among those calls;
  2. by SQL length: is the right side's SQL more than 15% longer, more than 15% shorter, or similar
     (the length rule says a longer query is not evidence of a right result).
Reads results/v4test/judges/{bench}_{judge}_{arm}_{budget}.jsonl, written by score_v4.py.

usage: python3 v4fl_reasons.py [bench sq|bq] [judge 35B|27B] [budget 8k|32k]   (default: bq 35B 8k)
"""
import json
import re
import sys
from collections import defaultdict
from pathlib import Path

R = Path(__file__).resolve().parents[3] / "results"
bench, judge, budget = (sys.argv[1:4] + ["bq", "35B", "8k"][len(sys.argv[1:4]):])
EVAL = {"sq": R / "pass8f/pass8f_evalset.json", "bq": R / "bq_pass8/bq_pass8_evalset.json"}[bench]
FORM = re.compile(r"\bformat|percentage point|\bscal(e|es|ed|ing)\b|decimal|written as|YYYY|as text|string|rounded|"
                  r"rounding|one column|single column|full name", re.I)
SIMP = re.compile(r"simpl|concise|unnecessar|overcomplicat|over-complicat|needlessly|redundant|extra step|"
                  r"additional step|more complex|complexity|longer|shorter|fewer steps", re.I)
ev = json.load(open(EVAL))["pools"]


def calls(arm):
    """(call, right verdict, right-side SQL length, wrong-side SQL length) for pairs with exactly one right side."""
    p = R / "v4test/judges" / f"{bench}_{judge}_{arm}_{budget}.jsonl"
    if not p.exists():
        return None
    out = []
    for line in open(p):
        c = json.loads(line)
        e = ev.get(c["key"])
        if not e or e["stratum"] not in ("contested", "easy"):
            continue
        g, s, a, b = e["groups"], e["sig"], c["first"], c["second"]
        if g[a][1] == g[b][1]:
            continue
        ra, rb = (a, b) if g[a][1] else (b, a)
        out.append((c, "A" if g[a][1] else "B", len(s[ra][0]), len(s[rb][0])))
    return out


arms = {a: x for a in ("base", "v4", "v4fl") if (x := calls(a)) is not None}
print(f"{bench} {judge} {budget}: calls on pairs with one right side, per arm")
for arm, xs in arms.items():
    n = defaultdict(int)
    for c, right, _, _ in xs:
        r, ok = str(c.get("reason") or ""), c["verdict"] == right
        f, s = bool(FORM.search(r)), bool(SIMP.search(r))
        n["right"] += ok
        n["form"] += f
        n["form_wrong"] += f and not ok
        n["simp"] += s
        n["simp_wrong"] += s and not ok
    N = len(xs)
    print(f"  {arm:5s} calls {N}, right {n['right'] / N:.3f} | reason talks about form {n['form'] / N:.3f} "
          f"(wrong among those {n['form_wrong'] / max(1, n['form']):.3f}) | about simpler/longer {n['simp'] / N:.3f} "
          f"(wrong among those {n['simp_wrong'] / max(1, n['simp']):.3f})")
print("share of right verdicts by SQL length of the right side vs the wrong side")
for cat in ("right longer", "similar length", "right shorter"):
    line = f"  {cat:15s}"
    acc = {}
    for arm, xs in arms.items():
        k = [c["verdict"] == right for c, right, lr, lw in xs
             if cat == ("right longer" if lr > 1.15 * lw else "right shorter" if lw > 1.15 * lr else "similar length")]
        acc[arm] = sum(k) / max(1, len(k))
        line += f" | {arm} {acc[arm]:.3f} ({len(k)})"
    if "v4" in acc and "v4fl" in acc:
        line += f" | v4fl - v4 {acc['v4fl'] - acc['v4']:+.3f}"
    print(line)
