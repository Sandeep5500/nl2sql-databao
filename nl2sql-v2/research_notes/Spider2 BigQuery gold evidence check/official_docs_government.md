# Do official sources show these seven Spider 2.0-Lite BigQuery golds are wrong?

Checked 2026-11-20 for bq019, bq108, bq419, bq120, bq326, bq424 and bq376. The claims tested are the ones in our audit doc (scratchpad copy `chrome_check/doc_text.md`, lines 97–310). I treated each claim as a hypothesis.

**How I checked**
- I opened every official page our doc cites in Chrome, in my own tab. When Chrome would not give a PDF as text, I fetched it with WebFetch, read the text page by page, and then looked at the key pages in Chrome's PDF viewer at the official URL.
- I read the benchmark files locally at the pinned Spider2 commit `01a4c67c` and at the commit before the gold rewrite, `76b85e5d`. I ran no SQL anywhere.
- Statements about live BigQuery data come from our agent's stored traces (`results/bq17/bigquery_passk_nov2026_17/lane_k*/traces/<id>.json`). They are labelled as such.

**Evidence classes** (as defined in the brief)
- *Documented*: an official source states the fact that makes the gold wrong.
- *Visible in the benchmark files*: the benchmark's own files contradict each other or the question, with no inference needed.
- *Inferred*: the claim rests on our agent's queries, or on reasoning that no official source states.
- *Not supported*: the documentation does not back the claim, or it backs the gold.

## Summary

| id | Evidence class | Best official quote (URL) | Weakest link | Errors in our doc |
|---|---|---|---|---|
| bq019 | **Visible in the benchmark files** (file d's SPRINGFIELD must combine 2+ states) + **Documented** (a city lies in one state) | Census glossary, "Place": "Places always are within a single state or equivalent entity" — https://www.census.gov/programs-surveys/geography/about/glossary.html | Interpretation. The question never mentions states, and the maintainers added file d after a user posted that exact row in issue #68, so they may have meant it as a second reading | The rewording made after #68 was **reverted on 2025-04-01**, so today's question is the original wording. The rewording never mentioned states. Only file a shows the 3,176 discharges |
| bq108 | **Documented** (how persons are numbered) + **Inferred** (how the gold was computed; the corrected value) | FARS Analytical User's Manual: "ST_CASE, VEH_NO, and PER_NO are the unique identifiers for each record." — DOT HS 813 794, p. 295, https://rosap.ntl.bts.gov/view/dot/89797/dot_89797_DS1.pdf | There is no gold SQL. That the gold counted person numbers alone is inferred from exact reproduction, and the corrected percentage was never computed | "A person is identified by vehicle number plus person number" is our paraphrase, but the manual above says it outright. The doc does not mention that the gold before Nov 2025 was 62.93%, or that the benchmark's own column description reads as if person numbers were unique per crash |
| bq419 | **Visible in the benchmark files** + **Documented** | NOAA: "State Name is spelled out in ALL CAPS" — Storm Data Bulk Data Format, p. 1, https://www.ncei.noaa.gov/pub/data/swdi/stormevents/csvfiles/Storm-Data-Bulk-csv-Format.pdf | That "Te" = Tennessee + Texas in 1980–95, and that "only two totals survive", rest on our agent's queries | No wrong numbers. The doc cites agent queries where the benchmark's own sample rows already show the pooling, which is stronger. "Points to the Census code table" really means a BigQuery copy (minor) |
| bq120 | **Visible in the benchmark files** | USDA: "Not all states report at the project area/county level." — SNAP Data Tables, https://fns-prod.azureedge.us/pd/supplemental-nutrition-assistance-program-snap. Genuine, but about a different point | Someone could read "regions" as the SNAP table's rows. The question's "(counties)" and "total number" decide it | The USDA quote is used **out of context**: it is about states that report no county data at all. "USDA's January 2017 file … 30 office rows" was not checked against USDA's own file; it is the BigQuery copy (30 rows, 18 of them non-zero). The "divides a whole county's count by one office" sentence describes no row of file d |
| bq326 | **Inferred** (weak). Official sources back only a side fact | World Bank API for SSA: `"region":{"id":"NA","iso2code":"NA","value":"Aggregates"}`, `"incomeLevel":{…"value":"Aggregates"}` — https://api.worldbank.org/v2/country/SSA?format=json | Nothing shows that file b's 65 includes SSA, and there is no gold SQL. A skeptic should not accept the claim | "Moderate" overstates it. The help-desk quote is about API syntax, not table layout |
| bq424 (file d) | **Documented** (the indicator is a stock) + **Inferred** (that summing years is meaningless and that one year is meant) | WDI metadata for DT.DOD.DLXF.CD: "End-of-period exchange rates are used for the compilation of stock figures (amount of debt outstanding), and projected debt service and annual average exchange rates are used for the flows." — https://api.worldbank.org/v2/sources/2/series/DT.DOD.DLXF.CD/metadata?format=json | The question names no year, and the World Bank never says that a sum across years is invalid | Quotes are accurate. "Counts the same debt again each year" is our reasoning, not World Bank text. The metadata sentence above is the better citation |
| bq376 | **Visible in the benchmark files** (strongest of the seven) | DataSF: `"name" : "Police Department Incident Reports: Historical 2003 to May 2018"`, with 2,071,736 rows dated 2003-01-01 to 2018-05-15 — https://data.sf.gov/api/views/tmnf-yvry.json | None for file a's contradiction. What the right answer is (62 rows) rests on agent queries | "DataSF lists the source": DataSF never mentions BigQuery, so the link is inferred from matching columns. File b's 287,692 incidents come from an older table, not the question's |

**Bottom line**

| Strength of case | Questions | Why |
|---|---|---|
| Strong | bq376, bq120, bq019, bq419 | The benchmark's own files settle the main fact. bq019 still carries a real interpretive objection. bq419's exact recount uses agent queries |
| Medium | bq108 | The documentation is direct, but the gold's method is known only by reproducing it |
| Arguable | bq424 file d | The stock definition is documented, but the question is ambiguous |
| Not shown | bq326 | The fact the claim rests on (that file b counts SSA) has no evidence. Under the "default to not supported" rule, it should not be presented as a gold error |

---

## bq019 — "Springfield" as a city

**What the gold accepts, and what we claim.**
- Files a–c give the top three cities as New York NY, Boston MA and Baltimore MD. File d has no state column and gives NEW YORK, BOSTON and SPRINGFIELD (3,540 discharges).
- Only the payment column is scored (`condition_cols` `[[4],[4],[3],[2]]`).
- We claim file d's SPRINGFIELD adds up Springfields in several states, so it is not a city.

**Official sources our doc cites (all opened)**
- *Benchmark table schema* (shipped with Spider2, `inpatient_charges_2014.json`): provider_city is "The city in which the provider is physically located", and provider_state is "The state in which the provider is physically located".
  - Accurate. A sample row in the same file has `hospital_referral_region_description` = "MA - Springfield", so CMS's own geography labels Springfield with its state.
- *CMS data dictionary* (https://data.cms.gov/sites/default/files/2022-07/MUP_INP_RY22_20220722_DD_PrvSrvc.pdf, p. 1): "Rndrng_Prvdr_City — The city in which the provider is physically located." and "Rndrng_Prvdr_State_Abrvtn — The state abbreviation for the state in which the provider is physically located."
  - Accurate. It is the 2022 version, not 2014, but the fields are the same.
- *Census glossary, "Place" entry, "Incorporated Places" paragraph* (https://www.census.gov/programs-surveys/geography/about/glossary.html; the text is in a collapsed accordion, read from a zoomed screenshot): "Places always are within a single state or equivalent entity, but may extend across county and county subdivision boundaries. An incorporated place usually is a city, town, village, or borough, but can have other legal descriptions."
  - Our quote is accurate and in context. One caveat: CMS's city field is a postal city name taken from CMS's Provider of Services (POS) file, not a Census place. Each such name still sits in one state.
- *Spider2 issue #68* (https://github.com/xlang-ai/Spider2/issues/68). Opened 2025-03-10 by a user, about sf_bq019. Still open.
  - The user wrote: "Are there any problems with this result? My answer is as follows. SPRINGFIELD,3540,15290.641242937852".
  - Maintainer lfy79001 (Collaborator) replied on 2025-03-11, exactly: "My exec result is as follows." followed by the three rows New York / Boston / Baltimore (21656, 18324, 23056), then "We have updated the question to remove ambiguty."

**More direct official source.** CMS, *Medicare Fee-For Service Provider Utilization & Payment Data Inpatient Public Use File: A Methodological Overview* (October 27, 2020; covers FY2011–2018), https://www.cms.gov/research-statistics-data-and-systems/statistics-trends-and-reports/medicare-provider-charge-data/downloads/inpatient_methodology.pdf
- §5 "Detailed Data File", p. 4: "Provider City: The city where the provider is located." and "Provider State: The state where the provider is located."
- §4, p. 4: the data "are aggregated to the following levels: a) the provider identifier, and b) Medicare Severity Diagnosis Related Group (MS-DRG)".
- Appendix A step 5, p. 8: "Derive Provider HRR by concatenating HRRNUM, HRRCITY and HRRSTATE". CMS's own regional unit always carries a state.
- No CMS text says anything about summing across same-named cities.

**The other side.**
- The question says "top three cities" and never mentions states, so grouping on the city column alone is a literal reading.
- The maintainers saw this exact Springfield row in #68, answered with Baltimore, and then accepted it as file d in the Nov 2025 update (commit 5fa8a517). That suggests a deliberate second reading.
- No official source supports pooling cities across states, but none forbids grouping on the city column either.

**Check it yourself** (all permalinks at the pinned commit unless noted)
- File a — https://github.com/xlang-ai/Spider2/blob/01a4c67c1e3f6ab9032716b050a927abbb245f65/spider2-lite/evaluation_suite/gold/exec_result/bq019_a.csv — shows NEW YORK NY 6346 21656.258430507405; BOSTON MA 3957 18323.85317159464; BALTIMORE MD 3176 23055.966624685138.
- File d — https://github.com/xlang-ai/Spider2/blob/01a4c67c1e3f6ab9032716b050a927abbb245f65/spider2-lite/evaluation_suite/gold/exec_result/bq019_d.csv — has no state column and shows NEW YORK 6346 21656.258430507405; BOSTON 3957 18323.85317159464; SPRINGFIELD 3540 15290.641242937852. I opened this one in Chrome and the link works.
- Old gold — https://github.com/xlang-ai/Spider2/blob/76b85e5d225fdae2c8f335a8f2eac30ee17d617c/spider2-lite/evaluation_suite/gold/exec_result/bq019.csv — New York, Boston, Baltimore with rank and rounded payments. It is identical to today's file b.
- Scoring line — https://github.com/xlang-ai/Spider2/blob/01a4c67c1e3f6ab9032716b050a927abbb245f65/spider2-lite/evaluation_suite/gold/spider2lite_eval.jsonl#L60
- Schema — https://github.com/xlang-ai/Spider2/blob/01a4c67c1e3f6ab9032716b050a927abbb245f65/spider2-lite/resource/databases/bigquery/cms_data/bigquery-public-data.cms_medicare/inpatient_charges_2014.json
- No gold SQL exists for bq019.
- Question history:
  - The rewording "…highest total number of discharges nationally? … identify the top three cities…" came in https://github.com/xlang-ai/Spider2/commit/de4e5ab44d8557d0f5c1a27d1c29c67a4c1cddc3 (2025-03-11).
  - It was undone in https://github.com/xlang-ai/Spider2/commit/9bf0929749622339b553ca0dc477b64fb8a52b34 (2025-04-01, "fix examples0331"; a large diff with the bq019 line among the changes).
  - Snowflake's sf_bq019 also went back to the original wording by Aug 2025.

**Classification.**
- Visible in the benchmark files, plus Documented. The chain:
  1. File d's New York and Boston figures equal file a's to every digit, so both files come from the same data.
  2. File a ranks by city and state and puts Baltimore third with 3,176. Any single Springfield with 3,540 would have outranked it. So file d's 3,540 must add Springfields from two or more states.
  3. CMS defines the city as where the provider is physically located, and Census says places lie within one state. A pooled name is not a city.
- Weakest link: step 3 is interpretive, and the maintainers seem to have accepted file d on purpose.

**Plain-language explanation.** Accepted file a ranks cities by city and state and puts Baltimore third with 3,176 discharges. Accepted file d uses the same data, since its New York and Boston numbers match file a exactly, but it puts "SPRINGFIELD" third with 3,540. If any one Springfield had that many, it would already have beaten Baltimore in file a, so file d's Springfield must be several Springfields in different states added together. CMS and the Census Bureau both treat a city as one place in one state. A skeptic can still say the question never mentions states and the maintainers chose to accept this answer.

**Errors in our doc.**
- The "reworded the question 'to remove ambiguty'" story is incomplete. That rewording lasted only from 2025-03-11 to 2025-04-01, and today's question is the pre-#68 wording, in both Lite and Snow.
- The rewording only added "nationally" and clarified the weighting. It said nothing about states, so it is not evidence that the maintainers saw Springfield as a city/state problem.
- "Files a to c list … Baltimore MD (3,176 discharges)": only file a shows discharge counts. File b shows ranks, and file c shows only payments.

---

## bq108 — people counted by person number alone

**What the gold accepts, and what we claim.**
- File a accepts 16.32 and file b accepts 15.38. All columns are scored.
- We claim both count "distinct persons" by person number alone, although person numbers restart in each vehicle.
- Before Nov 2025 the gold was 0.6293 / 62.93% (old `bq108_a.csv` / `bq108_b.csv`). Our doc does not mention this.

**Official source our doc cites (opened).** *2015 FARS/NASS GES Coding and Validation Manual* (DOT HS 812 296, July 2016), https://static.nhtsa.gov/nhtsa/downloads/GES/GES15/2015%20FARS%20GES%20Coding%20and%20Validation%20Manual.pdf. I viewed these pages in Chrome's PDF viewer; the file is too large for WebFetch.
- PDF p. 46 (printed p. 14), general rules .32–.33: ".32 For each vehicle, persons are numbered consecutively beginning with "001." Order is not important." and ".33 Persons not in motor vehicles are numbered consecutively beginning with "01." Order is not important."
  - Our doc quotes both accurately and in context.
- PDF p. 755 (printed p. 723), element P4/NM3 PERSON NUMBER: "This element identifies a number for the motor vehicle occupant in consecutive order for the vehicle they occupied." Its consistency check reads: "(CSI6) For each VEHICLE NUMBER, PERSON NUMBERS must be consecutive, beginning with 001 and with no gaps."
- PDF p. 767 (printed p. 735), P8/NM8 INJURY SEVERITY: "3 Suspected Serious Injury (A)" and "4 Fatal Injury (K)".
  - Our caveat that code 4 means fatal, not "severe", is correct.

**More direct official source.** *Fatality Analysis Reporting System Analytical User's Manual, 1975–2024* (DOT HS 813 794, April 2026), via USDOT's ROSA P library: https://rosap.ntl.bts.gov/view/dot/89797 (PDF: …/dot_89797_DS1.pdf). The crashstats copy the BigQuery schema links to (ViewPublication/812315) now says "Sorry, it seems like we do not have this publication or it is currently unavailable".
- "The PERSON Data File", PDF p. 300 (printed p. 295): "ST_CASE, VEH_NO, and PER_NO are the unique identifiers for each record."
  - This states our key fact directly. Our doc only paraphrases it.
- "Person Number", PDF p. 38 (printed p. 33), Additional Information: "The numbers for occupants are consecutive for each vehicle beginning with 1. Numbers are never skipped."
- P8/NM10 Injury Severity, PDF p. 305 (printed p. 300): code 4 = "Fatal Injury (K)" for 2013–2015 data.

**The other side.**
- The benchmark's own column description for `person_number` (`person_2015.json`) is the manual's one-line definition: "This data element is the consecutive number assigned to each person in the case (i.e., each occupant, pedestrian, or non-motorists involved in the crash)…".
  - Read alone, that sounds unique per crash. The same sentence goes on "(and sometimes the VEH_NO data element)", and the manual's next paragraph says numbering restarts per vehicle.
- The question's phrase "more than one distinct person" was added in a Jan 2025 rewording. It looks like a description of `COUNT(DISTINCT person_number)`.
- So the gold is faithful to its own (mistaken) operationalisation. No official source supports person number alone as a person identifier.

**Check it yourself**
- Current gold — https://github.com/xlang-ai/Spider2/blob/01a4c67c1e3f6ab9032716b050a927abbb245f65/spider2-lite/evaluation_suite/gold/exec_result/bq108_a.csv shows 16.32, and …/bq108_b.csv shows 15.38.
- Old gold — https://github.com/xlang-ai/Spider2/blob/76b85e5d225fdae2c8f335a8f2eac30ee17d617c/spider2-lite/evaluation_suite/gold/exec_result/bq108_a.csv shows "output / 0.62931034482758619". I opened it in Chrome. Old b shows 62.931034482758619.
- Schema — https://github.com/xlang-ai/Spider2/blob/01a4c67c1e3f6ab9032716b050a927abbb245f65/spider2-lite/resource/databases/bigquery/nhtsa_traffic_fatalities/bigquery-public-data.nhtsa_traffic_fatalities/person_2015.json — has both `vehicle_number` and `person_number`.
- There is no gold SQL.
- Agent evidence (inferred):
  - Grouping by crash and counting `DISTINCT person_number` reproduces 16.32 exactly (8,584 crashes, 1,401 with 2+ fatal rows). Counting distinct person numbers among fatal rows reproduces 15.38 (1,320).
  - Crash 420702 has 2 fatal person rows but 1 distinct fatal person number. So the two accepted values differ from each other precisely because person numbers repeat within a crash.

**Classification.**
- Documented, plus Inferred:
  1. NHTSA says a person is identified by case, vehicle and person number, and that numbering restarts per vehicle (documented).
  2. Both gold values are exactly what person number alone produces (inferred from reproduction).
  3. Crashes such as two single-occupant cars, or a driver plus a pedestrian, therefore look like one-person crashes and drop out (reasoning).
- Weakest link: step 2, because there is no gold SQL. The corrected percentage has also not been computed.

**Plain-language explanation.** Both accepted answers are exactly what you get if you count people in a crash by person number alone; our agent reproduced both to two decimals. NHTSA's manuals say person numbers restart at 1 in every vehicle and that a person is identified by case, vehicle and person number together. So a crash between two single-occupant cars looks like a one-person crash and is wrongly left out of "accidents that … involved more than one distinct person". A skeptic will note that there is no gold SQL, so the gold's method is inferred, and that nobody has computed the right percentage.

**Errors in our doc.**
- The decisive statement ("A person is identified by vehicle number plus person number") is unsourced paraphrase. Cite the Analytical User's Manual, p. 295.
- The doc omits the old 62.93% gold.
- It omits the benchmark's own misleading column description, which is the best case for the gold.

---

## bq419 — two-letter fragments that pool states

**What the gold accepts, and what we claim.**
- Three files share the same totals, 24,336 / 16,762 / 14,064 / 11,811 / 8,941. File a labels them TX/MI/OK/NE/KS, file b TE/MI/OK/NE/KA, and file c Te/Mi/Ok/Ne/Ka. Only the totals are scored (`condition_cols` `[1]`).
- We claim the gold groups on a `state` value that merges several states.

**Official sources our doc cites (opened)**
- *NOAA "Storm Data Bulk Data Format"* (https://www.ncei.noaa.gov/pub/data/swdi/stormevents/csvfiles/Storm-Data-Bulk-csv-Format.pdf, p. 1): "state Ex: GEORGIA, WYOMING, COLORADO — The state name where the event occurred (no State ID's are included here; State Name is spelled out in ALL CAPS)."
  - Our quote is accurate and in context. It describes NCEI's own files, so the two-letter title-case values in BigQuery are a defect of the BigQuery copy.
  - Where NOAA does abbreviate, it uses real postal codes. p. 5, `tor_other_cz_state`: "Ex: KS, NE, OK".
- *Benchmark schema copy of storms_1980*: state = "The full text state name where the event occurred". The `state_fips_code` description points to "bigquery-public-data.census_fips_codes.states_2016", a BigQuery copy of the Census codes.
- *Census ANSI/FIPS state codes* (https://www.census.gov/library/reference/code-lists/ansi/ansi-codes-for-states.html, table "FIPS Codes for the States and District of Columbia", read with WebFetch because the table is in a collapsed section):
  - Tennessee 47 TN; Texas 48 TX.
  - Michigan 26 MI; Minnesota 27 MN; Mississippi 28 MS; Missouri 29 MO.
  - Nebraska 31 NE; Nevada 32 NV; New Hampshire 33 NH; New Jersey 34 NJ; New Mexico 35 NM; New York 36 NY.
  - Kansas 20 KS; Oklahoma 40 OK.

**More direct evidence: the benchmark's own files.** The shipped schema files contain sample rows. Within 1980–1995 they show one `state` value on rows from different states:
- `storms_1988.json` has "Mi" with FIPS 29 (FRANKLIN county, Missouri) and "Mi" with FIPS 26 (OTTAWA, Michigan), plus "Ne" with FIPS 36 (SENECA, New York).
- `storms_1985.json` has "Mi" with 28 (LAUDERDALE, Mississippi) and "Mi" with 29 (STE. GENEVIEVE, Missouri).
- `storms_1980.json` has "Mi" with 27 (Minnesota).
- "Te" does not appear in the 1980–95 samples. It appears with both 47 and 48 in `storms_1959.json`.

**Context (official, archived).** The NCEI Storm Events "Database Details" page, read from the Wayback capture of 2025-01-03 (https://web.archive.org/web/20250103054915/https://www.ncdc.noaa.gov/stormevents/details.jsp; the live page now redirects to the new home page): "From 1955 through 1992, only tornado, thunderstorm wind and hail events were keyed from the paper publications into digital data. From 1993 to 1995, only tornado, thunderstorm wind and hail events have been extracted from the Unformatted Text Files." This bears on what "storm events" means for 1980–95, not on the state question.

**The other side.**
- The BigQuery values look like abbreviations, and the question asks for abbreviations. The odd phrase "top 1000 states … each year" mirrors the gold SQL's `LIMIT 1000`, so the question was written from the SQL and the gold faithfully returns that SQL's output.
- No official source treats "Mi" as one state.

**Check it yourself**
- Current files — https://github.com/xlang-ai/Spider2/blob/01a4c67c1e3f6ab9032716b050a927abbb245f65/spider2-lite/evaluation_suite/gold/exec_result/bq419_a.csv (and `_b`, `_c`) show the same five totals under different labels.
- Gold SQL — https://github.com/xlang-ai/Spider2/blob/01a4c67c1e3f6ab9032716b050a927abbb245f65/spider2-lite/evaluation_suite/gold/sql/bq419.sql — `GROUP BY state` per year, then a sum.
- Old gold — https://github.com/xlang-ai/Spider2/blob/76b85e5d225fdae2c8f335a8f2eac30ee17d617c/spider2-lite/evaluation_suite/gold/exec_result/bq419.csv — Te/Mi/Ok/Ne/Ka with the same totals.
- Scoring line — …/spider2lite_eval.jsonl#L70.
- Sample rows:
  - https://github.com/xlang-ai/Spider2/blob/01a4c67c1e3f6ab9032716b050a927abbb245f65/spider2-lite/resource/databases/bigquery/noaa_data/bigquery-public-data.noaa_historic_severe_storms/storms_1988.json#L183-L293 — lines 183–188: "Mi"/29/FRANKLIN; 218–223: "Mi"/26/OTTAWA; 288–293: "Ne"/36/SENECA.
  - …/storms_1985.json#L253-L328 — "Mi"/28/LAUDERDALE and "Mi"/29/STE. GENEVIEVE.
  - …/storms_1980.json — I opened it in Chrome; it has the "Mi"/27 row and the "full text state name" description.
- Agent evidence (inferred):
  - `SELECT DISTINCT state, state_fips_code` over 1980–95 maps Te→47,48; Mi→26–29; Ne→31–36; Ka→20 only; Ok→40 only.
  - Mapping FIPS 47 and 48 together reproduces 24,336.

**Classification.**
- Visible in the benchmark files, plus Documented:
  1. The benchmark's sample rows show "Mi" and "Ne" on rows from different states inside 1980–95.
  2. The gold SQL (whose output was the old gold, now file c) groups on that raw value.
  3. The question asks for states, and NOAA defines the field as the full state name.
- Weakest link: that the "Te" total is Tennessee plus Texas, and the per-state recount, come from our agent's queries. The 1980–95 samples don't show "Te".

**Plain-language explanation.** In these BigQuery tables the "state" column holds two-letter title-case pieces of names, not states. The benchmark's own schema files show "Mi" on rows from Michigan, Mississippi and Missouri, and "Ne" on rows from Nebraska and New York. The gold SQL groups by that value, so its "Mi" and "Ne" totals add several states together, and file a then labels them MI and NE as if each were one state. NOAA's format and BigQuery's own column description both say the field is the full state name. That the top total "Te" is Tennessee plus Texas comes from our agent's queries.

**Errors in our doc.**
- No wrong numbers.
- Its pooling evidence is "our agent's queries" when the benchmark's own sample rows show it.
- "Its state_fips_code column points to the Census code table" really points to a BigQuery copy of it.

---

## bq120 — single SNAP office rows ranked as counties

**What the gold accepts, and what we claim.**
- Files a–c rank counties by total SNAP households, with Cook County, IL second at 480,564. File d ranks single rows: it has no Cook County and puts San Diego tenth (135,503).
- Only the ratio column is scored (`[[4],[4],[3],[4]]`).
- We claim file d ranks office rows, not counties.

**Official sources our doc cites (opened)**
- *USDA SNAP Data Tables*. fns.usda.gov refused Chrome access ("Permission denied", twice), so I read the same page at the mirror our doc cites, https://fns-prod.azureedge.us/pd/supplemental-nutrition-assistance-program-snap.
  - Under "Bi-Annual (January and July) State Project Area/County Level Participation and Issuance Data — FY 89 through July 2025 (.zip)": "Note: The January and July data is reported to FNA in May and Dec. respectively. Not all states report at the project area/county level."
  - The wording matches, but it is **out of context** in our doc. The note says some states report only statewide totals. It does not say counties are split into several office rows.
  - Our agent's queries show that missing-state gap in BigQuery: New York (1,625,767), Washington, Massachusetts, Oregon and Connecticut appear only as statewide rows. That is a caveat that touches all four files, not file d alone.
- *USDA's January 2017 file*. It is inside the .zip of spreadsheets. **Not downloaded, so not checked.**
  - The doc's "USDA's January 2017 file splits Cook County into 30 office rows that sum to exactly 480,564" really rests on the BigQuery copy. Our agent's query shows 30 GeoDesc rows for FIPS 17031 on 2017-01-01, 12 of them zero and 18 non-zero, summing to 480,564; the largest single office has 47,549.
- *Census county changes, 1990s* (https://www.census.gov/programs-surveys/geography/technical-documentation/county-changes/1990.html): "Dade County, Florida (12-025): Renamed as Miami-Dade County (12-086) effective July 22, 1997."
  - This supports the doc's Miami-Dade caveat, which affects all files. In BigQuery, Dade has 400,341 households under code 12025 (agent query).

**More direct evidence: the benchmark's own files.**
- The shipped schema for `snap_enrollment` defines GeoDesc as "Substate/Region with Program", FIPS as "County FIPS Designation" and SubCounty as "SubCounty Assigned Number". So a county can have several rows.
- Files a, b and c each show Cook (17031, 480,564) under a different office label: "1703135 IL EBT MID SOUTH", "1703100 IL EBT ILLINOIS" and "1703101 IL EBT COOK - NURSING HOME SERVICES". That only happens if the county has several rows.

**The other side.** The schema calls the rows "Substate/Region", and the question says "regions (counties)", so one could argue the gold ranks the table's regions. Against that, the parenthetical "(counties)", the word "total", and a ratio built on county-level ACS income counts all point to county totals.

**Check it yourself**
- Current files — https://github.com/xlang-ai/Spider2/blob/01a4c67c1e3f6ab9032716b050a927abbb245f65/spider2-lite/evaluation_suite/gold/exec_result/bq120_a.csv shows Cook second, with the label "MID SOUTH". …/bq120_b.csv labels it "ILLINOIS" and …/bq120_c.csv "COOK - NURSING HOME SERVICES". …/bq120_d.csv has no 17031 row and ends with "06073 … SAN DIEGO CO DSS, 135503".
- Gold SQL — https://github.com/xlang-ai/Spider2/blob/01a4c67c1e3f6ab9032716b050a927abbb245f65/spider2-lite/evaluation_suite/gold/sql/bq120.sql — joins ACS counties to single SNAP rows, `ORDER BY snap_2017_Jan.snap_total DESC LIMIT 10`, with no SUM. I opened it in Chrome.
- Old gold — https://github.com/xlang-ai/Spider2/blob/76b85e5d225fdae2c8f335a8f2eac30ee17d617c/spider2-lite/evaluation_suite/gold/exec_result/bq120.csv — the same ten counties as file d.
- Schema — https://github.com/xlang-ai/Spider2/blob/01a4c67c1e3f6ab9032716b050a927abbb245f65/spider2-lite/resource/databases/bigquery/sdoh/bigquery-public-data.sdoh_snap_enrollment/snap_enrollment.json
- Scoring line — …/spider2lite_eval.jsonl#L235.

**Classification.**
- Visible in the benchmark files:
  1. The schema says SNAP rows are sub-county units, and files a–c show three office labels for Cook.
  2. File d is the gold SQL's row ranking and omits the second-largest county.
  3. The question asks for counties by total households.
- The official USDA quote does not support the claim.
- Weakest link: the "regions" reading.

**Plain-language explanation.** The question asks for the 10 counties with the most SNAP households in total. Three accepted files put Cook County, Illinois second, but each shows a different office name for it, because the SNAP table splits Cook County into many sub-county office rows. The fourth file, which is what the published gold SQL returns, ranks those rows one by one, so Cook County disappears and San Diego takes tenth place. Both versions cannot be the top 10 counties. The USDA warning our doc quotes is about something else: some states report no county data at all.

**Errors in our doc.**
- The USDA quote is out of context.
- The "30 office rows" are in the BigQuery copy, not a checked USDA file, and 12 of the 30 rows are zero.
- "Ranking rows divides a whole county's low-income count by one office's households" describes the SQL's join, but no such row appears in file d. File d's visible defect is the missing Cook County and San Diego in its place.

---

## bq326 — a regional group counted as a country

**What the gold accepts, and what we claim.**
- File a accepts 64 and file b accepts 65. There is no gold SQL, and the old gold was 113.
- We claim 65 counts "Sub-Saharan Africa (excluding high income)" (code SSA).

**Official sources our doc cites (opened)**
- *World Bank API* (https://api.worldbank.org/v2/country/SSA?format=json): `"id":"SSA","iso2Code":"ZF","name":"Sub-Saharan Africa (excluding high income)","region":{"id":"NA","iso2code":"NA","value":"Aggregates"}` … `"incomeLevel":{"id":"NA","iso2code":"NA","value":"Aggregates"}`.
  - Accurate and in context.
- *World Bank Data Help Desk, "Aggregate API Queries"* (https://datahelpdesk.worldbank.org/knowledgebase/articles/898614-aggregate-api-queries): "Aggregates—by region, income level or lending group—are also available in the API. You can retrieve data for aggregates by using the appropriate code where you would otherwise specify a country."
  - The quote is accurate, but the context is API syntax. It shows aggregates fill the country slot in queries, which only loosely supports "shares the country column in World Bank tables".

**More direct official source.** None found that says anything about how file b was made.

**The other side.**
- World Bank data mix countries with other "economies" (for example Hong Kong SAR, Kosovo, West Bank and Gaza), so "how many countries" is fuzzy.
- One borderline economy, or a data revision between the gold's computation and today, could explain 64 vs 65 without any aggregate.

**Check it yourself**
- Current files — https://github.com/xlang-ai/Spider2/blob/01a4c67c1e3f6ab9032716b050a927abbb245f65/spider2-lite/evaluation_suite/gold/exec_result/bq326_a.csv shows "num_countries 64", and …/bq326_b.csv shows "country_count 65".
- Old gold — https://github.com/xlang-ai/Spider2/blob/76b85e5d225fdae2c8f335a8f2eac30ee17d617c/spider2-lite/evaluation_suite/gold/exec_result/bq326.csv shows "country_count 113".
- Scoring line — …/spider2lite_eval.jsonl#L351.
- No gold SQL.
- Agent evidence (inferred): on today's data SSA passes both tests (population +2.68%, health spending +2.10%). The 65-answer's exclusion list differs from the 64-answer's only by leaving SSA in.

**Classification.**
- Inferred, and weak:
  1. SSA is an aggregate (documented).
  2. One of our agent's answers reaches 65 by keeping SSA (inferred).
  3. Therefore file b's 65 did the same. No evidence supports this step.
- Weakest link: step 3. By the brief's default, the claim is close to Not supported.

**Plain-language explanation.** The World Bank does classify "Sub-Saharan Africa (excluding high income)" as an aggregate, and one of our agent's answers got 65 by leaving it in. But there is no gold SQL, the old gold was 113, and nothing shows how the benchmark's 65 was produced. A data revision or a different choice about territories could explain a difference of one. A skeptical reader should not accept "file b is wrong" on this evidence.

**Errors in our doc.**
- The quotes are accurate.
- Rating the case "Moderate" (and listing it among gold errors) overstates it; the doc's own caveat concedes the key gap.

---

## bq424 — long-term external debt summed over 51 years (file d)

**What the gold accepts, and what we claim.**
- Files a–c give each country's 2020 long-term external debt stock (China first, 1,103,089,536,703.9). File d sums the stock over all years (Brazil first, 9,316,572,339,231.4).
- We claim summing a stock over years double counts.
- Separately, the old gold and the gold SQL rank principal repayments (DT.AMT.DLXF.CD). That concerns no currently accepted file.

**Official sources our doc cites (opened)**
- *World Bank API indicator DT.AMT.DLXF.CD* (https://api.worldbank.org/v2/indicator/DT.AMT.DLXF.CD?format=json): name "Principal repayments on external debt, long-term (AMT, current US$)". sourceNote: "Principal repayments on long-term debt are actual amounts of principal (amortization) paid by the borrower in currency, goods, or services in the year specified."
  - Accurate.
- *World Bank API indicator DT.DOD.DLXF.CD* (https://api.worldbank.org/v2/indicator/DT.DOD.DLXF.CD?format=json): name "External debt stocks, long-term (DOD, current US$)". sourceNote: "Long-term debt is debt that has an original or extended maturity of more than one year. It has three components: public, publicly guaranteed, and private nonguaranteed debt."
  - Accurate.

**More direct official source.** The WDI metadata for DT.DOD.DLXF.CD (https://api.worldbank.org/v2/sources/2/series/DT.DOD.DLXF.CD/metadata?format=json):
- "Statistical concept and methodology": "End-of-period exchange rates are used for the compilation of stock figures (amount of debt outstanding), and projected debt service and annual average exchange rates are used for the flows."
- Topic: "Economic Policy & Debt: External debt: Debt outstanding". Periodicity: "Annual".
- For comparison, DT.AMT.DLXF.CD's topic is "… External debt: Amortization".
- So the World Bank documents that this series is a year-end outstanding amount (a stock), and repayments are a flow.
- No World Bank text I found says that a sum across years is invalid. That part is standard stock/flow accounting.

**The other side.**
- The question ("the total amount of long-term external debt") names no year, so a reader can argue for a sum over the table.
- The metadata's "Aggregationmethod: Sum" refers to adding countries into regional totals, not years, but a skeptic could misread it.
- Against file d: the original gold SQL ranks single values with no SUM, so even the original annotator did not sum years.

**Check it yourself**
- Current files — https://github.com/xlang-ai/Spider2/blob/01a4c67c1e3f6ab9032716b050a927abbb245f65/spider2-lite/evaluation_suite/gold/exec_result/bq424_b.csv shows "China, CHN, 2020, 1103089536703.9" first. …/bq424_d.csv shows "Brazil, 9316572339231.398" first.
- Gold SQL — https://github.com/xlang-ai/Spider2/blob/01a4c67c1e3f6ab9032716b050a927abbb245f65/spider2-lite/evaluation_suite/gold/sql/bq424.sql — `indicator_code = "DT.AMT.DLXF.CD"`, no SUM.
- Old gold — https://github.com/xlang-ai/Spider2/blob/76b85e5d225fdae2c8f335a8f2eac30ee17d617c/spider2-lite/evaluation_suite/gold/exec_result/bq424.csv — "India, 24207420537.1" first.
- Scoring line — …/spider2lite_eval.jsonl#L352.
- Agent evidence (inferred):
  - Summing DT.DOD.DLXF.CD over all years in `world_bank_wdi.indicators_data` reproduces file d exactly.
  - In `world_bank_intl_debt.international_debt` the DT.DOD.DLXF.CD rows exist (6,615) but every value is null. This is the likely reason the gold SQL used repayments.

**Classification.**
- Documented, plus Inferred:
  1. The World Bank defines the series as a stock, the end-of-year amount of debt outstanding (documented).
  2. Adding year-end stocks over 51 years counts debt that stays outstanding once per year (reasoning).
  3. "Total amount" therefore means one year's stock (interpretation).
- Weakest link: step 3, since the question names no year.

**Plain-language explanation.** Three accepted files give each country's debt owed in 2020. The fourth adds up each country's year-end debt for about 51 years, so a loan that stays unpaid for ten years is counted ten times. The World Bank documents that this series is the amount of debt outstanding at year-end, a stock. It never says that summing it across years is wrong, though that follows from what a stock is. Because the question names no year, a skeptic can defend file d as a literal "total". Our doc's own lenient view accepts it.

**Errors in our doc.**
- The quotes are accurate.
- The double-counting statement is presented like a fact; it is our reasoning, and the doc should cite the WDI methodology sentence for the stock definition.

---

## bq376 — neighborhoods with crime, listed with zero crimes

**What the gold accepts, and what we claim.**
- File a lists all 117 neighborhoods, every one with 0 crime incidents and 55 with 0 stations. File b is the old 11-row gold.
- Only station counts are scored (`[1]`).
- We claim file a breaks the question's filter, and that file b comes from tables outside the question's database.

**Official source our doc cites (opened).** *DataSF metadata for dataset tmnf-yvry* (https://data.sf.gov/api/views/tmnf-yvry.json; the human page on data.sfgov.org refused Chrome access):
- `"name" : "Police Department Incident Reports: Historical 2003 to May 2018"`.
- Its Date column runs from "2003-01-01" to "2018-05-15".
- The PdId column has 2,071,736 non-null values, and every row has a point location ("location", 0 nulls).
- "Publishing frequency": "Not updated (historical only)".
- Our doc's "2003 to May 2018" is accurate. The doc implies DataSF is the BigQuery table's source; DataSF does not mention BigQuery.
  - The link is a strong inference: the BigQuery table's columns copy DataSF's. For example, `pdid` is described as "Unique Identifier for use in update and insert operations" in both.

**Benchmark files.**
- The question's database is `san_francisco_plus`. It includes `san_francisco_sfpd_incidents.sfpd_incidents` (with latitude/longitude), `san_francisco_neighborhoods.boundaries` (polygons) and `san_francisco_bikeshare.bikeshare_station_info`.
- The gold SQL instead reads `bigquery-public-data.san_francisco.bikeshare_stations` and `…san_francisco.sfpd_incidents`. These appear only under the separate `san_francisco` database folder.
- That older station table is the 2013-era Bay Area Bike Share list. Its `landmark` column is described as "City (San Francisco, Redwood City, Palo Alto, Mountain View, San Jose)".

**The other side.** None found. No source supports zero incidents in every neighborhood. File a is most likely the output of a failed join.

**Check it yourself**
- File a — https://github.com/xlang-ai/Spider2/blob/01a4c67c1e3f6ab9032716b050a927abbb245f65/spider2-lite/evaluation_suite/gold/exec_result/bq376_a.csv — 117 rows. Every NUM_CRIME_INCIDENTS is 0, and 55 rows also have 0 stations (for example "Apparel City,0,0").
- File b — …/bq376_b.csv — 11 rows, from "Rincon Hill,3,8312" to "South of Market,9,287692".
- Gold SQL — https://github.com/xlang-ai/Spider2/blob/01a4c67c1e3f6ab9032716b050a927abbb245f65/spider2-lite/evaluation_suite/gold/sql/bq376.sql
- Old gold — https://github.com/xlang-ai/Spider2/blob/76b85e5d225fdae2c8f335a8f2eac30ee17d617c/spider2-lite/evaluation_suite/gold/exec_result/bq376.csv — identical to b; the update renamed it with no changes.
- Database folders:
  - https://github.com/xlang-ai/Spider2/tree/01a4c67c1e3f6ab9032716b050a927abbb245f65/spider2-lite/resource/databases/bigquery/san_francisco_plus — no `san_francisco.*` tables.
  - https://github.com/xlang-ai/Spider2/blob/01a4c67c1e3f6ab9032716b050a927abbb245f65/spider2-lite/resource/databases/bigquery/san_francisco/bigquery-public-data.san_francisco/bikeshare_stations.json
- Question and scoring lines: spider2-lite.jsonl#L147 and spider2lite_eval.jsonl#L147.
- Agent evidence (inferred):
  - Spatial joins in the question's database give 62 neighborhoods, each with at least 2,168 incidents (Lake Street).
  - All 62 station counts in the logs (a 50-row preview plus a 12-row second page) equal file a's 62 non-zero rows, including South of Market 30.

**Classification.** Visible in the benchmark files:
1. The question requires at least one station and at least one crime.
2. File a's rows all have 0 crimes, and 55 have 0 stations.
3. Because the scorer compares the whole station-count column, a correct 62-row answer cannot match file a's 117 values. File b can only be reproduced from tables outside the question's database.

Weakest link: none for the contradiction.

**Plain-language explanation.** The question asks only for neighborhoods that have at least one bike station and at least one crime incident. Accepted file a lists all 117 neighborhoods, every one with zero crimes, and 55 with zero stations as well, so most of its rows break the question's own rule. The scorer compares the whole column of station counts, so a correct answer of 62 neighborhoods can never match it. The other accepted file comes from older tables outside the question's database. DataSF's source data hold about 2.07 million located police reports from 2003 to May 2018, so zero crimes everywhere is not believable.

**Errors in our doc.**
- "DataSF lists the source as …" overstates what DataSF says; the BigQuery link is inferred.
- "File b itself counts 287,692 incidents in South of Market" shows incidents exist in the older table, not in the question's table. Our agent's 62-row results show the latter (South of Market 277,603).
- Otherwise accurate.

---

## Pages that could not be opened or checked

- **fns.usda.gov**: Chrome said "Permission denied" twice, including after the coordinator's note that permissions were allowed. I read the identical page via the fns-prod.azureedge.us mirror our doc cites.
- **USDA January 2017 project-area spreadsheet**: it sits inside a .zip and was not downloaded, so the "30 office rows" claim is unchecked against USDA. It is checked only against the BigQuery copy, through our agent's traces.
- **data.sfgov.org** (DataSF human page): permission denied. I used DataSF's metadata API on data.sf.gov.
- **crashstats.nhtsa.dot.gov/Api/Public/ViewPublication/812315** (the FARS manual linked from the BigQuery schema): the page says the publication is unavailable. I used the April 2026 Analytical User's Manual from ROSA P.
- **2015 FARS/GES coding manual** (static.nhtsa.gov): too large for WebFetch (over 10 MB). I verified PDF pages 46, 755 and 767 visually in Chrome's PDF viewer, and took page text and printed page numbers from an earlier local text extract of the same file (cover: DOT HS 812 296, 1,076 pages).
- **NCEI "Database Details" page**: the old URL redirects to the new home page, and the new `/details/` path returns 404. I quoted the Wayback capture of 2025-01-03.
- **databank.worldbank.org metadata glossary**: 404. I used the World Bank API metadata endpoints instead.
- **Searches**: one Bing search hit a CAPTCHA, which I did not solve, and DuckDuckGo was permission-denied. I found the documents through direct URLs and a different search.
- **PDF copies**: WebFetch automatically cached the CMS, NOAA and FARS PDFs in this session's tool-results folder. I extracted their text with `pdftotext` into the scratchpad (`chrome_check/fars_aum/`, `chrome_check/noaa/`). Nothing else was downloaded.
