# Official-document check: seven Spider 2.0-Lite BigQuery golds (Google, Firebase, NYC)

Checked 2026-11-20. Sources: official pages opened read-only in Chrome, plus local copies of the benchmark (Spider2 submodule at pinned commit `01a4c67c`) and our agent's evidence packets and traces. Every claim in our audit doc was treated as a hypothesis. Quotes are kept short, under 15 words each, and everything else is paraphrased.

**Bottom line.** For none of the seven questions does an official source state the fact that makes the gold wrong. Official documents explain *mechanisms* (units, field scope, time zones, week numbering). The fact that settles each case comes from either (a) the benchmark's own files contradicting each other or the question, or (b) our agent's BigQuery queries. No Google page says the GA360 or GA4 samples are "fixed". Google only gives their date ranges, and for GA4 exports in general it says daily tables can be reprocessed later.

Evidence classes, as in the brief: **Documented** = an official source states the deciding fact. **Visible** = the benchmark files contradict each other or the question. **Inferred** = rests on our agent's queries or on reasoning no source states. **Not supported** = docs don't back the claim, or back the gold.

## Summary table

| id | Evidence class (weakest link last) | Best official quote + URL | Weakest link | Errors in our doc |
|---|---|---|---|---|
| bq009 | Visible + Inferred; weakest: Inferred | Revenue is "multiplied by 10^6 (e.g., 2.40 would be given as 2400000)", from Google's UA export schema, archived copy https://web.archive.org/web/20241213165235/https://support.google.com/analytics/answer/3437719?hl=en. This gives only the units. | (direct)'s 2017 monthly totals come only from our agent's queries. No official or benchmark file gives them. | "Fixed past periods" is our word, not Google's. The cited GA360 schema URL now redirects to the GA4 page. The quoted date range comes from a sentence about running queries. |
| bq275 | Visible + Inferred; weakest: Inferred | deviceCategory is "The type of device (Mobile, Tablet, Desktop)." (same archived schema page). Neutral. | The 230-visitor answer today rests on our queries, and "whole sample, no time window" is our reading. | "Fragments of the 230" is wrong for file a: 16 of its 33 IDs are not in the 230. "Conflicts with Google's fixed sample" fails twice: Google never says fixed, and Spider2-E ran on Snowflake. |
| bq374 | Visible + Inferred; weakest: Inferred | newVisits: "If this is the first visit, this value is 1, otherwise it is null." (same archived page) | The 549,137 new-user count comes only from our queries. | None found. All numbers check out. |
| ga014 | Documented (mechanism) + Visible + Inferred; weakest: Inferred | traffic_source holds "the traffic source that first acquired the user", from https://support.google.com/analytics/answer/7029846 (traffic_source section) | That file a = session_start counts grouped by user-level traffic_source. Our agent reproduced it while answering the sibling question ga010. There is no gold SQL. | "Google documents a fixed export" is overstated: Google gives the 3-month range and warns that internal consistency "might be somewhat limited". |
| ga022 | Documented (mechanism) + Visible + Inferred; weakest: Inferred | event_date is "in the registered timezone of your app" (answer/7029846, event section). Intraday tables run "from 12:00:00 am until 11:59:59 pm in the property's time zone" (https://support.google.com/analytics/answer/9358801, "The schedule for table updates") | The Flood-It property's time zone is not documented. It is inferred from one row our agent saw. | Our doc omits file c (the 358-user cohort, in percent). File b cannot match a normal answer: a scored column holds the text "Retention Rate". |
| ga005 | Documented (function semantics) + Inferred; weakest: Inferred | DAYOFWEEK: "with Sunday as the first day of the week", from https://docs.cloud.google.com/bigquery/docs/reference/standard-sql/date_functions (EXTRACT) | That file b was built with Sunday-to-Saturday weeks rests only on our 6-decimal reproduction. File a is unexplained and could be a correct Monday answer. | The claim should be limited to file b. Not reproducing file a is no evidence against it. |
| bq203 | Visible (files contradict); Not supported (which file is wrong) | NYC Council: "There are 113 fully accessible stations, 23% of all stations" (2019), https://council.nyc.gov/data/increasing-accessibility/. Different definition and date. | No official source gives the right count for the BigQuery tables. | MTA's station-ID file (2024) has no ADA field, so it cannot settle the count. "Only file c comes near" 23% is generous (16.8%). "None of our answers is right under any reading" is false for one lane, which matches file a's counts but rounds to 1 decimal. |

## Cross-cutting findings

1. **Is the sample fixed? No official statement either way.**
   - GA360 (UA) sample: Google's help page gives a period, but only inside a sentence about running queries: "for the period of 1-Aug-2016 to 1-Aug-2017" (https://support.google.com/analytics/answer/7586738, "Ways to use it").
   - The most direct Google wording is on https://cloud.google.com/datasets ("Google Analytics (Sample)"): "12 months (August 2016 to August 2017) of obfuscated Google Analytics 360 data".
   - The UA cookbook adds that the public dataset has "currently no intraday table" (https://support.google.com/analytics/answer/4419694, "Last 3 years plus today's data"). This weakly suggests no live export.
   - The 2018 launch post (https://blog.google/products/marketingplatform/analytics/introducing-google-analytics-sample/) says nothing about updates.
   - **Other side (GA4 exports):** "Analytics may update the daily tables anytime after the 2-calendar-day window" when historical data must be reprocessed (answer/9358801). This is about live GA4 exports, not the sample datasets, but it means Google does not promise immutability.
   - The GA4 and Firebase sample pages give date spans only, and both warn about limited internal consistency.
2. **Spider2-E's drift notes are about Snowflake, not BigQuery.** Its README says all its runs were on live Snowflake in late April 2026. Its notes are quoted accurately in our doc (sf_bq009 "Revenue difference value drifted (4659.15 → 32785.17)"; sf_bq275 "fullVisitorId set changes per capture"; sf_ga014 "Live GA4 session counts drift slightly between captures"). These say nothing about BigQuery's copy, so they neither conflict with nor confirm a fixed BigQuery sample. Our doc frames them as conflicting with Google; that should be dropped.
3. **Google's GA360 schema page no longer exists at its URL.** https://support.google.com/analytics/answer/3437719 now redirects to the GA4 schema (answer/7029846). The Wayback copy of 2024-12-13 has the same field text as the benchmark's shipped copy (`Spider2/spider2-lite/resource/documents/google_analytics_sample.ga_sessions.md`). Cite the archive, or the benchmark copy, explicitly.
4. **The old gold files are the gold SQL's own output, and a reader can see this.** In bq009, bq275, bq374, ga022 and bq203, each pre-update file's column header equals the gold SQL's output aliases. Examples: bq009 `source,diff_revenue`; bq374 `percentage_matching_criteria`; ga022 `week_1_pct,...`. This is the strongest no-query link in the GA360 cases. The maintainers' reference SQL produced the old value on BigQuery, and the update replaced it with no change to the SQL or the question.
5. **Question wording changed during 2025 for several ids.** This matters when citing old golds.
   - bq009: wording changed 2025-02-10.
   - bq203: wording changed 2025-02-10.
   - bq275: wording changed 2025-02-25.
   - ga014: "event_params" added 2025-01-22.
   - ga005: "weeks starting on Monday" and the new-user rule added 2025-04-01.
   - ga022: wording changed 2025-02-10.
   - The 2025-11-02 update (`5fa8a517`) changed no question text; the questions at the update were identical to today's.
6. **Browser notes.**
   - Google Search showed a bot check; I did not try to pass it and used Bing.
   - I found no public, non-console page describing `bigquery-public-data.new_york_subway`. The Marketplace listing is in the Cloud console, which I did not open.
   - The cloud.google.com docs page first hit a permission prompt. After permission was granted it redirected to docs.cloud.google.com with the same text.

## Permalinks a reader can open (checked locally; two opened in Chrome)

Current commit `C = 01a4c67c1e3f6ab9032716b050a927abbb245f65`. Pre-update commit `O = 76b85e5d225fdae2c8f335a8f2eac30ee17d617c` (2025-10-30; direct parent of the update `5fa8a5179c411c22ff8fd902c9e01c5bc2bf6c47`).
Form: `https://github.com/xlang-ai/Spider2/blob/<commit>/spider2-lite/evaluation_suite/gold/exec_result/<file>`. Gold SQL: `.../evaluation_suite/gold/sql/<id>.sql`. Scoring: `.../evaluation_suite/gold/spider2lite_eval.jsonl`.

- Opened in Chrome: `C/.../bq009_a.csv` renders (2 lines, 51 bytes). `O/.../bq009.csv` renders cells `source | diff_revenue / (direct) | 118015.76`.
- bq009: C `bq009_a.csv` = `(direct),4659.15`; C `bq009_b.csv` = `"""(direct)""",4659.15`; O `bq009.csv` = `(direct),118015.76`; C `gold/sql/bq009.sql` (max minus min of monthly sums over `ga_sessions_2017*`, divided by 1,000,000).
- bq275: O `bq275.csv` = 230 IDs. C `bq275_a/b/c/d.csv` = 33 / 23 / 37 / 8 IDs. In the old 230: 17 / 22 / 36 / 8. b is a subset of c; d shares no ID with a, b or c; 64 distinct IDs in all. Question rewording: https://github.com/xlang-ai/Spider2/commit/af133595af219d6bd056a1f80ea808946364e645 (question and eval config only, no gold file).
- bq374: O `bq374.csv` = `0.30848403950198222`; C `bq374_a.csv` = `0.152247`; C `bq374_b.csv` = `0.04`; C `gold/sql/bq374.sql`.
- ga014: O `ga014.csv` = 9 channels (Organic Search 58,925 … Affiliates 225, Email 66). C `ga014_a.csv` = 5 channels (Organic Search 45,298; Direct 30,516; Unassigned 27,035; Referral 23,092; Paid Search 5,895). b and c differ from a by 2–17 per channel. No gold SQL.
- ga022: C `ga022_a.csv` = `358, 0.2877, 0.1034, 0.0726`; `ga022_c.csv` = `28.77, 10.34, 7.26` (same 358 cohort). `ga022_b.csv` = `Retention Rate, 28.18, 10.00, 6.97`; `ga022_d.csv` = `28.18, 10.00, 6.97` (93/330, 33/330, 23/330). O `ga022_a.csv` = `0.2212…, 0.0818…, 0.0606…` (73/330, 27/330, 20/330). C `gold/sql/ga022.sql` (reads `_table_suffix BETWEEN '20180901' AND '20180930'`).
- ga005: C `ga005_a.csv` and `ga005_b.csv` (11 cohorts each; only the rate column is scored). O `ga005.csv` = old rates of 8–22% for the older wording. No gold SQL.
- bq203: C `bq203_a/b/c/d.csv`, Manhattan 13 / 7 / 40 / 0 (totals 151, 151, 151, 153). O `bq203_a.csv`: Manhattan 25 stations, 6 compliant, no Staten Island row (the gold SQL's name join). C `gold/sql/bq203.sql`.
- Schema copies: `spider2-lite/resource/databases/bigquery/ga4/bigquery-public-data.ga4_obfuscated_sample_ecommerce/events_20201215.json` has `traffic_source` but no `collected_traffic_source` or `session_traffic_source_last_click`. `.../new_york_plus/bigquery-public-data.new_york_subway/station_entrances.json` has no `station_id`.

---

## bq009 (GA360): revenue gap of the top traffic source in 2017

**1. Gold vs our claim.** Both files accept (direct) with a gap of 4,659.15; only the gap is scored (`condition_cols [1]`). Our doc says no pair of (direct)'s monthly totals differs by 4,659.15. The gap is 118,015.76 including the one August day, or 32,785.17 without it.

**2. Official documentation.**
- Revenue units: "multiplied by 10^6 (e.g., 2.40 would be given as 2400000)". Source: `totals.totalTransactionRevenue` in Google's UA export schema, archived 2024-12-13 (URL in table). The same text is in the benchmark's shipped copy (line 46). Our doc quotes it accurately and in context. The cited live URL now redirects to the GA4 schema, so the doc should cite the archive or the benchmark copy.
- Cookbook: Google's UA BigQuery cookbook divides `totals.transactionRevenue` by 1000000 in every revenue example (https://support.google.com/analytics/answer/4419694, "Query multiple tables"). Accurate, though it uses the deprecated field rather than `totalTransactionRevenue`.
- Sample period: our doc says Google describes the sample "for the period of 1-Aug-2016 to 1-Aug-2017". The words are verbatim, but they come from a sentence about which period you can query (answer/7586738, "Ways to use it"). The more direct statement is cloud.google.com/datasets: "12 months (August 2016 to August 2017)". No page says the data are fixed.

**3. Other side.** No official document supports 4,659.15. Spider2-E (third party, Snowflake, April 2026) calls the change "drift", but its own value, 32,785.17, also contradicts 4,659.15. Question wording: "difference in millions" is ambiguous. Dividing micro-units by 10^6 gives currency units, not millions; in millions of dollars the gap would be 0.12 or 0.03. No reading gives 4,659.15.

**4. Check-it-yourself.** See permalinks. A reader sees the current files at 4,659.15 and the pre-update file at 118,015.76, whose header matches the gold SQL's output columns. Monthly totals cannot be checked without a query. Ours, the same in all four lanes: Jan 96,134.16; Feb 98,118.79; Mar 94,102.63; Apr 99,197.44; May 96,132.33; Jun 97,231.62; Jul 126,887.80; Aug 1 only 8,872.04. Closest pairs differ by 5,094.81 and 4,016.16.

**5. Class.** Visible + Inferred; weakest link Inferred. Chain:
- (i) The benchmark's own SQL is visible.
- (ii) It produced 118,015.76 on BigQuery in 2024: visible, via the old file and its matching header.
- (iii) BigQuery's data still give 118,015.76, and no month pair gives 4,659.15: inferred from our queries.

Not Documented.

**6. Plain language.** The benchmark ships a reference SQL that takes the highest and lowest monthly revenue of (direct) in 2017 and subtracts. Until November 2025 the accepted answer was that SQL's output, 118,015.76; the update replaced it with 4,659.15 without changing the SQL or the question. Our November 2026 BigQuery queries still give the old answer, and no two months differ by 4,659.15. A skeptic can see the swap on GitHub but must run one query, or trust ours, for the monthly totals. No Google document gives them. Fix in our doc: drop "fixed" and cite the archived schema page.

## bq275 (GA360): visitors whose first purchase was on mobile, after their first visit

**1. Gold vs our claim.** Four files list 33, 23, 37 and 8 visitor IDs; every column is scored, so a full list must match one file exactly. Our doc says the definition gives 230 visitors and the files are "fragments".

**2. Official documentation.**
- deviceCategory: "The type of device (Mobile, Tablet, Desktop)." (archived Google schema; benchmark copy line 80). It supports the gold SQL's `deviceCategory = "mobile"`.
- `hits.transaction.transactionId`: "The transaction ID of the ecommerce transaction." Neutral.
- Issue #62 (https://github.com/xlang-ai/Spider2/issues/62): a user said tablets can be mobile. The maintainer replied "Thanks for your suggestion. We have updated the question." Git confirms commit `af133595` (2025-02-25) changed only the question and eval config. Our doc's description of #62 is accurate.
- No official source sets a time window or a count.

**3. Other side.** Spider2-E says the visitor set "changes per capture", but on Snowflake. No Google statement contradicts or confirms fixed data. A windowed reading (for example, July 2017 only) would explain file a's 16 IDs outside the 230: inside a window, a visitor's first purchase can be a mobile one even if their true first purchase was earlier. The question sets no window, so that reading departs from the question.

**4. Check-it-yourself.**
- Old `bq275.csv` at O: 230 IDs; header `fullvisitorid` matches the gold SQL.
- New files: overlap with the old list is 17/33, 22/23, 36/37 and 8/8. b is a subset of c; d is disjoint from a, b and c.
- Our agent's four answers each return 230 rows. All 90 distinct IDs the agent saw are in the old list. 10 of the 11 file-b IDs that appear dated in our traces have a July 2017 purchase date.

**5. Class.** Visible + Inferred; weakest link Inferred. Visible: four accepted lists that cannot all answer one question, and the old file = SQL output with 230 IDs. Inferred: the answer is still 230 today.

**6. Plain language.** The question has one answer set, but the benchmark accepts four different lists: one is contained in another, one shares no visitor with the rest, and one is half made of visitors outside the reference SQL's result. The reference SQL's own output, the accepted answer until November 2025, had 230 visitors, and our 2026 queries still find exactly those 230. A skeptic can verify the file contradictions on GitHub with no query. That 230 is right today needs a query. Fix in our doc: file a is not a fragment of the 230; say "partial or windowed lists".

## bq374 (GA360): share of new users with a long first visit who bought later

**1. Gold vs our claim.** File a: 0.152247%. File b: 0.04%. Our doc says the stated definition gives 0.308%.

**2. Official documentation.**
- newVisits: "If this is the first visit, this value is 1, otherwise it is null."
- timeOnSite: "Total time of the session expressed in seconds."
- Both are in the archived Google schema and the benchmark copy (lines 40 and 45). Our doc quotes them accurately. They support the definition the gold SQL uses (`newVisits = 1`, `timeOnSite > 300`), not any number.

**3. Other side.** No official text supports either file. The sample-period question is the same as bq009.

**4. Check-it-yourself.**
- Old `bq374.csv` at O = 0.30848403950198222; header matches the gold SQL alias.
- That value equals 1,694 / 549,137 × 100 to 17 significant digits, and our agent's 2026 count of new users is exactly 549,137. So the denominator has not changed since 2024.
- File a × 549,137 = 836.04 users, not a whole number. File b implies about 220 users (192–247).
- The two files differ fourfold.

**5. Class.** Visible + Inferred; weakest link Inferred. Visible: the two accepted values contradict each other, and the old file = SQL output. Inferred: 549,137 new users today, so file a cannot be a ratio of whole users.

**6. Plain language.** The benchmark accepts two answers, 0.15% and 0.04%, that cannot both be right. Its own reference SQL's output, 0.30848403950198222%, is exactly 1,694 of 549,137 users, and our 2026 query still counts 549,137 new users. With that denominator, file a would need 836.04 buyers. A skeptic can check the two-file contradiction and the old file on GitHub; the 549,137 count needs one query. No errors found in our doc's numbers.

## ga014 (GA4 sample): sessions per channel in December 2020 "using event_params"

**1. Gold vs our claim.** Three files with five channels (no Affiliates or Email). Our doc says the files count each user's first source (user-level `traffic_source`), not the event-level source the question names.

**2. Official documentation.**
- GA4 export schema (https://support.google.com/analytics/answer/7029846, traffic_source section): traffic_source is "the traffic source that first acquired the user". Its values "do not change if the user interacts with subsequent campaigns after installation". Our doc quotes both accurately; it drops "after installation", which does not change the meaning.
- Same page, event section: event_params "can store campaign-level and contextual event parameters". The page's example row shows a page_view event whose event_params include `medium referral` and `source google`.
- Scopes (https://support.google.com/analytics/answer/11080067): user-scoped "First user" values stay the same as users return, while "New values are assigned to session-scoped dimensions each time users return".
- Channel definitions (https://support.google.com/analytics/answer/9756891): Affiliates = "Medium = affiliate". Session default channel group = channels by which users arrived "when they initiated new sessions".
- The newer session-level records (`collected_traffic_source`, `session_traffic_source_last_click`) appear in Google's schema, but the benchmark's schema copy of this sample has only `traffic_source`. So event_params are the only per-event source here.
- Sample page (https://developers.google.com/analytics/bigquery/web-ecommerce-demo-dataset): "for three months from 2020-11-01 to 2021-01-31". It also warns that internal consistency "might be somewhat limited". It does not say the data are fixed.

**3. Other side.** Spider2-E says GA4 counts "drift slightly between captures", but on Snowflake. Nothing official says the obfuscated sample is static. Wording history: "using the information from the 'event_params'" was added 2025-01-22. The nine-channel old gold was made in Dec 2024 for the earlier wording, then kept with the new wording until Nov 2025.

**4. Check-it-yourself.** Old vs new files (permalinks above) show Affiliates (225) and Email (66) dropped. A reader cannot check the rest without queries:
- Our agent's December 2020 event_params contain medium `affiliate` (634 events) and `email` (172).
- Counting `session_start` events grouped by user-level `traffic_source` reproduces file a exactly. This ran in lanes k2 and k3 of the sibling question ga010.

**5. Class.** Documented (what traffic_source means) + Visible (question wording, schema, old file) + Inferred (how file a was computed); weakest link Inferred. Chain:
- (i) Google: traffic_source is the user's first acquisition source and does not change.
- (ii) The question says to use event_params.
- (iii) File a equals a count grouped by traffic_source (inferred).

**6. Plain language.** Google says the `traffic_source` fields record how a user was first acquired, and they never change after that. The question asks for session channels from the event parameters, which carry each event's own source and medium, including affiliate and email traffic. The current files have no Affiliates or Email rows, and our queries reproduce file a exactly from the first-acquisition fields. A skeptic gets the definitions from Google, but must run a query to see that file a used them. Fix in our doc: drop "fixed export".

## ga022 (Firebase sample): weeks 1–3 retention of the first-open cohort of Sept 1–7, 2018, Shanghai time

**1. Gold vs our claim.**
- Files a and c use a 358-user cohort.
- Files b and d use a 330-user cohort; it is also the old gold's cohort and the gold SQL's.
- Our doc says the 330 cohort misses first opens from the morning of Sept 1 in Shanghai, which sit in the Aug 31 table.

**2. Official documentation.**
- GA4 export schema (answer/7029846, event section): event_date is "in the registered timezone of your app", and event_timestamp is "The time (in microseconds, UTC) when the event was received by Google Analytics." Accurate and in context.
- BigQuery Export (https://support.google.com/analytics/answer/9358801, "The schedule for table updates"): updates are "governed by the time zone of the Analytics property". Our doc's quote is accurate, but that sentence is about the update schedule.
- The more direct sentence in the same section: intraday tables run "from 12:00:00 am until 11:59:59 pm in the property's time zone". Daily tables hold events timestamped with the table's date.
- Gaming sample page (https://developers.google.com/analytics/bigquery/app-gaming-demo-dataset): it says only "a sample of obfuscated BigQuery event export data for 114 days". It gives **no property time zone** and repeats the internal-consistency warning.
- Firebase's export page (firebase.google.com/docs/projects/bigquery-export) has no time-zone detail.

**3. Other side.** If the property were on UTC+8 or later, the gold SQL would miss nothing. No official page states the property's zone. GA4's own cohort tool counts days "from midnight to midnight in the property timezone" (answer/9670133). That is a different convention, but the question explicitly asks for Shanghai time.

**4. Check-it-yourself.**
- Visible: `gold/sql/ga022.sql` starts the window at `TIMESTAMP("2018-09-01 00:00:00", "+8:00")` (2018-08-31 16:00 UTC) but reads only tables from `20180901`.
- Not visible without a query: in `events_20180901`, a first_open at 2018-09-02 02:33 UTC carries event_date 20180901 (seen in lanes k1, k2 and k4). So the property's Sept 1 ends after 02:33 UTC on Sept 2, which means at least the first ~10.5 hours of Shanghai's Sept 1 fall in table 20180831.
- Our lane reading tables only from 20180901 gets 330 users; lanes reading from June get 358.

**5. Class.** Documented (dates follow the property time zone) + Visible (SQL table filter; accepted files disagree on the cohort, 358 vs 330) + Inferred (the property's zone; that the 28 users come from the Aug 31 table); weakest link Inferred.

**6. Plain language.** Google says each daily table holds one day in the app's own time zone. The benchmark's SQL starts the cohort at midnight Shanghai time but reads only tables dated Sept 1 onward. If the app's time zone is behind Shanghai, and one row in the data says it is behind UTC, the first hours of Sept 1 in Shanghai sit in the Aug 31 table and are skipped. A skeptic can see the SQL's mismatch directly but needs one query to confirm the app's time zone. Fixes in our doc: mention file c (it holds the 358 cohort in percent), and note that file b can only match an answer containing the literal text "Retention Rate". In practice, only file d carries the 330 reading.

## ga005 (Firebase sample): week-2 retention by weekly cohort, "weeks starting on Monday"

**1. Gold vs our claim.** Files a and b each give 11 cohort rates; only the rate column is scored (`condition_cols [1]`), so labels do not matter. Our doc says file b's "Monday" weeks actually run Sunday to Saturday.

**2. Official documentation.**
- BigQuery date functions (https://docs.cloud.google.com/bigquery/docs/reference/standard-sql/date_functions, EXTRACT part list): DAYOFWEEK returns 1 to 7 "with Sunday as the first day of the week". Accurate.
- DATE_TRUNC's `WEEK(WEEKDAY)` part gives the first day of a week that begins on the chosen weekday, so Monday weeks are available directly.
- With DAYOFWEEK, the expression `DATE_SUB(d, INTERVAL EXTRACT(DAYOFWEEK FROM d) - 2 DAY)` moves each Sunday forward to the next Monday.
- GA4 cohort exploration (https://support.google.com/analytics/answer/9670133, "Cohort granularity"): "Weekly: from Sunday to Saturday included, not on a rolling 7 days." Accurate.

**3. Other side.** File b follows Google Analytics' own weekly-cohort convention (Sunday to Saturday), which makes it a GA-style answer but not the one the question asks for. File a is unexplained. It may be a correct Monday-week answer under other choices; the new-user rule also mixes event_date (property zone) with user_first_touch_timestamp (UTC micros). So our evidence shows at most that file b is wrong, not that the question has no right accepted file.

**4. Check-it-yourself.** Files are on GitHub. Not checkable without queries: our query q14 (lane k1) reproduces all 11 of file b's rates to six decimals (6.622517, 6.707317, …, 1.162791). It uses the Sunday-to-next-Monday expression and a retention check on the single day cohort Monday + 14.

**5. Class.** Documented (function semantics) + Inferred (that file b used it); weakest link Inferred.

**6. Plain language.** BigQuery numbers Sunday as day 1, so a common "move to Monday" formula actually pushes Sundays into the following week. Our query using that formula reproduces every one of file b's 11 rates to six decimals, so file b almost certainly groups weeks Sunday to Saturday, as Google Analytics' cohort tool does. The question asks for weeks starting Monday. A skeptic must trust or rerun our query, and nothing shows file a is wrong. Fix in our doc: say only file b is shown wrong.

## bq203 (NYC subway): stations per borough with an entrance that is both an entry and ADA-compliant

**1. Gold vs our claim.** Four files: Manhattan 13, 7, 40 or 0 such stations; citywide 7.7%, 5.3%, 16.8% or 0.6%. Borough and percentage are scored. Our doc says at most one file can be right.

**2. Official documentation.**
- MTA entrances, current (https://data.ny.gov/api/views/i9wp-a4ja.json): "MTA Subway Entrances and Exits: 2024", posting frequency "Static - Not Updated". The description lists "the station ID number" for each entrance. So our doc's "current data give every entrance a station ID" is accurate. But this 2024 file has **no ADA column** and 2,120 entrances, so it cannot settle the BigQuery count.
- MTA entrances, 2015 version (archived page, https://web.archive.org/web/20200502191342/https://data.ny.gov/Transportation/NYC-Transit-Subway-Entrance-And-Exit-Data/i9wp-a4ja): "Data Last Updated September 18, 2015", 32 columns (Division, Line, Station Name, …, ADA, ADA Notes). This matches BigQuery's `station_entrances` column for column: no station ID, with an ADA flag. BigQuery's `stations` table matches the newer MTA station list.
- MTA stations, current (https://data.ny.gov/api/views/39hk-dx4f.json): 496 stations (Manhattan 153, Queens 83). Its ADA column reads "0 if the station is not ADA-accessible, 1 if the station is fully accessible". Today: 166 fully and 8 partly accessible, about 33–35%.
- NYC Council (summer 2019): "There are 113 fully accessible stations, 23% of all stations". Its definition is station-level wheelchair access, street to platform. Our quote is accurate, but the measure and date differ from the question's.
- I found no public non-console description of the BigQuery dataset. The benchmark's schema copy has no column descriptions.

**3. Other side.** The two BigQuery tables come from different years and share no ID. They do share division, line, station name and station coordinates, so several join methods are defensible. Accepting several answers is the maintainers' stated practice for ambiguity. Total-station counts also legitimately differ: distinct station IDs give 151 for Manhattan, while rows give 153 (the MTA file repeats 3 station IDs). That choice alone moves the scored percentage past the 0.01 tolerance (13/151 = 8.61 vs 13/153 = 8.50).

**4. Check-it-yourself.**
- Visible: the four current files, and the old file whose name join (`gold/sql/bq203.sql`) covers only 25 Manhattan station names.
- Not visible: our agent counts 99 distinct Manhattan names. Our lane-2 answer reproduces file a's counts exactly (19/13/4/2/0) but rounds percentages to one decimal (11.2 vs 11.24), so it fails the tolerance.

**5. Class.** Visible that the files contradict each other. Not supported that any particular file is wrong; no official source gives the right count for these tables.

**6. Plain language.** The benchmark accepts four answers that give Manhattan 40, 13, 7 or 0 accessible-entry stations, so it rewards incompatible results. This happens because the entrance table, a 2015 MTA file, has no station ID to link it to the station table, and a name match covers only 25 Manhattan station names. Official MTA and Council figures use other dates and definitions, so they cannot say which file is right. A skeptic would accept "the scoring accepts contradictory answers", not "this gold is wrong". Fixes in our doc:
- Reword the claim to "contradictory accepted answers".
- Note that the MTA's station-ID file lacks ADA flags.
- Drop "only file c comes near" (16.8% vs 23%).
- Correct "none of our answers is right under any reading": one lane matches file a's counts.
