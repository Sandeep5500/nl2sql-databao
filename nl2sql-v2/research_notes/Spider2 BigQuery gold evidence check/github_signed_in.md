# Spider 2.0-Lite BigQuery golds: signed-in GitHub search for outside evidence

Research date: 2026-11-20. Searcher: Claude, in the user's signed-in Chrome (own tab only), GitHub web search (code, issues, pull requests, discussions, commits), plus reading repository pages. Read-only: nothing was run, posted, starred or downloaded; no SQL was executed anywhere.

Scope: 14 priority ids (bq019 bq108 bq419 bq120 bq326 bq009 bq275 bq374 bq376 bq424 bq203 ga014 ga022 ga005) and 62 secondary ids, in Lite form (`bq009`) and Snow form (`sf_bq009`). The xlang-ai/Spider2 issue tracker was not re-read (already covered in `Spider2 Lite BigQuery gold error survey/official_spider2_sources.md`).

Kinds used below: **(a)** says a gold is wrong; **(b)** changes or skips a gold without saying why (or for a tooling reason); **(c)** an independent answer; **(d)** just a copy.

"Ours" means our Nov 2026 audit values as listed in the task brief. Date = commit or page date where visible.

---

## 1. What is new compared with the earlier survey

The earlier survey (API search) found: Spider2-E drift removals (sf_bq009, sf_bq275, sf_ga014), ReFoRCE's May–July 2025 `SKIP_GOLD_SQLS` (bq374), tabulaflow config patches, schemagraph, sieval, NeMo Gym, the apavlovskii thesis (run 6 error analysis), and UIUC. New here:

1. **schemagate published gold-blind answers for all 205 Lite BigQuery tasks (run 2026-10-24).** Its result files match our values for bq009, bq108, bq275, bq374 and bq376, which the official evaluator scored 0. It also matches ours on bq120 and bq326, both scored 1. For bq019 it gives the Springfield answer (file d), scored 1. It makes no claim about the golds.
2. **chaozwn/SPIDER2 has a `gold_incorrect.csv`.** It lists 5 priority Snow twins (sf_bq009, sf_bq275, sf_bq374, sf_bq376, sf_ga005) and 5 secondary ones (sf_bq067, sf_bq102, sf_bq111, sf_bq165, sf_ga020). It gives no reasons. It was created 2026-07-08 with sf_bq009 as the first entry.
3. **isitright `gold_trust.json` (Nov 2026)** reruns gold SQL on live BigQuery and compares it with the gold files. It labels bq120 "trusted" because the gold SQL reproduces file d, which lacks Cook County. It labels secondary bq045, bq290 and ga019 untrusted, saying the result matches none of the files.
4. **More independent bq009 answers equal to 118,015.76** come from C-CaSE's AutoLink run and a DSR-Lite gpt-4o run. C-CaSE's AutoLink and SlayQL runs both give the Springfield answer for bq019.
5. **apavlovskii SnowRAG Run 9 (2026-04-11)** reports gold-matches for sf_bq009 and sf_bq374. Gold output was used in candidate scoring, so these matches are oracle-assisted, not independent.
6. **ReFoRCE (Snowflake-Labs and its forks) still ships the pre-rewrite Snow golds.** These include sf_bq009 = 118015.76 and sf_bq374 = 0.30848, which equal our values. They are a copy, and the earlier notes already knew these values from git.
7. **SKALPEL (KyleLuoma) excludes the gold SQL** of bq009, bq275, bq374 and ga022, plus 7 secondary ids, for a parser reason ("Has identifier * regex").
8. **magic-YuanTian/data-task (Oct 2026)** reports secondary bq051 is "Not reproducible" because no GHCN station gives the gold split.
9. **Spider2-E** keeps the upstream gold verbatim for the other 11 priority ids. Its §3 adds a new gold variant for secondary sf_bq111 (an engine difference).
10. **siddhartha-gadgil/LeanDatabase CrossSkill** holds equivalence proofs between independently written SQL answers. They are not about the gold, and give no values.

No GitHub issue, PR or discussion outside xlang-ai/Spider2 argues that any of our 14 golds is wrong.

---

## 2. Findings that bear on the 14 priority ids

### 2.1 schemagate gold-blind run (kind c, all 14 ids)
- **Where:** [ashishsinha1602/schemagate `benchmarks/results/spider2_lite_bigquery/`](https://github.com/ashishsinha1602/schemagate/tree/HEAD/benchmarks/results/spider2_lite_bigquery)
- **Commit:** b25dd8a, 2026-10-23 23:37 EDT, "bench: Spider 2.0-lite BigQuery (94/205 = 45.9) ...".
- **Setup:** schemagate + Claude Sonnet 5.5, one query per question, run on live BigQuery on 2026-10-24.
- **Gold access:** README: "Nothing reads the gold SQL or the gold results."
- **Scoring:** the official `evaluate.py` scored the run; its output is in `claude-sonnet-5-5.eval.txt` and gives per-id 0/1.
- **Files:** per-task `<id>.csv` (result), `<id>.sql` and `<id>.trace.md`.

| id | schemagate result (`claude-sonnet-5-5/<id>.csv`) | eval | vs ours / gold |
|---|---|---|---|
| bq009 | `(direct),118015.76` | 0 | = our with-August-day value; gold 4,659.15 |
| bq019 | NEW YORK 21656.26, BOSTON 18323.85, SPRINGFIELD 15290.64 | 1 | = gold file d (the reading we call wrong) |
| bq108 | `percentage 10.158162927668586` | 0 | ≈ our unmeasured ~10%; gold 16.32 / 15.38 |
| bq120 | 06037 533894; **17031 480564** (Cook 2nd); 48201; 42101; 26163; 04013; 32003; 06071; 48113; 12011 | 1 | = files a–c reading (ours) |
| bq203 | Manhattan 152/45/29.61; Queens 82/14/17.07; Brooklyn 171/24/14.04; Bronx 69/9/13.04 | 0 | matches no gold file |
| bq275 | 230 visitor ids (231-line CSV) | 0 | = our 230; gold lists 33/23/37/8 |
| bq326 | `num_countries 64` | 1 | = ours (64) |
| bq374 | `percentage 0.30793772774371425` | 0 | ≈ our ~0.308%; gold 0.152247% / 0.04% |
| bq376 | 62 neighborhoods, all with nonzero incident counts | 0 | = our 62; gold file a has 117 rows with zero crimes |
| bq419 | TX, OK, KS, LA, MO | 0 | differs from gold totals list |
| bq424 | header only (empty) | 0 | no answer |
| ga005 | 11 cohorts 2018-07-09…09-17, week-2 rates 17.24, 19.76, 20.21, … | 0 | matches neither gold file |
| ga014 | 9 channels: Organic Search 58925, Unassigned 46977, Direct 15520, Referral 8337, Paid Search 3200, Affiliates 225, Organic Video 87, Email 66, Organic Social 31 | 0 | 9 channels, not the gold's 5 (fits our critique) |
| ga022 | 0.2122905 / 0.0865922 / 0.0642458 (= 76, 31, 23 of 358) | 0 | matches no gold file (cohort 358 = file a's cohort) |

- **Quote (README, copied into isitright):** "Nothing reads the gold SQL or the gold results."
- **Caveat:** this is one LLM pipeline run, not a human verdict. It does not say any gold is wrong.

### 2.2 chaozwn/SPIDER2 `gold_incorrect.csv` (kind a, no reasons)
- **File:** [chaozwn/SPIDER2 `gold_incorrect.csv`](https://github.com/chaozwn/SPIDER2/blob/HEAD/gold_incorrect.csv). This is a Spider2 fork worked on by chaozwn, yansf and Kyrie35 (208 "feat:" commits, July 2026).
- **History:** [file history](https://github.com/chaozwn/SPIDER2/commits/HEAD/gold_incorrect.csv)
  - Created 2026-07-08 (2fd3243) with a single entry, `sf_bq009`.
  - Last edited 2026-07-23 (9dcc5a3, yansf).
  - Commit messages are only "feat: gold_incorrect" or "feat: update". The file holds bare ids.
- **Current list (35 ids):** sf_bq165, sf_bq430, sf_bq450, sf_local344, sf_ga020, **sf_ga005**, sf008, sf018, sf037, sf006, sf012, **sf_bq009**, sf013, sf009, sf029, sf_bq023, sf_bq024, sf_bq038, sf_bq063, sf_bq067, sf_bq102, sf_bq111, sf_bq137, sf_bq256, sf_bq307, **sf_bq374**, **sf_bq275**, **sf_bq376**, sf_bq425, sf040, sf_bq152, sf_local003, sf_ga028, sf_bq276, sf_local331.
- **sf_bq169:** commit [eac15a5](https://github.com/chaozwn/SPIDER2/commit/eac15a5) (2026-07-20) "feat: update sf_bq143 submission and mark sf_bq169 incorrect" added it. It is not in the current list.
- **Priority ids in the list:** sf_bq009, sf_bq275, sf_bq374, sf_bq376, sf_ga005.
- **Overlap with Spider2-E** (counted against the Spider2-E README):
  - 15 of the 35 entries are Spider2-E removals: sf006, sf008, sf009, sf012, sf013, sf029, sf037, sf040, sf_bq009, sf_bq024, sf_bq063, sf_bq102, sf_bq165, sf_bq256, sf_bq275.
  - 4 more are Spider2-E §3 engine-variant ids: sf_bq111, sf_bq276, sf_bq430, sf_local344.
  - So for sf_bq009 and sf_bq275 the list may simply follow Spider2-E's drift verdict.
  - sf_bq374, sf_bq376 and sf_ga005 are not in Spider2-E's lists, so for these three the label is the team's own. They give no reasons. The link to Spider2-E is an inference.
- **The team's own Snow answers** (`spider2-snow/evaluation_suite/example_submission_folder_csv/`), kind c:
  - sf_bq009: `(direct), 0.12` in REVENUE_DIFFERENCE_MILLIONS, which is ≈ 118,015.76 / 10^6 (my inference).
  - sf_bq374: `CONVERSION_PCT 0.29`.
  - sf_bq275: 812 ids.
  - sf_bq376: header only.
  - sf_ga005: 11 cohorts, 39.10, 29.53, 32.30, …
- **Other submissions, judged copies:**
  - sf_ga014 ([a45ccc8](https://github.com/chaozwn/SPIDER2/commit/a45ccc8), 2026-07-21) is identical to gold `ga014_a.csv`, header included. Kind d.
  - sf_bq424 ([6a0a5fd](https://github.com/chaozwn/SPIDER2/commit/6a0a5fd), 2026-07-21) has gold `bq424_d` values (Brazil 9.3166e12 first) under the team's own header. Kind c or d.
- **Related:** the same user opened xlang-ai/Spider2 #195 (2026-05-25), "[Spider2-Snow] external knowledge documents inconsistent with gold answers". That thread is in the tracker covered earlier, and none of our ids was found there.

### 2.3 isitright gold-trust labels (bq120; kind: consistency label, not a verdict)
- **PR #9:** [isitright-ai/isitright PR #9](https://github.com/isitright-ai/isitright/pull/9), "Release 0.7: warehouse dialects", merged about 2026-11-07. It adds a Spider 2.0-lite BigQuery demo of 73 tasks: those with gold SQL that schemagate's run scored correct ([selection.json](https://github.com/isitright-ai/isitright/blob/develop/examples/sql/spider2/selection.json)).
- **PR #10:** [PR #10](https://github.com/isitright-ai/isitright/pull/10): "Gold trusted labels computed from the step 4 rerun ... 57 true, 13 false, 3 not run."
- **bq120:** [gold_trust.json](https://github.com/isitright-ai/isitright/blob/develop/examples/sql/spider2/gold_trust.json) says "the gold SQL's result on the real data equals Spider's result file bq120_d.csv" and marks it trusted.
  - So on live data the gold SQL produces file d, the one without Cook County.
  - schemagate's candidate ([candidate/bq120.sql](https://github.com/isitright-ai/isitright/blob/develop/examples/sql/spider2/candidate/bq120.sql); SNAP Date = 2017-01-01 joined to ACS county_2017_5yr) puts Cook second and was scored correct.
  - This does not say which reading is right.
- **PR #9 overall:** "for the 20 that do not [agree], the candidate matches one of Spider's accepted result files, which the gold SQL does not." No per-id list is given in the PR.
- **Other priority ids:** none are in the 73-task demo.

### 2.4 C-CaSE comparison report (bq009, bq019; kind c)
- **Where:** [MDS06-Monash-2026/C-CaSE `run/llm_analysis_context.md`](https://github.com/MDS06-Monash-2026/C-CaSE/blob/main/run/llm_analysis_context.md), committed 2026-06-16. It is generated by `run/compare_batch_ex.py` and lists "Persistently Failing" cases, where both models failed.
- **bq009 (line ~3479):**
  - Gold `('(direct)', '4659.15')`.
  - AutoLink gave `('(direct)', '118015.76')`.
  - SlayQL gave `('(direct)', '0.12')`.
- **bq019 (line ~2938):**
  - The gold rows compared are NY/Baltimore/Boston (file a).
  - AutoLink **and** SlayQL both gave New York 21656.2584, Boston 18323.8532, Springfield 15290.6412, which is file d.
- **Labels:** the script tags rows not in the gold "Example Extra Rows (Hallucinated or wrong filter)". That is an automated diff label against one gold file, not a judgment.

### 2.5 apavlovskii/TEXT2SQL (HSE thesis repo)
- **Run 9 report, 2026-04-11** ([benchmark_run_9_report.md](https://github.com/apavlovskii/TEXT2SQL/blob/main/rag_snow_agent/reports/experiments/benchmark_run_9/benchmark_run_9_report.md)), kind c but oracle-assisted:
  - sf_bq009 and sf_bq374 are listed as "Gold-matched instances (New in Run 9)".
  - sf_bq275 failed: "Gold expects 8–37 rows depending on variant; the system returned different sets".
  - The strategy is "Best-of-8 candidates, 4 repair iterations, gold-output verification".
  - The [run 9 doc](https://github.com/apavlovskii/TEXT2SQL/blob/main/docs/benchmarks/benchmark_run_9_2026_04_11_1545.md) shows gold verification feeds candidate scoring: before the fix, "gold-mismatch candidates scored 0.0".
  - No SQL or values are published for run 9.
- **Run 8 analysis** ([ga360_analysis.md](https://github.com/apavlovskii/TEXT2SQL/blob/main/rag_snow_agent/reports/experiments/benchmark_run_8/ga360_analysis.md)): "For sf_bq009 (gold: `(direct), 4659.15`), the query likely returns the raw undivided revenue value." The team treats the gold as right.
- **DSR-Lite gpt-4o run** (`DSR-SQL/DSR_Lite/spider2-lite/evaluation_suite/gpt-4o-test1/bq009.csv`), kind c: `(direct),126887.8,8872.04,118015.76000000001`, that is max month, min month and difference.
- **Vendored ReFoRCE gold** (`ReFoRCE/spider2-snow/evaluation_suite/gold/exec_result/`), kind d: pre-rewrite sf_bq009 `118015.76`, sf_bq374 `0.30848403950198222`, sf_bq419 Te 24336 …, sf_bq275 list.

### 2.6 Snowflake-Labs/ReFoRCE (kind d; and kind b in forks)
- **Vendored gold:** [spider2-snow gold exec_result](https://github.com/Snowflake-Labs/ReFoRCE/tree/main/spider2-snow/evaluation_suite/gold/exec_result) still holds single-file pre-rewrite golds:
  - sf_bq009 `(direct),118015.76`
  - sf_bq374 `0.30848403950198222`
  - sf_bq019 NY/BOSTON/BALTIMORE ranks
  - sf_bq120 with no Cook County (06037, 48201, 42101, …)
  - sf_bq424 under an old reading (India 24207420537.1, Mexico, China …)
- **Effect:** anyone scoring with ReFoRCE's vendored suite is scored against values that agree with ours on bq009 and bq374.
- **`SKIP_GOLD_SQLS` (bq374) and `WRONG_GOLD_TABLES`**, no reasons, kind b. They survive in 5 files across forks: matthjs/ReFoRCE, jumperchen/ReFoRCE, novigenix/ReFoRCE (`methods/ReFoRCE/reconstruct_data.py`) and Hyubbbb/T2S_reforce (2 files). The earlier notes found only Hyubbbb.
- **Issues:** ReFoRCE issues #1–#10 contain nothing about golds. #9 points to [xxxbrem/example-logs-gpt4o](https://github.com/xxxbrem/example-logs-gpt4o), whose logs cover only Snow tasks that have gold SQL (sf_bq012…sf_bq455, sf_ga001), none of ours.

### 2.7 KyleLuoma/SKALPEL-subsetting-evaluation (kind b, tooling reason)
- **Where:** [Spider2NlSqlBenchmark.py](https://github.com/KyleLuoma/SKALPEL-subsetting-evaluation/blob/main/src/NlSqlBenchmark/spider2/Spider2NlSqlBenchmark.py), list `exclude_from_eval`, which drops gold SQL files from its schema-subsetting evaluation.
- **Priority ids:** bq009, bq275, bq374, ga022, each marked `# Has identifier * regex` (wildcard tables).
- **Secondary ids:** bq002, bq008, bq112, ga004, ga010, ga019, ga020, same reason.
- **Also:** a fork, ViniciusKurek/SKALPEL-subsetting-evaluation-fork.
- **Meaning:** this is a parser limitation, not a correctness claim.

### 2.8 HKUSTDial/DeepEye-SQL (kind c, SQL only)
- **What:** `results/spider2-lite/deepseek-r1/<id>.sql` and `results/spider2-snow/deepseek-r1/sf_<id>.sql` exist for all 14 ids (default branch 252ab45; plus 4 forks). No values are published.
- **Readings, inferred from the SQL text only (not executed):**
  - [sf_bq009.sql](https://github.com/HKUSTDial/DeepEye-SQL/blob/HEAD/results/spider2-snow/deepseek-r1/sf_bq009.sql) unions GA_SESSIONS_20170101…20170801, including Aug 1, and takes monthly max − min / 10^6. That is the 118,015.76 reading.
  - Lite bq424.sql sums all years, which is the gold-d reading.

### 2.9 Spider2-E (EmergenceAI), beyond the earlier notes
- **Removals (known):** the [README](https://github.com/EmergenceAI/Spider2-E/blob/HEAD/README.md) removes sf_bq009 ("Revenue difference value drifted (4659.15 → 32785.17)"), sf_bq275 and sf_ga014.
- **Retained golds (path search, 34 files):** the other 11 priority twins keep the upstream gold files verbatim. These include sf_bq019_d (SPRINGFIELD 3540), sf_bq108_a/b (16.32 / 15.38), sf_bq374_a/b (0.152247 / 0.04), sf_bq376_a, sf_bq120_d and sf_bq326_a/b (64 / 65). The README says "For every instance not listed in §1–§3, the upstream gold artifacts are kept verbatim". So Emergence's mismatch review did not dispute these 11.
- **Removal commit:** [0c8f9f0](https://github.com/EmergenceAI/Spider2-E/commit/0c8f9f0) (2026-04-28), "Remove 19 data-drift instances from Spider2-E".
- **Reclassification commit:** [ead4800](https://github.com/EmergenceAI/Spider2-E/commit/ead4800) (2026-04-29) cites `pralhad/RESULTS_ANALYSIS.md`. No public copy was found (code search "RESULTS_ANALYSIS spider2" gave 49 hits, none Emergence).
- **PRs:** Spider2-E PRs #1–#5 are dependency bumps.

### 2.10 Other repos the brief named
- **siddhartha-gadgil/LeanDatabase `Bench/CrossSkill`** (351 records; e.g. `Problems/sf_bq108_eq_0_2.lean`, `Proven/sf_bq019_eq_0_1.lean`):
  - [Proven/README.md](https://github.com/siddhartha-gadgil/LeanDatabase/blob/main/Bench/CrossSkill/Proven/README.md): each file "proves via sql_equiv that independently-written SQL answers to one question denote the same relation". `eq_i_j` means variant i ≡ variant j.
  - The variants are LLM-written SQL, not gold variants. Counterexamples exist only for sf_bq118, sf_bq156, sf_bq157 and sf_local133.
  - No values. Kind: independent SQL, not about gold.
- **TextQLLabs/Argo-Bench and Decision-Bench `analysis/spider2/`:** `spider2_shape.json/.py` is a structural census ("How enterprise-shaped is Spider 2.0?": provenance, synthetic tables, tables read). Org search for spider2 with gold, drift, wrong or ambiguous found 6 files, all census. Kind d/none.
- **MrBlankness/SchemaCompression:** `SQL_EX/<method>/sf_<id>/result.sql` only, no values. The ApexSQL, AutoLink and ReFoRCE (±DBCC) folders for sf_bq374 and sf_ga005 are empty. Kind c without values.
- **vdavamse/schemagraph:** only `bench_results/*.csv` schema-linking rows for priority ids. A repo search excluding those found 0.
- **Rockfish-Data/agentfuel_paper:** copies of `spider2-snow.jsonl` and `spider2snow_gold_sql.csv`. Kind d.
- **robertgeraldsenasin/ProgLang_ErrorPropagation:** only evaluation-suite README copies. Kind d.
- **uiuc-kang-lab/text_to_sql_benchmarks:** the audited set is still Snow gold-SQL tasks only. No priority id appeared in any signed-in search hit.
- **sieval, NVIDIA-NeMo/Gym, megagonlabs/tabulaflow:** repo-scoped regex for the 14 priority ids found 0 each. Their known secondary-id content is unchanged (sieval bq151/bq161 crash; tabulaflow bq169/bq389 patches, commit da4faa4 "Patch sf_bq389 sf_bq169", 2026-02-21).
- **nodal-data/spider2-claude-code:** 0 hits for the 14 ids.

---

## 3. Findings for the secondary ids

| id(s) | Source | What it says | Kind |
|---|---|---|---|
| bq051 | [magic-YuanTian/data-task `sources/nyc/README.md`](https://github.com/magic-YuanTian/data-task/blob/HEAD/sources/nyc/README.md) (sources fetched Oct 2026) | "Not reproducible: bq051 (no GHCN station gives the gold split)"; bq202 reproduced ("count 1943") | a-weak (not reproducible from public NOAA files) |
| bq045, bq290, ga019 | isitright `gold_trust.json` | gold SQL result "equals none of Spider's 4 result files (the data may have changed ..., or the gold SQL is not the query behind them)", trusted false | a-weak (inconsistency flag, no verdict) |
| bq161, bq198, bq199, ga010 | isitright `gold_trust.json` | gold SQL result equals file a / a / e / d, trusted true | consistency label |
| sf_bq067, sf_bq102, sf_bq111, sf_bq165, sf_ga020 (+ sf_bq169 once) | chaozwn/SPIDER2 `gold_incorrect.csv` | bare list, no reasons | a (no reasons) |
| sf_bq111 | Spider2-E README §3 | adds `sf_bq111_f.csv`: "BigQuery `corr_pvalue` UDF has no Snowflake equivalent" | b (variant added, engine reason) |
| sf_bq102, sf_bq130, sf_bq165, sf_bq366 | Spider2-E README §1b | drift removals | known (earlier notes) |
| bq389 | schemagate `claude-sonnet-5-5.eval.txt` (2026-10-24) | "bq389: multi-compare against [bq389_a…g.csv] failed: positional indexers are out-of-bounds" | independent log of the config defect (matches our static finding and tabulaflow) |
| bq002, bq008, bq112, ga004, ga010, ga019, ga020 | SKALPEL `exclude_from_eval` | "# Has identifier * regex" | b (tooling) |
| bq002, bq008, bq022, bq034 | C-CaSE `llm_analysis_context.md` | listed as persistently failing; outputs vs one gold file | c |
| secondary ids in schemagate eval | schemagate | scored 1: bq045, bq051, bq161, bq186, bq198, bq199, bq208, bq230, bq290, bq362, bq461, ga009, ga010, ga019, ga030; others 0; bq185 and bq287 have no CSV | c (scores only; result CSVs exist per id) |
| bq045, bq397, ga010 | wojoe-444/Kumo-BigQuery-Prover PR #17 | known | known |
| bq234 | skadel/mocksql PR #27 | harness bug ("bq234 total_day_supply not found"), not gold | none |
| bq045, bq290 | apavlovskii run 12 comparison | SnowRAG ✓, ReFoRCE ✗ | known |

---

## 4. Searches run, with result counts

GitHub web search (signed in). Code-search counts are files; "NOT path:…" filters are as typed. Issue, PR and discussion searches exclude `repo:xlang-ai/Spider2`. Note: an issue search with parentheses around OR terms returned 0 even for known hits; plain `a OR b` works up to 5 ORs (checked against ReFoRCE #2 for bq102). Slow regex queries needed a wait, or the page text lagged one query behind; counts below are from verified pages.

### 4.1 Code: priority ids, Snow form (`"sf_<id>" NOT path:exec_result NOT path:*.jsonl`)
| query | count | notes |
|---|---|---|
| "sf_bq108" | 26 | LeanDatabase, DeepEye(+4 forks), SchemaCompression, justinl66 log, AshwinR lists, TextQL ×2, Tyferse logs, schemagraph |
| "sf_bq019" | 32 | same set + LeanDatabase Proven |
| "sf_bq419" | 30 | same + apavlovskii (known) |
| "sf_bq120" | 28 | same set |
| "sf_bq326" | 24 | same set |
| "sf_bq009" | 111 | ~30 copies of example_submission_folder_csv / README; Spider2-E README; Self-Evolving-Agents-Double-Ratchet (comment) |
| "sf_bq009" + NOT path:evaluation_suite | 37 | apavlovskii reports, SHUBINDENIS, schemagraph, xxy1103 blog |
| "sf_bq275" | 32 | Spider2-E README; apavlovskii run reports; xxy1103 harness test |
| "sf_bq374" | 37 | apavlovskii; SchemaCompression empty result.sql |
| "sf_bq376" | 13 | same set |
| "sf_bq424" | 18 | same set |
| "sf_bq203" | 24 | same set |
| "sf_ga014" | 19 | Spider2-E README; SchemaCompression |
| "sf_ga022" | 36 | Datus-agent test fixtures (~20 forks) |
| "sf_ga005" | 39 | Datus-agent fixtures |

### 4.2 Code: priority ids, Lite form and words
| query | count | notes |
|---|---|---|
| /\bbq108\b/ NOT path:exec_result NOT path:*.jsonl | 110 | mostly noise (domains, spreadsheets); AutoLink data, schemagraph, TK-Boost, C-CaSE |
| /\bbq108\b/ AND (spider OR gold OR bigquery OR sql) … | 69 | adds SHUBINDENIS gold-SQL table audit, ic-htw question copy |
| /\b(sf_)?bq108\b/ AND (wrong OR incorrect OR mismatch OR drift OR skip OR exclude OR ambiguous OR noisy OR broken OR fix) NOT exec_result NOT spider2-*.jsonl NOT *eval.jsonl | 111 | question-text copies; nothing on gold |
| /\bbq108\b/ (md, py, txt, ipynb, tex, yaml, yml) | 31 | noise + ic-htw copy + Tyferse logs |
| /\b(14 priority ids)\b/ AND (spider OR bigquery OR gold) (md, py, txt, ipynb, tex, yaml, yml) | 140 (144 with rst/toml) | README copies, SHUBINDENIS, SKALPEL, C-CaSE, ReFoRCE forks with SKIP lists, paper texts; GA00x noise |
| repo:apavlovskii/TEXT2SQL (path:sf_bq009 OR path:sf_bq374 OR path:sf_bq275 OR path:sf_bq419) | 20 | vendored pre-rewrite golds; gpt-4o outputs |
| repo:apavlovskii/TEXT2SQL (4659 OR 0.152247 OR "sf_bq374") NOT path:exec_result | 100+ | ga360_analysis (gold 4659.15) |
| repo:apavlovskii/TEXT2SQL ("gold-output verification" OR "gold_dir" OR "gold verification") | 46 | gold used in candidate scoring |
| repo:EmergenceAI/Spider2-E path:/sf_(14 ids)/ | 34 | gold files kept for 11 ids; none for sf_bq009/275/ga014 |
| repo:HKUSTDial/DeepEye-SQL path:results/spider2-lite path:/(14 ids)\.csv/… (.sql) | 14 | SQL for all 14 |
| repo:HKUSTDial/DeepEye-SQL path:results NOT path:*.sql | 1 | bird-dev json only |
| repo:Snowflake-Labs/ReFoRCE path:/(14 ids)/ NOT evaluation_suite NOT resource | 0 | no per-instance outputs |
| repo:Snowflake-Labs/ReFoRCE path:/exec_result\/sf_(bq009\|bq374\|bq019\|bq424\|bq120)/ | 5 | pre-rewrite golds |
| repo:xxxbrem/example-logs-gpt4o path:/(14 ids)/ | 0 (indexing); browsed: none of ours | |
| repo:MDS06-Monash-2026/C-CaSE /\b(12 priority ids)\b/ | 6 | linking stats only |
| repo:MDS06-Monash-2026/C-CaSE path:llm_analysis_context.md /Persistently Failing: …/ | 16 matches | bq019, bq009 + secondary bq002, bq008, bq022, bq034 |
| repo:Rockfish-Data/agentfuel_paper /\b(sf_)?(bq\|ga)\d{3}\b/ | 2 | copies |
| repo:robertgeraldsenasin/ProgLang_ErrorPropagation /(14 ids)/ NOT exec_result NOT *.jsonl | 2 | README copies |
| repo:nodal-data/spider2-claude-code /(14 ids)/ | 0 | |
| repo:vdavamse/schemagraph /(14 ids)/ NOT path:bench_results/spider2_ | 0 | |
| repo:scitix/sieval /(14 ids)/ | 0 | |
| repo:NVIDIA-NeMo/Gym /(14 ids)/ | 0 | |
| repo:megagonlabs/tabulaflow /(14 ids)/ | 0 | |
| repo:YangHaolin0526/HarnessSQL /\b(sf_)?(bq\|ga)\d{3}\b/ | 0 | |
| repo:GSY707/NL2SQL_experiment /\b(sf_)?(bq\|ga)\d{3}\b/ | 0 | |
| repo:isitright-ai/isitright /\b(bq\|ga)\d{3}\b/ | 0 (repo being indexed); browsed directly | |
| repo:ashishsinha1602/schemagate path:/(14 ids)\.csv/ | 0 (repo being indexed); browsed directly | |
| org:TextQLLabs spider2 (gold OR drift OR wrong OR ambiguous) | 6 | census code |
| repo:siddhartha-gadgil/LeanDatabase crossskill | 100+ | CrossSkill bench |
| repo:siddhartha-gadgil/LeanDatabase (spider2 OR "cross-skill" OR "crossskill corpus") path:*.md | 1 | Proven/README |
| repo:KyleLuoma/SKALPEL-subsetting-evaluation path:Spider2NlSqlBenchmark.py (bq009 OR … OR gold) | 1 | exclude_from_eval |

### 4.3 Code: values (independent-answer hunt)
| query | count | notes |
|---|---|---|
| (32785.17 OR 118015.76 OR 4659.15) NOT path:exec_result | 124+ | relevant: Spider2-E README, C-CaSE; rest noise |
| ("15290.64" OR "480564" OR "1103089536703" OR "9316572339231") NOT path:exec_result | 585k | noise |
| ("15290.64" OR "1103089536703" OR "9316572339231" OR "1.103089536703" OR "9.316572339231") NOT path:exec_result | 1k | noise (Gapminder chn 2020 DT.DOD.DLXF.CD 1103089536703.9 incidental) |
| path:/(14 ids)\.csv$/ NOT exec_result NOT gold NOT example_submission_folder_csv | 15 | DSR-Lite gpt-4o bq009 = 118015.76; apavlovskii gpt-4o outputs; Canadian gauge-station noise |

### 4.4 Code: secondary ids
| query | count | notes |
|---|---|---|
| /\bsf_(bq002…bq112, 20 ids)\b/ + exclusions | 27 | Spider2-E (sf_bq102, sf_bq111), FlexSQL, apavlovskii, isitright correct_ids, SHUBINDENIS |
| /\bsf_(bq130…bq308, 21 ids)\b/ + exclusions | 16 | known only |
| /\bsf_(bq330…ga031, 21 ids)\b/ + exclusions | 11 | known only |
| /\b(bq002…bq130, 21 ids)\b/ AND (spider OR gold) (prose files) NOT evaluation_suite NOT logs | 122 | magic-YuanTian/data-task (bq051), nodal-data, finer-sql, Spider2_MultiAgent_Research, isitright eval copy, noise |
| "Exclusions" used | | NOT path:exec_result, *.jsonl, Bench/CrossSkill, SQL_EX, results/spider2-snow, spider2_shape.json, bench_results, evaluation_suite, logs, schema_recall_spider2.py |

### 4.5 Code: generic terms
| query | count | notes |
|---|---|---|
| SKIP_GOLD_SQLS OR WRONG_GOLD_TABLES | 5 | ReFoRCE forks + Hyubbbb |
| spider2 ("wrong gold" OR "incorrect gold" OR "gold is wrong" OR "gold answer is wrong" OR "gold is incorrect") | 16 | none of our ids |
| spider2 ("label error" OR "annotation error" OR "label noise" OR "annotation errors" OR "label errors") | 106 | citations of Jin et al.; no ids |
| Haversine spider2 gold | 205 | sf_local009/010; spider2-dbt airport task |
| spider2 ("data drift" OR drifted OR "no longer reproducible" OR unreproducible OR "not reproducible") NOT repo:EmergenceAI/Spider2-E | 171 | doc copies, HarnessSQL "unreproducible tasks" (no bq ids), sieval notes |
| RESULTS_ANALYSIS spider2 | 49 | SHUBINDENIS only |
| schemagate spider2 | 9 | isitright copies; Lifesight notes |
| path:/(gold_incorrect\|incorrect_gold\|wrong_gold\|bad_gold\|gold_errors\|gold_issues\|gold_wrong\|noisy_gold\|gold_bugs)/ | 118 | none Spider2 (DABStep bad_golds etc.) |
| same + skip/exclude/blacklist/denylist/known_issue paths AND /\b(sf_)?(bq\|ga)\d{3}\b/ | 40+ (timeout) | noise |
| (gold_incorrect OR incorrect_gold OR wrong_gold OR bad_gold OR gold_errors OR bad_golds OR "gold incorrect" OR "incorrect gold" OR "wrong gold") AND (spider2 OR spider OR "sf_bq") | 121 (timeout) | Spider 1 / BIRD tools; nothing on our ids |

### 4.6 Issues / PRs / discussions / commits (excluding xlang-ai/Spider2)
| query | issues | PRs | discussions | commits | notes |
|---|---|---|---|---|---|
| bq019 OR bq108 OR bq419 OR bq120 OR bq326 OR bq009 | 2 | 5 | 0 | 27 | all noise or maintainer commits in forks (de4e5ab, 84b0c22, c2521ae); Spider2-E 0c8f9f0; SHUBINDENIS 7da3c7b |
| bq275 OR bq374 OR bq376 OR bq424 OR bq203 OR ga014 | 6 | 5 | 0 | 16 | noise; Spider2-E; chaozwn a45ccc8, 6a0a5fd; af13359 in forks |
| ga022 OR ga005 | 3 | 12 | 1 | 32 | noise (GPU node, battle and lint codes) |
| sf_bq019 OR sf_bq108 OR sf_bq419 OR sf_bq120 OR sf_bq326 OR sf_bq009 | 0 | 0 | 0 | 15 | maintainer commits in forks; Spider2-E 0c8f9f0 |
| sf_bq275 OR sf_bq374 OR sf_bq376 OR sf_bq424 OR sf_bq203 OR sf_ga014 | 0 | 0 | 0 | 3 | Spider2-E; chaozwn ×2 |
| sf_ga022 OR sf_ga005 | 0 | 0 | 0 | 0 | |
| bq002 … bq045 (6) | 10 | 28 (4 after dropping AkashicNET/BibleQuest) | 0 | – | Kumo PR #17 (known) |
| bq051 … bq067 (6) | 2 | 3 | 0 | – | noise |
| bq076 … bq103 (6) | 2 | 1 | 0 | – | ReFoRCE #2 (known) |
| bq111 … bq162 (6) | 6 | 8 | 0 | – | sieval #125 (known); noise |
| bq165 … bq199 (6) | 0 | 1 | 0 | 28 | chaozwn eac15a5 (sf_bq169 to gold_incorrect); tabulaflow da4faa4; Spider2-E ead4800; CI-hostname noise |
| bq202 … bq234 (6) | 0 | 1 | 0 | – | skadel/mocksql #27 (harness) |
| bq278 … bq330 (6) | 2 | 1 | 0 | – | noise |
| bq354 … bq366 (6) | 0 | 0 | 0 | 11 | chaozwn submissions (sf_bq356; bq360–457); b92f19e in forks |
| bq389 … bq441 (6) | 0 | 2 | 0 | – | Kumo PR #17 |
| bq461, ga004, ga009, ga010, ga019, ga020 | 15 | 20 | 0 | – | noise (GA0xx tags); Kumo PR #17 |
| ga030 OR ga031 | 7 | 0 | 0 | – | noise |
| "fix gold" spider2 | 4 | 5 | 0 | 6 | xlang dbt issues #223/#224/#227 and #195 (tracker, covered earlier); SignalPilot DBT gold fix; dbt agent |
| "update gold" spider2 (commits) | 3 | 10 | 0 | 8 | all lfy79001 e91d573 in forks |
| spider2 gold wrong | 6 | 41 | 0 | – | FengMaXu/yourdb #41/#187, isitright #9 (new), BitMind-AI/yugos #21, KumoSQL #272, schemagraph PRs; no gold claims on our ids |
| spider2 gold (discussions) | – | – | 0 | – | |
| "Spider2-E" (excl. xlang, Spider2-E) | 4 | 21 | 0 | – | noise (LinkAlign questions, research digests) |
| Snowflake-Labs/ReFoRCE issues (browsed) | 9 | – | – | – | nothing on golds |
| HKUSTDial/DeepEye-SQL issues (browsed) | 2 | – | – | – | irrelevant |
| EmergenceAI/Spider2-E PRs (browsed) | – | 5 | – | – | dependency bumps |
| isitright-ai/isitright PRs "gold" | – | 3 | – | – | #7, #9, #10 |

---

## 5. Caveats

- **Search coverage.** GitHub code search covers default branches only, and some repos (isitright, schemagate, example-logs-gpt4o) were "being indexed", so they were browsed directly. Results for slow regex queries were re-checked after a wait.
- **Independent runs are not verdicts.**
  - The schemagate, C-CaSE, DSR-Lite and chaozwn answers are LLM-system outputs.
  - The apavlovskii run-9 matches used the gold in selection.
  - None of these repos argues a gold is wrong except chaozwn's bare `gold_incorrect.csv` and magic-YuanTian's "not reproducible" note for bq051.
- **Snow vs Lite.** chaozwn and Spider2-E judge Snowflake twins. Our golds are the shared files, but a Snow-side "incorrect" or "drift" label may reflect Snowflake data, not BigQuery.
- **Unit differences.**
  - For bq009, 0.12 (chaozwn, SlayQL) is very likely the 118,015.76 quantity expressed in millions (118,015.76 / 10^6 ≈ 0.12). This is my inference; neither repo says so.
  - The gold's 4,659.15 equals neither.
