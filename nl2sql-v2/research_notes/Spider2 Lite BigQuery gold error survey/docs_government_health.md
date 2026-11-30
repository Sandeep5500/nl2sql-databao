# Spider 2.0-Lite BigQuery gold audit: official documentation for government, health and economics questions (bq019, bq108, bq120, bq326, bq169 and secondary questions)

Scope and method: as of 2026-11-19. For each question I read our audit (verdicts.json, second_check.json), the packet, the question, the gold files, the scoring line, the Snow twin and the git history of the Spider2 submodule (read-only). Then I opened official documentation. No query was run against BigQuery, Snowflake or any other cloud database. I downloaded some public files over plain HTTPS: the FNS SNAP zip, and the NHTSA, CMS, CDC and NBER PDFs. I parsed them locally in the scratchpad.

Scoring background used throughout: an answer passes if it matches any one accepted file. Each gold column listed in condition_cols (all columns when the list is empty) must equal some answer column as a whole vector, with numbers within 0.01. Extra answer columns are ignored.

Notation: "Lite" means `Spider2/spider2-lite/evaluation_suite/gold/`. "Snow" means `Spider2/spider2-snow/evaluation_suite/gold/`. "Pre-rewrite" means the file as it was before Lite commit 5fa8a517 (2025-11-02) or Snow commit 575a7a4f (2025-10-29). Lane k1-k4 traces are in `results/bq17/bigquery_passk_nov2026_17/lane_k{1..4}/traces/`.

## bq019 (cms_data): does grouping by city name alone pool different cities?

### Takeaway
Yes. The benchmark's own files prove that file d's third "city", SPRINGFIELD (3,540 discharges), adds up Springfields from at least two states. CMS documents city and state as separate fields, and the Census Bureau defines a place as lying within a single state. The one thing against us is that the maintainers knew about the Springfield answer from a March 2025 GitHub issue and still added it as an accepted file in Nov 2025. **Rating: strong.** The pooling follows by arithmetic from the gold's own files, and no official definition makes a multi-state "Springfield" a city.

### Cited Findings
- **Question.** It asks for the DRG with the most discharges in the 2014 CMS inpatient data, and "among the top three cities with the most discharges for that DRG definition, what are their respective weighted average total payments (weighted by total discharges)". — [spider2-lite.jsonl](/Users/deepikapalagani/Documents/nl2sql-databao/Spider2/spider2-lite/spider2-lite.jsonl)
- **Scoring.** condition_cols `[[4],[4],[3],[2]]`, ignore_order true. Only the payment column of each file is compared. — [spider2lite_eval.jsonl](/Users/deepikapalagani/Documents/nl2sql-databao/Spider2/spider2-lite/evaluation_suite/gold/spider2lite_eval.jsonl)
- **Gold files.**
  - Files a-c all list NEW YORK NY, BOSTON MA and BALTIMORE MD, with payments 21,656.26, 18,323.85 and 23,055.97. File b rounds the payments to whole dollars and has a rank column instead of discharges.
  - File a also gives the discharges: 6,346, 3,957 and 3,176.
  - File d has no state column: NEW YORK 6,346 (21,656.258430507405), BOSTON 3,957 (18,323.85317159464), SPRINGFIELD 3,540 (15,290.641242937852).
  - Sources: [bq019_a.csv](/Users/deepikapalagani/Documents/nl2sql-databao/Spider2/spider2-lite/evaluation_suite/gold/exec_result/bq019_a.csv), [bq019_d.csv](/Users/deepikapalagani/Documents/nl2sql-databao/Spider2/spider2-lite/evaluation_suite/gold/exec_result/bq019_d.csv)
- **Audit claim.** File d groups by city name alone, so its SPRINGFIELD pools Springfields in several states. All four lanes grouped by provider_city only (k1 q2: NEW YORK 6346, BOSTON 3957, SPRINGFIELD 3540, BALTIMORE 3176) and matched only file d. The second check confirmed this. — [verdicts.json](</Users/deepikapalagani/Documents/nl2sql-databao/nl2sql-v2/research_notes/Spider2 Lite BigQuery full label audit/verdicts.json>); [second_check.json](</Users/deepikapalagani/Documents/nl2sql-databao/nl2sql-v2/research_notes/Spider2 Lite BigQuery full label audit/second_check.json>)
- **Decisive arithmetic.**
  - Files a-c group by city and state. Files a and c give New York and Boston payments equal to file d's to 15 digits, and file a's discharges (6,346 and 3,957) also equal file d's, so they come from the same data.
  - Their third place is Baltimore MD, at 3,176 discharges in file a. A single-state Springfield with more than 3,176 discharges would have outranked Baltimore.
  - So file d's 3,540 must be a sum over at least two states' Springfields. File d's 15,290.64 is then a payment average that mixes hospitals across those states.
  - Sources: [bq019_a.csv](/Users/deepikapalagani/Documents/nl2sql-databao/Spider2/spider2-lite/evaluation_suite/gold/exec_result/bq019_a.csv); [bq019_d.csv](/Users/deepikapalagani/Documents/nl2sql-databao/Spider2/spider2-lite/evaluation_suite/gold/exec_result/bq019_d.csv)
- **CMS data dictionary: city and state are separate fields.** "Rendering Provider City — Rndrng_Prvdr_City — The city in which the provider is physically located." and "Rendering Provider State Abbreviation — Rndrng_Prvdr_State_Abrvtn — The state abbreviation for the state in which the provider is physically located." — [CMS, Medicare Inpatient Hospital - by Provider and Service Data Dictionary (RY22)](https://data.cms.gov/sites/default/files/2022-07/MUP_INP_RY22_20220722_DD_PrvSrvc.pdf)
- **CMS methodology: CMS's own geography is by state.** The detailed file is "aggregated to the following: a) Medicare Provider CMS Certification Number (CCN), and b) Medicare Severity Diagnosis Related Group (MS-DRG)". The geography summary is "organized by MS-DRG in the national table and organized by MS-DRG and Provider State in the state table". — [CMS, Inpatient PUF Methodological Overview, May 2024](https://data.cms.gov/sites/default/files/2024-06/MUP_INP_RY24_20240523_Methodology_508.pdf)
- **Census definition of a place.** "Places always are within a single state or equivalent entity, but may extend across county and county subdivision boundaries." (quoted from the page as fetched) — [U.S. Census Bureau, Geography Program Glossary](https://www.census.gov/programs-surveys/geography/about/glossary.html)
- **Gold SQL.** There is none, in Lite or in Snow. — [Lite gold/sql directory](/Users/deepikapalagani/Documents/nl2sql-databao/Spider2/spider2-lite/evaluation_suite/gold/sql)
- **Pre-rewrite gold.**
  - The original Dec 12, 2024 file (Lite commit ef559e1c; Snow 9615ebfb) was one file identical to today's file b: city + state, Baltimore MD third. It was scored on condition_cols `[4]`.
  - The Nov 2025 rewrite added a, c and d.
  - Source: `git -C Spider2 show 5fa8a517^:spider2-lite/evaluation_suite/gold/exec_result/bq019.csv`, in [Spider2 submodule](/Users/deepikapalagani/Documents/nl2sql-databao/Spider2)
- **Snow twin.** sf_bq019_a-d are byte-identical to Lite a-d, including the Springfield file d, and have the same condition_cols. — [Snow exec_result](/Users/deepikapalagani/Documents/nl2sql-databao/Spider2/spider2-snow/evaluation_suite/gold/exec_result)
- **Outside discussion: GitHub issue #68 "sf_bq019 exec_result" (opened 2025-03-10, still open).**
  - The reporter's answer was "SPRINGFIELD,3540,15290.641242937852".
  - A repository collaborator replied on 2025-03-11 with the city + state result (Baltimore MD third) and wrote "We have updated the question to remove ambiguty."
  - Read via the GitHub API. — [xlang-ai/Spider2 issue #68](https://github.com/xlang-ai/Spider2/issues/68)
- **Question history after that issue.**
  - Commit de4e5ab4 ("update bq019", 2025-03-11) reworded the question to "identify the top three cities with the most discharges ... (where the average is weighted by the number of discharges in each city)". That wording still does not mention state.
  - Commit b92f19e7 ("fix bq363", 2025-08-05) restored the earlier wording.
  - File d was added on 2025-11-02.
  - Source: `git -C Spider2 log -- spider2-lite/spider2-lite.jsonl` and `git show <commit>:spider2-lite/spider2-lite.jsonl`, in [Spider2 submodule](/Users/deepikapalagani/Documents/nl2sql-databao/Spider2)

### Inferences
- The maintainers saw a Springfield answer in March 2025 and accepted it as file d in Nov 2025. That suggests they chose to treat the raw provider_city value as "a city". A critic could call this a deliberate second reading rather than an error. Our answer is that a value covering hospitals in several states is not one of "the top three cities".
- The CMS dictionary does not warn that city names repeat across states. The pooling argument therefore rests on the arithmetic and the Census definition, not on a CMS statement.

### Gaps
- I did not list which states' Springfields make up the 3,540. That needs a data query, which was out of bounds. The CMS public download for FY2014 inpatient data could show it.

## bq108 (nhtsa_traffic_fatalities): does person_number alone identify a person?

### Takeaway
No. The official NHTSA coding manual for 2015, the data year of this question, says persons are numbered from 001 within each vehicle, and non-motorists are numbered separately. "COUNT(DISTINCT person_number)" therefore undercounts the people in a crash. Both accepted files (16.32 and 15.38) are built on that undercount. **Rating: strong.** The manual for the exact data year states the rule, and a trace shows two fatal people merged under one number. The corrected percentage was never computed.

### Cited Findings
- **Question.** It asks, for Jan-Aug 2015 accidents "that ... involved more than one distinct person, what percentage of these accidents had more than one individual with a severe injury (injury severity = 4)". — [spider2-lite.jsonl](/Users/deepikapalagani/Documents/nl2sql-databao/Spider2/spider2-lite/spider2-lite.jsonl)
- **Scoring and files.**
  - Scoring: condition_cols `[]`, ignore_order true.
  - File a = 16.32 and file b = 15.38. The Snow files are byte-identical.
  - Sources: [bq108_a.csv](/Users/deepikapalagani/Documents/nl2sql-databao/Spider2/spider2-lite/evaluation_suite/gold/exec_result/bq108_a.csv); [bq108_b.csv](/Users/deepikapalagani/Documents/nl2sql-databao/Spider2/spider2-lite/evaluation_suite/gold/exec_result/bq108_b.csv); [spider2lite_eval.jsonl](/Users/deepikapalagani/Documents/nl2sql-databao/Spider2/spider2-lite/evaluation_suite/gold/spider2lite_eval.jsonl)
- **Decisive numbers from our traces.**
  - File a = 1,401 / 8,584 = 16.32% (k1 q2): multi-fatality crashes counted by rows. File b = 1,320 / 8,584 = 15.38% (k4 q3): counted by distinct fatal person numbers.
  - 8,584 is the number of Jan-Aug crashes with more than one distinct person_number, out of 20,923 Jan-Aug crashes (k1 q3).
  - Crash 42-420702 has two fatal person rows (k3 q1) but only one distinct fatal person_number (k4 q1).
  - I checked the arithmetic: 1401/8584 = 0.16321 and 1320/8584 = 0.15377.
  - Source: [verdicts.json](</Users/deepikapalagani/Documents/nl2sql-databao/nl2sql-v2/research_notes/Spider2 Lite BigQuery full label audit/verdicts.json>)
- **Official numbering rule, 2015 manual, general instructions (printed p. 14).** ".32 For each vehicle, persons are numbered consecutively beginning with “001.” Order is not important. The driver does not have to be “001.”" and ".33 Persons not in motor vehicles are numbered consecutively beginning with “01.” Order is not important." — [NHTSA, 2015 FARS/NASS GES Coding and Validation Manual, DOT HS 812 296 (July 2016)](https://static.nhtsa.gov/nhtsa/downloads/GES/GES15/2015%20FARS%20GES%20Coding%20and%20Validation%20Manual.pdf)
- **Element P4/NM3 "PERSON NUMBER", SAS name Person.PER_NO (printed p. 723).**
  - "Definition: This element identifies a number for the motor vehicle occupant in consecutive order for the vehicle they occupied."
  - "Person Level (Motor Vehicle Occupant) must be numbered consecutively beginning with “001” for each motor vehicle occupant. ... Person Level (Not a Motor Vehicle Occupant) must be numbered consecutively beginning with “001” for persons not in motor vehicles."
  - Source: [DOT HS 812 296](https://static.nhtsa.gov/nhtsa/downloads/GES/GES15/2015%20FARS%20GES%20Coding%20and%20Validation%20Manual.pdf)
- **Consistency check under element V3 (printed p. 203).** "(CSI6) For each VEHICLE NUMBER, PERSON NUMBERS must be consecutive, beginning with 001 and with no gaps." A neighbouring check applies when "VEHICLE NUMBER at the Person Level is greater than 000". — [DOT HS 812 296](https://static.nhtsa.gov/nhtsa/downloads/GES/GES15/2015%20FARS%20GES%20Coding%20and%20Validation%20Manual.pdf)
- **Injury severity codes (printed p. 735).** "3 Suspected Serious Injury (A)" and "4 Fatal Injury (K)". Code 4 is fatal, not "severe". — [DOT HS 812 296](https://static.nhtsa.gov/nhtsa/downloads/GES/GES15/2015%20FARS%20GES%20Coding%20and%20Validation%20Manual.pdf)
- **The audit's citation checks out.** The 2010 manual (publication 811 530) carries the same ".32" and ".33" text. Its title page reads "2010 Fatality Analysis Reporting System (FARS) Coding and Validation Manual". — [NHTSA publication 811530](https://crashstats.nhtsa.dot.gov/Api/Public/ViewPublication/811530)
- **What the agent was shown.** The schema the lanes saw describes person_number as "used in conjunction with the ST_CASE data element (and sometimes the VEH_NO data element) to merge information from person level data files". — [lane_k1 trace bq108.json](/Users/deepikapalagani/Documents/nl2sql-databao/results/bq17/bigquery_passk_nov2026_17/lane_k1/traces/bq108.json)
- **The benchmark's own document for sibling bq067.** It says "person_2016 - one record per person". — [nhtsa_traffic_fatalities.md](/Users/deepikapalagani/Documents/nl2sql-databao/Spider2/spider2-lite/resource/documents/nhtsa_traffic_fatalities.md)
- **Gold SQL.** There is none, in Lite or in Snow.
- **Pre-rewrite gold.** It was "0.62931034482758619" (Nov 10, 2024, f8be2c66). Commit c0ddf3d8 (2025-02-13, "gold answer small change for percentage") added a percent copy, 62.931034482758619. That pair was scored with condition_cols `[]`, ignore_order false. It matches neither current file, and nothing documents its method. Snow had the same pair. — `git -C Spider2 show 5fa8a517^:spider2-lite/evaluation_suite/gold/exec_result/bq108_a.csv`, in [Spider2 submodule](/Users/deepikapalagani/Documents/nl2sql-databao/Spider2)
- **Snow twin.** Current sf_bq108_a/b (16.32, 15.38) are identical to Lite. — [Snow exec_result](/Users/deepikapalagani/Documents/nl2sql-databao/Spider2/spider2-snow/evaluation_suite/gold/exec_result)

### Inferences
- **Why the filter drops real multi-person crashes.** Take a crash between two single-occupant vehicles. Both drivers are person 001, so COUNT(DISTINCT person_number) = 1, and the crash is excluded although two people were involved. The same holds for a driver (001) and a pedestrian (001). The key that identifies a person within a crash is (vehicle_number, person_number), with non-motorists under vehicle 000. That last point is my inference from checks CSI5 and CSI6.
- **Both files are affected.** File b also merges fatalities that share a number. File a counts fatal rows correctly but uses the undercounted denominator, so both are wrong in substance.
- **The question's wording is loose.** It calls code 4 "severe injury", but the manual calls it "Fatal Injury (K)". The explicit "= 4" settles which code is meant.

### Gaps
- **Corrected value unknown.** Nobody computed the share with persons keyed by (vehicle_number, person_number). The second check's figure of about 10% is an estimate by analogy with bq067, not a measurement.
- **Analytical User's Manual not opened.** I could not open the FARS Analytical User's Manual 1975-2015 (DOT HS 812 315), the source of the schema text. Both crashstats links (812315 and 813706) returned "Sorry, it seems like we do not have this publication or it is currently unavailable".
- **No outside discussion found.** Nothing turned up for bq108 or sf_bq108.

## bq120 (sdoh): are SNAP rows per office or per county?

### Takeaway
Per office ("Substate/Region"). The official FNS January 2017 file splits Cook County, IL (FIPS 17031) into 30 office rows that sum to exactly 480,564 households, the figure in files a-c. File d ranks single rows, so it drops Cook, the second-largest county, and puts San Diego tenth. File d is also the original Dec 2024 gold and what the stale gold SQL produces. **Rating: strong.** Official FNS data confirm that a "top 10 counties by total" list without Cook is wrong.

A new caveat weakens the claim that files a-c are fully right. The SNAP table codes Miami-Dade under its pre-1997 FIPS code 12025 (400,341 households). It therefore drops out of every accepted file, file d included.

### Cited Findings
- **Question.** "Identify the top 10 regions (counties) with the highest total number of SNAP-participating households", using SNAP data from 2017-01-01 and ACS 2017 5-year county data, then compute the ratio of households under $20,000 to SNAP households. — [spider2-lite.jsonl](/Users/deepikapalagani/Documents/nl2sql-databao/Spider2/spider2-lite/spider2-lite.jsonl)
- **Scoring.** condition_cols `[[4],[4],[3],[4]]`: only the ratio column of each file. ignore_order is true. — [spider2lite_eval.jsonl](/Users/deepikapalagani/Documents/nl2sql-databao/Spider2/spider2-lite/evaluation_suite/gold/spider2lite_eval.jsonl)
- **Gold files.**
  - Files a-c rank county totals: Los Angeles 533,894 (ratio 1.0052), Cook 17031 480,564 (0.7156), Harris, Philadelphia, Wayne, Maricopa, Clark, San Bernardino, Dallas, Broward 142,995 (0.7821).
  - File d drops Cook and adds San Diego 06073 135,503 (1.0222), with ratios rounded to 4 decimals.
  - Sources: [bq120_a.csv](/Users/deepikapalagani/Documents/nl2sql-databao/Spider2/spider2-lite/evaluation_suite/gold/exec_result/bq120_a.csv); [bq120_d.csv](/Users/deepikapalagani/Documents/nl2sql-databao/Spider2/spider2-lite/evaluation_suite/gold/exec_result/bq120_d.csv)
- **Audit claim.** File d ranks single office rows, so it omits Cook, which has 30 rows totalling 480,564. Lanes 0, 1 and 3 sum by FIPS and match file a; lane 2 did not sum and matched only file d. Audit confidence high; the second check confirmed. — [verdicts.json](</Users/deepikapalagani/Documents/nl2sql-databao/nl2sql-v2/research_notes/Spider2 Lite BigQuery full label audit/verdicts.json>); [second_check.json](</Users/deepikapalagani/Documents/nl2sql-databao/nl2sql-v2/research_notes/Spider2 Lite BigQuery full label audit/second_check.json>)
- **Official FNS source page.**
  - It lists "Bi-Annual (January and July) State Project Area/County Level Participation and Issuance Data — FY 89 through July 2025 (.zip)".
  - It notes "Not all states report at the project area/county level." and "Page updated: November 19, 2026".
  - I fetched the CDN mirror because www.fns.usda.gov returned 403 to the fetch tool. — [USDA FNS, SNAP Data Tables](https://fns-prod.azureedge.us/pd/supplemental-nutrition-assistance-program-snap)
- **Official FNS file "Jan 2017.xls".**
  - The file is headed "NATIONAL DATA BANK VERSION 8.2 - PUBLIC USE", dated 02/27/2018. Its first column is "Substate/Region" and its household column "Calc: SNAP Total PA and Non-PA Households".
  - FIPS 17031 has 30 rows summing to exactly 480,564, with 12 zero rows. Examples: "1703111 IL EBT COOK - NORTHERN" 47,549; "1703130 IL EBT COOK - SOUTH SUBURBAN" 46,290; "1703118 IL EBT COOK - WEST SUBURBAN" 43,851.
  - Los Angeles ("0603720 CA EBT LOS ANGELES COUNTY DPSS") is a single row of 533,894. San Diego is 135,503.
  - 97 of 2,549 FIPS codes have more than one row.
  - Source: [FNS zip snap-zip-fns388a-2.zip](https://fns-prod.azureedge.us/sites/default/files/resource-files/snap-zip-fns388a-2.zip), parsed locally.
- **The BigQuery table reuses the FNS labels.** The lanes' schema describes GeoDesc as "Substate/Region with Program", FIPS as "County FIPS Designation", SubCounty as "SubCounty Assigned Number", and SNAP_All_Participation_Households as "Calc: SNAP Total PA and Non-PA Households". — [lane_k1 trace bq120.json](/Users/deepikapalagani/Documents/nl2sql-databao/results/bq17/bigquery_passk_nov2026_17/lane_k1/traces/bq120.json)
- **Gold SQL (Lite only).** It joins `county_2017_5yr.geo_id = snap_enrollment.FIPS` for `Date = '2017-01-01'` without summing, then `ORDER BY snap_total DESC LIMIT 10`. That ranks office rows. — [bq120.sql](/Users/deepikapalagani/Documents/nl2sql-databao/Spider2/spider2-lite/evaluation_suite/gold/sql/bq120.sql)
- **Pre-rewrite gold.**
  - The Dec 12, 2024 single file, in Lite and Snow alike, is exactly file d's ten counties (San Diego tenth, no Cook) with full-precision ratios. It was scored on `[0, 3]`, ignore_order false.
  - The Nov 2025 rewrite added the three county-total files and kept the per-row answer as d.
  - Source: `git -C Spider2 show 5fa8a517^:spider2-lite/evaluation_suite/gold/exec_result/bq120.csv`, in [Spider2 submodule](/Users/deepikapalagani/Documents/nl2sql-databao/Spider2)
- **Snow twin.** sf_bq120_a-d are byte-identical to Lite. There is no Snow gold SQL. — [Snow exec_result](/Users/deepikapalagani/Documents/nl2sql-databao/Spider2/spider2-snow/evaluation_suite/gold/exec_result)
- **New caveat: Miami-Dade.**
  - The FNS file and the BigQuery table both carry "1202501 FL EBT DADE CO DFS" under FIPS 12025 with 400,341 households. The lanes saw this row in k1 q2 and k2 q1.
  - The Census Bureau lists "Miami-Dade County, Florida (12-086): Renamed from Dade County (12-025) effective July 22, 1997." (quoted from the page as fetched).
  - Sources: [FNS zip](https://fns-prod.azureedge.us/sites/default/files/resource-files/snap-zip-fns388a-2.zip); [lane_k2 trace bq120.json](/Users/deepikapalagani/Documents/nl2sql-databao/results/bq17/bigquery_passk_nov2026_17/lane_k2/traces/bq120.json); [Census, county changes 1990s](https://www.census.gov/programs-surveys/geography/technical-documentation/county-changes/1990.html)
- **Statewide rows.** Statewide rows such as "3600002 NY EBT NEW YORK STATE" (FIPS 36000, 1,625,767 households) and the WA, MA, CT and OR rows are not counties. A FIPS join to the county table drops them. This fits the FNS note that not all states report at county level. — [FNS zip](https://fns-prod.azureedge.us/sites/default/files/resource-files/snap-zip-fns388a-2.zip)

### Inferences
- **The per-row method is incoherent for multi-office counties.** It divides a whole county's ACS low-income count by one office's households. For Cook's largest office row that would be 343,886 / 47,549 ≈ 7.2, a meaningless "ratio". Summing by FIPS is the only reading under which "total number ... (counties)" makes sense.
- **Miami-Dade.** ACS tables use the current code 12086, so 12025 cannot join (an inference; I did not query the ACS table). By FNS county totals Miami-Dade would rank third, after Los Angeles and Cook, and push Broward out of the top 10. That does not rescue file d, which also lacks Miami-Dade. But it means the "right" label of lanes 0, 1 and 3 rests on the inner-join convention that every file uses.

### Gaps
- **Not verified:** the geo_id used for Miami-Dade in `census_bureau_acs.county_2017_5yr`, which would need a query.
- **No outside discussion** found for bq120 or sf_bq120.

## bq326 (world_bank): do World Bank tables mix aggregates with countries, so that 65 includes an aggregate?

### Takeaway
Yes, World Bank tables put aggregates (regions, income groups) in the same code space as countries. The World Bank's own metadata classifies "Sub-Saharan Africa (excluding high income)" (SSA) as an aggregate. That supports reading lane 2's 65 as 64 countries plus SSA. **Rating: moderate.** The classification is official and 64 was reproduced two independent ways, but nothing documents how file b's 65 was made.

### Cited Findings
- **Question.** "how many countries experienced an increase of more than 1% from the previous year to 2018 in both their total population and per capita current health expenditure (PPP)?" — [spider2-lite.jsonl](/Users/deepikapalagani/Documents/nl2sql-databao/Spider2/spider2-lite/spider2-lite.jsonl)
- **Gold files.** File a = 64 and file b = 65, with condition_cols `[]`. The Snow files are byte-identical. — [bq326_a.csv](/Users/deepikapalagani/Documents/nl2sql-databao/Spider2/spider2-lite/evaluation_suite/gold/exec_result/bq326_a.csv); [bq326_b.csv](/Users/deepikapalagani/Documents/nl2sql-databao/Spider2/spider2-lite/evaluation_suite/gold/exec_result/bq326_b.csv)
- **Audit claim and numbers.**
  - 76 economies pass both >1% tests (lane 2 q26; lane 3 lists them). 12 of them are aggregates: EAR, IBT, LMC, LMY, MIC, PSS, SAS, SSA, SSF, TSA, TSS, WLD.
  - Lanes 0 and 3 independently list the same 64 codes. Lane 0 used an explicit aggregate list; lane 3 used `income_group IS NOT NULL`.
  - Lane 2's 40-code exclusion list misses SSA (population +2.68%, health spending +2.10%), giving 65.
  - Source: [verdicts.json](</Users/deepikapalagani/Documents/nl2sql-databao/nl2sql-v2/research_notes/Spider2 Lite BigQuery full label audit/verdicts.json>)
- **World Bank metadata for SSA.** `"id": "SSA"`, `"name": "Sub-Saharan Africa (excluding high income)"`, `"region": {"id":"NA","iso2code":"NA","value":"Aggregates"}`, `"incomeLevel": {"id":"NA","iso2code":"NA","value":"Aggregates"}`, `"lendingType": {...,"value":"Aggregates"}`. Fetched as a public metadata page; no account needed. — [World Bank API, country/SSA](https://api.worldbank.org/v2/country/SSA?format=json)
- **World Bank Help Desk on classification.**
  - "all 189 World Bank member countries, along with 28 others with populations of more than 30,000 are classified" (217 economies).
  - Regions have "two main variants: one which includes all economies, and one which excludes high-income economies." SSA is the second kind.
  - Quoted from the page as fetched. — [World Bank Data Help Desk, How does the World Bank classify countries?](https://datahelpdesk.worldbank.org/knowledgebase/articles/378834-how-does-the-world-bank-classify-countries)
- **World Bank Help Desk on aggregates.** "Aggregates—by region, income level or lending group—are also available in the API." and "You can retrieve data for aggregates by using the appropriate code where you would otherwise specify a country." Quoted from the page as fetched. — [World Bank Data Help Desk, Aggregate API Queries](https://datahelpdesk.worldbank.org/knowledgebase/articles/898614-aggregate-api-queries)
- **The health indicator.** The BigQuery table lists "Current health expenditure per capita, PPP (current international $)" as SH.XPD.CHEX.PP.CD. Lane 4's indicator search matched 17 rows but displayed only 12 ("[showing 12 of 17 rows]"). Among those 12, SH.XPD.CHEX.PP.CD is the only per-capita PPP current health expenditure indicator; the other 5 were not shown. — [lane_k4 trace bq326.json](/Users/deepikapalagani/Documents/nl2sql-databao/results/bq17/bigquery_passk_nov2026_17/lane_k4/traces/bq326.json)
- **Gold SQL.** There is none, in Lite or in Snow.
- **Pre-rewrite gold.** 113, in Lite (ef559e1c) and Snow (9615ebfb), with condition_cols `[]`. It fits neither 64 nor 65. — `git -C Spider2 show 5fa8a517^:spider2-lite/evaluation_suite/gold/exec_result/bq326.csv`, in [Spider2 submodule](/Users/deepikapalagani/Documents/nl2sql-databao/Spider2)

### Inferences
- **The join pulls in aggregates unless filtered.** Aggregates sit in the same country_code column and have no income group in World Bank metadata. Lane 3's `income_group IS NOT NULL` filter matches the official way to separate the 217 economies from aggregates.
- **The maintainers seem unsure.** File a (64) and file b (65) are both accepted. Lane 2's route is one demonstrated way to reach 65, but not proof of how file b was produced.

### Gaps
- **Provenance of 65.** It is unknown: there is no gold SQL and no note. A different population vintage could in principle move one borderline country; this was not checked.
- **Independence of the 64.** The 64-code list comes from our traces; I did not re-derive it from World Bank downloads.
- **No outside discussion** found for bq326 or sf_bq326.

## bq169 (mitelman): is the Mitelman database updated regularly, so the live table differs from the gold's snapshot?

### Takeaway
Yes. ISB-CGC documentation says the Mitelman Database is updated every quarter. The release notes show case counts rising from 78,294 (Oct 2024) to 81,562 (Oct 15, 2026), and the database runs on the public BigQuery dataset the lanes queried. Every current gold file stops at RefNo 17942. The lanes saw live rows from RefNo 18577 and 18748, and a May 2025 gold file had already added rows from RefNo 18540 and 18577 before the rewrite deleted it. **Rating: strong** for the data-drift claim. It is moderate for the narrower claim that the lanes would match exactly without the new clones, since 3 of the 5 extra clones were never seen in a trace.

### Cited Findings
- **Question.** It asks for clones with "a loss on chromosome 13 between positions 48,303,751 and 48,481,890", "a loss on chromosome 17 between positions 7,668,421 and 7,687,490" and "a gain on chromosome 11 between positions 108,223,067 and 108,369,102", using CytoConverted and KaryClone. — [spider2-lite.jsonl](/Users/deepikapalagani/Documents/nl2sql-databao/Spider2/spider2-lite/spider2-lite.jsonl)
- **Scoring.** condition_cols has 5 entries for 4 files: `[[1,3,7,8,13],[0,1,13],[1,3,7,8,13],[1,3,7,8,13],[6,10,13]]`. ignore_order is true. — [spider2lite_eval.jsonl](/Users/deepikapalagani/Documents/nl2sql-databao/Spider2/spider2-lite/evaluation_suite/gold/spider2lite_eval.jsonl)
- **Gold files (my count).** Files a-c have 119 rows (one per clone) and file d has 139 rows (all segment combinations). All four have 119 distinct clones, 86 distinct RefNos and a maximum RefNo of 17942. — [Lite exec_result bq169_a-d](/Users/deepikapalagani/Documents/nl2sql-databao/Spider2/spider2-lite/evaluation_suite/gold/exec_result)
- **Gold history (my count).**
  - Dec 12, 2024 original (ef559e1c): 139 rows, maximum RefNo 17942. It is byte-identical to the Snow pre-rewrite sf_bq169.csv.
  - Commit d79b85e9 (2025-05-22, "update lite eval bq022 bq034 bq055 bq169 ...") added bq169_b.csv: 142 rows, the 139 plus rows from RefNo 18540 (twice) and 18577; maximum RefNo 18577.
  - The Nov 2025 rewrite replaced both with files whose maximum is again 17942.
  - Snow never had the May 2025 file.
  - Source: `git -C Spider2 show 5fa8a517^:spider2-lite/evaluation_suite/gold/exec_result/bq169_b.csv`, in [Spider2 submodule](/Users/deepikapalagani/Documents/nl2sql-databao/Spider2)
- **What the lanes saw.**
  - The live `mitelman-db.prod.CytoConverted` table has rows with RefNo 18748 (e.g. "18748,121,1,1,chr13,13,18900000,54700000,Loss", k2-k4) and 18577 ("18577,182,1,2", k1 q18, k3).
  - Lanes return 124 clones or 144 combinations. 74 of the 76 clones visible in their triple-match queries are gold clones; the other two (18577/182/1/2 and 18748/319/1/1) are above the gold's maximum.
  - Sources: [lane_k3 trace bq169.json](/Users/deepikapalagani/Documents/nl2sql-databao/results/bq17/bigquery_passk_nov2026_17/lane_k3/traces/bq169.json); [verdicts.json](</Users/deepikapalagani/Documents/nl2sql-databao/nl2sql-v2/research_notes/Spider2 Lite BigQuery full label audit/verdicts.json>)
- **Update schedule.** "The database is updated quarterly in January, April, July, and October." Quoted from the page as fetched. — [ISB-CGC docs, Mitelman Database](https://isb-cancer-genomics-cloud.readthedocs.io/en/latest/sections/data/Mitelman_about.html)
- **Release-note case counts.**
  - 2024: Oct 15, 78,294.
  - 2025: Jan 15, 79,082; Apr 10, 79,572; Jul 10, 80,008; Oct 15, 80,147.
  - 2026: Jan 15, 80,349; Apr 15, 80,550; Jul 15, 81,148; Oct 15, 81,562.
  - On Nov 21, 2024 the notes list "New section: BigQuery and Data Analysis".
  - Source: [ISB-CGC docs, Mitelman Database Release Notes](https://isb-cancer-genomics-cloud.readthedocs.io/en/latest/sections/ReleaseNotes/MitelmanReleaseNotes.html)
- **Live site.** The homepage shows "Database last updated" October 15, 2026, and "Cytogenetic cases" 81,562. — [Mitelman Database home](https://mitelmandatabase.isb-cgc.org/)
- **Hosting.** "Data tables used in the Mitelman Database are stored within the Google BigQuery data warehouse." and "Mitelman Database is a public dataset under BigQuery." The page's example queries use `mitelman-db.prod`, the dataset the lanes queried. — [Mitelman Database, BigQuery and Data Analysis](https://mitelmandatabase.isb-cgc.org/bq_data)
- **Gold SQL.** There is none, in Lite or in Snow.
- **Snow twin.** Current sf_bq169_a-d are byte-identical to Lite a-d. Its eval line has the same 5-entry condition_cols. — [Snow exec_result](/Users/deepikapalagani/Documents/nl2sql-databao/Spider2/spider2-snow/evaluation_suite/gold/exec_result)
- **Outside discussion: GitHub issue #151.** Opened 2025-11-02 and still open, it reports the condition_cols mismatch: "Now, there are a couple of cases: `sf_bq236` `bq169` and `bq060`, where this is not true." A follow-up on 2025-11-23 asks "Any news on that one?" — [xlang-ai/Spider2 issue #151](https://github.com/xlang-ai/Spider2/issues/151)
- **Outside discussion: Spider2-E fork.** It removed sibling sf_bq165, from the same Mitelman source, as live data drift: "MITELMAN cohort total changed (3373 → 3377); 6 of 320 chromosomal bands now have ±1 count differences". — [EmergenceAI/Spider2-E README](https://github.com/EmergenceAI/Spider2-E/blob/main/README.md); [xlang-ai/Spider2 PR #191](https://github.com/xlang-ai/Spider2/pull/191)

### Inferences
- **The live table has grown since the gold's data.** The web database is served from the same BigQuery tables and is refreshed every quarter.
- **The Nov 2025 files look like an older copy.** Files dated Nov 2025 still stop at RefNo 17942, although RefNo 18540/18577 rows were already in the May 2025 gold. That suggests the Nov 2025 files were computed on an older copy, possibly the Snowflake share. This is an inference.
- **RefNo order.** The idea that higher RefNo means a newer reference is inferred from this history; I found no Mitelman document that states it.

### Gaps
- **Unseen extra clones.** 3 of the 5 extra clones the lanes return are not visible in any trace.
- **No official snapshot record.** No official page states which snapshot the Spider2 files were built on, or whether `mitelman-db.prod` keeps older versions.
- **Unclear drift direction in Spider2-E.** The fork does not say which side of "3373 → 3377" is the gold.

## Secondary questions: official definitions that bear on the reading or the scoring

### Takeaway
For most scoring defects, official documentation does not decide anything: arrays versus strings, extra flag columns and output shapes are matters of scorer format. Official definitions do matter for a few questions:
- bq067: the same FARS numbering rule as bq108.
- bq086: World Bank aggregates.
- bq234: CMS's drug_name versus generic_name.
- bq094: FEC itemization.
- bq102: gnomAD exomes versus genomes.
- bq354: the ICD-10-CM meaning of "subcategories".
- bq360: NPPES primary taxonomy.
- bq090: intrinsic value.
- bq064: ZIP Code Tabulation Areas (ZCTAs).

### Cited Findings
**Scoring defects**
- **bq067 (nhtsa).**
  - The same 2015 manual rules apply: ".32 For each vehicle, persons are numbered consecutively beginning with “001.”" and "(CSI6) For each VEHICLE NUMBER, PERSON NUMBERS must be consecutive, beginning with 001 and with no gaps." — [DOT HS 812 296](https://static.nhtsa.gov/nhtsa/downloads/GES/GES15/2015%20FARS%20GES%20Coding%20and%20Validation%20Manual.pdf)
  - The question's own label, "injury severity code of 4 (fatal injury)", matches the manual's "4 Fatal Injury (K)".
  - The attached document says "person_2016 - one record per person". — [nhtsa_traffic_fatalities.md](/Users/deepikapalagani/Documents/nl2sql-databao/Spider2/spider2-lite/resource/documents/nhtsa_traffic_fatalities.md)
  - The 5,000-row cap is in our harness, not in Spider2, so no official document applies.
- **bq086 (covid19_open_world_bank).**
  - File a zero-fills World Bank aggregates (World, European Union, High income) as countries. The World Bank says aggregates are retrieved "by using the appropriate code where you would otherwise specify a country". — [World Bank Help Desk, Aggregate API Queries](https://datahelpdesk.worldbank.org/knowledgebase/articles/898614-aggregate-api-queries)
  - The COVID-19 Open Data index defines aggregation_level as "Level at which data is aggregated, i.e. country, state/province or county level". — [covid-19-open-data table-index.md](https://github.com/GoogleCloudPlatform/covid-19-open-data/blob/main/docs/table-index.md)
  - The scored-column error (file e scored on its population column) is not a documentation matter.
- **bq103 (gnomAD v3).** Nothing found that bears on it. The issue is an array versus a delimited string of the same two gene symbols.
- **bq112 (bls), bq161 (TCGA PAAD), bq162 (HTAN).** Nothing searched in depth. The defects are an extra yes/no column, a coincidental match on a "neither" count, and extra or JSON-formatted columns, none of which an official definition decides.
- **bq199 (iowa_liquor_sales).** The official column definitions (State Bottle Retail, Sale (Dollars), Volume Sold (Liters)) were not retrieved: the data.iowa.gov pages I tried returned 404 to the fetch tool. Nothing found.
- **bq360 (nppes).**
  - The NPPES readme lists 15 taxonomy slots, "Healthcare Provider Taxonomy Code_1" through "_15", each with a "Healthcare Provider Primary Taxonomy Switch".
  - It says "For Taxonomy Code, the downloadable file will denote the Primary Taxonomy with the Primary Taxonomy Flag."
  - This fits both lane 3's primary-only count and the all-taxonomies count. It does not bear on the output-shape defect.
  - Source: [CMS NPPES Data Dissemination Readme, July 2018 (NBER mirror)](https://www.nber.org/npi/2019/NPPES_Data_Dissemination_Readme.pdf)
- **bq432 (fda).**
  - openFDA's food-event field list shows reactions and outcomes as arrays ("reactionsarray", "outcomesarray" in the page's field navigation), so an array is the natural output type. — [openFDA food event searchable fields](https://open.fda.gov/apis/food/event/searchable-fields/)
  - The attached document says "Each reaction is separated into individual entries from a comma-delimited string". — [Food_Event_Cleansing_Logic.md](/Users/deepikapalagani/Documents/nl2sql-databao/Spider2/spider2-lite/resource/documents/Food_Event_Cleansing_Logic.md)

**Two fair readings**
- **bq090 (CYMBAL_INVESTMENTS).**
  - FINRA: "intrinsic value is the value of an option if it were to expire immediately with the underlying stock at its current price." A call is in the money when "the market price of the underlying security is above the strike price of a call option". — [FINRA, Options](https://www.finra.org/investors/investing/investment-products/options)
  - That supports max(0, price - strike), the Nov 2025 files' formula. But the schema calls StrikePrice the closing price and LastPx the entry price, so the mapping stays ambiguous.
  - No official documentation of the Cymbal dataset was found.
- **bq094 (fec).**
  - The bulk file is a subset of itemized individual contributions, with a threshold of "Over $200" from 2015 on. Candidate committees are counted election-cycle-to-date and PAC/party committees calendar-year-to-date. Memo items flagged "X" "should be included in your analysis". — [FEC, Contributions by individuals file description](https://www.fec.gov/campaign-finance-data/contributions-individuals-file-description/)
  - A contribution is itemized when it "Exceeds $200 or" "Aggregates over $200 when added to other contributions received from the same source during the election cycle". — [FEC, Individual contributions](https://www.fec.gov/help-candidates-and-committees/filing-reports/individual-contributions/)
  - All quotes are as fetched.
- **bq102 (gnomAD v2.1.1).**
  - "gnomAD v2.1 comprises a total of 16mln SNVs and 1.2mln indels from 125,748 exomes" and "229mln SNVs and 33mln indels from 15,708 genomes"; "Variant QC was performed on the exomes and genomes separately but using the same pipeline." — [gnomAD v2.1 announcement, Oct 17, 2018](https://gnomad.broadinstitute.org/news/2018-10-gnomad-v2-1/)
  - BigQuery has separate `gnomAD.v2_1_1_exomes__chr17` and `gnomAD.v2_1_1_genomes__chr17` tables, and the gold SQL reads only the genomes table. — [lane_k1 trace bq102.json](/Users/deepikapalagani/Documents/nl2sql-databao/results/bq17/bigquery_passk_nov2026_17/lane_k1/traces/bq102.json); [bq102.sql](/Users/deepikapalagani/Documents/nl2sql-databao/Spider2/spider2-lite/evaluation_suite/gold/sql/bq102.sql)
  - Spider2-E removed sf_bq102: "Genomic start position moved (41197780 → 41276093) — assembly/annotation update". — [Spider2-E README](https://github.com/EmergenceAI/Spider2-E/blob/main/README.md)
- **bq165 (mitelman).**
  - Quarterly updates are documented (see bq169) — [ISB-CGC Mitelman Release Notes](https://isb-cancer-genomics-cloud.readthedocs.io/en/latest/sections/ReleaseNotes/MitelmanReleaseNotes.html)
  - Spider2-E removed sf_bq165 for drift ("cohort total changed (3373 → 3377)") — [Spider2-E README](https://github.com/EmergenceAI/Spider2-E/blob/main/README.md)
  - No official page for Mitelman's morphology code 3111 or topography code 0401 was found.
- **bq220 (usfs_fia).** Only the attached document defines the measures: the subplot area is "E × P × A_s, if proportion basis = 'SUBP' and A_s > 0", else 0. — [subplot_macroplot_size.md](/Users/deepikapalagani/Documents/nl2sql-databao/Spider2/spider2-lite/resource/documents/subplot_macroplot_size.md) No official FIA page that decides whether to join plot_tree was found; my search returned no FIADB user guide.
- **bq230 (usda_nass), bq278 (sunroof_solar).** Not researched; nothing found.
- **bq234 (cms_data).**
  - "drug_name – The name of the drug filled. This includes both brand names (drugs that have a trademarked name) and generic names (drugs that do not have a trademarked name)."
  - "generic_name – A term referring to the chemical ingredient of a drug rather than the trademarked brand name under which the drug is sold."
  - The state summary table is "organized by provider state, drug name, and generic name".
  - Source: [CMS, Part D Prescriber PUF Methodological Overview, Nov 6, 2020 (covers 2013-2018)](https://www.cms.gov/files/document/part-d-prescriber-puf-methodology.pdf)
- **bq330 (fda / FDIC).** The attached document ends: "grouping by ZIP code and finding the maximum number of bank locations per block group". — [overlap_ratio.md](/Users/deepikapalagani/Documents/nl2sql-databao/Spider2/spider2-lite/resource/documents/overlap_ratio.md) No official definition found.
- **bq354 (cms_data / OMOP).** The FY 2026 ICD-10-CM official guidelines say: "The ICD-10-CM Tabular List contains categories, subcategories and codes. ... All categories are 3 characters. ... Subcategories are either 4 or 5 characters. Codes may be 3, 4, 5, 6 or 7 characters. That is, each level of subdivision after a category is a subcategory. The final level of subdivision is a code." — [CDC/NCHS, ICD-10-CM Official Guidelines FY 2026](https://ftp.cdc.gov/pub/health_statistics/nchs/publications/ICD10CM/2026/ICD-10-CM-October-2025-Guidelines.pdf)
- **bq366 (the_met).** Spider2-E removed sf_bq366: "Same rows as gold, different ordering (font/drawing swap)". — [Spider2-E README](https://github.com/EmergenceAI/Spider2-E/blob/main/README.md) No official definition bears on the 500-artwork threshold.

**Unclear**
- **bq064 (census ACS / ZIP boundaries).** ZCTAs are "generalized areal representations of the geographic extent and distribution of the point-based ZIP Codes", built from census tabulation blocks, and not every ZIP Code has a ZCTA (as fetched). — [Census Bureau, ZIP Code Tabulation Areas](https://www.census.gov/programs-surveys/geography/guidance/geo-areas/zctas.html)
- **bq287 (fda / ACS employment).** Nothing found. The audit's point (a 42-way tie and a table outside the listed database) is not a documentation question.

### Inferences
- **bq234.** CMS's own state table keeps both drug_name and generic_name, so neither reading of "most prescribed medication" is ruled out. generic_name merges brands of one ingredient, which fits "medication" as an active ingredient; drug_name is CMS's label for "the drug filled". This supports the audit's "two fair readings" verdict.
- **bq094.** The individual-contributions file holds only itemized records (over $200 single or aggregate). Its sub-$200 records therefore come mainly from donors over the aggregate threshold, and neither reading measures all small-dollar giving. The documents do not decide which reading the question means.
- **bq102.** gnomAD v2.1.1 consists of two separately QC'd call sets, so "Using data from the gnomAD v2.1.1 version" admits exomes, genomes, or both. This supports the two-readings verdict and the pooled current files.
- **bq354.** In official ICD-10-CM terms, L70, L20, L40 and L80 are categories and "their subcategories" are the 4-5 character subdivisions (e.g. L20.8). That favours the current files, which also map the subcategory codes. The gold SQL's mapping-plus-descendants method remains the usual OMOP concept-set practice; I did not fetch OMOP docs.
- **bq064.** ZCTAs are rebuilt from each census's blocks, so ZIP-boundary tables change between vintages. That makes the audit's "older boundaries" explanation plausible but does not prove it.

### Gaps
- **Not researched:** bq112, bq161, bq162, bq230 and bq278 (time). bq199's official field definitions could not be retrieved.
- **Not found:** Mitelman code definitions (3111, 0401), an FIA FIADB user guide page, and OMOP concept_ancestor documentation.

## Has anyone outside our team discussed these questions?

### Takeaway
Three public items touch our questions, and all three support our findings:
- GitHub issue #68 on sf_bq019 reports the Springfield answer. The maintainers kept the city + state gold then, but added Springfield as a file later.
- Issue #151 flags bq169's mismatched condition_cols.
- PR #191 (the Spider2-E fork) removes sf_bq102, sf_bq165 and sf_bq366 as non-reproducible.

Nothing was found for bq108, bq120, bq326 or the other secondary ids.

### Cited Findings
- **Issue #68 "sf_bq019 exec_result"** (2025-03-10, open). The reporter's answer had "SPRINGFIELD,3540,15290.641242937852". A collaborator replied on 2025-03-11 with the city + state result and "We have updated the question to remove ambiguty." — [xlang-ai/Spider2 issue #68](https://github.com/xlang-ai/Spider2/issues/68)
- **Issue #151 "Inconsistent number of condition columns's variants"** (2025-11-02, open). It names bq169, sf_bq236 and bq060. — [xlang-ai/Spider2 issue #151](https://github.com/xlang-ai/Spider2/issues/151)
- **PR #191 "[Spider2-E] spider2-snow: gold corrections and evaluation patches"** (2026-05-05, open).
  - It removes 23 Snow instances, including sf_bq102, sf_bq165 and sf_bq366 under "Live data drift".
  - It also pads missing condition_cols entries with `[]` instead of raising an IndexError.
  - Sources: [xlang-ai/Spider2 PR #191](https://github.com/xlang-ai/Spider2/pull/191); [EmergenceAI/Spider2-E README](https://github.com/EmergenceAI/Spider2-E/blob/main/README.md)
- **Searches that found nothing.**
  - Unauthenticated GitHub issue searches of xlang-ai/Spider2 found nothing for bq108, bq120, bq326, bq067, bq086, bq103, bq112, bq161, bq162, bq199, bq360, bq432, bq090, bq064 or bq287.
  - A global search for "sf_bq019 OR sf_bq108 OR sf_bq120 OR sf_bq326 OR sf_bq169" returned only issue #68.
  - Source: GitHub search API, queried 2026-11-19 (no link; the search results are not a stable page).
- **Issue #195** (2026-05-25) concerns Snow documents that disagree with gold answers. It names only sf_local009 and sf_local010, none of our questions. — [xlang-ai/Spider2 issue #195](https://github.com/xlang-ai/Spider2/issues/195)

### Inferences
- **bq019.** Issue #68 shows the maintainers were told about the Springfield answer and at first kept the city + state gold. The Nov 2025 addition of file d therefore looks like a later, deliberate widening rather than an oversight. That is worth stating when we argue file d is wrong.
- **Independent support.** The Spider2-E removals of Mitelman and gnomAD instances for drift independently support our drift explanation for bq169 and the instability of bq102 and bq165.

### Gaps
- **Search coverage.** I used only GitHub issue and PR search plus one general web search, which returned nothing relevant. Papers or blog posts that mention these ids may exist and were not found. GitHub code search (which needs authentication) was not used.
