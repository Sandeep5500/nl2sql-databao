"""Where two candidate results differ, as text for the judge (judge_prompts "diff_cmp"): shapes,
column pairs, a key match of rows, and the cells that differ. It says where the results differ,
never which is right. Numbers within 0.01 count as equal and NULL equals NULL, as in the
scorer (nl2sql.eval._vectors_match); the text is capped at 2,500 characters.

A side whose true row count (rows_a, rows_b) is larger than its frame is a preview of its first
rows (BigQuery, read from the agent's trace; the agent's tool shows a varying number of rows). A row
or value missing from a preview may be among its hidden rows, so only what the other, complete side
lacks is listed. capped is implied by the row counts and kept for callers.

version=3 (BigQuery ablation, Nov 18; the default 2 is the text the judges were evaluated with) adds:
row keys written differently on the two sides matched by their words ("Brazil" ~ "Federative Republic
of Brazil"); unpaired number columns that agree on the matched rows, also at x100 / x1000 scale or with
the sign flipped; enough digits to tell two differing numbers apart; a note instead of a row match when
one side looks like the other in long form; plural column-name words.

Nov 26 fix (every version): no "Within ... equals ..." lines for a one-row result or an all-empty column.

version=4 (Nov 28; version 2 plus fixes for the faults readers found in the 27B's SQLite errors,
judge_results.md §15) changes how version 2 reads, not what it compares:
- NULL and empty cells print as NULL, not 0 (they still equal 0, as in the scorer).
- Numbers equal only within 0.01 are said to be so, with an example, and a closing line says that
  numbers within 0.01 count as the same; differences at float precision are not mentioned.
- The row key is the unique column (or pair) that matches the most rows, text first, then whole
  numbers, then other numbers. If no key matches at least half of the smaller side's rows, the values
  are compared column by column with order ignored, and the text says so.
- Keys written differently are matched one to one: case, spacing and leading or trailing punctuation
  ('/detail' ~ '/detail/'), dates in another format ('01-08-2021' ~ '2021-08-01'), and text keys whose
  words hold the other's ('games_played' ~ 'games').
- Columns pair on values compared the same loose way, and a text column that holds another column's
  numbers inside text pairs with it ('Tier 1' ~ 1). Pairs made only from shared words in the column
  names are marked as such.
- "only in A (0): -" reads "none only in A".
"""

import math
import numbers
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from nl2sql.eval import _normalize, _vectors_match  # noqa: E402

CAP = 2500
LIST = 10


def _val(x):
    x = _normalize(x)
    return None if x is None or (isinstance(x, float) and math.isnan(x)) else x


def _real(x):
    return isinstance(x, numbers.Real) and not isinstance(x, bool)


def _same(a, b):
    a, b = _val(a), _val(b)
    if a is None or b is None:
        return a is None and b is None
    if isinstance(a, (int, float)) and isinstance(b, (int, float)) and not isinstance(a, bool):
        return math.isclose(float(a), float(b), abs_tol=1e-2)
    return a == b


def _show(x):
    x = _val(x)
    if x is None:
        return "NULL"
    s = f"{x:.6g}" if isinstance(x, float) else str(x)
    return s if len(s) <= 40 else s[:37] + "..."


def _show_pair(x, y):
    """Both values as _show prints them, with more digits when that prints two different numbers alike."""
    sx, sy = _show(x), _show(y)
    vx, vy = _val(x), _val(y)
    if sx == sy and _real(vx) and _real(vy) and vx != vy:
        for p in range(7, 16):
            sx, sy = f"{float(vx):.{p}g}", f"{float(vy):.{p}g}"
            if sx != sy:
                break
    return sx, sy


def _bucket(x):
    """Hashable stand-in for counting values: numbers rounded to 2 decimals; integers too large for a
    float to hold exactly (BigQuery IDs) are kept whole."""
    x = _val(x)
    if isinstance(x, numbers.Integral) and not isinstance(x, bool) and abs(x) >= 2 ** 53:
        return ("n", int(x))
    if isinstance(x, (int, float)) and not isinstance(x, bool):
        return ("n", round(float(x), 2))
    return ("s", x)


def _num(v):
    """A bucketed number as text: whole integers exactly, other numbers to 6 significant digits."""
    return str(v) if isinstance(v, int) else f"{v:.6g}"


def _multiset_diff(va, vb):
    """Values only in A and only in B (order ignored), numbers within 0.01 matched."""
    ca, cb = Counter(map(_bucket, va)), Counter(map(_bucket, vb))
    only_a = list((ca - cb).elements())
    only_b = list((cb - ca).elements())
    # second pass: numbers that rounded apart but are within the tolerance
    rest_b = list(only_b)
    keep_a = []
    for x in only_a:
        for i, y in enumerate(rest_b):
            if x[0] == y[0] == "n" and abs(x[1] - y[1]) <= 1e-2 + 1e-9:
                rest_b.pop(i)
                break
        else:
            keep_a.append(x)
    show = lambda b: "NULL" if b[1] is None else (_num(b[1]) if b[0] == "n" else _show(b[1]))
    return [show(x) for x in keep_a], [show(y) for y in rest_b]


def _fmt_list(items):
    items = list(items)
    s = ", ".join(items[:LIST])
    return s + (", …" if len(items) > LIST else "")


def _kind(col):
    """'n' for a numeric column, 's' otherwise (used to keep pairs type-compatible)."""
    vals = [_val(x) for x in col if _val(x) is not None]
    return "n" if vals and all(isinstance(v, (int, float)) and not isinstance(v, bool) for v in vals) else "s"


def _tokens(name, plural=False):
    toks = {t for t in re.split(r"[^a-z0-9]+", str(name).lower()) if len(t) >= 3}
    return {t[:-1] if plural and len(t) > 3 and t.endswith("s") else t for t in toks}


_STOP = {"of", "the", "and", "or", "a", "an"}


def _words(x):
    return frozenset(t for t in re.split(r"[^a-z0-9]+", str(x).casefold()) if t and t not in _STOP)


def _match_by_words(keys_a, keys_b):
    """{A key: B key} for single text keys whose word sets are equal or one holds the other, one to one."""
    wa = {k: _words(k[0][1]) for k in keys_a if k[0][0] == "s" and k[0][1] is not None}
    wb = {k: _words(k[0][1]) for k in keys_b if k[0][0] == "s" and k[0][1] is not None}
    fwd, back = defaultdict(list), defaultdict(list)
    for x, sx in wa.items():
        for y, sy in wb.items():
            if sx and sy and (sx <= sy or sy <= sx):
                fwd[x].append(y)
                back[y].append(x)
    return {x: ys[0] for x, ys in fwd.items() if len(ys) == 1 and len(back[ys[0]]) == 1}


_SCALES = [(1, False, ""), (-1, False, " with the sign flipped"), (100, False, " x 100"), (-100, False, " x -100"),
           (0.01, False, " / 100"), (-0.01, False, " / -100"), (1000, False, " x 1000"), (0.001, False, " / 1000"),
           (1, True, " in absolute value"), (100, True, " in absolute value x 100"), (0.01, True, " in absolute value / 100")]


def _scaled_agreement(xs, ys):
    """The first relation y = s * x (or s * |x|, |y| = s * |x|) within 0.01 on at least 80% of at least
    2 value pairs, as text, else None."""
    pts = [(float(x), float(y)) for x, y in zip(map(_val, xs), map(_val, ys)) if _real(x) and _real(y)]
    if len(pts) < 2:
        return None
    for s, absolute, label in _SCALES:
        f = (lambda x, y: abs(s * abs(x) - abs(y))) if absolute else (lambda x, y: abs(s * x - y))
        if sum(f(x, y) <= 1e-2 + 1e-9 * abs(y) for x, y in pts) >= 0.8 * len(pts):
            return label
    return None


def _empty(x):
    """NULL, NaN or blank before normalization (which turns NaN and 'nan' into 0)."""
    return x is None or (isinstance(x, float) and math.isnan(x)) or \
        (isinstance(x, str) and x.strip().lower() in ("", "nan", "none", "null"))


def _layout_note(a, b, rows_a, rows_b):
    """A note when one side has k times the other's rows, at most 4 columns and a text column with up to
    k values, and the other side has more than k columns: the long form of the same values."""
    for w, rw, l, rl, wn, ln in ((a, rows_a, b, rows_b, "A", "B"), (b, rows_b, a, rows_a, "B", "A")):
        if rw and rl % rw == 0 and 2 <= rl // rw <= 30 and l.shape[1] <= 4 and w.shape[1] > rl // rw:
            k = rl // rw
            for c in l.columns:
                n = l[c].nunique(dropna=True)
                if _kind(l[c]) == "s" and 2 <= n <= k and (n == k or l.shape[0] < rl):
                    return (f"{ln} has {k} times as many rows as {wn}, and its column {c} has {k if n == k else 'up to ' + str(k)} "
                            f"values: {ln} may give {wn}'s values in long form, one row per {c}. Rows are not matched one to one.")
    return None


def _pair_columns(a, b, version=2):
    """Pairs (i, j) by: the same name; the same values (order ignored); mostly shared values
    (Jaccard >= 0.5 of distinct values); a shared name token. Pairs of a numeric and a text
    column are never made by the last two. Nothing is paired by position alone."""
    pairs, used_a, used_b = [], set(), set()
    lower_b = {}
    for j, c in enumerate(b.columns):
        lower_b.setdefault(str(c).strip().lower(), j)
    for i, c in enumerate(a.columns):
        j = lower_b.get(str(c).strip().lower())
        if j is not None and j not in used_b:
            pairs.append((i, j)); used_a.add(i); used_b.add(j)
    if a.shape[0] == b.shape[0]:
        for i in range(a.shape[1]):
            if i in used_a:
                continue
            for j in range(b.shape[1]):
                if j not in used_b and _vectors_match(a.iloc[:, i].tolist(), b.iloc[:, j].tolist(), ignore_order=True):
                    pairs.append((i, j)); used_a.add(i); used_b.add(j)
                    break
    kinds_a = {i: _kind(a.iloc[:, i]) for i in range(a.shape[1]) if i not in used_a}
    kinds_b = {j: _kind(b.iloc[:, j]) for j in range(b.shape[1]) if j not in used_b}
    sets_a = {i: set(map(_bucket, a.iloc[:, i])) for i in kinds_a}
    sets_b = {j: set(map(_bucket, b.iloc[:, j])) for j in kinds_b}
    cand = []
    for i in kinds_a:
        for j in kinds_b:
            if kinds_a[i] != kinds_b[j]:
                continue
            inter = len(sets_a[i] & sets_b[j])
            jac = inter / max(1, len(sets_a[i] | sets_b[j]))
            tok = len(_tokens(a.columns[i], version >= 3) & _tokens(b.columns[j], version >= 3))
            close = 0.0  # single numeric rows: nearer values pair first
            if a.shape[0] == b.shape[0] == 1 and kinds_a[i] == "n":
                va, vb = _val(a.iat[0, i]), _val(b.iat[0, j])
                close = -abs(float(va) - float(vb)) if va is not None and vb is not None else float("-inf")
            if jac >= 0.5 or tok:
                cand.append((jac >= 0.5, tok, jac, close, -i, -j, i, j))
    for *_, i, j in sorted(cand, reverse=True):
        if i not in used_a and j not in used_b:
            pairs.append((i, j)); used_a.add(i); used_b.add(j)
    pairs.sort()
    return pairs, [i for i in range(a.shape[1]) if i not in used_a], [j for j in range(b.shape[1]) if j not in used_b]


def _unique(df, cols):
    keys = [tuple(_bucket(x) for x in row) for row in df.iloc[:, cols].itertuples(index=False)]
    return len(keys) == len(set(keys))


def _dup_columns(df, label, partial=False, version=2):
    """'Within' lines for columns equal in every row. None for a single row (one equal value says nothing about
    the columns), and none when either column is all empty: normalization turns NULL into 0, so an empty
    column 'equals' a column of zeros (Nov 26 fix, every version; version 3 checked only the first column)."""
    out = []
    if df.shape[0] <= 1:
        return out
    empty = [all(_empty(x) for x in df.iloc[:, i]) for i in range(df.shape[1])]
    for i in range(df.shape[1]):
        for j in range(i + 1, df.shape[1]):
            if empty[i] or empty[j]:
                continue
            if df.shape[0] and all(_same(x, y) for x, y in zip(df.iloc[:, i], df.iloc[:, j])):
                out.append(f"Within {label}: {df.columns[i]} equals {df.columns[j]} in all {df.shape[0]} rows"
                           + (" shown." if partial else "."))
    return out[:3]


# ---------------------------------------------------------------- version 4 (module docstring)

_DATE_FMTS = ["%Y-%m-%d", "%d-%m-%Y", "%m-%d-%Y", "%d/%m/%Y", "%m/%d/%Y", "%Y/%m/%d", "%d.%m.%Y", "%Y%m%d"]
_MONTH_FMTS = ["%Y-%m", "%m-%Y", "%Y/%m", "%m/%Y"]
_NUM_IN_TEXT = re.compile(r"[^\d-]*?(-?\d+(?:\.\d+)?)[^\d]*")


def _show4(x):
    return "NULL" if _empty(x) else _show(x)


def _noise(x, y):
    """Both numbers, different, but only at float precision."""
    if _empty(x) or _empty(y):
        return False
    vx, vy = _val(x), _val(y)
    return _real(vx) and _real(vy) and vx != vy and not _near(x, y) and _same(x, y)


def _spacing_only(x, y):
    """Two different texts that are equal once spaces are removed and case is ignored."""
    return isinstance(x, str) and isinstance(y, str) and x != y and \
        re.sub(r"\s+", "", x).casefold() == re.sub(r"\s+", "", y).casefold()


def _text_pair(x, y):
    """Two long texts cut around where they first differ, so the difference shows."""
    if not (isinstance(x, str) and isinstance(y, str)) or (len(x) <= 40 and len(y) <= 40):
        return None
    i = next((n for n, (c, d) in enumerate(zip(x, y)) if c != d), min(len(x), len(y)))
    cut = lambda s: ("..." if i > 12 else "") + s[max(0, i - 12):i + 24] + ("..." if len(s) > i + 24 else "")
    return cut(x), cut(y)


def _pair4(x, y):
    """Two values as version 4 prints them: NULL as NULL, enough digits to tell two numbers apart, long texts
    cut around their first difference."""
    if _empty(x) or _empty(y):
        return _show4(x), _show4(y)
    return _text_pair(x, y) or _show_pair(x, y)


def _kbucket(x):
    """Row-key bucket: NULL kept apart from 0 (a NULL key is not the key 0)."""
    return ("e", None) if _empty(x) else _bucket(x)


def _unique4(df, cols):
    keys = [tuple(_kbucket(x) for x in row) for row in df.iloc[:, cols].itertuples(index=False)]
    return len(keys) == len(set(keys))


def _near(x, y):
    """Both numbers, equal within 0.01 but not at float precision."""
    if _empty(x) or _empty(y):
        return False
    vx, vy = _val(x), _val(y)
    if not (_real(vx) and _real(vy)):
        return False
    d = abs(float(vx) - float(vy))
    return 1e-9 * max(1.0, abs(float(vx)), abs(float(vy))) < d <= 1e-2


def _near_sorted(va, vb):
    """(count, example) of value pairs equal only within 0.01, matching the two columns' numbers in sorted order."""
    na = sorted(x for x in va if not _empty(x) and _real(_val(x)))
    nb = sorted(y for y in vb if not _empty(y) and _real(_val(y)))
    if len(na) != len(nb):
        return 0, None
    near = [(x, y) for x, y in zip(na, nb) if _near(x, y)]
    return len(near), (near[0] if near else None)


def _int_like(col):
    vals = [_val(x) for x in col if not _empty(x)]
    return bool(vals) and all(_real(v) and float(v).is_integer() for v in vals)


def _kind_rank(col):
    """Key preference: text 0, whole numbers 1, other numbers 2."""
    return 0 if _kind(col) == "s" else (1 if _int_like(col) else 2)


def _iso(v, fmt, month=False):
    """The value read with fmt, as 'date:YYYY-MM-DD' (or 'month:YYYY-MM' with month=True), else None."""
    from datetime import datetime
    s = str(int(v)) if _real(v) and float(v).is_integer() else str(v).strip()
    try:
        d = datetime.strptime(s, fmt)
    except ValueError:
        return None
    return "month:" + d.strftime("%Y-%m") if month else "date:" + d.strftime("%Y-%m-%d")


def _date_formats(col):
    """Date formats that read every non-empty value of the column (none for an empty column)."""
    vals = [x for x in col if not _empty(x)]
    if not vals or not all(isinstance(v, str) or (_real(v) and float(v).is_integer() and 10 ** 7 <= abs(v) < 10 ** 8)
                           for v in vals):
        return []
    return [f for f in _DATE_FMTS if all(_iso(v, f) for v in vals)]


def _loose_text(v):
    return "text:" + re.sub(r"\s+", " ", str(v).casefold()).strip().strip("/\\.,;:-_ ")


def _normalizers(col):
    """Ways to write a column's values the same as the other side's: each date format that reads them all
    (to ISO; dates that are all the first of a month also as that month), each month format that reads them
    all, else loose text for a text column, else the value itself."""
    fmts = _date_formats(col)
    if fmts:
        out = [lambda v, f=f: None if _empty(v) else _iso(v, f) for f in fmts]
        vals = [x for x in col if not _empty(x)]
        out += [lambda v, f=f: None if _empty(v) else _iso(v, f, month=True) for f in fmts
                if all(_iso(x, f).endswith("-01") for x in vals)]
        return out
    vals = [x for x in col if not _empty(x)]
    mf = [f for f in _MONTH_FMTS if vals and all(isinstance(x, str) and _iso(x, f) for x in vals)]
    if mf:
        return [lambda v, f=f: None if _empty(v) else _iso(v, f, month=True) for f in mf]
    if _kind(col) == "s":
        return [lambda v: None if _empty(v) else _loose_text(v)]
    return [lambda v: None if _empty(v) else _bucket(v)]


def _loose_set(col):
    f = _normalizers(col)[0]
    return {f(x) for x in col} - {None}


def _num_in_text(v):
    """The one number written inside a text value ('Tier 1' -> 1.0), else None."""
    if _empty(v) or not isinstance(v, str):
        return None
    m = _NUM_IN_TEXT.fullmatch(v)
    return float(m.group(1)) if m and re.search(r"[^\d.\s-]", v) else None


def _pair_columns4(a, b):
    """As _pair_columns (version 2), with values compared loosely (dates, case, spacing, punctuation) for
    the shared-values pass, then text columns holding the other side's numbers inside text. Returns
    (pairs, only_a, only_b, how) where how[(i, j)] is "name words" or "numbers in text" for the pairs
    those two passes made."""
    pairs, used_a, used_b, how = [], set(), set(), {}
    lower_b = {}
    for j, c in enumerate(b.columns):
        lower_b.setdefault(str(c).strip().lower(), j)
    for i, c in enumerate(a.columns):
        j = lower_b.get(str(c).strip().lower())
        if j is not None and j not in used_b:
            pairs.append((i, j)); used_a.add(i); used_b.add(j)
    if a.shape[0] == b.shape[0]:
        for i in range(a.shape[1]):
            if i in used_a:
                continue
            for j in range(b.shape[1]):
                if j not in used_b and _vectors_match(a.iloc[:, i].tolist(), b.iloc[:, j].tolist(), ignore_order=True):
                    pairs.append((i, j)); used_a.add(i); used_b.add(j)
                    break
    kinds_a = {i: _kind(a.iloc[:, i]) for i in range(a.shape[1]) if i not in used_a}
    kinds_b = {j: _kind(b.iloc[:, j]) for j in range(b.shape[1]) if j not in used_b}
    sets_a = {i: _loose_set(a.iloc[:, i]) for i in kinds_a}
    sets_b = {j: _loose_set(b.iloc[:, j]) for j in kinds_b}
    cand = []
    for i in kinds_a:
        for j in kinds_b:
            if kinds_a[i] != kinds_b[j]:
                continue
            jac = len(sets_a[i] & sets_b[j]) / max(1, len(sets_a[i] | sets_b[j]))
            tok = len(_tokens(a.columns[i], True) & _tokens(b.columns[j], True))
            close = 0.0
            if a.shape[0] == b.shape[0] == 1 and kinds_a[i] == "n":
                va, vb = _val(a.iat[0, i]), _val(b.iat[0, j])
                close = -abs(float(va) - float(vb)) if va is not None and vb is not None else float("-inf")
            if jac >= 0.5 or tok:
                cand.append((jac >= 0.5, tok, jac, close, -i, -j, i, j))
    for jac_ok, *_, i, j in sorted(cand, reverse=True):
        if i not in used_a and j not in used_b:
            pairs.append((i, j)); used_a.add(i); used_b.add(j)
            if not jac_ok:
                how[(i, j)] = "name words"
    # a text column holding the other side's numbers inside text ('Tier 1' ~ 1)
    for (x, y, ux, uy, flip) in ((a, b, used_a, used_b, False), (b, a, used_b, used_a, True)):
        for i in range(x.shape[1]):
            if i in ux or _kind(x.iloc[:, i]) != "s":
                continue
            vals = [v for v in x.iloc[:, i] if not _empty(v)]
            nums = [_num_in_text(v) for v in vals]
            if not vals or any(n is None for n in nums):
                continue
            sn = {("n", round(n, 2)) for n in nums}
            for j in range(y.shape[1]):
                if j in uy or _kind(y.iloc[:, j]) != "n":
                    continue
                sy = set(map(_bucket, [v for v in y.iloc[:, j] if not _empty(v)]))
                if len(sn & sy) / max(1, len(sn | sy)) >= 0.5:
                    p = (j, i) if flip else (i, j)
                    pairs.append(p); ux.add(i); uy.add(j); how[p] = "numbers in text"
                    break
    pairs.sort()
    return pairs, [i for i in range(a.shape[1]) if i not in used_a], [j for j in range(b.shape[1]) if j not in used_b], how


def _same4(x, y, how=None):
    if how == "numbers in text":  # compare the number inside the text with the other side's number
        nx = _num_in_text(x) if isinstance(x, str) else (None if _empty(x) else _val(x))
        ny = _num_in_text(y) if isinstance(y, str) else (None if _empty(y) else _val(y))
        return nx is not None and ny is not None and math.isclose(float(nx), float(ny), abs_tol=1e-2)
    return _same(x, y)


def _key_rows(df, cols):
    """{key bucket tuple: row index} and {key bucket tuple: raw values}."""
    idx, raw = {}, {}
    for n, r in enumerate(df.iloc[:, cols].itertuples(index=False)):
        k = tuple(_kbucket(x) for x in r)
        idx.setdefault(k, n)
        raw.setdefault(k, tuple(r))
    return idx, raw


def _loose_key_match(a, b, key, ka, kb, raw_a, raw_b):
    """{A key: B key} for keys only one side has exactly but that match one to one once written the same
    way (_normalizers per key column; for a single text key also word sets, as version 3)."""
    from itertools import product
    ua = [k for k in ka if k not in kb]
    ub = [k for k in kb if k not in ka]
    if not ua or not ub:
        return {}
    na_opts = [_normalizers(a.iloc[:, p[0]]) for p in key]
    nb_opts = [_normalizers(b.iloc[:, p[1]]) for p in key]
    best = {}
    for fa in product(*na_opts):
        for fb in product(*nb_opts):
            ga, gb = defaultdict(list), defaultdict(list)
            for k in ua:
                n = tuple(f(v) for f, v in zip(fa, raw_a[k]))
                if None not in n:
                    ga[n].append(k)
            for k in ub:
                n = tuple(f(v) for f, v in zip(fb, raw_b[k]))
                if None not in n:
                    gb[n].append(k)
            m = {xs[0]: gb[n][0] for n, xs in ga.items() if len(xs) == 1 and len(gb.get(n, [])) == 1}
            if len(m) > len(best):
                best = m
    if len(key) == 1:
        rest_a = [k for k in ua if k not in best]
        rest_b = [k for k in ub if k not in set(best.values())]
        best.update(_match_by_words(rest_a, rest_b))
    return best


def _choose_key4(a, b, pairs):
    """(key, ka, kb, raw_a, raw_b, match, n_matched) for the unique key column (or pair) matching the most rows,
    exactly or written differently; text first, then whole numbers, then other numbers. None if no key is unique."""
    from itertools import combinations
    order = sorted(pairs, key=lambda p: (_kind_rank(a.iloc[:, p[0]]), p))
    cands = [[p] for p in order if _unique4(a, [p[0]]) and _unique4(b, [p[1]])]
    if not cands:
        cands = [list(c) for c in combinations(order, 2)
                 if _unique4(a, [p[0] for p in c]) and _unique4(b, [p[1] for p in c])]
    best = None
    for key in cands:
        ka, raw_a = _key_rows(a, [p[0] for p in key])
        kb, raw_b = _key_rows(b, [p[1] for p in key])
        match = _loose_key_match(a, b, key, ka, kb, raw_a, raw_b)
        n = sum(k in kb for k in ka) + len(match)
        if best is None or n > best[-1]:
            best = (key, ka, kb, raw_a, raw_b, match, n)
    return best


def _multiset_diff4(va, vb):
    """As _multiset_diff, with NULL shown as NULL (it still matches 0, as in the scorer)."""
    da, db = defaultdict(list), defaultdict(list)
    for x in va:
        da[_bucket(x)].append(_show4(x))
    for y in vb:
        db[_bucket(y)].append(_show4(y))
    ca, cb = Counter(map(_bucket, va)), Counter(map(_bucket, vb))
    only_a, only_b = list((ca - cb).elements()), list((cb - ca).elements())
    rest_b, keep_a = list(only_b), []
    for x in only_a:
        for i, y in enumerate(rest_b):
            if x[0] == y[0] == "n" and abs(x[1] - y[1]) <= 1e-2 + 1e-9:
                rest_b.pop(i)
                break
        else:
            keep_a.append(x)
    return [da[x].pop() for x in keep_a], [db[y].pop() for y in rest_b]


def _none_or_list(side, keys, show):
    return f"none only in {side}" if not keys else f"only in {side} ({len(keys)}): {_fmt_list(show(k) for k in keys)}"


def _compare_v4(a, b, rows_a, rows_b):
    part_a, part_b = rows_a > a.shape[0], rows_b > b.shape[0]
    lines = [f"Shapes: A {rows_a} rows x {a.shape[1]} cols; B {rows_b} rows x {b.shape[1]} cols."
             + (f" Only some rows were shown: A {a.shape[0]} of {rows_a}, B {b.shape[0]} of {rows_b}; "
                "rows not shown are not compared." if part_a or part_b else "")]
    pairs, only_a, only_b, how = _pair_columns4(a, b)
    label = {"name words": " (by name words only)", "numbers in text": " (numbers written inside text)"}
    if pairs:
        lines.append("Column pairs: " + "; ".join(f"A.{a.columns[i]} ~ B.{b.columns[j]}{label.get(how.get((i, j)), '')}"
                                                  for i, j in pairs) + ".")
    if only_a:
        lines.append("Only in A: " + ", ".join(map(str, a.columns[only_a])) + ".")
    if only_b:
        lines.append("Only in B: " + ", ".join(map(str, b.columns[only_b])) + ".")
    any_near, noise = False, []  # noise: an example of numbers that differ only at float precision
    if a.shape[0] == 0 or b.shape[0] == 0:
        lines.append(("A is empty. " if a.shape[0] == 0 else "") + ("B is empty." if b.shape[0] == 0 else ""))
    elif a.shape[0] == 1 and b.shape[0] == 1 and not (part_a or part_b):
        diff, same, near = [], [], []
        for i, j in pairs:
            x, y = a.iat[0, i], b.iat[0, j]
            if not _same4(x, y, how.get((i, j))):
                diff.append(f"{a.columns[i]}: {' | '.join(_pair4(x, y))}"
                            + (" (only spacing or case differs)" if _spacing_only(x, y) else ""))
            elif _near(x, y):
                near.append(f"{a.columns[i]} ({' | '.join(_pair4(x, y))})")
            else:
                same.append(str(a.columns[i]))
                if not noise and _noise(x, y):
                    noise = [(x, y)]
        any_near = bool(near)
        if pairs:
            parts = ["differs in " + "; ".join(diff)] if diff else ["no paired value differs"]
            if near:
                parts.append("equal only within 0.01 in " + "; ".join(near))
            if same and (diff or near):
                parts.append("same in " + ", ".join(same))
            lines.append("Single rows: " + "; ".join(parts) + ".")
        if only_a or only_b:
            lines.append("Unpaired values: " + "; ".join(
                [f"A.{a.columns[i]}={_show4(a.iat[0, i])}" for i in only_a] +
                [f"B.{b.columns[j]}={_show4(b.iat[0, j])}" for j in only_b]) + ".")
    elif not pairs:
        lines.append("No columns could be paired.")
    else:
        ck = _choose_key4(a, b, pairs)
        # keep a key that matches some rows; a number key matching under half the smaller side matched by chance
        enough = ck is not None and ck[-1] > 0 and (
            all(_kind(a.iloc[:, p[0]]) == "s" for p in ck[0])
            or ck[-1] >= math.ceil(0.5 * min(len(ck[1]), len(ck[2]))))
        if ck is not None and enough:
            key, ka, kb, raw_a, raw_b, match, _ = ck
            one = lambda v: "NULL" if v[1] is None else (_num(v[1]) if v[0] == "n" else _show(v[1]))
            show_key = lambda k: one(k[0]) if len(k) == 1 else "(" + ", ".join(one(v) for v in k) + ")"
            name = "+".join(str(a.columns[p[0]]) for p in key)
            kb_of = {k: k for k in ka if k in kb}
            kb_of.update(match)
            matched_b = set(match.values())
            only_a_keys = [k for k in ka if k not in kb_of]
            only_b_keys = [k for k in kb if k not in ka and k not in matched_b]
            if match:
                lines.append(f"Key {name}: {len(match)} matched although written differently on the two sides: "
                             + _fmt_list(f"{show_key(x)} ~ {show_key(y)}" for x, y in match.items()) + ".")
            both = list(kb_of)
            only = ([] if part_b else [_none_or_list("A", only_a_keys, show_key)]) + \
                   ([] if part_a else [_none_or_list("B", only_b_keys, show_key)])
            if not part_a and not part_b and not only_a_keys and not only_b_keys:
                lines.append(f"Key {name}: all {len(both)} in both.")
            else:
                lines.append(f"Key {name}: {len(both)} in both" + (" among the rows shown" if part_a or part_b else "")
                             + "".join("; " + s for s in only) + ".")
            if len(key) == 1 and (only_a_keys or only_b_keys):  # an extra key written like a shared one
                loose = lambda k: None if k[0][1] is None or k[0][0] != "s" else _loose_text(k[0][1])
                shared_loose = {loose(k): k for k in both if loose(k)}
                twins = [(side, k, shared_loose[loose(k)]) for side, ks in (("A", only_a_keys), ("B", only_b_keys))
                         for k in ks if loose(k) in shared_loose]
                if twins:
                    lines.append("Keys only on one side but written like a shared key: " + _fmt_list(
                        f"{side}'s {show_key(k)} ~ {show_key(t)}" for side, k, t in twins) + ".")
            for i, j in pairs:
                if (i, j) in key:
                    continue
                h = how.get((i, j))
                cell = lambda k: (a.iat[ka[k], i], b.iat[kb[kb_of[k]], j])
                d = [k for k in both if not _same4(*cell(k), h)]
                nr = [k for k in both if k not in d and _near(*cell(k))]
                if not noise:
                    noise = [cell(k) for k in both if k not in d and _noise(*cell(k))][:1]
                note = ""
                if d and all(_spacing_only(*cell(k)) for k in d):
                    note += " (only spacing or case differs)"
                if nr:
                    any_near = True
                    x, y = cell(nr[0])
                    note = f" ({len(nr)} equal only within 0.01, e.g. {show_key(nr[0])} {' | '.join(_pair4(x, y))})"
                if d:
                    shown_d = d[:2] if "spacing" in note else d  # spacing-only: two examples are enough
                    lines.append(f"{a.columns[i]}: differs in {len(d)} of {len(both)} shared keys: "
                                 + _fmt_list(f"{show_key(k)} {' | '.join(_pair4(*cell(k)))}" for k in shown_d)
                                 + (", …" if len(shown_d) < len(d) <= LIST else "") + note + ".")
                elif both:
                    lines.append(f"{a.columns[i]}: same in all {len(both)} shared keys{note}"
                                 + (", the numbers written inside text on one side" if h == "numbers in text" else "") + ".")
        elif part_a and part_b:
            lines.append("No key column, and both sides show only some rows: values are not compared.")
        else:
            if ck is not None:
                kname = "+".join(str(a.columns[p[0]]) for p in ck[0])
                lines.append(f"No column matches rows between the two results (the best, {kname}, matches {ck[-1]}); "
                             "values are compared column by column, order ignored.")
            for i, j in pairs:
                va, vb = a.iloc[:, i].tolist(), b.iloc[:, j].tolist()
                oa, ob = _multiset_diff4(va, vb)
                if part_a or part_b:
                    side, other, extra = ("A", "B", oa) if part_a else ("B", "A", ob)
                    lines.append(f"{a.columns[i]}: only in {side} ({len(extra)}): {_fmt_list(extra)}." if extra
                                 else f"{a.columns[i]}: every value {side} shows is in {other}.")
                elif not oa and not ob:
                    n, ex = _near_sorted(va, vb)
                    any_near = any_near or n > 0
                    lines.append(f"{a.columns[i]}: same values (order ignored)"
                                 + (f", {n} equal only within 0.01, e.g. {' | '.join(_pair4(*ex))}" if n else "") + ".")
                else:
                    lines.append(f"{a.columns[i]}: {_none_or_list('A', oa, str)}; {_none_or_list('B', ob, str)}.")
    lines += _dup_columns(a, "A", part_a, 4) + _dup_columns(b, "B", part_b, 4)
    if any_near:
        lines.append("Numbers within 0.01 of each other count as the same here.")
    if noise:
        x, y = noise[0]
        lines.append(f"Some numbers differ only at float precision (e.g. {float(_val(x))!r} | {float(_val(y))!r}); "
                     "they are the same value.")
    text = "\n".join(lines)
    return text if len(text) <= CAP else text[:CAP - 1] + "…"


def compare_results(a, b, rows_a=None, rows_b=None, capped=False, version=2):
    if version >= 4:
        return _compare_v4(a, b, a.shape[0] if rows_a is None else rows_a, b.shape[0] if rows_b is None else rows_b)
    rows_a = a.shape[0] if rows_a is None else rows_a
    rows_b = b.shape[0] if rows_b is None else rows_b
    part_a, part_b = rows_a > a.shape[0], rows_b > b.shape[0]  # previews (module docstring)
    lines = [f"Shapes: A {rows_a} rows x {a.shape[1]} cols; B {rows_b} rows x {b.shape[1]} cols."
             + (f" Only some rows were shown: A {a.shape[0]} of {rows_a}, B {b.shape[0]} of {rows_b}; "
                "rows not shown are not compared." if part_a or part_b else "")]
    pairs, only_a, only_b = _pair_columns(a, b, version)
    if pairs:
        lines.append("Column pairs: " + "; ".join(f"A.{a.columns[i]} ~ B.{b.columns[j]}" for i, j in pairs) + ".")
    if only_a:
        lines.append("Only in A: " + ", ".join(map(str, a.columns[only_a])) + ".")
    if only_b:
        lines.append("Only in B: " + ", ".join(map(str, b.columns[only_b])) + ".")
    if a.shape[0] == 0 or b.shape[0] == 0:
        lines.append(("A is empty. " if a.shape[0] == 0 else "") + ("B is empty." if b.shape[0] == 0 else ""))
    elif a.shape[0] == 1 and b.shape[0] == 1 and not (part_a or part_b):
        shown = (lambda x, y: " | ".join(_show_pair(x, y))) if version >= 3 else (lambda x, y: f"{_show(x)} | {_show(y)}")
        diff = [f"{a.columns[i]}: {shown(a.iat[0, i], b.iat[0, j])}" for i, j in pairs
                if not _same(a.iat[0, i], b.iat[0, j])]
        same = [str(a.columns[i]) for i, j in pairs if _same(a.iat[0, i], b.iat[0, j])]
        if pairs:
            lines.append("Single rows: " + ("differs in " + "; ".join(diff) if diff else "no paired value differs")
                         + (f"; same in {', '.join(same)}" if same and diff else "") + ".")
        if only_a or only_b:
            lines.append("Unpaired values: " + "; ".join(
                [f"A.{a.columns[i]}={_show(a.iat[0, i])}" for i in only_a] +
                [f"B.{b.columns[j]}={_show(b.iat[0, j])}" for j in only_b]) + ".")
    elif not pairs:
        lines.append("No columns could be paired.")
    elif version >= 3 and _layout_note(a, b, rows_a, rows_b):
        lines.append(_layout_note(a, b, rows_a, rows_b))
    else:
        # key: a column (text columns first) unique on both sides, else the first unique two-column combination
        order = sorted(pairs, key=lambda p: (_kind(a.iloc[:, p[0]]) != "s", p))
        key = next(([p] for p in order if _unique(a, [p[0]]) and _unique(b, [p[1]])), None)
        if key is None:
            from itertools import combinations
            key = next((list(c) for c in combinations(order, 2)
                        if _unique(a, [p[0] for p in c]) and _unique(b, [p[1] for p in c])), None)
        if key:
            ka = {tuple(_bucket(x) for x in r): n for n, r in enumerate(a.iloc[:, [p[0] for p in key]].itertuples(index=False))}
            kb = {tuple(_bucket(x) for x in r): n for n, r in enumerate(b.iloc[:, [p[1] for p in key]].itertuples(index=False))}
            shared = [k for k in ka if k in kb]
            one = lambda v: "NULL" if v[1] is None else (_num(v[1]) if v[0] == "n" else _show(v[1]))
            show_key = lambda k: one(k[0]) if len(k) == 1 else "(" + ", ".join(one(v) for v in k) + ")"
            name = "+".join(str(a.columns[p[0]]) for p in key)
            match = {}  # A key -> B key written differently (version 3)
            if version >= 3 and len(key) == 1 and len(shared) < min(len(ka), len(kb)):
                match = _match_by_words([k for k in ka if k not in kb], [k for k in kb if k not in ka])
            kb_of = {k: k for k in shared}
            kb_of.update(match)
            matched_b = set(match.values())
            # a key one side shows is missing from the other only if the other shows all its rows
            only_a_keys = [k for k in ka if k not in kb_of]
            only_b_keys = [k for k in kb if k not in ka and k not in matched_b]
            only = ([] if part_b else [f"only in A ({len(only_a_keys)}): "
                                       f"{_fmt_list(show_key(k) for k in only_a_keys) or '-'}"]) + \
                   ([] if part_a else [f"only in B ({len(only_b_keys)}): "
                                       f"{_fmt_list(show_key(k) for k in only_b_keys) or '-'}"])
            if match:
                lines.append(f"Key {name}: {len(match)} more matched by their words (written differently on the two sides): "
                             + _fmt_list(f"{show_key(x)} ~ {show_key(y)}" for x, y in match.items()) + ".")
            both = list(kb_of)
            lines.append(f"Key {name}: {len(both)} in both" + (" among the rows shown" if part_a or part_b else "")
                         + "".join("; " + s for s in only) + ".")
            if version >= 3 and both:  # unpaired number columns that agree on the matched rows
                num_a = [i for i in only_a if _kind(a.iloc[:, i]) == "n"]
                num_b = [j for j in only_b if _kind(b.iloc[:, j]) == "n"]
                for i in num_a:
                    for j in num_b:
                        lab = _scaled_agreement([a.iat[ka[k], i] for k in both], [b.iat[kb[kb_of[k]], j] for k in both])
                        if lab is not None:
                            lines.append(f"Unpaired A.{a.columns[i]} and B.{b.columns[j]} agree on the shared keys "
                                         f"(B = A{lab}).")
                            num_b.remove(j)
                            break
            shown = (lambda x, y: " | ".join(_show_pair(x, y))) if version >= 3 else (lambda x, y: f"{_show(x)} | {_show(y)}")
            for i, j in pairs:
                if (i, j) in key:
                    continue
                d = [k for k in both if not _same(a.iat[ka[k], i], b.iat[kb[kb_of[k]], j])]
                if d:
                    lines.append(f"{a.columns[i]}: differs in {len(d)} of {len(both)} shared keys: "
                                 + _fmt_list(f"{show_key(k)} {shown(a.iat[ka[k], i], b.iat[kb[kb_of[k]], j])}" for k in d) + ".")
                elif both:
                    lines.append(f"{a.columns[i]}: same in all {len(both)} shared keys.")
        elif part_a and part_b:
            lines.append("No key column, and both sides show only some rows: values are not compared.")
        else:
            for i, j in pairs:
                oa, ob = _multiset_diff(a.iloc[:, i].tolist(), b.iloc[:, j].tolist())
                if part_a or part_b:  # list only what the complete side lacks
                    side, other, extra = ("A", "B", oa) if part_a else ("B", "A", ob)
                    lines.append(f"{a.columns[i]}: only in {side} ({len(extra)}): {_fmt_list(extra)}." if extra
                                 else f"{a.columns[i]}: every value {side} shows is in {other}.")
                elif not oa and not ob:
                    lines.append(f"{a.columns[i]}: same values (order ignored).")
                else:
                    lines.append(f"{a.columns[i]}: only in A ({len(oa)}): {_fmt_list(oa) or '-'}; "
                                 f"only in B ({len(ob)}): {_fmt_list(ob) or '-'}.")
    lines += _dup_columns(a, "A", part_a, version) + _dup_columns(b, "B", part_b, version)
    text = "\n".join(lines)
    return text if len(text) <= CAP else text[:CAP - 1] + "…"


if __name__ == "__main__":  # tiny self-check
    A = pd.DataFrame({"director": ["Mangold", "Russo A", "Russo J", "Elliott"], "movie_count": [2, 2, 2, 2]})
    B = pd.DataFrame({"director": ["Mangold", "Russo A", "Russo J", "Shahir"], "movie_count": [4, 3, 3, 3]})
    print(compare_results(A, B))
    print(compare_results(pd.DataFrame({"x": [4.82], "n": [18653]}), pd.DataFrame({"avg": [4.92]})))
    # version 4: a date key written two ways, NULL, a value equal only within 0.01, and numbers inside text
    A = pd.DataFrame({"day": ["01-08-2021", "02-08-2021"], "pct": [None, 1.5], "tier": [1, 2]})
    B = pd.DataFrame({"date": ["2021-08-01", "2021-08-02"], "pct": [79.91, 1.503], "tier_label": ["Tier 1", "Tier 2"]})
    print(compare_results(A, B, version=4))
