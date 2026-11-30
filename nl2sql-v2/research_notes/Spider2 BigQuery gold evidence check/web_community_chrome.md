# Outside evidence on Spider 2.0-Lite / Snow gold answers: web and community sweep through Chrome

Research date: 2026-11-20. Work was read-only. I used one tab of the user's signed-in Chrome, plus WebFetch to pull passages out of long arXiv pages and blog posts. Nothing was posted, liked or submitted. I did not sign in anywhere, solve any CAPTCHA, run SQL or open a cloud console.

The earlier pass is in `research_notes/Spider2 Lite BigQuery gold error survey/` (literature_papers.md, blogs_community.md, official_spider2_sources.md). "New" below means not in those notes, and not one of the items the brief listed as known: the UIUC audit, Spider2-E, tabulaflow, sieval, NeMo Gym, and Spider2 issues #68 and #62.

**Quotes.** Copyright rules limit me to one short verbatim quote. Everything else is a paraphrase, marked "(paraphrase)". Each paraphrase gives an exact locator (URL, note id or file line) so the original wording can be pulled directly.

## Bottom line

- **One new piece of item-level outside evidence.** The anonymous authors of ICLR 2027 submission 14265 (DBCC) wrote their own gold SQL for the Spider 2.0-Snow questions that have no public gold SQL. They checked each query against the official gold result and dropped the 78 questions they could not match. Their released 469-question file is public.
  - **4 of our 14 priority twins were dropped:** sf_bq009, sf_bq275, sf_bq376 and sf_ga022.
  - **The other 10 were kept as "verified":** sf_bq019, 108, 419, 120, 326, 374, 424, 203, sf_ga014 and sf_ga005.
  - **What this does and does not show.** It is consistent with our flags for the 4, and it is not a statement that any gold is wrong. For several of the 10, DBCC's matching SQL uses the very reading our audit questions (details in §1).
- **No new named claims.** No new paper, blog, forum post, social post or Chinese-language article names any of our ids as wrong. Everything else new is general: restatements of the UIUC rates, a note that one BigQuery dataset is no longer public, and a remark that Spider 2.0 scoring is "still settling".
- **No maintainer statement.** I found no maintainer errata or response on the official site, Hugging Face or X.

## 1. New: DBCC re-annotation of Spider 2.0-Snow (ICLR 2027 submission 14265)

**Source**
- Title: "Database Context Compression for Text-to-SQL on Real-World Large Databases" (DBCC). The authors are anonymous; the paper is under double-blind review.
- Dates: submitted 2026-09-11; the relevant author response is dated 2026-11-16, 08:15 UTC.
- Forum: https://openreview.net/forum?id=Ysfb5v0XRb
- Note "Response to Reviewer GnBp (Part I)": https://openreview.net/forum?id=Ysfb5v0XRb&noteId=GAulphGhp3. The same note in JSON: https://api2.openreview.net/notes?id=GAulphGhp3
- OpenReview content is licensed CC BY 4.0.
- Data: https://anonymous.4open.science/r/SchemaCompression/data/input/expand.json (469 questions). The viewer shows snapshot Nov 16, 2026, 1,579.0 KB, 11,868 lines. The 120-question set with official gold SQL is `data/input/filtered.json` in the same repository.

**What the note says**
- **The 78 exclusions (paraphrase).** Spider 2.0-Snow releases gold SQL for only 120 of its 547 questions, but gold execution results for all of them. For the other questions the authors wrote gold SQL by hand and checked each query against the gold execution result. 349 passed. The remaining 78 failed and were excluded, in the authors' words because "our annotations could not be successfully verified". All their experiments use 469 questions (120 + 349) over 143 databases.
- **The scorer.** A separate note (Fw5Avx6EHG, Part III) says they used the official Spider 2.0 evaluation scripts rather than writing their own (paraphrase).
- **Two side facts (not about gold).**
  - They could not reproduce the Spider 2.0 paper's figure of 812.1 columns per database from the public schemas.
  - The Snowflake evaluation account had been unavailable since 2026-08-12, citing the Spider2 README (notes PBs4Ohuyqo and zS93iFldPt).
- **Ids named in the text:** none. The ids below come from my check of the released file.

**How I checked the file**
- I used the file viewer's in-page find box (client-side, read-only) and searched for each id in quotes, so "sf_bq01" cannot match "sf_bq011".
- Controls: "sf_bq011" returned 1 of 1; "sf_bq999" returned 0 of 0.
- sf_bq017 is a UIUC-audited task with official Snow gold SQL. It is present, which confirms the file includes the 120 official-SQL questions.
- DBCC's question text matches the official `spider2-snow.jsonl` wording. I checked sf_ga005, sf_bq120 and sf_bq019 against the local clone at 01a4c67c.
- **Why absence means exclusion.** None of our 73 flagged twins has official Snow gold SQL (earlier notes). So an id missing from the 469 is one of the 78 DBCC could not verify.

**Results for the 14 priority twins**

| Id | In DBCC's 469? | DBCC's annotated SQL (paraphrase of the logic, read in the viewer) |
|---|---|---|
| sf_bq009 | **No (excluded)** | — |
| sf_bq275 | **No (excluded)** | — |
| sf_bq376 | **No (excluded)** | — |
| sf_ga022 | **No (excluded)** | — |
| sf_bq019 | Yes (~line 1636) | Takes the top DRG, then the top 3 cities by discharges, **grouped by provider_city only (no state)**, then the discharge-weighted average payment. Merging same-named cities is how a SPRINGFIELD row arises. That matches the accepted variant `bq019_d`, which our audit disputes. |
| sf_bq108 | Yes (~4830) | Uses PERSON_2015 only, months 1–8, grouped by consecutive_number only. Keeps accidents with COUNT(DISTINCT person_number) > 1 and reports the share with more than one person at injury_severity = 4. |
| sf_bq419 | Yes (~1840) | Unions STORMS_1980 to STORMS_1995 and counts per (year, state). It keeps the "top 1000 states" per year, which in practice keeps every state, then sums and takes the top 5. |
| sf_bq120 | Yes (4856) | Takes SNAP households from SNAP_ENROLLMENT on 2017-01-01 by FIPS, and households under $20k from three ACS 2017 5-year income bands. Computes the ratio, keeps rows with SNAP > 0, and takes the top 10 by SNAP households. |
| sf_bq326 | Yes (~6760) | Requires population growth from year_2017 to year_2018 above 1% and growth in SH.XPD.CHEX.PP.CD from 2017 to 2018 above 1%. Restricts to COUNTRY_SUMMARY rows with a non-null region, then counts. |
| sf_bq374 | Yes (~990) | New users are those with newVisits = 1, using their lowest visitNumber. Qualifying users had a first visit longer than 300 s and a later visit with transactions > 0, divided by all new users. **The stored SQL is abbreviated.** It reads only the 2016-08-01…10 and 2017-04-30 tables, plus a comment saying to repeat the SELECT for every daily table in between. As released, it cannot reproduce the gold literally. |
| sf_bq424 | Yes (~6790) | Sums DT.DOD.DLXF.CD **over all years (no year filter)** for countries with a non-null, non-empty region, then takes the top 10. |
| sf_bq203 | Yes (~3300) | Selects entrances with entry = TRUE and ada_compliant = TRUE, joins them to stations **by station_name rather than an id**, and computes per-borough totals and percentages. |
| sf_ga014 | Yes (~7705) | Counts session_start event rows in December 2020. Assigns the channel from the user-level **TRAFFIC_SOURCE field with GA4 default-channel rules, not from event_params**, although the question names event_params. |
| sf_ga005 | Yes (~8446) | Builds Monday-start cohorts from each user's first session_start on their first-touch date. Week-2 retention counts a session_start **exactly on cohort_week + 14 days (a single day)**. |

**Extra ids checked (outside the 14)**
- Other gold_wrong twins: sf_bq034 is present, sf_ga030 is present, sf_ga031 is absent.
- Spider2-E's "drift" removals among our ids:
  - Absent from DBCC: sf_bq009, sf_bq275, sf_bq130, sf_bq165.
  - Present in DBCC: sf_ga014, sf_bq102, sf_bq366.

**How to read it (inferences, not findings)**
- **Exclusion is consistent with a gold problem, but other causes fit too.** DBCC had the gold result as its target and still could not match it for sf_bq009, sf_bq275, sf_bq376 and sf_ga022. That fits our flags. It also fits Snowflake-side data drift (Spider2-E's explanation for sf_bq009 and sf_bq275), engine differences, or annotator failure. DBCC gives no per-question reason.
- **"Verified" means reachable, not correct.** It means some query reaches one accepted gold variant under the official any-variant, column-subset scorer. For sf_bq019, sf_ga014, sf_bq424, sf_bq203 and sf_ga005, the matching SQL uses readings that are open to question:
  - city name without state;
  - traffic_source instead of event_params;
  - a sum over all years;
  - a join by station name;
  - a single-day "week 2".

  Comparing these SQL texts with each of our verdict rationales may support our case. I did not do that here: I have not read the verdict files in this pass.
- **The "verified" label is not reliable for every item.** The sf_bq374 entry shows the released SQL does not always match the claim.
- **Snowflake, not BigQuery.** All of this is Snow-side, on Snowflake copies of the data. Lite on BigQuery shares the gold files but not the data.
- **Not a reviewed result.** This is an anonymous submission still under review, and its re-annotation is a side step, not a reviewed contribution. Its style suggests LLM-assisted annotation, but that is my guess; the paper does not say how the SQL was written.
- **Possible next step.** Checking the remaining roughly 52 of our 73 flagged twins takes one in-page search each.

## 2. Other new items (general; none names our ids)

| URL | Author / site, date | Ids | What it says (paraphrase) | Type |
|---|---|---|---|---|
| https://openreview.net/forum?id=TFfOE0cToy (notes K8fSXo8Z11, 3UytVcpQdh; PMZTZMP5tY) | Anonymous authors, ICLR 2027 #42378 "Know When to Abstain: Conformal Confidence Estimation for Text-to-SQL"; notes dated 2026-11-11 and 2026-11-16 | none | They ran 135 SQLite and 204 BigQuery Lite tasks, because one BigQuery dataset is no longer public, and skipped Snowflake because access needs maintainer approval. | General (BigQuery-side staleness, no gold claim) |
| https://arxiv.org/html/2608.15389v2 | Su, Peng, Tian et al., "Agentic-SQL Revisited", arXiv, 2026-08-15 | none | They leave Spider 2.0 out of their leaderboard v1 because systems lack comparable published numbers and the Spider 2.0 scoring protocol is still settling (§4.3, §7). | General |
| https://javatask.dev/blog/agents-at-the-data-boundary-part-5-scoring-a-data-agent/ | Andrii Melashchenko (javatask.dev), 2026-11-18 | none | Read evaluate.py at 5fa8a517. The scorer treats a missing value as 0, so a missing value and a zero compare equal, a coincidence risk. Spider 2.0 itself lists daily-updated tables, so expected rows need a pinned snapshot. | General (scorer and drift risk) |
| https://www.linkedin.com/search/results/content/?keywords=%22Spider%202.0%22%20benchmark%20errors (and the queries in §5) | Vamshi Jandhyala (Bloomberg, about 5 months ago); Knitify AI (about 3 months ago); Neehanth Reddy Maramreddy (about 2 weeks ago); Karan Vaghela (about 3 weeks ago) | none | They restate the UIUC rates. Knitify and Maramreddy add that the 96.70 Snow top score sits on the audited benchmark, so part of it may reflect agreement with a flawed key (their opinion). | General restatement |
| https://www.linkedin.com/search/results/content/?keywords=%22Spider2-E%22 | Emergence AI company post, about 2 months ago | none | Restates the Spider2-E blog: 28 of 32 mismatches were not model reasoning. | Known content, new venue |
| weixin.sogou.com result list (query "Spider 2.0 标注 错误") | 搞数据的老王 (about 2026-11-17); 晓宝科技 (2026-11-11); 可信金科 (2026-11-09) | none | WeChat articles restating UIUC (52.8% and 62.8%/66.1%). | General restatement |
| https://www.sogou.com/web?query=知乎+Spider2+标注错误+text-to-SQL (CSDN result) | CSDN blog "让业务人员直接问数…", 2026-10-31 | none | Restates UIUC. | General restatement |
| https://count.co/ai/text-to-sql | Count.co; the page says its facts were checked on 22 October 2026 | none | Restates UIUC. Its own view is that the 96% Snow score reflects agreement with a flawed key. | General restatement |
| https://www.agenticfabriq.com/blog/why-bird-and-spider-rankings-disagree | Paulina Xu (Agentic Fabriq), 2026-10-12, updated 2026-10-29 | none | A section on broken answer keys restates UIUC. Their own Spider 2.0-lite numbers are on the 135 SQLite questions. | General restatement |
| https://adroit.io/field-notes/text-to-sql-semantic-layer-2026 | Adroit Consulting, 2026-11-17 | none | Restates UIUC and Emergence. Its own view is that an answer key is a snapshot of a moving table. | General restatement |
| https://arxiv.org/html/2610.02122v1 | Tomitsuka et al. (TextQL), "Argo-Bench", 2026-10-01 | none | Restates UIUC. App. H says its counts describe data shape, not the correctness of gold answers. Its gold-table lists agree with gold SQL on 93.8% of questions. | General |
| https://www.google.com/search?q=site%3Areddit.com+%22spider+2.0%22+text-to-sql | r/SyntheticData post (listing snippet only; Reddit is blocked) | none | Restates the UIUC/VLDB rates. | General restatement |
| https://x.com/ddkang/status/2081805487589100862 (seen only as a search snippet) | Daniel Kang, X thread warning builders not to trust benchmarks blindly | none | Announces the UIUC VLDB paper (more than 50% annotation errors in BIRD and Spider 2.0-Snow). Replies could not be read while logged out. | Known content, new venue |
| Scholar listings | Dave, Sarmah, Pasquali survey (arXiv 2611.00171); Ma et al., ACL 2026 data-agent benchmark; ELT-Bench-Verified; Dörschner, Jäkel, Binnig (ACM HILDA 2026, on inverted annotation pipelines); "Schema-Free Text-to-SQL" (arXiv 2610.33946) | none | Restate UIUC or discuss ambiguity and annotation pipelines in general (snippets only). | General |

## 3. Checked and ruled out (irrelevant to our question)

- **CAREFUL, "Be CARE-ful with Text-to-SQL Benchmarks"** (https://openreview.net/forum?id=EF3uDjMiF1; NeurIPS 2026 E&D poster). It builds new tasks on Spider 2.0 schemas and does not reuse Spider 2.0 questions, answers or gold SQL.
- **EviLink ICLR 2027 rebuttals** (https://openreview.net/forum?id=XjsVzdeoFk, 2026-11-13). They report 517 Snow tasks and an "official-SQL subset" of 95. They name no excluded or wrong-gold tasks; the ids they mention are schema-linking examples.
- **Other OpenReview submissions:**
  - ICLR 2026 #19134, "When the Gold Answer Isn't the Only Right One" (withdrawn; Spider 1.0 and BIRD).
  - ICLR 2026 #8734, "Text-to-SQL Benchmarks for Enterprise Realities" (a new benchmark).
- **Papers that use only the 135 SQLite tasks or other benchmarks:**
  - HybridResearcher (arXiv 2610.24899) and SynSQL (arXiv 2604.27261) use only the 135 SQLite tasks.
  - "Certified Against Which Oracle?" (arXiv 2609.25938) uses Spider-Realistic.
  - The Couchbase blog (Soham Sarkar, 2026-05-18) and its VLDB/OpenReview version port the SQLite tasks.
- **Papers that use Lite/Snow but make no gold claim:**
  - C3 AI's "Data Intelligence Agents" (arXiv 2606.19319v2) attributes all 265 Lite/Snow failures to its agent.
  - AgentSM (arXiv 2601.15709): 245 failures, none blamed on gold.
  - "Arming Data Agents with Tribal Knowledge" (arXiv 2602.13521v2): its "removes known annotation errors" refers to BIRD.
  - "Who Grades the Grader?" (arXiv 2607.12790v2) notes only that the evaluator's CSV round-trip is needed to score gold queries.
- **Papers about Spider 1.0, not Spider 2.0:**
  - Sabadosh & Kotsovsky, e-Informatica 21 (2027).
  - The WeChat article on Google's VLDB 2026 verifier (2026-11-08).
- **False lead.** A snippet saying most sampled errors (47 of 68) survived an updated release is from SALUS and concerns BIRD's November 2025 re-annotation, not Spider 2.0.
- **Blogs without gold claims:** ClickHouse (2026-09-10; contamination only), Towards Data Science (Gary Zavaleta, 2026-01-12), Zunkiree Labs (2026-10-05), Antcluster (2026-05-18), Hex DataBench, Alation, Colrows.
- **Company sites:**
  - Snowflake: Cortex Analyst evaluation, an LLM-evaluation page, and the HybridResearcher post.
  - Databricks: generic pages.
  - Google Research: an ICLR 2025 listing.

  None discusses gold correctness.
- **Dataset copies only:**
  - HF `griffith-bigdata/GRAST-SQL-Spider2.0-lite` and `FDAbench2026/FDAbench-Full`, which reuse bq009 as a report task.
  - `tianyang/spider2-aifunc`, which includes sf_bq108 and sf_bq120 as AIFunc tasks.

## 4. The 14 priority ids: everything found outside the Spider2 repo

"Earlier-known" means already in the 2026-11-19/20 notes.

| Id | New today | Earlier-known outside mentions |
|---|---|---|
| bq009 | DBCC excluded sf_bq009 | Spider2-E/Emergence drift removal; Pavlovskiy thesis blames its own system |
| bq019 | DBCC verified sf_bq019 using city-only grouping | Issue #68; `bq019_d` equals the #68 reporter's row |
| bq108 | DBCC verified | none |
| bq419 | DBCC verified | Pavlovskiy thesis: SnowRAG matched the gold |
| bq120 | DBCC verified | none |
| bq326 | DBCC verified | none |
| bq275 | DBCC excluded | Issue #62; Spider2-E drift removal |
| bq374 | DBCC "verified", but its stored SQL is abbreviated | ReFoRCE SKIP_GOLD_SQLS; Pavlovskiy thesis |
| bq376 | DBCC excluded | none |
| bq424 | DBCC verified (sum over all years) | none |
| bq203 | DBCC verified (join by station name) | Issue #59 run warning only |
| ga014 | DBCC verified (TRAFFIC_SOURCE, not event_params) | Spider2-E drift removal; #59 warning |
| ga022 | DBCC excluded | Self-Evolving Search Index uses it as a retrieval example |
| ga005 | DBCC verified (single-day week 2) | none |

Google searches for each id gave only dataset copies and already-known pages (§5). No outside text anywhere calls any of these 14 golds wrong.

## 5. Every search run, and what it returned

**Google** (the "plain web" view, `udm=14`)

*Priority ids*
- "bq108" spider2 → 0 results (the default view showed only an AI overview).
- "sf_bq108" → Hugging Face tianyang/spider2-aifunc; Spider2 snow jsonl and gold-tables jsonl.
- These returned 0 results: "bq019" spider2; "bq120" spider2; "bq326" spider2; "bq424" spider2; "ga014" spider2; "ga005" spider2; "bq019" "spider 2.0"; "bq108" "spider 2.0".
- "sf_bq019" → Spider2 jsonl files; Spider2-E jsonl.
- "bq419" spider2, "bq275" spider2, "bq374" spider2, "bq376" spider2 and "bq203" spider2 → each only the HF spider2-lite viewer.
- "sf_bq419", "sf_bq326", "sf_bq376", "sf_bq424" and "sf_ga005" → Spider2 jsonl files only.
- "sf_bq120" → Spider2 jsonl; HF spider2-aifunc.
- "bq009" spider2 → HF GRAST-SQL-Spider2.0-lite; HF FDAbench-Full.
- "sf_bq009" and "sf_bq275" → Emergence blog and Spider2-E (known); jsonl files.
- "sf_bq374" → jsonl files; Spider2-E jsonl.
- "sf_bq203" → issue #59 (known); jsonl files.
- "sf_ga014" → #59; Emergence; Spider2-E; jsonl files.
- "ga022" spider2 → Self-Evolving Search Index (known); unrelated spam.
- "sf_ga022" → Self-Evolving Search Index; jsonl files.

*Phrases*
- "Spider 2.0" gold errors → UIUC (arXiv and CIDR), TDS, count.co, Zunkiree, Spider2 repo.
- "Spider2-Lite" incorrect gold → javatask.dev, agent-harness-lab README, C3 AI DIA, Couchbase, Agentic Fabriq, HybridResearcher.
- "Spider 2.0" "annotation errors" → UIUC copies (Medium, CIDR, alphaXiv, scixplorer), Onvo AI, CIDR slides.
- "Spider 2.0" "label errors" → tomron (known), general label-noise pages.
- Spider2 benchmark flaws → Emergence, particula.tech, ascii.co.uk, Colrows, count.co, LinkedIn (Tunguz).
- "Spider 2.0" evaluation unreliable → UIUC copies, Agentic Fabriq, Medium (Mysore), Snowflake LLM-evaluation page.
- Spider2 gold update November 2025 → Spider2 site and repo, AIFunc, an ACL industry paper, and the SALUS snippet (false lead).
- "Spider 2.0" "data drift" → Spider2-E, Argo-Bench, an OpenReview data-science evaluation PDF, generic pages.
- Spider2 BigQuery "wrong answer" → Zunkiree, antcluster, Residual Skill Optimization (arXiv), HybridResearcher, generic pages.
- "Spider2-E" → Emergence blog and repo, LinkedIn posts, PR #191, adroit.io.

*Later Google runs, after Google recovered from its CAPTCHA*
- site:snowflake.com "Spider 2.0"; site:databricks.com "Spider 2.0"; site:cloud.google.com, research.google or blog.google "Spider 2.0".
- "audited" "Spider 2.0" gold answers blog.
- site:reddit.com "spider 2.0" text-to-sql → r/LangChain, r/Rag, r/LLMDevs and r/SyntheticData listings; none claims a gold error.
- site:reddit.com spider2 benchmark gold OR wrong OR annotation → irrelevant.
- The phrase check on "the benchmark found a bug" → it was the poster's own access check.
- site:x.com OR site:twitter.com "spider 2.0" with gold/annotation/wrong/errors → Kang thread, Hao AI Lab, Tao Yu, others; no new claims.
- Maintainers' X accounts with annotation/gold/fix terms → 0 results.
- site:zhihu.com "Spider 2.0" 标注 → Zhihu explainers only.
- Title lookups for the papers and blogs opened in §§1–3.

**Google Scholar**
- "Spider 2.0" "annotation errors"
- "Spider 2.0" "gold" "incorrect"
- "Spider2" "label noise" (unrelated machine-learning SPIDER2 method)
- "Spider 2.0-Lite" errors
- "Spider 2.0" "gold answers" wrong OR ambiguous OR outdated
- Search within the papers citing Spider 2.0 (cluster 12940717100009469068), two queries, pages 1–2:
  - "gold" with incorrect/wrong/erroneous plus "Spider 2.0" BigQuery
  - annotation error/label noise/incorrect gold/wrong gold/data drift plus "Spider 2.0"
- Only the items listed in §§2–3 came up; no paper names our ids.

**Bing**
- One title lookup (javatask) worked.
- Then three site:reddit.com queries got a Bing bot challenge, which I did not solve.

**DuckDuckGo (html)**
- Text extraction was refused ("Permission denied for reading page content on this domain"), even after the coordinator's note. Screenshots worked.
- site:reddit.com spider2 gold → Spider-Man game threads.
- site:reddit.com "spider 2.0" text-to-sql → no results.
- site:reddit.com spider2 sql benchmark wrong → generic posts.
- site:reddit.com "spider 2.0" sql → 3D-printing threads.
- reddit "spider2-lite" OR "spider 2.0-lite" → no results.
- site:x.com spider2 gold → irrelevant.
- site:x.com "spider 2.0" wrong → no results.
- site:x.com "spider2-lite" OR "spider 2.0-lite" → no results.
- site:x.com spider2 text-to-sql errors → Kang thread; elvis (harness paper); MicroStrategy.
- site:twitter.com "spider 2.0" text-to-sql annotation → no results.

**Reddit**
- reddit.com/search and old.reddit.com were both refused by Chrome ("This site is not allowed due to safety restrictions").

**X**
- x.com/search?q=spider2%20gold&f=live redirected to the login page, so I did not try f=top.
- The Kang status page reports that the page does not exist for a logged-out viewer.
- The xcancel mirror service is suspended.

**LinkedIn** (signed in)
- spider2 gold → auto-corrected to "spider gold"; mining and finance posts.
- "Spider 2.0" benchmark errors; "Spider 2.0" gold answers; "Spider2-E"; "Spider 2.0-Lite" BigQuery; "Spider 2.0" "answer key".
- Results are summarised in §2. The Lite BigQuery query also returned JetBrains (Rauf Kurbanov) and Ngenux posts, with no gold talk.

**Hugging Face**
- Dataset search for spider2 returned 16 cards. The HF API lists xlangai's Spider2 text-to-SQL datasets as spider2-lite, spider2-localdb and spider2_localdb.
- Discussion tabs:
  - xlangai/spider2-lite has 3 threads, the same as before: the release-date question and two bot PRs.
  - xlangai/spider2-localdb and xlangai/spider2_localdb have none.
  - griffith-bigdata/GRAST-SQL-Spider2.0-lite has 1, an access request.
  - nl2sqlproj/spider2-nl2sql has none.
- The Spider 2.0 paper page (2411.07763) has an empty Community section.

**Chinese sites**
- Zhihu search redirected to a security check that requires login. I did not attempt it, so the other Zhihu terms were not run there.
- Sogou's Zhihu vertical returned an error page. Sogou with site:zhuanlan.zhihu.com returned 0. Sogou web returned UIUC summaries and a CSDN restatement.
- CSDN search (all six terms) returned crawler articles and general Spider 2.0 explainers, none on gold. The one article I opened asked for a security check, which I did not attempt.
- WeChat via Sogou (all six terms plus "Spider 2.0 数据漂移") returned the restatements listed in §2 and the Spider 1.0 verifier article.

**OpenReview**
- "Spider 2.0" gold; Spider2 errors; "Spider 2.0" annotation errors.
- I read forums through api2.openreview.net in Chrome. One automatic browser check cleared by itself.
- WebFetch is blocked by OpenReview's challenge.

**Company blogs and the official site**
- TextQL's Argo-Bench analysis/spider2 folder and the Argo-Bench paper.
- Snowflake, Databricks and Google via site searches.
- spider2-sql.github.io (§6).

## 6. Official site (spider2-sql.github.io), read 2026-11-20

- **The news list** covers:
  - a 2024-10-29 item announcing the evaluation-suite fix and leaderboard refresh;
  - a Snowflake hosting-cost note (`assets/Spider2_Data_Host.md`);
  - MF2A connection errors (`assets/Credential_issue.md`, issue #143);
  - older items back to 2024-12-24.
- **The Snow board's only accuracy note** says the maintainers keep checking the evaluation metrics, so scores may shift slightly while questions stay fixed (paraphrase).
- **Leaderboard rows now show dates.** For example, Genloop Sentinel Agent v2 Pro scores 96.70 (Mar 1, 2026).
- **There is no errata or known-issue list.**

## 7. Sites that blocked me or needed a login

- **Reddit:** hard-blocked by Chrome's safety restrictions (www and old). I saw listings only through Google and DuckDuckGo.
- **X:** login required; logged-out status pages are hidden; the xcancel mirror is suspended.
- **Zhihu:** a bot and login check.
- **CSDN article pages:** a security check (search results were readable).
- **DuckDuckGo:** page-text reading refused; I worked from screenshots.
- **Google:** a reCAPTCHA appeared after about 45 queries. I did not solve it; I switched to Bing and DuckDuckGo, and Google worked again later.
- **Bing:** a bot challenge appeared after a few queries.
- **OpenReview:** blocks WebFetch; Chrome passed its automatic check.
- **adroit.io:** returned 404 to WebFetch at the first URL guess; the real URL worked.
- **PDF handling:** the e-Informatica PDF gave no text through WebFetch. WebFetch automatically cached a copy in the session's tool-results folder, and I read that copy rather than download it.

## 8. Caveats

- **DBCC evidence**
  - It is indirect, anonymous and unreviewed.
  - "Excluded" means DBCC could not reproduce the gold on Snowflake; it does not mean the gold is wrong.
  - "Verified" means one accepted variant is reachable by some SQL, under the lenient official scorer.
  - The sf_bq374 entry shows the released SQL may be abbreviated.
- **Snippet-only sources.** For Reddit and X I saw only search-engine snippets, so absence there is weak evidence.
- **WeChat and Zhihu coverage is partial:** Sogou ranks loosely, and Zhihu itself was blocked.
- **Not covered:** GitHub code and issue search was left to the parallel GitHub-focused agent.
