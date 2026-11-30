#!/usr/bin/env python3
"""Re-judge the stored groups of selection-eval pools (selection_eval.py) with prompt variants,
K samples per ordered pair, for `selection_eval.py score`. No SQL is executed: every group's SQL
and 8-row preview come from the reference pools, so all variants judge identical candidates.

Prompts are built as the reference runs built them: Spider2 as judge_pools.py (question_context:
external doc <= 8000 chars + schema overview), BigQuery as bq_judge_pools.py (doc from
bq_questions.jsonl, the agent's schema dump from a trace's system prompt, <= 40000 chars).
Requests are sent as select_answer.ask_text sends them with THINKING on (temperature 0.6,
enable_thinking, top-5 logprobs so P(A) is read at the "winner" token); the full reasoning,
completion tokens and truncation are kept. Calls are interleaved sample-major across variants
(sample 0 of every variant and pair, then sample 1, ...), so a run cut short still leaves every
variant with the same number of samples.

Output: <out-dir>/calls_<variant>.jsonl, one JSON line per call (resumable): key, first, second,
sample, variant, verdict, p_first, reason, reasoning, completion_tokens, truncated, error, retry,
timeouts, loose_json. calls_<variant>.starts.jsonl gets a line when each request is sent (with the Slurm
job and restart count): a call that starts twice was lost in flight and drawn again, and lost calls are
the long ones more often, so their redraws can be checked apart (Nov 18, preempt sessions). A reply
without a valid verdict (no JSON, truncated reasoning, bad request) is final and counts as a missing
verdict, as in the reference runs; only server failures (retry=true) are made again.
JSON that does not parse but names the winner plainly is read from its last "winner" field and marked
loose_json (GLM-4.7-Flash can leave the reason unquoted; the Qwen arms had 0-3 such replies in 6984).
A slow request is not given up (--timeout, 4 h): its retry would be a fresh draw, so giving up on slow
ones keeps short reasoning over long. With 1800 s, 10-40% of JEV-27B System 2 draws were redrawn (Nov 15).

Continuing a call instead of drawing it again (Nov 27). Drawing again only the calls that were cut off (by
--max-tokens, or lost in flight to a preemption) keeps short reasoning over long, the same way. With
--checkpoint S, System 2 calls are made as raw completions over the chat template's token ids (vLLM's
/tokenize: the same prompt and sampling as the chat call), streamed, and every S seconds the text so far is
appended to calls_<variant>.partial.jsonl. With --resume --extend-truncated, a call whose stored reply was cut
off by a smaller --max-tokens, and a call lost in flight that left partial text, is continued from that text
up to --max-tokens in total: the same draw, as a run with the larger budget and no losses would have made it.
Such records have max_tokens (the budget), continued_from (tokens of the text continued) and capped (the
model's context length cut the budget; such a call is not continued again).

Other model families turn thinking on their own way: --chat-template-kwargs '{}' sends no
enable_thinking (vLLM's mistral tokenizer mode), and --system-prompt-file sends a system message
first (Magistral's reasoning prompt, SYSTEM_PROMPT.txt in its repo).

With --jev-dir the judge is a JEV checkpoint's System 1 decision (judge_pairs.JevJudge, --judge-model
jev-decision) instead: variant jev is judge_pools.py's jev_choice state, jev_cmp the same state with
the result comparison appended under diff_cmp's heading. The decision is deterministic, so one call
per ordered pair whatever --samples says.

Usage (on Babel, from nl2sql-v2/):
    python scripts/rejudge_pools.py --evalset selection_evalset.json --variants base,colrule \\
        --select half=design --samples 4 --pools $W/results/pools --bq-pools $B/pools \\
        --bq-base $B/bigquery_passk_nov2026 --bq-questions $B/bq_questions.jsonl \\
        --judge-endpoint http://localhost:8765/v1,http://localhost:8766/v1 \\
        --judge-model QuantTrio/Qwen3.6-35B-A3B-AWQ --out-dir results/variants --resume
"""

import argparse
import glob
import json
import os
import re
import sys
import threading
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path
from types import SimpleNamespace

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
sys.path.insert(0, str(Path(__file__).resolve().parent))

from select_answer import PAIRWISE_PROMPT, winner_prob
from judge_prompts import COMPARISON, VARIANTS

JEV_VARIANTS = ("jev", "jev_cmp")
JEV_QUESTION = "Which candidate SQL query correctly answers the database question?"  # as judge_pools.py


def load_reference(pools_dir, prefix, bq_dir, bq_prefix):
    """{pool key: reference pool record} (the same records selection_eval.py build read)."""
    from selection_eval import pool_key
    ref = {}
    for f in glob.glob(f"{pools_dir}/{prefix}_*_n12_s*.jsonl") + glob.glob(f"{bq_dir}/{bq_prefix}_n16_s*.jsonl"):
        for line in open(f):
            it = json.loads(line)
            ref[pool_key(f, it["instance_id"])] = it
    return ref


class Contexts:
    """(question text, doc_section, schema_section) per pool, built as the reference runs built them.
    A variant's "context" options (judge_prompts.VARIANTS) change the BigQuery cuts: doc_chars (8000) and
    schema_chars (40000); dc_full lifts both, so the judge sees the doc and schema the agent saw. "facts" adds
    the dataset's notes from --facts after the doc (dc_facts); Spider2 contexts have none."""

    def __init__(self, args):
        self.args, self.cache, self.dbs = args, {}, {}
        self.qmeta = self.bqmeta = self.facts = None

    def facts_section(self, db):
        if self.facts is None:
            if not self.args.facts:
                raise SystemExit("a variant needs --facts")
            self.facts = json.load(open(self.args.facts))
        note = self.facts.get(db)
        return f"\nDataset notes (from the dataset's official documentation):\n{note}\n" if note else ""

    def get(self, key, it, opts=None):
        iid = it["instance_id"]
        opts = opts or {}
        ck = (iid, opts.get("doc_chars", 8000), opts.get("schema_chars", 40000), bool(opts.get("facts")))
        if ck in self.cache:
            return self.cache[ck]
        if key.startswith("bq:"):
            from bq_judge_pools import lanes_of
            if self.bqmeta is None:
                self.bqmeta = {q["instance_id"]: q for q in map(json.loads, open(self.args.bq_questions))}
            q = self.bqmeta[iid]
            doc = ("\nReference documentation:\n" + q["doc"][:ck[1]] + "\n") if q.get("doc") else ""
            if ck[3]:
                doc += self.facts_section(q["db"])
            rep = it["groups"][0]["rep_lane"]  # bq_judge_pools.py: the schema of group 0's representative lane
            tr = json.load(open(Path(self.args.bq_base) / lanes_of(self.args.bq_base)[rep] / "traces" / f"{iid}.json"))
            m = re.search(r"Full database schema.*?(?=\n## Expected output shape|\Z)", tr.get("system", ""), re.S)
            schema = "\n" + (m.group(0) if m else "")[:ck[2]] + "\n"
        else:
            from nl2sql.config import QUESTIONS_FILE, SQLITE_DIR
            from nl2sql.db import Database
            from select_answer import question_context
            if self.qmeta is None:
                self.qmeta = {q["instance_id"]: q for q in map(json.loads, open(QUESTIONS_FILE))}
            q = self.qmeta[iid]
            if q["db"] not in self.dbs:
                self.dbs[q["db"]] = Database(SQLITE_DIR / f"{q['db']}.sqlite")
            doc, schema = question_context(q, self.dbs[q["db"]])  # no Spider2 doc reaches 8000 chars
        self.cache[ck] = (q["question"], doc, schema)
        return self.cache[ck]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--evalset", required=True)
    ap.add_argument("--variants", required=True, help="comma-separated names from judge_prompts.VARIANTS")
    ap.add_argument("--select", default="", help="filters, e.g. half=design or half=test|bq;stratum=contested")
    ap.add_argument("--samples", type=int, default=4)
    ap.add_argument("--pools", required=True, help="Spider2 results/pools dir (reference pools)")
    ap.add_argument("--ref-prefix", default="think35/qwen36-35b-think")
    ap.add_argument("--bq-pools", help="bq_passk/pools dir")
    ap.add_argument("--bq-ref-prefix", default="think35_bq")
    ap.add_argument("--bq-base", help="bigquery_passk_nov2026 dir (trace system prompts for the schema)")
    ap.add_argument("--bq-questions")
    ap.add_argument("--comparisons", help="build_compare_cache.py output, for variants with {comparison}")
    ap.add_argument("--facts", help="JSON {db: notes}, for variants whose context has facts (dc_facts)")
    ap.add_argument("--judge-endpoint", required=True, help="comma-separated; calls are spread over them")
    ap.add_argument("--judge-model", required=True)
    ap.add_argument("--jev-dir", help="local autotrust/JEV-* snapshot: judge with its System 1 decision "
                                      "(variants jev, jev_cmp)")
    ap.add_argument("--max-tokens", type=int, default=8192)
    ap.add_argument("--timeout", type=float, default=14400, help="seconds per request (see the docstring)")
    ap.add_argument("--chat-template-kwargs", default='{"enable_thinking": true}',
                    help="JSON sent as chat_template_kwargs; {} sends none")
    ap.add_argument("--system-prompt-file", help="a system message sent before every prompt")
    ap.add_argument("--workers", type=int, default=96)
    ap.add_argument("--out-dir", required=True)
    ap.add_argument("--resume", action="store_true")
    ap.add_argument("--extend-truncated", action="store_true",
                    help="with --resume, continue cut-off and lost calls up to --max-tokens (see the docstring)")
    ap.add_argument("--checkpoint", type=float, default=0,
                    help="seconds; > 0 streams raw completions and saves partial text this often (see the docstring)")
    ap.add_argument("--limit", type=int, help="only the first N pools (smoke test)")
    ap.add_argument("--only-pairs", help="JSON lines {key, first, second}: judge only these ordered pairs "
                    "(re-judging the pairs whose prompt a fix changed, Nov 26)")
    ap.add_argument("--dry-run", action="store_true", help="print one prompt per variant and exit")
    ap.add_argument("--count-only", action="store_true", help="print the number of calls left and exit")
    args = ap.parse_args()

    variants = args.variants.split(",")
    known = JEV_VARIANTS if args.jev_dir else tuple(VARIANTS)
    for v in variants:
        if v not in known:
            raise SystemExit(f"unknown variant {v}; known: {', '.join(known)}")
    if args.jev_dir:
        args.samples = 1
    ev = json.loads(Path(args.evalset).read_text())["pools"]
    filt = [f.split("=") for f in args.select.split(";") if f]
    keys = sorted(k for k, e in ev.items() if e["stratum"] in ("contested", "easy")
                  and all(str(e[name]) in want.split("|") for name, want in filt))
    if args.limit:
        keys = keys[:args.limit]
    ref = load_reference(args.pools, args.ref_prefix, args.bq_pools or "", args.bq_ref_prefix)
    from selection_eval import signature
    for k in keys:
        if json.dumps(signature(ref[k])) != json.dumps(ev[k]["sig"]):
            raise SystemExit(f"{k}: reference pool differs from the eval set")
    ctx = Contexts(args)
    comps = {}
    if any(v == "jev_cmp" or "{comparison}" in VARIANTS.get(v, {"template": ""})["template"] for v in variants):
        if not args.comparisons:
            raise SystemExit("a variant needs --comparisons")
        for r in map(json.loads, open(args.comparisons)):
            comps[(r["key"], r["first"], r["second"])] = r["text"]

    def prompt_for(variant, key, a, b):
        it = ref[key]
        question, doc, schema = ctx.get(key, it, VARIANTS.get(variant, {}).get("context"))
        ga, gb = it["groups"][a], it["groups"][b]
        if variant in JEV_VARIANTS:  # the decision state, not a prompt
            from judge_pairs import jev_state
            state = jev_state({"question": question}, doc, schema,
                              [(ga["sql"], ga["preview"]), (gb["sql"], gb["preview"])])
            if variant == "jev_cmp":
                state += "\n\n" + COMPARISON.format(
                    comparison=comps.get((key, a, b), "Comparison unavailable.")).strip()
            return state
        spec = VARIANTS[variant]
        fields = dict(question=question, doc_section=doc, schema_section=schema,
                      sql_a=ga["sql"], res_a=ga["preview"], sql_b=gb["sql"], res_b=gb["preview"])
        if "{comparison}" in spec["template"]:
            fields["comparison"] = comps.get((key, a, b), "Comparison unavailable.")
        return spec["template"].format(**fields)

    pairs = []
    for k in keys:
        alive = [a for a, g in enumerate(ev[k]["groups"]) if g[0] > 0]
        pairs += [(k, a, b) for a in alive for b in alive if a != b]
    if args.only_pairs:
        only = {(r["key"], r["first"], r["second"]) for r in map(json.loads, open(args.only_pairs))}
        missing = only - set(pairs)
        if missing:
            raise SystemExit(f"--only-pairs: {len(missing)} pairs not in the selected pools, e.g. {sorted(missing)[:3]}")
        pairs = [p for p in pairs if p in only]
    if args.dry_run:
        shown = set()
        for k, a, b in pairs:  # one Spider2 and one BigQuery prompt per variant
            if k.split(":")[0] in shown:
                continue
            shown.add(k.split(":")[0])
            for v in variants:
                print(f"===== {v} ({k} {a}>{b})\n{prompt_for(v, k, a, b)}\n")
        return

    os.makedirs(args.out_dir, exist_ok=True)
    done, last, partial = set(), {}, {}
    for v in variants:
        p = Path(args.out_dir) / f"calls_{v}.jsonl"
        if args.resume and p.exists():
            for line in open(p):
                try:
                    r = json.loads(line)
                except ValueError:  # a line cut off when a session was killed
                    continue
                if not r.get("retry"):
                    t = (v, r["key"], r["first"], r["second"], r["sample"])
                    done.add(t)
                    last[t] = r  # a continued call's record comes after the record it continues
        p = Path(args.out_dir) / f"calls_{v}.partial.jsonl"
        if args.resume and args.extend_truncated and p.exists():
            for line in open(p):
                try:
                    r = json.loads(line)
                except ValueError:
                    continue
                t = (v, r["key"], r["first"], r["second"], r["sample"])
                cur = partial.get(t, "")
                if r["off"] <= len(cur):  # an attempt's first line has off 0 and its whole text so far
                    partial[t] = cur[:r["off"]] + r["text"]
    cont = {}  # call -> the text it continues
    if args.extend_truncated:
        for t, r in last.items():
            if (r.get("truncated") and r.get("reasoning") and not r.get("capped") and not r.get("extend_failed")
                    and (r.get("max_tokens") or r.get("completion_tokens") or 0) < args.max_tokens):
                cont[t] = r["reasoning"]
        for t, text in partial.items():
            if t not in done and text:
                cont[t] = text
    tasks = [(v, k, a, b, s) for s in range(args.samples) for v in variants for (k, a, b) in pairs
             if (v, k, a, b, s) not in done or (v, k, a, b, s) in cont]
    tasks.sort(key=lambda t: t not in cont)  # continued calls first, the rest sample-major as before
    if args.count_only:
        print(len(tasks))
        return
    print(f"{len(keys)} pools, {len(pairs)} ordered pairs, {len(variants)} variants x {args.samples} samples: "
          f"{len(tasks)} calls to make, {sum(t in cont for t in tasks)} of them continued", flush=True)
    # build every question's context up front (DB schema reads are not thread-safe)
    for v, k in {(t[0], t[1]) for t in tasks}:
        ctx.get(k, ref[k], VARIANTS.get(v, {}).get("context"))

    import httpx
    import openai
    clients, limits = [], []  # limits: each server's max_model_len, for the raw path's budget
    for e in args.judge_endpoint.split(","):  # a port taken by someone else's server must not take calls
        c = openai.OpenAI(base_url=e, api_key="EMPTY", timeout=args.timeout, max_retries=0)
        try:
            models = [m.model_dump() for m in c.models.list().data]
            served = [m["id"] for m in models]
        except Exception as ex:
            print(f"{e}: not answering ({str(ex)[:80]})", flush=True)
            continue
        if args.judge_model in served:
            if args.jev_dir:
                from judge_pairs import JevJudge
                c = JevJudge(e, args.jev_dir, 40000)
            clients.append(c)
            limits.append(next(m.get("max_model_len") for m in models if m["id"] == args.judge_model))
        else:
            print(f"{e}: serves {served}, not {args.judge_model}; skipped", flush=True)
    if not clients:
        raise SystemExit("no endpoint serves the judge model")
    ctk = json.loads(args.chat_template_kwargs)
    system = [{"role": "system", "content": Path(args.system_prompt_file).read_text()}] if args.system_prompt_file else []

    def request(i, prompt, rec):
        """The completion; moves to the next server on connection errors or 5xx, waits up to 2h when all are down.
        Timeouts are counted in rec, since each one replaces a slow draw with a fresh one."""
        deadline = time.time() + 7200
        while True:
            for j in range(len(clients)):
                client = clients[(i + j) % len(clients)]
                try:
                    return client.chat.completions.create(
                        model=args.judge_model, messages=system + [{"role": "user", "content": prompt}],
                        temperature=0.6, max_tokens=args.max_tokens, logprobs=True, top_logprobs=5,
                        extra_body={"chat_template_kwargs": ctk} if ctk else None)
                except openai.APITimeoutError:  # a subclass of APIConnectionError
                    rec["timeouts"] += 1
                except (openai.APIConnectionError, openai.InternalServerError):
                    continue
            if time.time() > deadline:
                raise RuntimeError("all judge servers down for 2h")
            time.sleep(60)

    def tokenize(client, body):
        """Token ids from vLLM's /tokenize: chat-template messages, or plain text."""
        r = httpx.post(str(client.base_url).rstrip("/").removesuffix("/v1") + "/tokenize",
                       json={"model": args.judge_model, **body}, timeout=600)
        r.raise_for_status()
        return r.json()["tokens"]

    def save_partial(t, st, text):
        """Append the call's text so far: an attempt's first line has all of it (off 0), later lines what is new."""
        off = st["saved"] or 0
        if st["saved"] is not None and len(text) == off:
            return
        with lock:
            partials[t[0]].write(json.dumps({"key": t[1], "first": t[2], "second": t[3], "sample": t[4],
                                             "off": off, "text": text[off:]}) + "\n")
            partials[t[0]].flush()
        st["saved"] = len(text)

    def complete_raw(client, lim, msgs, rec, st, t):
        """One streamed raw completion that continues st["text"] (the call's text so far; "" for a new draw)."""
        ids = tokenize(client, {"messages": msgs, "add_generation_prompt": True,
                                **({"chat_template_kwargs": ctk} if ctk else {})})
        pre = tokenize(client, {"prompt": st["text"], "add_special_tokens": False}) if st["text"] else []
        budget = args.max_tokens - len(pre)
        if lim and lim - len(ids) - len(pre) < budget:
            budget = lim - len(ids) - len(pre)
            rec["capped"] = True
        rec["continued_from"] = len(pre)
        out = {"text": st["text"], "finish": "length", "tokens": len(pre), "lp": []}
        if budget <= 0:
            return out
        st["parts"], st["saved"], out["finish"] = [], None, None
        toks, tops, used, last_cp = [], [], None, time.time()
        stream = client.completions.create(
            model=args.judge_model, prompt=ids + pre, max_tokens=budget, temperature=0.6, logprobs=5, stream=True,
            stream_options={"include_usage": True}, extra_body={"skip_special_tokens": False})
        for chunk in stream:
            if getattr(chunk, "usage", None):
                used = chunk.usage.completion_tokens
            for ch in chunk.choices:
                st["parts"].append(ch.text or "")
                if ch.logprobs:
                    toks += ch.logprobs.tokens or []
                    tops += ch.logprobs.top_logprobs or []
                if ch.finish_reason:
                    out["finish"] = ch.finish_reason
            if args.checkpoint and time.time() - last_cp >= args.checkpoint:
                save_partial(t, st, st["text"] + "".join(st["parts"]))
                last_cp = time.time()
        out["text"] = st["text"] + "".join(st["parts"])
        out["tokens"] = len(pre) + (used if used is not None else len(toks))
        out["lp"] = list(zip(toks, tops))
        return out

    def generate(i, msgs, rec, st, t):
        """complete_raw over the servers as request(); after a failure the same draw goes on from what arrived."""
        deadline = time.time() + 7200
        while True:
            for j in range(len(clients)):
                n = (i + j) % len(clients)
                try:
                    return complete_raw(clients[n], limits[n], msgs, rec, st, t)
                except openai.APITimeoutError:
                    rec["timeouts"] += 1
                except (openai.APIConnectionError, openai.InternalServerError, httpx.TransportError):
                    pass
                except httpx.HTTPStatusError as e:
                    if e.response.status_code < 500:
                        raise
                st["text"] += "".join(st.get("parts", []))
                st["parts"] = []
            if time.time() > deadline:
                raise RuntimeError("all judge servers down for 2h")
            time.sleep(60)

    def decide(i, state):
        """JEV's [P(A), P(B)]; moves to the next server on connection errors, waits up to 2h when all are down."""
        import httpx
        deadline = time.time() + 7200
        while True:
            for j in range(len(clients)):
                try:
                    return clients[(i + j) % len(clients)].decide("choice", state, JEV_QUESTION,
                                                                  ["Candidate A", "Candidate B"])
                except httpx.TransportError:
                    continue
            if time.time() > deadline:
                raise RuntimeError("all judge servers down for 2h")
            time.sleep(60)

    def call(i, v, k, a, b, s):
        rec = {"key": k, "first": a, "second": b, "sample": s, "variant": v, "verdict": None, "p_first": None,
               "reason": "", "reasoning": "", "completion_tokens": None, "truncated": False, "error": "",
               "retry": False, "timeouts": 0}
        prefix = cont.get((v, k, a, b, s))
        with lock:  # a call with two starts was lost in flight (preemption, restart) and drawn again
            starts[v].write(json.dumps({"key": k, "first": a, "second": b, "sample": s, "t": round(time.time()),
                                        "job": os.environ.get("SLURM_JOB_ID", ""),
                                        "restart": os.environ.get("SLURM_RESTART_COUNT", "0"),
                                        "continue": len(prefix or "")}) + "\n")
            starts[v].flush()
        try:
            if args.jev_dir:
                p = decide(i, prompt_for(v, k, a, b))
                rec.update(verdict="AB"[p[1] > p[0]], p_first=p[0])
                return rec
            if prefix is not None or args.checkpoint:  # raw path (docstring): reasoning, then </think>, the reply
                rec["max_tokens"] = args.max_tokens
                out = generate(i, system + [{"role": "user", "content": prompt_for(v, k, a, b)}], rec,
                               {"text": prefix or "", "parts": [], "saved": None}, (v, k, a, b, s))
                reasoning, sep, reply = out["text"].partition("</think>")
                rec["reasoning"] = reasoning
                rec["completion_tokens"] = out["tokens"]
                rec["truncated"] = out["finish"] == "length"
                for special in ("<|im_end|>", "<|endoftext|>"):
                    reply = reply.replace(special, "")
                lp = SimpleNamespace(content=[SimpleNamespace(token=tok, top_logprobs=[
                    SimpleNamespace(token=x, logprob=y) for x, y in (top or {}).items()]) for tok, top in out["lp"]])
                content = reply
            else:
                resp = request(i, prompt_for(v, k, a, b), rec)
                ch = resp.choices[0]
                extra = ch.message.model_dump()
                rec["reasoning"] = (getattr(ch.message, "reasoning", None) or extra.get("reasoning")
                                    or extra.get("reasoning_content") or "")
                rec["completion_tokens"] = resp.usage.completion_tokens if resp.usage else None
                rec["truncated"] = ch.finish_reason == "length"
                lp, content = ch.logprobs, ch.message.content
            text = re.sub(r"<think>.*?</think>", "", content or "", flags=re.DOTALL)
            m = re.search(r"\{.*\}", text, re.DOTALL)
            if not m:
                raise ValueError(f"no JSON in reply: {text[-120:]!r}")
            try:
                data = json.loads(m.group(0))
            except ValueError:  # see the docstring: the winner may still be plain
                w = re.findall(r'"winner"\s*:\s*"?([ABab])"?\s*[,}]', m.group(0))
                if not w:
                    raise
                data = {"winner": w[-1], "reason": m.group(0)}
                rec["loose_json"] = True
            verdict = str(data.get("winner", "")).strip().upper()
            if verdict not in ("A", "B"):
                raise ValueError(f"invalid verdict {verdict!r}")
            rec.update(verdict=verdict, p_first=winner_prob(lp, ("A", "B")),
                       reason=str(data.get("reason", ""))[:500])
        except Exception as e:
            rec["error"] = str(e)[:200]
            rec["retry"] = isinstance(e, RuntimeError)  # all servers down: make the call again later
            if prefix is not None and not rec["retry"] and not rec["reasoning"]:
                rec["extend_failed"] = True  # the continuation itself failed (bad request): not tried again
        return rec

    outs = {v: open(Path(args.out_dir) / f"calls_{v}.jsonl", "a") for v in variants}
    starts = {v: open(Path(args.out_dir) / f"calls_{v}.starts.jsonl", "a") for v in variants}
    partials = {v: open(Path(args.out_dir) / f"calls_{v}.partial.jsonl", "a") for v in variants} if args.checkpoint else {}
    lock = threading.Lock()
    t0 = time.time()
    with ThreadPoolExecutor(args.workers) as ex:
        futs = [ex.submit(call, i, *t) for i, t in enumerate(tasks)]
        for n, fut in enumerate(as_completed(futs), 1):
            r = fut.result()
            with lock:
                outs[r["variant"]].write(json.dumps(r) + "\n")
                outs[r["variant"]].flush()
            if n % 200 == 0:
                print(f"{n}/{len(tasks)} calls, {(time.time() - t0) / 60:.0f} min", flush=True)
    for f in list(outs.values()) + list(starts.values()) + list(partials.values()):
        f.close()


if __name__ == "__main__":
    main()
