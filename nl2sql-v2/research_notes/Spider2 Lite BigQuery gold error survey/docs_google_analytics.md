# Spider 2.0-Lite Google Analytics and Firebase gold labels: what official documentation and the benchmark's own files show

Compiled 2026-11-19. No query was run against any warehouse. Local link targets are relative to the repository root
`/Users/deepikapalagani/Documents/nl2sql-databao/`. "Trace kN" means the agent's own session
`results/bq17/bigquery_passk_nov2026_17/lane_kN/traces/<iid>.json` (lane 0 = k1): these are BigQuery results the agent
saw during the Nov 2026 benchmark run (measured facts about the data, not re-run here). "Pre-rewrite" means the file at
Spider2 commit `5fa8a517^` (Lite) or `575a7a4f^` (Snow), read with read-only `git show`. "Audit" means
`nl2sql-v2/research_notes/Spider2 Lite BigQuery full label audit/verdicts.json` (first auditor) and `second_check.json`
(second auditor). Web quotes were taken from pages opened on 2026-11-19 through a fetch tool that renders the page as
text, so punctuation and table layout can differ slightly from the page. Arithmetic marked "my arithmetic" was done
locally on the cited values.

## Q0. Where do the current gold files come from? (background for every case)

### Takeaway
Every current Lite gold file for the BigQuery questions is a byte-for-byte copy of the Spider 2.0-Snow file written on
2025-10-29, and the pre-rewrite files were also identical across the two splits, so the "Snow twin" is the same
evidence, not a second check. Several headers are Snowflake SQL text, so (inference) the current answers were computed
with new queries on the Snowflake copies, while the Lite gold SQL stayed as it was.

### Cited Findings
- All 591 current Lite gold files whose names start with `bq` or `ga` are byte-identical to their `sf_` twin files (591
  identical, 0 different, 0 without a twin; `cmp` over both folders) — [Lite gold folder](Spider2/spider2-lite/evaluation_suite/gold/exec_result/), [Snow gold folder](Spider2/spider2-snow/evaluation_suite/gold/exec_result/)
- For all 13 questions in this note, the pre-rewrite Lite file equals the pre-rewrite Snow file (equal hashes of
  `git show 5fa8a517^:...` and `git show 575a7a4f^:...sf_...`) — [Spider2 git history](Spider2/)
- The Lite rewrite is commit 5fa8a517 (2025-11-02, "update spider2lite eval") and the Snow rewrite is commit 575a7a4f
  (2025-10-29, "update 1029"); both have git author lfy79001, the same name as the maintainer account that answers in
  issue #62 — [Spider2 git log](Spider2/), [issue #62](https://github.com/xlang-ai/Spider2/issues/62)
- Headers of current files are Snowflake SQL: ga030_a.csv's header is `"TO_CHAR(""COHORT_WEEK"", 'YYYY-MM-DD')"`,
  ga030_b.csv's is `"TO_CHAR(COHORT_WEEK, 'YYYY-MM-DD')"`, and ga019_a.csv's header is a multi-line expression on
  `I.""USER_FIRST_TOUCH_TIMESTAMP""` and `604800000000` — [ga030_a.csv](Spider2/spider2-lite/evaluation_suite/gold/exec_result/ga030_a.csv), [ga030_b.csv](Spider2/spider2-lite/evaluation_suite/gold/exec_result/ga030_b.csv), [ga019_a.csv](Spider2/spider2-lite/evaluation_suite/gold/exec_result/ga019_a.csv)
- In the Snowflake copy, GA360's nested records are untyped JSON columns: `"totals" VARIANT`, `"trafficSource" VARIANT`,
  `"hits" VARIANT`, `"fullVisitorId" VARCHAR` — [Snow GA360 DDL](Spider2/spider2-snow/resource/databases/GA360/GOOGLE_ANALYTICS_SAMPLE/DDL.csv)
- The Snowflake copies list every daily table: 366 GA360 tables (20160801-20170801), 114 Firebase tables
  (20180612-20181003), 92 GA4 tables (20201101-20210131) — [Snow database listings](Spider2/spider2-snow/resource/databases/)
- Gold SQL exists for bq008, bq009, bq275, bq374, ga004, ga019, ga020 and ga022 only; none for ga005, ga009, ga014,
  ga030, ga031; bq009.sql was last changed 2025-02-27 (d72b6a2f) and was not touched by the rewrite — [Lite gold SQL folder](Spider2/spider2-lite/evaluation_suite/gold/sql/)
- No Snow gold SQL exists for any of the 13 questions (the Snow SQL folder has 120 files; the only GA one is sf_ga001) — [Snow gold SQL folder](Spider2/spider2-snow/evaluation_suite/gold/sql/)
- Spider2's README news item for 2025-10-29 gives the only public explanation: "We fixed the evaluation-suite issue, so
  scores are now more accurate and stable." — [Spider2 README, local submodule at 01a4c67c](Spider2/README.md)
- The public Spider2 "Data Update Log" records question edits for several of these questions in Jan-Mar 2025 but has no
  entry for the Oct/Nov 2025 replacement; its latest entry is 2025-08-06 ("sf_bq294, fix eval") — [Spider2 Data Update Log](https://docs.google.com/document/d/1a69mxO7m1nMndXp8H_-aggvYDbcbiS3rV9GPXEw-DeM)
- The rewrite also changed scoring settings, e.g. bq009 went from `condition_cols [] / ignore_order false` to
  `[1] / true`, and ga022 from `[] / false` to per-file `[[1,2,3],[0,1,2],[0,1,2],[0,1,2]] / true` — [current eval config](Spider2/spider2-lite/evaluation_suite/gold/spider2lite_eval.jsonl); pre-rewrite lines via `git show 5fa8a517^:spider2-lite/evaluation_suite/gold/spider2lite_eval.jsonl`
- Google describes the datasets as fixed samples: GA360 "for the period of 1-Aug-2016 to 1-Aug-2017" — [[UA] Google Analytics sample dataset for BigQuery [Legacy]](https://support.google.com/analytics/answer/7586738?hl=en); GA4 ecommerce "for three months from 2020-11-01 to 2021-01-31" — [GA4 web ecommerce demo dataset](https://developers.google.com/analytics/bigquery/web-ecommerce-demo-dataset); Flood-It "for 114 days" — [GA4 gaming demo dataset](https://developers.google.com/analytics/bigquery/app-gaming-demo-dataset)

### Inferences
- A Lite file matching its Snow twin is not corroboration: it is the same artifact copied between folders.
- The Snowflake headers and VARIANT storage mean the new answers came from queries written for Snowflake, not from the
  Lite gold SQL; translation (JSON paths, week and time-zone functions) is a plausible entry point for errors. This
  explains why files and gold SQL disagree, without saying which is right.
- Where a lane's logic matches the pre-rewrite gold, its Nov 2026 BigQuery result reproduces the 2024 value (bq009:
  118,015.76 exactly; bq275: 230 visitors exactly; bq374: within 0.002 points), and ga014's file a is reproduced exactly
  by user-level grouping. So the BigQuery tables did not change between 2024 and Nov 2026, which argues against "data
  drift" as an explanation on the BigQuery side.

### Gaps
- Nothing public says how the Oct 2025 Snow answers were produced (queries, engine, session time zone, week settings).
- The repository holds only schemas and five sample rows per Snowflake table, so I could not check that the Snowflake
  copies hold the same rows as BigQuery.

## bq009 (ga360): revenue difference for the top 2017 traffic source

### Takeaway
Strong case that the files are wrong: 4,659.15 is not the difference between any two monthly totals of the documented
revenue field, while the gold SQL, the pre-rewrite gold (both splits), three lanes (118,015.76) and an outside re-run
(32,785.17) all disagree with it. Which of 118,015.76 or 32,785.17 is right is only moderately settled (one-day August).

### Cited Findings
- Question: "Which traffic source has the highest total transaction revenue for the year 2017, and what is the
  difference in millions (rounded to two decimal places) between the highest and lowest monthly total transaction
  revenue for that traffic source?" Attached document: google_analytics_sample.ga_sessions.md — [spider2-lite.jsonl](Spider2/spider2-lite/spider2-lite.jsonl)
- Wording history: Dec 2024 "Which traffic source receives the top revenue in 2017 and what is the difference
  (millions, rounded to two decimal places) between its highest and lowest revenue months?"; current wording since
  2025-02-10; the pre-rewrite gold dates from 2024-12-12 — [git history of spider2-lite.jsonl](Spider2/spider2-lite/spider2-lite.jsonl)
- Accepted files: bq009_a.csv `(direct),4659.15`; bq009_b.csv `"""(direct)""",4659.15`; scoring condition_cols `[1]`
  (only the difference column is checked), ignore_order true — [bq009_a.csv](Spider2/spider2-lite/evaluation_suite/gold/exec_result/bq009_a.csv), [bq009_b.csv](Spider2/spider2-lite/evaluation_suite/gold/exec_result/bq009_b.csv), [eval config](Spider2/spider2-lite/evaluation_suite/gold/spider2lite_eval.jsonl)
- Field definition (benchmark's copy of Google's UA schema): totals.totalTransactionRevenue "Total transaction revenue,
  expressed as the value passed to Analytics multiplied by 10^6 (e.g., 2.40 would be given as 2400000)." — [google_analytics_sample.ga_sessions.md](Spider2/spider2-lite/resource/documents/google_analytics_sample.ga_sessions.md)
- Google's UA cookbook divides revenue the same way: "SUM(totals.transactionRevenue)/1000000 AS revenue" — [[UA] BigQuery cookbook [Legacy]](https://support.google.com/analytics/answer/4419694?hl=en)
- Measured (trace k1 q4; k2 q3 shows the raw values, e.g. 96134160000): (direct)'s 2017 monthly totals / 10^6 are
  Jan 96,134.16, Feb 98,118.79, Mar 94,102.63, Apr 99,197.44, May 96,132.33, Jun 97,231.62, Jul 126,887.80,
  Aug 8,872.04 (only 1 Aug exists); (direct) leads 2017 with 716,676.81, ahead of google 166,996.95 and dfa 119,533.57
  (k1 q3) — [trace k1 bq009](results/bq17/bigquery_passk_nov2026_17/lane_k1/traces/bq009.json), [trace k2 bq009](results/bq17/bigquery_passk_nov2026_17/lane_k2/traces/bq009.json)
- Max minus min is 118,015.76 with the one-day August and 32,785.17 over Jan-Jul; the pair differences closest to
  4,659.15 are 5,094.81 (Apr - Mar) and 4,016.16 (Feb - Mar) (my arithmetic on the trace values) — [trace k1 bq009](results/bq17/bigquery_passk_nov2026_17/lane_k1/traces/bq009.json)
- The audit adds that (direct)'s Jan-Jun product revenue (hits.product.productRevenue, from bq002 traces) spans
  4,905.81, so the product-revenue field does not give 4,659.15 either — [audit verdicts.json](<nl2sql-v2/research_notes/Spider2 Lite BigQuery full label audit/verdicts.json>)
- Gold SQL: monthly `ROUND(SUM(totals.totalTransactionRevenue) / 1000000, 2)` over `ga_sessions_2017*`, top source by
  yearly sum, then MAX - MIN — [bq009.sql](Spider2/spider2-lite/evaluation_suite/gold/sql/bq009.sql)
- Pre-rewrite gold, identical in Lite and Snow: `source,diff_revenue` / `(direct),118015.76` (eval then:
  condition_cols [], ignore_order false) — `git show 5fa8a517^:spider2-lite/evaluation_suite/gold/exec_result/bq009.csv`, `git show 575a7a4f^:spider2-snow/evaluation_suite/gold/exec_result/sf_bq009.csv`
- Current Snow twin files sf_bq009_a/b are identical to the Lite files (4,659.15) — [Snow gold folder](Spider2/spider2-snow/evaluation_suite/gold/exec_result/)
- Lanes: lanes 0 and 2 return 118,015.76; lane 1 returns 118,015.76 with raw max 126,887,800,000 and min 8,872,040,000;
  lane 3 divides by 10^9 and returns 118.02 — [packet bq009](results/bq17/audit/packets/bq009.md)
- Audit: gold_wrong (medium); strict and lenient lanes [0,1,2]; second check "confirm" — [verdicts.json](<nl2sql-v2/research_notes/Spider2 Lite BigQuery full label audit/verdicts.json>), [second_check.json](<nl2sql-v2/research_notes/Spider2 Lite BigQuery full label audit/second_check.json>)
- Outside re-run: the Spider2-E fork (EmergenceAI) removed sf_bq009 with the note "Revenue difference value drifted
  (4659.15 → 32785.17)"; "All Snowflake executions referenced above were performed in late April 2026" — [Spider2-E README](https://raw.githubusercontent.com/EmergenceAI/Spider2-E/main/README.md); its upstream PR #191 is open, with no reviews or maintainer comments — [xlang-ai/Spider2 PR #191](https://github.com/xlang-ai/Spider2/pull/191)

### Inferences
- Spider2-E's 32,785.17 is exactly Jul - Mar, i.e. the full-months reading; an independent run on the Snowflake copy
  therefore also failed to reproduce 4,659.15, which argues against the Snowflake data itself producing that value.
  "Drift" is an unlikely explanation for a fixed 2016-2017 sample.
- "In millions" is muddled: dividing the stored value by 10^6 gives currency units (the gold SQL's convention); literal
  millions would be 0.12 (or 0.03 for full months). No file holds those, so the relabel to lanes 0-2 assumes the gold
  SQL's convention, and lane 3's 118.02 fits no reading.
- "For the year 2017" and the gold SQL's `ga_sessions_2017*` both include the one-day August, which favours 118,015.76
  over 32,785.17; a reader could still call excluding a one-day month the better analysis.

### Gaps
- How 4,659.15 was computed is unknown; it matches no aggregation tried by the audit or here.
- Google's own UA schema page can no longer be opened (see KQ1), so the field definition comes from the benchmark's
  copy of it and from Google's still-live cookbook.

## bq275 (ga360): visitors whose first transaction was on mobile, later than their first visit

### Takeaway
Strong case: the four accepted files are mutually inconsistent fragments (33, 23, 37 and 8 visitors) of the
230-visitor answer that the gold SQL, the pre-rewrite gold and all four lanes produce, and with condition_cols [] no
complete answer can pass any file.

### Cited Findings
- Question: "Which visitor IDs belong to users whose first transaction occurred on a device explicitly labeled as
  'mobile' on a later date than their first visit?" No time window; no attached document — [spider2-lite.jsonl](Spider2/spider2-lite/spider2-lite.jsonl)
- Wording history: Nov 2024 "...made their first transaction on a mobile device on a different day than their first
  visit?"; 2025-02-10 "...on a later date..."; 2025-02-25 "explicitly labeled as 'mobile'" — [git history of spider2-lite.jsonl](Spider2/spider2-lite/spider2-lite.jsonl)
- The last change followed GitHub issue #62, which noted "some devices may have a deviceCategory = "tablet", but still
  be mobile (i.e., isMobile = TRUE)"; a maintainer replied "We have updated the question." — [xlang-ai/Spider2 issue #62](https://github.com/xlang-ai/Spider2/issues/62)
- Field definitions (benchmark's copy of the UA schema): device.deviceCategory "The type of device (Mobile, Tablet,
  Desktop)."; hits.transaction.transactionId "The transaction ID of the ecommerce transaction."; date "The date of the
  session in YYYYMMDD format."; visitNumber "The session number for this user. If this is the first session, then this
  is set to 1." — [google_analytics_sample.ga_sessions.md](Spider2/spider2-lite/resource/documents/google_analytics_sample.ga_sessions.md)
- Files (my check, leading zeros stripped): a has 33 IDs (17 in the pre-rewrite 230), b 23 (22), c 37 (36), d 8 (8);
  b is a subset of c; d shares no ID with a, b or c; ID 4950411203281265700 is in a, b and c but not in the 230; the four
  files together hold 64 distinct IDs, 48 of them in the 230 — [bq275_a.csv](Spider2/spider2-lite/evaluation_suite/gold/exec_result/bq275_a.csv) to [bq275_d.csv](Spider2/spider2-lite/evaluation_suite/gold/exec_result/bq275_d.csv); `git show 5fa8a517^:spider2-lite/evaluation_suite/gold/exec_result/bq275.csv`
- Scoring: condition_cols [] and ignore_order true, unchanged by the rewrite — [eval config](Spider2/spider2-lite/evaluation_suite/gold/spider2lite_eval.jsonl)
- Gold SQL: first visit = MIN(date) per fullvisitorid; first transaction = MIN(date) of hits with a transactionId;
  device on that date = deviceCategory "mobile"; DATE_DIFF(...) > 0 — [bq275.sql](Spider2/spider2-lite/evaluation_suite/gold/sql/bq275.sql)
- Pre-rewrite gold (Lite and Snow identical): 230 visitor IDs — `git show 5fa8a517^:...bq275.csv`, `git show 575a7a4f^:...sf_bq275.csv`
- Lanes: all four return 230 rows and every visible row (50, 50, 12, 12) is in the pre-rewrite set; lane 1's stricter
  rule (the earliest transaction session itself is mobile) gives the same count — [packet bq275](results/bq17/audit/packets/bq275.md), [second_check.json](<nl2sql-v2/research_notes/Spider2 Lite BigQuery full label audit/second_check.json>)
- Audit: gold_wrong (high), strict [0,1,2,3]; second check "confirm"; the first auditor notes dated members suggest each
  file covers only some months (10 of 11 dated file-b visitors first bought in July 2017, both dated file-d visitors in
  January 2017) — [verdicts.json](<nl2sql-v2/research_notes/Spider2 Lite BigQuery full label audit/verdicts.json>)
- Outside view: Spider2-E removed sf_bq275: "GA360 sessions are rolling/dynamic — `fullVisitorId` set changes per
  capture" — [Spider2-E README](https://raw.githubusercontent.com/EmergenceAI/Spider2-E/main/README.md)
- Google: the GA360 sample covers "1-Aug-2016 to 1-Aug-2017" and "Data for some fields have been obfuscated such as
  fullVisitorId" — [[UA] Google Analytics sample dataset for BigQuery [Legacy]](https://support.google.com/analytics/answer/7586738?hl=en)

### Inferences
- The fragments look like outputs over partial date ranges; the question has no window, so none of them can be the
  answer.
- "Rolling/dynamic sessions" conflicts with Google's description of a fixed one-year sample and with the Nov 2026 lanes
  reproducing the Nov 2024 count of 230 exactly.

### Gaps
- Full lane results were not stored, so "lanes = the 230 set" rests on identical logic, identical counts and visible
  rows.
- An untested reading defines "first visit" by visitNumber = 1 rather than the first date in the dataset; it would
  differ for visitors already returning on 1 Aug 2016. Neither the gold SQL nor any lane uses it.

## bq374 (ga360): share of new users with a long first visit and a later purchase

### Takeaway
Strong case: the two files (0.152247% and 0.04%) disagree with each other and with the stated definition, whose result,
about 0.308% (about 1,690-1,710 of 549,137 new users), is also the gold SQL's own pre-rewrite answer.

### Cited Findings
- Question: "Calculates the percentage of new users who, between August 1, 2016, and April 30, 2017, both stayed on the
  site for more than 5 minutes during their initial visit and made a purchase on a subsequent visit at any later time,
  relative to the total number of new users in the same period." Unchanged since Nov 2024; no attached document — [spider2-lite.jsonl](Spider2/spider2-lite/spider2-lite.jsonl), [git history](Spider2/spider2-lite/spider2-lite.jsonl)
- Files: bq374_a.csv 0.152247; bq374_b.csv 0.04; condition_cols [] — [bq374_a.csv](Spider2/spider2-lite/evaluation_suite/gold/exec_result/bq374_a.csv), [bq374_b.csv](Spider2/spider2-lite/evaluation_suite/gold/exec_result/bq374_b.csv)
- Field definitions (benchmark's UA schema copy): totals.newVisits "Total number of new users in session (for
  convenience). If this is the first visit, this value is 1, otherwise it is null."; totals.timeOnSite "Total time of the
  session expressed in seconds."; totals.transactions "Total number of ecommerce transactions within the session." — [google_analytics_sample.ga_sessions.md](Spider2/spider2-lite/resource/documents/google_analytics_sample.ga_sessions.md)
- Measured (lane 0): 549,137 new users (newVisits = 1, 1 Aug 2016-30 Apr 2017), 48,532 of them with timeOnSite > 300 on
  the first visit, 1,691 of those with a purchase on a later visit = 0.30794%; the other lanes give 0.31, 0.30757 and
  0.31; at most 326 qualifying users bought only after the window (lane 0 q5) — [verdicts.json](<nl2sql-v2/research_notes/Spider2 Lite BigQuery full label audit/verdicts.json>), [packet bq374](results/bq17/audit/packets/bq374.md)
- Gold SQL implements exactly that definition (first visit with newVisits = 1 in the window, timeOnSite > 300, any later
  visit with transactions > 0, no end date) — [bq374.sql](Spider2/spider2-lite/evaluation_suite/gold/sql/bq374.sql)
- Pre-rewrite gold (Lite and Snow identical): 0.30848403950198222, which is exactly 1,694 / 549,137 (my arithmetic) — `git show 5fa8a517^:spider2-lite/evaluation_suite/gold/exec_result/bq374.csv`
- File a times 549,137 is 836.04 users and file b about 220 users (my arithmetic) — [bq374_a.csv](Spider2/spider2-lite/evaluation_suite/gold/exec_result/bq374_a.csv)
- Audit: gold_wrong (medium), strict [0,1,2,3]; second check "confirm" (all lanes within 0.002 of 0.308484) — [second_check.json](<nl2sql-v2/research_notes/Spider2 Lite BigQuery full label audit/second_check.json>)
- Spider2-E does not list sf_bq374 — [Spider2-E README](https://raw.githubusercontent.com/EmergenceAI/Spider2-E/main/README.md)

### Inferences
- 836.04 is not a whole number, so file a's denominator is not the 549,137 new users either: file a was computed on a
  different population. Even restricting purchases to the window keeps at least 0.249%, so neither file follows from any
  reading found.

### Gaps
- How files a and b were computed is unknown; a reading nobody tried cannot be ruled out, though it would have to halve
  or quarter the documented rate.

## ga014 (ga4): sessions per traffic channel in December 2020 "using the information from the 'event_params'"

### Takeaway
Strong case that the files are wrong: they count sessions by the user-level `traffic_source` record, which Google
documents as "the traffic source that first acquired the user", not by the event parameters the question names; but no
lane is right under the event-parameter reading either, so no label changes.

### Cited Findings
- Question: "Can you provide the total number of sessions for each traffic channel in December 2020, using the
  information from the 'event_params'". Attached document: ga4_dimensions_and_metrics.md (channel rules) — [spider2-lite.jsonl](Spider2/spider2-lite/spider2-lite.jsonl)
- Wording history: Dec 2024 "Please tell me the number of sessions for each website traffic channel in December 2020.";
  "using the information from the 'event_params'" was added on 2025-01-22; the Data Update Log lists ga014 on
  2025-01-21 (question update) and again on 2025-01-28 — [git history](Spider2/spider2-lite/spider2-lite.jsonl), [Data Update Log](https://docs.google.com/document/d/1a69mxO7m1nMndXp8H_-aggvYDbcbiS3rV9GPXEw-DeM)
- Files (5 channels each): a Organic Search 45,298, Direct 30,516, Unassigned 27,035, Referral 23,092, Paid Search
  5,895; b and c differ from a by 2-17 per channel; condition_cols [] — [ga014_a.csv](Spider2/spider2-lite/evaluation_suite/gold/exec_result/ga014_a.csv), [ga014_b.csv](Spider2/spider2-lite/evaluation_suite/gold/exec_result/ga014_b.csv), [ga014_c.csv](Spider2/spider2-lite/evaluation_suite/gold/exec_result/ga014_c.csv)
- Pre-rewrite gold (Lite and Snow identical), column `channel_grouping_session`: Organic Search 58,925, Unassigned
  46,977, Direct 15,520, Referral 8,337, Paid Search 3,200, Organic Video 87, Affiliates 225, Organic Social 31, Email 66
  (133,368 sessions) — `git show 5fa8a517^:spider2-lite/evaluation_suite/gold/exec_result/ga014.csv`
- Google's GA4 export schema: "The traffic_source RECORD contains information about the traffic source that first
  acquired the user."; traffic_source.source "Name of the network that first acquired the user."; traffic_source.medium
  "Name of the medium (paid search, organic search, email, etc.) that first acquired the user."; "The traffic_source
  values do not change if the user interacts with subsequent campaigns after installation."; event_params "can store
  campaign-level and contextual event parameters" — [BigQuery Export schema (GA4)](https://support.google.com/analytics/answer/7029846?hl=en)
- The same page's example of a `page_view` row lists event_params `page_location`, `page_title` "Home", `medium`
  "referral", `source` "google", `page_referrer` — [BigQuery Export schema (GA4)](https://support.google.com/analytics/answer/7029846?hl=en)
- Newer session/event records on that page: "The session_traffic_source_last_click RECORD contains the last-click
  attributed session traffic source data"; collected_traffic_source "contains the traffic source data that was present
  within the events that were collected." — [BigQuery Export schema (GA4)](https://support.google.com/analytics/answer/7029846?hl=en)
- The sample table's schema (as the agent saw it) has `traffic_source STRUCT<medium STRING, name STRING, source STRING>`
  and neither `collected_traffic_source` nor `session_traffic_source_last_click` — [trace k1 ga014, describe_table step](results/bq17/bigquery_passk_nov2026_17/lane_k1/traces/ga014.json)
- Google separates scopes: "First user" dimensions "always include the prefix "First user,""; session dimensions "always
  include the prefix "Session,""; "For user-scoped and session-scoped dimensions, Analytics uses the paid and organic
  channels last click attribution model." — [Scopes of traffic-source dimensions](https://support.google.com/analytics/answer/11080067?hl=en)
- The Default channel group page lists "Session default channel group" with session scope and "First user default
  channel group" with user scope; rules include Affiliates "Medium = affiliate" and Email "Source =
  email|e-mail|e_mail|e mail" OR "Medium = email|e-mail|e_mail|e mail" — [Default channel group](https://support.google.com/analytics/answer/9756891?hl=en)
- GA4 definitions: Session source / medium "The source and medium that referred the user's session."; First user source
  "The source by which the user was first acquired." — [Analytics dimensions and metrics](https://support.google.com/analytics/answer/9143382?hl=en)
- Measured: counting December 2020 `session_start` events grouped by traffic_source.source/medium with the attached
  channel rules gives exactly file a (45,298 / 30,516 / 27,035 / 23,092 / 5,895) in two lanes of the sibling question
  ga010 (k2 q5, k3 q5) — [trace k2 ga010](results/bq17/bigquery_passk_nov2026_17/lane_k2/traces/ga010.json), [trace k3 ga010](results/bq17/bigquery_passk_nov2026_17/lane_k3/traces/ga010.json)
- Measured: user-level traffic_source media on 2020-12-01 are only organic, (none), <Other>, referral, (data deleted)
  and cpc (k3 q29, k1 q37); event_params in December include medium `affiliate` (634 events) and `email` (172), source
  `Partners` (636) and `Newsletter_December_2020` (138) (k4 q2) — [trace k3 ga014](results/bq17/bigquery_passk_nov2026_17/lane_k3/traces/ga014.json), [trace k4 ga014](results/bq17/bigquery_passk_nov2026_17/lane_k4/traces/ga014.json)
- Audit: gold_wrong (high); strict = lenient = official = [] (lane 0 counts a session in every channel its events touch,
  lanes 1 and 3 take MAX(source) and MAX(medium) separately, lane 2 drops 32,623 session IDs) — [verdicts.json](<nl2sql-v2/research_notes/Spider2 Lite BigQuery full label audit/verdicts.json>)
- Outside view: Spider2-E removed sf_ga014: "Live GA4 session counts drift slightly between captures" — [Spider2-E README](https://raw.githubusercontent.com/EmergenceAI/Spider2-E/main/README.md)

### Inferences
- Any event-parameter answer must contain Affiliates and Email rows (as the pre-rewrite gold did), so none of the
  five-channel files can be it; the current files are the "first user" channel answer for sessions.
- The 2-17 session differences among the three files fit different session-counting choices over the same user-level
  field better than "drift" in a fixed 2020-2021 sample.

### Gaps
- The exact event-parameter answer depends on how a session's source is chosen (first event, any event, last
  non-direct click as GA4's interface does), and the pre-rewrite file matches no lane; so the right numbers are not
  pinned down, only that the current files are the wrong kind.

## ga005 (firebase): weekly Week-2 retention, "with weeks starting on Monday"

### Takeaway
Moderate case: file b is reproduced exactly by a query whose week label turns Sunday-to-Saturday weeks into "Monday"
labels, against the question's explicit "weeks starting on Monday", and file a cannot be reproduced; but no lane is
right under any reading, so no label changes.

### Cited Findings
- Question: "Group users by the week of their first session_start event (with weeks starting on Monday), and identify new
  users as those where the event_date matches the date of their user_first_touch_timestamp. Calculate the Week 2
  retention rate for each weekly cohort, defined as the percentage of users who had a session_start event exactly 2 weeks
  after their first week." Cohorts 9 Jul-17 Sep 2018. Attached document: retention_rate.md — [spider2-lite.jsonl](Spider2/spider2-lite/spider2-lite.jsonl)
- Wording history: Dec 2024 "...Group users by their first week of app use and calculate the retention rates for each
  cohort over the next two weeks..."; Jan 2025 and Apr 2025 rewrites; current wording since 2025-04-01 (Data Update Log
  lists ga005 on 2025-03-31) — [git history](Spider2/spider2-lite/spider2-lite.jsonl), [Data Update Log](https://docs.google.com/document/d/1a69mxO7m1nMndXp8H_-aggvYDbcbiS3rV9GPXEw-DeM)
- Files: a 5.75, 7.78, 6.91, 5.98, 3.67, 3.68, 4.73, 1.46, 3.45, 1.36, 1.73; b 6.622517, 6.707317, 5.670103, 4.526749,
  3.864734, 2.312139, 4.419890, 1.081081, 3.501946, 2.127660, 1.162791; condition_cols [1] (rate column only, never the
  cohort dates) — [ga005_a.csv](Spider2/spider2-lite/evaluation_suite/gold/exec_result/ga005_a.csv), [ga005_b.csv](Spider2/spider2-lite/evaluation_suite/gold/exec_result/ga005_b.csv)
- No gold SQL. Pre-rewrite gold (Lite and Snow identical; written 2024-12-12 for the older wording): 0.2069, 0.1976,
  0.2181, ... (36/174, 33/167, 41/188, ...) — `git show 5fa8a517^:spider2-lite/evaluation_suite/gold/exec_result/ga005.csv`
- Measured: lane 0's q14 reproduces file b to six decimals in all 11 cohorts (10/151, 11/164, 11/194, 11/243, 8/207,
  4/173, 8/181, 2/185, 9/257, 5/235, 2/172). It labels weeks with `DATE_SUB(d, INTERVAL EXTRACT(DAYOFWEEK FROM d) - 2
  DAY)` and counts a user retained only for a session_start on the single day cohort-Monday + 14 — [trace k1 ga005, step 17](results/bq17/bigquery_passk_nov2026_17/lane_k1/traces/ga005.json)
- BigQuery: DAYOFWEEK "Returns values in the range [1,7] with Sunday as the first day of the week."; for DATE_TRUNC
  "Weeks begin on Sundays. WEEK is equivalent to WEEK(SUNDAY)."; "The ISO week begins on Monday." — [BigQuery date functions](https://docs.cloud.google.com/bigquery/docs/reference/standard-sql/date_functions)
- Google Analytics' own weekly cohorts run "from Sunday to Saturday included, not on a rolling 7 days." — [[GA4] Cohort exploration](https://support.google.com/analytics/answer/9670133?hl=en)
- File a's values equal whole numbers of users over the pre-rewrite cohort sizes within rounding: 10/174 = 5.75,
  13/167 = 7.78, 13/188 = 6.91, 15/251 = 5.98, 8/218 = 3.67, 6/163 = 3.68, 8/169 = 4.73, 3/205 = 1.46, 6/174 = 3.45,
  3/221 = 1.36, 3/173 = 1.73 (my arithmetic) — [ga005_a.csv](Spider2/spider2-lite/evaluation_suite/gold/exec_result/ga005_a.csv)
- The whole-calendar-week reading (any session_start in the week two weeks after the cohort week) gives about 17%
  (lane 2's q10: 27/156, 25/149, 28/161), which neither file holds — [verdicts.json](<nl2sql-v2/research_notes/Spider2 Lite BigQuery full label audit/verdicts.json>)
- Audit: gold_wrong (medium), no label change; no second check — [verdicts.json](<nl2sql-v2/research_notes/Spider2 Lite BigQuery full label audit/verdicts.json>)
- GA4 schema: event_date is "in the registered timezone of your app"; user_first_touch_timestamp is "The time (in
  microseconds) at which the user first opened the app or visited the site." — [BigQuery Export schema (GA4)](https://support.google.com/analytics/answer/7029846?hl=en)

### Inferences
- Under BigQuery's definition, the label expression sends a Sunday (DAYOFWEEK 1) to the next day, so the week labelled
  Monday M covers Sunday M-1 to Saturday M+5: file b uses Sunday-to-Saturday weeks (the Google Analytics interface
  convention), not the Monday weeks the question requires.
- File a looks like a new single-day-sized numerator placed over the old cohort definition; with two-decimal values the
  fit is suggestive (11 of 11 whole numbers), not proof.
- "Exactly 2 weeks after their first week" has at least three readings (whole calendar week, single day, each user's own
  day 14), and the attached document's N-day week 2 (days 8-14) is a fourth; the new-user rule also compares a date in
  the property's time zone with a timestamp whose date depends on the zone chosen.

### Gaps
- File a cannot be reproduced from the traces; nothing shows how it was made.

## ga022 (firebase): weeks 1-3 retention for first opens in the week from 1 Sep 2018, "timezone in Shanghai"

### Takeaway
Strong case for the narrow claim, with no label consequence: files b and d (28.18/10.00/6.97) are 93/33/23 of a
330-user cohort, the cohort obtained by reading only tables from 20180901, which misses first opens on 1 September in
Shanghai that the export stores in the 20180831 table; file a (103/37/26 of 358), which lanes 0 and 2 match, fits the
question and the attached N-day definition.

### Cited Findings
- Question: "new customers who first used our app (first_open event) within the first week starting from September 1st,
  2018 (timezone in Shanghai)"; "The retention rates should cover the following weeks 1, 2, and 3 period after the
  initial use". Wording since 2025-02-10 — [spider2-lite.jsonl](Spider2/spider2-lite/spider2-lite.jsonl), [git history](Spider2/spider2-lite/spider2-lite.jsonl)
- Files: a `358,0.2877,0.1034,0.0726`; b `Retention Rate,28.18,10.00,6.97`; c `28.77,10.34,7.26`; d `28.18,10.00,6.97`;
  per-file condition_cols [[1,2,3],[0,1,2],[0,1,2],[0,1,2]] — [ga022_a.csv](Spider2/spider2-lite/evaluation_suite/gold/exec_result/ga022_a.csv) to [ga022_d.csv](Spider2/spider2-lite/evaluation_suite/gold/exec_result/ga022_d.csv), [eval config](Spider2/spider2-lite/evaluation_suite/gold/spider2lite_eval.jsonl)
- Arithmetic: b and d = 93/330, 33/330, 23/330; a and c = 103/358, 37/358, 26/358; the pre-rewrite gold 0.22121,
  0.08182, 0.06061 = 73/330, 27/330, 20/330 (my arithmetic) — [ga022 files](Spider2/spider2-lite/evaluation_suite/gold/exec_result/), `git show 5fa8a517^:spider2-lite/evaluation_suite/gold/exec_result/ga022_a.csv`
- Gold SQL: `UNIX_MICROS(TIMESTAMP("2018-09-01 00:00:00", "+8:00")) AS start_day`, `_table_suffix BETWEEN '20180901'
  AND '20180930'`, week 0 = first_open with event_timestamp in [start_day, start_day + 1 week] — [ga022.sql](Spider2/spider2-lite/evaluation_suite/gold/sql/ga022.sql)
- The gold SQL has the structure of a public gist, cohort10.sql (created 2019-05-16, GitHub user ToddKerpelman; not an
  official Google document), which uses `UNIX_MICROS(TIMESTAMP("2018-08-01 00:00:00", "-7:00")) AS start_day,` but reads
  `WHERE _table_suffix BETWEEN '20180731' AND '20180829'`, i.e. from one table before its start date — [gist cohort10.sql](https://gist.github.com/ToddKerpelman/7a29aecd6cafeefd49070f5d05716d2e), [raw](https://gist.githubusercontent.com/ToddKerpelman/7a29aecd6cafeefd49070f5d05716d2e/raw)
- GA4 schema: event_timestamp "The time (in microseconds, UTC) when the event was received by Google Analytics." (the
  benchmark's copy says "...logged on the client."); event_date "The date when the event was logged (YYYYMMDD format in
  the registered timezone of your app)." — [BigQuery Export schema (GA4)](https://support.google.com/analytics/answer/7029846?hl=en), [ga4_obfuscated_sample_ecommerce.events.md](Spider2/spider2-lite/resource/documents/ga4_obfuscated_sample_ecommerce.events.md)
- GA4 BigQuery Export: "Updates to the tables that are created as part of BigQuery Export are governed by the time zone
  of the Analytics property" … "from which data is being exported."; intraday tables cover "from 12:00:00 am until
  11:59:59 pm in the property's time zone." — [BigQuery Export](https://support.google.com/analytics/answer/9358801?hl=en)
- The Flood-It dataset page does not state the property's time zone — [GA4 gaming demo dataset](https://developers.google.com/analytics/bigquery/app-gaming-demo-dataset)
- Measured: table events_20180901 holds first_open rows with event_date 20180901 at 2018-09-02 02:33:00 UTC and
  2018-09-01 10:13:44 UTC; for these rows event_timestamp equals user_first_touch_timestamp (e.g. 1535855580096000)
  (k2 q1, q3) — [trace k2 ga022](results/bq17/bigquery_passk_nov2026_17/lane_k2/traces/ga022.json)
- Measured: lane 0 takes each user's first first_open over tables 20180612-20181003, keeps 1 Sep 00:00-7 Sep 23:59:59
  Shanghai time (358 users) and counts returns on Shanghai days 1-7, 8-14, 15-21: 103, 37, 26 = 0.2877/0.1034/0.0726
  (k1 q3-q7); lane 1, reading from 20180831 by user_first_touch_timestamp, gets 357 (k2 q20); lane 3, reading from
  20180901, gets 330 — [trace k1 ga022](results/bq17/bigquery_passk_nov2026_17/lane_k1/traces/ga022.json), [trace k2 ga022](results/bq17/bigquery_passk_nov2026_17/lane_k2/traces/ga022.json), [verdicts.json](<nl2sql-v2/research_notes/Spider2 Lite BigQuery full label audit/verdicts.json>)
- Attached document: N-day retention counts a user "retained for week 1 (1–7 days) and week 3 (15–21 days) but not week 2
  (8–14 days)" relative to that user's day 0 — [retention_rate.md](Spider2/spider2-lite/resource/documents/retention_rate.md)
- first_open fires "the first time a user launches an app after installing or re-installing it" — [Automatically collected events](https://support.google.com/analytics/answer/9234069?hl=en)
- Audit: gold_wrong for files b and d (medium); official lanes [0,2] stand — [verdicts.json](<nl2sql-v2/research_notes/Spider2 Lite BigQuery full label audit/verdicts.json>)

### Inferences
- Table 20180901 contains an event at 02:33 UTC on 2 Sep, so the property's day ends at least 2.5 hours after UTC
  midnight; 1 Sep 00:00 Shanghai (31 Aug 16:00 UTC) therefore falls on the property's 31 Aug, and every first open from
  1 Sep 00:00 until at least 10:33 Shanghai time sits in table 20180831. The audit's phrase "before 08:00 Shanghai time"
  understates that window; its count of 28 missing users (358 - 330) is measured, not derived from the window.
- The gold SQL dropped the gist's one-table margin, and files b and d share its 330 cohort, so they inherit the defect.
  File a's day-based windows match the attached N-day definition.

### Gaps
- The numerators of files b and d (93/33/23) cannot be reproduced. The property's exact time zone is undocumented (the
  gist's -7:00 suggests US Pacific, an inference).

## ga030 (firebase): cohort with the highest fourth-week retention, "starting from July 2, 2018"

### Takeaway
Weak case: the claim that file a (2018-07-02) is wrong rests on an estimate; the second auditor refuted it, Google's own
cohort tool recognises cohorts defined by "the first event for the user within the exploration date range" (lane 3's
reading), and four gold versions name four different weeks, so the official label should stand.

### Cited Findings
- Question: "Can you group users by the week of their first session start, starting from July 2, 2018? ... calculate the
  retention rate in the fourth week (i.e., the percentage of users from the original group who returned in the fourth
  week after their first session) ... name the group by the Monday date of the cohort's first session week."
  Attached document: retention_rate.md — [spider2-lite.jsonl](Spider2/spider2-lite/spider2-lite.jsonl)
- Wording history: Dec 2024 "group users by the week they first used the app starting from July 2, 2018 and show which
  group has the most active users remained in the next four weeks"; current wording since Jan 2025 — [git history](Spider2/spider2-lite/spider2-lite.jsonl)
- Files: a `2018-07-02`, b `2018-08-20`, c `2018-07-23`; condition_cols [] — [ga030_a.csv](Spider2/spider2-lite/evaluation_suite/gold/exec_result/ga030_a.csv), [ga030_b.csv](Spider2/spider2-lite/evaluation_suite/gold/exec_result/ga030_b.csv), [ga030_c.csv](Spider2/spider2-lite/evaluation_suite/gold/exec_result/ga030_c.csv)
- No gold SQL. Pre-rewrite gold (Lite and Snow identical; from 2024-12-12, kept after the Jan 2025 rewording):
  `2018-07-09` — `git show 5fa8a517^:spider2-lite/evaluation_suite/gold/exec_result/ga030.csv`
- The dataset covers "114 days" — [GA4 gaming demo dataset](https://developers.google.com/analytics/bigquery/app-gaming-demo-dataset); tables run 20180612-20181003 — [Snow Firebase listing](Spider2/spider2-snow/resource/databases/FIREBASE/ANALYTICS_153293282/)
- Measured: lane 3's final query looks for first session_start only in tables 20180702-20180930 (`HAVING
  MIN(event_date) >= '20180702'`), giving cohorts of 1,266 (07-02) against 764, 633, 615, 704, 584, 511, 484, 496 for
  07-09 to 08-27 (k4 q22); 502 of 1,266 (39.65%) return in 23-29 Jul — [trace k4 ga030](results/bq17/bigquery_passk_nov2026_17/lane_k4/traces/ga030.json), [verdicts.json](<nl2sql-v2/research_notes/Spider2 Lite BigQuery full label audit/verdicts.json>)
- Measured: lane 3's final query uses 23-29 Jul for 07-02, 30 Jul-5 Aug for 07-09 and 6-12 Aug for 07-16 (21 days after
  the cohort Monday) but 30 Jul-5 Aug for 07-23 (7 days after) and 7-day offsets for later cohorts; it labels weeks with
  the same DAYOFWEEK - 2 expression as ga005 — [trace k4 ga030, final SQL](results/bq17/bigquery_passk_nov2026_17/lane_k4/traces/ga030.json)
- First auditor: for the 2 Jul week, ga028's accepted gold has 622 users whose first session start is in 2-8 Jul, 100
  (16.1%) and 94 (15.1%) of them active in the weeks of 23 Jul and 30 Jul, below lane 3's own 07-09 rate (163/764 =
  21.3%); verdict gold_wrong (medium), strict [] — [verdicts.json](<nl2sql-v2/research_notes/Spider2 Lite BigQuery full label audit/verdicts.json>)
- Second auditor: "refute"; lane 3's 07-09 cohort holds an estimated ~140 users seen before 2 Jul, removing them gives
  roughly 14-17%, and 07-16 is 16.1% before correction, "so 07-02 may well be the highest under the literal reading too";
  strict [3] — [second_check.json](<nl2sql-v2/research_notes/Spider2 Lite BigQuery full label audit/second_check.json>)
- Google's cohort tool offers cohort inclusion by "First touch (acquisition date)" or by "Any event": "the first event for
  the user within the exploration date range."; weekly cohorts run "from Sunday to Saturday included" — [[GA4] Cohort exploration](https://support.google.com/analytics/answer/9670133?hl=en)
- Attached document's N-day convention puts week 4 at days 22-28 after the user's day 0 ("but not week 4 (22–28
  days)") — [retention_rate.md](Spider2/spider2-lite/resource/documents/retention_rate.md)

### Inferences
- "Starting from July 2, 2018" fits two readings: first-ever session, with cohorts from 2 Jul on; or first session
  within a window that starts 2 Jul. The second is what Google's "Any event ... within the exploration date range"
  inclusion does, so lane 3's left-censored cohort is a recognised convention rather than a clear error.
- "Fourth week" is also ambiguous (days 21-27 from the cohort Monday, days 22-28 per user, or the week starting day 28),
  and lane 3's mixed offsets mean its match to file a may be partly accidental.

### Gaps
- No file or trace gives first-session-only fourth-week rates for every cohort, so neither auditor's comparison can be
  completed; files b and c cannot be checked.

## ga031 (ga4): session conversion rate Home to Checkout Confirmation on 2 Jan 2021

### Takeaway
Weak case: the files' 1.221640 and 1.200686 equal 14/1,146 and 14/1,166 but also exactly 7/573 and 7/583, which is what
Google's own definition of "landing page" (the first page view in a session) would produce; nothing counts Home-landing
sessions, so the strict change was rightly refuted.

### Cited Findings
- Question: "the user session conversion rate on January 2nd, 2021, using only 'page_view' events ... the percentage of
  user visits that reached both the Home and Checkout Confirmation pages in one session, relative to those that landed on
  the Home page." No attached document; "using only 'page_view' events" was added 2025-02-10 — [spider2-lite.jsonl](Spider2/spider2-lite/spider2-lite.jsonl), [git history](Spider2/spider2-lite/spider2-lite.jsonl)
- Files: a 1.221640, b 1.200686 (CONVERSION_RATE_PERCENT); condition_cols [] — [ga031_a.csv](Spider2/spider2-lite/evaluation_suite/gold/exec_result/ga031_a.csv), [ga031_b.csv](Spider2/spider2-lite/evaluation_suite/gold/exec_result/ga031_b.csv)
- No gold SQL. Pre-rewrite gold (Lite and Snow identical, from 2024-12-12): 2.214242968 = 37/1,671 (my arithmetic) — `git show 5fa8a517^:spider2-lite/evaluation_suite/gold/exec_result/ga031.csv`
- Arithmetic: 1.221640 = 7/573 = 14/1,146 and 1.200686 = 7/583 = 14/1,166; these (and their multiples) are the only
  fits with denominators up to 3,000 (my arithmetic) — [ga031 files](Spider2/spider2-lite/evaluation_suite/gold/exec_result/)
- Measured (lane 3 q9): on 2021-01-02, 2,606 sessions with page views, 805 with a 'Home' view, 14 with 'Checkout
  Confirmation', all 14 also with Home; lanes 0-2 return 14/805 = 1.7391 — [packet ga031](results/bq17/audit/packets/ga031.md)
- GA4 definitions: Landing page "The page path associated with the first page view in a session."; Entrances "The
  number of times that the first event recorded in a session occurred on a page or screen." — [Analytics dimensions and metrics](https://support.google.com/analytics/answer/9143382?hl=en)
- The ecommerce sample is obfuscated and "Due to obfuscation, internal consistency of the dataset might be somewhat
  limited."; it "can not be compared to the Google Analytics Demo Account" — [GA4 web ecommerce demo dataset](https://developers.google.com/analytics/bigquery/web-ecommerce-demo-dataset)
- First auditor: gold_wrong (medium), strict [0,1,2], arguing the denominators exceed the 805 visits that viewed Home;
  second auditor: "refute", strict [] (lenient [0,1,2]), because the 7/573 and 7/583 fits match the landing-page reading — [verdicts.json](<nl2sql-v2/research_notes/Spider2 Lite BigQuery full label audit/verdicts.json>), [second_check.json](<nl2sql-v2/research_notes/Spider2 Lite BigQuery full label audit/second_check.json>)

### Inferences
- "Landed on the Home page" maps directly onto Google's "Landing page" dimension, so the landing-page reading is at
  least fair; under it, 7 of the 14 converting sessions beginning on Home and 573-583 Home-landing sessions out of 805
  Home-viewing sessions are plausible. Under the "any Home view" reading, the lanes' 14/805 is right, which is why they
  count in the lenient view.

### Gaps
- No trace counts Home-landing sessions or Home page views on 2 Jan. No official page defines which pages of the
  Merchandise Store sample are "Home" (page_title 'Home' versus the root page_location).

## Secondary questions: ga004, ga020, bq008, ga019, ga009

### Takeaway
No official definition overturns the audit's secondary verdicts: Google's definitions support the scoring-defect calls
for ga004 and ga020 only indirectly (the questions ask for one value), give both install anchors in ga019 a documented
basis, cover only part of bq008's timing question, and in ga009 support the gold's denominator (all active users), so
the lanes there stay wrong.

### Cited Findings
- ga004 (scoring defect, confirmed): the question asks "the average difference in pageviews between users who bought
  something and those who didn’t in December 2020"; file a (49.093165, 3.718595, 45.37457) and file b (49.09, 3.73,
  45.37) must match in all columns (condition_cols []); the pre-rewrite gold was the single value 45.37456968 — [ga004_a.csv](Spider2/spider2-lite/evaluation_suite/gold/exec_result/ga004_a.csv), [ga004_b.csv](Spider2/spider2-lite/evaluation_suite/gold/exec_result/ga004_b.csv), `git show 5fa8a517^:...ga004.csv`
- ga004 definitions: Views "The number of mobile app screens or web pages your users saw."; Total purchasers "The number
  of unique users who made at least one purchase." — neither fixes whether users without page views belong in the
  population (the second auditor found file b uses users with at least one page view) — [Analytics dimensions and metrics](https://support.google.com/analytics/answer/9143382?hl=en), [second_check.json](<nl2sql-v2/research_notes/Spider2 Lite BigQuery full label audit/second_check.json>)
- ga020 (scoring defect, confirmed): the question asks "Which quickplay event type"; files name level_complete_quickplay
  (a), level_retry_quickplay (b, with cohort 6, retained 0), level_reset_quickplay with 12.9730 (c); pre-rewrite gold
  level_reset_quickplay — [ga020 files](Spider2/spider2-lite/evaluation_suite/gold/exec_result/), `git show 5fa8a517^:...ga020.csv`
- ga020 context: Spider2-E removed the sibling sf_ga021 because the "Cohort event-type now resolves to
  `level_complete_quickplay` instead of `level_start_quickplay`" — [Spider2-E README](https://raw.githubusercontent.com/EmergenceAI/Spider2-E/main/README.md)
- bq008 (two readings): hits.time is "The number of milliseconds after the visitStartTime when this hit was registered.
  The first hit has a hits.time of 0"; hits.type is one of "PAGE", "TRANSACTION", ... — [google_analytics_sample.ga_sessions.md](Spider2/spider2-lite/resource/documents/google_analytics_sample.ga_sessions.md); Google's UA session-duration article measures a session without engagement hits as "The time of the first hit on the last page - the first hit on the first page" — [Session Duration, Avg](https://support.google.com/analytics/answer/1006253?hl=en)
- bq008 files: a `.../men++s+outerwear,2848.473000` (= the pre-rewrite gold 2848.4730000495911), b `...,1785.274000` — [bq008 files](Spider2/spider2-lite/evaluation_suite/gold/exec_result/)
- ga019 (two readings): first_open fires "the first time a user launches an app after installing or re-installing it";
  app_remove fires "when an application package is removed (uninstalled) from an Android device" — [Automatically collected events](https://support.google.com/analytics/answer/9234069?hl=en); user_first_touch_timestamp is "The time (in microseconds) at which the user first opened the app or visited the site." — [BigQuery Export schema (GA4)](https://support.google.com/analytics/answer/7029846?hl=en)
- ga019 files: a's header computes from USER_FIRST_TOUCH_TIMESTAMP with a 604800000000-microsecond (7 x 24 h) limit,
  b's from an INSTALL_TIMESTAMP with `7 * 24 * 60 * 60 * 1000000`, c 75.2109 (2,318/3,082), d 71.21; pre-rewrite a
  70.45712127 and b 70.5705 — [ga019 files](Spider2/spider2-lite/evaluation_suite/gold/exec_result/), `git show 5fa8a517^:...ga019_a.csv`
- ga009 (unclear): GA4 defines "Engaged sessions per active user" as "The average number of engaged sessions per active
  user." and Active users as "The number of distinct users who visited your website or application." — [Analytics dimensions and metrics](https://support.google.com/analytics/answer/9143382?hl=en)
- ga009 values: pre-rewrite 0.69250826822604616 = 72,239/104,315 (all December users); file a 1.1276709965009826 =
  117,633/104,315; lanes 1.2088 = 72,239/59,762 (users with an engaged session only) — [verdicts.json](<nl2sql-v2/research_notes/Spider2 Lite BigQuery full label audit/verdicts.json>), [ga009 files](Spider2/spider2-lite/evaluation_suite/gold/exec_result/)

### Inferences
- ga004 and ga020: a "which"/"what is the difference" question asks for one value, so requiring extra columns is a
  scoring-setup problem; no Google definition is needed to see it.
- ga019: both "first first_open event" and user_first_touch_timestamp are documented install anchors that differ for
  re-installs; "within seven days" (7 x 24 h or calendar days) is not defined anywhere official, so the two-readings
  verdict stands. app_remove is Android-only, so iOS users can never count as uninstalling.
- bq008: lane 3's 1,785,274 treats milliseconds as seconds and is wrong under any reading; whether a repeat /home
  pageview counts as the "next page" is not settled by any page I could open.
- ga009: the official denominator is all active users, as in every gold version, so the lanes are wrong whatever file
  a's 117,633 counts.

### Gaps
- The UA "time on page" article the audit quotes for bq008 could not be located or opened. Nothing official explains
  ga009 file a's 117,633 engaged sessions (the audit's idea that integer-typed session_engaged values were counted is
  unverified).

## KQ1. Does the official GA360 export schema confirm the field semantics the audit relies on?

### Takeaway
Yes, through the benchmark's attached copy of Google's UA schema text and Google's still-live UA pages; Google's own
schema URL (answer/3437719) now serves the GA4 schema, so the original page could not be opened on 2026-11-19.

### Cited Findings
- support.google.com/analytics/answer/3437719 (with hl=en, hl=en&authuser=0 and hl=sv) returned the GA4 page titled
  "BigQuery Export schema" ("[GA4] BigQuery Export-schema" in Swedish) with no totals or hits fields, although search
  results still list the URL as "[UA] BigQuery Export schema [Legacy]" — [answer/3437719](https://support.google.com/analytics/answer/3437719?hl=en)
- Google's developer index of export schemas lists only "Event data" and "User data" — [BigQuery export schemas](https://developers.google.com/analytics/bigquery/schemas)
- Attached copy (google_analytics_sample.ga_sessions.md, begins "This article explains the format and schema of the data
  that is imported into BigQuery."): "Each row within a table corresponds to a session in Analytics 360."; totals "This
  section contains aggregate values across the session."; totals.totalTransactionRevenue "...multiplied by 10^6 (e.g.,
  2.40 would be given as 2400000)."; totals.transactions "Total number of ecommerce transactions within the session.";
  totals.newVisits "...If this is the first visit, this value is 1, otherwise it is null."; totals.timeOnSite "Total time
  of the session expressed in seconds."; visitNumber "...If this is the first session, then this is set to 1."; date "The
  date of the session in YYYYMMDD format." — [google_analytics_sample.ga_sessions.md](Spider2/spider2-lite/resource/documents/google_analytics_sample.ga_sessions.md)
- Same copy: trafficSource "This section contains information about the Traffic Source from which the session
  originated."; trafficSource.source "The source of the traffic source. Could be the name of the search engine, the
  referring hostname, or a value of the utm_source URL parameter."; channelGrouping "The Default Channel Group associated
  with an end user's session for this View."; device.deviceCategory "The type of device (Mobile, Tablet, Desktop)." — [google_analytics_sample.ga_sessions.md](Spider2/spider2-lite/resource/documents/google_analytics_sample.ga_sessions.md)
- Same copy: hits.product.productRevenue "The revenue of the product, expressed as the value passed to Analytics
  multiplied by 10^6 (e.g., 2.40 would be given as 2400000)."; hits.transaction.transactionRevenue "Total transaction
  revenue, expressed as the value passed to Analytics multiplied by 10^6."; hits.page.pagePath "The URL path of the
  page."; hits.page.pageTitle "The page title."; hits.hitNumber "The sequenced hit number. For the first hit of each
  session, this is set to 1."; hits.isEntrance "If this hit was the first pageview or screenview hit of a session, this is
  set to true." — [google_analytics_sample.ga_sessions.md](Spider2/spider2-lite/resource/documents/google_analytics_sample.ga_sessions.md)
- Google's live UA cookbook: "SUM(totals.transactionRevenue)/1000000 AS revenue", "totals.transactions >=1",
  "trafficSource.source AS source," and "hits.page.pagePath AS pagePath" — [[UA] BigQuery cookbook [Legacy]](https://support.google.com/analytics/answer/4419694?hl=en)
- Google's live UA sample page: obfuscated GA360 data from the Google Merchandise Store, "for the period of 1-Aug-2016 to
  1-Aug-2017"; some fields "removed such as clientId, adWordsClickInfo and geoNetwork"; "“Not available in demo dataset”
  will be the returned for STRING values" — [[UA] Google Analytics sample dataset for BigQuery [Legacy]](https://support.google.com/analytics/answer/7586738?hl=en)

### Inferences
- Every GA360 semantic the audit uses (10^6 scaling of revenue fields, session-level totals and traffic source, newVisits
  marking the first visit, timeOnSite in seconds, hit timing in milliseconds) is stated in the attached copy, and the
  scaling convention is also in Google's live cookbook. The audit's GA360 cases do not depend on any disputed semantics.

### Gaps
- The live Google wording of the UA schema could not be compared with the attached copy (redirected URL; web.archive.org
  was not reachable with the fetch tool), and the copy's capture date is unknown (it was committed 2024-11-08).

## KQ2. Does the GA4 schema confirm traffic_source is user-level first acquisition while event_params source/medium describe the session or event (ga014)?

### Takeaway
Yes for traffic_source, in plain words; the event_params side is supported less directly (Google's schema example puts
source and medium on a page_view event, and Google's scope rules separate "First user" from "Session" sources), and the
sample predates the structured session and event source records.

### Cited Findings
- "The traffic_source RECORD contains information about the traffic source that first acquired the user."; "The
  traffic_source values do not change if the user interacts with subsequent campaigns after installation." — [BigQuery Export schema (GA4)](https://support.google.com/analytics/answer/7029846?hl=en)
- The schema's example `page_view` row carries event_params `medium` = referral and `source` = google — [BigQuery Export schema (GA4)](https://support.google.com/analytics/answer/7029846?hl=en)
- session_traffic_source_last_click "contains the last-click attributed session traffic source data";
  collected_traffic_source "contains the traffic source data that was present within the events that were collected." —
  [BigQuery Export schema (GA4)](https://support.google.com/analytics/answer/7029846?hl=en); neither exists in the 2020-2021 sample's schema — [trace k1 ga014](results/bq17/bigquery_passk_nov2026_17/lane_k1/traces/ga014.json)
- Scopes: "First user" vs "Session" prefixes and last-click attribution for both — [Scopes of traffic-source dimensions](https://support.google.com/analytics/answer/11080067?hl=en); "Session default channel group" (session scope) vs "First user default channel group" (user scope) — [Default channel group](https://support.google.com/analytics/answer/9756891?hl=en)

### Inferences
- In this sample the only session- or event-level source information is in event_params, which is why the question
  names them; the current files use the user-scoped record instead.

### Gaps
- No Google page states in words that the event_params keys `source` and `medium` are the session's source; that rests
  on the schema example and the later records' descriptions.

## KQ3. Do the sample-dataset docs and schema support the claims about cohorts, first_open timing, time zones, week boundaries (ga005, ga022, ga030) and Home page visits (ga031)?

### Takeaway
Partly: the docs support the time-zone mechanism behind ga022 and the Sunday-versus-Monday distinction behind ga005,
weaken ga030 (Google's cohort tool recognises cohorts by first event within the date range) and undermine ga031's strict
claim (Google defines "landing page" as the first page view in a session). The sample-dataset pages themselves say
little: no time zone, obfuscated values, limited internal consistency.

### Cited Findings
- Flood-It: "contains a sample of obfuscated BigQuery event export data for 114 days"; "Certain fields will contain
  placeholder values including `<Other>`, `NULL`, and `''`."; "Due to obfuscation, internal consistency of the dataset
  might be somewhat limited."; no time zone stated — [GA4 gaming demo dataset](https://developers.google.com/analytics/bigquery/app-gaming-demo-dataset)
- Ecommerce sample: "contains a sample of obfuscated BigQuery event export data for three months from 2020-11-01 to
  2021-01-31" — [GA4 web ecommerce demo dataset](https://developers.google.com/analytics/bigquery/web-ecommerce-demo-dataset)
- Time zones: event_timestamp in UTC, event_date in "the registered timezone of your app" — [BigQuery Export schema (GA4)](https://support.google.com/analytics/answer/7029846?hl=en); export tables "governed by the time zone of the Analytics property" — [BigQuery Export](https://support.google.com/analytics/answer/9358801?hl=en); BigQuery's DATE() defaults to UTC — [BigQuery date functions](https://docs.cloud.google.com/bigquery/docs/reference/standard-sql/date_functions)
- Weeks: DAYOFWEEK counts Sunday as 1; WEEK = WEEK(SUNDAY); ISO weeks begin Monday — [BigQuery date functions](https://docs.cloud.google.com/bigquery/docs/reference/standard-sql/date_functions); Google Analytics weekly cohorts run "from Sunday to Saturday included" — [[GA4] Cohort exploration](https://support.google.com/analytics/answer/9670133?hl=en)
- Cohort inclusion: "First touch (acquisition date)" or "Any event": "the first event for the user within the
  exploration date range." — [[GA4] Cohort exploration](https://support.google.com/analytics/answer/9670133?hl=en)
- first_open: "the first time a user launches an app after installing or re-installing it"; "This event is not triggered
  when a user downloads the app onto a device, but instead when he or she first uses it."; session_start: "when a user
  engages the app or website" — [Automatically collected events](https://support.google.com/analytics/answer/9234069?hl=en)
- Landing page: "The page path associated with the first page view in a session." — [Analytics dimensions and metrics](https://support.google.com/analytics/answer/9143382?hl=en)

### Inferences
- The documents decide the mechanisms (time-zone tables, Sunday weeks) but not the intended readings of loosely worded
  questions (ga030's "starting from", ga031's "landed on"); where the wording is loose, Google's own conventions make
  the gold's or a lane's reading fair, which is why ga030 and ga031 rate weak.

### Gaps
- The property time zones of both GA4 samples are undocumented; Google's sample pages publish no reference answers for
  retention or funnels.

## KQ4. What does each question's attached document define, and does the gold follow it?

### Takeaway
Only five of the eight primary questions have attached documents, and only bq009, ga014 and ga022 are decided by them:
the bq009 files contradict the GA360 schema copy, the ga014 files apply the channel rules to the wrong field, and ga022's
file a follows the N-day definition while b and d do not use its cohort; the retention document is a blog-style text,
not a Google document.

### Cited Findings
- bq009 and bq008: google_analytics_sample.ga_sessions.md, a copy of Google's UA schema (fields in KQ1); the bq009 gold
  SQL follows its 10^6 convention and the current files do not reproduce any value of the field — [google_analytics_sample.ga_sessions.md](Spider2/spider2-lite/resource/documents/google_analytics_sample.ga_sessions.md), [bq009.sql](Spider2/spider2-lite/evaluation_suite/gold/sql/bq009.sql)
- ga014 (and ga010): ga4_dimensions_and_metrics.md, channel descriptions and rules matching Google's Default channel
  group page (Direct, Affiliates, Email identical; its Referral rule "Medium exactly matches Referral" is older than the
  live "Medium is one of ("referral", "app", or "link")") — [ga4_dimensions_and_metrics.md](Spider2/spider2-lite/resource/documents/ga4_dimensions_and_metrics.md), [Default channel group](https://support.google.com/analytics/answer/9756891?hl=en)
- ga005, ga022, ga030 (also ga020, ga028): retention_rate.md, titled "How to Calculate User Retention in Big Query from
  Google Demo Game Analytics Data", written in the first person ("As a Product / Website Analyst, I was pretty psyched to
  discover..."), defining N-day retention (week 1 = days 1-7, week 2 = 8-14, week 3 = 15-21, week 4 = 22-28) and
  unbounded retention — [retention_rate.md](Spider2/spider2-lite/resource/documents/retention_rate.md)
- bq275, bq374, ga031, ga004, ga009, ga019: no attached document — [spider2-lite.jsonl](Spider2/spider2-lite/spider2-lite.jsonl)
- The Snow twins have the same questions and the same attached documents (all 13 checked) — [spider2-snow.jsonl](Spider2/spider2-snow/spider2-snow.jsonl)

### Inferences
- ga022's file a uses per-user days 1-7, 8-14 and 15-21, exactly the document's N-day weeks; the gold SQL (and so the
  pre-rewrite gold) used calendar weeks from 1 Sep instead. For ga005 the question defines its own week-2 rule, so the
  document does not decide; for ga030 it adds a third meaning of "fourth week".

### Gaps
- The retention document's original source is not named in the repository, so I could not check it against its
  original.

## KQ5. Has anyone outside our team discussed these specific questions?

### Takeaway
Very little: one Spider2 issue (bq275's wording, Feb 2025), one open, unreviewed community pull request whose fork
removes sf_bq009, sf_bq275 and sf_ga014 as "drift", and question-edit entries in Spider2's own update log; a published
annotation-error audit of Spider 2.0-Snow does not cover these questions, and web searches for the ids found nothing
else.

### Cited Findings
- GitHub issue search (repo xlang-ai/Spider2): "bq009 OR bq275 OR bq374 OR bq008" returned 2 items (PR #191, issue
  #62); "ga005 OR ga022 OR ga030 OR ga014 OR ga031" returned 2 (PR #191; issue #59, a file-count warning that mentions
  sf_ga014, not about gold); "ga004 OR ga020 OR ga019 OR ga009 OR firebase" returned 1 (PR #191) — [GitHub search API](https://api.github.com/search/issues?q=repo:xlang-ai/Spider2+bq009+OR+bq275+OR+bq374+OR+bq008&per_page=50), [second query](https://api.github.com/search/issues?q=repo:xlang-ai/Spider2+ga005+OR+ga022+OR+ga030+OR+ga014+OR+ga031&per_page=50), [third query](https://api.github.com/search/issues?q=repo:xlang-ai/Spider2+ga004+OR+ga020+OR+ga019+OR+ga009+OR+firebase&per_page=50)
- Issue #62 (opened 2025-02-25, closed 2025-02-27): bq275's "mobile" definition; maintainer: "We have updated the
  question." — [issue #62](https://github.com/xlang-ai/Spider2/issues/62)
- PR #191 "[Spider2-E] spider2-snow: gold corrections and evaluation patches" (opened 2026-05-05, open, "No reviews"):
  removes 23 instances, 20 of them for drift ("the underlying table has drifted"), including sf_bq009, sf_bq275, sf_ga014,
  sf_ga018 and sf_ga021 — [PR #191](https://github.com/xlang-ai/Spider2/pull/191)
- The fork's README gives the reasons quoted in the cases above and says drift covers "(rolling time windows, refreshed
  counts, regenerated identifiers, granularity shifts)"; executions were "performed in late April 2026" — [Spider2-E README](https://raw.githubusercontent.com/EmergenceAI/Spider2-E/main/README.md), [Spider2-E repository](https://github.com/EmergenceAI/Spider2-E)
- Spider2's Data Update Log entries: ga005 (2025-03-31); bq275 "update question" (2025-02-25); bq009, bq008, ga031,
  ga009, ga028, ga020, ga022, bq275 (2025-02-10); ga014, ga030 (2025-01-28); question updates for ga005, ga030, ga028,
  ga013, ga014, ga009 and answer edits for ga013, ga011, ga019, ga022 (2025-01-21); none for ga004, ga010, bq374 — [Data Update Log](https://docs.google.com/document/d/1a69mxO7m1nMndXp8H_-aggvYDbcbiS3rV9GPXEw-DeM)
- Jin et al., "Pervasive Annotation Errors Break Text-to-SQL Benchmarks and Leaderboards" (arXiv 2601.08778v3, 19 Jan
  2026): "Spider 2.0-Snow contains a total of 547 examples, with gold queries publicly available for 121 of them.
  Therefore, we evaluated the correctness of these 121 examples."; none of the ids here appear in the first 100,000
  characters of the paper — [arXiv 2601.08778v3](https://arxiv.org/html/2601.08778v3)
- A web search combining "Spider 2.0" with these ids returned only unrelated pages — (search result pages only; no
  source to cite)

### Inferences
- The fork and our audit agree that correct SQL does not reproduce the current bq009, bq275 and ga014 golds, but
  disagree on why; the static-sample documentation and our lanes reproducing 2024 values on BigQuery favour "wrong gold"
  over "drift", although a change in the Snowflake copies cannot be ruled out from here.
- None of the 13 questions has public Snow gold SQL, so the Jin et al. audit could not have covered them.

### Gaps
- The last 43,582 characters of the Jin et al. paper were not read. A gist by the Spider2 maintainer account that
  surfaced in search (gist.github.com/lfy79001/15e03956a2cced1cb96b87209b948bf4) returned HTTP 404. Spider2-E's
  per-instance evidence is not published in its README.
