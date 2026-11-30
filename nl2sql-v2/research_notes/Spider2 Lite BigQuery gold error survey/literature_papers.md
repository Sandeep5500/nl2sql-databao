# Published papers and preprints on Spider 2.0 label quality, cross-checked against our 73 flagged BigQuery questions

Research date: 2026-11-19. This extends the Nov 18 notes ([literature_audits.md](/Users/deepikapalagani/Documents/nl2sql-databao/nl2sql-v2/research_notes/Spider2%20Lite%20BigQuery%20gold%20errors/literature_audits.md)) and does not repeat their details, except where I re-checked them. All work was read-only. No query was run against BigQuery, Snowflake or any cloud service. No credential file was opened. The UIUC repository contains `SAR-Agent/snowflake_credential.json`; it was neither downloaded nor opened.

**How the search was done**
- **Citation list.** The Semantic Scholar "cited by" list for arXiv 2411.07763 returned 411 citing papers, 314 of them with arXiv ids ([S2 API](https://api.semanticscholar.org/graph/v1/paper/arXiv:2411.07763/citations)). Google Scholar was not queried.
- **arXiv search.** An abstract search for "Spider 2.0" or "Spider2" returned 46 papers, 9 of them missing from the Semantic Scholar list ([arXiv API query](https://export.arxiv.org/api/query?search_query=abs:%22Spider%202.0%22%20OR%20abs:Spider2&max_results=400)).
- **Full-text scan.** I downloaded the full text of 329 papers (arXiv HTML, or the PDF when no HTML existed) and searched every one for three things:
  - instance ids (bq###, ga###, sf_bq###, sf_ga###);
  - gold-error phrases within 600 characters of a Spider 2 mention;
  - sentences that pair "gold", "annotation" or "label" with error, ambiguity, exclusion or correction words.

  Two downloads failed: 2512.06392 (RLAX) and 2611.22333 (MoL-SQL). Both are off-topic by title.
- **Other sources.** Targeted web searches, the papers' GitHub and Hugging Face repositories, OpenReview and its mirrors, the official Spider2 repository and data update log, and Emergence AI's Spider2-E.

"Full text" below means I read the passage in the paper itself; "search summary" means the claim comes only from a search result. Our verdicts come from [verdicts.json](/Users/deepikapalagani/Documents/nl2sql-databao/nl2sql-v2/research_notes/Spider2%20Lite%20BigQuery%20full%20label%20audit/verdicts.json), [second_check.json](/Users/deepikapalagani/Documents/nl2sql-databao/nl2sql-v2/research_notes/Spider2%20Lite%20BigQuery%20full%20label%20audit/second_check.json) and the two audit reports ([Nov 19](/Users/deepikapalagani/Documents/nl2sql-databao/nl2sql-v2/reports/Spider2%20Lite%20BigQuery%20full%20label%20audit.md), [Nov 18](/Users/deepikapalagani/Documents/nl2sql-databao/nl2sql-v2/reports/Spider2%20Lite%20BigQuery%20gold%20errors.md)).

## Q1. Which works audit Spider 2.0 annotations, and which of our 73 flagged questions do they cover?

### Takeaway
**One large audit, and it cannot reach our questions.** Only one published work audits Spider 2.0 gold labels at scale: Jin et al. (UIUC; PVLDB 19(5), 2026; arXiv 2601.08778). It checked only the 121 Snow tasks whose gold SQL was public at its Aug 20, 2025 snapshot. None of our 73 questions has a Snow twin with public gold SQL, so this audit cannot cover any of them, and it released no per-task verdict file.

**Spider2-E is the only overlap.** Emergence AI's Spider2-E (Snow only; repo May 5, 2026) is the only work that touches our questions. It removed 7 of our Snow twins as "live data drift": sf_bq009, sf_bq275, sf_ga014, sf_bq102, sf_bq130, sf_bq165 and sf_bq366. The other 66 it keeps byte-identical to upstream. It agrees with us that these 7 cannot be scored reliably. But its "drift" explanation conflicts with our evidence for bq009, bq275, ga014 and bq130.

**No work vouches for our labels.** No work examined any of our 73 questions and judged its gold correct.

### Cited Findings

#### Works found (all dates 2024–2026; "rewrite" means the maintainers' Oct 29 / Nov 2, 2025 replacement of every gold file)

| Work | Affiliation | Venue / id (version read) | Date | What it says about Spider 2.0 labels | Per-instance data released | Gold version used | Covers our 73? |
|---|---|---|---|---|---|---|---|
| Jin, Choi, Zhu, Kang, "Pervasive Annotation Errors Break Text-to-SQL Benchmarks and Leaderboards" ([arXiv HTML v3](https://arxiv.org/html/2601.08778v3)) | UIUC | PVLDB 19(5) 2026; arXiv 2601.08778 v3; earlier CIDR 2026 version | v1 13 Jan 2026, v3 19 Jan 2026 (still latest on 2026-11-19, [arXiv API](https://export.arxiv.org/api/query?id_list=2601.08778)) | 76 of 121 Snow public-gold tasks erroneous (62.8%); ambiguity counts as an error | Named examples only (22 ids in v3; sf_local015 in the supplement); copies of the 121 gold SQL; no verdict file | Pre-rewrite (Aug 20, 2025 snapshot) | None (structurally impossible, see below) |
| Emergence AI, Spider2-E plus blog "Spider2 Under the Microscope" ([README](https://github.com/EmergenceAI/Spider2-E); [blog](https://www.emergence.ai/blog/spider2-under-the-microscope-data-drift-engine-gaps-and-the-case-for-spider2-e)) | Emergence AI | GitHub release + blog | Repo created 2026-05-05; blog dated May 15 (2026); Snowflake runs "in late April 2026" | Removes 23 Snow tasks (20 drift, 3 revoked shares); adds 5 engine-difference variants; patches the evaluator; blames 28 of its own 32 non-exact matches on the benchmark | Yes: a corrected Snow release with a reason per removed task | Post-rewrite (its upstream count of 1,544 gold CSVs equals our clone after the rewrite) | **7 of 73 removed**; 66 kept unchanged |
| Liu, Xu, Lei, … Yu, McAuley, Yao, He, "Spider 2.0-AIFunc" ([arXiv HTML v1](https://arxiv.org/html/2607.06229v1)) | UC San Diego, Snowflake AI Research, Univ. of Hong Kong (includes Spider 2.0 authors) | arXiv 2607.06229 | 7 Jul 2026 | 7 of 30 universally failed sampled tasks (23%) show annotation issues (C5). These are AIFunc tasks, not original Spider 2.0 tasks | No ids | New tasks derived from Snow | None |
| Klopfenstein, He, Tremante, Wang, Narodytska, Wu, "SpotIt" ([arXiv HTML v2](https://arxiv.org/html/2510.26840v2)) | Amherst College, Simon Fraser Univ., VMware Research by Broadcom | ICLR 2026 ("Accepted at ICLR'26", [arXiv API](https://export.arxiv.org/api/query?id_list=2510.26840)) | v1 30 Oct 2025, v2 4 Mar 2026 | Spider 2.0 part covers only the 135 SQLite questions; its gold-SQL verdicts are for BIRD | BIRD examples only | Not stated | None |
| Hao, Song, Cai, Xu, "DSR-SQL" ([arXiv HTML v1](https://arxiv.org/html/2511.21402v1)) | Guangdong Univ. of Technology | arXiv 2511.21402 | 26 Nov 2025 | Manual analysis of 70 failures among the 121 Snow tasks with gold SQL; every error category is a model error | No | The 121-task set (pre-rewrite count; inference) | None |
| Chen, Song, Li, "TAHOE" ([arXiv HTML v1](https://arxiv.org/html/2606.12387v1)) | ByteDance (ByteBrain team), Georgia Tech | arXiv 2606.12387 | 10 Jun 2026 | Discards 7 of 120 Snow tasks whose gold SQL does not reproduce the gold result on Snowflake | No ids | "Spider 2.0–Snow-0212" release | Cannot include ours (inference, see below) |
| Zheng et al., "EviLink" ([arXiv HTML v2](https://arxiv.org/html/2605.29670v2)) | Zhejiang Univ., Tencent TEG | arXiv 2605.29670 | v1 28 May 2026, v2 28 Sep 2026 | Rebuilt and audited reference SQL for 517 of 547 Snow tasks. 30 excluded; 49 flagged in an initial SQL audit; 15 of 110 released gold SQL revised | Says it releases reference SQL and labels; no public repo found | Snapshot with 120 public gold SQL (post-Aug 2025) | Unknown (excluded tasks not named) |
| Pham et al., "AV-SQL" ([arXiv HTML v1](https://arxiv.org/html/2604.07041v1)) | Griffith Univ., Univ. of Queensland | arXiv 2604.07041 | 8 Apr 2026 | Its error taxonomy for Snow failures includes "lacking ground truth" | No | Not stated | Unknown |
| Serrao et al., "BADGER" ([arXiv HTML v1](https://arxiv.org/html/2606.02109v1)) | Merkle Analytics | arXiv 2606.02109 | 1 Jun 2026 | Tests Spider 2.0's result comparison (adapted) on its own 150 enterprise questions; finds it over-strict | n/a | n/a | n/a |
| Zhu, Jin, Choi, Kang, "ReViSQL / Human-Level Text-to-SQL via RL on Verified Data" ([arXiv HTML v4](https://arxiv.org/html/2603.20004v4)) | UIUC | arXiv 2603.20004 | v1 20 Mar 2026, v4 21 Aug 2026 | Cites the audits; evaluates on Spider2-SQLite and Spider2-Snow without re-verifying them | No | — | None |
| Lei et al., "Spider 2.0" ([arXiv HTML v2](https://arxiv.org/html/2411.07763v2)) | Univ. of Hong Kong (XLang) et al. | ICLR 2025 Oral | Nov 2024 / Mar 2025 | Own validation: 45% of examples had errors at first review, 5% after the second | — | Original | — |
| Zhou, Colaco, Galhotra, Mehrotra, "SALUS" ([arXiv HTML v1](https://arxiv.org/html/2610.05540v1)) | UC Irvine, Cornell | Accepted at ACM SIGMOD 2027 ([arXiv API](https://export.arxiv.org/api/query?id_list=2610.05540)) | 4 Oct 2026 | Audits BIRD dev and the original Spider (1.0) dev, not Spider 2.0 | Code: github.com/ucisharadlab/SALUS | — | None |
| Alrashed, Sukoon, Karger, Noy, "Developing and Benchmarking Verification Algorithms to Improve Text-to-SQL Generation" ([PVLDB PDF](https://www.vldb.org/pvldb/vol19/p3732-alrashed.pdf)) | Google | PVLDB 19(11): 3732–3744, 2026 | 2026 | Audits Spider (1.0), BIRD and KaggleDBQA; the text never mentions Spider 2.0 | Figshare artifacts (per search summary) | — | None |
| Lee et al., "Self-Evolving Search Index" ([arXiv HTML v1](https://arxiv.org/html/2609.19656v1)) | — | arXiv 2609.19656 | 17 Sep 2026 | Uses sf_ga022 only as a table-retrieval case study; makes no claim about its label | — | — | Mention only (ga022) |

#### The UIUC audit, re-opened and checked against all 73
- **The audited set.** The repository tree lists exactly 121 audited Snow tasks under `SAR-Agent/spider2/sql/`: 76 sf_bq tasks, sf_ga001, and the sf### and sf_local tasks. None of our 73 sf_ twins is among them. I checked this by matching ids against all 1,787 paths in the tree on 2026-11-19 ([GitHub tree](https://github.com/uiuc-kang-lab/text_to_sql_benchmarks/tree/main/SAR-Agent/spider2/sql)).
- **No per-task verdict file.** Outside the SAR-Agent code, prompts and copied SQL and schemas, the repository holds only:
  - `data/`: the BIRD Arcwise-Plat files and BIRD schemas;
  - `materials/`: two figures and `supplementary_material.pdf`;
  - `text_to_sql_agents/`: outputs of the 16 BIRD agents.

  Source: [repo](https://github.com/uiuc-kang-lab/text_to_sql_benchmarks)
- **Named instances.** arXiv v3 names 22 Snow instances: sf_bq017, 050, 052, 068, 099, 128, 182, 193, 209, 222, 223, 246, 248, 263, 271, 273, 291, 294, 422 and 455, plus sf_local015 and sf_local263. The supplementary PDF names only sf_local015. None of these is one of our 73 ([arXiv HTML v3](https://arxiv.org/html/2601.08778v3); [supplement](https://github.com/uiuc-kang-lab/text_to_sql_benchmarks/blob/main/materials/supplementary_material.pdf)).
- **Snapshot.** Quote: "The Spider 2.0 gold queries were updated on Oct. 29, 2025. Since our evaluation was conducted before that, we used the annotations as of Aug. 20, 2025" ([arXiv HTML v3](https://arxiv.org/html/2601.08778v3)).
- **Rate.** Quote: "We identify annotation errors in 76 out of the 121 examples in Spider 2.0-Snow that have released gold queries." ([arXiv HTML v3](https://arxiv.org/html/2601.08778v3))
- **Why it cannot reach our questions.** In the official clone at commit 01a4c67, Snow gold SQL exists for 120 tasks: UIUC's 121 minus sf001. None of our 73 sf_ twins has a Snow gold SQL file. Lite gold SQL (BigQuery dialect) exists for 45 of our 73, but UIUC chose to audit Snow, not Lite. Checked on the local clone `Spider2/` and the [UIUC tree](https://github.com/uiuc-kang-lab/text_to_sql_benchmarks/tree/main/SAR-Agent/spider2/sql).
- **Our 28 without public Lite gold SQL:** bq019, bq108, bq326, ga005, ga014, ga030, ga031, bq067, bq162, bq169, bq186, bq202, bq432, bq461, bq054, bq094, bq165, bq220, bq230, bq278, bq293, bq393, bq287, ga009, bq051, bq055, bq208 and bq356 (local clone check).

#### Spider2-E checked against all 73
- **7 removed.** Spider2-E has 524 tasks, and our 7 twins are not among them. Each appears in the README table "1b. Live data drift — gold no longer reproducible (20)", with the quoted reason in the cross-reference table below ([README](https://github.com/EmergenceAI/Spider2-E)).
- **66 kept unchanged.** For the other 66 twins I compared Spider2-E's gold files with upstream Snow gold at 01a4c67:
  - the gold CSV file sets match;
  - every file's git blob hash matches (GitHub tree SHAs against `git hash-object` on the local clone);
  - every eval-config row is identical.

  This bears out the README's statement: "For every instance not listed in §1–§3, the upstream gold artifacts are kept verbatim" ([README](https://github.com/EmergenceAI/Spider2-E); [Spider2-E tree](https://github.com/EmergenceAI/Spider2-E/tree/main/evaluation_suite/gold)).
- **Built on post-rewrite gold.** Spider2-E's upstream base has 1,544 gold CSVs. Our clone also has 1,544 Snow gold CSVs, and they were last changed by commit 575a7a4f ("update 1029", 2025-10-29). Spider2-E therefore starts from post-rewrite gold ([README](https://github.com/EmergenceAI/Spider2-E); local `git log`).
- **What the blog does and does not say.** It reports only the 32 non-exact matches: "Of the 32 mismatches we investigated, 28 were caused by issues in the benchmark itself". It gives no overall score and no denominator, and does not list the tasks its system matched. It does not describe how drift was established. It says only that the authors "manually analyzed every non-exact match" ([blog](https://www.emergence.ai/blog/spider2-under-the-microscope-data-drift-engine-gaps-and-the-case-for-spider2-e)).
- **Evaluator patch 4c.** The patch pads missing per-variant `condition_cols` with `[]` "when the per-instance eval config has fewer `condition_cols` entries than there are gold result variants" ([README](https://github.com/EmergenceAI/Spider2-E)).

#### Instance ids anywhere in the 329 scanned papers
- **Which ids appear.** Only 8 papers name any bq, ga or sf_ id:
  - UIUC: 22 ids;
  - SteinerSQL: bq004;
  - APEX-SQL: sf_bq028, a case study titled "Data Quality Discovery Through Exploration" ([arXiv HTML v2](https://arxiv.org/html/2602.16720v2));
  - FlexSQL: sf_bq194, a transpilation failure case ([arXiv HTML v2](https://arxiv.org/html/2605.02815v2));
  - EviLink: sf_bq023, 233, 273, 309 and 346, as schema examples;
  - LYNX: bq282;
  - AutoLink: "ga360", the dataset name;
  - Self-Evolving Search Index: sf_ga022.
- **Our ids.** Only the last one is one of our 73 ([arXiv HTML v1](https://arxiv.org/html/2609.19656v1)).

#### Per-question cross-reference (all 73)
Notes on the table:
- **Verdict sources.** "Our verdict" is the Nov 19 verdict from verdicts.json, adjusted by second_check.json where the second check refuted a strict change, or the Nov 18 verdict from the Nov 18 report.
- **UIUC column omitted.** It would read "not audited" for every row.
- **Issue column.** It comes from the Nov 18 notes ([github_reports.md](/Users/deepikapalagani/Documents/nl2sql-databao/nl2sql-v2/research_notes/Spider2%20Lite%20BigQuery%20gold%20errors/github_reports.md)). Those issues are not papers, and I did not re-open them today.
- **Maintainer log entries.** These are listed under Q5.

| Q | Our verdict | Our finding (short) | Published work that flags it or its sf_ twin | What the work says | Agreement with our audit | Public issue reports (Nov 18 notes; not papers) |
|---|---|---|---|---|---|---|
| bq009 | gold wrong | 4,659.15 is no difference of two monthly totals; gold SQL and old gold give 118,015.76 | Spider2-E (removed, "live data drift"); Emergence blog | "Revenue difference value drifted (4659.15 → 32785.17)" [Spider2-E README](https://github.com/EmergenceAI/Spider2-E/blob/main/README.md); "GA360 data drifted" [Emergence blog](https://www.emergence.ai/blog/spider2-under-the-microscope-data-drift-engine-gaps-and-the-case-for-spider2-e) | Agree the official 4,659.15 is not reproducible. Disagree on cause: we found no month pair differing by 4,659.15 (gold wrong); 32,785.17 equals our second check's full-months max-minus-min. | none found |
| bq019 | gold wrong | accepted file d groups by city name only, so "Springfield" pools several states | none | — | — | #68 (sf_bq019): question updated (pre-rewrite) |
| bq034 | gold wrong | accepted list is a stale Nov 2024 snapshot of a growing station table (drift) | none | — | — | none found |
| bq108 | gold wrong | files count persons by person_number, which restarts in every vehicle | none | — | — | none found |
| bq120 | gold wrong | file d ranks single office rows, not county totals | none | — | — | none found |
| bq203 | gold wrong | the four files contradict each other (40, 13, 7 or 0 stations) | none | — | — | none found |
| bq275 | gold wrong | four files are inconsistent fragments (33, 23, 37, 8) of 230 visitors | Spider2-E (removed, drift); Emergence blog | "GA360 sessions are rolling/dynamic — fullVisitorId set changes per capture" [Spider2-E README](https://github.com/EmergenceAI/Spider2-E/blob/main/README.md) | Agree the gold cannot be matched. Disagree on cause: our audit finds four mutually inconsistent fragments of the 230 visitors that the gold SQL, old gold and all lanes return. | #62: mobile vs tablet ambiguity; question updated 2025-02-25 (pre-rewrite) |
| bq326 | gold wrong | file b counts a regional aggregate as a country (65 vs 64) | none | — | — | none found |
| bq374 | gold wrong | rates imply about 836 and 220 users, not about 1,700 | none | — | — | none found |
| bq376 | gold wrong | zero-crime rows, or tables outside the question's database | none | — | — | none found |
| bq419 | gold wrong | state column holds truncations that pool several states | none | — | — | none found |
| ga005 | gold wrong | file b uses Sunday weeks though the question says Monday | none | — | — | none found |
| ga014 | gold wrong | files count sessions by user-level traffic_source, not the named event_params | Spider2-E (removed, drift); Emergence blog | "Live GA4 session counts drift slightly between captures" [Spider2-E README](https://github.com/EmergenceAI/Spider2-E/blob/main/README.md) | Agree the gold is unreliable. Disagree on cause: our audit finds the files count by user-level traffic_source instead of the event_params the question names. | none found |
| ga022 | gold wrong | files b and d drop 28 users (time-zone cut); file a right | Self-Evolving Search Index (arXiv 2609.19656), mention only | Uses sf_ga022 as a table-retrieval case study [arXiv HTML](https://arxiv.org/html/2609.19656v1); no statement about its gold | Not comparable (no judgment of the gold) | none found |
| ga030 | gold wrong | file a arises only from a truncated first-session search (second check refuted the strict change) | none | — | — | none found |
| ga031 | gold wrong | denominators look like Home page views (second check: a landing-page reading also fits) | none | — | — | none found |
| bq022 | scoring defect | drift: taxi table changed; answers using the gold's own logic fail | none | — | — | none found |
| bq067 | scoring defect | our harness keeps 5,000 rows; golds have 13,827+ rows (second check refuted the strict change) | none | — | — | none found |
| bq076 | scoring defect | month column made mandatory; question asks only the count | none | — | — | none found |
| bq086 | scoring defect | condition column points at population, not the percentage | none | — | — | none found |
| bq103 | scoring defect | gene list as an array fails exact string match; files accept 3 spellings | none | — | — | none found |
| bq112 | scoring defect | added True/Yes column made mandatory (second check: column is asked for; lenient only) | none | — | — | none found |
| bq161 | scoring defect | three answers pass only through an incidental column | none | — | — | none found |
| bq162 | scoring defect | constant site column and flag formats made mandatory | none | — | — | none found |
| bq169 | scoring defect | drift: newer Mitelman data; rewrite deleted the May 2025 file | none | — | — | #151 (2025-11-02, open): condition_cols count differs from variant count |
| bq186 | scoring defect | tied first/last trips; each file hard-codes its own pick | none | — | — | none found |
| bq198 | scoring defect | shared condition column points at a nickname column, passing a wrong answer | none | — | — | none found |
| bq199 | scoring defect | two accepted choices that no single file combines | none | — | — | none found |
| bq202 | scoring defect | Thursday numbered 4 in files, 5 by BigQuery DAYOFWEEK | none | — | — | none found |
| bq227 | scoring defect | shares packed into one text column (second check refuted; lenient only) | none | — | — | none found |
| bq290 | scoring defect | values rounded to 0.1 fail the 0.01 tolerance | none | — | — | none found |
| bq360 | scoring defect | whole top-10 table plus a flag required for a one-item question | none | — | — | none found |
| bq362 | scoring defect | drift: taxi table changed | none | — | — | none found |
| bq363 | scoring defect | drift claim refuted by second check: files also bin minutes differently; lenient only | none | — | — | #103: NTILE grouping "ambiguity is indeed difficult to avoid"; question modified 2025-08-05 (commit b92f19e7) |
| bq432 | scoring defect | arrays stored as pretty-printed JSON text in scored columns | none | — | — | none found |
| bq461 | scoring defect | order of simultaneous plays decides which file matches | none | — | — | none found |
| ga004 | scoring defect | both group averages made mandatory; question asks one difference | none | — | — | none found |
| ga020 | scoring defect | rate column made mandatory; question asks only the event type | none | — | — | none found |
| bq008 | two readings | a repeat /home pageview can count as the next page | none | — | — | none found |
| bq053 | two readings | sign of the "change from 1995 to 2015" | none | — | — | none found |
| bq054 | two readings | gold adds 2005 counts and mixes 1995 status mappings | none | — | — | none found |
| bq090 | two readings | intrinsic value sign: new files vs old gold and gold SQL | none | — | — | none found |
| bq094 | two readings | $0-200 filter on committee total vs per contribution | none | — | — | none found |
| bq102 | two readings | gnomAD exomes+genomes pooled (files) vs one subset (gold SQL genomes; lane exomes) | Spider2-E (removed, drift); Emergence blog | "Genomic start position moved (41197780 → 41276093) — assembly/annotation update" [Spider2-E README](https://github.com/EmergenceAI/Spider2-E/blob/main/README.md) | Partly agree (official answer not the only result). Our cause: which gnomAD v2.1.1 subset (exomes, genomes, or both) is used. | none found |
| bq130 | two readings | files require state and county rankings; question ends "top five counties" | Spider2-E (removed, drift); Emergence blog | "Result granularity shifted from county-level to state-level" [Spider2-E README](https://github.com/EmergenceAI/Spider2-E/blob/main/README.md) | Agree the gold is problematic. Our cause: the Nov 2025 files add a state ranking the question does not ask for; Spider2-E reads this file change as drift (inference). | none found |
| bq165 | two readings | Nov 2025 cohort (3,377, OR reading) replaced the original AND cohort (783) | Spider2-E (removed, drift); Emergence blog | "MITELMAN cohort total changed (3373 → 3377); 6 of 320 chromosomal bands now have ±1 count differences" [Spider2-E README](https://github.com/EmergenceAI/Spider2-E/blob/main/README.md) | Partly agree. Spider2-E's ±1 band differences imply its agent reproduced the files' large cohort, consistent with our reading that the files use the OR-style cohort (we infer about 3,377 from the files; one lane counted 3,375); our point is that the original AND cohort (783) is the other fair reading. Small Mitelman drift is plausible (cf. our bq169). | none found |
| bq185 | two readings | whole-minute duration conventions (BigQuery vs Snowflake) | none | — | — | none found |
| bq220 | two readings | weight by plot_tree (named in the question) or not | none | — | — | none found |
| bq230 | two readings | same totals stacked by commodity vs one row per state | none | — | — | none found |
| bq234 | two readings | drug_name vs generic_name ranking | none | — | — | none found |
| bq278 | two readings | "each state" as 50 states + DC vs every state_name value | none | — | — | none found |
| bq293 | two readings | lookbacks from Dec 2014 trips vs the 2015 table only | none | — | — | none found |
| bq330 | two readings | per-block-group maximum vs aggregate per ZIP | none | — | — | none found |
| bq354 | two readings | ICD-10 subcategory mapping vs category codes only (gold SQL) | none | — | — | none found |
| bq366 | two readings | 500-artwork threshold per period (gold SQL, old gold) vs whole collection (files) | Spider2-E (removed, drift); Emergence blog | "Same rows as gold, different ordering (font/drawing swap)" [Spider2-E README](https://github.com/EmergenceAI/Spider2-E/blob/main/README.md) | Both flag it. "Same rows" implies Spider2-E's agent reproduced the files' reading (threshold over the whole collection); our point is that the per-period reading of the gold SQL and old gold (17 rows) is also fair. Ordering, not drift, is the stated mismatch. | none found |
| bq393 | two readings | which inactive month, and 0- or 1-based numbering | none | — | — | none found |
| ga019 | two readings | install = first_open event (old gold) vs new definitions | none | — | — | none found |
| bq064 | unclear | files computed on older ZIP boundaries; cannot be checked | none | — | — | none found |
| bq287 | unclear | needed 2017 ACS table outside the database; 42-way tie | none | — | — | none found |
| ga009 | unclear | neither file reproducible from the stated definition | none | — | — | none found |
| bq045 | Nov 18: files right; gold SQL stale | current 4 files right (3 stations); gold SQL drops Darrington 21 NNE | none | — | — | none found |
| bq397 | Nov 18: two readings | files keep session-level totals; gold SQL hit-level | none | — | — | none found |
| bq151 | Nov 18: two readings | 174 vs 184 patients; every column required | none | — | — | none found |
| bq308 | Nov 18: two readings (file d right; gold SQL stale) | second fair reading of the one-hour rule | none | — | — | none found |
| bq002 | Nov 18: two readings | Sunday- vs Monday-start weeks; files Monday only | none | — | — | none found |
| bq035 | Nov 18: scoring defect | two Earth radii judged with a 0.01 tolerance | none | — | — | none found |
| bq051 | Nov 18: two readings | which GHCN quality flags count | none | — | — | none found |
| bq055 | Nov 18: scoring defect | six files mixing sign, scale and rounding | none | — | — | none found |
| bq208 | Nov 18: two readings | in-radius stations with no records | none | — | — | none found |
| ga010 | Nov 18: scoring defect | name-only file passes a session count 13x too high | none | — | — | none found |
| bq424 | Nov 18: gold partly wrong | file d accepts a 51-year sum of a debt stock | none | — | — | none found |
| bq389 | Nov 18: scoring defect | flat condition_cols list crashes on 4 of 7 files | none | — | — | #151 (2025-11-02, open): condition column index out of range |
| bq356 | Nov 18: current label right | old label merged stations; current 6,568 right | none | — | — | none found |

#### Works that examined one of our flagged questions and judged its gold correct
- **None found.**
  - UIUC's 45 tasks judged correct cannot include ours (above).
  - Spider2-E keeping 66 of our twins is not a correctness judgment: the blog lists only its own 32 non-exact matches and gives no denominator.
  - AIFunc, DSR-SQL, TAHOE, EviLink and AV-SQL name no tasks.

  Sources: [arXiv HTML v3](https://arxiv.org/html/2601.08778v3); [blog](https://www.emergence.ai/blog/spider2-under-the-microscope-data-drift-engine-gaps-and-the-case-for-spider2-e)

### Inferences
- **Absence from error lists means nothing here.** Every SQL-based audit of Snow so far needs public gold SQL, and 427 of the 547 Snow tasks, including all 73 of our twins, have none. So a question's absence from published error lists says nothing about its label.
- **Independent support for 7 questions, with weak causes.** Spider2-E independently agrees that 7 of our 73 cannot be passed reliably on the official labels, but its causes are weak:
  - **bq009.** The value Spider2-E reports for today's Snowflake data, 32,785.17 ("4659.15 → 32785.17"), equals the full-months max-minus-min that our second check computed from BigQuery data. The two platforms' data agree here. What changed is the gold, which has been 4,659.15 since the Nov 2025 rewrite. So "drift" is unlikely to be the cause.
  - **bq130.** Spider2-E's "granularity shifted from county-level to state-level" matches the state ranking that, by our audit, the Nov 2025 files added.
  - **bq165 and bq366.** Spider2-E's small differences (±1 band counts; same rows in a different order) imply that its agent reproduced the files' reading. That supports our view that the files take one fair reading, not the only one.
- **No overlap between the two drift lists.** Ours is bq022, bq034, bq169 and bq362; Spider2-E's covers 20 Snow tasks. This fits drift being platform-specific: BigQuery public tables update in place, while Snowflake shares change on their own schedule. This is an inference.

### Gaps
- **UIUC.** No per-task verdicts exist for the 45 tasks it judged correct (one, sf_bq128, is named as a correct example) or for most of the 76 erroneous ones (about 21 are named).
- **EviLink.** Its 30 excluded and 49 flagged tasks are not named. A GitHub repository search for "EviLink" returned no repositories, and its arXiv entry has no comment or code link ([GitHub search API](https://api.github.com/search/repositories?q=EviLink+text-to-sql); [arXiv API](https://export.arxiv.org/api/query?id_list=2605.29670)).
- **TAHOE and AV-SQL.** TAHOE's 7 discarded tasks and AV-SQL's "lacking ground truth" cases are not named.
- **Coverage.** Semantic Scholar's 411 citing papers are likely incomplete, and Google Scholar was not checked. Theses and non-arXiv workshop papers may be missing.

## Q2. Do leaderboard system papers list wrong or ambiguous gold instances, or describe excluding or correcting instances?

### Takeaway
**No system paper names any of our 73.** Most attribute every failure to the model: Spider-Agent in the Spider 2.0 paper, ReFoRCE, DSR-SQL and C3 AI's Data Intelligence Agents. ReFoRCE, APEX-SQL and DSR-SQL mention output ambiguity only to justify the scorer's tolerance of extra columns.

**Three 2026 papers exclude or rebuild Snow tasks without naming them:**
- TAHOE discards 7 of the 120 tasks with gold SQL;
- EviLink excludes 30 of 547 and rebuilds reference SQL;
- AV-SQL counts a "lacking ground truth" error class.

### Cited Findings
- **Spider-Agent (Spider 2.0 paper).** Its error analysis of 300 sampled examples lists only model errors, for example "Erroneous data analysis (35.5%)". On validation: "45% of the examples have errors identified by the first validators. After discussions and corrections, following the second round of iteration with the second validators, only 5% of the examples contain errors." ([arXiv HTML v2](https://arxiv.org/html/2411.07763v2))
- **ReFoRCE** (UC San Diego and Snowflake AI Research; v5, 3 Jun 2025).
  - It contains no sentence pairing "gold" with any error word.
  - Its only related passage is about the scorer. Quote: "Compared to BIRD [12], Spider 2.0 employs a less strict evaluation script. In some cases, ambiguous questions may not clearly specify which columns to return, and the evaluation focuses on the essential components of the answers while ignoring irrelevant columns. As such, the inclusion of extra columns is deemed acceptable."
  - It uses the gold-SQL subsets ("121 examples for Snow and 256 for Lite") for gold-schema ablations.

  Source: [arXiv HTML v5](https://arxiv.org/html/2502.00675v5)
- **DSR-SQL** (Nov 2025).
  - Quote: "In our evaluation on the Spider 2-Snow dataset, we analyzed 121 samples that have corresponding gold SQL queries. Of these, the 70 cases that DSR-SQL failed to predict correctly were selected for our manual analysis."
  - Its five categories are all model errors: Logical Construction Error ("approximately 27.11%"), Intent Misunderstanding ("approximately 26.22%"), Complex Scenario Failure, Schema Linking Error and Data Processing Error.
  - It names no tasks.

  Source: [arXiv HTML v1](https://arxiv.org/html/2511.21402v1)
- **TAHOE** (ByteDance and Georgia Tech, Jun 2026). Quote: "Of the 547 examples, 120 are released with both a ground-truth SQL and a ground-truth execution result. We discard 7 of these whose official ground-truth SQL produces a result set that does not match the official ground-truth result when executed under the Snowflake engine, and treat them as having no usable ground truth." The benchmark is named as "the Spider 2.0–Snow-0212 benchmark" ([arXiv HTML v1](https://arxiv.org/html/2606.12387v1)).
- **EviLink** (Zhejiang Univ. and Tencent; v2, Sep 2026).
  - Table 4 counts: "Accepted / excluded examples, out of 547: 517 / 30"; "Examples flagged in the initial SQL audit: 49"; "Examples with documented human SQL review: 44".
  - Exclusions. Quote: "The 30 excluded examples comprise 18 timeout or availability-related failures and 12 execution errors or result mismatches."
  - Revisions. Quote: "Of the 110 released queries selected before semantic repair, 15 are subsequently revised, leaving 95 unchanged official references in the final set."
  - Snapshot. Quote: "In the snapshot used in our study, reference SQL is released for 120 of the 547 tasks."
  - Method. Reference SQL was rebuilt by agents (Codex with GPT-5.6) and checked "with the official evaluation functions … and alternative answer files".

  Source: [arXiv HTML v2](https://arxiv.org/html/2605.29670v2)
- **AV-SQL** (Apr 2026). Quote: "a human evaluation is conducted on the failure cases of AV-SQL with Gemini-3-Pro on Spider2-Snow … The remaining errors correspond to lacking ground truth ( ) and miscellaneous cases ( )." The percentages did not render in the HTML ([arXiv HTML v1](https://arxiv.org/html/2604.07041v1)).
- **APEX-SQL** (KDD 2026), footnote: "Compared to BIRD, Spider 2.0 adopts a relaxed evaluation protocol due to output format ambiguity in complex queries, tolerating irrelevant columns in the result set." ([arXiv HTML v2](https://arxiv.org/html/2602.16720v2))
- **FlexSQL** (Univ. of Alberta et al.) uses "Diversity-enforced plan sampling to handle query ambiguity by covering multiple valid interpretations". It raises no gold-error claim ([arXiv HTML v2](https://arxiv.org/html/2605.02815v2)).
- **Data Intelligence Agents** (C3 AI). Quote: "Of Spider2-Lite and Spider2-Snow's 265 query failures, 202 return a result of gold's shape with wrong values or row counts, 57 differ in column count, and 6 fail to execute." Every pattern is diagnosed as an agent error. Benchmark noise is discussed only for BIRD ([arXiv HTML v2](https://arxiv.org/html/2606.19319v2)).
- **Residual Skill Optimization** (UC San Diego and Snowflake AI Research) treats gold SQL as the reference in a "Structural mismatch analysis on Snowflake instances with reference SQL available" ([arXiv HTML v1](https://arxiv.org/html/2605.21792v1)).
- **ReViSQL** (UIUC). Quote: "Previous data-centric studies have identified pervasive annotation errors in existing Text-to-SQL datasets, including BIRD and Spider2 … where over 50% of their public instances contain errors." It nonetheless evaluates on "Spider2-SQLite and Spider2-Snow" as released ([arXiv HTML v4](https://arxiv.org/html/2603.20004v4)).
- **Tk-Boost, "Arming Data Agents with Tribal Knowledge".** Quote: "We use a filtered BIRD subset that removes known annotation errors (Jin et al., 2026)." Its Spider 2 subsets (SQLite, BQ, SF) are described with no such filter ([arXiv 2602.13521v2](https://arxiv.org/abs/2602.13521)).
- **MDB-Link** evaluates on "Spider2-Snow … 120" samples, those with gold SQL. Its exclusion of "instances with invalid gold answers" applies to MMQA, not Spider 2.0 ([arXiv 2608.09588v1](https://arxiv.org/abs/2608.09588)).
- **No gold-error sentence** was found in these papers' full text:
  - AutoLink v1 (AAAI 2026, [arXiv](https://arxiv.org/abs/2511.17190));
  - LinkAlign v4 ([arXiv](https://arxiv.org/abs/2503.18596));
  - AgentSM v1 ([arXiv](https://arxiv.org/abs/2601.15709));
  - HarnessSQL v3, which uses Spider 2.0-SQLite only ([arXiv](https://arxiv.org/abs/2610.12274));
  - the QUVI-3 semantic-layer agent, which reports 94.15% on Spider2-snow ([arXiv 2606.31041v1](https://arxiv.org/abs/2606.31041)).

### Inferences
- **Some released gold SQL does not reproduce its own gold result.** Two independent 2026 checks find this:
  - TAHOE discards 7 of 120 (about 6%);
  - EviLink revises 15 of the 110 released queries it selected.

  This fits our Nov 18 finding that, after the rewrite, 6 of 9 Lite gold SQL files no longer produce any accepted answer. Neither paper says why.
- **System papers are a poor signal of label quality.** DSR-SQL analysed failures on the same 121 tasks that UIUC audited and attributed all of them to the model, while UIUC found 62.8% of those tasks erroneous.

### Gaps
- Leaderboard entries without papers (for example Tianqiong Data Agent and Genloop Sentinel) were not examined.
- AV-SQL's share for "lacking ground truth" is not legible in the HTML. The PDF figure was not read.

## Q3. Do evaluation-methodology papers (false positives and negatives, LLM-judged evaluation, benchmark noise) analyse Spider 2.0 specifically?

### Takeaway
**Only two do, and neither audits BigQuery labels:**
- **SpotIt** (ICLR 2026) runs formal-verification evaluation on the 135 Spider 2.0-Lite SQLite questions.
- **BADGER** (June 2026) tests Spider 2.0's result-comparison logic on its own enterprise data, not on Spider 2.0 tasks.

**A misattributed figure.** The figure "31 of 36 problematic gold SQLs", which a search summary attributed to Spider 2.0, is SpotIt's BIRD result.

**The rest mention Spider 2.0 at most in passing.** This covers FLEX, SpotIt+, SALUS, Google's verification paper, IBM's toolkit, SQL2NL, SQLStructEval, PolySQL and the other methodology papers I checked.

### Cited Findings
- **SpotIt on Spider 2.0.**
  - Scope: OmniSQL and GPT-5 "on the 135 SQLite questions".
  - Table 4: EX-test 34.1 vs EX-SpotIt 22.2 (OmniSQL), 42.2 vs 36.3 (GPT-5).
  - Quote: "SpotIt finds differentiating databases for 16 ( ) and 8 query pairs deemed correct by test-based evaluation respectively for OmniSQL and GPT-5"
  - Quote: "52.6% of the unsupported Spider 2.0 queries involve the window function".
  - It gives no gold-correctness verdicts for Spider 2.0.

  Source: [arXiv HTML v2](https://arxiv.org/html/2510.26840v2)
- **SpotIt on BIRD, the source of the misattributed figure.** Quote: "there are 36 questions on which all methods generated queries that differ from the gold SQL. Manual inspection suggests that 31 of those 36 cases have problematic gold SQLs, 3 have ambiguous questions, and only 2 represent genuine errors in the generated SQLs." This passage is the BIRD analysis across 10 methods. Its 50-sample analysis: "incorrect predictions do constitute a significant portion (26%), more often than not, the gold SQL itself is problematic … (10%) where the question itself can be interpreted in multiple ways" — [arXiv HTML v2](https://arxiv.org/html/2510.26840v2). Contradicts the search summary from [WebSearch on 2026-11-19](https://arxiv.org/pdf/2510.26840), which said these 31 of 36 cases were in "its analysis of Spider 2.0 disagreements".
- **BADGER** (Merkle Analytics) compares "Spider2 M6", "result-set exact match and partial match, adapted from the Spider 2.0 evaluation protocol", against human expert labels on its own data.
  - Table row: "Spider2 M6 0.214 [0.132, 0.308] 63.0% 26.1% 100.0%" (Cohen's κ, CI, balanced accuracy, sensitivity, specificity).
  - Quote: "strict exact-match logic produces specificity of 100% with sensitivity of only 26.1%".
  - Caveat quote: "it should not be interpreted as an assessment of the broader Spider 2.0 framework".
  - Also: "Spider 2.0's multi-step workflow evaluation is omitted from M6".

  Source: [arXiv HTML v1](https://arxiv.org/html/2606.02109v1)
- **DecoVal** ("Optimizing Query Decomposition for Reliable Validation", 16 Nov 2026) uses 35 Spider 2.0 questions (16 correct and 19 incorrect candidates) to test LLM validators. It does not audit labels ([arXiv HTML v1](https://arxiv.org/html/2611.20511v1)).
- **SALUS.** Quote: "we estimate annotation error rates of approximately 37% on BIRD and 27% on Spider". Here "Spider" is the original dev set ("the Spider development set (Yu et al., 2018)") ([arXiv HTML v1](https://arxiv.org/html/2610.05540v1)).
- **Google PVLDB paper.** Quote: "auditing foundational benchmarks (Spider, BIRD and KaggleDBQA), revealing that over two-thirds of “generator failures” actually stem from flawed benchmark labels". There is no Spider 2.0 mention in the text ([PVLDB PDF](https://www.vldb.org/pvldb/vol19/p3732-alrashed.pdf)).
- **IBM "Text-to-SQL Evaluation Toolkit"** (PVLDB 19(12): 4582–4585) mentions Spider 2.0 only in related work: "Spider 2.0 [7] extends evaluation to enterprise workflows" ([PVLDB PDF](https://www.vldb.org/pvldb/vol19/p4582-hassanzadeh.pdf)).
- **No Spider 2.0 mention in the full text:**
  - FLEX v4 ([arXiv](https://arxiv.org/abs/2409.19014));
  - "Fundamental Challenges in Evaluating Text2SQL Solutions and Detecting Their Limitations" v1 ([arXiv](https://arxiv.org/abs/2501.18197)).
- **SpotIt+ v3** cites Spider 2.0 only in its introduction ([arXiv HTML v3](https://arxiv.org/html/2603.04334v3)).
- **Mention-level only** (1–5 mentions, no label analysis):
  - "Beyond Correctness: Resolving Underspecification in Agentic Text-to-SQL" ([arXiv 2610.02739v1](https://arxiv.org/abs/2610.02739));
  - "Text-to-SQL Models Make Choices Without Saying So" ([arXiv 2611.04318v1](https://arxiv.org/abs/2611.04318));
  - "What Predicts Correctness in Text-to-SQL?" ([arXiv 2607.06799](https://arxiv.org/abs/2607.06799));
  - "Measuring What a Specification Determines" ([arXiv 2608.19475](https://arxiv.org/abs/2608.19475));
  - "Auditing and Repairing LLM-as-Judge Failures in a Production Text-to-SQL Pipeline" ([arXiv 2609.30290](https://arxiv.org/abs/2609.30290));
  - SQL2NL ([arXiv 2509.04657](https://arxiv.org/abs/2509.04657));
  - SQLStructEval ([arXiv 2604.06736](https://arxiv.org/abs/2604.06736));
  - PolySQL, whose "Ground truth issues, execution failures" category (11.1%) refers to its own multi-dialect benchmark ([arXiv 2605.07796v1](https://arxiv.org/abs/2605.07796)).

### Inferences
- **No published work measures the official scorer on Spider 2.0's own tasks.** No methodology paper has measured false negatives or positives of the official Spider 2.0 scorer on Spider 2.0 tasks. Our 22 scoring defects have no published counterpart beyond BADGER's out-of-domain test and the GitHub issues in the Nov 18 notes.
- **BADGER points the same way, loosely.** Its finding (high specificity, low sensitivity) has the same direction as our scoring defects: right answers rejected for format reasons. Its adaptation, however, may not have used per-task `condition_cols`.

### Gaps
- It is unclear whether BADGER's adaptation applied per-task `condition_cols`, multiple gold variants, or the extra-column tolerance.
- SpotIt's 24 Spider 2.0 SQLite counterexamples are not listed per task. That matters only for the local split, not for our BigQuery questions.

## Q4. Do the OpenReview reviews or author responses for the Spider 2.0 ICLR 2025 paper discuss annotation quality or verification?

### Takeaway
**The reviews do not question the labels.** The four official reviews (Nov 14, 2024 snapshot; ratings 8, 8, 8, 8) do not question the correctness of the gold labels or the annotation verification. Two touch nearby points: one names "question/data ambiguity" as a difficulty dimension worth tagging, and one suggests involving real data engineers "to audit the benchmark".

**Responses not retrieved.** I could not get the author responses or the meta-review.

### Cited Findings
- **Forum id.** OpenReview forum XmProj9cPs is "Spider 2.0: Evaluating Language Models on Real-World Enterprise Text-to-SQL Workflows", marked "ICLR 2025 Oral" (archived page of 2026-01-13, [Wayback](http://web.archive.org/web/20260113115824/https://openreview.net/forum?id=XmProj9cPs)).
- **Source of the review text.** The text comes from the Hugging Face mirror `babytreecc/ICLR2025review` (last modified 2024-11-14; row id XmProj9cPs; "rating: 8;8;8;8", "confidence: 5;4;5;4"). The submission then described "595" tasks ([HF dataset](https://huggingface.co/datasets/babytreecc/ICLR2025review)).
- **The four reviews:**
  - **Rating 8, confidence 4.** Quote: "I don't find any major weakness".
  - **Rating 8, confidence 5.**
    - Quote: "It is reasonable to use execution results as the metric for evaluation."
    - W2 quote: "The other aspects include the data complexity (e.g., whether the task requires access to nested schema, any question/data ambiguity, etc.). If these are not as straightforward as the number of tokens, associating some tags to each task would help one to understand the specific challenges associated with the tasks."
  - **Rating 8, confidence 4.** Its weaknesses concern Python and Hadoop/Cassandra coverage, releasing schema-linking data, and token counts. Nothing on labels.
  - **Rating 8, confidence 5.**
    - W3 quote: "The questions are generated by the authors based on the SQLs crawled from forums or tutorials, which might not reflect the nature of real-world BI questions… Including real data engineers to audit the benchmark or participate in the benchmark generation process can make it more convincing."
    - Strength quote: "SQL queries in Spider 2.0 are derived from actual projects and tutorials, enhancing the benchmark's realism and quality."

  Source: [HF dataset](https://huggingface.co/datasets/babytreecc/ICLR2025review)
- **Retrieval failures.**
  - The OpenReview API answered automated requests with "ChallengeRequiredError … Challenge verification required" (HTTP 403, api.openreview.net and api2.openreview.net, 2026-11-19).
  - The Wayback copies of the forum page do not contain the replies, which load client-side.
  - `QAQqaq/ICLR2025Openreview` holds only metadata and ratings.
  - `smallari/openreview-iclr2025-peer-reviews-RAW` has a reviews-only schema (summary, strengths, weaknesses, questions, rating, confidence; no author responses), and its search index was still loading.

  Sources: [Wayback](http://web.archive.org/web/20260113115824/https://openreview.net/forum?id=XmProj9cPs); [QAQqaq dataset](https://huggingface.co/datasets/QAQqaq/ICLR2025Openreview); [smallari dataset](https://huggingface.co/datasets/smallari/openreview-iclr2025-peer-reviews-RAW)

### Inferences
- **Review did not probe the labels.** Peer review did not test label correctness, and the paper's own validation claim (45% of examples with errors at the first review, 5% after the second) went unchallenged in the reviews available.

### Gaps
- **Not retrieved.** The author responses, reviewer follow-ups and the meta-review were not obtained.
- **Reviews may have changed.** They may have been edited after Nov 14, 2024.
- **Browser route not used.** A logged-in browser could pass the challenge. I did not try this, because it would send the user's session data to OpenReview.

## Q5. Is there a corrected, cleaned or verified release of Spider 2.0, and does it change any of our flagged questions?

### Takeaway
**No corrected Lite release exists**, for BigQuery or any other database.

**The maintainers' own corrections are of three kinds:**
- edits logged from Jan to Aug 2025: 55 of our 73 appear in the log, mostly in batches with no reason given;
- two eval commits that touch 9 of ours;
- the unlogged Oct 29 / Nov 2, 2025 rewrite, which replaced every gold file.

Nothing in the gold files or the evaluator has changed upstream since. The latest commits, on Aug 12, 2026, edit only the README.

**Third-party releases:**
- **Spider2-E** (Snow only) is the only corrected release. It removes 7 of our twins and leaves 66 unchanged.
- **UIUC** released corrected data for BIRD only.
- **EviLink's** rebuilt Snow reference SQL is not public.

### Cited Findings
- **Upstream since Jan 30, 2026.** There are 5 commits since 2026-01-30. The latest three, on 2026-08-12, are "Update README.md", "Highlight ongoing Spider 2.0-Snow access issues" and "Remove HTML span tags from news section". The two before them (2026-01-30) are troubleshooting edits ([commit list](https://github.com/xlang-ai/Spider2/commits/main)).
- **Data update log.**
  - Header quote: "including updates to natural language questions, gold SQL, gold answers, and evaluation scripts".
  - Quote: "Spider2-lite and Spider2-snow are updated simultaneously."
  - The last entry is "2025-08-06".

  Source: [Data Update Log](https://docs.google.com/document/d/1a69mxO7m1nMndXp8H_-aggvYDbcbiS3rV9GPXEw-DeM/edit)
- **Our ids in the log** (55 of 73; every entry predates the rewrite). Reasons are stated only in these cases:
  - "'Bq275': update question" (2025-02-25);
  - "update question: bq035" and "update eval config: … bq055, … bq419" (2025-05-21);
  - "sf_bq112, add table, fix gold table" (2025-07-12);
  - "question: ga005, ga030, …, ga014, ga009, …, ga022" and "answer edit: … ga019, ga022" (2025-01-21);
  - a geospatial external document added for bq208, bq293 and bq064 (2025-01-10).

  All other mentions are in unexplained batches (2025-01-23, 01-28, 02-10, 03-11, 03-31). The 18 never logged: bq034, bq374, bq103, bq161, bq227, bq362, ga004, bq090, bq102, bq130, bq165, bq234, bq330, bq151, bq308, ga010, bq424 and bq389. Source: [Data Update Log](https://docs.google.com/document/d/1a69mxO7m1nMndXp8H_-aggvYDbcbiS3rV9GPXEw-DeM/edit)
- **Commit d79b85e9** (2025-05-22), "update lite eval bq022 bq034 bq055 bq169 bq278 bq293 bq308 bq396 bq432". It changed the a and b gold CSVs of 8 of ours: bq022, bq034, bq055, bq169, bq278, bq293, bq308 and bq432 ([commit](https://github.com/xlang-ai/Spider2/commit/d79b85e9)).
- **Commit b92f19e7** (2025-08-05), "fix bq363". It changed `spider2-lite.jsonl` and `spider2-snow.jsonl`, the question files ([commit](https://github.com/xlang-ai/Spider2/commit/b92f19e7)).
- **The rewrite.** In our clone, Snow gold exec_result was last changed by 575a7a4f ("update 1029", 2025-10-29). That is the rewrite that replaced every gold file; our audit covers it (local `git log`; [Nov 19 report](/Users/deepikapalagani/Documents/nl2sql-databao/nl2sql-v2/reports/Spider2%20Lite%20BigQuery%20full%20label%20audit.md)).
- **Spider2-E.**
  - Self-description: "a corrected, reproducible version of the Snowflake split of the Spider 2.0 benchmark". Tasks go from 547 to 524.
  - Its 7 removals of our twins are quoted in the table above. Its 5 added variants (sf_bq111, sf_bq276, sf_bq430, sf_bq458, sf_local344) do not involve ours.
  - Its evaluator now rejects SQL that hard-codes answers ("HARDCODED_CASE_MAP") and treats empty-vs-empty results as a match.

  Source: [README](https://github.com/EmergenceAI/Spider2-E)
- **UIUC's corrected data covers BIRD only.** Quote: "we have released two versions of the dataset: (1) Arcwise-Plat-SQL … (2) Arcwise-Plat". These are BIRD Mini-Dev ([arXiv HTML v3](https://arxiv.org/html/2601.08778v3)).
- **EviLink.** Quote: "We release the reference SQL and evaluation labels." The sentence follows its BIRD-Dev description. No repository was found ([arXiv HTML v2](https://arxiv.org/html/2605.29670v2)).
- **AIFunc** (written partly by the Spider 2.0 team) builds new AI-function tasks rather than correcting old ones. Quote: "As in Spider 2.0, future submissions may reveal additional valid solutions or residual underspecification not captured by the current reference SQL and evaluation configuration" ([arXiv HTML v1](https://arxiv.org/html/2607.06229v1)).

### Inferences
- **Most published claims describe labels no longer in use.** The rewrite replaced every gold file. Every claim based on pre-rewrite gold therefore describes labels that are no longer the scored ones:
  - UIUC;
  - the Spider 2.0 paper's validation;
  - ReFoRCE;
  - DSR-SQL's 121-task set;
  - GitHub issues filed before Nov 2025;
  - the log entries above.

  Only Spider2-E, EviLink (120-SQL snapshot) and our audit clearly look at post-rewrite gold.
- **Ours is the only per-question check of Lite BigQuery.** As far as I found, our audit is the only per-question check of the post-rewrite Lite BigQuery gold.

### Gaps
- What the batched log entries changed for each id is not stated.
- Which release "Spider 2.0–Snow-0212" (TAHOE) refers to is unclear.

## Q6. How do the categories and rates other works report compare with ours?

### Takeaway
**Our rates are lower, but not directly comparable.**
- **Ours.** Of the 191 questions in the Nov 19 pass, 57 are flawed (29.8%): 16 gold wrong (8.4%), 22 scoring defects (11.5%) and 19 with two fair readings (9.9%), plus 3 unclear.
- **On UIUC-like definitions.** Counting only gold wrong plus ambiguity gives 35 of 191 (18.3%).
- **UIUC.** It reports 62.8% for 121 Snow public-gold tasks, using pre-rewrite gold SQL, counting ambiguity as an error, and verifying with check queries.

**Categories map only partly:**
- our "gold wrong" corresponds to UIUC's E1–E3;
- our "two fair readings" corresponds to UIUC's E4, AIFunc's C5 and SpotIt's "ambiguous question";
- our "scoring defect" and "data drift" have no UIUC counterpart, because UIUC judged SQL, not result files or the scorer;
- Spider2-E's drift and engine-difference classes are the closest match to our drift findings and to the Snowflake look of the rewritten files.

### Cited Findings
- **Our counts.** Of 191 questions: "131 labels are right, 16 gold answers are wrong, 22 have scoring defects, 19 allow a second fair reading, and 3 are unclear". The second check confirmed 28 and rejected 6 of the 34 strict changes. The Nov 18 sample of 13 was selected from judge losses, and 12 of 13 were flawed ([Nov 19 report](/Users/deepikapalagani/Documents/nl2sql-databao/nl2sql-v2/reports/Spider2%20Lite%20BigQuery%20full%20label%20audit.md); [Nov 18 report](/Users/deepikapalagani/Documents/nl2sql-databao/nl2sql-v2/reports/Spider2%20Lite%20BigQuery%20gold%20errors.md))
- **UIUC.**
  - Rate: 76 of 121 (62.8%) after the maintainers' July 13, 2025 question rewrite; 66.1% before it (= 80 of 121, the CIDR figure).
  - Shares of the erroneous tasks: E1 48.68%, E2 57.89%, E3 11.84%, E4 23.68%. They overlap, so they sum to more than 100%.
  - Definition quote: "We consider an example to be incorrect if it exhibits any of E1 - E4".

  Sources: [arXiv HTML v3](https://arxiv.org/html/2601.08778v3); [Nov 18 notes](/Users/deepikapalagani/Documents/nl2sql-databao/nl2sql-v2/research_notes/Spider2%20Lite%20BigQuery%20gold%20errors/literature_audits.md)
- **Spider2-E.**
  - 23 of 547 Snow tasks removed (4.2%): 20 drift and 3 revoked shares.
  - 5 engine-difference variants added "because of fundamental BigQuery vs Snowflake engine differences".
  - 28 of its own 32 non-exact matches blamed on the benchmark (20 drift, 5 engine, 3 unavailable), and 4 on its own query logic.

  Sources: [README](https://github.com/EmergenceAI/Spider2-E); [blog](https://www.emergence.ai/blog/spider2-under-the-microscope-data-drift-engine-gaps-and-the-case-for-spider2-e)
- **AIFunc.** Quote: "7 of the 30 S1 instances (23%) show signs of annotation issues (C5), where the gold query encodes constraints absent from the instruction or admits multiple valid answers". C5 is defined as "ambiguous or incorrect gold queries" ([arXiv HTML v1](https://arxiv.org/html/2607.06229v1)).
- **Context from other benchmarks** (not Spider 2.0):
  - SpotIt, BIRD: 31 of 36 universally disagreed questions have problematic gold ([arXiv HTML v2](https://arxiv.org/html/2510.26840v2));
  - SALUS: 37% BIRD dev, 27% Spider 1.0 dev ([arXiv HTML v1](https://arxiv.org/html/2610.05540v1));
  - ReViSQL, BIRD Train: "errors corrected in 61% of instances" ([arXiv HTML v4](https://arxiv.org/html/2603.20004v4));
  - Google, Spider 1.0 / BIRD / KaggleDBQA: "over two-thirds of “generator failures” actually stem from flawed benchmark labels" ([PVLDB PDF](https://www.vldb.org/pvldb/vol19/p3732-alrashed.pdf)).

| Category | Ours (Lite BigQuery, post-rewrite result files + scorer; 191 questions) | UIUC (Snow, pre-rewrite gold SQL; 121 tasks) | Spider2-E (Snow, post-rewrite; 547 tasks) | AIFunc (sampled failures) |
|---|---|---|---|---|
| Gold contradicts question, data or documentation | 16 gold wrong (8.4%), including "different things merged under one name" (bq019, bq108, bq419) | E1 semantics mismatch, E2 data/schema mismatch (e.g. join or flatten inflation), E3 domain knowledge; 76 tasks with any of E1–E4 (62.8%) | Not assessed ("annotation errors" left to Jin et al.) | C5, first clause (gold constraints not in the instruction) |
| Ambiguity, more than one fair answer | 19 two fair readings (9.9%); counted only in our lenient view | E4 ambiguity (18 of the 76); counted as an error | — | C5, second clause ("admits multiple valid SQL queries"); 7 of 30 S1 tasks |
| Scorer or config rejects or accepts wrongly | 22 scoring defects (11.5%): mandatory extra columns, formats, tolerance, `condition_cols` | Not assessed (SQL audited, not scorer) | Evaluator patches: empty-vs-empty, `condition_cols` padding, hard-coding rejection | — |
| Data drift | bq022, bq034, bq169, bq362 confirmed; bq363 rejected | — | 20 drift removals | — |
| Engine / dialect semantics | Rewritten Lite files look Snowflake-made (bq002 Monday weeks, bq035 radius, bq185 minute counts) | — | 5 tasks where Snowflake output differs from the BigQuery-made gold | — |

Sources for the table: [Nov 19 report](/Users/deepikapalagani/Documents/nl2sql-databao/nl2sql-v2/reports/Spider2%20Lite%20BigQuery%20full%20label%20audit.md); [arXiv HTML v3](https://arxiv.org/html/2601.08778v3); [Spider2-E README](https://github.com/EmergenceAI/Spider2-E); [AIFunc](https://arxiv.org/html/2607.06229v1)

### Inferences
- **Why the rates differ.** Method and object, more than true quality differences, explain most of the gap between our 18–30% and UIUC's 62.8%:
  - the audited object (gold SQL vs result files plus scorer);
  - the snapshot (pre vs post rewrite);
  - the split (Snow public-gold subset vs all Lite BigQuery);
  - the selection (tasks with public SQL vs every question);
  - the method (UIUC ran check queries; our auditors ran none and saw at most 50 rows of each result).
- **Opposite biases.** Our gold-wrong count is probably low relative to UIUC's method. UIUC's E4, in turn, counts ambiguity as an error even when the gold is one fair reading, which our strict view does not.
- **One answer key, two engines.** Both directions of engine trouble trace to the shared Lite/Snow answer key:
  - Spider2-E finds Snowflake output that differs from gold made on BigQuery;
  - our audit finds rewritten Lite gold that looks Snowflake-made.

### Gaps
- **No direct comparison.** No published error rate exists for Spider 2.0-Lite BigQuery (or GA) gold, so no like-for-like comparison is possible.
- **Spider 2.0-DBT.** No audit of DBT tasks was found in the searches, and the one DBT-focused paper scanned (Thinkquel, [arXiv 2510.00186v2](https://arxiv.org/abs/2510.00186)) contains no gold-error passage.
