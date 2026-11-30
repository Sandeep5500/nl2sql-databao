# Judge and answer selection: results, Oct 23 – Nov 26 2026

What was built and measured for the pairwise judge that picks one of the agent's 4 candidate answers.
All numbers are measured unless marked *(estimate)*. Overview of the deployed judge: [judge.md](judge.md).
Short version: [judge_findings.md](judge_findings.md). The prompt-variant protocol is
[judge_prompt_eval.md](judge_prompt_eval.md); the trace-verification pre-registration is
[head_probe_prereg.md](head_probe_prereg.md).

## 1. Setup

- **Candidates.** Each question has 4 lanes of the agent (Qwen3.6-35B-A3B):
  - Spider2: 4 saved run sets (q36rg, q36s, q36, v2) × 135 questions = **540 pools**.
  - BigQuery: Rohini's 4 retries of the 107 questions greedy got wrong = **105 pools**.
  - BigQuery, all questions (Nov 17, §10): a fresh run of 4 lanes over all 204 = **204 pools**.
- **Judge.** The agent's own model (QuantTrio/Qwen3.6-35B-A3B-AWQ), thinking on, temperature 0.6, up
  to 8,192 tokens. It sees the question, the doc, a schema overview, both SQLs and 8-row result
  previews.
- **Round-robin.** Every pair of distinct results is judged in both orders; the most wins is
  submitted.
- **Scores.** Correct picks out of 540 (Spider2) and 105 (BigQuery; 204 in §10).
- **Noise.** Two identical judge runs differ on about 23 of 540, so single-run gaps under about 10
  are noise.
- **exp1** (from Nov 12): each ordered pair is judged 4 times, and exp1 is the exact expected
  accuracy of the deployed single-sample round-robin, which cuts that noise.

## 2. Baseline judge

| selection | Spider2 (of 540) | BigQuery (of 105) |
|---|---|---|
| plain majority vote | 261 | 22 |
| judge, thinking off | 281 | 24 |
| **judge, thinking on (deployed)** | **296** (rerun 293) | **26** |
| pass@1 (average lane) / pass@4 (any lane right) | 234.8 / 346 | — / 42 |

- **Other judges.**
  - JEV-27B scored 83 on q36rg (vs 82) and 29 on BigQuery. Its edge comes from its base model.
  - Combining 35B and JEV gave 85 on q36rg (+5 to +7 over 540), not significant, and needs a second
    model.
- **Did not help:**
  - a test-query "probe" judge;
  - database context in the prompt;
  - trace-note summaries (+8 / −7 over 405);
  - extra rule layers (296 → 282);
  - voting over 3–11 samples (296 vs 293);
  - two samples per pair (299, +6 / −3, not significant).
- **Where it misses.** 346 of 540 pools have a correct lane.
  - Right picks by the number of correct lanes: 1 → 47/81, 2 → 45/58, 3 → 75/78, 4 → 129/129.
  - In the 40 pools missed in both thinking runs (29 of them lone-correct), the right answer still
    wins 45% of its pairwise judgments: "can't tell", not confidently wrong.
  - Biases: right 85% of the time when shown first vs 71% second; right 88% when the right answer has
    fewer columns vs 75% when it has more.
- **Headroom.** About 10–15 of 540 for any judge reading these inputs *(estimate)*. A blind Claude
  reader of the same inputs gained about +5 of 69 design-half close calls.

## 3. Judge training data (practice pairs, never Spider2)

- **What a pair is.** A practice pair is a question on a non-Spider2 database plus one right and
  one wrong answer from our agent.
- **What is excluded:**
  - databases that copy Spider2's (BIRD movie_3, works_cycles, soccer_2016, sales, …);
  - Spider2-derived sets (deny-list in `judge_data_deny.json`, check `check_db_overlap.py`).
- **Held out:** the 15 val-split databases throughout. From v2a on, also 10 of the 48 training
  databases (`holdout.json`, seed 0): 25 of 63 in all.
- **Exact losses, data rows, settings and commands:** [judge_training_methods.md](judge_training_methods.md).

| source | how it was made | size | yield and label quality |
|---|---|---|---|
| BIRD-Platinum | Re-checked BIRD questions (ReViSQL, 2,064 train / 398 val); our agent, 4 lanes, on 1,739 train-split questions | about 2,000 questions | Only about 1 question in 5 gives a pair. SQL is much simpler than Spider2's (median 228 vs 1,266 chars). |
| Claude-written | Trap questions on BIRD databases (look-alike columns, grain, fan-out) plus plain ones. Sonnet wrote; Opus solved blind and reviewed; checks on altered database copies. | about 1,000 accepted (wave 1: 115; Nov 7: 330; hard h1: 113; hard h2: 224) | Many too easy: 27% gave pairs in the Nov 7 batch. Hard batches: 35% vs 25%, and 32% vs 28% (p = 0.42), on the same databases. 7–14% "another fair reading". |
| Qwen-written complex | Qwen wrote a 3–6 CTE query, then the question, then checked it | 400 of 1,632 attempts | Spider2-length SQL. The same model wrote the key and the answers, so shared mistakes went unseen; about half of the never-right pairs had an ambiguous key. Stopped Nov 7. |
| BEAVER | A real data warehouse plus 2 OpenStack databases, copied to SQLite. Gold re-run on MySQL 9.3: 7,978/7,978 ok; 1,975 kept after dropping VARIANCE/STDDEV golds. | 600-question pilot | 16% split. 27% "another fair reading" (questions written from SQL leave choices unstated). Stopped after the pilot. |

- **Label check** (`check_pair_labels.py`): a model must quote the question words that the "wrong"
  answer contradicts, or the pair is dropped. On a hand-checked sample it caught about half of the
  doubtful labels.
- **Final build** (`judge_train_v4/data_v6`): 2,644 letter rows over 1,814 ordered pairs.
- **Stored judgments:** 10,715 usable thinking judgments with full reasoning, 4 per ordered pair over
  2,684 ordered pairs. Only 22% of ordered pairs have samples that disagree (419 after the label
  check).

## 4. Fine-tuning (Nov 1–11)

- **Setup.** Every run is LoRA r16 on attention, linear attention and the shared experts, merged
  into the AWQ checkpoint (`merge_judge_adapter.py`) and evaluated as served by vLLM.
- **Gates.** "Gate" = held-out practice pairs judged against fresh untuned samples.

| run | recipe | held-out practice pairs | Spider2 (of 540) | BigQuery (of 105) |
|---|---|---|---|---|
| untuned | — | — | think 296 / 293; no-think 281 | think 26; no-think 24 |
| v1 | SFT on 2,750 self-sampled right judgments, then DPO on 423 pairs (lr 5e-6) | no change, even on its own training pairs (57.3% → 57.8%) | 290 | — |
| v2a | DPO only, 848 rows, lr 5e-5, 2 epochs | mixed 62.0% → 71.8% (p = 0.08); always-right 92.2% → 84.4% | 287 | — |
| v2b | as v2a, lr 1.5e-4 | diverged (output only "!") | — | — |
| v3c | v2a + 400 Qwen complex questions (1,476 rows) | complex held-out mixed only +3.0 (n = 58, p = 0.55) | 290 | — |
| **v4** | letter only: 2-way cross-entropy on A/B, thinking off, 2,006 rows | complex held-out 57.2% → 70.2% | **287** (vs no-think 281). Per pair 72.9% → 78.6% (65/34, p = 0.002) | **30** (vs 24) |
| v4, 1 epoch | as v4, half the training | worse (complex held-out mixed 51.7% vs 65.5%) | 287 | 28 |
| v5c | v4 + 128 Claude pairs | a wash | 287 | 27 |
| v6 | v5c + 342 pairs (Claude h1/h2, BEAVER) | failed the pre-set bar | 288 | 27 |

- **v4 as a tie-breaker** for the thinking judge (exploratory, chosen after seeing results):
  - Spider2 296 → 304 and 293 → 298; BigQuery 26 → 30.
  - Controls: the untuned no-think judge 300 / 293; JEV 302 / 300.
- **Lessons.**
  - Compare against fresh untuned samples: stored samples that chose the pairs regress.
  - Selecting hard pairs by the runs that measure them faked +17.
  - v1, v2a and v3c were evaluated at temperature 0.2 (bug fixed Nov 7, not re-run).
- **Open caveat (Nov 13):** see §7. The training path may have run on a broken forward pass.

## 5. Without training: prompt variants and selection rules (Nov 12)

Pre-registered (judge_prompt_eval.md):
- Spider2 split by database into a design half and a test half.
- 4 fresh samples per ordered pair.
- At most 2 variants admitted from the design half.
- Test-half bar: 95% interval above 0 (97.5% with two variants), easy pools −1.5 at most, BigQuery
  −1.5 at most.

| close-call pools (1–2 of 4 lanes right) | design (69), change | test (70), change [97.5%] | easy pools, both halves | BigQuery mixed (37) |
|---|---|---|---|---|
| **diff_cmp**: list the SQL differences, check each against a computed comparison of the two full results | +4.5 | **+7.2 [+1.9, +13.0]** (25 up / 8 down) | +0.4 | +2.9 |
| diff_nocmp: the same without the comparison | +4.9 | +5.1 [+1.6, +9.1] | **−2.4 (fails)** | +3.3 |
| rules (cleared the design bar, not taken) / spec (failed) | +4.0 / +2.6 | — | — | — |

- **Adopted:** `diff_cmp`.
  - Whole-benchmark exp1: Spider2 293.4 → 305.6 (about +3 questions per run set), 310.4 with rule U
    on top; BigQuery 24.8 → 27.7. On all 204 BigQuery questions it gives no gain (§10).
  - Realized single runs (the k-th sample of every call, k = 0–3): Spider2 290 / 294 / 297 / 295 →
    305 / 306 / 307 / 304; BigQuery 24 / 26 / 26 / 24 → 28 / 30 / 25 / 27.
  - BigQuery comparisons come from the stored outputs (BigQuery bills per byte, so nothing is re-run).
    In 9 of the 37 mixed pools (52 of 280 comparisons) a stored output shows only some rows of a
    larger result: the agent's tool shows 12 rows unless the call asks for more (up to 50), so the two
    sides can show different numbers of rows. Found Nov 17: those comparisons listed rows not shown as
    missing ("only in B (38)" when A showed 12 of 666 rows; 42 of the 52) and printed long IDs as
    1.4253e+16. Every judge in the Nov 12–17 runs saw the same text; `result_compare.py` is fixed for
    the full BigQuery rerun (§10), and complete results give the same text as before.
  - Position bias drops: with the right answer shown second, right 74% → 84%.
  - Cost: about +23% judge tokens; about 1% of calls truncate.
- **On JEV-27B (Nov 14, `jev_variants.slurm`, same pools and candidates).** JEV's decision mode answers
  in one step, so it cannot follow the procedure; it was given the comparison appended to its usual
  input (one call per ordered pair; the decision is deterministic).
  - Spider2: 290.0 → 292.0 (+2.0 [−6.0, +10.0], 11 pools up / 9 down); contested design 47 → 49, test
    42 → 41. BigQuery: 29.0 → 29.0. The comparison changes 7–9% of its decisions.
  - The plain arm reproduces JEV's earlier runs (290 vs 289 on Spider2, 29 vs 29 on BigQuery).
  - Against the deployed 35B with `diff_cmp`: Spider2 305.6 (+15.6 [+2.2, +29.8] over JEV), BigQuery
    27.7 (−1.3).
  - Reasoning mode (Qwen3.8-27B unchanged, thinking on, 8192 tokens) with `diff_cmp`, 4 samples per
    ordered pair (Nov 15): better than the deployed 35B with `diff_cmp`, although a quarter of its calls
    truncate.
    - Spider2 317.4 vs 305.6: mixed pools +11.8 [+1.7, +22.0] (47 up / 30 down), contested +10.0
      [+0.9, +19.7]. Contested by half: design +5.7 [+0.1, +12.3], test +4.3 [−3.1, +11.8], so on the
      test half alone it misses the bar used for prompts; it was tuned on neither half.
    - BigQuery 33.3 vs 27.7: mixed +5.6 [+2.1, +9.5] (14 up / 6 down), contested +4.1 [+1.0, +7.5].
      On all 204 BigQuery questions (§10) the lead is smaller and not resolved: +3.3 [−0.9, +7.8].
    - Each of the 4 samples alone beats the 35B's 4 (Spider2 314–324, BigQuery 31–34). The samples
      ran on four servers.
    - Of the calls that give a verdict, 92–93% are right on Spider2 whichever answer is shown first
      (35B 80–89%). The first-shown answer wins both orders in 1% of pairs (35B 7–12%).
    - It truncates 25% (design), 16% (test) and 31% (BigQuery) of calls (35B 1.3%), mostly on hard
      pairs: where the 27B truncated, the 35B is right 66% of the time, elsewhere 89%. Truncated calls
      count as missing. With them all right or all wrong, Spider2 would be 327.3 or 295.4. So a larger
      budget could lower it below the 35B only if the 27B, given room to finish, were right on fewer
      than about a quarter of them (interpolated).
    - Old prompt, 4 samples: Spider2 307.7, BigQuery 32.5. On Spider2 `diff_cmp` helps the 27B too:
      mixed pools +9.7 [+3.1, +17.0], close calls +7.2 [+1.2, +13.7]. On BigQuery it adds only +0.9
      [−0.9, +3.0]; there the 27B beats the 35B with either prompt (old prompt vs the 35B with
      `diff_cmp`: +4.8 [+1.6, +8.4]).
    - It is a dense 27B: smaller than the 35B-A3B in memory, but about 9× its compute per token, and
      it writes more tokens. Qwen3.8 has no smaller model (27B, Flash-Next, 2.4T-A95B).
    - A first attempt was redone. It gave up on any request that took over 1800 s and drew it again.
      With about 75 requests per server, a long reasoning took longer than that, so long draws were
      replaced by short ones: 11–59% of the generated tokens went to abandoned requests, and
      truncation looked lower than it is (BigQuery 26–30% then, 31% now). Those calls are set aside
      (`*.timeout1800.jsonl`); `rejudge_pools.py` now waits up to 4 h and records timeouts. The 35B
      arms were not affected: a full 8192-token reply took about 600 s there, and their calls show no
      timeouts.
- **Other model families (Nov 16–17, `family_judge.slurm`; same pools and candidates, `diff_cmp`,
  thinking on, temperature 0.6, 8192 tokens).** One model at the size of each Qwen judge:
  GLM-4.7-Flash (MoE, 31B total / 3B active, next to the 35B-A3B; 4 samples per ordered pair)
  and Magistral-Small-2509 (24B dense, reasoning, next to the 27B; 1 sample). Neither beats the
  deployed 35B. Intervals are question bootstraps over each judge's samples.

  | judge | Spider2, each sample | BigQuery, each sample | Spider2 mixed vs 35B | BigQuery mixed vs 35B |
  |---|---|---|---|---|
  | Qwen3.6-35B-A3B (deployed) | 304–307 | 25–30 | | |
  | Qwen3.8-27B | 314–324 | 31–34 | +11.8 [+1.7, +22.0] | +5.6 [+2.1, +9.5] |
  | GLM-4.7-Flash | 293–300 | 24–31 | −8.6 [−16.3, −1.3] | −0.3 [−3.4, +2.8] |
  | Magistral-Small-2509 | 300 | 29 | −5.6 [−17.3, +5.8] | +1.3 [−3.6, +6.1] |

  - Every GLM and Magistral sample is below every 35B sample on Spider2, though for Magistral the
    question bootstrap does not resolve the gap. On BigQuery, Magistral's 29 is inside the 35B's range
    and GLM's samples (24–31) straddle it.
  - GLM writes long reasoning (median 3,800–5,100 tokens per call; 35B 2,800–3,200), and 22–31% of
    its calls reach 8192 tokens without a verdict, mostly hard ones: where GLM gives no verdict the
    35B is right 77% of the time on Spider2, elsewhere 89–91%. On comparisons both answer, GLM is
    also right less often: 79.0 vs 83.9% (design), 81.2 vs 85.6% (test), 65.7 vs 69.5% (BigQuery).
  - Magistral is short (median 1,600–1,900 tokens) and gives a verdict in 98.6–100% of calls, but on
    comparisons both answer it is right less often than the 35B: 80.6 vs 83.7% (design), 79.0 vs
    85.1% (test), 67.0 vs 69.5% (BigQuery).
  - Both lose when the right answer is shown second. The first-shown answer wins both orders in 15–18%
    of right-vs-wrong pairs for Magistral and 9–21% for GLM (35B 7–12%, 27B 0–1%). With the right
    answer shown first both are right about as often as the 35B (Magistral 87 / 86 / 72%, GLM
    87 / 90 / 77%, 35B 89 / 86 / 72% on design / test / BigQuery); shown second, Magistral is 5–12
    points below the 35B (75 / 72 / 62% vs 80 / 84 / 68%) and GLM 3–8 (77 / 77 / 60%).
  - So at this size the family changes how the judge fails: both favour the first answer, and GLM also
    runs out of tokens. The 27B, right more often with almost no position bias, is still the only judge
    clearly above the 35B, and Magistral shows that a dense model of its size is not enough by itself.
    Magistral got no further samples: one already places it well below the 27B.
  - Serving: Magistral's defaults set top_p, and vLLM's FlashInfer top-p sampler (compiled on first
    use) crashed its first request, so the jobs use vLLM's own sampler (`VLLM_USE_FLASHINFER_SAMPLER=0`,
    same distribution). Replies that name the winner but are not valid JSON (GLM can leave the reason
    unquoted) are read from the last "winner" field and marked `loose_json`: 42 of GLM's 3,492 calls,
    12 of Magistral's 1,746, none for the Qwen judges. Magistral wraps its JSON in ```json fences,
    which parse as usual.
  - Outputs: `results/selection_nov2026/` (`score_glm4_mistral1.txt`, `verdict_quality_glm4_mistral1.txt`,
    `diag_glm4_mistral1.txt`, `score_per_sample.txt`; the `*_glm2_*` files are the same with GLM's
    first two samples, Spider2 295.5).
- **Rules (no GPU), re-checked on the fresh baseline:**
  - U (switch to an answer with the same rows plus extra columns): +3.7 [0.0, +11.0] on the test
    half, 5 up / 0 down. It has never lowered a pool, but misses the bar by the letter.
  - T (wider-first tie-break): fails.
  - Neither is adopted.
- **Production:** `select_answer.py --mode pairwise --thinking` now defaults to
  `--judge-prompt diff_cmp` and computes the comparison at judge time.
  - Offline, it reproduces the evaluation's comparison text in 391 of 412 pairs. The rest are
    row-order ties, or one question whose SQL is nondeterministic.
  - A live 3-question smoke test passed with 12 calls and 0 failures; the third question was still
    running.

## 6. Trace verification (Nov 12–14)

**Question.** Can a trained readout, or one read from hidden states, tell which of the judge's
sampled reasoning traces for the same comparison reached the right verdict?
- The verdict's own probability is always within 0.01 of 0 or 1 (read from the top-5 log-probs),
  so it can't.
- This is the useful form of "train with reasoning but read a CLS / vector head". The A/B-letter loss
  is already a linear head on the last hidden state.

Close-call exp1 on top of `diff_cmp` (no fitting on Spider2):

| | design | test | BigQuery |
|---|---|---|---|
| deployed (1 sample per ordered pair) | 50.7 | 50.9 | 15.2 |
| average of 4 samples | 52.0 | 54.0 | 16.0 |
| rule A: re-sample only the pairs whose two orders disagree (about 1.4–1.6× calls) | 52.6 | 53.1 | 16.3 |
| rule F: v4 settles those pairs (second model) | 53.3 | 52.4 | 18.3 |
| oracle: flip wrong traces in mixed ordered pairs | 60.1 | 63.0 | 22.8 |

- **Cheap signals.** Reasoning length and hedge words predict which pairs are hard (pooled AUROC
  about 0.65–0.7), but not which trace inside a pair is wrong: within-pair AUROC about 0.50–0.55 on
  Spider2 and 0.57 on practice data.
- **Old DPO judges as trace verifiers** (implicit reward log π_dpo − log π_base, 2,843 held-out
  practice traces, scored in vLLM): within-pair AUROC v2a 0.648, v3c 0.646, against 0.584 for
  shorter-reply-first. That is +0.06 [−0.01, +0.14], within noise.
- **Stage A frozen probe (measured Nov 13): it passed its pre-registered gate, only just.**
  - Data: the untuned judge's hidden states at the end of its own stored reasoning, for all 10,715
    practice traces (each rebuilt sequence returned the stored verdict: 100%). After other-reading
    pairs are dropped: 7,249 training traces on 40 databases, 2,449 held-out traces on 26 databases.
  - Choice, on the training databases only: 24 settings (4 layers × 6 positions), by
    leave-one-database-out log loss. Frozen: layer 20 at the verdict position, with the strongest
    penalty in the grid (every setting chose it, so the grid edge may make the probe conservative).
  - Held out, over 466 right/wrong comparisons in mixed ordered pairs:

    | | within-pair AUROC | 95% interval |
    |---|---|---|
    | probe | 0.710 | [0.623, 0.799] |
    | baseline (verdict letter, reasoning length, hedge words) | 0.631 | [0.551, 0.706] |
    | difference | +0.079 | [+0.004, +0.156] |

    Gate: AUROC ≥ 0.65 (yes), difference ≥ 0.05 (yes), interval above 0 (yes, by 0.004).
  - By source (probe vs baseline, comparisons): BIRD-Platinum 0.76 vs 0.62 (128), complex 0.63 vs
    0.56 (124), Claude h2 0.81 vs 0.76 (63), Claude h1 0.73 vs 0.81 (26), BEAVER 0.53 vs 0.47 (30).
    The Spider2-like sources together (complex + h1 + h2, 213): 0.695 vs 0.653, a smaller gain.
  - Pooled AUROC 0.792 (baseline 0.692); Brier 0.151 (0.172).
  - The judge's own confidence in its verdict, read at the same position, scores 0.448 (§8). The
    signal is in the hidden states, not in the probability of the letter the judge writes.
  - Within an ordered pair every right trace picked the same candidate, so this metric rewards any
    score that prefers the right candidate. That is what selection needs.
  - Fixed before the one held-out scoring: the probe lacked the pre-registered presentation-order
    covariate. It is constant within an ordered pair, so it cannot move this metric directly.
- **Stage B (started Nov 13).** Step 1 regenerates the practice judgments with `diff_cmp`
  (`practice_dc.py`: same pairs and candidates; the candidates' SQL is re-run for the result
  comparison). Step 2 refits the frozen probe on them and re-checks the gate. Step 3, only if that
  passes, scores it once on the Spider2 design half (`calls_to_records.py`, then states, then
  `probe_votes.py` and `selection_eval.py` @S) against deployed, rule A and rule F.
- **Stage B step 1 done (Nov 14).** All 7 practice files were re-judged with `diff_cmp`.
  - 10,736 samples, 0 errors. 0.1–1.6% were cut off at the token limit (Claude h2: 6.1%).
  - On the same ordered pairs, `diff_cmp` samples are right 73.7% of the time, against 71.8% for the
    stored samples.
  - Per file (`diff_cmp` vs stored): BIRD-Platinum 77.1 vs 74.9, complex v2 67.5 vs 65.5, Claude v3
    77.9 vs 75.7, h1 76.4 vs 75.0, h2 79.6 vs 75.2, BEAVER 63.4 vs 63.3. Only complex v1 is lower:
    57.3 vs 61.4, on 368 samples.
  - 96 of 2,684 ordered pairs (3.6%) got no comparison, because a candidate's SQL did not reproduce
    its stored result.
- **Stage B step 2: gate A passed again on `diff_cmp` reasoning (Nov 14, scored once).** The frozen
  probe (L20, verdict position, C = 0.001) was refit on the training databases' `diff_cmp` traces.
  - States for all 10,629 traces with a verdict, identity 100%. After other-reading pairs are dropped:
    7,213 training traces (40 databases) and 2,419 held-out traces (26 databases, 450 right/wrong
    comparisons).
  - Held-out within-pair AUROC: probe 0.704 [0.644, 0.768] vs baseline 0.587 [0.538, 0.652].
    Difference +0.118 [+0.052, +0.176]. All three conditions of the gate hold.
  - Spider2-like sources (complex + h1 + h2, 203 comparisons): 0.734 vs 0.596. That gain is larger
    than in Stage A (0.695 vs 0.653).
  - By source (probe vs baseline): BIRD-Platinum 0.60 vs 0.50 (139), complex 0.66 vs 0.54 (122),
    Claude h1 0.81 vs 0.72 (43), h2 0.87 vs 0.63 (38), v3 0.70 vs 0.66 (47), the first Claude batch
    (inside the BIRD file) 0.95 vs 0.80 (40), BEAVER 0.62 vs 0.52 (21).
  - Pooled AUROC 0.804 (baseline 0.719); Brier 0.131 (0.148).
  - Report: `stageB_dc.heldout.json`, probe `stageB_dc.probe.npz` (fixed for step 3).
- **Stage B step 3: the probe failed as a soft vote on the Spider2 design half (Nov 14, one
  evaluation).**
  - Close-call pools: 48.7, against 50.7 for the deployed judge (−2.0, 95% interval [−7.7, +3.9];
    15 pools up, 28 down) and 53.3 for rule F. The bar was 56.3.
  - Easy pools: 36.0 against 37.5. At most 1 could be lost.
  - Checks: states for all 3,211 calls with a verdict, identity 100%. With hard votes in place of
    the probe's, the same pipeline reproduces the deployed judge exactly.
  - As pre-registered, the line stops here. The test half and BigQuery are not run, so the test
    half is still unused for the probe.
  - *Exploratory, after the result.* On Spider2 traces the probe tells right from wrong traces of
    the same ordered pair less well than on practice traces:
    - within-pair AUROC 0.60 [0.51, 0.69] (97 ordered pairs, 30 questions), against 0.70 on
      held-out practice traces;
    - on close-call pools, 0.58 [0.48, 0.68];
    - shorter reasoning scores 0.52.
  - Across pairs its confidence does differ: 0.77 on average for right traces, 0.50 for wrong ones.
  - *Likely reason (not tested).* As a soft vote, the probe also weakens most right votes, from 1 to
    about 0.77, by amounts that vary from pair to pair. On these pools that cost more than the wrong
    votes it turned around gained.

## 7. The HF forward-pass issue (Nov 13)

- **The failure.** The hidden-state extraction's identity check failed: its letter readout matched
  the stored verdict on 57/100 and 53/100. A later diagnostic on the same node type returned
  letter-logit gaps of 0.0, NaN and 755.67, and final-norm states of 0. That is corrupted computation,
  not a modeling error.
- **The inputs are correct.** The served judge (vLLM, AWQ), given the same token ids, gets 24/24.
- **What it is not** (each measured):
  - *The fused MoE kernel.* One full-size MoE block on an L40S gave the same output under `grouped_mm`
    and `eager`, finite and repeatable. The full model was also correct under both (next point).
  - *GPU-to-GPU copies in general.* 0 of 300–600 direct copies differed from copies staged through the
    CPU, on A6000 and on two L40S nodes. That holds with and without expandable segments, and with the
    memory pool growing and shrinking between copies. These checks ran on other GPUs than the broken
    jobs.
  - *CPU offload.* The placement budget (79 GiB) holds the 66 GiB of weights on the two GPUs, and no
    offload warning appears.
  - *`logits_to_keep` or the hooks.* The broken run was broken in every variant.
- **What it goes with: the allocation, not the input or the setting.** All 6 bf16 two-GPU forwards ran
  on 2× L40S, and 3 were broken.
  - The same 1,016-token row was correct in two runs and broken in a third. One node gave a correct run
    and, an hour later, a broken one.
  - With `PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True`, 3 of 5 runs broke. The one run without it
    was correct, so the setting does not explain the failures.
  - The correct runs were fully correct under both expert kernels: identity 6/6 and 24/24, every layer
    finite, repeats bit-identical, logit gaps of about ±18.
  - One-GPU runs (vLLM, the single MoE block) were never wrong.
- **Leading suspect: a particular GPU or GPU pair in some allocations.** The broken outputs look like a
  hidden state that arrived wrong where it crosses from one GPU to the other. The copy checks passed,
  but they ran on other GPUs.
- **Guards applied.**
  - Every HF job now starts with `gpu_preflight.py`, before the 70GB model loads. It checks each GPU's
    matrix products and each GPU pair's copies against the CPU, and logs the topology.
  - Each job then runs its forward check, so a bad allocation stops within minutes.
  - The job scripts also no longer set expandable segments, which is harmless either way.
- **Since the relaunch (Nov 13 afternoon).**
  - Stage A worker 0 ran on 2× L40S, the setup that failed this morning (53/100 and 57/100). It passed
    the preflight and got identity 200/200 on its first shard.
  - C1 on 4× A6000 passed the preflight and the forward check, and trained 10 healthy steps. It then
    died with `CUDA error: unspecified launch failure` (error 719, a kernel fault). It resumes from its
    step-10 checkpoint on another node.
  - A kernel that reads memory it should not would explain both the silent garbage and this crash. One
    crash does not separate that from a faulty GPU, and the cluster did not drain the node.
- **The preflight caught a broken allocation (Nov 14).** On `babel-q5-32` (8× L40S), a Stage B
  extraction job's copy from GPU 0 to GPU 1 arrived as all zeros: "zero share 1.000". The job stopped
  before the model loaded. This is the failure the suspect predicts: a hidden state crossing from one
  GPU to the other arrives wrong. Later jobs exclude that node. The resubmitted job and the other
  worker passed the preflight on other nodes, with identity 100% on every shard so far.
- **The forward check caught a node the preflight passed (Nov 14).** On `babel-o5-20` (4× L40S), two
  jobs failed it 5 minutes apart: C2-vec, then C2-both.
  - Both had passed the preflight: every product and copy correct.
  - The forward check then found letter mass 0.000 on some rows, and the labelled letter on only 5 of
    8 rows.
  - Each job stopped before training, about 5 minutes in. The same arms passed both checks on other
    nodes.
  - So a node can be faulty without failing the preflight's copy test. The forward check is the guard
    that matters. Jobs now exclude `babel-o5-20` as well.
- **The §4 trainings show no sign of it.**
  - v4, v4-e1 and v5c trained on 4× A6000. v6 trained on 6000 Ada and L40S, then A6000.
  - Their logs show steady learning: v4's loss went from 1.16 to 0.05 over 2 epochs, and its training
    pick accuracy from 0.68 to 0.99. v6 matched v4 at the same epoch.
  - The DPO runs also learned: v2a on 6000 Ada (0.65 → 0.08) and v3c on L40S (0.22 → 0.05). No
    training log has a NaN or a divergence.
  - A broken forward gives a flat log 2 or NaN. The first-step loss of 1.16 at 68% accuracy fits a
    confident judge that is sometimes wrong.
  - Splitting the model over 4 GPUs also leaves far more memory free than the 2-GPU runs that broke.

## 8. Two-loss arms (Nov 13–14)

Classification is the loss on the pick. Generation is next-token loss on the judge's own right
reasoning. Vector is a contrastive head on the hidden state at `</think>`, scoring the right reasoning
above the wrong one. Formulas: [judge_training_methods.md](judge_training_methods.md) §3. All arms use
the v4 data, holdout and recipe on 4 GPUs, without expandable segments.

| arm | pick (classification) | reasoning loss | epochs | question |
|---|---|---|---|---|
| C0 = v4 | letter, thinking off | none | 2 | baseline (already trained; healthy log, §7) |
| C1 | letter, thinking off | generation, weight 0.25 | 1 (vs v4-e1) | Does a generation loss help a classification judge? |
| C2-0 | letter read after the judge's own reasoning (right and wrong sample) | none | 2 | Does reading the reasoning help? |
| C2-gen | as C2-0 | generation, weight 0.25 | 2 | next-token reasoning loss |
| C2-vec | as C2-0 | vector, weight 1 | 2 | vector reasoning loss |
| C2-both | as C2-0 | generation 0.25 + vector 1 | 2 | both |
| A | none (model frozen) | vector only: probe on frozen states | — | Is the signal already there? |

- **Checks on every run:**
  - before training: forward check (states finite and non-zero, letter mass, repeat, the judge's own
    letter back);
  - during training: stop on non-finite or all-zero states, and on a NaN or exploding loss;
  - before evaluation: merge parity.
  - The new stages passed a smoke test on a tiny random model of the same architecture. The vector
    loss started at log 2, and the head was saved and restored on resume (within 0.2%).
- **Ablations,** only if a core arm beats its baseline: a bounded order-consistency term, a
  noise-robust pick loss.
- **Baseline for the C2 arms** (measured Nov 13, `c2_scores.py` + `c2_eval.py`). The untrained judge
  read the letter after its own stored reasoning on the held-out practice traces: 2,449 traces after
  other-reading pairs are dropped, 466 right/wrong comparisons in mixed ordered pairs.
  - Keep 1.000, overrule 0.000. It always echoes the reasoning, which also confirms the forward pass
    on every one of the 2,843 traces.
  - Pair accuracy 0.752 over 614 ordered pairs (mean P(correct) over the samples).
  - Within-pair AUROC of its confidence in the trace's own verdict: 0.448 [0.38, 0.51]. If anything,
    it is more confident in wrong reasoning.
  - Within-pair AUROC of shorter reasoning: 0.586 [0.52, 0.65], the same as the earlier 0.584.
  - So a C2 arm must overrule wrong reasoning to pick better than the base. To clear the bar of the
    pre-registered probe, it needs within-pair AUROC ≥ 0.65 (and ≥ baseline + 0.05).
- **C1 result (Nov 14).** C1 adds the generation loss to the letter-only judge (1 epoch). It is
  compared with v4-e1, the same recipe without the generation loss:
  - Spider2 round-robin: 290 / 540 against 287. The thinking judge gets 296, and two identical runs
    differ by about 23.
  - BigQuery: 28 / 105 against 28. The thinking judge gets 26.
  - Held-out practice pairs where the untuned judge is mixed: BIRD 79.6% against 68.5% (54 pairs);
    complex 51.7% against 51.7% (58 pairs).
  - So the generation loss helped on held-out BIRD-like pairs, but not on Spider2 or BigQuery. This is
    the same gap between practice data and the benchmark as before.
- **C2 results (Nov 14): no arm reads the reasoning usefully.** Scored on the same held-out traces as
  the baseline above (2,449 after other-reading pairs are dropped; 614 ordered pairs; 466 right/wrong
  comparisons, 213 of them from the Spider2-like sources):

  | | keep | overrule | pair accuracy | within-pair AUROC: pick | vector head | Spider2-like (pick) |
  |---|---|---|---|---|---|---|
  | untrained judge | 1.000 | 0.000 | 0.752 | 0.448 [0.38, 0.51] | — | 0.460 |
  | C2-0 | 0.329 | 0.661 | 0.430 | 0.592 [0.517, 0.656] | — | 0.643 |
  | C2-gen | 0.461 | 0.487 | 0.529 | 0.592 [0.509, 0.679] | — | 0.613 |
  | C2-both | 0.382 | 0.566 | 0.505 | 0.597 [0.548, 0.640] | 0.603 [0.545, 0.655] | 0.629 (head 0.606) |
  | C2-vec | 0.362 | 0.576 | 0.482 | 0.632 [0.550, 0.710] | **0.663** [0.608, 0.717] | 0.660 (head 0.704) |
  | shorter reasoning | | | | 0.586 [0.524, 0.648] | | 0.573 |
  | frozen probe (Stage A) | | | | 0.710 [0.623, 0.799] | | 0.695 |

  - C2-0, C2-gen and C2-both sit at the level of preferring shorter reasoning (0.59–0.60).
  - C2-vec's vector head is the best C2 score: 0.663, and 0.704 on the Spider2-like sources.
    - It clears 0.65, but it is only 0.03 above Stage A's length/hedge baseline on the same traces
      (0.631). The bar asks for 0.05.
    - It is below the frozen probe overall (0.710). On the Spider2-like sources the two are about
      equal (0.704 vs 0.695).
    - So training the model with the contrastive loss did not beat a probe on the frozen model.
  - As pickers all four are near chance: pair accuracy 0.43–0.53, against 0.75 for the untrained
    judge. C2-0 mostly picks against the reasoning it reads, right or wrong.
  - The pre-registration gives a trained head a Spider2 test only if Stage B passes (§6). It did not,
    and the probe, the stronger checker, made Spider2 selection worse. So the C2 line stops here.
  - Every adapter's forward pass is healthy: on the same GPUs, the base model reproduced the judge
    exactly.
  - *Likely reason (not tested).* Each training question appears with both its right and its wrong
    reasoning, and both rows have the same target letter. So the pick can be learned from the question
    alone, without reading the reasoning. Training accuracy reached about 0.65, while on held-out
    questions it is about chance.
  - The vector loss does compare right against wrong reasoning for the same question. Over its last
    training steps it got 64–78% of those comparisons right, but on held-out questions its head scores
    only 0.60.
  - Letter mass at the pick: median 0.43 for C2-0, 0.83 for C2-vec, 0.89 for C2-gen, 0.96 for C2-both.
    The generation loss keeps the output near the base. These scores compare A with B, so they are unaffected, but a
    served judge would need its letters read directly.

## 9. Where the judge still loses, and where training could help (Nov 14)

Offline, from the deployed judge's 4 samples per ordered pair (`diff_cmp`, both halves and BigQuery)
and every stored judge's pools. Scripts and outputs: scratchpad `sel/anatomy/` (`judge_anatomy.py`,
`other_judges.py`, `make_packets.py`, `readings_*.json`).

- **Not noise, order or voting.** Expected correct picks on mixed pools, deployed vs counterfactuals:

  | | pools | deployed | presentation order removed | always its majority answer | + comparisons wrong in all 8 samples fixed |
  |---|---|---|---|---|---|
  | design | 108 | 88.2 | 88.4 | 89.0 | 92.0 |
  | test | 109 | 88.4 | 88.4 | 88.0 | 92.0 |
  | BigQuery | 37 | 22.7 | 22.9 | 24.0 | 27.0 |

  - Unweighted instead of lane-weighted votes: within ±0.8 per stratum. BigQuery comparisons cut to 50
    rows: P(right) 0.71 vs 0.69 for full ones.
  - So the loss comes from comparisons where the judge's majority answer is wrong: 29 on the design
    half (16 questions), 24 on the test half (15 questions), 22 on BigQuery (13 questions).
  - Pools with one correct lane hold 64% (design), 77% (test) and 47% (BigQuery) of the loss.
- **These comparisons are hard for every judge we ran.** Mean P(right) on the 53 Spider2 ones: the
  thinking judges (old prompt, rerun, v1, v2a, v3c) 0.20–0.25; untuned no-think 0.31; JEV 0.34; v4 / v5c
  / v6 0.41–0.45.
  - Except Qwen3.8-27B with `diff_cmp` (Nov 15, §5): 0.60 on the design half and 0.51 on the test half,
    majority right on 28 of the 53; BigQuery 0.47, 10 of 22. A third to a half of its calls on these
    truncate. On the other right-vs-wrong comparisons it answers as well as the 35B or better (0.92–0.95
    vs 0.88–0.93), but loses a few to truncation.
- **What training changed on Spider2, per comparison** (mean P(right) over 455 right-vs-wrong pairs):
  reasoning training v1–v3c 0.78–0.79 vs 0.79–0.80 untuned thinking; letter-only v4–v6 0.77–0.78 vs
  0.73 untuned no-think. The `diff_cmp` prompt: 0.79 → 0.84.
- **The hard practice pairs are largely label noise.** In the sources with a label check, "another fair
  reading" is 41% of the pairs the judge leans wrong on (70 of 172) and 58% of those it always gets
  wrong (44 of 76), against 11% of the pairs it gets right. The check catches about half of doubtful
  labels, and BIRD-Platinum, the largest source, was never checked. So "learn from your mistakes" data
  was about half examples where the judge's answer was defensible.
- **Reading the 29 design-half comparisons** (one reader per packet, gold in view; the test half and
  BigQuery stay unread):

  | cause | comparisons | picks if fixed (sum of single-comparison gains) |
  |---|---|---|
  | misread with the deciding information in its inputs | 12 | 4.8 |
  | held a hard-coded value or SQL style against the right answer | 7 | 3.6 |
  | question honestly allows the other reading, or a label artifact | 4 | 2.3 |
  | same values, different form (a column or label format the gold wants) | 3 | 2.1 |
  | needs data the judge cannot see | 2 | 0.5 |
  | held extra detail against the right answer | 1 | 0.6 |

  - By fix: better reasoning 20 (8.9 picks), a fixed rule 4 (3.0), nothing 3 (1.4), more information
    2 (0.5). 23 of 29 need only general skills; 17 are decidable from the inputs, 10 partly.
  - The recurring errors: judging how the SQL looks instead of what it returns (penalizing hard-coded
    values, preferring "careful" or "standard" SQL), and not checking extra, missing or absurd rows
    against the question (7 extra countries, dropped seasons, an all-zero column, two metrics equal in
    every row). The deployed rules already state most of these; the judge does not apply them.
  - Hard-coding is more common on Spider2: the judge's reason cites it in 13% of right and 20% of
    wrong Spider2 verdicts, against 4% and 11% on the practice pairs.
  - Tooling issues found: the comparison's absolute tolerance (0.01) hides differences between small
    fractions; a comparison keyed on a column that itself differs hides the deciding rows; an 8-row
    preview can hide the right answer's content.
  - Caveat: decidability was judged with the gold in view. The Nov 12 blind reading (a much stronger
    model, no gold) recovered only about +5 design contested pools, so the reachable part is smaller.
- **Reading.** The errors left are mostly general reasoning habits that training could fix in principle,
  but the practice data neither held them often nor labeled them cleanly. Ceiling if every
  better-reasoning comparison were fixed: about +9 picks per half *(estimate, optimistic)*.

## 10. All 204 BigQuery questions (Nov 17)

Rohini's `bigquery_passk_nov2026_17` (branch rohini-platforms): the agent with 4 temperature-0.7 lanes
over all 204 BigQuery questions, where the set used so far has only the 107 questions greedy got wrong.
The analysis plan was written before any judge call (`results/bq17/PLAN.md`). Judges, prompts and
settings are those of §5; the thinking judges have 4 samples per ordered pair.

- **Pools.** 64 all correct, 75 none correct, 40 close calls (1–2 of 4 lanes right), 25 easy (3 of 4).
  The 65 mixed pools hold 506 ordered pairs of distinct results, 310 of them right vs wrong. Candidates
  and results come from the traces; nothing is re-run on BigQuery. The comparison fault described in §5
  was fixed before scoring, and the calls already made on the 126 affected pairs were made again.
- **Scores.** All 204 = the 64 all-correct pools + the mixed pools. Intervals are paired question
  bootstraps over the 65 mixed pools.

  | | all 204 | mixed (65) | vs deployed 35B, mixed | vs majority vote, mixed |
  |---|---|---|---|---|
  | pass@1 / majority vote / pass@4 | 98.0 / 105.2 / 129 | 34.0 / 41.2 / 65 | | |
  | Qwen3.6-35B-A3B, `diff_cmp` (deployed) | 112.3 (55.0%) | 48.3 | | +7.0 [+1.1, +13.1] |
  | Qwen3.6-35B-A3B, old prompt | 113.1 (55.4%) | 49.1 | +0.8 [−2.9, +4.3] | +7.8 [+3.0, +12.8] |
  | Qwen3.8-27B, `diff_cmp` | **115.5 (56.6%)** | 51.5 | +3.3 [−0.9, +7.8] | +10.3 [+4.7, +16.1] |
  | JEV-27B decision | 104.0 (51.0%) | 40.0 | −8.3 [−14.5, −2.0] | −1.2 [−9.5, +7.0] |
  | JEV-27B decision + comparison | 108.0 (52.9%) | 44.0 | −4.3 [−9.3, +0.4] | +2.8 [−5.0, +10.5] |

- **The 27B against the deployed 35B (the plan's primary comparison): ahead, not resolved.**
  - Mixed pools +3.3 [−0.9, +7.8], 19 up / 11 down; close calls +1.4 [−2.5, +5.7], easy +1.9
    [+0.3, +4.1]. The plan's bar for "better on this set" was an interval above 0. On the earlier
    BigQuery set (105 pools) it was +5.6 [+2.1, +9.5].
  - Each 27B sample alone scores 114–118 of 204, each 35B sample 111–114.
  - All three thinking judges beat majority vote on the mixed pools, by 7.0 to 10.3.
- **How far ahead the 27B is depends on its missing verdicts.**
  - 641 of its 2,024 calls (32%) give no verdict, all but one because they reach 8,192 tokens (35B: 21,
    1%); 31% on the earlier set. Median 5,146 tokens per call (35B 3,053).
  - On right-vs-wrong comparisons it answers 70% of calls and is right on 82.7% of those (35B: 98.5%
    and 74.7%). On the 269 comparisons both answered at least once: 80.7% vs 77.6%.
  - It misses on hard comparisons: there the 35B is right 65.7% of the time (150 comparisons),
    elsewhere 83.3% (160).
  - With its missing verdicts on right-vs-wrong comparisons all wrong or all right, it would score 99.5
    or 119.9. Simulated, with each such call decided right with probability f (20 draws): 111.6 at
    f = 0.5, 113.8 at 0.6, 115.9 at 0.7. So with room to finish it stays above the 35B if it gets more
    than about 53% of them right; the 35B gets 66% of the same comparisons right *(simulation, calls
    drawn independently)*.
  - Its losses are not where it truncates: the pools it wins have 47% of their calls without a verdict,
    the pools it loses 39%, level pools 20%.
- **Position.** The 27B is right 82% with the right answer shown first and 83% shown second, and the
  first-shown answer wins both orders in 1% of right-vs-wrong pairs (35B: 12% with `diff_cmp`, 23% with
  the old prompt).
- **`diff_cmp` gives the 35B no gain on BigQuery.**
  - The old prompt is +0.8 [−2.9, +4.3] (close calls −0.7, easy +1.5 [+0.2, +3.3]). The earlier +2.9
    (37 pools, comparisons with the fault) does not replicate.
  - It stays the default: it was adopted on the Spider2 test half with BigQuery allowed to lose up to
    1.5, and here it loses 0.8.
  - It still halves the first-position wins (12% vs 23%) and raises the per-call accuracy on
    right-vs-wrong comparisons (74.7% vs 71.9%), but neither changes which answer wins the pools.
- **JEV's decision mode stays below the 35B.** The comparison adds 4.0 here (40.0 → 44.0 on the mixed
  pools; nothing on the earlier set). JEV favours the answer shown second: right 59% when the
  right answer is shown first, 75% when it is shown second.
- **Checks.** Every arm is complete (4 × 506 calls; JEV 1 × 506), with no retries or client timeouts.
  All three judge jobs were requeued by Slurm after a clean exit and cancelled once their calls were
  checked. babel-p5-16 failed the GPU preflight and is excluded from these jobs.
- **Outputs.** `results/bq17/`: `score_final.txt` (scores, intervals, position and call statistics),
  `vs_majority_final.txt`, `extra_final.txt` (per-sample scores, bounds, per-call accuracy),
  `fcurve_final.txt` (simulation, per-pool truncation), and the scripts that make them.

## 11. Where the judge loses on BigQuery (Nov 18)

The method of §9, on the 65 mixed pools of §10: the deployed judge (35B, `diff_cmp`, 4 samples per
ordered pair) and the other judges of §10. Scripts and outputs: `results/bq17/anatomy/`.

- **Not noise, order or voting.** The deployed judge loses 16.7 of the 65 mixed pools:

  | | close calls (40) | easy (25) | mixed (65) |
  |---|---|---|---|
  | deployed | 25.4 | 22.8 | 48.3 |
  | presentation order removed | 25.6 | 22.5 | 48.1 |
  | always its majority answer | 25.0 | 21.0 | 46.0 |
  | + comparisons wrong in all 8 samples fixed | 31.0 | 21.0 | 52.0 |

  - The loss comes from 35 right-vs-wrong comparisons where its majority answer is wrong (21
    questions), plus 4 it splits evenly. All 39 fixed together: +14.0 picks.
  - Every judge finds them hard. Mean P(right) on the 35: deployed 0.17, old prompt 0.31, JEV 0.27 and
    0.33, the 27B 0.43 (majority right on 12; 40% of its calls on them give no verdict). On the other
    right-vs-wrong comparisons: 0.92, 0.84, 0.78, 0.80 and 0.89.
- **Where in the pools.** By how the 4 lanes agree (mixed pools):

  | lanes per distinct result | pools | majority vote | deployed 35B | 27B | deployed's loss |
  |---|---|---|---|---|---|
  | 1-1-1-1, one right | 14 | 3.5 | 5.8 | 8.2 | 8.2 |
  | 1-1-1-1, two right | 9 | 4.5 | 5.7 | 4.6 | 3.3 |
  | 1-1-1-1, three right | 3 | 2.2 | 2.1 | 3.0 | 0.9 |
  | 2-1-1 or 3-1, largest group right | 29 | 29.0 | 27.1 | 28.3 | 1.9 |
  | 2-1-1 or 3-1, largest group wrong | 6 | 0.0 | 3.8 | 3.4 | 2.2 |
  | 2-2, one right | 4 | 2.0 | 3.8 | 4.0 | 0.2 |

  - Half the loss is in the 14 pools where all four lanes differ and one is right: the deployed judge
    finds it in 41% of them, against 62% on Spider2 (29.2 of 47); the 27B 59%.
  - Overruling a right majority costs 1.9 picks and rescuing a wrong one gains 3.8, so skipping the
    judge when lanes agree would lose.
  - Per comparison, the deployed judge is right in 74.7% of BigQuery's right-vs-wrong calls, against
    about 84% on Spider2.
- **Reading the 39 comparisons** (four readers, gold in view, as in §9; 5 readings checked against the
  packets):

  | cause | comparisons | picks if fixed together | 27B majority right |
  |---|---|---|---|
  | question honestly allows the other reading, or a label artifact | 14 | 6.3 | 0 of 14 |
  | misread with the deciding information in its inputs | 15 | 3.9 | 7 of 15 |
  | held a hard-coded value or SQL style against the right answer | 5 | 1.2 | 5 of 5 |
  | same values, different form (a convention the gold wants) | 3 | 1.0 | 1 of 3 |
  | needs data the judge cannot see | 2 | 0.9 | 0 of 2 |

  - By fix: nothing 16 (7.0 picks), better reasoning 14 (3.7), a fixed rule 7 (1.8), more information
    2 (0.9). So about half of what is left on BigQuery is not a judge error; on the Spider2 design half
    it was 3 of 29.
  - The label problems: in 4 questions the gold files contradict the gold SQL (bq045: the SQL drops the
    station all four files keep; bq397, bq151, bq308). In ga010 the right answer passes only through a
    gold file that checks the channel name alone. In bq035 the two answers differ by 1.6 parts per
    million (two Earth radii) against a 0.01 absolute tolerance. In bq051, bq002, bq208 and bq308 the
    gold takes one of two fair readings (which flag to filter, the week's first day, stations with no
    data, the one-hour boundary), and bq055 wants an absolute difference where the wrong answers give
    the signed one.
  - The 10 comparisons a careful reader could decide from the judge's inputs alone are all ones the 27B
    gets right (bq278 ×3, ga013 ×3, bq087, bq393, ga032, bq268).
  - The recurring errors:
    - Accepting a filter the question does not state: bq278's typed list of the 50 states drops 37 of
      139 rows (Puerto Rico municipalities, Baja California) and was praised as "correctly filters to
      only US states as requested"; bq389's unexplained parameter code. The reverse also happens once
      (bq087: a filter the question implies called "unrequested").
    - Penalizing hard-coded values the results confirm (ga013, bq268, ga032). The deployed judge's
      reason cites hard-coding in 13.6% of its wrong verdicts and 2.5% of its right ones; the 27B's in
      none of its wrong ones.
    - Misreading which quantity or month the question asks for (bq393, bq018, bq424, bq079).
  - Comparison and preview problems were noted in 18 of the 39 (6 harmless): row keys written in
    different styles never line up (bq424 country names, bq055 race labels); columns with different
    names or scales are not paired, or are paired wrongly (ga010, bq055, bq079, bq151, bq278); long and
    wide layouts cannot be aligned (bq389); six significant digits hide a small gap between large
    numbers (bq035); for large results only the rows shown are compared, so rows one side drops are not
    listed (bq278); the 8-row preview cuts exactly the deciding rows (ga013). This fits `diff_cmp`
    helping on Spider2 but not on BigQuery (§10).
  - A prompt rule backfired once: a sample quoted "rows left out that belong make a result wrong" to
    pick the wrong answer in bq208, where the old prompt is right 75% of the time.
  - Order: in 10 of the 39, P(right) differs by 0.5 or more between the two presentation orders, 8 of
    them in favour of the answer shown first.
- **Reading.** On BigQuery the remaining loss splits about evenly between label problems that no judge
  should be expected to fix and reasoning errors with the answer in view, and the 27B fixes the clearest
  of the latter. Rough ceiling for any judge on this set: about 112.3 + 7.0 + 2.7 = 122 of 204
  *(estimate: every comparison that is not a label problem fixed, plus every residual error)*, against
  pass@4 129. This set has now been read, so a fix suggested by it needs another set to be tested on.
- **Scorer notes.** Our port of the Spider2 scorer tries each gold file and skips one that raises an
  error; the official evaluator stops at the first error. They differ on 1 of the 547 questions
  (bq389: one column list for gold files of 3 to 7 columns; ours also accepts its files d and e).
  Readers also found gold SQL that cannot produce its own gold files in 6 questions (bq002, bq045,
  bq151, bq308, bq397, bq424); scoring uses the files, so our numbers are unaffected.

## 12. Prompt changes for BigQuery (Nov 18)

The plan, [bq_judge_improvement_plan.md](bq_judge_improvement_plan.md), was written after the reading
of §11 and before any ablation call, gates included. It tests three cheap levers on the deployed 35B.
Outputs and the running log: `results/bq17/improve/` (`RESULTS.md`).

- **Sets and gates.**
  - Development (DEV): the 65 mixed pools of §10, whose misses were read in §11.
  - Test (TEST-BQ): the 37 mixed pools of the earlier BigQuery set. Primary: the 25 whose question was
    not read in §11. The deployed prompt was judged again in the same session, with the comparisons
    fixed.
  - Gates: on DEV, mixed pools at least +1.0, with the 116 right-vs-wrong comparisons that were not
    read at most 0.02 lower in mean P(right); then TEST-BQ unread at least 0; then Spider2 mixed at
    least −1.5.
- **Variants of `diff_cmp`** (`judge_prompts.py`), each adding one change:
  - `dc_scope`, a rule: a filter or list of allowed values must come from the question or the
    documentation. One they neither state nor imply (a typed-in list, a code the query's author picked,
    dropping rows that look unusual) is a flaw when it changes the result. A filter the question implies
    is required.
  - `dc_lit`, a last step: before answering, drop any reason about how a query is written (hard-coded
    values, typed-in lists, literal dates, style) that changes no value or row.
  - `dc_v2`: both.
- **Scores.** 4 samples per ordered pair, every arm complete, no client timeouts; intervals are paired
  question bootstraps.

  | | DEV mixed (65) | vs deployed | TEST-BQ unread (25) | vs deployed | TEST-BQ all (37) | vs deployed |
  |---|---|---|---|---|---|---|
  | deployed `diff_cmp` | 48.3 | | 17.3 | | 21.4 | |
  | `dc_scope` | 47.8 | −0.4 [−3.2, +2.5] | 19.1 | +1.8 [−0.7, +4.8] | 24.5 | +3.1 [−0.1, +6.6] |
  | `dc_lit` | 46.9 | −1.4 [−4.5, +1.4] | 18.7 | +1.4 [+0.0, +3.0] | 23.6 | +2.2 [+0.3, +4.4] |
  | `dc_v2` | 48.0 | −0.2 [−2.6, +2.5] | 20.1 | +2.7 [+0.6, +5.4] | 24.5 | +3.1 [+0.5, +6.2] |

  - No variant passes the DEV gate, whichever deployed run is the baseline, so none is proposed and
    production stays on `diff_cmp`. The Spider2 no-harm arm, started early for `dc_lit`, was cancelled
    (845 of 5,864 calls made).
  - The deployed prompt judged again on DEV, in the variants' session, scores 49.9: +1.6 [−0.9, +4.1]
    over the stored calls. Two runs of one prompt differ by about this much. Against this rerun the
    variants are −2.0, −3.0 and −1.8; against both deployed runs pooled (8 samples per ordered pair),
    −1.4, −2.3 and −1.2.
  - On TEST-BQ the gain is in close calls (unread pools: +1.7, +1.5, +2.3; easy +0.1, −0.1, +0.4).
- **The two BigQuery sets disagree.** DEV shows no gain (−1.4 to −0.2 against the stored calls, −3.0 to
  −1.8 against the rerun); TEST-BQ shows +1.4 to +2.7 on 25 pools. Per call, accuracy on right-vs-wrong comparisons falls on DEV (74.7% → 72.8–73.3%) and
  rises on TEST-BQ (69.9% → 70.6–71.8%). If anything, DEV favours the variants, since they were written
  after reading its misses.
- **What the rules do.**
  - The scope rule fixes the filter cases it was written for: on bq278 ×3, bq389 and bq087, mean
    P(right) is 0.61 (`dc_scope`) and 0.58 (`dc_v2`), against 0.27 and 0.40 in the two deployed runs;
    bq278's pool goes from 0.12 to 0.95. The largest TEST-BQ gains are of the same kind: bq066
    0.00 → 0.94 ("introduces an unsupported filter on morbidity categories that alters the
    denominator"), bq023 0.21 → 0.95.
  - It also turns the judge against exclusions the question implies. In bq199, dropping returns becomes
    "filters out transactions with negative volumes, which alters the computed averages"; in ga004,
    leaving out users with no pageviews becomes a flaw. Its four largest pool losses on DEV (bq199,
    ga004, bq227, bq327) sum to −1.8.
  - It doubles how often the judge's reason objects to a filter (DEV 66 → 130 of about 1,220
    right-vs-wrong calls; TEST-BQ 53 → 82 of about 700).
  - The last step of `dc_lit` fixes none of its targets (ga013, bq268, ga032: 0.12 → 0.10). The judge
    words the same objection as one that changes the result: "hardcodes dates and ignores the database
    … a static, unrelated result", "a hardcoded list that ignores the rules".
- **A selection effect in the per-comparison measure.** The 39 read and the 116 other comparisons were
  chosen by the stored deployed calls' own P(right), so any fresh run, even of the same prompt, scores
  the 39 higher and the 116 lower. The rerun measures it: the 39 go from 0.204 to 0.266 and the 116 from
  0.930 to 0.910 with the same prompt (a beta-binomial fit to the stored calls predicted 0.250 and
  0.915). The interim reading that every variant raises the targets and lowers the others was mostly
  this. Against the rerun, the variants score 0.224–0.262 on the 39 (no gain) and 0.888–0.902 on the
  116 (0.01–0.02 lower). The mixed-pool scores have no such selection.
- **Comparison tool v3** (`result_compare.py`, version 3 behind a switch).
  - It matches row keys across naming styles, pairs columns by their values with ×100 / ×1000 scale and
    sign, prints enough digits to show a difference, and flags long vs wide layouts.
  - 42 of the 506 DEV ordered pairs get different text (11 pools, 7 of the 22 read questions); only
    those were judged again. Mixed pools +0.1 [−0.4, +0.5].
  - The read comparisons whose text changed move by one or two samples of eight, and none crosses over:
    the judge had already seen these differences and decided them against the question.
- **Rule A** (judge a pair again when its two orders disagree or lack a verdict; offline from the stored
  samples): deployed 35B +0.1 [−1.0, +1.1] at 1.21× the calls; old prompt +0.4; the 27B +0.7
  [+0.1, +1.4] at 1.46×, mostly by asking again where it gave no verdict.
- **Reading.** None of the three cheap levers improves the 35B on BigQuery. A prompt rule moves where
  the judge draws the line more than how well it judges: the scope rule wins the typed-in filters it
  names and loses about as much on exclusions the question implies, so its net effect depends on the mix
  of cases in a set. Both BigQuery sets have now been used, for development or test, so a further prompt
  change has no unused BigQuery set to be tested on. The levers left need a decision (plan, lever 4):
  the 27B with a larger token budget, more preview rows, or a judge that sees all distinct results at
  once.

## 13. BigQuery, second round: what else the judge could see, and how it works through a pair (Nov 18)

The plan, with its gates and two amendments, was written before the calls it covers:
[bq_judge_improvement_plan.md](bq_judge_improvement_plan.md), "Round 2". Outputs and scripts:
`nl2sql-v2/scripts/judge_scoring/pool_losses.py`; `results/bq17/improve/` (`fetch_r2.sh`, `score_r2.py`,
`score_16k.py`, `score_rerun.py`, `r2_movers.py`, `r2_16k_calls.py`, `RESULTS.md`).

- **Where both judges lose, question by question** (bq17's 65 mixed pools; the 35B with both runs pooled,
  8 samples per ordered pair; the 27B, 4 samples; causes from the §11 reading):

  | cause (read questions) | pools | 35B loss | 27B loss |
  |---|---|---|---|
  | question allows the other reading, or a label artifact | 8 | 6.4 | 7.6 |
  | misread with the deciding information in its inputs | 9 | 3.8 | 1.0 |
  | held a hard-coded value or SQL style against the right answer | 3 | 1.1 | 0.0 |
  | needs data the judge cannot see; a convention the gold wants | 2 | 1.9 | 2.0 |
  | not read (round 2 tests on these) | 43 | 2.5 | 2.9 |
  | all | 65 | 15.8 | 13.5 |

  - The 27B fixes most of what better reasoning can fix (misreads 3.8 → 1.0, hard-coding 1.1 → 0), and
    loses more on the label problems (7.6): it rejects, with reasons, answers that only the gold accepts.
  - What a judge could still gain is about 7 picks for the 35B and about 4 for the 27B *(estimate: every
    loss outside the label, hidden-data and convention rows)*.
  - The 27B's own misses are mostly calls without a verdict: of its 36 right-vs-wrong comparisons with a
    wrong majority or no verdict, 24 are §11's, and 6 of the other 12 lack a verdict in 6 to 8 of 8 calls.
- **What else the judge could be given** (offline, no GPU):
  - The agent's output-shape rubric: on the 21 missed comparisons that have one, it separates the right
    answer from the wrong one once (bq268, which the 27B already gets right).
  - Whether an answer was submitted or taken at the step limit: every miss is between two submitted
    answers (or two step-limit ones); where the wrong answer is a step-limit one (14 comparisons), both
    judges are right.
  - The doc: the GA360 doc (35,736 characters, bq001–bq010) defines the nested fields only after the
    8,000 characters the judge sees (`productRevenue` "multiplied by 10^6" at character 28,057), and the
    GA360 schema dump lists only top-level fields. No SQLite doc reaches 8,000 characters.
  - The schema: 61 of 204 dumps are longer than the 40,000 characters shown (up to 56,963), in 20 of the
    65 mixed pools. Both judges are weaker there (35B 0.68 vs 0.79 per pool, 27B 0.72 vs 0.83), mostly
    because §11's label problems sit there.
  - Not given: how many lanes gave each result (the judge would lean to the majority, and on BigQuery
    rescuing a wrong majority gains 3.8 picks against 1.9 for overruling a right one), and facts from the
    answer key.
- **Variants** (`judge_prompts.py`):
  - `dc_spec` (35B): first a short specification from the question and the doc alone, then `diff_cmp`'s
    steps decided against it. For misreading which quantity, period or rows the question asks for.
  - `dc_rf` (35B): both results and the comparison come before the SQL; the judge says where the results
    disagree and uses the SQL only to explain each disagreement. For holding how the SQL looks against
    a right result.
  - `dc_full` (35B): `diff_cmp` with the doc and schema uncut (up to 40,000 and 60,000 characters), so
    the judge sees what the agent saw. Its prompt differs from `diff_cmp`'s in 26 of the 68 test pools.
  - `dc_brief` (27B): `diff_cmp` plus an instruction to keep the reasoning short.
  - The 27B with `diff_cmp` and a 16,384-token reply budget instead of 8,192.
- **Sets and gate.** TEST: the 68 mixed pools whose question was not read (bq17 43, earlier set 25).
  READ: the other 34. A 35B variant needed TEST at least +2.0 with its 98.3% interval above 0, and READ
  at least −1.0. Baselines: the deployed 35B with `diff_cmp`, bq17 both runs pooled (8 samples per
  ordered pair), earlier set the Nov 18 morning session (4 samples).
- **35B results.** 4 samples per ordered pair, every arm complete; no verdict in 0.3–2.7% of calls.

  | | TEST (68) | vs deployed [98.3%] | bq17 / earlier set | READ (34) | vs deployed [98.3%] |
  |---|---|---|---|---|---|
  | deployed `diff_cmp` | 57.8 | | | 12.8 | |
  | `dc_spec` | 59.3 | +1.5 [−1.5, +4.7] | −1.1 / +2.6 | 13.7 | +0.9 [−1.5, +3.7] |
  | `dc_rf` | 58.7 | +0.9 [−3.1, +4.9] | −1.5 / +2.4 | 13.3 | +0.5 [−1.9, +3.1] |
  | `dc_full` | 59.5 | +1.7 [−1.2, +5.3] | −0.7 / +2.4 | 13.2 | +0.4 [−1.3, +2.2] |

  - No variant passes, so none is proposed, no Spider2 run follows, and production stays on `diff_cmp`.
  - The two sets disagree again: every variant loses on bq17's 43 test pools and gains on the earlier
    set's 25. On bq17's 43, two runs of `diff_cmp` itself differ by −1.3 [−2.9, −0.1]: a same-prompt
    difference whose interval leaves out zero, so the question bootstrap understates how far two runs
    differ.
  - `dc_full` has its own control: in 42 test pools its prompt is the same as `diff_cmp`'s, and there it
    scores −0.3 (bq17, 28 pools) and +0.8 (earlier set, 14 pools), which is run-to-run spread. In the 26
    where it shows more doc or schema: −0.4 and +1.6 (schema lengths read from bq17's traces for both
    sets).
  - The same pools move under every variant. On the earlier set, against the morning session, bq066
    (0.00 → 0.56, 0.89, 1.00), bq407 (0.30 → 0.72, 0.82, 0.61) and bq123 (0.50 → 1.00, 1.00, 0.75) gain
    under all three, as bq066 and bq023 did under round 1's rules; on bq17, ga004 (leaving out users
    with no pageviews is right) loses under all three (0.55 → 0.00, 0.00, 0.12).
  - GA360, `dc_full`'s own target: with the field definitions in view, bq002 rises (bq17 0.15 → 0.27,
    earlier set 0.38 → 0.50) and bq004 falls (0.92 → 0.75); bq001 and bq010 stay at 1.00.
  - The deployed prompt judged again on the earlier set (amendment 2) scores +1.6 [+0.3, +3.2] over the
    morning session on the 25 unread pools (bq066 0.00 → 0.51, bq123 0.50 → 1.00): the morning baseline
    was a low draw, and for the second time the bootstrap leaves out zero for an unchanged prompt. With
    both runs pooled on each set (8 samples per ordered pair), round 2's variants score +0.6 [−2.2, +3.2],
    −0.1 [−4.0, +3.6] and +0.7 [−1.7, +3.5] on TEST, and round 1's (§12) +0.8, +0.5 and +1.8 on the
    earlier set's 25. A few pools still move beyond both runs of the deployed prompt (bq023 0.12–0.21 vs
    0.69–0.95; bq328 0.25–0.28 vs 0.56–0.75), and losses elsewhere offset them.
- **27B results** (bq17, 506 ordered pairs per sample; against its Nov 17 calls at 8,192 tokens, which
  have no verdict in 31.7% of calls and are right in 82.7% of the answered right-vs-wrong ones):
  - `dc_brief` failed its pilot bar on samples 2 and 3 (samples 0 and 1 were slowed by preemption and
    stopped): no verdict 21.9% (the bar wanted a fall of 10 points to 21.7% or less) and 80.8% right on
    answered right-vs-wrong calls. On those two samples it picks 114.8 of 204 against 115.5 (−0.7
    [−2.8, +1.0] on the 65 mixed pools).
  - `diff_cmp` with 16,384 tokens (samples 0, 2 and 3; sample 0 ran without a preemption; sample 1,
    preempted five times, was cancelled and is left out): calls without a verdict fall from 31.7% to 7.8%, and accuracy
    on answered right-vs-wrong calls stays close (80.2% vs 82.7%). Per right-vs-wrong call, P(right)
    with a missing verdict counted 0.5 rises from 0.729 to 0.781: comparisons the 8,192 budget always
    cut off are now right 0.667 of the time, those it never cut stay at 0.87. In the read questions,
    which hold the hard comparisons, it moves only from 0.526 to 0.551.
  - Picks do not follow: 114.0 of 204 on the three samples against 115.5 (−1.6 [−4.2, +0.7] on the 65
    mixed pools), and 116.0 for sample 0 alone (+0.5 [−3.7, +4.4]). Single samples of the 8,192 run
    score 114 to 118.
  - Why: a missing verdict counts half for each side, so it leaves the larger group's head start in place,
    and truncation deferred to the majority. Where the majority is right and the 27B, once it finishes,
    decides wrong, the pool falls: bq389 0.81 → 0.15, bq424 0.75 → 0.21, bq103 0.77 → 0.33, bq002 0.64 →
    0.26, ga004 0.44 → 0.00. Where the right answer is a single lane, finishing helps: bq055 0.03 → 0.36,
    bq445 0.75 → 1.00, bq066 0.80 → 1.00. The §10 simulation put break-even at 53% of the cut calls right
    because it let each call go right or wrong on its own; the errors cluster by question instead. In
    bq424 the 27B picks the other debt indicator in 6 of its 7 answers (5 of 6 at 8,192), and in bq389
    it accepts the unexplained parameter-code filter in 4 of 9, the 35B's error of §11.
- **Reading.** Six prompt variants over two rounds change the 35B on BigQuery by no more than two runs of
  one prompt differ, once each baseline has 8 samples per ordered pair. The 27B with room to finish
  answers nearly every comparison but picks no better, because its remaining errors sit in the same hard
  questions. Neither prompt changes nor a larger token budget improves BigQuery selection measurably;
  production stays on the 35B with `diff_cmp`. What is left is mostly §11's label problems and misreads
  of hard questions, which no round has moved.
- **Method notes.** Two same-prompt reruns (bq17 43 pools: −1.3 [−2.9, −0.1]; earlier set 25 pools: +1.6
  [+0.3, +3.2]) show that a 4-sample baseline can be off by 1.5 picks on a few dozen pools and that the
  question bootstrap does not cover it; a pass bar needs a margin above the bootstrap and a baseline of
  more than one run. On preemptible GPUs, calls in flight at a preemption are drawn again; the start log
  (`calls_<variant>.starts.jsonl`) counts them (27B 16,384 sample 2: 79 of 506; sample 1, cancelled:
  at least 251 of 384).

## 14. Round 3 and the production rule (Nov 18–19)

**Round 3** (35B only; plan, gate and full results in [bq_judge_improvement_plan.md](bq_judge_improvement_plan.md),
"Round 3"). Dataset notes from each BigQuery dataset's official documentation (`dc_facts`) and a listwise judge
(all results of a question in one call) both fail the gate on the 102 mixed BigQuery pools: +2.2 [−2.6, +7.2] and
+0.8 [−4.5, +6.3] (97.5%). The notes fix the questions whose deciding fact is documented (bq356, bq051) and lose
about as much elsewhere. Asking every pair twice and applying the superset rule is the only change that is
positive on both BigQuery sets and on SQLite.

**Adopted on Nov 19** (the user's decision): `select_answer.py` now judges every ordered pair twice (`--votes 2`)
and then applies the superset rule (a result that holds every column of the pick's result with the same rows
replaces it; the widest such result). `--votes 1 --no-superset-rule` gives the earlier production.
`selection_eval.py score` scores the new production as `NAME@U@V2`, exactly (each ordered pair's vote is the mean
of 2 of its samples, drawn without replacement); it gives the same totals as round 3's Monte Carlo scripts.
The calls of one question now go out at once (`--workers`, default 16). Checks: with a fake judge, the call count
(two per ordered pair), the superset upgrade, `--votes 1 --no-superset-rule` reproducing the old picks, and 12 calls
in 0.4 s instead of 3.7 s with the same pick; with the served 35B (`slurm/prod_smoke.slurm`, 3 SQLite questions),
12, 12 and 4 calls, none failed, all 3 picks right (majority vote got 2). Across
the eval sets, 398 pairs of results stand in the superset relation; the contained result is right and the wider one
wrong in none of them, and the reverse in 36.

From the stored samples (old = one call per ordered pair, new = ask twice + superset rule, same samples; 95%
paired question bootstrap on the mixed pools; `nl2sql-v2/scripts/score_production_rule.py`):

| set | old | new | new − old |
|---|---|---|---|
| BigQuery bq17 (of 204) | 113.2 (55.5%) | 114.7 (56.2%) | +1.5 [+0.1, +3.0] |
| bq17, strict corrected labels | 114.9 (56.3%) | 116.7 (57.2%) | +1.7 [+0.4, +3.1] |
| bq17, lenient corrected labels | 118.8 (58.3%) | 120.5 (59.1%) | +1.6 [+0.3, +3.2] |
| BigQuery earlier set (of 105) | 27.7 (26.4%) | 28.2 (26.8%) | +0.4 [−0.7, +1.5] |
| SQLite q36rg (of 135) | 85.6 (63.4%) | 87.2 (64.6%) | +1.6 [−0.1, +3.8] |
| SQLite q36e | 82.8 (61.4%) | 83.3 (61.7%) | +0.5 [−1.2, +2.6] |
| SQLite q36x | 82.8 (61.3%) | 85.5 (63.3%) | +2.7 [+0.4, +5.7] |

The two BigQuery sets and q36rg (part of the 540 SQLite pools) chose the rule; q36e and q36x did not.

**Check on fresh samples (written before any call, Nov 19).** The rule is measured again on new samples: 4 fresh
`diff_cmp` samples per ordered pair (35B, thinking, 8,192 tokens, the deployed comparison caches) on bq17 (506
ordered pairs), the earlier BigQuery set (280), q36rg (294), q36e (270) and q36x (322): 6,688 calls on preemptible
GPUs (`judge_variants.slurm`, three sessions). Measure: old and new production on the same fresh samples, per set,
with the 95% paired question bootstrap; bq17 also under the audit's strict and lenient labels. Production stays
adopted either way. The check fails if the new rule is below the old one summed over the five sets' mixed pools;
the decision then goes back to the user. Calls redrawn after a preemption are counted from the starts logs.

**Fresh-sample result (Nov 19): the check passes.** The new rule gains on the fresh samples as it did on the stored
ones, and is below the old rule on no set. No session was preempted (no redrawn call); 1–2% of calls ended without a
verdict, as before.

| set | fresh: old → new | new − old (95%) | stored: new − old | all 8 samples: old → new |
|---|---|---|---|---|
| BigQuery bq17 (of 204) | 111.3 → 113.2 | +1.9 [+0.2, +3.9] | +1.5 | 112.6 → 114.2 (56.0%) |
| BigQuery earlier set (of 105) | 28.3 → 28.5 | +0.2 [−0.8, +1.4] | +0.4 | 28.1 → 28.4 |
| SQLite q36rg (of 135) | 85.0 → 86.4 | +1.4 [−0.1, +3.1] | +1.6 | 85.3 → 86.5 (64.1%) |
| SQLite q36e | 83.4 → 83.4 | 0.0 [−1.5, +1.5] | +0.5 | 83.2 → 83.3 (61.7%) |
| SQLite q36x | 83.1 → 85.1 | +2.1 [+0.4, +4.6] | +2.7 | 83.1 → 85.1 (63.1%) |
| five sets' mixed pools | | **+5.6 [+1.5, +10.6]** | +6.7 | +5.3 [+1.1, +10.9] |

(Stored samples: 8 per ordered pair on BigQuery, 4 on SQLite; fresh: 4; "all" pools both.) The one-call baseline moves
by up to 1.9 between runs of the same prompt (bq17 113.2 stored, 111.3 fresh), as earlier reruns did; the rule's gain
is steadier than the baseline itself.

**Full audit of the 204 BigQuery labels (Nov 19;
[report](../nl2sql-v2/reports/Spider2%20Lite%20BigQuery%20full%20label%20audit.md)).** The Nov 18 audit read only the
13 questions where the judges lost, so its corrections could only help the judges. Auditors (Claude agents, one
written protocol, evidence packets built from local files, no BigQuery runs) read the other 191: 131 labels right, 16
golds wrong, 22 scoring defects, 19 with a second fair reading, 3 unclear. A second auditor re-checked all 34 strict
changes and rejected 6. With the 13 from Nov 18, strict corrections change 34 questions (68 answers become right, 22
stop counting as right), and lenient ones 59. The 23 questions that become mixed only under corrected labels were
judged on Nov 19 with the production settings (776 calls). bq17, every judge sample:

| correct of 204 | official | strict | strict, no drift | lenient |
|---|---|---|---|---|
| pass@1 / majority | 98.0 / 105.2 | 109.2 / 117.3 | 106.0 / 114.1 | 123.8 / 133.3 |
| 35B, one call per pair | 112.6 | 126.1 | 122.1 | 145.9 |
| **35B, production** | **114.2 (56.0%)** | **125.9 (61.7%)** | **121.9 (59.8%)** | **146.0 (71.6%)** |
| pass@4 | 129 | 141 | 137 | 157 |

The judge keeps its lead over majority vote (+9.0, +8.6, +7.8, +12.7), but the production rule's gain disappears with
corrected labels (−0.1 [−2.5, +1.8] strict): its official gain sits in questions whose labels the audit changed
(ga004 +0.5, bq199 +0.3), and in bq161 the superset rule picks a wider result whose extra column happens to hold the
gold value while its actual answer differs (−0.9 under strict labels). The superset rule is safe for the official
scorer, not necessarily for the substance of an answer. The 27B has no samples on the 23 newly mixed questions, so it
is not scored under the corrected labels.

**bf16 judge test (written before any call, Nov 19).** The same model at full precision instead of AWQ 4-bit:
`Qwen/Qwen3.6-35B-A3B` in bf16, one vLLM engine over two GPUs (`judge_variants.slurm` with `MODEL` and `TP=2`; a GPU
preflight and an obvious-pair smoke test before any call). Everything else as in the fresh AWQ check above: the same
vLLM build and flags, `diff_cmp`, thinking, temperature 0.6, 8,192 tokens, the same comparison caches, 4 samples per
ordered pair on the same five sets. Measure: the production rule (`@U@V2`) on the same pools, bf16 minus the fresh
AWQ samples. Pass: on both BigQuery sets' mixed pools (102) at least +2.0 with the 97.5% paired question bootstrap
above zero, and on the SQLite run sets' mixed pools (146) not below −1.5. One-call numbers and call health (no
verdict, truncation, tokens) are reported alongside. If it passes, a bf16 judge needs two 48 GB GPUs (or one
80 GB GPU) per server instead of one, with the same active parameters per token.

**bf16 result (Nov 19): the test fails.** Fresh samples, 4 per ordered pair for each model; production rule:

| set | AWQ | bf16 | bf16 − AWQ |
|---|---|---|---|
| BigQuery bq17 (of 204) | 113.2 | 114.2 | +1.0 |
| BigQuery earlier set (of 105) | 28.5 | 30.4 | +1.9 |
| SQLite q36rg / q36e / q36x (of 135) | 86.4 / 83.4 / 85.1 | 86.9 / 84.1 / 83.1 | +0.5 / +0.7 / −2.0 |

On BigQuery's mixed pools bf16 gains +2.8 [−0.7, +7.0] (97.5%): the point clears +2.0 but the interval includes zero.
On SQLite's it loses −0.9 [−4.4, +2.4], inside the −1.5 allowance. With one call per pair: +2.5 [−0.9, +6.2] and +0.2.
The fresh AWQ draw on bq17 came out low, and against every AWQ sample (12 per pair on bq17) bf16 gains +2.0
[−0.8, +4.9] on BigQuery (0.0 on bq17 itself) and −0.8 on SQLite. bf16 leaves fewer bq17 calls without a verdict (12
against 24); elsewhere the two are alike, and neither session was preempted. Production stays on the AWQ 35B, which
needs one GPU per server instead of two.

## 15. Pass@8: eight runs per question (Nov 26)

**Question.** With 8 runs per question instead of 4, more questions have a right answer somewhere, but the judge
also has to beat more wrong answers. Does the judge turn the extra runs into correct picks, and where does it go
wrong?

**Setup.** The production judge from §14, unchanged: the 35B AWQ with thinking, `diff_cmp`, 8,192 tokens, temperature
0.6, every ordered pair asked twice, superset rule (`35B_dc@U@V2`). Selection works as with 4 runs. Runs with equal
results form one answer, and every pair of answers is judged in both orders. An answer scores (its runs − 1), plus,
for each rival, the rival's runs times the share of calls it wins. The top score wins (ties: more runs, then lower
index), and then the superset rule applies. With 8 runs a question can have up to 28 answer pairs instead of 6. For
evaluation we collect 4 samples per ordered pair (production asks twice) and report exp1, the exact expected accuracy
over draws of the production votes.

| run set | runs | judge calls | status |
|---|---|---|---|
| SQLite `q36ex8` | q36e + q36x (Sandeep, Nov 13; one configuration run twice) | 4,488 (1,122 ordered pairs) | done (Nov 26, Babel preempt; one preemption, resumed) |
| SQLite `q36fe8` | q36e + q36f (Julie, Nov 25: the presentation-loss arm; 58.3% pass@1 under the official scorer) | 4,656 (1,164 ordered pairs) | done (Nov 26; the unread test set of the plan below) |
| BigQuery `bigquery_pass8` | 8 lanes (Rohini, Nov 24; the bq17 configuration) | 6,536 (1,634 ordered pairs) | done (Nov 26) |

Lanes 0–3 are q36e in both SQLite sets. A 4-run score is computed from the 8-run pool's own samples
(`subpool_scores.py`). This is exact, because every pair among the 4 runs' answers is judged in the 8-run pool. Julie's
q36f has no answer for local356 in any lane (134 episodes per lane), so the pool counts it as no answer, as her own
scoring does. About 1% of calls ended without a verdict on both finished or near-finished runs, as before.

### SQLite q36ex8: results

| correct of 135 | pass@1 | majority | **production** | one call per pair | pass@K |
|---|---|---|---|---|---|
| 8 runs (q36e + q36x) | 70.3 (52.0%) | 80.7 (59.8%) | **86.0 (63.7%)** | 84.0 | 98 (72.6%) |
| q36e, 4 runs (Nov 19 samples) | 72.5 | 78.5 | 83.4 (61.8%) | 83.4 | 92 |
| q36x, 4 runs (Nov 19 samples) | 67.5 | 75.2 | 85.1 (63.0%) | 83.1 | 91 |
| mean of the 70 four-run subsets (same samples) | 70.2 | 76.3 | 84.0 (62.2%) | 82.2 | 92.2 |

8 runs minus 4, production rule, paired by question (95% bootstrap):
- against the mean four-run subset from the same samples: +2.0 [−0.8, +4.9];
- against q36e and q36x from the Nov 19 samples: +2.6 [−2.5, +7.9] and +0.9 [−4.4, +6.0].

The gain is not resolved. The extra runs add 6 reachable questions (92 → 98), but the judge converts only about 2 of
them, while the deployed calls grow from 1,443 to 4,676 per 135 questions.

**Selection rules (`rules8.py`, offline from the same samples; calls counted as the deployed pipeline makes them).**

| rule | correct of 135 | calls per question |
|---|---|---|
| majority vote, no judge | 80.7 | 0 |
| production | 86.0 | 34.6 |
| ask once (one call per ordered pair, superset rule kept) | 85.9 | 17.3 |
| production without the superset rule | 84.1 | 34.6 |
| unweighted (each answer counts once; runs only break ties) | 86.4 | 34.6 |
| only the 2 / 3 / 4 answers most runs gave | 83.1 / 83.5 / 83.7 | 3.6 / 9.2 / 16.0 |
| skip the judge when ≥5 / ≥7 runs agree | 85.3 / 85.4 | 31.3 / 34.2 |
| production on 6 / 4 / 2 of the 8 runs (mean over subsets) | 85.0 / 84.0 / 79.9 | 21.6 / 10.7 / 2.6 |

Asking once costs 0.1 and halves the calls. The superset rule is worth +1.9. Keeping only the most common answers loses
2.3–2.9; on bq17 the top-3 version had gained +2.6, and that hint does not hold here. Skipping the judge when most runs
agree also loses. These are what-ifs on one sample set, not tests.

### SQLite q36ex8: where the judge goes wrong

Method:
- `anatomy8.py` computes counterfactuals, run patterns and pair features over all 272 right-vs-wrong pairs.
- Five Claude readers then read the 55 pairs the judge leans wrong on or splits (P(right) ≤ 0.5; 28 questions),
  following a fixed brief (`READER_BRIEF.md`) and running no SQL.
- Each question has one packet: the question, the reference document, the gold files and scorer settings, known label
  issues, both candidates' SQL and previews, the comparison the judge saw, and judge samples choosing each side.
- Official labels throughout.

**The loss.**
- The judge gets 55.0 of the 67 mixed pools: 6.8 of 14 contested and 48.2 of 53 easy.
- It wins where a wrong answer has more runs. It rescues 3.6 of the 7 pools with a single right run, and all 3 pools
  where 3–4 right runs are outnumbered.
- It loses 4.1 where 5–7 runs agree on the right answer: 34.9 of 39, against 39 for majority vote. Four questions are
  overturned almost every time: local041, local049, local170, local275. The judge is still +5.3 over majority overall.
- Removing order effects changes nothing on average (54.7). Fixing only the 15 always-wrong pairs adds +4.0, and fixing
  every pair it leans wrong on or splits adds +11.0.

**Causes** (readers' main cause per pair; joint = picks gained if every pair in the group were always right):

| cause | pairs (questions) | joint picks |
|---|---|---|
| misread what is in its inputs | 12 (10) | **4.6** |
| gold label doubtful or an artifact | 14 (5) | 2.4 |
| held a hard-coded value or SQL style against the right answer | 17 (8) | 1.0 |
| gold format convention (rounding) | 2 (2) | 1.0 |
| needs data it cannot see | 3 (3) | 0.9 |
| penalised extra columns | 7 (6) | 0.0 (the superset rule already fixes these) |

Decidable from the judge's own inputs: 19 pairs (4.6 picks). Fix would help other questions too: 40 pairs (7.6).

**Habits.**
1. **It judges the SQL before asking why the results differ.** It praises "robust", "cleaner" or "deterministic" SQL
   and misses result differences that are in plain view:
   - local360: an inner join drops sessions with zero events, so the minimum is 2. The right answer's preview shows a
     count of 0.
   - local170: the wrong query never requires a female cohort, so it admits 3 extra states. The judge blamed the right
     query's `term_number = 0`.
   - local201: the anagram search keeps only words starting with "r" before grouping, so 9 of 10 words differ.
   - local330: the wrong answer splits `/detail` 8 and `/detail/` 7 into two rows. The judge called merging them
     "unwarranted".
   - local275: the wrong answer's own flag column says NO in every visible row.
2. **Hard-coding and generality bias** appears in 17 pairs but costs 1.0, because the right answer usually wins the
   round-robin anyway. The exception is local049: all 8 samples rejected `industry = 'Fintech'` without checking that
   it is the top industry.
3. **Format.** In local041 all 8 samples chose 78.1 over 78.1473, though the question asks for no rounding. Some said
   the rounded answer has "no unnecessary extra columns", against the prompt's own rule.
4. **Position.** P(right) is 0.84 with the right answer shown first and 0.77 shown second. Five pairs (local141,
   local060, local056, local029, local297) always go to the first-shown answer. Over both orders this cancels on
   average.
5. **Labels.**
   - local220 (6 pairs): the same players and counts, failing only on a free-text label (`highest_wins` against the
     gold's spellings).
   - local130: the answer lacks a Grade column the question does not ask for, but the scorer needs.
   - local029: an open GitHub issue reports this gold as wrong.
   - local056: signed against absolute change; both are fair readings.
   - local008: career against single-season totals.

**Tooling.** Readers flagged the computed comparison in 26 of 55 pairs:
- rows keyed on a value column (local141, local156);
- differently named columns left unpaired (local075, where 711 against 0 was never shown side by side; local330,
  "No columns could be paired");
- months written `2020-01` against `2020-01-01`, giving 0 shared keys (local074);
- an absolute tolerance of 0.01, too loose for shares (local060);
- 0 treated as equal to an empty string (local360);
- noise lines on single-row results (local020).

There is also a pool-building bug. When a submitted run joins a group first formed by a fallback run, the group's SQL
is replaced but its preview is not (`judge_pools.py:133`, `bq_judge_pools.py:214`). The judge then sees one run's SQL
with another run's output. This hit 4 of 556 groups (local007, local066, local098, local354) and is not fixed yet.

**Against earlier analyses.** It is the same main habit as Nov 14 (§9, where 20 of 29 misses were general habits:
SQL looks over results). Unlike BigQuery on Nov 18 (§11), where about half the loss was label problems, misreads
dominate here (4.6 of 11) and labels are a smaller share (2.4).

### BigQuery bigquery_pass8: results

204 pools: contested 22, easy 58, all correct 56, none correct 68. 55 questions are right in all 8 runs. The 8 lanes
are independent: identical SQL between two lanes occurs on only 1–7 of 204 questions. Judged Nov 26 on Babel preempt
(6,536 calls, 1.4% without a verdict, no client timeouts). The job was preempted after the last call, and the requeued
copy was cancelled. Official labels only: our audit's corrected labels (§14) cover the bq17 answers, not these runs.

| correct of 204 | pass@1 | majority | **production** | one call per pair | pass@K |
|---|---|---|---|---|---|
| 8 runs | 98.5 (48.3%) | 110.2 (54.0%) | **116.1 (56.9%)** | 116.0 | 136 (66.7%) |
| lanes 1–4 | 96.5 | 102.0 | 109.9 | 109.4 | 124 |
| lanes 5–8 | 100.5 | 108.3 | 115.5 | 115.9 | 125 |
| mean of the 70 four-run subsets (same samples) | 98.5 | 104.5 | 113.9 (55.8%) | 113.4 | 126.3 |
| bq17 (Nov 17, a different 4-run draw of the same configuration; §14) | 98.0 | 105.2 | 114.2 (56.0%) | 112.6 | 129 |

8 runs minus the mean four-run subset, production, paired by question (95% bootstrap): +2.1 [−1.4, +5.8]. With one
call per pair: +2.6 [−0.7, +6.1]. Neither is resolved, and the size matches SQLite (+2.0). The two halves of this
run differ by 5.6 under the same judge (109.9 against 115.5), which shows how much one 4-run draw moves. The extra
runs add about 10 reachable questions (126.3 → 136), and the judge converts about 2.

**Selection rules (`rules8.py`).**

| rule | correct of 204 | calls per question |
|---|---|---|
| majority vote, no judge | 110.2 | 0 |
| production | 116.1 | 36.2 |
| ask once | 116.0 | 18.1 |
| production without the superset rule | 116.1 | 36.2 |
| unweighted | 116.2 | 36.2 |
| only the 2 / 3 / 4 answers most runs gave | 114.8 / 113.9 / 114.5 | 3.5 / 9.4 / 15.8 |
| skip the judge when ≥5 / ≥7 runs agree | 114.9 / 116.3 | 33.2 / 35.9 |
| production on 6 / 4 / 2 of the 8 runs (mean over subsets) | 115.7 / 113.9 / 108.3 | 22.1 / 10.7 / 2.5 |

The pattern is the same as SQLite. Asking once is free (−0.1) and halves the calls; pruning to the most common answers
loses (−1.3 to −2.2). Here the superset rule does nothing, because only 3 right-vs-wrong pairs have one result
containing the other.

**Where the judge loses (`anatomy8.py`, before the readers).**
- The judge gets 60.1 of the 80 mixed pools: 11.2 of 22 contested and 48.8 of 58 easy.
- Removing order effects or inconsistency changes nothing on average (59.7, 60.0). Fixing the 29 always-wrong pairs
  adds +6.9, and fixing every pair it leans wrong on or splits (85 pairs, 37 questions) adds +19.9.
- As on SQLite, it rescues pools where a wrong answer has more runs: 5.2 of 12 with a single right run, 4.1 of 5 with
  two.
- It overturns right majorities: 4.8 lost where 5–7 runs agree on the right answer (35.2 of 40), and 3.3 where 3–4 do
  (7.7 of 11). It is still +5.9 over majority overall.
- bq391 and ga012 (6–7 right runs) are lost every time. bq053 alone has 6 wrong-leaning pairs, worth 2.6 picks.
- P(right) is 0.80 with the right answer shown first and 0.76 shown second.

### BigQuery bigquery_pass8: where the judge goes wrong

Seven Claude readers read the 85 pairs the judge leans wrong on or splits (37 questions). The method is as for
SQLite, and the packets also carry our Nov 19–20 audit verdict for each question.

| cause | pairs (questions) | joint picks |
|---|---|---|
| **gold label doubtful or an artifact** | 38 (19) | **9.5** |
| misread what is in its inputs | 33 (16) | 7.2 |
| needs data it cannot see | 2 (2) | 1.1 |
| held a hard-coded value or SQL style against the right answer | 11 (7) | 1.0 |
| penalised extra columns | 1 (1) | 0.0 |

All 85 fixed together give +19.7. Decidable from the judge's inputs: 25 pairs (4.7 picks), partly 31 (8.8), not 29
(6.9). As on Nov 18 (§11, about half of 16.7), **about half of the judge's BigQuery loss is label problems**, which no
judge should be expected to fix.

**Labels.**
- bq055 (5 pairs): the gold files accept only certain combinations of sign, scale and rounding, so answers with the
  right races and values fail.
- bq308 (5 pairs): the one-second boundary, which the audit counts as a second fair reading.
- bq366 (4 pairs): a per-period threshold that the gold SQL itself uses.
- bq208 (3 pairs): stations with zero observations, which the question allows.
- bq053 (3 pairs): sign flips, where both readings are fair.
- bq035: the "wrong" answer is the gold SQL's own distance call. It fails because the two gold files use different
  Earth radii.
- bq419: the gold pools state labels, and the officially wrong answer is closer to right.
- Also bq161, ga019, bq393, bq397, bq278, bq103, bq220, bq461, bq002, bq047, bq186, bq023.

**Misreads in plain view.**
- bq137: every zip's population is doubled, because the wrong answers add the age-bracket rows to the all-ages rows.
  In one pair the comparison showed exactly 2x on 6 of 6 zips, and the judge called the right answer "halving" the
  totals.
- bq053: an inner join drops a colour and turns another negative.
- bq391: a filter on "active" that the question never asks for (P(right) 0.00).
- bq079: it accepted 323M timberland acres for Georgia, a state of about 37M acres.
- bq045: a join on `usaf` alone counts days twice.
- bq102: a check looks only at the first element of an array.
- bq356: it rewarded an unrequested exclusion of placeholder station IDs.
- bq424 (6 pairs): it read the World Bank code for repayments as debt owed, and never picked the right answer when it
  was shown second. The right side passes only through gold file d.

**Style.**
- bq113: it rejected a hard-coded county that the other candidate's own ranking puts first with identical numbers.
- ga012: the hard-coded answer matched on all 13 shared rows.
- bq124: it praised a "precise" code that means chronic sinusitis, not diabetes.

**The common habit.** As on SQLite, the judge argues from how careful the SQL looks (safeguards, "canonical" tables,
narrowing filters described as "more thorough") and does not trace differences in values or row counts back to
their cause. It also reads the row count in whichever direction suits the answer it already prefers.

**Tooling.** Readers flagged the comparison or the inputs in 41 of 85 pairs:
- a key on the wrong column (polygon, median income);
- exact string keys: long against short country names, trailing spaces, "Black" against "Black or African American";
- previews sorted differently, leaving 0 shared keys;
- an absolute tolerance that hides real differences (0.0907 against 0.1003 reported equal) and misses ×100 scale;
- partial stored outputs (bq186: 12 of 37 rows);
- a count column paired with a rank column;
- a schema shown to the judge that apparently omitted a needed table (bq102, bq066).

### SQLite q36fe8: Julie's scorer change

The q36fe8 pools re-execute every run's SQL and score it with the official scorer (absolute tolerance 0.01), like
every other set here. Julie's branch (`dev-juliep2`) adds a relative tolerance of 1e-6 to `nl2sql/eval.py`. In
local299, her four runs return 286194.367 against the gold's 286194.267, which is right under her scorer and wrong
under the official one.

| q36f, out of 135 | pass@1 | pass@4 |
|---|---|---|
| recorded (her scorer) | 79.75 (59.1%) | 100 |
| official scorer | 78.75 (58.3%) | 99 |

Under the official scorer, q36f against q36e is +6.25 questions, not +7.25. The q36e scores do not change. The q36fe8
eval set: 135 pools (contested 15, easy 60, all correct 32, none correct 28), pass@1 75.6, pass@8 107, and 1,164
ordered pairs in mixed pools (4,656 calls).

### SQLite q36fe8: results

Scored after the plan below was written and before anyone read its judge errors (`nl2sql-v2/scripts/judge_scoring/score_pass8f.sh`,
`test4_headstart.py`). 29 of 4,656 calls (0.6%) ended without a verdict. The 4-run rows are the lanes 0–3 (q36e)
and 4–7 (Julie's q36f) sub-pools, scored from the same samples.

| correct of 135 | pass@1 | majority | production to Nov 26 (`@U@V2`) | ask once (`@U`) | **from Nov 26** | pass@K |
|---|---|---|---|---|---|---|
| all 8 runs | 75.6 | 85.8 | 87.4 (64.7%) | 88.2 | **89.2 (66.1%)** (ask once, head start ×2) | 107 |
| Julie's q36f, 4 runs | 78.8 | 84.5 | 88.4 (65.5%) | 89.8 | **89.7 (66.4%)** (ask twice, head start ×2) | 99 |
| q36e, 4 runs | 72.5 | 78.5 | 82.2 | 83.3 | **85.0** | 92 |
| mean of the 70 four-run subsets | 75.6 | 81.5 | 87.1 | 87.8 | 88.1 | 99.6 |

- **Julie's 4 runs alone are as good as all 8.** Adding the 4 q36e runs gives −1.0 [−7.4, +5.3] under the old rule
  and −0.5 under the new one. Her runs reach 99 questions; the 8 together reach 107, but the judge does not convert
  the extra 8.
- **8 runs against a random 4 of them:** +0.3 [−2.4, +3.1] (old rule). The gain from more runs seen on q36ex8 (+2.0)
  and bigquery_pass8 (+2.1) does not appear here.
- **Old production rule against the old deployed code.** `select_answer.py` used plain win counts until Nov 26
  (each answer counted once, run counts only breaking ties; the "unweighted" rows in the rules tables). On q36fe8 that
  scores 86.6, against 87.4 for the run-weighted rule we scored as production. On the other sets the two differ by
  under 0.6. Both are replaced by the rule below.

### End to end: why the judge does not do better (five read sets)

Offline, from samples already collected (`nl2sql-v2/scripts/judge_scoring/e2e8.py`; Monte Carlo over vote draws, which reproduces
exp1 to 0.1). The sets are q36ex8, bigquery_pass8, bq17, and q36e and q36x (Nov 19 samples); q36fe8 is left out as
the test set. Production rule throughout.

| set | questions | no right answer | all right | mixed | judge right in mixed | majority | judge | best possible |
|---|---|---|---|---|---|---|---|---|
| SQLite q36ex8 (8 runs) | 135 | 37 | 31 | 67 | 55.0 | 80.7 | 86.0 | 98 |
| BigQuery pass8 (8 runs) | 204 | 68 | 56 | 80 | 60.0 | 110.2 | 116.1 | 136 |
| BigQuery bq17 (4 runs) | 204 | 75 | 64 | 65 | 49.0 | 105.2 | 113.1 | 129 |
| SQLite q36e (4 runs) | 135 | 43 | 45 | 47 | 38.4 | 78.5 | 83.4 | 92 |
| SQLite q36x (4 runs) | 135 | 44 | 41 | 50 | 44.1 | 75.2 | 85.1 | 91 |

1. **Most questions are lost before the judge.** 27–37% of questions have no right answer in any run; the judge loses
   another 4–10%.
2. **The judge captures about a quarter to a third of the room above majority vote**: 31%, 23%, 33%, 36% and 63%.
   With 8 runs it captures a smaller share than with 4.
3. **Per comparison it is right 75–84% of the time.** This changes little with the number of distinct answers in the
   pool: on SQLite 0.84 with 2–3 answers and 0.76–0.82 with 4 or more; on BigQuery 0.67–0.84 with no trend.
4. **Its errors are confident.**
   - Every call has a token confidence of at least 0.99, right or wrong. The AUROC of that confidence for telling its
     right calls from its wrong ones is 0.51–0.66, so there is no signal for when to distrust it.
   - 35–50% of the loss comes from comparisons it gets wrong in every sample (4.4 of 12.0, 7.8 of 20.0, 4.5 of 16.0,
     3.5 of 8.6, 3.0 of 5.9). Asking more times cannot fix these.
5. **Overturning the majority is where it earns its keep.** In the pools where it picks against the largest answer,
   it is right more often than the largest answer would have been: 26.5 against 19.5, 40.1 against 33.1, 25.4 against
   18.3, 14.1 against 8.7, and 16.4 against 7.3. A rule that limits overturns gives this back.
6. **Combining the same votes differently does not help.**

   | rule (against production) | q36ex8 | bigquery_pass8 | bq17 | q36e | q36x |
   |---|---|---|---|---|---|
   | hard pairwise wins (Copeland) | −0.1 | −0.1 | −0.7 | +0.3 | −0.8 |
   | Condorcet winner, else majority | +0.7 | −2.1 | −1.3 | −0.4 | −2.4 |
   | majority unless beaten (combined vote ≥ 0.75) | −3.9 | −1.3 | +0.8 | −0.8 | −2.4 |
   | majority unless beaten in every call | −3.2 | +0.2 | +0.8 | +0.5 | −2.6 |
   | head start × 0.5 | −1.6 | −2.1 | −1.0 | −2.0 | −0.8 |
   | head start × 2 | −0.4 | +1.1 | +1.3 | +0.9 | +0.3 |

   Only a doubled head start is positive overall (+3.2). It is pre-registered as test 4.
7. **Losses partly recur on the same questions.** bigquery_pass8 and bq17 are different runs of the same questions. Of
   the 13 questions bigquery_pass8 loses heavily (loss ≥ 0.5) that are mixed in bq17 too, bq17 also loses 6, and 29%
   of bigquery_pass8's loss sits on questions bq17 also loses. For q36e and q36x it is 2 of 2.
8. **Where the losses sit.** On SQLite they are concentrated: the top 6 of 25 databases hold 79% (modern_data 3.2 of
   12.0, log 1.9). On BigQuery they are spread: the top 6 of 40 hold 42%.
9. **Re-running SQLite SQL is not deterministic.** Rebuilding q36ex8's pools for the bug-fix test changed the content
   of 35 groups and the row order of 12 more, and split the groups of 2 questions (local029, local335). The changes
   are different rows among ties (local003, local017, local038, local259, local273, local283, local356) and the last
   digits of float sums. This is also why 92 of q36ex8's 1,122 SQLite comparisons are "unavailable": the comparison
   re-runs the SQL and gets a result that does not match the stored preview. The fix test therefore patches the
   existing pools instead of rebuilding them (`nl2sql-v2/scripts/judge_scoring/build_hybrid.py`).

**What it adds up to.** The judge is a moderately accurate comparer whose errors are confident, consistent and tied
to particular questions. More samples, other ways of combining votes and (§12–14) prompt changes do not separate its
good calls from its bad ones. What remains is label problems (about half of BigQuery's loss) and misreads, which only
a stronger judge has reduced so far (§13: the 27B, 3.8 → 1.0). Judge work at this model size can gain a few questions
per benchmark at most. The larger lever is the 27–37% of questions with no right answer in any run. Julie's q36f run
lowers that on SQLite (pass@4 99 against q36e's 92).

### What this suggests (SQLite q36ex8 and BigQuery)

- **More runs.** 8 runs give a small, unresolved gain over 4 on both benchmarks (SQLite +2.0, BigQuery +2.1) for about
  3 times the calls. They add 6 (SQLite) and 10 (BigQuery) reachable questions, and the judge converts about 2 of
  each.
- **Cheapest saving.** Ask each ordered pair once: −0.1 on both, half the calls.
- **Largest addressable loss.** The judge misreads results that are in its inputs (SQLite 4.6 picks, BigQuery 7.2).
  - Fixing the comparison tool needs no training. It was flagged in about half the pairs on both benchmarks. The
    fixes: pick ID-like keys, normalise strings and dates before keying, pair columns by values rather than names,
    use a relative tolerance and detect scale factors, and sort both previews the same way.
  - A prompt step that first explains why the two results differ targets the main habit. Prompt rules have failed
    before (§12–14), so it needs the usual held-out test.
- **Labels.** On BigQuery about half the remaining loss (9.5 of 19.7) is label problems, so the official score
  understates the judge.
- **Not worth it.** Pruning to the most common answers, and skipping the judge when most runs agree.
- **Small bug.** The SQL/preview mismatch (4 groups on SQLite) is a one-line fix in both pool builders.

**Why not fix the comparison tool.** A broken comparison does not line up with the judge's errors. On SQLite, 36% of
the pairs the judge leans wrong on show a failure signature in the comparison, against 42% of those it gets right. On
BigQuery the figures are 13% against 27%. (The signatures: "Comparison unavailable", "No columns could be paired", a
key with 0 shared rows, "equals" lines on one row.) With comparison v3's +0.1 (§12), this is why no comparison
rewrite is planned. Asking once against asking twice on five sets, from the same samples: q36e +0.5, q36x −1.0,
bq17 −0.4, q36ex8 −0.1, bigquery_pass8 −0.1.

### Plan (written Nov 26 evening, before the runs it describes)

1. **Bug fixes.**
   - Pool builders (`judge_pools.py`, `bq_judge_pools.py`): when a submitted run's SQL replaces the group's SQL, the
     group's preview, label (SQLite) and containment now come from that run's result. Grouping is unchanged: it is
     still decided against the first run's result.
   - `result_compare.py`, every version: no "Within … equals …" lines for a one-row result or an all-empty column.
     NULL is normalised to 0, so an empty column used to "equal" a column of zeros.
   - Test: rebuild the q36ex8 and bigquery_pass8 pools and comparisons with the fixed code, and re-judge only the
     ordered pairs whose prompt text changes (the production judge, 4 samples; `rejudge_pools.py --only-pairs`). All
     other pairs keep their samples.
   - **Adopt if** the production score on the two sets' mixed pools together changes by at least −1.0. This is a
     no-harm check; no gain is expected. Label changes in the affected groups are reported separately.
   - **Result (Nov 26, 22:15): passes; adopted.**
     - The fixes changed 4 groups (local007, local066, local098, local354) and 64 judged pairs: 56 SQLite, and 8
       BigQuery in bq268. 256 calls were made, 1 without a verdict.
     - Production on the two sets' mixed pools: +0.24 [−0.83, +1.57] (SQLite 86.00 → 86.25, BigQuery unchanged).
     - The pools that moved: local360 +0.52, where the false "equals" lines on empty columns are gone, and local098
       −0.28.
     - No label changed.
2. **Ask once with 8 runs.**
   - Test on q36fe8, whose judge errors nobody reads before this is scored: production (`35B_dc@U@V2`) against ask
     once (`35B_dc@U`, one call per ordered pair, superset rule kept), from the same samples.
   - **Adopt** `select_answer.py --votes 1` for pools of more than 4 runs if ask once is at least production − 1.0 (of
     135). Asking twice stays for 4 runs.
   - **Result (Nov 26, 23:35): passes; adopted.** On q36fe8, ask once scores 88.2 against production's 87.4
     (+0.8). With the doubled head start of step 4 the two are 89.2 and 89.7 (−0.5), still inside the bar; on the
     other two 8-run sets the change is +0.1 (q36ex8) and −0.4 (bigquery_pass8). `select_answer.py` now asks once per
     ordered pair when it is given more than 4 runs.
3. **q36fe8's errors are not read** until both tests are scored, so it stays an unread test set.
4. **A heavier majority head start** (added before q36fe8 is scored, after the end-to-end analysis below).
   - An answer's head start becomes 2 × (its runs − 1) instead of (its runs − 1). In the five read sets it scores
     −0.4 (q36ex8), +1.1 (bigquery_pass8), +1.3 (bq17), +0.9 (q36e) and +0.3 (q36x) against production: +3.2 in all.
     Halving the head start loses on all five.
   - **Adopt only if** it is positive on q36fe8 and the paired question bootstrap over all six sets together leaves
     out zero (95%). Otherwise production stays.
   - **Result (Nov 26, 23:35): passes; adopted** (`nl2sql-v2/scripts/judge_scoring/test4_headstart.py`, Monte Carlo over vote draws,
     the same draws for both rules; exact exp1 agrees to 0.1).

     | set | production (`@U@V2`) | head start ×2 | change [95%] |
     |---|---|---|---|
     | SQLite q36ex8 (8 runs) | 86.0 | 85.7 | −0.3 [−2.4, +1.5] |
     | BigQuery bigquery_pass8 (8 runs) | 116.0 | 117.0 | +1.0 [−1.2, +3.3] |
     | BigQuery bq17 (4 runs) | 113.1 | 114.4 | +1.3 [−0.6, +3.4] |
     | SQLite q36e (4 runs) | 83.4 | 84.3 | +0.9 [+0.1, +2.2] |
     | SQLite q36x (4 runs) | 85.1 | 85.4 | +0.3 [−0.4, +1.3] |
     | **SQLite q36fe8 (8 runs, unread)** | **87.4** | **89.7** | **+2.3 [−0.0, +4.9]** |
     | all six (948 questions) | 571.1 | 576.5 | **+5.3 [+0.9, +10.2]** |

     - Resampling question ids instead (the six sets share questions) gives [+0.7, +10.3].
     - Against the rule the code actually ran until Nov 26 (plain win counts) the change is +3.1 [+0.2, +6.4] on
       q36fe8 and +5.3 [+0.8, +10.2] over the six sets.
     - The gain comes from easy pools (q36fe8: 50.2 → 53.0), where the majority answer is right and the judge would
       have overturned it. On contested pools it loses a little (5.2 → 4.7).
     - Caveat: the rule was picked from seven alternatives on the five read sets, so only q36fe8 is fresh evidence,
       and there its interval just touches zero. With ask once (the 8-run setting) the gain is smaller: +1.4
       [−0.4, +3.5] over the three 8-run sets.

### Production from Nov 26

`select_answer.py --mode pairwise --thinking`, defaults: the `diff_cmp` prompt; each answer scores 2 × (its runs − 1)
plus, for each rival, the rival's runs times its share of the pair's calls; then the superset rule. It asks every
ordered pair twice with up to 4 runs (`@U@V2@H2`) and once with more (`@U@H2`). `round_robin_pick` in
`select_answer.py` gives the same pick as `selection_eval.py` on 3,000 random pools. Same stored samples, correct
picks:

| set | runs | production to Nov 26 (`@U@V2`) | from Nov 26 | change | pass@K |
|---|---|---|---|---|---|
| SQLite q36e | 4 | 83.4 | 84.3 (62.4%) | +0.9 | 92 |
| SQLite q36x | 4 | 85.2 | 85.4 (63.3%) | +0.3 | 91 |
| SQLite q36f (Julie), sub-pool of q36fe8 | 4 | 88.4 | 89.7 (66.4%) | +1.3 | 99 |
| SQLite q36ex8 | 8 | 86.0 | 85.8 (63.6%) | −0.2 | 98 |
| SQLite q36fe8 | 8 | 87.4 | 89.2 (66.1%) | +1.8 | 107 |
| BigQuery bq17 (all 204) | 4 | 113.1 | 114.4 (56.1%) | +1.3 | 129 |
| BigQuery bigquery_pass8 | 8 | 116.1 | 116.6 (57.2%) | +0.5 | 136 |

All of these are official-scorer numbers. Except for q36fe8, they come from the sets the rule was chosen on.

### SQLite q36fe8: error analysis (Nov 27, after both tests were scored)

The same method as for q36ex8 (`results/pass8_anatomy/`: `anatomy8.py --rule nov26`, `make_packets8.py`, 7 readers
on `READER_BRIEF.md`, `aggregate8.py --rule nov26`; plus `fe8_extra.py`). Unlike the q36ex8 analysis, it is done
under the Nov 26 rule (ask once, head start ×2), which is what now runs for 8 runs. The pools and comparisons were
built before the Nov 26 bug fixes. Outputs: `sqlite_fe8_anatomy.txt`, `sqlite_fe8_rules.txt`, `sqlite_fe8_e2e.txt`,
`sqlite_fe8_extra.txt`, `sqlite_fe8_readings_summary.txt`, and the readings in `sqlite_fe8/readings/`.

**Where the questions go.**

| | questions |
|---|---|
| no run has a right answer | 28 |
| every run is right | 32 |
| mixed | 75, of which the judge picks 57.2 right and loses 17.8 |
| total picked right | **89.2** (majority vote 85.8, pass@8 107) |

The judge recovers 3.4 of the 21.2 questions between majority vote and pass@8 (16%; under the old rule 1.6, or 8%).
That is less than on the other sets (23–63%) because majority vote is already strong here.

**How the judge does per comparison.**
- It is right on 72% of right-against-wrong comparisons: 0.80 with 2 answers in the pool, 0.82 with 3, and 0.68–0.72
  with 4 or more.
- Its confidence is at least 0.99 on every call, and it does not separate right calls from wrong ones (AUROC 0.57).
- Comparisons it gets wrong in every sample hold 5.9 of the 19.6 picks lost under the old rule. Asking more times
  cannot fix those.
- Order still matters on close calls: P(right) is 0.77 with the right answer shown first and 0.68 with it second.
  In 9 pairs the verdict simply follows which answer is shown first.

**Why it picks wrong.** Readers read all 87 pairs the judge leans wrong on or splits (39 questions). Joint gain is
what fixing every pair of that kind together would add:

| cause | pairs | questions | joint gain | q36ex8 (old rule) |
|---|---|---|---|---|
| misreads what it was shown | 26 | 14 | 5.0 | 4.6 |
| holds hard-coded values or SQL style against the right answer | 19 | 10 | 4.4 | 1.0 |
| the label is arguable or wrong | 21 | 12 | 3.9 | 2.4 |
| same answer in another form only the gold accepts | 13 | 7 | 2.0 | 1.0 |
| needs data it cannot see | 4 | 3 | 1.7 | 0.9 |
| penalises extra columns | 4 | 4 | 0.0 | 0.0 |
| all 87 together | 87 | 39 | 17.1 | 11.0 |

- **The main habit is grading the SQL instead of the result.** Six of the seven readers named it independently.
  - The judge rewards what a query says it does: "implements FIFO", "deterministic tie-break", "accounts for extras",
    a computed value over a correct hard-coded one.
  - It misses values that are plainly off: 6.0 where the right answer is about 60 (local049), a column of zeros
    (local075), an April total of 0.0 (local298).
  - It still penalises hard-coded values and extra columns, although its prompt says how the SQL is written is not a
    criterion and extra columns are fine. Prompt rules have not changed this habit before (§12–14).
- **Style bias is larger than on q36ex8** (4.4 against 1.0). It comes from runs of both sets, and most of it sits on
  local049 (one wrong answer beats three right groups) and local018. It looks like question-to-question variation,
  not a q36f effect.
- **About a third of the loss is not the judge's fault.** Label problems and form-only differences hold 5.9 of 17.1.
  Some of the problems the readers found:
  - local010: the gold counts two-way routes twice, and an open GitHub issue reports it; the judge's pick was right.
  - local098: the gold counts a NULL person as an actor.
  - local130: the scorer checks an unrequested column (known).
  - local354: open GitHub issue.
  - local008, local056, local263: the question allows two readings.
  - local041: rounding (78.1 against 78.1473).
  - local157: dates as DD-MM-YYYY strings.
  - local168: a tie broken differently by DuckDB and SQLite.
  - local355: 0.0008 outside the tolerance.
- **The comparison tool.** Readers flagged problems in 39 of the 87 pairs:
  - months written '2020-02' and '2020-02-01' not matched;
  - NULL shown as 0;
  - "Comparison unavailable" for one-row results;
  - counts paired with percentages;
  - repeated names listed without a count of distinct ones;
  - a column that is the same in every row not pointed out.

  As on the other sets, though, the failure signatures are rarer where the judge leans wrong (17% of pairs) than
  where it leans right (28%). So they do not explain its errors.

**What the new rule changed.**
- 20 questions move: 14 up (+2.7) and 6 down (−1.0).
- Most of the gain is where the largest answer is right (12 questions, net +1.8), for example local168 +0.8 and
  local098 +0.5. There the judge used to overturn a right majority.
- The largest losses: local132 −0.3 (one right run against a larger wrong answer), local041 −0.3 and local330 −0.3.

**Why Julie's 4 runs alone do as well as all 8.**
- All 8 runs do better than her 4 on 12 questions (+5.8). Four of the five largest gains are questions her runs never
  answer right: local163, local059, local034 and local297.
- They do worse on 15 questions (−6.4). In 11 of those (−5.3) the wrong answer that wins comes only from the q36e
  runs:
  - local049: q36e's 6.0 beats the right 60.33 every time;
  - local067: two q36e runs beat four right q36f runs every time;
  - local050.
- So runs from a weaker agent add wrong answers that the judge prefers, about as often as they add new right ones.

**Other findings.**
- **Right answers split into several groups.** In 35 of the 75 mixed questions the right answer appears as two or
  more groups: 27 with the same rows but different columns, 8 with values the scorer accepts either way. Each group
  then gets a smaller head start. Counting the runs of contained or containing answers in the head start (a rule
  that needs no labels; `support_headstart.py`, exploratory) scores −1.2 over the six sets and −2.1 on
  bigquery_pass8, so it is dropped.
- **Losses recur.** 46% of the loss is on questions q36ex8 also loses heavily: local049, local050, local056,
  local067, local201, local220, local330 and local355. The two sets share the q36e runs, so this is not an
  independent check.
- **By database.** The top 6 of 25 databases hold 63% of the loss: modern_data 2.2, f1 2.0, complex_oracle 2.0,
  bank_sales_trading 2.0, log 1.6, California_Traffic_Collision 1.4.
- **Other selection rules** (`sqlite_fe8_rules.txt`, old rule as the base): only the rules already tested help. The
  head start ×2 gives +2.3, and "majority unless beaten in every call" gives +2.4, which had lost on q36ex8 and q36x
  (−3.2 and −2.6). Top-k pruning and skipping the judge when most runs agree do not help.
- A bug in the anatomy's reason-citation table: its "date" pattern also matched "candidate". It is fixed; no number
  from that row was reported.

**What it suggests.**
- At 8 runs the judge loses about 18 questions on SQLite. About a third of that is label problems. Most of the rest
  is two habits, grading SQL over results and missing odd values, that the prompt already argues against. No further
  prompt change is planned on this evidence.
- **Better runs beat more runs.** Julie's 4 runs score as well as 8 runs that mix in a weaker agent's. Pass@K runs
  should come from the best agent setup, not from adding more runs of an older one.
- **A stronger judge** is the one change that has reduced misreads (§13: the 27B, misreads 3.8 → 1.0). It still
  needs the team's decision.

### SQLite q36fe8: the 27B judge (Nov 27–28)

Same pools, comparisons and prompt (`diff_cmp`, thinking) as the 35B above; only the judge changes, to
Qwen3.8-27B. Scored with `nl2sql-v2/scripts/judge_scoring/score_27b.py` (4 samples per ordered pair, 4,656 calls).

| correct of 135 | pass@1 | majority | 35B | **27B** | 27B − 35B [95%] | questions up / down | pass@K |
|---|---|---|---|---|---|---|---|
| all 8 runs, rule from Nov 26 | 75.62 | 85.8 | 89.18 (66.1%) | **93.78 (69.5%)** | +4.60 [−0.3, +10.0] | 18 / 9 | 107 (79.3%) |
| all 8 runs, rule to Nov 26 | 75.62 | 85.8 | 87.41 (64.7%) | 93.76 (69.5%) | +6.35 [+1.0, +12.1] | 16 / 6 | 107 |
| Julie's q36f, 4 runs, rule from Nov 26 | 78.75 | 84.5 | 89.75 (66.5%) | **91.60 (67.9%)** | +1.86 [−2.8, +6.8] | 7 / 6 | 99 (73.3%) |
| Julie's q36f, 4 runs, rule to Nov 26 | 78.75 | 84.5 | 88.44 (65.5%) | 90.60 (67.1%) | +2.16 [−2.5, +7.2] | 7 / 6 | 99 |

- **The 27B is better on 8 runs and about even on 4.** On 8 runs it gains 4.6 under the current rule (just short
  of resolved) and 6.4 under the old one. On Julie's 4 runs the gain is 1.9 and not resolved.
- **With the 27B, more runs help.** The 27B scores 93.8 on 8 runs and 91.6 on Julie's 4. The 35B scores about the
  same on both (89.2 and 89.7). Earlier in this section, "better runs beat more runs" holds for the 35B only.
- **It closes about a quarter of the gap to pass@8.** The 35B leaves 17.8 questions between its picks and pass@8;
  the 27B leaves 13.2.
- **Where it moves** (8 runs, current rule). Gains of about one full question: local201, local056, local018 (35B
  0.0 → 1.0), local132, local329, local067, local274, local298. local056 and local201 are among the questions both
  pass@8 sets lose heavily. Losses: local030 (1.00 → 0.19), local098 (0.89 → 0.25), local263 (0.62 → 0.00), local157,
  local168.
- **On the 87 comparisons the 35B leans wrong on** (the readers' causes from the error analysis above), the 27B
  picks the right answer more often in every group: misreads 0.30 → 0.72, hard-coding or style 0.20 → 0.61, gold
  conventions 0.22 → 0.67, questionable labels 0.26 → 0.36. These comparisons were chosen because the 35B got them
  wrong, so any second judge would look better on them partly by chance. The smallest change is on questionable
  labels, which fits those labels being doubtful.
- **Token budget.** The 27B ran with 32,768 tokens. 8 of 4,656 calls (0.2%) ran out and 18 (0.4%) ended without a
  verdict. At 8,192 tokens, about 19% of its calls ran out; the 35B at 8,192 runs out on about 1%.
- **How the run avoided favoring short reasoning.** Preempted calls were continued from text saved every 30 s
  (`rejudge_pools.py --extend-truncated --checkpoint 30`), so each call is one draw. 181 calls were continued.
  238 were drawn again, but none of them had saved text: each was lost while queued or in its first 30 s, which
  does not depend on how long its reasoning would have been. The first try at 8,192 tokens redrew lost calls,
  which keeps the short ones; those records are set aside (`*.bak_nov27_8k` on Babel).
- **Cost.** Two A6000s per job and about 21 hours per job for 2 samples, including 2–3 preemptions each. The 27B
  is dense: it uses about 9 times the compute per token of the 35B, which has about 3B active parameters, and it
  reasons longer. Whether that fits the small-model goal is still the team's decision.

**Where the 27B still goes wrong (Nov 28; numbers only, nobody has read its reasoning yet).** `anatomy8.py --rule
nov26` on its calls (`results/pass8_anatomy/sqlite_fe8_27b_anatomy.txt`; the script's fixed labels "8 samples" and
"no verdict at 8,192 tokens" mean 8 calls per pair and, here, 32,768 tokens). The causes are the readers' labels
from the 35B error analysis. They describe the pair, not the 27B's reasoning.
- **Fewer wrong comparisons.** It leans wrong on or splits 53 right-vs-wrong comparisons in 23 questions (35B: 87
  in 39). Fixing each one alone would gain 12.5 (35B: 16.8).
- **What is left is steady, not noise.** Comparisons it always gets wrong: 21 (35B: 22). Mostly wrong falls from 45
  to 20, and split from 20 to 12. Sending each comparison to its majority changes nothing (61.0 against 61.8 on the
  75 mixed questions). Fixing the always-wrong ones would give 69.0.
- **No order bias.** P(right) is 0.825 with the right answer shown first and 0.830 shown second (35B: 0.766 and
  0.675). Comparisons whose verdict follows the order: 3 (35B: 9).
- **What it fixed.** Answers that differ in columns (right has fewer columns: P(right) 0.62 → 0.82). Among its
  wrong calls, reasons citing filters fall from 30.5% to 14.6%, extra or missing columns from 16.6% to 3.4%, and
  hard-coded values from 12.5% to 5.0%. Of the 35B's 87, it fixes misreads 17 of 26, hard-coding or style 11 of 19,
  gold conventions 7 of 13, and questionable labels 5 of 21.
- **What is left, by cause** (gain if each comparison is fixed alone, 12.5 in all): questionable labels 16
  comparisons (3.4), hard-coding or style 8 (3.1), new mistakes the readers never saw 10 (2.4), a fact hidden in the
  data 2 (1.8), gold conventions 6 (1.3), misreads 9 (0.5). Misreads are nearly gone; about a quarter of what is
  left is label problems.
- **Habits that remain.** It still prefers the longer query: P(right) is 0.73 when the right answer has the shorter
  SQL and 0.90 otherwise (35B: 0.60 and 0.81). The biggest remaining group is same-shape results whose values
  differ (8.4 of 13.3).
- **Largest losses.** local098 (2.25: it gets all 3 of its comparisons wrong; two have questionable labels, for
  example whether a NULL actor group counts), local049 (2.0: it rejects the right answer for hard-coding 'Fintech'
  and keeps one that counts by founding year instead of the year a company joined), local330 (1.25), local050 (1.0:
  the right answer leaves out filters the question states, so it cannot be judged from the inputs), local263 (1.0,
  questionable label).
- **New mistakes** where the 35B was mostly right: 10 comparisons in 7 questions. Only local030 (35B 1.00 → 0.50)
  and local330 (0.88 → 0.00) cost points, about 2.1 together.

**The 27B's reasoning, read (Nov 28).** 7 readers on `READER_BRIEF.md`, with no access to the 35B readings, read all
53 comparisons. Packets: `make_packets8.py --excerpt 4000,3500` (each sample's first 4,000 and last 3,500 characters
of reasoning; the readers said this was enough on all 53). Summary: `sqlite_fe8_27b_readings_summary.txt`; readings
in `sqlite_fe8_27b/readings/`.

| cause | comparisons | questions | gain if each fixed alone | fixed together |
|---|---|---|---|---|
| questionable label | 22 | 11 | 4.1 | 4.6 |
| misread what it was shown | 13 | 7 | 3.8 | 2.6 |
| a fact hidden in the data | 4 | 4 | 1.8 | 1.8 |
| hard-coding or style held against the right answer | 4 | 4 | 1.5 | 1.5 |
| gold convention (same values, other form) | 8 | 6 | 1.3 | 1.3 |
| extra columns or detail | 2 | 2 | 0.0 | 0.0 |
| all 53 | | 23 | | 12.6 |

- **About 5 of the 12.6 cannot be fixed by the judge.** "Nothing would fix it" (label problems) is 3.6 and "needs
  information it lacks" is 1.8. "A short rule" is 5.9 and "better reasoning" is 1.7.
- **The two reads agree.** On the 43 comparisons read for both judges, the readers gave the same cause on 32 (74%),
  and 14 of the 16 label problems again. Most changes move a 35B "hard-coding or style" reading to a misread or a
  label problem: when the 27B loses local049, it is because it reads "new" as the founding year, not because of the
  hard-coded 'Fintech'.
- **The computed comparison misleads.** Readers noted a fault in it on 38 of 53 comparisons (16 of the 25 that cost
  points):
  - It says "same" for values that differ within the 0.01 tolerance and does not say a tolerance was used. The
    judge then argues over the digits (local133, local029, local130), or misses that the underlying sets differ
    (local355).
  - It prints NULL or an empty string as 0 (local157, local330, local309).
  - It keys on a text label column, so it never compares the real values (local220, local010, local008).
  - It cannot pair columns whose names or keys differ only in form (local297 pairs a percentage with a count;
    local067 tier 1 vs 'Tier 1'; local330 '/detail' vs '/detail/'; local157 two date formats give 0 shared keys).
  - It says "comparison unavailable" for one-row results (local007, local168, local017).
- **The judge's habits** (the readers' most common ones):
  - It reads the question too literally. It calls a needed step "unrequested" (local355, local330, local168), will
    not sum without the word "total" (local008), and keeps a stored date format instead of ISO (local157).
  - It invents a requirement from one word: "FIFO" in local274 makes it divide by purchase lots.
  - When the results agree, it decides on surface form: a ROUND that changes nothing, label wording, "exactly the
    requested columns". If it is still undecided, it goes by position: local297 pair 3 and local274 pair 2 follow the
    order every time. Overall order bias is still small.
- **Rules the readers suggest:** give dates as ISO (flips all 3 local157 comparisons; pair 2 alone is worth 1.0); a
  space or separator alone is not decisive (local073). The superset rule already covers local130.

### The result comparison, version 4 (Nov 28; built, judged in "Comparison version 4 and the form and length rules, judged")

`result_compare.py --version 4` (default still 2, which production and every score above use). It fixes the faults
the readers found:
- NULL prints as NULL, not 0.
- Values equal only within 0.01 are said to be so, with an example, plus a closing line. Float-precision noise
  is named as such.
- The row key is the column that matches the most rows, text first; it no longer keys on a label column.
- Keys written differently are matched one to one: case, spacing and slashes, dates in another format, a month
  against a first-of-month date, and word subsets.
- Columns pair on loosely compared values, and a text column holding numbers pairs with the number column
  ('Tier 1' ~ 1). Pairs made from column-name words alone are marked.
- Spacing-only text differences are named, and long texts are cut where they first differ.
- "none only in B" replaces "(0): -".

`build_compare_cache.py --cmp-version 4` also takes the stored preview as the full result when it shows every row.
That is exactly what the judge saw, so a re-run that differs in float digits, column names or tie order no longer
makes the pair "Comparison unavailable".

On q36fe8 (offline, from a dump of every group's full result; `results/pass8f/cmpfix/`):
- Unavailable groups fall from 11 to 1, and unavailable comparisons from 66 to 8 (local283, 88 rows, ties).
- The text changes on 935 of 1,164 ordered pairs, mostly wording.
- Version 2 rebuilt offline matches the stored cache, apart from re-runs that do not repeat exactly and the Nov
  26 fix.
- Every case the readers named reads correctly in `reader_cases.txt`.

It was designed from this set's errors, so a score on q36fe8 is in-sample. BigQuery pass@8 is the held-out check.

### Which 4-run sets (Nov 28)

35B judge, current rule for 4 runs (`@U@V2@H2`), correct of 135 (`results/pass8f/cmpfix/runsets_4run_compare.txt`):

| 4-run set | whose | pass@1 | majority | 35B pick | pass@4 | pass@8 with q36f |
|---|---|---|---|---|---|---|
| q36 | Sandeep, Sept | 62.0 | 67.2 | 78.3 | 85 | 104 |
| q36s | Sandeep, Sept (search fixed) | 64.5 | 71.0 | 79.6 | 95 | 108 |
| q36rg | Sandeep, Oct 6 (gated rubric) | 69.0 | 73.2 | 86.6 | 94 | 107 |
| q36e | Sandeep, Oct 7 (explored enrichment, old index) | 72.5 | 78.5 | 84.9 | 92 | 107 |
| q36x | Sandeep, Oct 8 (rebuilt index) | 67.5 | 75.2 | 85.6 | 91 | 106 |
| q36f | Julie, Nov 24 | 78.75 | 84.5 | 89.75 | 99 | — |

Julie has no other 4-run set (the q36e/q36x files on her branch are Sandeep's). q36e has Sandeep's best single
runs and majority vote, and Julie measured q36f against it. q36rg's judge pick is 1.7 higher and q36s reaches one
more question with q36f, but both differences are within run-to-run noise. The 27B columns of the older sets are
not comparable: the q36e/q36x 27B file is empty, and the Nov 12 27B samples ran at 8,192 tokens with 23% of calls
without a verdict.

### Comparison version 4 and the form and length rules, judged (Nov 28–29)

Arms, each against the same judge's baseline (diff_cmp prompt, comparison version 2), on SQLite q36fe8 (8 runs, and
Julie's 4 alone) and BigQuery pass@8 (8 runs, held out: nothing here was designed from it):
- **v4**: the same prompt with comparison version 4.
- **v4fl**: comparison version 4 plus two prompt rules (`dc_fl` in `judge_prompts.py`). The form rule prefers
  YYYY-MM-DD dates, plain numbers and a full name in one column when two results hold the same values. The length
  rule says that a longer query, more steps or a named method such as FIFO is not evidence of a right result.

The 35B ran at 8,192 tokens. Its cut-off calls, in the baseline and in both arms, were then continued to 32,768 from
their saved text, so both budgets are scored. The 27B runs at 32,768. Scorer: `nl2sql-v2/scripts/judge_scoring/score_v4.py`.

35B, comparison version 4 (all 4 samples), correct answers (SQLite of 135, BigQuery of 204):

| set | budget | baseline | v4 | change [95% range] | questions up / down |
|---|---|---|---|---|---|
| SQLite, 8 runs | 32,768 | 89.20 | 88.37 | −0.83 [−2.6, +0.9] | 11 / 13 |
| SQLite, 8 runs | 8,192 | 89.18 | 88.01 | −1.17 [−3.0, +0.6] | 10 / 14 |
| SQLite, Julie's 4 | 32,768 | 89.83 | 88.90 | −0.93 [−3.7, +1.7] | 5 / 7 |
| BigQuery, 8 runs | 32,768 | 116.66 | 115.95 | −0.71 [−2.8, +1.1] | 9 / 9 |
| BigQuery, 8 runs | 8,192 | 116.58 | 115.90 | −0.68 [−2.8, +1.2] | 9 / 9 |

(8 runs: rule from Nov 26, `@U@H2`; Julie's 4: `@U@V2@H2`. With the rule before Nov 26, `@U@V2`, the changes are
−0.58 on SQLite and +0.22 on BigQuery.)

The new comparison does not help the 35B. Every range includes zero, and two runs of one setup differ by about 1.5.
Per pair, the share of right verdicts on pairs with one right side moves 72.1% → 73.3% on SQLite and 77.5% → 78.2%
on BigQuery. Pairs whose comparison text changed move about as much as pairs whose text did not (SQLite +1.7 vs −0.9
points, BigQuery +0.4 vs +1.3), so the text change made no measurable difference. The losses read pair by pair are
one or two verdicts of four flipping. On BigQuery, pairs where the text now says values are "equal only within
0.01" did slightly worse (−2.1 points, 72 pairs), which is also within noise.

Continuing the 35B's cut-off calls to 32,768 barely moves its score. Calls without a verdict fall from 29 to 3 on
SQLite and from 91 to 15 on BigQuery, while the baseline moves 89.18 → 89.20 and 116.58 → 116.66.

35B, comparison version 4 plus the rules (v4fl), all 4 samples (SQLite done Nov 28 23:13, BigQuery Nov 29 01:01):

| set | budget | baseline | v4fl | change [95% range] | questions up / down |
|---|---|---|---|---|---|
| SQLite, 8 runs | 32,768 | 89.20 | 90.37 | +1.17 [−2.3, +5.0] | 13 / 12 |
| SQLite, 8 runs | 8,192 | 89.18 | 90.22 | +1.04 [−2.5, +4.9] | 13 / 12 |
| SQLite, Julie's 4 | 32,768 | 89.83 | 89.01 | −0.82 [−4.2, +2.3] | 6 / 7 |
| BigQuery, 8 runs | 32,768 | 116.66 | 114.58 | −2.08 [−4.5, +0.2] | 7 / 16 |
| BigQuery, 8 runs | 8,192 | 116.58 | 114.20 | −2.38 [−4.6, −0.4] | 8 / 16 |

(With the rule before Nov 26: SQLite +1.86 [−2.3, +6.4]; BigQuery −2.48 [−5.0, +0.1] at 32,768 tokens and −2.92
[−5.1, −1.0] at 8,192.)

SQLite: not resolved, and the two sets point different ways. The range is wider than for v4 alone, because the rules
change the pick on more questions in both directions (13 up, 12 down). Against v4 alone, adding the rules gives +2.0
on 8 runs and +0.1 on Julie's 4. After 3 of the 4 samples the 8-run change was −0.86, so one sample moved the total
by about 2. The rules were written from this set's errors, so SQLite is in-sample.

BigQuery, the held-out test: the rules lose about 2 questions, 16 down against 7 or 8 up. At 8,192 tokens, the budget
the 35B runs at in production, the range excludes zero. Against v4 alone, adding the rules gives −1.37 (32,768) and
−1.70 (8,192). The largest losses at 32,768 are ga013 −0.52, bq356 −0.41, bq414 −0.38 and bq055 −0.37.

Where the loss comes from (`nl2sql-v2/scripts/judge_scoring/v4fl_reasons.py`; 35B at 8,192, calls on pairs with one right side):
- On BigQuery the share of right verdicts falls from 77.5% (v4) to 75.2%. The drop is about the same whether the
  right query is more than 15% longer than the wrong one (−2.2 points), of similar length (−2.8) or shorter (−1.9),
  so the length rule does not simply push the judge toward short queries.
- Reasons that talk about output form (format, percentages, scaling, one column) are as common as before (14% of
  calls) but wrong more often (21% against 16%). That is about a third of the drop; the rest is spread over all
  kinds of pairs. Read pair by pair, the losing verdicts pick a side for its output form when the values differ
  (bq055: "scales the decimal differences to percentages"), or the query with the simpler key or array handling
  (bq356: station id alone instead of station and WBAN; bq414: the first array element instead of UNNEST).
- On SQLite the share barely moves (72.5% → 72.8%). There the rules help a little when the right query is the
  shorter one (+1.7 points) and cost a little when it is the longer one (−1.0), which is what the length rule aims at.

So the rules do not carry over to new data: on BigQuery they make the judge slightly worse almost everywhere.

27B (32,768 tokens), SQLite done (all 4 samples, Nov 29 02:12):

| set | arm | baseline | arm | change [95% range] | questions up / down |
|---|---|---|---|---|---|
| SQLite, 8 runs | v4 | 93.78 | 92.14 | −1.64 [−3.8, +0.1] | 4 / 10 |
| SQLite, 8 runs | v4fl | 93.78 | 95.00 | +1.21 [−0.0, +2.6] | 7 / 2 |
| SQLite, Julie's 4 | v4 | 91.60 | 92.06 | +0.45 [−0.0, +1.4] | 1 / 0 |
| SQLite, Julie's 4 | v4fl | 91.60 | 93.13 | +1.53 [−0.0, +3.7] | 3 / 0 |

(With the rule before Nov 26: v4 −1.51 [−3.5, −0.0], 2 / 6; v4fl +1.09 [−0.7, +3.4], 6 / 3.) The new comparison
alone does not help the 27B either. With the rules, the 27B gains a little on SQLite, as the rules intend: per pair
the share of right verdicts goes 83.0% (v4) → 83.9% (v4fl), and reasons that talk about output form are wrong less
often (22% against 27%). This is in-sample, as for the 35B.

27B (32,768 tokens), BigQuery done (all 4 samples, Nov 29 17:48; its baseline is a new run, `b27v2`):

| set | arm | baseline | arm | change [95% range] | questions up / down |
|---|---|---|---|---|---|
| BigQuery, 8 runs | v4 | 120.89 | 121.15 | +0.25 [−0.7, +1.2] | 8 / 7 |
| BigQuery, 8 runs | v4fl | 120.89 | 121.43 | +0.54 [−0.8, +1.9] | 9 / 6 |

(With the rule before Nov 26: v4 +0.36 [−1.1, +1.8]; v4fl +1.03 [−0.1, +2.5], 6 / 1.) Neither change moves the 27B
on BigQuery. Per pair, its share of right verdicts on pairs with one right side is 85.3% (baseline), 85.6% (v4) and
85.5% (v4fl), against the 35B's 77.5% with v4. Unlike for the 35B, the rules do not hurt the 27B, but they do not help
it either; reasons that talk about output form are rare for the 27B (7% of calls). (Early reads during the run, on
part of the samples, ranged from −0.22 to +0.58 for v4fl.)

The 27B against the 35B, each with its production setup, on 8 runs (`nl2sql-v2/scripts/judge_scoring/cross_judges.py`, paired by question):

| | 35B | 27B | change [95% range] | questions up / down |
|---|---|---|---|---|
| SQLite q36fe8 (of 135; pass@8 107) | 89.18 | 93.78 | +4.60 [−0.3, +10.0] | 18 / 9 |
| BigQuery bigquery_pass8 (of 204; pass@8 136) | 116.58 | 120.89 | +4.31 [−1.9, +10.4] | 18 / 10 |

The 27B leads on both by about 4.5 questions; neither range excludes zero.

Decision (Nov 29): neither comparison version 4 nor the form and length rules is adopted, for either judge.
Production stays on the diff_cmp prompt with comparison version 2. Whether to deploy the 27B instead of the 35B is
the team's call (it is larger than the small-model goal).

### Rohini's final BigQuery runs (Nov 29)

Rohini's `bigquery_finalpass8` (branch rohini-platforms, Nov 28–29): 8 new temperature-0.7 runs over the same 204
questions, with three generation changes made on Nov 27: notes on how five databases lay out their data (GA4,
Firebase, GA360, World Bank, NOAA weather), four general SQL rules written from the questions no run had solved on
these same 204, and a check that lets the critic reject a fallback answer. So their gain over the Nov 24 runs is
in-sample.

| | Nov 24 runs (`bigquery_pass8`) | final runs | change by question |
|---|---|---|---|
| average single run | 98.2 (48.2%) | 101.4 (49.7%) | +3.1 [−2.2, +8.8], 47 up / 47 down |
| some run right (pass@8) | 136 | 140 | +4 [−5, +13], 12 gained / 8 lost |
| every run right | 55 | 52 | |

All of the single-run gain is on the five databases with notes (+3.1 over 55 questions; 0.0 over the other 149).
Eval set (`~/bq_finalpass8`, `slurm/bq_pass8_pools.slurm` with `BASE`/`EVOUT`): contested 21, easy 66, all correct
52, none correct 65; 1,674 ordered pairs (6,696 calls at 4 samples). One question's only right run has no stored
result to show, so the judge can reach 139. The production 35B judged it on Nov 29, 13:49–18:22 (session `j35bqf8`;
68 of 6,696 calls without a verdict; `nl2sql-v2/scripts/judge_scoring/score_rf.py`):

| correct of 204 | average single run | majority vote | 35B judge (production) | reachable |
|---|---|---|---|---|
| Nov 24 runs | 98.2 (48.2%) | 110.2 | 116.58 (57.1%) | 136 |
| final runs | 101.4 (49.7%) | 110.1 | 116.10 (56.9%) | 139 |

End to end, final runs against the Nov 24 runs with the same judge: −0.48 [−8.9, +8.0], 23 questions up and 26 down.
The better single runs do not give a better pick. The final runs have more questions where the runs disagree (87
against 80) and fewer where every run is right (52 against 56 in the eval sets), and the judge picks right in 73.7%
of the disagreeing questions against 75.7% before. The 27B judges the final runs from Nov 29, 18:45 (jobs `bf27a`,
`bf27b`, 2 samples each, 32,768 tokens, cut-off and lost calls continued; about a day).

### Results first (`dc_rf`), judged again (Nov 29; plan written before any call)

- **Why.** Every error analysis above finds the same habit: the judge grades the SQL instead of the result. `dc_rf`
  (§13) shows both results and the comparison before the SQL, and its steps say to start from where the results
  disagree and to use the SQL only to find what causes each disagreement. It was tested only on BigQuery (+0.9
  [−3.1, +4.9] on 68 unread pools), where label problems hold half the loss and SQL style little (1.0 pick); never
  on SQLite, where SQL style costs the 35B 4.4 picks.
- **Arms.** The 35B at 8,192 tokens, `dc_rf` unchanged, 4 samples per ordered pair, comparison version 2:
  1. BigQuery, Rohini's final runs (no one has read their pairs), against the production arm above, judged the same
     day on the same cluster;
  2. SQLite q36fe8 (8 runs), against its production arm (Nov 26–28 calls, 8,192 view).
- **Score.** 8 runs, rule `@U@H2`; paired question bootstrap over whole run sets.
- **Pass.** BigQuery gain with its 95% range above zero, and SQLite at least −1.5. Two runs of one prompt can differ
  by about 1.5 (§13), so a pass under +2 is judged again before it is adopted.
- One session, `j35rf` (`QUEUE=~/bq_finalpass8/queue_rf`; arm files can now name their own eval set; outputs in
  `~/judge-tmp/bq_finalpass8/35b_rf` and `~/judge-tmp/pass8f/35b_rf`).

**BigQuery result (Nov 29, 21:14; all 6,696 calls, 4 samples each, 87 with no verdict vs 68 for production).**
Scored with `nl2sql-v2/scripts/judge_scoring/score_rf.py`.

| BigQuery, Rohini's final runs (204) | production `diff_cmp` | `dc_rf` |
|---|---|---|
| score, 8 runs `@U@H2` | 116.10 | 117.07 |
| change | — | +0.96 [−2.1, +4.2], up/down 13/16 |
| right-vs-wrong calls judged right (3,176 calls) | 73.0% | 73.9% |
| per-question mean change in that accuracy | — | −0.6 points [−3.2, +1.8], up/down 30/32 |
| contested (21 questions) / easy (66) | 63.9% / 76.8% | 67.9% / 76.4% |
| same winner when the pair order is swapped | 81.0% | 79.1% |

- **Fails the pass bar:** the BigQuery range includes zero. `dc_rf` is not adopted, whatever SQLite shows.
- It is the same size as the first test (+0.9 [−3.1, +4.9], §13). Two tests of about +1 on BigQuery: if there is
  a gain, it is too small for these sets to show. The small gain comes from the 21 contested questions; on the easy
  ones nothing changes.
- The BigQuery calls file is compressed on Babel (md5 `9d8aacc4`).

**SQLite result (Nov 29, 23:57; all 4,656 calls, 4 samples each, 25 with no verdict vs 29 for production).**

| SQLite q36fe8 | production `diff_cmp` | `dc_rf` |
|---|---|---|
| score, 8 runs `@U@H2` (75 mixed + 32 all correct; reachable 107) | 89.18 | 89.52 |
| change | — | +0.34 [−1.9, +2.7], up/down 12/12 |
| score, Julie's 4 runs `@U@V2@H2` | 89.75 | 89.27 |
| change | — | −0.48 [−2.6, +1.3], up/down 4/5 |
| right-vs-wrong calls judged right (2,208 calls) | 71.4% | 73.5% |
| per-question mean change in that accuracy | — | +2.3 points [+0.1, +4.5], up/down 33/16 |
| contested (15 questions) / easy (60) | 68.1% / 72.6% | 73.0% / 73.7% |
| same winner when the pair order is swapped | 79.7% | 79.6% |

- **Meets the SQLite guard** (at least −1.5), but the BigQuery part failed, so **`dc_rf` is not adopted**.
  Production is unchanged.
- On SQLite the judge gets slightly more single pairs right (+2.3 points, range just above zero), but the picks do
  not change. On BigQuery the same measure does not move (−0.6). Showing results first is not a fix for the habit
  of grading the SQL.
- An interim read at 2 of 4 samples (22:40) gave −1.88 [−5.5, +1.5]. The full set gives +0.34. Reads on half the
  samples move by about 2 points, so they are not reported as results.
- The SQLite calls file is compressed on Babel (md5 `4b02e4a5`). The session exited by itself (STOP set,
  `Requeue=0`).

## 16. Where things are

- **Data pipeline.** `build_bird_dataset.py`, `build_beaver_dataset.py`, `beaver_to_sqlite.py`,
  `beaver_gold_mysql.py`, `check_db_overlap.py`, `profile_traps.py`, `sql_mutations.py`,
  `generate_trap_items.py`, `validate_trap_items.py`, `stress_test_items.py`, `review_packets.py`,
  `question_waves.py`, `question_briefs/`, `sample_judge_verdicts.py`, `check_pair_labels.py`.
- **Training.** `make_judge_sft_dpo.py`, `train_judge_lora.py` (stages sft, dpo, choice, choice_mt,
  choice_reason), `merge_judge_adapter.py`, `judge_gate.py`.
- **Judging and evaluation.** `judge_pools.py` and `bq_judge_pools.py` (`--no-judge` builds the groups
  only), `judge_pairs.py`, `rejudge_pools.py`, `selection_eval.py` (exp1; rules @U / @T; soft votes @S; two votes per pair @V2),
  `runset_evalset.py` (eval set for new Spider2 run sets, Nov 18), `judge_prompts.py`,
  `result_compare.py`, `build_compare_cache.py`, `analyze_pools.py`, `compare_judges.py`.
- **Trace verification.** `extract_judge_states.py`, `probe_fit.py` (`--frozen` for Stage B),
  `vstar_scores.py`, `vstar_eval.py`, `practice_dc.py`, `calls_to_records.py`, `probe_votes.py`.
- **Forward-pass checks.** `diag_hf_forward*.py`, `diag_moe_experts.py`, `diag_p2p.py`,
  `smoke_two_loss.py`.
- **Cluster jobs.** `nl2sql-v2/slurm/`.
- **Full BigQuery rerun.** `results/bq17/` (plan, scores, scripts); its error analysis in `anatomy/`,
  the Nov 18 ablations in `improve/` (round 2: `score_r2.py`, `score_16k.py`, `score_rerun.py`,
  `r2_movers.py`, `r2_16k_calls.py`, `fetch_r2.sh`); round 3 in `round3/` (`score_r3.py`, `facts/`).
- **Production rule check (Nov 19).** `score_production_rule.py`; fresh calls in `results/prod_nov19/fetched/`, the
  bf16 test's scorer in `nl2sql-v2/scripts/judge_scoring/score_bf16.py`.
- **BigQuery label audits (Nov 18–19).** `bq_corrected_labels.py` (the 13 questions of Nov 18) and
  `bq_audit_labels.py` (all 204; verdicts, second checks and the corrected labels in
  `nl2sql-v2/research_notes/Spider2 Lite BigQuery full label audit/`); evidence packets in `results/bq17/audit/`.
- **Pass@8 (Nov 26).** Tests 2 and 4 of the plan: `nl2sql-v2/scripts/judge_scoring/score_pass8f.sh`, `test4_headstart.py`
  (`test4_out.txt`, `test4_votes1_out.txt`); rule `@H<x>` in `selection_eval.py` and `subpool_scores.py`;
  `results/pass8_fix/` for test 1. `subpool_scores.py` (4-run pools inside 8-run pools, from the same samples),
  `slurm/bq_pass8_pools.slurm`; `runset_evalset.py`, `runset_pools.slurm`, `bq_judge_pools.py` (`lanes_of`) and
  `selection_eval.py` (BigQuery lanes named by run) read 8-lane sets. Scorers in `results/pass8/`, `results/pass8f/`
  and `results/bq_pass8/`; error analysis in `results/pass8_anatomy/` (`anatomy8.py`, `rules8.py`,
  `make_packets8.py`, `aggregate8.py`, `READER_BRIEF.md`; packets and readings under `sqlite/`; q36fe8 under `sqlite_fe8/` with `fe8_extra.py` and `support_headstart.py`; `--rule nov26` scores the Nov 26 rule).
- **Scorers cited by path (moved Nov 30).** `nl2sql-v2/scripts/judge_scoring/`: `pool_losses.py`, `score_bf16.py`,
  `score_pass8f.sh`, `e2e8.py`, `build_hybrid.py`, `test4_headstart.py`, `score_27b.py`, `score_v4.py`,
  `v4fl_reasons.py`, `cross_judges.py` (27B against 35B), `score_rf.py`. They lived in `results/` (not tracked) and
  give the same output from their new place. They still read their inputs from `results/`.
- **Results on Babel.** `/data/user_data/dpalagan/{judge-data,nl2sql-sel}/results/`; pass@8 in `~/pass8`, `~/pass8f`,
  `~/bq_pass8` and `~/judge-tmp/{pass8,pass8f,bq_pass8}`.
