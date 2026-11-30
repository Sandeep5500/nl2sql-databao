# Spider 2.0-Lite BigQuery gold answers: what Spider 2.0's official sources record about our 73 flagged questions

Research date: 2026-11-19. This extends the Nov 18 note (`Spider2 Lite BigQuery gold errors/github_reports.md`, 13 questions) to the 60 questions flagged on Nov 19, and re-checks all 73 for changes since. Scope and method, so that "nothing found" means something:
- **GitHub threads.** On 2026-11-19 I re-downloaded every issue and PR of xlang-ai/Spider2 with the REST API: 233 items, #1–#234 (213 issues, 20 PRs), the same set as on Nov 18. I also downloaded all 345 issue/PR comments, all PR reviews and review comments (there are none), and the changed-file list and patch text of all 20 PRs. I grepped all of it, case-insensitively, for each of the 73 ids in Lite form (`bq009`), Snow form (`sf_bq009`) and spaced or underscored spellings. — [issues](https://github.com/xlang-ai/Spider2/issues?q=)
- **Search cross-check.** GitHub's issue search API (24 OR-queries covering all 60 new ids in both forms) returned exactly the threads the grep found (#59, #62, #68, #103, #151, #191) and nothing else. — [example query](https://api.github.com/search/issues?q=repo:xlang-ai/Spider2+bq009+OR+bq019+OR+bq034+OR+bq108+OR+bq120)
- **Discussions** are turned off for the repo (`has_discussions: false`; `pushed_at` 2026-08-12). — [repo API](https://api.github.com/repos/xlang-ai/Spider2)
- **Git history.** A fresh blobless clone of upstream on 2026-11-19: `main` = cafb867 (2026-08-12), 241 commits, one branch, no tags. Per question I ran `git log --name-status` over the Lite gold SQL, the Lite gold CSVs (including the early `gold-1104`/`gold-1108` folders), and the Snow gold SQL and CSVs. I diffed each question's eval-config line and question line across every commit that touched `spider2lite_eval.jsonl` (28 commits), `spider2snow_eval.jsonl` (22), `spider2-lite.jsonl` (30) and `spider2-snow.jsonl` (29). Pre-rewrite files were read at the parents of the bulk commits: 76b85e5d (Lite) and 84911f37 (Snow).
- **Other official sources.** The README at `main`; the data update log (public plain-text export, 7.7 KB, read in full); spider2-sql.github.io (fetched 2026-11-19); the paper's arXiv HTML, v1 (2024-11-12) and v2 (2025-03-17); and the ICLR 2025 OpenReview forum. For OpenReview, 12 forum notes were retrieved through OpenReview's public search API. The forum page and the per-forum API endpoints returned a browser challenge.
- **What I did not do.** Nothing was run against BigQuery, Snowflake or any other database. No credential file was opened. Nothing was posted anywhere.
- "Our verdict" and "our audit flag" below come from `verdicts.json` (Nov 19). They are context, not official sources.

## Q1. Which of the 73 flagged questions (or their sf_ twins) appear in any Spider2 issue, PR or discussion, and how did maintainers respond?

### Takeaway
Ten of the 60 newly checked questions have a public thread that reports a problem or proposes a change; the 13 Nov-18 questions have no new activity.
- **Ambiguity reports answered by rewording the question (3):** bq275 (#62, 2025-02-25), bq019 (#68, 2025-03-11) and bq363 (#103, reworded 2025-08-05). For bq363 the maintainer wrote: "this ambiguity is indeed difficult to avoid".
- **Open evaluator-config report with no reply (1):** bq169 (#151).
- **Proposed for deletion as drifted, no-longer-reproducible golds:** seven Snow twins (sf_bq009, sf_bq275, sf_ga014, sf_bq102, sf_bq130, sf_bq165, sf_bq366) appear in community PR #191 (2026-05-05). sf_bq275 also has #62, so this adds 6 new questions. The PR has no comments, no reviews and is not merged.

No maintainer has said that any of the 73 golds is wrong. Of the 60, 33 are never mentioned at all, and 17 appear only as unchanged context lines in PR diffs or in a user's warning log.

The most notable trace is bq019. In #68 the maintainer rejected a user's answer (SPRINGFIELD as third city). The Nov 2025 rewrite then added that exact row, byte for byte, as accepted file `bq019_d.csv`, which is the file our audit marks wrong.

### Cited Findings

#### Threads that report a problem with one of the 60 (complete list)
- **#62, bq275: "Issue with BQ275 in Spider 2.0 Dataset: Inconsistent Device Category Definition"** (cqz72, 2025-02-25; closed 2025-02-27).
  - The report: "This only considers devices in the `"mobile"` category, which excludes some cases. For instance, some devices may have a `deviceCategory = "tablet"`, but still be mobile (i.e., `isMobile = TRUE`)." — [#62](https://github.com/xlang-ai/Spider2/issues/62)
  - Maintainer reply (lfy79001, 2025-02-25): "Thanks for your suggestion. We have updated the question." — [#62 comment](https://github.com/xlang-ai/Spider2/issues/62#issuecomment-2681218945)
  - The edit: commit af13359 (2025-02-25, "update bq275 and bq383 eval") changed the Lite and Snow question from "on a mobile device" to "on a device explicitly labeled as 'mobile'". It did not touch bq275's gold file or eval line; the eval change in that commit is bq383's (`condition_cols` [1, 2, 3] → [1, 3]). — [commit af13359](https://github.com/xlang-ai/Spider2/commit/af133595af219d6bd056a1f80ea808946364e645)
  - The update log says: "2025-02-25: 'Bq275': update question, 'bq383': update eval scripts condition_cols". — [data update log](https://docs.google.com/document/d/1a69mxO7m1nMndXp8H_-aggvYDbcbiS3rV9GPXEw-DeM/edit?usp=sharing)
  - Later, 5fa8a517 replaced the single 230-visitor file (231 lines) with four files of 33, 23, 37 and 8 visitors (line counts from git). — [commit 5fa8a517](https://github.com/xlang-ai/Spider2/commit/5fa8a5179c411c22ff8fd902c9e01c5bc2bf6c47)
- **#68, bq019: "sf_bq019 exec_result"** (Apprentice-Ma829, 2025-03-10; still open).
  - The report quotes the gold's third row, "…BALTIMORE,MD,3,23056 Are there any problems with this result? My answer is as follows. SPRINGFIELD,3540,15290.641242937852". — [#68](https://github.com/xlang-ai/Spider2/issues/68)
  - Maintainer reply (lfy79001, 2025-03-11): "My exec result is as follows." It lists NEW YORK (rank 1, 21656), BOSTON (2, 18324) and BALTIMORE (3, 23056), then "We have updated the question to remove ambiguty." — [#68 comment](https://github.com/xlang-ai/Spider2/issues/68#issuecomment-2713817772)
  - The edit: commit de4e5ab (2025-03-11, "update bq019") rewrote the question in Lite and Snow ("…highest total number of discharges nationally? … (where the average is weighted by the number of discharges in each city)"). It also set `ignore_order` from false to true. — [commit de4e5ab](https://github.com/xlang-ai/Spider2/commit/de4e5ab44d8557d0f5c1a27d1c29c67a4c1cddc3)
  - The update log entry is "2025-03-11: bq019". — [data update log](https://docs.google.com/document/d/1a69mxO7m1nMndXp8H_-aggvYDbcbiS3rV9GPXEw-DeM/edit?usp=sharing)
  - In 5fa8a517 (2025-11-02) the old file became `bq019_b.csv` (a 90%-similar rename), and `bq019_d.csv` was added. That file reads `provider_city,TOTAL_DISCHARGES,WEIGHTED_AVG_TOTAL_PAYMENTS / NEW YORK,6346,21656.26… / BOSTON,3957,18323.85… / SPRINGFIELD,3540,15290.641242937852`, so its third row is exactly the #68 reporter's answer. The Snow twin received the same file in 575a7a4f. — [bq019_d.csv at main](https://github.com/xlang-ai/Spider2/blob/cafb867313aab4e674652054198f383cf4018943/spider2-lite/evaluation_suite/gold/exec_result/bq019_d.csv)
- **#103, bq363: "bq363 incorrect/ambiguous"** (abiswal2001, 2025-06-17; still open).
  - The report: "The gold result for this question shows quantile groups on the minutes range, with uneven number of trips in each group." — [#103](https://github.com/xlang-ai/Spider2/issues/103)
  - Maintainer (2025-06-26): "Hi, this ambiguity is indeed difficult to avoid. The gold SQL for this example is as follows:" (it quotes the SQL), then "Do you have any better suggestions for modifying the problem to avoid ambiguity?" — [#103 comment](https://github.com/xlang-ai/Spider2/issues/103#issuecomment-3006971230)
  - Reporter (2025-06-30) suggested saying "Each range should cover the same amount of minutes". — [#103 comment](https://github.com/xlang-ai/Spider2/issues/103#issuecomment-3021088207)
  - Maintainer (2025-08-05): "Thank you very much for your suggestions. We have already modified bq363." — [#103 comment](https://github.com/xlang-ai/Spider2/issues/103#issuecomment-3153115914)
  - The edit: commit b92f19e (2025-08-05, "fix bq363") changed only the question text, in Lite and Snow. "Each quantile group should contain approximately the same number of trips based on their rounded trip duration in minutes" became "Create ten quantile groups by partitioning the trip duration dimension (from 1-50 minutes) into equal sets. Each group should represent a similar number of distinct minute values." No gold file changed. — [commit b92f19e](https://github.com/xlang-ai/Spider2/commit/b92f19e7b85ba5e4c02aed42b3a484e25ef49fe5)
  - The update log has no entry for this edit; its last entry is "2025-08-06: sf_bq294, fix eval". — [data update log](https://docs.google.com/document/d/1a69mxO7m1nMndXp8H_-aggvYDbcbiS3rV9GPXEw-DeM/edit?usp=sharing)
  - Later, 5fa8a517 replaced the gold with three files and changed `condition_cols` [1,2] → [[1,2],[2,3],[1,2]]. — [commit 5fa8a517](https://github.com/xlang-ai/Spider2/commit/5fa8a5179c411c22ff8fd902c9e01c5bc2bf6c47)
- **#151, bq169: "Inconsistent number of condition columns's variants"** (pickleerik, 2025-11-02; open).
  - The report: "Before the update, the number of condition columns' variants, i.e. when the condition cols were a list of lists, was always equal to the number of exec_results variants. Now, there are a couple of cases: `sf_bq236` `bq169` and `bq060`, where this is not true." — [#151](https://github.com/xlang-ai/Spider2/issues/151)
  - The only follow-up is the reporter's own (2025-11-23): "Any news on that one?" No maintainer has replied. — [#151 follow-up](https://github.com/xlang-ai/Spider2/issues/151#issuecomment-3567903761)
  - Confirmed at `main`: bq169 has 4 gold files but 5 `condition_cols` entries, `[[1,3,7,8,13],[0,1,13],[1,3,7,8,13],[1,3,7,8,13],[6,10,13]]`, in both Lite and Snow. The Lite evaluator picks entry *i* for file *i* (`multi_condition_cols[i]`), so the fifth entry is never used. — [spider2lite_eval.jsonl at main](https://github.com/xlang-ai/Spider2/blob/cafb867313aab4e674652054198f383cf4018943/spider2-lite/evaluation_suite/gold/spider2lite_eval.jsonl); [evaluate.py L67–81](https://github.com/xlang-ai/Spider2/blob/cafb867313aab4e674652054198f383cf4018943/spider2-lite/evaluation_suite/evaluate.py#L67-L81)
- **PR #191, "[Spider2-E] spider2-snow: gold corrections and evaluation patches"** (AyanKBhowmick, 2026-05-05; open, 0 comments, 0 reviews, not merged).
  - The PR proposes deleting 23 Snow instances whose "gold no longer reproducible". Seven are twins of ours. The "Drift symptom" column of its table says:
    - sf_bq009: "Revenue diff drifted"
    - sf_bq102: "Genomic start position moved (assembly/annotation update)"
    - sf_bq130: "Result granularity shifted from county-level to state-level"
    - sf_bq165: "Cohort total and per-band counts shifted"
    - sf_bq275: "Sessions are rolling/dynamic — `fullVisitorId` set changes per capture"
    - sf_bq366: "Same rows as gold, different ordering (font/drawing swap)"
    - sf_ga014: "Live GA4 session counts drift"
  - Its rationale for this group: "Prompts are well-formed and the SQL executes, but the underlying table has drifted (rolling windows, refreshed counts, regenerated identifiers, granularity shifts) since the upstream gold was captured. Capturing today's output as a new variant only buys correctness for one cycle — removal is the only stable answer."
  - Its diff deletes each twin's gold CSVs (e.g. `sf_bq366_a`–`_e`, `sf_bq130_a`–`_h`), its eval row and its question row. It touches only `spider2-snow/`.
  - It is a contributor's claim, not a maintainer statement. The PR says its per-instance evidence lives in the EmergenceAI/Spider2-E fork (not an official source; not read). — [PR #191](https://github.com/xlang-ai/Spider2/pull/191); [PR #191 files](https://github.com/xlang-ai/Spider2/pull/191/files)

#### Mentions that are not reports
- **#59** (vxnuaj, 2025-02-19; closed 2026-02-05) shows sf_bq203 and sf_ga014 only in a list of "Warning: Expected one CSV file in …/gpt-4o-mini-test1/sf_bq203, found 0" lines from the user's own run. The user later wrote that the run was fine. — [#59](https://github.com/xlang-ai/Spider2/issues/59); [#59 comment](https://github.com/xlang-ai/Spider2/issues/59#issuecomment-2669139261)
- **PR #191** shows these twins only as unchanged context lines in `spider2snow_eval.jsonl` and `spider2-snow.jsonl`: sf_bq374, sf_ga005, sf_ga022, sf_ga030, sf_ga031, sf_bq022, sf_bq086, sf_bq103, sf_bq169, sf_bq362, sf_ga020, sf_bq090, sf_bq220, sf_bq278, sf_ga019, sf_ga009. From the Nov 18 set, sf_bq002 and sf_ga010 also appear this way. — [PR #191 files](https://github.com/xlang-ai/Spider2/pull/191/files)
- **PR #137** (kb42, 2025-08-18; open) shows sf_bq419 (and sf_bq356) only as context lines. — [PR #137](https://github.com/xlang-ai/Spider2/pull/137)
- **PR #194, "Sol01"** (phamtm, 2026-05-10; closed unmerged, 3,000 files) lists all 73 ids in a third-party method's metadata. It says nothing about gold. — [PR #194](https://github.com/xlang-ai/Spider2/pull/194)

#### Never mentioned anywhere (33 of the 60)
- bq034, bq108, bq120, bq326, bq376, bq067, bq076, bq112, bq161, bq162, bq186, bq198, bq199, bq202, bq227, bq290, bq360, bq432, bq461, ga004, bq008, bq053, bq054, bq094, bq185, bq230, bq234, bq293, bq330, bq354, bq393, bq064, bq287.
- Their sf_ twins are also never mentioned, apart from PR #194's metadata.
- Basis: the full grep and search cross-check described in the header. — [issues](https://github.com/xlang-ai/Spider2/issues?q=)

#### The 13 Nov-18 questions: no new activity
- #98 (bq002) and #151 (bq389) have no comments after Nov 18; the last comment on #151 is still the 2025-11-23 follow-up.
- Every comment in the repo after 2026-10-01 (nine of them, none from a maintainer) is on a Snowflake-access thread (#205, #212, #214, #231, #234). The newest is on #234, 2026-11-18 ("same problem").
- — [#98](https://github.com/xlang-ai/Spider2/issues/98); [#151](https://github.com/xlang-ai/Spider2/issues/151); [#234](https://github.com/xlang-ai/Spider2/issues/234)

#### Per-question summary table (all 73)
How to read the table:
- "Bulk commits" means [5fa8a517](https://github.com/xlang-ai/Spider2/commit/5fa8a5179c411c22ff8fd902c9e01c5bc2bf6c47) (Lite, 2025-11-02, "update spider2lite eval") and [575a7a4f](https://github.com/xlang-ai/Spider2/commit/575a7a4fab3515fc81e806481cd2164d05a26292) (Snow, 2025-10-29, "update 1029").
- Unless a row says otherwise, the Snow twin's gold files went through the same deletions and additions in 575a7a4f.
- At `main`, every Lite gold file of all 73 questions is byte-identical (md5) to its Snow twin's.
- "(c) No" means no commit after 01a4c67c touches `spider2-lite/` or `spider2-snow/` (see Q3).
- Per-question commit hashes, eval values and pre-rewrite contents are in the Q2 records.

| Question (our verdict) | (a) Issues / PRs naming it or its sf_ twin | (b) Gold-changing commits (Lite; Snow twin) | (c) Changed after 01a4c67c? | (d) Official acknowledgment |
|---|---|---|---|---|
| bq009 (gold_wrong) | [PR #191](https://github.com/xlang-ai/Spider2/pull/191) (2026-05-05, open, unmerged, no comments or reviews) proposes deleting sf_bq009: "Revenue diff drifted" | Bulk commits: 1 pre-rewrite file → 2 files now (none kept byte-identical); eval line changed in bulk; Lite gold SQL exists, never edited | No | none |
| bq019 (gold_wrong) | [#68](https://github.com/xlang-ai/Spider2/issues/68) (2025-03-10, open): reporter's answer `SPRINGFIELD,3540,15290.64…`; maintainer (2025-03-11) posted New York / Boston / Baltimore and wrote "We have updated the question to remove ambiguty." | Bulk commits: 1 pre-rewrite file → 4 files now (none kept byte-identical); earlier eval change: [de4e5ab](https://github.com/xlang-ai/Spider2/commit/de4e5ab44d8557d0f5c1a27d1c29c67a4c1cddc3) 2025-03-11; eval line changed in bulk; Lite gold SQL none | No | Implicit (ambiguity): question rewritten 2025-03-11 "to remove ambiguty"; log entry "2025-03-11: bq019". No statement that a gold file is wrong |
| bq034 (gold_wrong) | none | Bulk commits: 2 pre-rewrite files → 2 files now (none kept byte-identical); before the rewrite Snow lacked the Lite-only 2025-05-22 variant; earlier gold-file change: [d79b85e](https://github.com/xlang-ai/Spider2/commit/d79b85e97be4bf68f62ba1e87e77531bdb3719c6) 2025-05-22; eval line changed in bulk; Lite gold SQL exists, never edited | No | none |
| bq108 (gold_wrong) | none | Bulk commits: 2 pre-rewrite files → 2 files now (none kept byte-identical); earlier gold-file change: [c0ddf3d](https://github.com/xlang-ai/Spider2/commit/c0ddf3d8b19ca0414592c047c0a590a980ee3071) 2025-02-13; eval line changed in bulk; Lite gold SQL none | No | Implicit (format): percent variant added 2025-02-13 "gold answer small change for percentage" (not logged) |
| bq120 (gold_wrong) | none | Bulk commits: 1 pre-rewrite file → 4 files now (none kept byte-identical); eval line changed in bulk; Lite gold SQL exists, never edited | No | none |
| bq203 (gold_wrong) | [#59](https://github.com/xlang-ai/Spider2/issues/59) lists sf_bq203 only in a "found 0" CSV warning from the user's own run (not a gold report) | Bulk commits: 2 pre-rewrite files → 4 files now (none kept byte-identical); eval line unchanged in bulk; Lite gold SQL exists, never edited | No | none |
| bq275 (gold_wrong) | [#62](https://github.com/xlang-ai/Spider2/issues/62) (2025-02-25, closed 2025-02-27): 'mobile' vs tablet ambiguity; maintainer: "We have updated the question." [PR #191](https://github.com/xlang-ai/Spider2/pull/191) proposes deleting sf_bq275: "Sessions are rolling/dynamic — fullVisitorId set changes per capture" | Bulk commits: 1 pre-rewrite file → 4 files now (none kept byte-identical); eval line unchanged in bulk; Lite gold SQL exists, never edited | No | Implicit (ambiguity): question updated 2025-02-25; log "'Bq275': update question" |
| bq326 (gold_wrong) | none | Bulk commits: 1 pre-rewrite file → 2 files now (none kept byte-identical); eval line changed in bulk; Lite gold SQL none | No | none |
| bq374 (gold_wrong) | [PR #191](https://github.com/xlang-ai/Spider2/pull/191) shows sf_ twin only as an unchanged context line | Bulk commits: 1 pre-rewrite file → 2 files now (none kept byte-identical); eval line changed in bulk; Lite gold SQL exists, never edited | No | none |
| bq376 (gold_wrong) | none | Bulk commits: 1 pre-rewrite file → 2 files now (old file kept byte-identical as `_b`); eval line changed in bulk; Lite gold SQL exists, never edited | No | none |
| bq419 (gold_wrong) | [PR #137](https://github.com/xlang-ai/Spider2/pull/137) shows sf_bq419 only as a context line | Bulk commits: 1 pre-rewrite file → 3 files now (none kept byte-identical); earlier eval change: [84b0c22](https://github.com/xlang-ai/Spider2/commit/84b0c220c465c23910a2a5e20dd4d471c0478a87) 2025-05-21; eval line changed in bulk; Lite gold SQL exists, never edited | No | Implicit: eval config corrected 2025-05-21 (cc [0]→[1]); log "update eval config: … bq419" |
| ga005 (gold_wrong) | [PR #191](https://github.com/xlang-ai/Spider2/pull/191) shows sf_ twin only as an unchanged context line | Bulk commits: 1 pre-rewrite file → 2 files now (none kept byte-identical); eval line unchanged in bulk; Lite gold SQL none | No | none |
| ga014 (gold_wrong) | [#59](https://github.com/xlang-ai/Spider2/issues/59) (warning list only); [PR #191](https://github.com/xlang-ai/Spider2/pull/191) proposes deleting sf_ga014: "Live GA4 session counts drift" | Bulk commits: 1 pre-rewrite file → 3 files now (none kept byte-identical); eval line unchanged in bulk; Lite gold SQL none | No | none |
| ga022 (gold_wrong) | [PR #191](https://github.com/xlang-ai/Spider2/pull/191) shows sf_ twin only as an unchanged context line | Bulk commits: 4 pre-rewrite files → 4 files now (none kept byte-identical); earlier gold-file change: [4c41c40](https://github.com/xlang-ai/Spider2/commit/4c41c40b3e7df06c98c818e1648fb4cfd07295c0) 2025-01-22, [c0ddf3d](https://github.com/xlang-ai/Spider2/commit/c0ddf3d8b19ca0414592c047c0a590a980ee3071) 2025-02-13; eval line changed in bulk; Lite gold SQL exists, never edited | No | Implicit: log 2025-01-21 "answer edit: … ga019, ga022"; percent variants added 2025-02-13 (not logged) |
| ga030 (gold_wrong) | [PR #191](https://github.com/xlang-ai/Spider2/pull/191) shows sf_ twin only as an unchanged context line | Bulk commits: 1 pre-rewrite file → 3 files now (none kept byte-identical); eval line changed in bulk; Lite gold SQL none | No | none |
| ga031 (gold_wrong) | [PR #191](https://github.com/xlang-ai/Spider2/pull/191) shows sf_ twin only as an unchanged context line | Bulk commits: 1 pre-rewrite file → 2 files now (none kept byte-identical); eval line changed in bulk; Lite gold SQL none | No | none |
| bq022 (scoring_defect) | [PR #191](https://github.com/xlang-ai/Spider2/pull/191) shows sf_ twin only as an unchanged context line | Bulk commits: 2 pre-rewrite files → 4 files now (none kept byte-identical); before the rewrite Snow lacked the Lite-only 2025-05-22 variant; earlier gold-file change: [d79b85e](https://github.com/xlang-ai/Spider2/commit/d79b85e97be4bf68f62ba1e87e77531bdb3719c6) 2025-05-22; eval line changed in bulk; Lite gold SQL exists, never edited | No | none |
| bq067 (scoring_defect) | none | Bulk commits: 1 pre-rewrite file → 7 files now (none kept byte-identical); eval line changed in bulk; Lite gold SQL none | No | none |
| bq076 (scoring_defect) | none | Bulk commits: 1 pre-rewrite file → 3 files now (none kept byte-identical); eval line changed in bulk; Lite gold SQL exists, never edited | No | none |
| bq086 (scoring_defect) | [PR #191](https://github.com/xlang-ai/Spider2/pull/191) shows sf_ twin only as an unchanged context line | Bulk commits: 1 pre-rewrite file → 6 files now (none kept byte-identical); eval line changed in bulk; Lite gold SQL exists, never edited | No | none |
| bq103 (scoring_defect) | [PR #191](https://github.com/xlang-ai/Spider2/pull/191) shows sf_ twin only as an unchanged context line | Bulk commits: 1 pre-rewrite file → 3 files now (none kept byte-identical); eval line changed in bulk; Lite gold SQL exists, never edited | No | none |
| bq112 (scoring_defect) | none | Bulk commits: 1 pre-rewrite file → 2 files now (none kept byte-identical); eval line changed in bulk; Lite gold SQL exists, never edited | No | none |
| bq161 (scoring_defect) | none | Bulk commits: 1 pre-rewrite file → 2 files now (none kept byte-identical); eval line changed in bulk; Lite gold SQL exists, never edited | No | none |
| bq162 (scoring_defect) | none | Bulk commits: 1 pre-rewrite file → 5 files now (none kept byte-identical); eval line unchanged in bulk; Lite gold SQL none | No | none |
| bq169 (scoring_defect) | [#151](https://github.com/xlang-ai/Spider2/issues/151) (2025-11-02, open, no maintainer reply): number of condition_cols variants differs from number of gold files for "`sf_bq236` `bq169` and `bq060`" | Bulk commits: 2 pre-rewrite files → 4 files now (none kept byte-identical); before the rewrite Snow lacked the Lite-only 2025-05-22 variant; earlier gold-file change: [d79b85e](https://github.com/xlang-ai/Spider2/commit/d79b85e97be4bf68f62ba1e87e77531bdb3719c6) 2025-05-22; eval line changed in bulk; Lite gold SQL none | No | none |
| bq186 (scoring_defect) | none | Bulk commits: 1 pre-rewrite file → 4 files now (none kept byte-identical); eval line changed in bulk; Lite gold SQL none | No | none |
| bq198 (scoring_defect) | none | Bulk commits: 1 pre-rewrite file → 5 files now (none kept byte-identical); eval line changed in bulk; Lite gold SQL exists, never edited | No | none |
| bq199 (scoring_defect) | none | Bulk commits: 1 pre-rewrite file → 5 files now (none kept byte-identical); eval line changed in bulk; Lite gold SQL exists, never edited | No | none |
| bq202 (scoring_defect) | none | Bulk commits: 3 pre-rewrite files → 2 files now (none kept byte-identical); eval line changed in bulk; Lite gold SQL none | No | none |
| bq227 (scoring_defect) | none | Bulk commits: 1 pre-rewrite file → 1 now (none kept byte-identical); eval line unchanged in bulk; Lite gold SQL exists, never edited | No | none |
| bq290 (scoring_defect) | none | Bulk commits: 1 pre-rewrite file → 4 files now (none kept byte-identical); eval line changed in bulk; Lite gold SQL exists, never edited | No | none |
| bq360 (scoring_defect) | none | Bulk commits: 1 pre-rewrite file → 4 files now (none kept byte-identical); eval line changed in bulk; Lite gold SQL exists, never edited | No | none |
| bq362 (scoring_defect) | [PR #191](https://github.com/xlang-ai/Spider2/pull/191) shows sf_ twin only as an unchanged context line | Bulk commits: 1 pre-rewrite file → 2 files now (none kept byte-identical); eval line unchanged in bulk; Lite gold SQL exists, never edited | No | none |
| bq363 (scoring_defect) | [#103](https://github.com/xlang-ai/Spider2/issues/103) (2025-06-17, open): NTILE wording ambiguous; maintainer 2025-06-26: "this ambiguity is indeed difficult to avoid"; 2025-08-05: "We have already modified bq363." | Bulk commits: 1 pre-rewrite file → 3 files now (none kept byte-identical); eval line changed in bulk; Lite gold SQL exists, never edited | No | Explicit (ambiguity): "this ambiguity is indeed difficult to avoid" (#103); question edited 2025-08-05 (not logged) |
| bq432 (scoring_defect) | none | Bulk commits: 2 pre-rewrite files → 4 files now (none kept byte-identical); before the rewrite Snow lacked the Lite-only 2025-05-22 variant; earlier gold-file change: [d79b85e](https://github.com/xlang-ai/Spider2/commit/d79b85e97be4bf68f62ba1e87e77531bdb3719c6) 2025-05-22; eval line changed in bulk; Lite gold SQL none | No | none |
| bq461 (scoring_defect) | none | Bulk commits: 1 pre-rewrite file → 8 files now (none kept byte-identical); eval line changed in bulk; Lite gold SQL none | No | none |
| ga004 (scoring_defect) | none | Bulk commits: 1 pre-rewrite file → 2 files now (none kept byte-identical); eval line changed in bulk; Lite gold SQL exists, never edited | No | none |
| ga020 (scoring_defect) | [PR #191](https://github.com/xlang-ai/Spider2/pull/191) shows sf_ twin only as an unchanged context line | Bulk commits: 1 pre-rewrite file → 3 files now (none kept byte-identical); eval line changed in bulk; Lite gold SQL exists, never edited | No | none |
| bq008 (two_readings) | none | Bulk commits: 1 pre-rewrite file → 2 files now (none kept byte-identical); eval line changed in bulk; Lite gold SQL exists, never edited | No | none |
| bq053 (two_readings) | none | Bulk commits: 1 pre-rewrite file → 2 files now (none kept byte-identical); eval line changed in bulk; Lite gold SQL exists, never edited | No | none |
| bq054 (two_readings) | none | Bulk commits: 2 pre-rewrite files → 2 files now (none kept byte-identical); earlier gold-file change: [8208a4d](https://github.com/xlang-ai/Spider2/commit/8208a4d8091f764f32303b75a05a3594035d2318) 2025-01-28; eval line changed in bulk; Lite gold SQL none | No | none |
| bq090 (two_readings) | [PR #191](https://github.com/xlang-ai/Spider2/pull/191) shows sf_ twin only as an unchanged context line | Bulk commits: 1 pre-rewrite file → 2 files now (none kept byte-identical); eval line changed in bulk; Lite gold SQL exists, never edited | No | none |
| bq094 (two_readings) | none | Bulk commits: 1 pre-rewrite file → 6 files now (none kept byte-identical); eval line changed in bulk; Lite gold SQL none | No | none |
| bq102 (two_readings) | [PR #191](https://github.com/xlang-ai/Spider2/pull/191) proposes deleting sf_bq102: "Genomic start position moved (assembly/annotation update)" | Bulk commits: 1 pre-rewrite file → 2 files now (none kept byte-identical); eval line unchanged in bulk; Lite gold SQL exists, never edited | No | none |
| bq130 (two_readings) | [PR #191](https://github.com/xlang-ai/Spider2/pull/191) proposes deleting sf_bq130: "Result granularity shifted from county-level to state-level" | Bulk commits: 1 pre-rewrite file → 8 files now (none kept byte-identical); eval line changed in bulk; Lite gold SQL exists, never edited | No | none |
| bq165 (two_readings) | [PR #191](https://github.com/xlang-ai/Spider2/pull/191) proposes deleting sf_bq165: "Cohort total and per-band counts shifted" | Bulk commits: 1 pre-rewrite file → 2 files now (none kept byte-identical); eval line changed in bulk; Lite gold SQL none | No | none |
| bq185 (two_readings) | none | Bulk commits: 1 pre-rewrite file → 2 files now (none kept byte-identical); eval line changed in bulk; Lite gold SQL exists, never edited | No | none |
| bq220 (two_readings) | [PR #191](https://github.com/xlang-ai/Spider2/pull/191) shows sf_ twin only as an unchanged context line | Bulk commits: 1 pre-rewrite file → 5 files now (none kept byte-identical); earlier eval change: [1ba1fa0](https://github.com/xlang-ai/Spider2/commit/1ba1fa0aabfb9d9830e1e226f24f42e5d48cb6c7) 2025-05-22; eval line changed in bulk; Lite gold SQL none | No | none |
| bq230 (two_readings) | none | Bulk commits: 1 pre-rewrite file → 3 files now (none kept byte-identical); eval line changed in bulk; Lite gold SQL none | No | none |
| bq234 (two_readings) | none | Bulk commits: 1 pre-rewrite file → 2 files now (none kept byte-identical); eval line changed in bulk; Lite gold SQL exists, never edited | No | none |
| bq278 (two_readings) | [PR #191](https://github.com/xlang-ai/Spider2/pull/191) shows sf_ twin only as an unchanged context line | Bulk commits: 2 pre-rewrite files → 7 files now (none kept byte-identical); before the rewrite Snow lacked the Lite-only 2025-05-22 variant; earlier gold-file change: [d79b85e](https://github.com/xlang-ai/Spider2/commit/d79b85e97be4bf68f62ba1e87e77531bdb3719c6) 2025-05-22; eval line changed in bulk; Lite gold SQL none | No | none |
| bq293 (two_readings) | none | Bulk commits: 2 pre-rewrite files → 1 now (none kept byte-identical); before the rewrite Snow lacked the Lite-only 2025-05-22 variant; earlier gold-file change: [8208a4d](https://github.com/xlang-ai/Spider2/commit/8208a4d8091f764f32303b75a05a3594035d2318) 2025-01-28, [d79b85e](https://github.com/xlang-ai/Spider2/commit/d79b85e97be4bf68f62ba1e87e77531bdb3719c6) 2025-05-22; eval line changed in bulk; Lite gold SQL none | No | none |
| bq330 (two_readings) | none | Bulk commits: 1 pre-rewrite file → 2 files now (none kept byte-identical); eval line changed in bulk; Lite gold SQL exists, never edited | No | none |
| bq354 (two_readings) | none | Bulk commits: 1 pre-rewrite file → 2 files now (none kept byte-identical); eval line unchanged in bulk; Lite gold SQL exists, never edited | No | none |
| bq366 (two_readings) | [PR #191](https://github.com/xlang-ai/Spider2/pull/191) proposes deleting sf_bq366: "Same rows as gold, different ordering (font/drawing swap)" | Bulk commits: 1 pre-rewrite file → 5 files now (none kept byte-identical); eval line changed in bulk; Lite gold SQL exists, never edited | No | none |
| bq393 (two_readings) | none | Bulk commits: 1 pre-rewrite file → 2 files now (none kept byte-identical); eval line changed in bulk; Lite gold SQL none | No | none |
| ga019 (two_readings) | [PR #191](https://github.com/xlang-ai/Spider2/pull/191) shows sf_ twin only as an unchanged context line | Bulk commits: 2 pre-rewrite files → 4 files now (none kept byte-identical); earlier gold-file change: [4c41c40](https://github.com/xlang-ai/Spider2/commit/4c41c40b3e7df06c98c818e1648fb4cfd07295c0) 2025-01-22; eval line changed in bulk; Lite gold SQL exists, never edited | No | Implicit: log 2025-01-21 "answer edit: ga013, ga011, ga019, ga022" |
| bq064 (unclear) | none | Bulk commits: 1 pre-rewrite file → 2 files now (none kept byte-identical); eval line changed in bulk; Lite gold SQL exists, never edited | No | none |
| bq287 (unclear) | none | Bulk commits: 2 pre-rewrite files → 2 files now (none kept byte-identical); earlier gold-file change: [c0ddf3d](https://github.com/xlang-ai/Spider2/commit/c0ddf3d8b19ca0414592c047c0a590a980ee3071) 2025-02-13; eval line changed in bulk; Lite gold SQL none | No | Implicit (format): percent variant added 2025-02-13 (not logged) |
| ga009 (unclear) | [PR #191](https://github.com/xlang-ai/Spider2/pull/191) shows sf_ twin only as an unchanged context line | Bulk commits: 1 pre-rewrite file → 2 files now (none kept byte-identical); eval line changed in bulk; Lite gold SQL none | No | none |
| bq045 (Nov 18 audit) | none | Bulk commits: 1 pre-rewrite file → 4 files now (none kept byte-identical); eval line changed in bulk; Lite gold SQL exists, never edited | No | none |
| bq397 (Nov 18 audit) | none | Bulk commits: 1 pre-rewrite file → 4 files now (none kept byte-identical); eval line changed in bulk; Lite gold SQL exists, never edited | No | none |
| bq151 (Nov 18 audit) | none | Bulk commits: 1 pre-rewrite file → 3 files now (none kept byte-identical); eval line changed in bulk; Lite gold SQL exists, never edited | No | none |
| bq308 (Nov 18 audit) | none | Bulk commits: 2 pre-rewrite files → 4 files now (none kept byte-identical); before the rewrite Snow lacked the Lite-only 2025-05-22 variant; earlier gold-file change: [d79b85e](https://github.com/xlang-ai/Spider2/commit/d79b85e97be4bf68f62ba1e87e77531bdb3719c6) 2025-05-22; eval line changed in bulk; Lite gold SQL exists, never edited | No | none |
| bq002 (Nov 18 audit) | [#98](https://github.com/xlang-ai/Spider2/issues/98) (2025-06-12, open) asks why sf_bq002 has `_a`/`_b`; maintainer: multiple answers "due to question ambiguity or data version issues" (unchanged since Nov 18) | Bulk commits: 2 pre-rewrite files → 3 files now (none kept byte-identical); eval line changed in bulk; Lite gold SQL exists, never edited | No | General statement only (#98) |
| bq035 (Nov 18 audit) | none | Bulk commits: 1 pre-rewrite file → 2 files now (none kept byte-identical); eval line changed in bulk; Lite gold SQL exists, never edited | No | Question edited 2025-05-21 (logged) |
| bq051 (Nov 18 audit) | [PR #211](https://github.com/xlang-ai/Spider2/pull/211) uses sf_bq051 as a test fixture only | Bulk commits: 1 pre-rewrite file → 1 now (none kept byte-identical); eval line changed in bulk; Lite gold SQL none | No | none |
| bq055 (Nov 18 audit) | none | Bulk commits: 2 pre-rewrite files → 6 files now (none kept byte-identical); before the rewrite Snow lacked the Lite-only 2025-05-22 variant; earlier gold-file change: [d79b85e](https://github.com/xlang-ai/Spider2/commit/d79b85e97be4bf68f62ba1e87e77531bdb3719c6) 2025-05-22; earlier eval change: [84b0c22](https://github.com/xlang-ai/Spider2/commit/84b0c220c465c23910a2a5e20dd4d471c0478a87) 2025-05-21; eval line changed in bulk; Lite gold SQL none | No | Implicit: eval config changed 2025-05-21 (logged) |
| bq208 (Nov 18 audit) | none | Bulk commits: 1 pre-rewrite file → 2 files now (none kept byte-identical); eval line changed in bulk; Lite gold SQL none | No | none |
| ga010 (Nov 18 audit) | [PR #191](https://github.com/xlang-ai/Spider2/pull/191) shows sf_ twin only as an unchanged context line | Bulk commits: 1 pre-rewrite file → 4 files now (none kept byte-identical); eval line changed in bulk; Lite gold SQL exists, never edited | No | none |
| bq424 (Nov 18 audit) | none | Bulk commits: 1 pre-rewrite file → 4 files now (none kept byte-identical); eval line changed in bulk; Lite gold SQL exists, never edited | No | none |
| bq389 (Nov 18 audit) | [#151](https://github.com/xlang-ai/Spider2/issues/151): a condition column index (6) beyond a 4-column gold file (unchanged since Nov 18; still no reply) | Bulk commits: 1 pre-rewrite file → 7 files now (none kept byte-identical); eval line unchanged in bulk; Lite gold SQL exists, never edited | No | none |
| bq356 (Nov 18 audit) | [PR #137](https://github.com/xlang-ai/Spider2/pull/137) shows sf_bq356 only as a context line | Bulk commits: 1 pre-rewrite file → 2 files now (none kept byte-identical); eval line changed in bulk; Lite gold SQL none | No | none |

### Inferences
- **The maintainers fixed the question, not the gold.** All three ambiguity reports (bq275, bq019, bq363) were handled by rewording the question; none was handled by declaring the gold wrong or by changing the gold file at the time. The Nov 2025 rewrite changed all three golds months later with no reference to the threads.
  - For bq019 the rewrite accepted the very answer the maintainer had rejected in #68.
  - Inference: the Nov 2025 file sets were assembled from several solutions without re-checking earlier issue decisions.
  - `bq019_d.csv` has Snowflake-style upper-case headers (`TOTAL_DISCHARGES`). This suggests, without proving it, that the file came from a Snowflake run.
- **bq363's final wording endorses the gold's grouping.** The final question text (2025-08-05: groups with "a similar number of distinct minute values") describes the grouping in the gold SQL the maintainer quoted, and drops the reporter's equal-trips reading. So the official record treats the gold logic as intended. That fits our verdict, which blames live-table drift rather than the logic.
- **PR #191 and our audit agree on bq009, bq275 and ga014, for different reasons.** Both say these golds cannot be reproduced from today's data. PR #191 calls it drift; our audit says the files are wrong (bq009, bq275) or use the wrong method (ga014). Background knowledge, not verified here: the GA360 sample (2016–2017) and the GA4 obfuscated sample (Nov 2020–Jan 2021) are historical exports, so drift is an unlikely cause for these three.
- **PR #191's other four "drift" symptoms match what the Nov 2025 rewrite did, as our audit describes it:**
  - sf_bq130 "granularity shifted from county-level to state-level": the new files add a state ranking to the old five-county answer.
  - sf_bq165 "Cohort total … shifted": the new files use a 3,377-sample cohort instead of 783.
  - sf_bq102 "start position moved": the new files pool exomes and genomes, 184/166 positions instead of 48.
  - sf_bq366 "Same rows as gold, different ordering": the new files have 901–4,426 rows instead of 17.
  - The PR was written in April–May 2026, so it compared against the post-rewrite golds. Inference: these symptoms are at least as consistent with the gold replacement as with changes in the data.
- **No official acknowledgment exists that any of the 73 golds is wrong.** The only explicit official admission is that bq363's question was ambiguous.

### Gaps
- Maintainers have not answered #151 or PR #191, so whether they accept the bq169 config problem or the drift claims is unknown.
- I did not read the EmergenceAI/Spider2-E fork, where PR #191 says its per-instance evidence lives. It is not an official source.
- Images in issues (e.g. the two in #103) were not read; the text already states the reporter's point.

## Q2. For each flagged question, which commits changed its gold files, gold SQL or eval config, and were the Nov 2025 rewrites the only changes?

### Takeaway
- **Bulk rewrite.** For all 73 questions, the bulk commits (Snow 2025-10-29, Lite 2025-11-02) replaced every gold CSV. Only bq376 kept its old file, renamed to `_b`.
- **Eval config.** The same commits changed the eval line of 63 questions: 36 `condition_cols` changes and 27 where only `ignore_order` changed to true. They left 10 lines unchanged. At `main` every one of the 73 has `ignore_order: true`.
- **Earlier changes (Jan–May 2025).** 14 of the 60 new questions also had earlier gold-file or eval changes, most of them missing from the update log:
  - a 2025-05-22 Lite-only second variant: bq022, bq034, bq169, bq278, bq293, bq432;
  - percent-format variants (2025-02-13): bq108, bq287, ga022;
  - answer edits (2025-01-22/28): ga019, ga022, bq054, bq293;
  - eval-only changes: bq019, bq419, bq220.
- **Gold SQL.** No gold SQL of any of the 73 was ever edited after it was added. 45 have a Lite gold SQL; none has a Snow gold SQL.
- **Lite and Snow diverged for five months.** For 8 of the 73 (the six above plus bq055 and bq308) the Lite and Snow golds differed from 2025-05-22 until the rewrite. The update log claims the two are always updated together.

### Cited Findings

#### What the bulk commits did to the 73
- **Lite, 5fa8a517 (2025-11-02, "update spider2lite eval")** changed gold files of all 73 questions.
  - git's rename detection pairs some old files with new ones at partial similarity, but their contents changed: bq019 → `_b` (90%), bq362 → `_b` (94%), bq064 → `_b` (84%), bq326 → `_b` (82%), bq419 → `_c` (65%), bq330 → `_a` (60%), bq198 → `_d` (51%), bq053 → `_b` (50%).
  - Only bq376's old file was kept unchanged (100% rename to `bq376_b.csv`).
  - Two variants were deleted outright: `bq202_c.csv` and the Lite-only `bq293_b.csv`.
  - [commit 5fa8a517](https://github.com/xlang-ai/Spider2/commit/5fa8a5179c411c22ff8fd902c9e01c5bc2bf6c47)
- **Snow, 575a7a4f (2025-10-29, "update 1029")** made the same changes to the 73 sf_ twins. After both commits, every Lite gold file of the 73 is byte-identical to its twin's (md5 compared at `main`). — [commit 575a7a4f](https://github.com/xlang-ai/Spider2/commit/575a7a4fab3515fc81e806481cd2164d05a26292)
- **Eval lines unchanged by both bulk commits (10):** bq203, bq275, ga005, ga014, bq162, bq227, bq362, bq102, bq354, bq389.
- **Eval lines where only `ignore_order` changed (27):** bq108, bq326, bq374, bq419, ga030, ga031, bq076, bq103, bq112, bq161, bq186, bq290, bq360, bq461, ga004, ga020, bq008, bq090, bq185, bq278, bq330, ga019, bq287, ga009, bq151, ga010, bq356.
- **Eval lines where `condition_cols` changed (36):** the rest. Lite and Snow eval lines are identical for all 73 at `main`. — [spider2lite_eval.jsonl at main](https://github.com/xlang-ai/Spider2/blob/cafb867313aab4e674652054198f383cf4018943/spider2-lite/evaluation_suite/gold/spider2lite_eval.jsonl)
- **Commit messages and update log.** Neither bulk commit message explains per-question changes. The update log has no entry after 2025-08-06. — [data update log](https://docs.google.com/document/d/1a69mxO7m1nMndXp8H_-aggvYDbcbiS3rV9GPXEw-DeM/edit?usp=sharing)

#### Gold changes before the bulk rewrite (all of them, for the 73)
- **[4c41c40](https://github.com/xlang-ai/Spider2/commit/4c41c40b3e7df06c98c818e1648fb4cfd07295c0) (2025-01-22, "update lite and snow examples 0121"):**
  - ga019's single file became `_a`/`_b` (70.45712127 / 70.5705).
  - ga022 gained `_b` (a one-column form of the same three rates).
  - Logged as "2025-01-21: … answer edit: ga013, ga011, ga019, ga022". — [data update log](https://docs.google.com/document/d/1a69mxO7m1nMndXp8H_-aggvYDbcbiS3rV9GPXEw-DeM/edit?usp=sharing)
- **[8208a4d](https://github.com/xlang-ai/Spider2/commit/8208a4d8091f764f32303b75a05a3594035d2318) (2025-01-28, "update snow"):**
  - bq054 gained a new `_a` (the old file became `_b`); bq293's file was modified. Both in Lite and Snow.
  - bq293 is in the log's 2025-01-28 id list. bq054 appears only in the 2025-02-10 list.
- **[c0ddf3d](https://github.com/xlang-ai/Spider2/commit/c0ddf3d8b19ca0414592c047c0a590a980ee3071) (2025-02-13, "gold answer small change for percentage"):**
  - Percent (×100) variants added for bq108 (0.6293… / 62.93…) and bq287 (0.6395 / 63.95); ga022 gained `_c`/`_d` (22.12 / 8.18 / 6.06). In Lite and Snow.
  - No log entry for 2025-02-13.
- **[de4e5ab](https://github.com/xlang-ai/Spider2/commit/de4e5ab44d8557d0f5c1a27d1c29c67a4c1cddc3) (2025-03-11, "update bq019"):** bq019 `ignore_order` false → true, plus the question edit (#68). Logged as "2025-03-11: bq019".
- **[84b0c22](https://github.com/xlang-ai/Spider2/commit/84b0c220c465c23910a2a5e20dd4d471c0478a87) (2025-05-21):**
  - bq419 `condition_cols` [0] → [1], Lite and Snow (bq055 from the 13 also changed).
  - Commit message and log: "update eval config:bq049,bq055,bq400,bq419,ga011,…". — [data update log](https://docs.google.com/document/d/1a69mxO7m1nMndXp8H_-aggvYDbcbiS3rV9GPXEw-DeM/edit?usp=sharing)
- **[d79b85e](https://github.com/xlang-ai/Spider2/commit/d79b85e97be4bf68f62ba1e87e77531bdb3719c6) (2025-05-22, "update lite eval bq022 bq034 bq055 bq169 bq278 bq293 bq308 bq396 bq432"):**
  - Second variants added in Lite only, by renaming the old file to `_a` and adding `_b`, for bq022, bq034 (457 stations), bq169, bq278, bq293 and bq432 (and bq055, bq308 from the 13).
  - Snow was not changed. Before 575a7a4f, `sf_bq034.csv` still had one 445-station file while Lite had two.
  - No log entry for 2025-05-22.
- **[1ba1fa0](https://github.com/xlang-ai/Spider2/commit/1ba1fa0aabfb9d9830e1e226f24f42e5d48cb6c7) (2025-05-22, same message):**
  - Changes only bq220's Lite eval line (`ignore_order` false → true), although the message never names bq220.
  - The Snow line stayed false until 575a7a4f. Not logged.
- **Contradiction with the log.** The log states "**Spider2-lite** and **Spider2-snow** are updated simultaneously. If **bq341** is updated, **sf_bq341** will be updated by default as well." d79b85e and 1ba1fa0 contradict this for 9 of the 73. — [data update log](https://docs.google.com/document/d/1a69mxO7m1nMndXp8H_-aggvYDbcbiS3rV9GPXEw-DeM/edit?usp=sharing)
- **Question-only edits** (gold untouched): af13359 (bq275, #62), b92f19e (bq363, #103), 2486c23 (2025-04-19, "fix bq287 bq454 schema"; changes bq287's `db` from "fec" to "fda" and bq202's from "new_york" to "new_york_plus"), and the bulk question rewrites of 2025-01-28 and 2025-02-10. — [commit 2486c23](https://github.com/xlang-ai/Spider2/commit/2486c230e5414be808730ab82796dc6ad9bd9fbc)
- **0a269ea (2025-07-14).** The log's "2025-07-12: … sf_bq112, add table, fix gold table" refers to the oracle "gold tables" lists. Commit 0a269ea ("update gold tables and some questions and documents") edits bq112's entry in `methods/gold-tables/…jsonl`. bq112's gold answer files were not touched until 5fa8a517. — [commit 0a269ea](https://github.com/xlang-ai/Spider2/commit/0a269ea418b3f17960f613001625043f8a52212c)

#### Gold SQL and first publication
- **Lite gold SQL** exists for 45 of the 73 (36 of the 60). It was added in [d9d2878](https://github.com/xlang-ai/Spider2/commit/d9d287824b95a6048d0d93a3c35590748dd0880b) (2024-11-13, "release some gold SQLs"), [c359b6b](https://github.com/xlang-ai/Spider2/commit/c359b6bacff82d00fac22d3c8ed94fe485fc82a7) (2025-01-08, ga020) or [d72b6a2](https://github.com/xlang-ai/Spider2/commit/d72b6a2f29079cd3f6abb72dc89eff3216cb5394) (2025-02-27, "add more gold SQL"). None was modified afterwards.
- None of the 73 has a Snow gold SQL at `main`.
- **First publication.** 31 of the 73 were first published in the 2024-11-08 release ([c62529c](https://github.com/xlang-ai/Spider2/commit/c62529ceb020dbde672e09be5ce28bf0787fc2bd)); 42 on 2024-12-12 ([ef559e1](https://github.com/xlang-ai/Spider2/commit/ef559e1c56c8bb13d12ed3d97a5c5481c05690d7) Lite, "upload spider2 full examples and answer"; [9615ebf](https://github.com/xlang-ai/Spider2/commit/9615ebfbe8bcafcd690321a560e98737f5105ff0) Snow, "release gold answers").

#### Short pre-rewrite golds (Lite, at 76b85e5d, the parent of 5fa8a517)
These are the values our audit calls "pre-rewrite gold". Snow's pre-rewrite file was byte-identical except where noted in the records. — [pre-rewrite exec_result tree](https://github.com/xlang-ai/Spider2/tree/76b85e5d225fdae2c8f335a8f2eac30ee17d617c/spider2-lite/evaluation_suite/gold/exec_result)
- bq009 `(direct), 118015.76`
- bq019: NEW YORK 21656, BOSTON 18324, BALTIMORE 23056
- bq108 `0.62931034482758619` (`_a`) and `62.931034482758619` (`_b`)
- bq203 (`_a`): Manhattan 25 / 6 / 24.0; Brooklyn 75 / 12 / 16.0; Queens 18 / 2 / 11.11; Bronx 30 / 3 / 10.0. `_b` is the same with fractions.
- bq326 `113`
- bq374 `0.30848403950198222`
- bq419: Te 24336, Mi 16762, Ok 14064, Ne 11811, Ka 8941
- ga022: 0.2212 / 0.0818 / 0.0606 (four files: wide and long, fraction and ×100)
- ga030 `2018-07-09`
- ga031 `2.214242968`
- bq076 `1106`
- bq103 `4.533, 5604, 7917038, 790936430, "PCSK9, USP24"`
- bq112 `76.3, 57.07`
- bq161 `40`
- bq198: University of California, Los Angeles 6; University of Kentucky 6; Texas Southern University 5; University of Pennsylvania 5; Western Kentucky University 5
- bq202 `Pershing Square North, 3, 17` (`_a`), `3, 17` (`_b`), `3,` / `17` (`_c`)
- bq360 `Psychiatry`
- bq362: Flash Cab, Taxi Affiliation Services, Chicago Carriage Cab Corp
- ga004 `45.37456968`
- ga020 `level_reset_quickplay`
- bq008 `/google+redesign/apparel/men++s/men++s+outerwear, 2848.4730000495911`
- bq090 `0.02306944977`
- bq130: Cook, Lake, DuPage, Kane, Will
- bq185 `127.86190476190477`
- bq330 `80501`
- bq354: Vitiligo 1.3485, Psoriasis 1.7188, Acne 1.1599, Atopic dermatitis 2.6032
- bq393 `gaborcselle, 213`
- ga019 `70.45712127` (`_a`), `70.5705` (`_b`)
- bq287 `0.6395` (`_a`), `63.95` (`_b`)
- ga009 `0.69250826822604616`
- Larger pre-rewrite files (row counts) are given in the records below. Examples: bq275, 230 visitor ids; bq102, 48 positions; bq366, 17 rows; bq094, 1,532 rows; bq067, 9,874 rows.

#### Static check of eval configs against gold files at `main`
- Among the 73, only two configurations are structurally inconsistent with their files:
  - bq169: 5 `condition_cols` entries for 4 files; the extra entry is ignored.
  - bq389: indices 1–6 on files with 3–4 columns. This raises an exception, and the instance scores 0 unless the prediction matches the 7-column `_a`, which is tried first.
- Every other index is within range of its file. — [evaluate.py L67–81, L113–116](https://github.com/xlang-ai/Spider2/blob/cafb867313aab4e674652054198f383cf4018943/spider2-lite/evaluation_suite/evaluate.py#L67-L130)

#### Per-question commit records (generated from git; all hashes link to the commit)
Notes on these records:
- "Lite eval line" lists the value at first release and then each later change of `condition_cols` or `ignore_order`; changes to the `toks` field are omitted.
- "first published in the Nov 2024 release" means the file was added on 2024-11-08 in a folder that became `gold/` on 2024-11-10.
- Question-text edit dates are context only.

#### bq009 — our verdict: gold_wrong
- Our audit flag (not an official source): Both files give 4,659.15, which is not the difference between any two of (direct)'s 2017 monthly totals; the gold SQL, both pre-rewrite golds (Lite and Snow) and lanes 0-2 give 118,015.76.
- Lite gold SQL: added [d72b6a2](https://github.com/xlang-ai/Spider2/commit/d72b6a2f29079cd3f6abb72dc89eff3216cb5394) (2025-02-27); never modified afterwards
- Lite gold CSV commits: [ef559e1](https://github.com/xlang-ai/Spider2/commit/ef559e1c56c8bb13d12ed3d97a5c5481c05690d7) (2024-12-12) "upload spider2 full examples and answer": added bq009.csv → [5fa8a51](https://github.com/xlang-ai/Spider2/commit/5fa8a5179c411c22ff8fd902c9e01c5bc2bf6c47) (2025-11-02) "update spider2lite eval": deleted bq009.csv; added bq009_a.csv; added bq009_b.csv
- Lite eval line: cc=[], ignore_order=false at first release; [5fa8a51](https://github.com/xlang-ai/Spider2/commit/5fa8a5179c411c22ff8fd902c9e01c5bc2bf6c47) (2025-11-02): cc=[], ignore_order=false → cc=[1], ignore_order=true
- Snow (sf_bq009) gold CSV commits: [9615ebf](https://github.com/xlang-ai/Spider2/commit/9615ebfbe8bcafcd690321a560e98737f5105ff0) (2024-12-12) "release gold answers": added sf_bq009.csv → [575a7a4](https://github.com/xlang-ai/Spider2/commit/575a7a4fab3515fc81e806481cd2164d05a26292) (2025-10-29) "update 1029": deleted sf_bq009.csv; added sf_bq009_a.csv; added sf_bq009_b.csv; no Snow gold SQL
- Snow eval line: cc=[], ignore_order=false at first release; [575a7a4](https://github.com/xlang-ai/Spider2/commit/575a7a4fab3515fc81e806481cd2164d05a26292) (2025-10-29): cc=[], ignore_order=false → cc=[1], ignore_order=true
- Pre-rewrite gold (Lite, at 5fa8a517^): `bq009.csv`: `source,diff_revenue | (direct),118015.76`
- Gold at main: 2 file(s) (_a, _b), byte-identical to the Snow twin's; no pre-rewrite file survives byte-for-byte
- Question-text edits (context): Lite 2025-02-10; Snow 2025-02-10, 2025-04-01, 2025-07-14

#### bq019 — our verdict: gold_wrong
- Our audit flag (not an official source): File d, the only file the lanes match, groups providers by city name alone, so its third 'city' SPRINGFIELD (3,540 discharges) pools Springfields in several states; the three largest cities are New York NY, Boston MA and Baltimore…
- Lite gold SQL: none in the repo (never published)
- Lite gold CSV commits: [ef559e1](https://github.com/xlang-ai/Spider2/commit/ef559e1c56c8bb13d12ed3d97a5c5481c05690d7) (2024-12-12) "upload spider2 full examples and answer": added bq019.csv → [5fa8a51](https://github.com/xlang-ai/Spider2/commit/5fa8a5179c411c22ff8fd902c9e01c5bc2bf6c47) (2025-11-02) "update spider2lite eval": added bq019_a.csv; renamed bq019.csv → bq019_b.csv; added bq019_c.csv; added bq019_d.csv
- Lite eval line: cc=[4], ignore_order=false at first release; [de4e5ab](https://github.com/xlang-ai/Spider2/commit/de4e5ab44d8557d0f5c1a27d1c29c67a4c1cddc3) (2025-03-11): cc=[4], ignore_order=false → cc=[4], ignore_order=true; [5fa8a51](https://github.com/xlang-ai/Spider2/commit/5fa8a5179c411c22ff8fd902c9e01c5bc2bf6c47) (2025-11-02): cc=[4], ignore_order=true → cc=[[4],[4],[3],[2]], ignore_order=true
- Snow (sf_bq019) gold CSV commits: [9615ebf](https://github.com/xlang-ai/Spider2/commit/9615ebfbe8bcafcd690321a560e98737f5105ff0) (2024-12-12) "release gold answers": added sf_bq019.csv → [575a7a4](https://github.com/xlang-ai/Spider2/commit/575a7a4fab3515fc81e806481cd2164d05a26292) (2025-10-29) "update 1029": added sf_bq019_a.csv; renamed sf_bq019.csv → sf_bq019_b.csv; added sf_bq019_c.csv; added sf_bq019_d.csv; no Snow gold SQL
- Snow eval line: cc=[4], ignore_order=false at first release; [de4e5ab](https://github.com/xlang-ai/Spider2/commit/de4e5ab44d8557d0f5c1a27d1c29c67a4c1cddc3) (2025-03-11): cc=[4], ignore_order=false → cc=[4], ignore_order=true; [575a7a4](https://github.com/xlang-ai/Spider2/commit/575a7a4fab3515fc81e806481cd2164d05a26292) (2025-10-29): cc=[4], ignore_order=true → cc=[[4],[4],[3],[2]], ignore_order=true
- Pre-rewrite gold (Lite, at 5fa8a517^): `bq019.csv`: `Diagnosis,City,State,City_Rank,Citywise_Avg_Payments | 470 - MAJOR JOINT REPLACEMENT OR REATTACHMENT OF LOWER EXTREMITY W/O MCC,NEW YORK,NY,1,21656 | 470 - MAJOR JOINT REPLACEMENT OR REATTACHMENT OF LOWER EXTREMITY W/O MCC,BOSTON,MA,2,18324 | 470 - MAJOR JOINT REPLACEMENT OR REATTACHMENT OF LOWER EXTREMITY W/O MCC,BALTIMORE,MD,3,23056`
- Gold at main: 4 file(s) (_a, _b, _c, _d), byte-identical to the Snow twin's; no pre-rewrite file survives byte-for-byte
- Question-text edits (context): Lite 2025-01-28, 2025-02-10, 2025-03-11, 2025-04-01; Snow 2025-01-28, 2025-02-10, 2025-03-11, 2025-04-01, 2025-07-14

#### bq034 — our verdict: gold_wrong
- Our audit flag (not an official source): The accepted list (445 stations) is a Nov 2024 snapshot of a station table that keeps growing: the rewrite deleted the May 2025 file with 457 stations, made file b the first 100 IDs of the old list, and today's table has 462 stati…
- Lite gold SQL: added [d72b6a2](https://github.com/xlang-ai/Spider2/commit/d72b6a2f29079cd3f6abb72dc89eff3216cb5394) (2025-02-27); never modified afterwards
- Lite gold CSV commits: first published in the Nov 2024 release ([c62529c](https://github.com/xlang-ai/Spider2/commit/c62529ceb020dbde672e09be5ce28bf0787fc2bd) (2024-11-08), moved into `gold/` by [f8be2c6](https://github.com/xlang-ai/Spider2/commit/f8be2c664d6ebefc3da0af4d5e495003ef9c377f) (2024-11-10)) → [d79b85e](https://github.com/xlang-ai/Spider2/commit/d79b85e97be4bf68f62ba1e87e77531bdb3719c6) (2025-05-22) "update lite eval bq022 bq034 bq055 bq169": renamed bq034.csv → bq034_a.csv; added bq034_b.csv → [5fa8a51](https://github.com/xlang-ai/Spider2/commit/5fa8a5179c411c22ff8fd902c9e01c5bc2bf6c47) (2025-11-02) "update spider2lite eval": modified bq034_a.csv; modified bq034_b.csv
- Lite eval line: cc=[0,1], ignore_order=true at first release; [5fa8a51](https://github.com/xlang-ai/Spider2/commit/5fa8a5179c411c22ff8fd902c9e01c5bc2bf6c47) (2025-11-02): cc=[0,1], ignore_order=true → cc=[], ignore_order=true
- Snow (sf_bq034) gold CSV commits: [d09411d](https://github.com/xlang-ai/Spider2/commit/d09411d5f6e670a7e0270299bcf0a06138cb5751) (2024-11-09) "update examples 1108": added sf_bq034.csv → [575a7a4](https://github.com/xlang-ai/Spider2/commit/575a7a4fab3515fc81e806481cd2164d05a26292) (2025-10-29) "update 1029": deleted sf_bq034.csv; added sf_bq034_a.csv; added sf_bq034_b.csv; no Snow gold SQL
- Snow eval line: cc=[0,1], ignore_order=true at first release; [575a7a4](https://github.com/xlang-ai/Spider2/commit/575a7a4fab3515fc81e806481cd2164d05a26292) (2025-10-29): cc=[0,1], ignore_order=true → cc=[], ignore_order=true
- Pre-rewrite gold (Lite, at 5fa8a517^): `bq034_a.csv`: 445 data rows, header `id,name,state,loc,dist_meters,rank`; `bq034_b.csv`: 457 data rows, header `id,name,state,loc,dist_meters,rank`. **Snow differed** (at 575a7a4f^): `sf_bq034.csv`: 445 data rows, header `id,name,state,loc,dist_meters,rank`
- Gold at main: 2 file(s) (_a, _b), byte-identical to the Snow twin's; no pre-rewrite file survives byte-for-byte
- Question-text edits (context): Lite none after first release; Snow none after first release

#### bq108 — our verdict: gold_wrong
- Our audit flag (not an official source): Both files identify people by person_number alone, but FARS numbers persons from 001 again in every vehicle and separately for non-motorists, so the 'more than one distinct person' filter drops crashes such as two single-occupant …
- Lite gold SQL: none in the repo (never published)
- Lite gold CSV commits: first published in the Nov 2024 release ([c62529c](https://github.com/xlang-ai/Spider2/commit/c62529ceb020dbde672e09be5ce28bf0787fc2bd) (2024-11-08), moved into `gold/` by [f8be2c6](https://github.com/xlang-ai/Spider2/commit/f8be2c664d6ebefc3da0af4d5e495003ef9c377f) (2024-11-10)) → [c0ddf3d](https://github.com/xlang-ai/Spider2/commit/c0ddf3d8b19ca0414592c047c0a590a980ee3071) (2025-02-13) "gold answer small change for percentage": renamed bq108.csv → bq108_a.csv; added bq108_b.csv → [5fa8a51](https://github.com/xlang-ai/Spider2/commit/5fa8a5179c411c22ff8fd902c9e01c5bc2bf6c47) (2025-11-02) "update spider2lite eval": modified bq108_a.csv; modified bq108_b.csv
- Lite eval line: cc=[], ignore_order=false at first release; [5fa8a51](https://github.com/xlang-ai/Spider2/commit/5fa8a5179c411c22ff8fd902c9e01c5bc2bf6c47) (2025-11-02): cc=[], ignore_order=false → cc=[], ignore_order=true
- Snow (sf_bq108) gold CSV commits: [d09411d](https://github.com/xlang-ai/Spider2/commit/d09411d5f6e670a7e0270299bcf0a06138cb5751) (2024-11-09) "update examples 1108": added sf_bq108.csv → [c0ddf3d](https://github.com/xlang-ai/Spider2/commit/c0ddf3d8b19ca0414592c047c0a590a980ee3071) (2025-02-13) "gold answer small change for p": renamed sf_bq108.csv → sf_bq108_a.csv; added sf_bq108_b.csv → [575a7a4](https://github.com/xlang-ai/Spider2/commit/575a7a4fab3515fc81e806481cd2164d05a26292) (2025-10-29) "update 1029": modified sf_bq108_a.csv; modified sf_bq108_b.csv; no Snow gold SQL
- Snow eval line: cc=[], ignore_order=false at first release; [575a7a4](https://github.com/xlang-ai/Spider2/commit/575a7a4fab3515fc81e806481cd2164d05a26292) (2025-10-29): cc=[], ignore_order=false → cc=[], ignore_order=true
- Pre-rewrite gold (Lite, at 5fa8a517^): `bq108_a.csv`: `output | 0.62931034482758619`; `bq108_b.csv`: `output | 62.931034482758619`
- Gold at main: 2 file(s) (_a, _b), byte-identical to the Snow twin's; no pre-rewrite file survives byte-for-byte
- Question-text edits (context): Lite 2025-01-28, 2025-02-10; Snow 2025-01-28, 2025-02-10, 2025-04-01, 2025-07-14

#### bq120 — our verdict: gold_wrong
- Our audit flag (not an official source): File d, the only file lane 2 matches, ranks single SNAP office rows instead of counties, so it omits Cook County IL (480,564 households over 30 office rows, the second-largest county total) and puts San Diego (135,503) tenth.
- Lite gold SQL: added [d72b6a2](https://github.com/xlang-ai/Spider2/commit/d72b6a2f29079cd3f6abb72dc89eff3216cb5394) (2025-02-27); never modified afterwards
- Lite gold CSV commits: [ef559e1](https://github.com/xlang-ai/Spider2/commit/ef559e1c56c8bb13d12ed3d97a5c5481c05690d7) (2024-12-12) "upload spider2 full examples and answer": added bq120.csv → [5fa8a51](https://github.com/xlang-ai/Spider2/commit/5fa8a5179c411c22ff8fd902c9e01c5bc2bf6c47) (2025-11-02) "update spider2lite eval": deleted bq120.csv; added bq120_a.csv; added bq120_b.csv; added bq120_c.csv; added bq120_d.csv
- Lite eval line: cc=[0,3], ignore_order=false at first release; [5fa8a51](https://github.com/xlang-ai/Spider2/commit/5fa8a5179c411c22ff8fd902c9e01c5bc2bf6c47) (2025-11-02): cc=[0,3], ignore_order=false → cc=[[4],[4],[3],[4]], ignore_order=true
- Snow (sf_bq120) gold CSV commits: [9615ebf](https://github.com/xlang-ai/Spider2/commit/9615ebfbe8bcafcd690321a560e98737f5105ff0) (2024-12-12) "release gold answers": added sf_bq120.csv → [575a7a4](https://github.com/xlang-ai/Spider2/commit/575a7a4fab3515fc81e806481cd2164d05a26292) (2025-10-29) "update 1029": deleted sf_bq120.csv; added sf_bq120_a.csv; added sf_bq120_b.csv; added sf_bq120_c.csv; added sf_bq120_d.csv; no Snow gold SQL
- Snow eval line: cc=[0,3], ignore_order=false at first release; [575a7a4](https://github.com/xlang-ai/Spider2/commit/575a7a4fab3515fc81e806481cd2164d05a26292) (2025-10-29): cc=[0,3], ignore_order=false → cc=[[4],[4],[3],[4]], ignore_order=true
- Pre-rewrite gold (Lite, at 5fa8a517^): `bq120.csv`: 10 data rows, header `geo_id,snap_total,households_under_20,under_20_snap_ratio`
- Gold at main: 4 file(s) (_a, _b, _c, _d), byte-identical to the Snow twin's; no pre-rewrite file survives byte-for-byte
- Question-text edits (context): Lite 2025-01-28; Snow 2025-01-28, 2025-04-01, 2025-07-14

#### bq203 — our verdict: gold_wrong
- Our audit flag (not an official source): The four accepted files contradict each other (Manhattan has 40, 13, 7 or 0 stations with an accessible entry), and files a, b and d come from exact station-name joins that can link only a minority of stations to their entrances; …
- Lite gold SQL: added [d9d2878](https://github.com/xlang-ai/Spider2/commit/d9d287824b95a6048d0d93a3c35590748dd0880b) (2024-11-13); never modified afterwards
- Lite gold CSV commits: first published in the Nov 2024 release ([c62529c](https://github.com/xlang-ai/Spider2/commit/c62529ceb020dbde672e09be5ce28bf0787fc2bd) (2024-11-08), moved into `gold/` by [f8be2c6](https://github.com/xlang-ai/Spider2/commit/f8be2c664d6ebefc3da0af4d5e495003ef9c377f) (2024-11-10)) → [5fa8a51](https://github.com/xlang-ai/Spider2/commit/5fa8a5179c411c22ff8fd902c9e01c5bc2bf6c47) (2025-11-02) "update spider2lite eval": modified bq203_a.csv; modified bq203_b.csv; added bq203_c.csv; added bq203_d.csv
- Lite eval line: cc=[0,3], ignore_order=true at first release
- Snow (sf_bq203) gold CSV commits: [d09411d](https://github.com/xlang-ai/Spider2/commit/d09411d5f6e670a7e0270299bcf0a06138cb5751) (2024-11-09) "update examples 1108": added sf_bq203_a.csv; added sf_bq203_b.csv → [575a7a4](https://github.com/xlang-ai/Spider2/commit/575a7a4fab3515fc81e806481cd2164d05a26292) (2025-10-29) "update 1029": modified sf_bq203_a.csv; modified sf_bq203_b.csv; added sf_bq203_c.csv; added sf_bq203_d.csv; no Snow gold SQL
- Snow eval line: cc=[0,3], ignore_order=true at first release
- Pre-rewrite gold (Lite, at 5fa8a517^): `bq203_a.csv`: `borough_name,num_stations,num_stations_w_compliant_entrance,percent_compliant_stations | Manhattan,25,6,24.0 | Brooklyn,75,12,16.0 | Queens,18,2,11.111111111111111 | Bronx,30,3,10.0`; `bq203_b.csv`: `borough_name,num_stations,num_stations_w_compliant_entrance,percent_compliant_stations | Manhattan,25,6,0.24 | Brooklyn,75,12,0.16 | Queens,18,2,0.1111111111111111 | Bronx,30,3,0.1`
- Gold at main: 4 file(s) (_a, _b, _c, _d), byte-identical to the Snow twin's; no pre-rewrite file survives byte-for-byte
- Question-text edits (context): Lite 2025-02-10; Snow 2025-02-10, 2025-04-01, 2025-07-14

#### bq275 — our verdict: gold_wrong
- Our audit flag (not an official source): The four files list 33, 23, 37 and 8 visitors, mutually inconsistent fragments, while 230 visitors meet the criteria over the dataset (gold SQL, pre-rewrite gold, all four lanes).
- Lite gold SQL: added [d9d2878](https://github.com/xlang-ai/Spider2/commit/d9d287824b95a6048d0d93a3c35590748dd0880b) (2024-11-13); never modified afterwards
- Lite gold CSV commits: first published in the Nov 2024 release ([c62529c](https://github.com/xlang-ai/Spider2/commit/c62529ceb020dbde672e09be5ce28bf0787fc2bd) (2024-11-08), moved into `gold/` by [f8be2c6](https://github.com/xlang-ai/Spider2/commit/f8be2c664d6ebefc3da0af4d5e495003ef9c377f) (2024-11-10)) → [5fa8a51](https://github.com/xlang-ai/Spider2/commit/5fa8a5179c411c22ff8fd902c9e01c5bc2bf6c47) (2025-11-02) "update spider2lite eval": deleted bq275.csv; added bq275_a.csv; added bq275_b.csv; added bq275_c.csv; added bq275_d.csv
- Lite eval line: cc=[], ignore_order=true at first release
- Snow (sf_bq275) gold CSV commits: [d09411d](https://github.com/xlang-ai/Spider2/commit/d09411d5f6e670a7e0270299bcf0a06138cb5751) (2024-11-09) "update examples 1108": added sf_bq275.csv → [575a7a4](https://github.com/xlang-ai/Spider2/commit/575a7a4fab3515fc81e806481cd2164d05a26292) (2025-10-29) "update 1029": deleted sf_bq275.csv; added sf_bq275_a.csv; added sf_bq275_b.csv; added sf_bq275_c.csv; added sf_bq275_d.csv; no Snow gold SQL
- Snow eval line: cc=[], ignore_order=true at first release
- Pre-rewrite gold (Lite, at 5fa8a517^): `bq275.csv`: 230 data rows, header `fullvisitorid`
- Gold at main: 4 file(s) (_a, _b, _c, _d), byte-identical to the Snow twin's; no pre-rewrite file survives byte-for-byte
- Question-text edits (context): Lite 2025-02-10, 2025-02-25; Snow 2025-02-10, 2025-02-25, 2025-04-01, 2025-07-14

#### bq326 — our verdict: gold_wrong
- Our audit flag (not an official source): File b accepts 65, one more than the 64 countries that meet both criteria on the stated datasets; the only reproduction in the traces counts the aggregate 'Sub-Saharan Africa (excluding high income)' (SSA) as a country, which is e…
- Lite gold SQL: none in the repo (never published)
- Lite gold CSV commits: [ef559e1](https://github.com/xlang-ai/Spider2/commit/ef559e1c56c8bb13d12ed3d97a5c5481c05690d7) (2024-12-12) "upload spider2 full examples and answer": added bq326.csv → [5fa8a51](https://github.com/xlang-ai/Spider2/commit/5fa8a5179c411c22ff8fd902c9e01c5bc2bf6c47) (2025-11-02) "update spider2lite eval": added bq326_a.csv; renamed bq326.csv → bq326_b.csv
- Lite eval line: cc=[], ignore_order=false at first release; [5fa8a51](https://github.com/xlang-ai/Spider2/commit/5fa8a5179c411c22ff8fd902c9e01c5bc2bf6c47) (2025-11-02): cc=[], ignore_order=false → cc=[], ignore_order=true
- Snow (sf_bq326) gold CSV commits: [9615ebf](https://github.com/xlang-ai/Spider2/commit/9615ebfbe8bcafcd690321a560e98737f5105ff0) (2024-12-12) "release gold answers": added sf_bq326.csv → [575a7a4](https://github.com/xlang-ai/Spider2/commit/575a7a4fab3515fc81e806481cd2164d05a26292) (2025-10-29) "update 1029": added sf_bq326_a.csv; renamed sf_bq326.csv → sf_bq326_b.csv; no Snow gold SQL
- Snow eval line: cc=[], ignore_order=false at first release; [575a7a4](https://github.com/xlang-ai/Spider2/commit/575a7a4fab3515fc81e806481cd2164d05a26292) (2025-10-29): cc=[], ignore_order=false → cc=[], ignore_order=true
- Pre-rewrite gold (Lite, at 5fa8a517^): `bq326.csv`: `country_count | 113`
- Gold at main: 2 file(s) (_a, _b), byte-identical to the Snow twin's; no pre-rewrite file survives byte-for-byte
- Question-text edits (context): Lite 2025-01-28, 2025-02-10; Snow 2025-01-28, 2025-02-10, 2025-04-01, 2025-07-14

#### bq374 — our verdict: gold_wrong
- Our audit flag (not an official source): Files a (0.152247%) and b (0.04%) imply about 836 and 220 qualifying users, while the stated definition gives about 1,690-1,710 of 549,137 new users (about 0.308%), which is also the gold SQL's own pre-rewrite output.
- Lite gold SQL: added [d72b6a2](https://github.com/xlang-ai/Spider2/commit/d72b6a2f29079cd3f6abb72dc89eff3216cb5394) (2025-02-27); never modified afterwards
- Lite gold CSV commits: first published in the Nov 2024 release ([c62529c](https://github.com/xlang-ai/Spider2/commit/c62529ceb020dbde672e09be5ce28bf0787fc2bd) (2024-11-08), moved into `gold/` by [f8be2c6](https://github.com/xlang-ai/Spider2/commit/f8be2c664d6ebefc3da0af4d5e495003ef9c377f) (2024-11-10)) → [5fa8a51](https://github.com/xlang-ai/Spider2/commit/5fa8a5179c411c22ff8fd902c9e01c5bc2bf6c47) (2025-11-02) "update spider2lite eval": deleted bq374.csv; added bq374_a.csv; added bq374_b.csv
- Lite eval line: cc=[], ignore_order=false at first release; [5fa8a51](https://github.com/xlang-ai/Spider2/commit/5fa8a5179c411c22ff8fd902c9e01c5bc2bf6c47) (2025-11-02): cc=[], ignore_order=false → cc=[], ignore_order=true
- Snow (sf_bq374) gold CSV commits: [d09411d](https://github.com/xlang-ai/Spider2/commit/d09411d5f6e670a7e0270299bcf0a06138cb5751) (2024-11-09) "update examples 1108": added sf_bq374.csv → [575a7a4](https://github.com/xlang-ai/Spider2/commit/575a7a4fab3515fc81e806481cd2164d05a26292) (2025-10-29) "update 1029": deleted sf_bq374.csv; added sf_bq374_a.csv; added sf_bq374_b.csv; no Snow gold SQL
- Snow eval line: cc=[], ignore_order=false at first release; [575a7a4](https://github.com/xlang-ai/Spider2/commit/575a7a4fab3515fc81e806481cd2164d05a26292) (2025-10-29): cc=[], ignore_order=false → cc=[], ignore_order=true
- Pre-rewrite gold (Lite, at 5fa8a517^): `bq374.csv`: `percentage_matching_criteria | 0.30848403950198222`
- Gold at main: 2 file(s) (_a, _b), byte-identical to the Snow twin's; no pre-rewrite file survives byte-for-byte
- Question-text edits (context): Lite none after first release; Snow none after first release

#### bq376 — our verdict: gold_wrong
- Our audit flag (not an official source): File a lists all 117 neighborhoods with zero crime incidents in every row (55 also with no station), against the question's filter, and file b comes from the older san_francisco.bikeshare_stations and sfpd_incidents tables, which …
- Lite gold SQL: added [d9d2878](https://github.com/xlang-ai/Spider2/commit/d9d287824b95a6048d0d93a3c35590748dd0880b) (2024-11-13); never modified afterwards
- Lite gold CSV commits: first published in the Nov 2024 release ([c62529c](https://github.com/xlang-ai/Spider2/commit/c62529ceb020dbde672e09be5ce28bf0787fc2bd) (2024-11-08), moved into `gold/` by [f8be2c6](https://github.com/xlang-ai/Spider2/commit/f8be2c664d6ebefc3da0af4d5e495003ef9c377f) (2024-11-10)) → [5fa8a51](https://github.com/xlang-ai/Spider2/commit/5fa8a5179c411c22ff8fd902c9e01c5bc2bf6c47) (2025-11-02) "update spider2lite eval": added bq376_a.csv; renamed bq376.csv → bq376_b.csv
- Lite eval line: cc=[], ignore_order=false at first release; [5fa8a51](https://github.com/xlang-ai/Spider2/commit/5fa8a5179c411c22ff8fd902c9e01c5bc2bf6c47) (2025-11-02): cc=[], ignore_order=false → cc=[1], ignore_order=true
- Snow (sf_bq376) gold CSV commits: [d09411d](https://github.com/xlang-ai/Spider2/commit/d09411d5f6e670a7e0270299bcf0a06138cb5751) (2024-11-09) "update examples 1108": added sf_bq376.csv → [575a7a4](https://github.com/xlang-ai/Spider2/commit/575a7a4fab3515fc81e806481cd2164d05a26292) (2025-10-29) "update 1029": added sf_bq376_a.csv; renamed sf_bq376.csv → sf_bq376_b.csv; no Snow gold SQL
- Snow eval line: cc=[], ignore_order=false at first release; [575a7a4](https://github.com/xlang-ai/Spider2/commit/575a7a4fab3515fc81e806481cd2164d05a26292) (2025-10-29): cc=[], ignore_order=false → cc=[1], ignore_order=true
- Pre-rewrite gold (Lite, at 5fa8a517^): `bq376.csv`: 11 data rows, header `neighborhood,station_number,crime_number`
- Gold at main: 2 file(s) (_a, _b), byte-identical to the Snow twin's; one pre-rewrite file survives unchanged
- Question-text edits (context): Lite 2025-01-28, 2025-02-10; Snow 2025-01-28, 2025-02-10, 2025-04-01, 2025-07-14

#### bq419 — our verdict: gold_wrong
- Our audit flag (not an official source): The storms tables' state column holds two-letter truncations that pool several states (Te = Tennessee + Texas, Mi = four states, Ne = six), and every gold file scores those pooled totals, so no file gives per-state counts.
- Lite gold SQL: added [d72b6a2](https://github.com/xlang-ai/Spider2/commit/d72b6a2f29079cd3f6abb72dc89eff3216cb5394) (2025-02-27); never modified afterwards
- Lite gold CSV commits: first published in the Nov 2024 release ([c62529c](https://github.com/xlang-ai/Spider2/commit/c62529ceb020dbde672e09be5ce28bf0787fc2bd) (2024-11-08), moved into `gold/` by [f8be2c6](https://github.com/xlang-ai/Spider2/commit/f8be2c664d6ebefc3da0af4d5e495003ef9c377f) (2024-11-10)) → [5fa8a51](https://github.com/xlang-ai/Spider2/commit/5fa8a5179c411c22ff8fd902c9e01c5bc2bf6c47) (2025-11-02) "update spider2lite eval": added bq419_a.csv; added bq419_b.csv; renamed bq419.csv → bq419_c.csv
- Lite eval line: cc=[0], ignore_order=false at first release; [84b0c22](https://github.com/xlang-ai/Spider2/commit/84b0c220c465c23910a2a5e20dd4d471c0478a87) (2025-05-21): cc=[0], ignore_order=false → cc=[1], ignore_order=false; [5fa8a51](https://github.com/xlang-ai/Spider2/commit/5fa8a5179c411c22ff8fd902c9e01c5bc2bf6c47) (2025-11-02): cc=[1], ignore_order=false → cc=[1], ignore_order=true
- Snow (sf_bq419) gold CSV commits: [d09411d](https://github.com/xlang-ai/Spider2/commit/d09411d5f6e670a7e0270299bcf0a06138cb5751) (2024-11-09) "update examples 1108": added sf_bq419.csv → [575a7a4](https://github.com/xlang-ai/Spider2/commit/575a7a4fab3515fc81e806481cd2164d05a26292) (2025-10-29) "update 1029": added sf_bq419_a.csv; added sf_bq419_b.csv; renamed sf_bq419.csv → sf_bq419_c.csv; no Snow gold SQL
- Snow eval line: cc=[0], ignore_order=false at first release; [84b0c22](https://github.com/xlang-ai/Spider2/commit/84b0c220c465c23910a2a5e20dd4d471c0478a87) (2025-05-21): cc=[0], ignore_order=false → cc=[1], ignore_order=false; [575a7a4](https://github.com/xlang-ai/Spider2/commit/575a7a4fab3515fc81e806481cd2164d05a26292) (2025-10-29): cc=[1], ignore_order=false → cc=[1], ignore_order=true
- Pre-rewrite gold (Lite, at 5fa8a517^): `bq419.csv`: `state,total_events | Te,24336 | Mi,16762 | Ok,14064 | Ne,11811         | Ka,8941`
- Gold at main: 3 file(s) (_a, _b, _c), byte-identical to the Snow twin's; no pre-rewrite file survives byte-for-byte
- Question-text edits (context): Lite none after first release; Snow none after first release

#### ga005 — our verdict: gold_wrong
- Our audit flag (not an official source): File b's cohorts are Sunday-to-Saturday weeks although the question says 'with weeks starting on Monday', the two files disagree in every cohort, and neither holds the plain whole-week reading; no lane is right under any reading, …
- Lite gold SQL: none in the repo (never published)
- Lite gold CSV commits: [ef559e1](https://github.com/xlang-ai/Spider2/commit/ef559e1c56c8bb13d12ed3d97a5c5481c05690d7) (2024-12-12) "upload spider2 full examples and answer": added ga005.csv → [5fa8a51](https://github.com/xlang-ai/Spider2/commit/5fa8a5179c411c22ff8fd902c9e01c5bc2bf6c47) (2025-11-02) "update spider2lite eval": deleted ga005.csv; added ga005_a.csv; added ga005_b.csv
- Lite eval line: cc=[1], ignore_order=true at first release
- Snow (sf_ga005) gold CSV commits: [9615ebf](https://github.com/xlang-ai/Spider2/commit/9615ebfbe8bcafcd690321a560e98737f5105ff0) (2024-12-12) "release gold answers": added sf_ga005.csv → [575a7a4](https://github.com/xlang-ai/Spider2/commit/575a7a4fab3515fc81e806481cd2164d05a26292) (2025-10-29) "update 1029": deleted sf_ga005.csv; added sf_ga005_a.csv; added sf_ga005_b.csv; no Snow gold SQL
- Snow eval line: cc=[1], ignore_order=true at first release
- Pre-rewrite gold (Lite, at 5fa8a517^): `ga005.csv`: 11 data rows, header `week_cohort,rentention_rate`
- Gold at main: 2 file(s) (_a, _b), byte-identical to the Snow twin's; no pre-rewrite file survives byte-for-byte
- Question-text edits (context): Lite 2025-01-22, 2025-04-01; Snow 2025-01-22, 2025-04-01, 2025-07-14

#### ga014 — our verdict: gold_wrong
- Our audit flag (not an official source): All three files count sessions by the user-level traffic_source record (the source that first acquired the user), not by the event_params the question names, which is why they list only 5 channels.
- Lite gold SQL: none in the repo (never published)
- Lite gold CSV commits: [ef559e1](https://github.com/xlang-ai/Spider2/commit/ef559e1c56c8bb13d12ed3d97a5c5481c05690d7) (2024-12-12) "upload spider2 full examples and answer": added ga014.csv → [5fa8a51](https://github.com/xlang-ai/Spider2/commit/5fa8a5179c411c22ff8fd902c9e01c5bc2bf6c47) (2025-11-02) "update spider2lite eval": deleted ga014.csv; added ga014_a.csv; added ga014_b.csv; added ga014_c.csv
- Lite eval line: cc=[], ignore_order=true at first release
- Snow (sf_ga014) gold CSV commits: [9615ebf](https://github.com/xlang-ai/Spider2/commit/9615ebfbe8bcafcd690321a560e98737f5105ff0) (2024-12-12) "release gold answers": added sf_ga014.csv → [575a7a4](https://github.com/xlang-ai/Spider2/commit/575a7a4fab3515fc81e806481cd2164d05a26292) (2025-10-29) "update 1029": deleted sf_ga014.csv; added sf_ga014_a.csv; added sf_ga014_b.csv; added sf_ga014_c.csv; no Snow gold SQL
- Snow eval line: cc=[], ignore_order=true at first release
- Pre-rewrite gold (Lite, at 5fa8a517^): `ga014.csv`: 9 data rows, header `channel_grouping_session,sessions`
- Gold at main: 3 file(s) (_a, _b, _c), byte-identical to the Snow twin's; no pre-rewrite file survives byte-for-byte
- Question-text edits (context): Lite 2025-01-22, 2025-01-28, 2025-04-01; Snow 2025-01-22, 2025-01-28, 2025-04-01, 2025-07-14

#### ga022 — our verdict: gold_wrong
- Our audit flag (not an official source): Files b and d (28.18/10.00/6.97) are computed on a 330-user cohort that leaves out the 28 users whose first open fell on 1 September before 08:00 Shanghai time; file a, which lanes 0 and 2 match, is right, so no label changes.
- Lite gold SQL: added [d9d2878](https://github.com/xlang-ai/Spider2/commit/d9d287824b95a6048d0d93a3c35590748dd0880b) (2024-11-13); never modified afterwards
- Lite gold CSV commits: first published in the Nov 2024 release ([c62529c](https://github.com/xlang-ai/Spider2/commit/c62529ceb020dbde672e09be5ce28bf0787fc2bd) (2024-11-08), moved into `gold/` by [f8be2c6](https://github.com/xlang-ai/Spider2/commit/f8be2c664d6ebefc3da0af4d5e495003ef9c377f) (2024-11-10)) → [4c41c40](https://github.com/xlang-ai/Spider2/commit/4c41c40b3e7df06c98c818e1648fb4cfd07295c0) (2025-01-22) "update lite and snow examples 0121": renamed ga022.csv → ga022_a.csv; added ga022_b.csv → [c0ddf3d](https://github.com/xlang-ai/Spider2/commit/c0ddf3d8b19ca0414592c047c0a590a980ee3071) (2025-02-13) "gold answer small change for percentage": added ga022_c.csv; added ga022_d.csv → [5fa8a51](https://github.com/xlang-ai/Spider2/commit/5fa8a5179c411c22ff8fd902c9e01c5bc2bf6c47) (2025-11-02) "update spider2lite eval": modified ga022_a.csv; modified ga022_b.csv; modified ga022_c.csv; modified ga022_d.csv
- Lite eval line: cc=[], ignore_order=false at first release; [5fa8a51](https://github.com/xlang-ai/Spider2/commit/5fa8a5179c411c22ff8fd902c9e01c5bc2bf6c47) (2025-11-02): cc=[], ignore_order=false → cc=[[1,2,3],[0,1,2],[0,1,2],[0,1,2]], ignore_order=true
- Snow (sf_ga022) gold CSV commits: [d09411d](https://github.com/xlang-ai/Spider2/commit/d09411d5f6e670a7e0270299bcf0a06138cb5751) (2024-11-09) "update examples 1108": added sf_ga022.csv → [4c41c40](https://github.com/xlang-ai/Spider2/commit/4c41c40b3e7df06c98c818e1648fb4cfd07295c0) (2025-01-22) "update lite and snow examples ": renamed sf_ga022.csv → sf_ga022_a.csv; added sf_ga022_b.csv → [c0ddf3d](https://github.com/xlang-ai/Spider2/commit/c0ddf3d8b19ca0414592c047c0a590a980ee3071) (2025-02-13) "gold answer small change for p": added sf_ga022_c.csv; added sf_ga022_d.csv → [575a7a4](https://github.com/xlang-ai/Spider2/commit/575a7a4fab3515fc81e806481cd2164d05a26292) (2025-10-29) "update 1029": modified sf_ga022_a.csv; modified sf_ga022_b.csv; modified sf_ga022_c.csv; modified sf_ga022_d.csv; no Snow gold SQL
- Snow eval line: cc=[], ignore_order=false at first release; [575a7a4](https://github.com/xlang-ai/Spider2/commit/575a7a4fab3515fc81e806481cd2164d05a26292) (2025-10-29): cc=[], ignore_order=false → cc=[[1,2,3],[0,1,2],[0,1,2],[0,1,2]], ignore_order=true
- Pre-rewrite gold (Lite, at 5fa8a517^): `ga022_a.csv`: `week_1_pct,week_2_pct,week_3_pct | 0.22121212121212122,0.081818181818181818,0.060606060606060608`; `ga022_b.csv`: `answer | 0.22121212121212122 | 0.081818181818181818 | 0.060606060606060608`; `ga022_c.csv`: `week_1_pct,week_2_pct,week_3_pct | 22.121212121212122,8.1818181818181818,6.0606060606060608`; `ga022_d.csv`: `answer | 22.121212121212122 | 8.1818181818181818 | 6.0606060606060608`
- Gold at main: 4 file(s) (_a, _b, _c, _d), byte-identical to the Snow twin's; no pre-rewrite file survives byte-for-byte
- Question-text edits (context): Lite 2025-02-10; Snow 2025-02-10, 2025-04-01, 2025-07-14

#### ga030 — our verdict: gold_wrong
- Our audit flag (not an official source): File a's answer 2018-07-02 arises only when first sessions are searched from July 2 onward, which puts every user already active that week into the 07-02 cohort; lane 3 matches file a this way and leaves both lists.
- Lite gold SQL: none in the repo (never published)
- Lite gold CSV commits: [ef559e1](https://github.com/xlang-ai/Spider2/commit/ef559e1c56c8bb13d12ed3d97a5c5481c05690d7) (2024-12-12) "upload spider2 full examples and answer": added ga030.csv → [5fa8a51](https://github.com/xlang-ai/Spider2/commit/5fa8a5179c411c22ff8fd902c9e01c5bc2bf6c47) (2025-11-02) "update spider2lite eval": deleted ga030.csv; added ga030_a.csv; added ga030_b.csv; added ga030_c.csv
- Lite eval line: cc=[], ignore_order=false at first release; [5fa8a51](https://github.com/xlang-ai/Spider2/commit/5fa8a5179c411c22ff8fd902c9e01c5bc2bf6c47) (2025-11-02): cc=[], ignore_order=false → cc=[], ignore_order=true
- Snow (sf_ga030) gold CSV commits: [9615ebf](https://github.com/xlang-ai/Spider2/commit/9615ebfbe8bcafcd690321a560e98737f5105ff0) (2024-12-12) "release gold answers": added sf_ga030.csv → [575a7a4](https://github.com/xlang-ai/Spider2/commit/575a7a4fab3515fc81e806481cd2164d05a26292) (2025-10-29) "update 1029": deleted sf_ga030.csv; added sf_ga030_a.csv; added sf_ga030_b.csv; added sf_ga030_c.csv; no Snow gold SQL
- Snow eval line: cc=[], ignore_order=false at first release; [575a7a4](https://github.com/xlang-ai/Spider2/commit/575a7a4fab3515fc81e806481cd2164d05a26292) (2025-10-29): cc=[], ignore_order=false → cc=[], ignore_order=true
- Pre-rewrite gold (Lite, at 5fa8a517^): `ga030.csv`: `output | 2018-07-09`
- Gold at main: 3 file(s) (_a, _b, _c), byte-identical to the Snow twin's; no pre-rewrite file survives byte-for-byte
- Question-text edits (context): Lite 2025-01-22, 2025-01-28; Snow 2025-01-22, 2025-01-28, 2025-04-01, 2025-07-14

#### ga031 — our verdict: gold_wrong
- Our audit flag (not an official source): Both files divide the 14 converting visits by 1,146 or 1,166, more than the 805 visits that viewed the Home page at all, so their denominators count Home page views rather than the visits the question asks about.
- Lite gold SQL: none in the repo (never published)
- Lite gold CSV commits: [ef559e1](https://github.com/xlang-ai/Spider2/commit/ef559e1c56c8bb13d12ed3d97a5c5481c05690d7) (2024-12-12) "upload spider2 full examples and answer": added ga031.csv → [5fa8a51](https://github.com/xlang-ai/Spider2/commit/5fa8a5179c411c22ff8fd902c9e01c5bc2bf6c47) (2025-11-02) "update spider2lite eval": deleted ga031.csv; added ga031_a.csv; added ga031_b.csv
- Lite eval line: cc=[], ignore_order=false at first release; [5fa8a51](https://github.com/xlang-ai/Spider2/commit/5fa8a5179c411c22ff8fd902c9e01c5bc2bf6c47) (2025-11-02): cc=[], ignore_order=false → cc=[], ignore_order=true
- Snow (sf_ga031) gold CSV commits: [9615ebf](https://github.com/xlang-ai/Spider2/commit/9615ebfbe8bcafcd690321a560e98737f5105ff0) (2024-12-12) "release gold answers": added sf_ga031.csv → [575a7a4](https://github.com/xlang-ai/Spider2/commit/575a7a4fab3515fc81e806481cd2164d05a26292) (2025-10-29) "update 1029": deleted sf_ga031.csv; added sf_ga031_a.csv; added sf_ga031_b.csv; no Snow gold SQL
- Snow eval line: cc=[], ignore_order=false at first release; [575a7a4](https://github.com/xlang-ai/Spider2/commit/575a7a4fab3515fc81e806481cd2164d05a26292) (2025-10-29): cc=[], ignore_order=false → cc=[], ignore_order=true
- Pre-rewrite gold (Lite, at 5fa8a517^): `ga031.csv`: `output | 2.214242968`
- Gold at main: 2 file(s) (_a, _b), byte-identical to the Snow twin's; no pre-rewrite file survives byte-for-byte
- Question-text edits (context): Lite 2025-02-10; Snow 2025-02-10, 2025-04-01, 2025-07-14

#### bq022 — our verdict: scoring_defect
- Our audit flag (not an official source): Live-table drift: all four lanes run the gold SQL's own logic (NTILE(6) over trip_seconds 0-3600, rounded min/max minutes, COUNT, AVG(fare)), but the taxi table has changed since the gold was computed, so only the stale fare avera…
- Lite gold SQL: added [d9d2878](https://github.com/xlang-ai/Spider2/commit/d9d287824b95a6048d0d93a3c35590748dd0880b) (2024-11-13); never modified afterwards
- Lite gold CSV commits: first published in the Nov 2024 release ([c62529c](https://github.com/xlang-ai/Spider2/commit/c62529ceb020dbde672e09be5ce28bf0787fc2bd) (2024-11-08), moved into `gold/` by [f8be2c6](https://github.com/xlang-ai/Spider2/commit/f8be2c664d6ebefc3da0af4d5e495003ef9c377f) (2024-11-10)) → [d79b85e](https://github.com/xlang-ai/Spider2/commit/d79b85e97be4bf68f62ba1e87e77531bdb3719c6) (2025-05-22) "update lite eval bq022 bq034 bq055 bq169": renamed bq022.csv → bq022_a.csv; added bq022_b.csv → [5fa8a51](https://github.com/xlang-ai/Spider2/commit/5fa8a5179c411c22ff8fd902c9e01c5bc2bf6c47) (2025-11-02) "update spider2lite eval": modified bq022_a.csv; modified bq022_b.csv; added bq022_c.csv; added bq022_d.csv
- Lite eval line: cc=[1,2], ignore_order=true at first release; [5fa8a51](https://github.com/xlang-ai/Spider2/commit/5fa8a5179c411c22ff8fd902c9e01c5bc2bf6c47) (2025-11-02): cc=[1,2], ignore_order=true → cc=[[4],[4],[3],[4]], ignore_order=true
- Snow (sf_bq022) gold CSV commits: [d09411d](https://github.com/xlang-ai/Spider2/commit/d09411d5f6e670a7e0270299bcf0a06138cb5751) (2024-11-09) "update examples 1108": added sf_bq022.csv → [575a7a4](https://github.com/xlang-ai/Spider2/commit/575a7a4fab3515fc81e806481cd2164d05a26292) (2025-10-29) "update 1029": deleted sf_bq022.csv; added sf_bq022_a.csv; added sf_bq022_b.csv; added sf_bq022_c.csv; added sf_bq022_d.csv; no Snow gold SQL
- Snow eval line: cc=[1,2], ignore_order=true at first release; [575a7a4](https://github.com/xlang-ai/Spider2/commit/575a7a4fab3515fc81e806481cd2164d05a26292) (2025-10-29): cc=[1,2], ignore_order=true → cc=[[4],[4],[3],[4]], ignore_order=true
- Pre-rewrite gold (Lite, at 5fa8a517^): `bq022_a.csv`: 6 data rows, header `min_minutes,max_minutes,total_trips,average_fare`; `bq022_b.csv`: 6 data rows, header `min_minutes,max_minutes,total_trips,average_fare`. **Snow differed** (at 575a7a4f^): `sf_bq022.csv`: 6 data rows, header `min_minutes,max_minutes,total_trips,average_fare`
- Gold at main: 4 file(s) (_a, _b, _c, _d), byte-identical to the Snow twin's; no pre-rewrite file survives byte-for-byte
- Question-text edits (context): Lite 2025-01-28; Snow 2025-01-28, 2025-04-01, 2025-07-14

#### bq067 — our verdict: scoring_defect
- Our audit flag (not an official source): Our harness keeps a submitted result only up to 5,000 rows (result_rows_max = 5000, commented 'max gold is 2000 rows'), while every bq067 gold file has 13,827-25,422 rows, so no submission could match; lanes 0 and 1 are right in s…
- Lite gold SQL: none in the repo (never published)
- Lite gold CSV commits: [ef559e1](https://github.com/xlang-ai/Spider2/commit/ef559e1c56c8bb13d12ed3d97a5c5481c05690d7) (2024-12-12) "upload spider2 full examples and answer": added bq067.csv → [5fa8a51](https://github.com/xlang-ai/Spider2/commit/5fa8a5179c411c22ff8fd902c9e01c5bc2bf6c47) (2025-11-02) "update spider2lite eval": deleted bq067.csv; added bq067_a.csv; added bq067_b.csv; added bq067_c.csv; added bq067_d.csv; added bq067_e.csv; added bq067_f.csv; added bq067_g.csv
- Lite eval line: cc=[], ignore_order=true at first release; [5fa8a51](https://github.com/xlang-ai/Spider2/commit/5fa8a5179c411c22ff8fd902c9e01c5bc2bf6c47) (2025-11-02): cc=[], ignore_order=true → cc=[2,3,4,5,6], ignore_order=true
- Snow (sf_bq067) gold CSV commits: [9615ebf](https://github.com/xlang-ai/Spider2/commit/9615ebfbe8bcafcd690321a560e98737f5105ff0) (2024-12-12) "release gold answers": added sf_bq067.csv → [575a7a4](https://github.com/xlang-ai/Spider2/commit/575a7a4fab3515fc81e806481cd2164d05a26292) (2025-10-29) "update 1029": deleted sf_bq067.csv; added sf_bq067_a.csv; added sf_bq067_b.csv; added sf_bq067_c.csv; added sf_bq067_d.csv; added sf_bq067_e.csv; added sf_bq067_f.csv; added sf_bq067_g.csv; no Snow gold SQL
- Snow eval line: cc=[], ignore_order=true at first release; [575a7a4](https://github.com/xlang-ai/Spider2/commit/575a7a4fab3515fc81e806481cd2164d05a26292) (2025-10-29): cc=[], ignore_order=true → cc=[2,3,4,5,6], ignore_order=true
- Pre-rewrite gold (Lite, at 5fa8a517^): `bq067.csv`: 9874 data rows, header `label,feature1,feature2,feature3,feature4,feature5,feature6,feature7`
- Gold at main: 7 file(s) (_a, _b, _c, _d, _e, _f, _g), byte-identical to the Snow twin's; no pre-rewrite file survives byte-for-byte
- Question-text edits (context): Lite 2025-01-28, 2025-02-10; Snow 2025-01-28, 2025-02-10, 2025-04-01, 2025-07-14

#### bq076 — our verdict: scoring_defect
- Our audit flag (not an official source): All three files add the month beside the count and condition_cols [] require it, but the question asks only for the highest monthly number, which every lane returns correctly (1106).
- Lite gold SQL: added [d9d2878](https://github.com/xlang-ai/Spider2/commit/d9d287824b95a6048d0d93a3c35590748dd0880b) (2024-11-13); never modified afterwards
- Lite gold CSV commits: first published in the Nov 2024 release ([c62529c](https://github.com/xlang-ai/Spider2/commit/c62529ceb020dbde672e09be5ce28bf0787fc2bd) (2024-11-08), moved into `gold/` by [f8be2c6](https://github.com/xlang-ai/Spider2/commit/f8be2c664d6ebefc3da0af4d5e495003ef9c377f) (2024-11-10)) → [5fa8a51](https://github.com/xlang-ai/Spider2/commit/5fa8a5179c411c22ff8fd902c9e01c5bc2bf6c47) (2025-11-02) "update spider2lite eval": deleted bq076.csv; added bq076_a.csv; added bq076_b.csv; added bq076_c.csv
- Lite eval line: cc=[], ignore_order=false at first release; [5fa8a51](https://github.com/xlang-ai/Spider2/commit/5fa8a5179c411c22ff8fd902c9e01c5bc2bf6c47) (2025-11-02): cc=[], ignore_order=false → cc=[], ignore_order=true
- Snow (sf_bq076) gold CSV commits: [d09411d](https://github.com/xlang-ai/Spider2/commit/d09411d5f6e670a7e0270299bcf0a06138cb5751) (2024-11-09) "update examples 1108": added sf_bq076.csv → [575a7a4](https://github.com/xlang-ai/Spider2/commit/575a7a4fab3515fc81e806481cd2164d05a26292) (2025-10-29) "update 1029": deleted sf_bq076.csv; added sf_bq076_a.csv; added sf_bq076_b.csv; added sf_bq076_c.csv; no Snow gold SQL
- Snow eval line: cc=[], ignore_order=false at first release; [575a7a4](https://github.com/xlang-ai/Spider2/commit/575a7a4fab3515fc81e806481cd2164d05a26292) (2025-10-29): cc=[], ignore_order=false → cc=[], ignore_order=true
- Pre-rewrite gold (Lite, at 5fa8a517^): `bq076.csv`: `highest_monthly_thefts | 1106`
- Gold at main: 3 file(s) (_a, _b, _c), byte-identical to the Snow twin's; no pre-rewrite file survives byte-for-byte
- Question-text edits (context): Lite 2025-01-28; Snow 2025-01-28, 2025-04-01, 2025-07-14

#### bq086 — our verdict: scoring_defect
- Our audit flag (not an official source): File e's condition column [3] is its population_2018 column, not its percentage column (index 4), so lane 0, whose 213 rows carry the right percentages but no population column, is rejected, while lane 1 passes only through its po…
- Lite gold SQL: added [d72b6a2](https://github.com/xlang-ai/Spider2/commit/d72b6a2f29079cd3f6abb72dc89eff3216cb5394) (2025-02-27); never modified afterwards
- Lite gold CSV commits: [ef559e1](https://github.com/xlang-ai/Spider2/commit/ef559e1c56c8bb13d12ed3d97a5c5481c05690d7) (2024-12-12) "upload spider2 full examples and answer": added bq086.csv → [5fa8a51](https://github.com/xlang-ai/Spider2/commit/5fa8a5179c411c22ff8fd902c9e01c5bc2bf6c47) (2025-11-02) "update spider2lite eval": deleted bq086.csv; added bq086_a.csv; added bq086_b.csv; added bq086_c.csv; added bq086_d.csv; added bq086_e.csv; added bq086_f.csv
- Lite eval line: cc=[4], ignore_order=true at first release; [5fa8a51](https://github.com/xlang-ai/Spider2/commit/5fa8a5179c411c22ff8fd902c9e01c5bc2bf6c47) (2025-11-02): cc=[4], ignore_order=true → cc=[[4],[4],[4],[3],[3],[3]], ignore_order=true
- Snow (sf_bq086) gold CSV commits: [9615ebf](https://github.com/xlang-ai/Spider2/commit/9615ebfbe8bcafcd690321a560e98737f5105ff0) (2024-12-12) "release gold answers": added sf_bq086.csv → [575a7a4](https://github.com/xlang-ai/Spider2/commit/575a7a4fab3515fc81e806481cd2164d05a26292) (2025-10-29) "update 1029": deleted sf_bq086.csv; added sf_bq086_a.csv; added sf_bq086_b.csv; added sf_bq086_c.csv; added sf_bq086_d.csv; added sf_bq086_e.csv; added sf_bq086_f.csv; no Snow gold SQL
- Snow eval line: cc=[4], ignore_order=true at first release; [575a7a4](https://github.com/xlang-ai/Spider2/commit/575a7a4fab3515fc81e806481cd2164d05a26292) (2025-10-29): cc=[4], ignore_order=true → cc=[[4],[4],[4],[3],[3],[3]], ignore_order=true
- Pre-rewrite gold (Lite, at 5fa8a517^): `bq086.csv`: 214 data rows, header `country_code,country_name,june_confirmed_cases,population_2018,case_pe`
- Gold at main: 6 file(s) (_a, _b, _c, _d, _e, _f), byte-identical to the Snow twin's; no pre-rewrite file survives byte-for-byte
- Question-text edits (context): Lite 2025-01-28, 2025-02-10; Snow 2025-01-28, 2025-02-10, 2025-04-01, 2025-07-14

#### bq103 — our verdict: scoring_defect
- Our audit flag (not an official source): Lanes 1 and 2 report every statistic correctly but give the two gene symbols as an array, and the gene column is compared as an exact string, although the three files already accept three different spellings of the same two genes.
- Lite gold SQL: added [d72b6a2](https://github.com/xlang-ai/Spider2/commit/d72b6a2f29079cd3f6abb72dc89eff3216cb5394) (2025-02-27); never modified afterwards
- Lite gold CSV commits: [ef559e1](https://github.com/xlang-ai/Spider2/commit/ef559e1c56c8bb13d12ed3d97a5c5481c05690d7) (2024-12-12) "upload spider2 full examples and answer": added bq103.csv → [5fa8a51](https://github.com/xlang-ai/Spider2/commit/5fa8a5179c411c22ff8fd902c9e01c5bc2bf6c47) (2025-11-02) "update spider2lite eval": deleted bq103.csv; added bq103_a.csv; added bq103_b.csv; added bq103_c.csv
- Lite eval line: cc=[], ignore_order=false at first release; [5fa8a51](https://github.com/xlang-ai/Spider2/commit/5fa8a5179c411c22ff8fd902c9e01c5bc2bf6c47) (2025-11-02): cc=[], ignore_order=false → cc=[], ignore_order=true
- Snow (sf_bq103) gold CSV commits: [9615ebf](https://github.com/xlang-ai/Spider2/commit/9615ebfbe8bcafcd690321a560e98737f5105ff0) (2024-12-12) "release gold answers": added sf_bq103.csv → [575a7a4](https://github.com/xlang-ai/Spider2/commit/575a7a4fab3515fc81e806481cd2164d05a26292) (2025-10-29) "update 1029": deleted sf_bq103.csv; added sf_bq103_a.csv; added sf_bq103_b.csv; added sf_bq103_c.csv; no Snow gold SQL
- Snow eval line: cc=[], ignore_order=false at first release; [575a7a4](https://github.com/xlang-ai/Spider2/commit/575a7a4fab3515fc81e806481cd2164d05a26292) (2025-10-29): cc=[], ignore_order=false → cc=[], ignore_order=true
- Pre-rewrite gold (Lite, at 5fa8a517^): `bq103.csv`: `burden_of_mutation,num_variants,sum_AC,sum_AN,genes | 4.533,5604,7917038,790936430,"PCSK9, USP24"`
- Gold at main: 3 file(s) (_a, _b, _c), byte-identical to the Snow twin's; no pre-rewrite file survives byte-for-byte
- Question-text edits (context): Lite none after first release; Snow none after first release

#### bq112 — our verdict: scoring_defect
- Our audit flag (not an official source): Lanes 2 and 3 return exactly the gold's growth rates (wages 76.30%, CPI 57.07%), which settle whether wages kept pace, but the Nov 2025 files added a True/Yes column and the empty condition_cols make it mandatory.
- Lite gold SQL: added [d9d2878](https://github.com/xlang-ai/Spider2/commit/d9d287824b95a6048d0d93a3c35590748dd0880b) (2024-11-13); never modified afterwards
- Lite gold CSV commits: first published in the Nov 2024 release ([c62529c](https://github.com/xlang-ai/Spider2/commit/c62529ceb020dbde672e09be5ce28bf0787fc2bd) (2024-11-08), moved into `gold/` by [f8be2c6](https://github.com/xlang-ai/Spider2/commit/f8be2c664d6ebefc3da0af4d5e495003ef9c377f) (2024-11-10)) → [5fa8a51](https://github.com/xlang-ai/Spider2/commit/5fa8a5179c411c22ff8fd902c9e01c5bc2bf6c47) (2025-11-02) "update spider2lite eval": deleted bq112.csv; added bq112_a.csv; added bq112_b.csv
- Lite eval line: cc=[], ignore_order=false at first release; [5fa8a51](https://github.com/xlang-ai/Spider2/commit/5fa8a5179c411c22ff8fd902c9e01c5bc2bf6c47) (2025-11-02): cc=[], ignore_order=false → cc=[], ignore_order=true
- Snow (sf_bq112) gold CSV commits: [d09411d](https://github.com/xlang-ai/Spider2/commit/d09411d5f6e670a7e0270299bcf0a06138cb5751) (2024-11-09) "update examples 1108": added sf_bq112.csv → [575a7a4](https://github.com/xlang-ai/Spider2/commit/575a7a4fab3515fc81e806481cd2164d05a26292) (2025-10-29) "update 1029": deleted sf_bq112.csv; added sf_bq112_a.csv; added sf_bq112_b.csv; no Snow gold SQL
- Snow eval line: cc=[], ignore_order=false at first release; [575a7a4](https://github.com/xlang-ai/Spider2/commit/575a7a4fab3515fc81e806481cd2164d05a26292) (2025-10-29): cc=[], ignore_order=false → cc=[], ignore_order=true
- Pre-rewrite gold (Lite, at 5fa8a517^): `bq112.csv`: `wages_percent_change,cpi_percent_change | 76.3,57.07`
- Gold at main: 2 file(s) (_a, _b), byte-identical to the Snow twin's; no pre-rewrite file survives byte-for-byte
- Question-text edits (context): Lite 2025-02-10; Snow 2025-02-10, 2025-04-01, 2025-07-14

#### bq161 — our verdict: scoring_defect
- Our audit flag (not an official source): Lanes 0, 2 and 3 answer 50 (90 with both mutations minus 40 with neither, among the 174 patients with mutation records) and pass only because the one-value gold file (40) with empty condition_cols matches their 'neither' column; o…
- Lite gold SQL: added [d9d2878](https://github.com/xlang-ai/Spider2/commit/d9d287824b95a6048d0d93a3c35590748dd0880b) (2024-11-13); never modified afterwards
- Lite gold CSV commits: first published in the Nov 2024 release ([c62529c](https://github.com/xlang-ai/Spider2/commit/c62529ceb020dbde672e09be5ce28bf0787fc2bd) (2024-11-08), moved into `gold/` by [f8be2c6](https://github.com/xlang-ai/Spider2/commit/f8be2c664d6ebefc3da0af4d5e495003ef9c377f) (2024-11-10)) → [5fa8a51](https://github.com/xlang-ai/Spider2/commit/5fa8a5179c411c22ff8fd902c9e01c5bc2bf6c47) (2025-11-02) "update spider2lite eval": deleted bq161.csv; added bq161_a.csv; added bq161_b.csv
- Lite eval line: cc=[], ignore_order=false at first release; [5fa8a51](https://github.com/xlang-ai/Spider2/commit/5fa8a5179c411c22ff8fd902c9e01c5bc2bf6c47) (2025-11-02): cc=[], ignore_order=false → cc=[], ignore_order=true
- Snow (sf_bq161) gold CSV commits: [d09411d](https://github.com/xlang-ai/Spider2/commit/d09411d5f6e670a7e0270299bcf0a06138cb5751) (2024-11-09) "update examples 1108": added sf_bq161.csv → [575a7a4](https://github.com/xlang-ai/Spider2/commit/575a7a4fab3515fc81e806481cd2164d05a26292) (2025-10-29) "update 1029": deleted sf_bq161.csv; added sf_bq161_a.csv; added sf_bq161_b.csv; no Snow gold SQL
- Snow eval line: cc=[], ignore_order=false at first release; [575a7a4](https://github.com/xlang-ai/Spider2/commit/575a7a4fab3515fc81e806481cd2164d05a26292) (2025-10-29): cc=[], ignore_order=false → cc=[], ignore_order=true
- Pre-rewrite gold (Lite, at 5fa8a517^): `bq161.csv`: `output | 40`
- Gold at main: 2 file(s) (_a, _b), byte-identical to the Snow twin's; no pre-rewrite file survives byte-for-byte
- Question-text edits (context): Lite none after first release; Snow none after first release

#### bq162 — our verdict: scoring_defect
- Our audit flag (not an official source): Lanes 0-2 return exactly the answer all five files share (CODEX, H&E and IMC, each with Level2 only), but with condition_cols [] every file demands an extra or differently formatted column: a constant 'HTAN WUSTL' column (a, e), Y…
- Lite gold SQL: none in the repo (never published)
- Lite gold CSV commits: [ef559e1](https://github.com/xlang-ai/Spider2/commit/ef559e1c56c8bb13d12ed3d97a5c5481c05690d7) (2024-12-12) "upload spider2 full examples and answer": added bq162.csv → [5fa8a51](https://github.com/xlang-ai/Spider2/commit/5fa8a5179c411c22ff8fd902c9e01c5bc2bf6c47) (2025-11-02) "update spider2lite eval": deleted bq162.csv; added bq162_a.csv; added bq162_b.csv; added bq162_c.csv; added bq162_d.csv; added bq162_e.csv
- Lite eval line: cc=[], ignore_order=true at first release
- Snow (sf_bq162) gold CSV commits: [9615ebf](https://github.com/xlang-ai/Spider2/commit/9615ebfbe8bcafcd690321a560e98737f5105ff0) (2024-12-12) "release gold answers": added sf_bq162.csv → [575a7a4](https://github.com/xlang-ai/Spider2/commit/575a7a4fab3515fc81e806481cd2164d05a26292) (2025-10-29) "update 1029": deleted sf_bq162.csv; added sf_bq162_a.csv; added sf_bq162_b.csv; added sf_bq162_c.csv; added sf_bq162_d.csv; added sf_bq162_e.csv; no Snow gold SQL
- Snow eval line: cc=[], ignore_order=true at first release
- Pre-rewrite gold (Lite, at 5fa8a517^): `bq162.csv`: 8 data rows, header `Assay,Levels`
- Gold at main: 5 file(s) (_a, _b, _c, _d, _e), byte-identical to the Snow twin's; no pre-rewrite file survives byte-for-byte
- Question-text edits (context): Lite 2025-01-28; Snow 2025-01-28, 2025-04-01, 2025-07-14

#### bq169 — our verdict: scoring_defect
- Our audit flag (not an official source): The files come from a Mitelman snapshot older than the warehouse the lanes queried (highest RefNo 17942); the lanes differ only by 5 clones from newer references, and the rewrite deleted the May-2025 file that already contained ne…
- Lite gold SQL: none in the repo (never published)
- Lite gold CSV commits: [ef559e1](https://github.com/xlang-ai/Spider2/commit/ef559e1c56c8bb13d12ed3d97a5c5481c05690d7) (2024-12-12) "upload spider2 full examples and answer": added bq169.csv → [d79b85e](https://github.com/xlang-ai/Spider2/commit/d79b85e97be4bf68f62ba1e87e77531bdb3719c6) (2025-05-22) "update lite eval bq022 bq034 bq055 bq169": renamed bq169.csv → bq169_a.csv; added bq169_b.csv → [5fa8a51](https://github.com/xlang-ai/Spider2/commit/5fa8a5179c411c22ff8fd902c9e01c5bc2bf6c47) (2025-11-02) "update spider2lite eval": modified bq169_a.csv; modified bq169_b.csv; added bq169_c.csv; added bq169_d.csv
- Lite eval line: cc=[], ignore_order=true at first release; [5fa8a51](https://github.com/xlang-ai/Spider2/commit/5fa8a5179c411c22ff8fd902c9e01c5bc2bf6c47) (2025-11-02): cc=[], ignore_order=true → cc=[[1,3,7,8,13],[0,1,13],[1,3,7,8,13],[1,3,7,8,13],[6,10,13]], ignore_order=true
- Snow (sf_bq169) gold CSV commits: [9615ebf](https://github.com/xlang-ai/Spider2/commit/9615ebfbe8bcafcd690321a560e98737f5105ff0) (2024-12-12) "release gold answers": added sf_bq169.csv → [575a7a4](https://github.com/xlang-ai/Spider2/commit/575a7a4fab3515fc81e806481cd2164d05a26292) (2025-10-29) "update 1029": deleted sf_bq169.csv; added sf_bq169_a.csv; added sf_bq169_b.csv; added sf_bq169_c.csv; added sf_bq169_d.csv; no Snow gold SQL
- Snow eval line: cc=[], ignore_order=true at first release; [575a7a4](https://github.com/xlang-ai/Spider2/commit/575a7a4fab3515fc81e806481cd2164d05a26292) (2025-10-29): cc=[], ignore_order=true → cc=[[1,3,7,8,13],[0,1,13],[1,3,7,8,13],[1,3,7,8,13],[6,10,13]], ignore_order=true
- Pre-rewrite gold (Lite, at 5fa8a517^): `bq169_a.csv`: 139 data rows, header `RefNo,CaseNo,InvNo,ChrOrd,Start,End,ChrOrd_1,Start_1,End_1,ChrOrd_2,St`; `bq169_b.csv`: 142 data rows, header `RefNo,CaseNo,InvNo,ChrOrd,Start,End,ChrOrd_1,Start_1,End_1,ChrOrd_2,St`. **Snow differed** (at 575a7a4f^): `sf_bq169.csv`: 139 data rows, header `RefNo,CaseNo,InvNo,ChrOrd,Start,End,ChrOrd_1,Start_1,End_1,ChrOrd_2,St`
- Gold at main: 4 file(s) (_a, _b, _c, _d), byte-identical to the Snow twin's; no pre-rewrite file survives byte-for-byte
- Question-text edits (context): Lite 2025-01-28, 2025-04-01; Snow 2025-01-28, 2025-04-01, 2025-07-14

#### bq186 — our verdict: scoring_defect
- Our audit flag (not an official source): Lanes 0-2 match file d (all stations) in 146 of 148 scored values; the two differences are 'first'/'last' trips where several trips share the extreme start minute, and each file hard-codes its own pick among them.
- Lite gold SQL: none in the repo (never published)
- Lite gold CSV commits: [ef559e1](https://github.com/xlang-ai/Spider2/commit/ef559e1c56c8bb13d12ed3d97a5c5481c05690d7) (2024-12-12) "upload spider2 full examples and answer": added bq186.csv → [5fa8a51](https://github.com/xlang-ai/Spider2/commit/5fa8a5179c411c22ff8fd902c9e01c5bc2bf6c47) (2025-11-02) "update spider2lite eval": deleted bq186.csv; added bq186_a.csv; added bq186_b.csv; added bq186_c.csv; added bq186_d.csv
- Lite eval line: cc=[1,2,3,4], ignore_order=false at first release; [5fa8a51](https://github.com/xlang-ai/Spider2/commit/5fa8a5179c411c22ff8fd902c9e01c5bc2bf6c47) (2025-11-02): cc=[1,2,3,4], ignore_order=false → cc=[1,2,3,4], ignore_order=true
- Snow (sf_bq186) gold CSV commits: [9615ebf](https://github.com/xlang-ai/Spider2/commit/9615ebfbe8bcafcd690321a560e98737f5105ff0) (2024-12-12) "release gold answers": added sf_bq186.csv → [575a7a4](https://github.com/xlang-ai/Spider2/commit/575a7a4fab3515fc81e806481cd2164d05a26292) (2025-10-29) "update 1029": deleted sf_bq186.csv; added sf_bq186_a.csv; added sf_bq186_b.csv; added sf_bq186_c.csv; added sf_bq186_d.csv; no Snow gold SQL
- Snow eval line: cc=[1,2,3,4], ignore_order=false at first release; [575a7a4](https://github.com/xlang-ai/Spider2/commit/575a7a4fab3515fc81e806481cd2164d05a26292) (2025-10-29): cc=[1,2,3,4], ignore_order=false → cc=[1,2,3,4], ignore_order=true
- Pre-rewrite gold (Lite, at 5fa8a517^): `bq186.csv`: 37 data rows, header `date,open,high,close,low`
- Gold at main: 4 file(s) (_a, _b, _c, _d), byte-identical to the Snow twin's; no pre-rewrite file survives byte-for-byte
- Question-text edits (context): Lite 2025-01-28, 2025-02-10; Snow 2025-01-28, 2025-02-10, 2025-04-01, 2025-07-14

#### bq198 — our verdict: scoring_defect
- Our audit flag (not an official source): Lane 0 ranked team nicknames (Tigers 9, Wildcats 9, Bruins 6, Quakers 6, Hilltoppers 5), which merge different universities, and passes only because the shared condition_cols [1] points at file b's nickname column instead of its c…
- Lite gold SQL: added [d72b6a2](https://github.com/xlang-ai/Spider2/commit/d72b6a2f29079cd3f6abb72dc89eff3216cb5394) (2025-02-27); never modified afterwards
- Lite gold CSV commits: first published in the Nov 2024 release ([c62529c](https://github.com/xlang-ai/Spider2/commit/c62529ceb020dbde672e09be5ce28bf0787fc2bd) (2024-11-08), moved into `gold/` by [f8be2c6](https://github.com/xlang-ai/Spider2/commit/f8be2c664d6ebefc3da0af4d5e495003ef9c377f) (2024-11-10)) → [5fa8a51](https://github.com/xlang-ai/Spider2/commit/5fa8a5179c411c22ff8fd902c9e01c5bc2bf6c47) (2025-11-02) "update spider2lite eval": added bq198_a.csv; added bq198_b.csv; added bq198_c.csv; renamed bq198.csv → bq198_d.csv; added bq198_e.csv
- Lite eval line: cc=[0], ignore_order=true at first release; [5fa8a51](https://github.com/xlang-ai/Spider2/commit/5fa8a5179c411c22ff8fd902c9e01c5bc2bf6c47) (2025-11-02): cc=[0], ignore_order=true → cc=[1], ignore_order=true
- Snow (sf_bq198) gold CSV commits: [d09411d](https://github.com/xlang-ai/Spider2/commit/d09411d5f6e670a7e0270299bcf0a06138cb5751) (2024-11-09) "update examples 1108": added sf_bq198.csv → [575a7a4](https://github.com/xlang-ai/Spider2/commit/575a7a4fab3515fc81e806481cd2164d05a26292) (2025-10-29) "update 1029": added sf_bq198_a.csv; added sf_bq198_b.csv; added sf_bq198_c.csv; renamed sf_bq198.csv → sf_bq198_d.csv; added sf_bq198_e.csv; no Snow gold SQL
- Snow eval line: cc=[0], ignore_order=true at first release; [575a7a4](https://github.com/xlang-ai/Spider2/commit/575a7a4fab3515fc81e806481cd2164d05a26292) (2025-10-29): cc=[0], ignore_order=true → cc=[1], ignore_order=true
- Pre-rewrite gold (Lite, at 5fa8a517^): `bq198.csv`: `team_name,top_performer_count | "University of California, Los Angeles",6 | University of Kentucky,6 | Texas Southern University,5 | University of Pennsylvania,5 | Western Kentucky University,5`
- Gold at main: 5 file(s) (_a, _b, _c, _d, _e), byte-identical to the Snow twin's; no pre-rewrite file survives byte-for-byte
- Question-text edits (context): Lite 2025-01-28; Snow 2025-01-28, 2025-04-01, 2025-07-14

#### bq199 — our verdict: scoring_defect
- Our audit flag (not an official source): Lanes 0 and 3 compute the per-liter price as sale_dollars / volume_sold_liters, the metric of accepted file c, and group by category_name, the grouping of accepted file e, but no file combines the two, so an answer built only from…
- Lite gold SQL: added [d72b6a2](https://github.com/xlang-ai/Spider2/commit/d72b6a2f29079cd3f6abb72dc89eff3216cb5394) (2025-02-27); never modified afterwards
- Lite gold CSV commits: [ef559e1](https://github.com/xlang-ai/Spider2/commit/ef559e1c56c8bb13d12ed3d97a5c5481c05690d7) (2024-12-12) "upload spider2 full examples and answer": added bq199.csv → [5fa8a51](https://github.com/xlang-ai/Spider2/commit/5fa8a5179c411c22ff8fd902c9e01c5bc2bf6c47) (2025-11-02) "update spider2lite eval": deleted bq199.csv; added bq199_a.csv; added bq199_b.csv; added bq199_c.csv; added bq199_d.csv; added bq199_e.csv
- Lite eval line: cc=[1,2,3], ignore_order=false at first release; [5fa8a51](https://github.com/xlang-ai/Spider2/commit/5fa8a5179c411c22ff8fd902c9e01c5bc2bf6c47) (2025-11-02): cc=[1,2,3], ignore_order=false → cc=[[2,3,4],[2,3],[2,3,4],[2,3,4],[1,2,3]], ignore_order=true
- Snow (sf_bq199) gold CSV commits: [9615ebf](https://github.com/xlang-ai/Spider2/commit/9615ebfbe8bcafcd690321a560e98737f5105ff0) (2024-12-12) "release gold answers": added sf_bq199.csv → [575a7a4](https://github.com/xlang-ai/Spider2/commit/575a7a4fab3515fc81e806481cd2164d05a26292) (2025-10-29) "update 1029": deleted sf_bq199.csv; added sf_bq199_a.csv; added sf_bq199_b.csv; added sf_bq199_c.csv; added sf_bq199_d.csv; added sf_bq199_e.csv; no Snow gold SQL
- Snow eval line: cc=[1,2,3], ignore_order=false at first release; [575a7a4](https://github.com/xlang-ai/Spider2/commit/575a7a4fab3515fc81e806481cd2164d05a26292) (2025-10-29): cc=[1,2,3], ignore_order=false → cc=[[2,3,4],[2,3],[2,3,4],[2,3,4],[1,2,3]], ignore_order=true
- Pre-rewrite gold (Lite, at 5fa8a517^): `bq199.csv`: 10 data rows, header `category,avg_price_liter_2019,avg_price_liter_2020,avg_price_liter_202`
- Gold at main: 5 file(s) (_a, _b, _c, _d, _e), byte-identical to the Snow twin's; no pre-rewrite file survives byte-for-byte
- Question-text edits (context): Lite 2025-01-28; Snow 2025-01-28, 2025-04-01, 2025-07-14

#### bq202 — our verdict: scoring_defect
- Our audit flag (not an official source): Lane 0 finds the same busiest slot as the gold (Thursday 18:00, 1,943 trips) but numbers Thursday 5 with BigQuery's DAYOFWEEK (1 = Sunday), while both files use 4; lanes 1-3 take the busiest day and the busiest hour separately (Tu…
- Lite gold SQL: none in the repo (never published)
- Lite gold CSV commits: [ef559e1](https://github.com/xlang-ai/Spider2/commit/ef559e1c56c8bb13d12ed3d97a5c5481c05690d7) (2024-12-12) "upload spider2 full examples and answer": added bq202_a.csv; added bq202_b.csv; added bq202_c.csv → [5fa8a51](https://github.com/xlang-ai/Spider2/commit/5fa8a5179c411c22ff8fd902c9e01c5bc2bf6c47) (2025-11-02) "update spider2lite eval": modified bq202_a.csv; modified bq202_b.csv; deleted bq202_c.csv
- Lite eval line: cc=[], ignore_order=true at first release; [5fa8a51](https://github.com/xlang-ai/Spider2/commit/5fa8a5179c411c22ff8fd902c9e01c5bc2bf6c47) (2025-11-02): cc=[], ignore_order=true → cc=[0,1], ignore_order=true
- Snow (sf_bq202) gold CSV commits: [9615ebf](https://github.com/xlang-ai/Spider2/commit/9615ebfbe8bcafcd690321a560e98737f5105ff0) (2024-12-12) "release gold answers": added sf_bq202_a.csv; added sf_bq202_b.csv; added sf_bq202_c.csv → [575a7a4](https://github.com/xlang-ai/Spider2/commit/575a7a4fab3515fc81e806481cd2164d05a26292) (2025-10-29) "update 1029": modified sf_bq202_a.csv; modified sf_bq202_b.csv; deleted sf_bq202_c.csv; no Snow gold SQL
- Snow eval line: cc=[], ignore_order=true at first release; [575a7a4](https://github.com/xlang-ai/Spider2/commit/575a7a4fab3515fc81e806481cd2164d05a26292) (2025-10-29): cc=[], ignore_order=true → cc=[0,1], ignore_order=true
- Pre-rewrite gold (Lite, at 5fa8a517^): `bq202_a.csv`: `station_name,peak_day_of_week,peak_hour | Pershing Square North,3,17`; `bq202_b.csv`: `peak_day_of_week,peak_hour | 3,17`; `bq202_c.csv`: `number | 3, | 17`
- Gold at main: 2 file(s) (_a, _b), byte-identical to the Snow twin's; no pre-rewrite file survives byte-for-byte
- Question-text edits (context): Lite 2025-02-10, 2025-04-19; Snow 2025-02-10, 2025-04-01, 2025-04-19, 2025-07-14

#### bq227 — our verdict: scoring_defect
- Our audit flag (not an official source): Lane 0 returns all 45 shares correctly, one row per year, but packs each year's five shares into one labelled text string, which the value-vector comparison cannot read.
- Lite gold SQL: added [d72b6a2](https://github.com/xlang-ai/Spider2/commit/d72b6a2f29079cd3f6abb72dc89eff3216cb5394) (2025-02-27); never modified afterwards
- Lite gold CSV commits: [ef559e1](https://github.com/xlang-ai/Spider2/commit/ef559e1c56c8bb13d12ed3d97a5c5481c05690d7) (2024-12-12) "upload spider2 full examples and answer": added bq227.csv → [5fa8a51](https://github.com/xlang-ai/Spider2/commit/5fa8a5179c411c22ff8fd902c9e01c5bc2bf6c47) (2025-11-02) "update spider2lite eval": deleted bq227.csv; added bq227_a.csv
- Lite eval line: cc=[], ignore_order=true at first release
- Snow (sf_bq227) gold CSV commits: [9615ebf](https://github.com/xlang-ai/Spider2/commit/9615ebfbe8bcafcd690321a560e98737f5105ff0) (2024-12-12) "release gold answers": added sf_bq227.csv → [575a7a4](https://github.com/xlang-ai/Spider2/commit/575a7a4fab3515fc81e806481cd2164d05a26292) (2025-10-29) "update 1029": deleted sf_bq227.csv; added sf_bq227_a.csv; no Snow gold SQL
- Snow eval line: cc=[], ignore_order=true at first release
- Pre-rewrite gold (Lite, at 5fa8a517^): `bq227.csv`: 9 data rows, header `year,Category 1,Category 2,Category 3,Category 4,Category 5`
- Gold at main: 1 file(s) (_a), byte-identical to the Snow twin's; no pre-rewrite file survives byte-for-byte
- Question-text edits (context): Lite none after first release; Snow none after first release

#### bq290 — our verdict: scoring_defect
- Our audit flag (not an official source): All four lanes equal file a rounded to one decimal in every cell; the question asks for no rounding, and the 0.01 tolerance rejects them for the rounding alone.
- Lite gold SQL: added [d72b6a2](https://github.com/xlang-ai/Spider2/commit/d72b6a2f29079cd3f6abb72dc89eff3216cb5394) (2025-02-27); never modified afterwards
- Lite gold CSV commits: [ef559e1](https://github.com/xlang-ai/Spider2/commit/ef559e1c56c8bb13d12ed3d97a5c5481c05690d7) (2024-12-12) "upload spider2 full examples and answer": added bq290.csv → [5fa8a51](https://github.com/xlang-ai/Spider2/commit/5fa8a5179c411c22ff8fd902c9e01c5bc2bf6c47) (2025-11-02) "update spider2lite eval": deleted bq290.csv; added bq290_a.csv; added bq290_b.csv; added bq290_c.csv; added bq290_d.csv
- Lite eval line: cc=[1,2,3], ignore_order=false at first release; [5fa8a51](https://github.com/xlang-ai/Spider2/commit/5fa8a5179c411c22ff8fd902c9e01c5bc2bf6c47) (2025-11-02): cc=[1,2,3], ignore_order=false → cc=[1,2,3], ignore_order=true
- Snow (sf_bq290) gold CSV commits: [9615ebf](https://github.com/xlang-ai/Spider2/commit/9615ebfbe8bcafcd690321a560e98737f5105ff0) (2024-12-12) "release gold answers": added sf_bq290.csv → [575a7a4](https://github.com/xlang-ai/Spider2/commit/575a7a4fab3515fc81e806481cd2164d05a26292) (2025-10-29) "update 1029": deleted sf_bq290.csv; added sf_bq290_a.csv; added sf_bq290_b.csv; added sf_bq290_c.csv; added sf_bq290_d.csv; no Snow gold SQL
- Snow eval line: cc=[1,2,3], ignore_order=false at first release; [575a7a4](https://github.com/xlang-ai/Spider2/commit/575a7a4fab3515fc81e806481cd2164d05a26292) (2025-10-29): cc=[1,2,3], ignore_order=false → cc=[1,2,3], ignore_order=true
- Pre-rewrite gold (Lite, at 5fa8a517^): `bq290.csv`: 31 data rows, header `metric_date,max_temp_diff,min_temp_diff,avg_temp_diff`
- Gold at main: 4 file(s) (_a, _b, _c, _d), byte-identical to the Snow twin's; no pre-rewrite file survives byte-for-byte
- Question-text edits (context): Lite 2025-01-28; Snow 2025-01-28, 2025-04-01, 2025-07-14

#### bq360 — our verdict: scoring_defect
- Our audit flag (not an official source): All four files are the full top-10 table with every column required, including a closest-to-average flag spelled four different ways, so one-row answers naming Family, the specialization the question asks for and the files flag, c…
- Lite gold SQL: added [d72b6a2](https://github.com/xlang-ai/Spider2/commit/d72b6a2f29079cd3f6abb72dc89eff3216cb5394) (2025-02-27); never modified afterwards
- Lite gold CSV commits: [ef559e1](https://github.com/xlang-ai/Spider2/commit/ef559e1c56c8bb13d12ed3d97a5c5481c05690d7) (2024-12-12) "upload spider2 full examples and answer": added bq360.csv → [5fa8a51](https://github.com/xlang-ai/Spider2/commit/5fa8a5179c411c22ff8fd902c9e01c5bc2bf6c47) (2025-11-02) "update spider2lite eval": deleted bq360.csv; added bq360_a.csv; added bq360_b.csv; added bq360_c.csv; added bq360_d.csv
- Lite eval line: cc=[], ignore_order=false at first release; [5fa8a51](https://github.com/xlang-ai/Spider2/commit/5fa8a5179c411c22ff8fd902c9e01c5bc2bf6c47) (2025-11-02): cc=[], ignore_order=false → cc=[], ignore_order=true
- Snow (sf_bq360) gold CSV commits: [9615ebf](https://github.com/xlang-ai/Spider2/commit/9615ebfbe8bcafcd690321a560e98737f5105ff0) (2024-12-12) "release gold answers": added sf_bq360.csv → [575a7a4](https://github.com/xlang-ai/Spider2/commit/575a7a4fab3515fc81e806481cd2164d05a26292) (2025-10-29) "update 1029": deleted sf_bq360.csv; added sf_bq360_a.csv; added sf_bq360_b.csv; added sf_bq360_c.csv; added sf_bq360_d.csv; no Snow gold SQL
- Snow eval line: cc=[], ignore_order=false at first release; [575a7a4](https://github.com/xlang-ai/Spider2/commit/575a7a4fab3515fc81e806481cd2164d05a26292) (2025-10-29): cc=[], ignore_order=false → cc=[], ignore_order=true
- Pre-rewrite gold (Lite, at 5fa8a517^): `bq360.csv`: `output | Psychiatry`
- Gold at main: 4 file(s) (_a, _b, _c, _d), byte-identical to the Snow twin's; no pre-rewrite file survives byte-for-byte
- Question-text edits (context): Lite 2025-01-28, 2025-02-10; Snow 2025-01-28, 2025-02-10, 2025-04-01, 2025-07-14

#### bq362 — our verdict: scoring_defect
- Our audit flag (not an official source): Live-table drift: on today's table the three companies with the largest month-over-month rise in 2018 are Taxi Affiliation Services, Star North Management LLC and Flash Cab (lanes 0, 2, 3), while both files hold the older answer F…
- Lite gold SQL: added [d72b6a2](https://github.com/xlang-ai/Spider2/commit/d72b6a2f29079cd3f6abb72dc89eff3216cb5394) (2025-02-27); never modified afterwards
- Lite gold CSV commits: first published in the Nov 2024 release ([c62529c](https://github.com/xlang-ai/Spider2/commit/c62529ceb020dbde672e09be5ce28bf0787fc2bd) (2024-11-08), moved into `gold/` by [f8be2c6](https://github.com/xlang-ai/Spider2/commit/f8be2c664d6ebefc3da0af4d5e495003ef9c377f) (2024-11-10)) → [5fa8a51](https://github.com/xlang-ai/Spider2/commit/5fa8a5179c411c22ff8fd902c9e01c5bc2bf6c47) (2025-11-02) "update spider2lite eval": added bq362_a.csv; renamed bq362.csv → bq362_b.csv
- Lite eval line: cc=[], ignore_order=true at first release
- Snow (sf_bq362) gold CSV commits: [d09411d](https://github.com/xlang-ai/Spider2/commit/d09411d5f6e670a7e0270299bcf0a06138cb5751) (2024-11-09) "update examples 1108": added sf_bq362.csv → [575a7a4](https://github.com/xlang-ai/Spider2/commit/575a7a4fab3515fc81e806481cd2164d05a26292) (2025-10-29) "update 1029": added sf_bq362_a.csv; renamed sf_bq362.csv → sf_bq362_b.csv; no Snow gold SQL
- Snow eval line: cc=[], ignore_order=true at first release
- Pre-rewrite gold (Lite, at 5fa8a517^): `bq362.csv`: `company | Flash Cab | Taxi Affiliation Services | Chicago Carriage Cab Corp`
- Gold at main: 2 file(s) (_a, _b), byte-identical to the Snow twin's; no pre-rewrite file survives byte-for-byte
- Question-text edits (context): Lite none after first release; Snow none after first release

#### bq363 — our verdict: scoring_defect
- Our audit flag (not an official source): Live-table drift: lanes 0 and 1 reproduce the gold SQL's grouping exactly (rounded minutes 1-50, five distinct minute values per group, 01m to 05m ... 46m to 50m), but trip counts and fares have moved, and three gold vintages of t…
- Lite gold SQL: added [d9d2878](https://github.com/xlang-ai/Spider2/commit/d9d287824b95a6048d0d93a3c35590748dd0880b) (2024-11-13); never modified afterwards
- Lite gold CSV commits: first published in the Nov 2024 release ([c62529c](https://github.com/xlang-ai/Spider2/commit/c62529ceb020dbde672e09be5ce28bf0787fc2bd) (2024-11-08), moved into `gold/` by [f8be2c6](https://github.com/xlang-ai/Spider2/commit/f8be2c664d6ebefc3da0af4d5e495003ef9c377f) (2024-11-10)) → [5fa8a51](https://github.com/xlang-ai/Spider2/commit/5fa8a5179c411c22ff8fd902c9e01c5bc2bf6c47) (2025-11-02) "update spider2lite eval": deleted bq363.csv; added bq363_a.csv; added bq363_b.csv; added bq363_c.csv
- Lite eval line: cc=[1,2], ignore_order=true at first release; [5fa8a51](https://github.com/xlang-ai/Spider2/commit/5fa8a5179c411c22ff8fd902c9e01c5bc2bf6c47) (2025-11-02): cc=[1,2], ignore_order=true → cc=[[1,2],[2,3],[1,2]], ignore_order=true
- Snow (sf_bq363) gold CSV commits: [d09411d](https://github.com/xlang-ai/Spider2/commit/d09411d5f6e670a7e0270299bcf0a06138cb5751) (2024-11-09) "update examples 1108": added sf_bq363.csv → [575a7a4](https://github.com/xlang-ai/Spider2/commit/575a7a4fab3515fc81e806481cd2164d05a26292) (2025-10-29) "update 1029": deleted sf_bq363.csv; added sf_bq363_a.csv; added sf_bq363_b.csv; added sf_bq363_c.csv; no Snow gold SQL
- Snow eval line: cc=[1,2], ignore_order=true at first release; [575a7a4](https://github.com/xlang-ai/Spider2/commit/575a7a4fab3515fc81e806481cd2164d05a26292) (2025-10-29): cc=[1,2], ignore_order=true → cc=[[1,2],[2,3],[1,2]], ignore_order=true
- Pre-rewrite gold (Lite, at 5fa8a517^): `bq363.csv`: 10 data rows, header `minutes_range,total_trips,average_fare`
- Gold at main: 3 file(s) (_a, _b, _c), byte-identical to the Snow twin's; no pre-rewrite file survives byte-for-byte
- Question-text edits (context): Lite 2025-01-28, 2025-04-01, 2025-08-05; Snow 2025-01-28, 2025-04-01, 2025-07-14, 2025-08-05

#### bq432 — our verdict: scoring_defect
- Our audit flag (not an official source): Every accepted file's scored columns include an array stored as pretty-printed JSON text, which a BigQuery ARRAY can never equal under exact string comparison; lanes 0 and 1 are right in substance and fail only on that text format…
- Lite gold SQL: none in the repo (never published)
- Lite gold CSV commits: first published in the Nov 2024 release ([c62529c](https://github.com/xlang-ai/Spider2/commit/c62529ceb020dbde672e09be5ce28bf0787fc2bd) (2024-11-08), moved into `gold/` by [f8be2c6](https://github.com/xlang-ai/Spider2/commit/f8be2c664d6ebefc3da0af4d5e495003ef9c377f) (2024-11-10)) → [d79b85e](https://github.com/xlang-ai/Spider2/commit/d79b85e97be4bf68f62ba1e87e77531bdb3719c6) (2025-05-22) "update lite eval bq022 bq034 bq055 bq169": renamed bq432.csv → bq432_a.csv; added bq432_b.csv → [5fa8a51](https://github.com/xlang-ai/Spider2/commit/5fa8a5179c411c22ff8fd902c9e01c5bc2bf6c47) (2025-11-02) "update spider2lite eval": modified bq432_a.csv; modified bq432_b.csv; added bq432_c.csv; added bq432_d.csv
- Lite eval line: cc=[], ignore_order=true at first release; [5fa8a51](https://github.com/xlang-ai/Spider2/commit/5fa8a5179c411c22ff8fd902c9e01c5bc2bf6c47) (2025-11-02): cc=[], ignore_order=true → cc=[2,4,6], ignore_order=true
- Snow (sf_bq432) gold CSV commits: [d09411d](https://github.com/xlang-ai/Spider2/commit/d09411d5f6e670a7e0270299bcf0a06138cb5751) (2024-11-09) "update examples 1108": added sf_bq432.csv → [575a7a4](https://github.com/xlang-ai/Spider2/commit/575a7a4fab3515fc81e806481cd2164d05a26292) (2025-10-29) "update 1029": deleted sf_bq432.csv; added sf_bq432_a.csv; added sf_bq432_b.csv; added sf_bq432_c.csv; added sf_bq432_d.csv; no Snow gold SQL
- Snow eval line: cc=[], ignore_order=true at first release; [575a7a4](https://github.com/xlang-ai/Spider2/commit/575a7a4fab3515fc81e806481cd2164d05a26292) (2025-10-29): cc=[], ignore_order=true → cc=[2,4,6], ignore_order=true
- Pre-rewrite gold (Lite, at 5fa8a517^): `bq432_a.csv`: 183 data rows, header `report_number,reactions,outcomes,brand_name,industry_code,role,industr`; `bq432_b.csv`: 279 data rows, header `report_number,reactions,outcomes,brand_name,industry_code,role,industr`. **Snow differed** (at 575a7a4f^): `sf_bq432.csv`: 183 data rows, header `report_number,reactions,outcomes,brand_name,industry_code,role,industr`
- Gold at main: 4 file(s) (_a, _b, _c, _d), byte-identical to the Snow twin's; no pre-rewrite file survives byte-for-byte
- Question-text edits (context): Lite 2025-01-28, 2025-04-01; Snow 2025-01-28, 2025-04-01, 2025-07-14

#### bq461 — our verdict: scoring_defect
- Our audit flag (not an official source): Lanes 0, 1 and 3 return the same 75 scoring plays, descriptions and 68-66 final, differing only in the order of simultaneous and-one events, and the eight files accept only three of the eight orders for the scored Wildcats running…
- Lite gold SQL: none in the repo (never published)
- Lite gold CSV commits: [ef559e1](https://github.com/xlang-ai/Spider2/commit/ef559e1c56c8bb13d12ed3d97a5c5481c05690d7) (2024-12-12) "upload spider2 full examples and answer": added bq461.csv → [5fa8a51](https://github.com/xlang-ai/Spider2/commit/5fa8a5179c411c22ff8fd902c9e01c5bc2bf6c47) (2025-11-02) "update spider2lite eval": deleted bq461.csv; added bq461_a.csv; added bq461_b.csv; added bq461_c.csv; added bq461_d.csv; added bq461_e.csv; added bq461_f.csv; added bq461_g.csv; added bq461_h.csv
- Lite eval line: cc=[0,1,3,4], ignore_order=false at first release; [5fa8a51](https://github.com/xlang-ai/Spider2/commit/5fa8a5179c411c22ff8fd902c9e01c5bc2bf6c47) (2025-11-02): cc=[0,1,3,4], ignore_order=false → cc=[0,1,3,4], ignore_order=true
- Snow (sf_bq461) gold CSV commits: [9615ebf](https://github.com/xlang-ai/Spider2/commit/9615ebfbe8bcafcd690321a560e98737f5105ff0) (2024-12-12) "release gold answers": added sf_bq461.csv → [575a7a4](https://github.com/xlang-ai/Spider2/commit/575a7a4fab3515fc81e806481cd2164d05a26292) (2025-10-29) "update 1029": deleted sf_bq461.csv; added sf_bq461_a.csv; added sf_bq461_b.csv; added sf_bq461_c.csv; added sf_bq461_d.csv; added sf_bq461_e.csv; added sf_bq461_f.csv; added sf_bq461_g.csv; added sf_bq461_h.csv; no Snow gold SQL
- Snow eval line: cc=[0,1,3,4], ignore_order=false at first release; [575a7a4](https://github.com/xlang-ai/Spider2/commit/575a7a4fab3515fc81e806481cd2164d05a26292) (2025-10-29): cc=[0,1,3,4], ignore_order=false → cc=[0,1,3,4], ignore_order=true
- Pre-rewrite gold (Lite, at 5fa8a517^): `bq461.csv`: 75 data rows, header `game_clock,wildcats_score,fighting_irish_score,team_name,event_descrip`
- Gold at main: 8 file(s) (_a, _b, _c, _d, _e, _f, _g, _h), byte-identical to the Snow twin's; no pre-rewrite file survives byte-for-byte
- Question-text edits (context): Lite 2025-01-28; Snow 2025-01-28, 2025-04-01, 2025-07-14

#### ga004 — our verdict: scoring_defect
- Our audit flag (not an official source): The question asks for one number, the average difference, but condition_cols [] makes every file also require both group averages, so lanes 1-3, which return exactly the difference, fail.
- Lite gold SQL: added [d9d2878](https://github.com/xlang-ai/Spider2/commit/d9d287824b95a6048d0d93a3c35590748dd0880b) (2024-11-13); never modified afterwards
- Lite gold CSV commits: first published in the Nov 2024 release ([c62529c](https://github.com/xlang-ai/Spider2/commit/c62529ceb020dbde672e09be5ce28bf0787fc2bd) (2024-11-08), moved into `gold/` by [f8be2c6](https://github.com/xlang-ai/Spider2/commit/f8be2c664d6ebefc3da0af4d5e495003ef9c377f) (2024-11-10)) → [5fa8a51](https://github.com/xlang-ai/Spider2/commit/5fa8a5179c411c22ff8fd902c9e01c5bc2bf6c47) (2025-11-02) "update spider2lite eval": deleted ga004.csv; added ga004_a.csv; added ga004_b.csv
- Lite eval line: cc=[], ignore_order=false at first release; [5fa8a51](https://github.com/xlang-ai/Spider2/commit/5fa8a5179c411c22ff8fd902c9e01c5bc2bf6c47) (2025-11-02): cc=[], ignore_order=false → cc=[], ignore_order=true
- Snow (sf_ga004) gold CSV commits: [d09411d](https://github.com/xlang-ai/Spider2/commit/d09411d5f6e670a7e0270299bcf0a06138cb5751) (2024-11-09) "update examples 1108": added sf_ga004.csv → [575a7a4](https://github.com/xlang-ai/Spider2/commit/575a7a4fab3515fc81e806481cd2164d05a26292) (2025-10-29) "update 1029": deleted sf_ga004.csv; added sf_ga004_a.csv; added sf_ga004_b.csv; no Snow gold SQL
- Snow eval line: cc=[], ignore_order=false at first release; [575a7a4](https://github.com/xlang-ai/Spider2/commit/575a7a4fab3515fc81e806481cd2164d05a26292) (2025-10-29): cc=[], ignore_order=false → cc=[], ignore_order=true
- Pre-rewrite gold (Lite, at 5fa8a517^): `ga004.csv`: `output | 45.37456968`
- Gold at main: 2 file(s) (_a, _b), byte-identical to the Snow twin's; no pre-rewrite file survives byte-for-byte
- Question-text edits (context): Lite none after first release; Snow none after first release

#### ga020 — our verdict: scoring_defect
- Our audit flag (not an official source): The three files name three different event types; lane 3 names the type of file c and of the pre-rewrite gold (level_reset_quickplay) but fails because condition_cols [] also require file c's rate (12.9730), which the question doe…
- Lite gold SQL: added [c359b6b](https://github.com/xlang-ai/Spider2/commit/c359b6bacff82d00fac22d3c8ed94fe485fc82a7) (2025-01-08); never modified afterwards
- Lite gold CSV commits: first published in the Nov 2024 release ([c62529c](https://github.com/xlang-ai/Spider2/commit/c62529ceb020dbde672e09be5ce28bf0787fc2bd) (2024-11-08), moved into `gold/` by [f8be2c6](https://github.com/xlang-ai/Spider2/commit/f8be2c664d6ebefc3da0af4d5e495003ef9c377f) (2024-11-10)) → [5fa8a51](https://github.com/xlang-ai/Spider2/commit/5fa8a5179c411c22ff8fd902c9e01c5bc2bf6c47) (2025-11-02) "update spider2lite eval": deleted ga020.csv; added ga020_a.csv; added ga020_b.csv; added ga020_c.csv
- Lite eval line: cc=[], ignore_order=false at first release; [5fa8a51](https://github.com/xlang-ai/Spider2/commit/5fa8a5179c411c22ff8fd902c9e01c5bc2bf6c47) (2025-11-02): cc=[], ignore_order=false → cc=[], ignore_order=true
- Snow (sf_ga020) gold CSV commits: [d09411d](https://github.com/xlang-ai/Spider2/commit/d09411d5f6e670a7e0270299bcf0a06138cb5751) (2024-11-09) "update examples 1108": added sf_ga020.csv → [575a7a4](https://github.com/xlang-ai/Spider2/commit/575a7a4fab3515fc81e806481cd2164d05a26292) (2025-10-29) "update 1029": deleted sf_ga020.csv; added sf_ga020_a.csv; added sf_ga020_b.csv; added sf_ga020_c.csv; no Snow gold SQL
- Snow eval line: cc=[], ignore_order=false at first release; [575a7a4](https://github.com/xlang-ai/Spider2/commit/575a7a4fab3515fc81e806481cd2164d05a26292) (2025-10-29): cc=[], ignore_order=false → cc=[], ignore_order=true
- Pre-rewrite gold (Lite, at 5fa8a517^): `ga020.csv`: `output | level_reset_quickplay`
- Gold at main: 3 file(s) (_a, _b, _c), byte-identical to the Snow twin's; no pre-rewrite file survives byte-for-byte
- Question-text edits (context): Lite 2025-02-10; Snow 2025-02-10, 2025-04-01, 2025-07-14

#### bq008 — our verdict: two_readings
- Our audit flag (not an official source): The files take the most common next different page (men's outerwear, 75 transitions); lanes 0 and 2 count a repeat /home pageview as the next page (/home, 114 transitions), which follows Google Analytics' own pageview and time-on-…
- Lite gold SQL: added [d72b6a2](https://github.com/xlang-ai/Spider2/commit/d72b6a2f29079cd3f6abb72dc89eff3216cb5394) (2025-02-27); never modified afterwards
- Lite gold CSV commits: first published in the Nov 2024 release ([c62529c](https://github.com/xlang-ai/Spider2/commit/c62529ceb020dbde672e09be5ce28bf0787fc2bd) (2024-11-08), moved into `gold/` by [f8be2c6](https://github.com/xlang-ai/Spider2/commit/f8be2c664d6ebefc3da0af4d5e495003ef9c377f) (2024-11-10)) → [5fa8a51](https://github.com/xlang-ai/Spider2/commit/5fa8a5179c411c22ff8fd902c9e01c5bc2bf6c47) (2025-11-02) "update spider2lite eval": deleted bq008.csv; added bq008_a.csv; added bq008_b.csv
- Lite eval line: cc=[], ignore_order=false at first release; [5fa8a51](https://github.com/xlang-ai/Spider2/commit/5fa8a5179c411c22ff8fd902c9e01c5bc2bf6c47) (2025-11-02): cc=[], ignore_order=false → cc=[], ignore_order=true
- Snow (sf_bq008) gold CSV commits: [d09411d](https://github.com/xlang-ai/Spider2/commit/d09411d5f6e670a7e0270299bcf0a06138cb5751) (2024-11-09) "update examples 1108": added sf_bq008.csv → [575a7a4](https://github.com/xlang-ai/Spider2/commit/575a7a4fab3515fc81e806481cd2164d05a26292) (2025-10-29) "update 1029": deleted sf_bq008.csv; added sf_bq008_a.csv; added sf_bq008_b.csv; no Snow gold SQL
- Snow eval line: cc=[], ignore_order=false at first release; [575a7a4](https://github.com/xlang-ai/Spider2/commit/575a7a4fab3515fc81e806481cd2164d05a26292) (2025-10-29): cc=[], ignore_order=false → cc=[], ignore_order=true
- Pre-rewrite gold (Lite, at 5fa8a517^): `bq008.csv`: `next_page,max_duration | /google+redesign/apparel/men++s/men++s+outerwear,2848.4730000495911`
- Gold at main: 2 file(s) (_a, _b), byte-identical to the Snow twin's; no pre-rewrite file survives byte-for-byte
- Question-text edits (context): Lite 2025-01-24, 2025-02-10; Snow 2025-01-24, 2025-02-10, 2025-04-01, 2025-07-14

#### bq053 — our verdict: two_readings
- Our audit flag (not an official source): The question asks for the 'change ... from 1995 to 2015' but defines it as 'the difference between the number of trees not marked as dead in 1995 and the number of trees alive in 2015'; the gold takes 2015 minus 1995, and lanes 1 …
- Lite gold SQL: added [d72b6a2](https://github.com/xlang-ai/Spider2/commit/d72b6a2f29079cd3f6abb72dc89eff3216cb5394) (2025-02-27); never modified afterwards
- Lite gold CSV commits: [ef559e1](https://github.com/xlang-ai/Spider2/commit/ef559e1c56c8bb13d12ed3d97a5c5481c05690d7) (2024-12-12) "upload spider2 full examples and answer": added bq053.csv → [5fa8a51](https://github.com/xlang-ai/Spider2/commit/5fa8a5179c411c22ff8fd902c9e01c5bc2bf6c47) (2025-11-02) "update spider2lite eval": added bq053_a.csv; renamed bq053.csv → bq053_b.csv
- Lite eval line: cc=[], ignore_order=true at first release; [5fa8a51](https://github.com/xlang-ai/Spider2/commit/5fa8a5179c411c22ff8fd902c9e01c5bc2bf6c47) (2025-11-02): cc=[], ignore_order=true → cc=[[3],[1]], ignore_order=true
- Snow (sf_bq053) gold CSV commits: [9615ebf](https://github.com/xlang-ai/Spider2/commit/9615ebfbe8bcafcd690321a560e98737f5105ff0) (2024-12-12) "release gold answers": added sf_bq053.csv → [575a7a4](https://github.com/xlang-ai/Spider2/commit/575a7a4fab3515fc81e806481cd2164d05a26292) (2025-10-29) "update 1029": added sf_bq053_a.csv; renamed sf_bq053.csv → sf_bq053_b.csv; no Snow gold SQL
- Snow eval line: cc=[], ignore_order=true at first release; [575a7a4](https://github.com/xlang-ai/Spider2/commit/575a7a4fab3515fc81e806481cd2164d05a26292) (2025-10-29): cc=[], ignore_order=true → cc=[[3],[1]], ignore_order=true
- Pre-rewrite gold (Lite, at 5fa8a517^): `bq053.csv`: 8 data rows, header `fall_color,change`
- Gold at main: 2 file(s) (_a, _b), byte-identical to the Snow twin's; no pre-rewrite file survives byte-for-byte
- Question-text edits (context): Lite 2025-01-28, 2025-02-10; Snow 2025-01-28, 2025-02-10, 2025-04-01, 2025-07-14

#### bq054 — our verdict: two_readings
- Our audit flag (not an official source): The gold adds 2005 counts and uses two different mappings of the 1995 status values, neither of which counts every 1995 record in the total; lanes 0 and 1 report only the two compared years and count every record, a reading the qu…
- Lite gold SQL: none in the repo (never published)
- Lite gold CSV commits: [ef559e1](https://github.com/xlang-ai/Spider2/commit/ef559e1c56c8bb13d12ed3d97a5c5481c05690d7) (2024-12-12) "upload spider2 full examples and answer": added bq054.csv → [8208a4d](https://github.com/xlang-ai/Spider2/commit/8208a4d8091f764f32303b75a05a3594035d2318) (2025-01-28) "update snow": added bq054_a.csv; renamed bq054.csv → bq054_b.csv → [5fa8a51](https://github.com/xlang-ai/Spider2/commit/5fa8a5179c411c22ff8fd902c9e01c5bc2bf6c47) (2025-11-02) "update spider2lite eval": modified bq054_a.csv; modified bq054_b.csv
- Lite eval line: cc=[0,1,2,3,4], ignore_order=false at first release; [5fa8a51](https://github.com/xlang-ai/Spider2/commit/5fa8a5179c411c22ff8fd902c9e01c5bc2bf6c47) (2025-11-02): cc=[0,1,2,3,4], ignore_order=false → cc=[2,3,4,5,6,7,8,9,10], ignore_order=true
- Snow (sf_bq054) gold CSV commits: [9615ebf](https://github.com/xlang-ai/Spider2/commit/9615ebfbe8bcafcd690321a560e98737f5105ff0) (2024-12-12) "release gold answers": added sf_bq054.csv → [8208a4d](https://github.com/xlang-ai/Spider2/commit/8208a4d8091f764f32303b75a05a3594035d2318) (2025-01-28) "update snow": added sf_bq054_a.csv; renamed sf_bq054.csv → sf_bq054_b.csv → [575a7a4](https://github.com/xlang-ai/Spider2/commit/575a7a4fab3515fc81e806481cd2164d05a26292) (2025-10-29) "update 1029": modified sf_bq054_a.csv; modified sf_bq054_b.csv; no Snow gold SQL
- Snow eval line: cc=[0,1,2,3,4], ignore_order=false at first release; [575a7a4](https://github.com/xlang-ai/Spider2/commit/575a7a4fab3515fc81e806481cd2164d05a26292) (2025-10-29): cc=[0,1,2,3,4], ignore_order=false → cc=[2,3,4,5,6,7,8,9,10], ignore_order=true
- Pre-rewrite gold (Lite, at 5fa8a517^): `bq054_a.csv`: 10 data rows, header `upper_latin,count_2015,count_1995,count_growth,alive_growth,dead_growt`; `bq054_b.csv`: 10 data rows, header `upper_latin,count_2015,count_1995,count_growth,alive_growth,dead_growt`
- Gold at main: 2 file(s) (_a, _b), byte-identical to the Snow twin's; no pre-rewrite file survives byte-for-byte
- Question-text edits (context): Lite 2025-02-10; Snow 2025-02-10, 2025-04-01, 2025-07-14

#### bq090 — our verdict: two_readings
- Our audit flag (not an official source): The Nov 2025 files define intrinsic value as max(0, LastPx - StrikePrice); the original gold and the gold SQL use StrikePrice - LastPx, which lane 1 reproduces exactly.
- Lite gold SQL: added [d72b6a2](https://github.com/xlang-ai/Spider2/commit/d72b6a2f29079cd3f6abb72dc89eff3216cb5394) (2025-02-27); never modified afterwards
- Lite gold CSV commits: [ef559e1](https://github.com/xlang-ai/Spider2/commit/ef559e1c56c8bb13d12ed3d97a5c5481c05690d7) (2024-12-12) "upload spider2 full examples and answer": added bq090.csv → [5fa8a51](https://github.com/xlang-ai/Spider2/commit/5fa8a5179c411c22ff8fd902c9e01c5bc2bf6c47) (2025-11-02) "update spider2lite eval": deleted bq090.csv; added bq090_a.csv; added bq090_b.csv
- Lite eval line: cc=[], ignore_order=false at first release; [5fa8a51](https://github.com/xlang-ai/Spider2/commit/5fa8a5179c411c22ff8fd902c9e01c5bc2bf6c47) (2025-11-02): cc=[], ignore_order=false → cc=[], ignore_order=true
- Snow (sf_bq090) gold CSV commits: [9615ebf](https://github.com/xlang-ai/Spider2/commit/9615ebfbe8bcafcd690321a560e98737f5105ff0) (2024-12-12) "release gold answers": added sf_bq090.csv → [575a7a4](https://github.com/xlang-ai/Spider2/commit/575a7a4fab3515fc81e806481cd2164d05a26292) (2025-10-29) "update 1029": deleted sf_bq090.csv; added sf_bq090_a.csv; added sf_bq090_b.csv; no Snow gold SQL
- Snow eval line: cc=[], ignore_order=false at first release; [575a7a4](https://github.com/xlang-ai/Spider2/commit/575a7a4fab3515fc81e806481cd2164d05a26292) (2025-10-29): cc=[], ignore_order=false → cc=[], ignore_order=true
- Pre-rewrite gold (Lite, at 5fa8a517^): `bq090.csv`: `output | 0.02306944977`
- Gold at main: 2 file(s) (_a, _b), byte-identical to the Snow twin's; no pre-rewrite file survives byte-for-byte
- Question-text edits (context): Lite none after first release; Snow none after first release

#### bq094 — our verdict: two_readings
- Our audit flag (not an official source): The current files read 'received a total amount of individual contributions between $0 and $200' as a filter on the committee's total, the pre-Nov-2025 gold read it as a per-contribution small-dollar filter; lanes 0 and 1 take the…
- Lite gold SQL: none in the repo (never published)
- Lite gold CSV commits: [ef559e1](https://github.com/xlang-ai/Spider2/commit/ef559e1c56c8bb13d12ed3d97a5c5481c05690d7) (2024-12-12) "upload spider2 full examples and answer": added bq094.csv → [5fa8a51](https://github.com/xlang-ai/Spider2/commit/5fa8a5179c411c22ff8fd902c9e01c5bc2bf6c47) (2025-11-02) "update spider2lite eval": deleted bq094.csv; added bq094_a.csv; added bq094_b.csv; added bq094_c.csv; added bq094_d.csv; added bq094_e.csv; added bq094_f.csv
- Lite eval line: cc=[], ignore_order=true at first release; [5fa8a51](https://github.com/xlang-ai/Spider2/commit/5fa8a5179c411c22ff8fd902c9e01c5bc2bf6c47) (2025-11-02): cc=[], ignore_order=true → cc=[3], ignore_order=true
- Snow (sf_bq094) gold CSV commits: [9615ebf](https://github.com/xlang-ai/Spider2/commit/9615ebfbe8bcafcd690321a560e98737f5105ff0) (2024-12-12) "release gold answers": added sf_bq094.csv → [575a7a4](https://github.com/xlang-ai/Spider2/commit/575a7a4fab3515fc81e806481cd2164d05a26292) (2025-10-29) "update 1029": deleted sf_bq094.csv; added sf_bq094_a.csv; added sf_bq094_b.csv; added sf_bq094_c.csv; added sf_bq094_d.csv; added sf_bq094_e.csv; added sf_bq094_f.csv; no Snow gold SQL
- Snow eval line: cc=[], ignore_order=true at first release; [575a7a4](https://github.com/xlang-ai/Spider2/commit/575a7a4fab3515fc81e806481cd2164d05a26292) (2025-10-29): cc=[], ignore_order=true → cc=[3], ignore_order=true
- Pre-rewrite gold (Lite, at 5fa8a517^): `bq094.csv`: 1532 data rows, header `Committee_Name,Number_of_Candidates,Candidates_Supported,Total_Small_D`
- Gold at main: 6 file(s) (_a, _b, _c, _d, _e, _f), byte-identical to the Snow twin's; no pre-rewrite file survives byte-for-byte
- Question-text edits (context): Lite 2025-01-28, 2025-02-10; Snow 2025-01-28, 2025-02-10, 2025-04-01, 2025-07-14

#### bq102 — our verdict: two_readings
- Our audit flag (not an official source): Both files pool gnomAD v2.1.1 exomes and genomes, while the gold SQL used genomes only (48 positions before Nov 2025); lane 2 uses exomes only, an equally fair reading of 'Using data from the gnomAD v2.1.1 version', and differs fr…
- Lite gold SQL: added [d72b6a2](https://github.com/xlang-ai/Spider2/commit/d72b6a2f29079cd3f6abb72dc89eff3216cb5394) (2025-02-27); never modified afterwards
- Lite gold CSV commits: first published in the Nov 2024 release ([c62529c](https://github.com/xlang-ai/Spider2/commit/c62529ceb020dbde672e09be5ce28bf0787fc2bd) (2024-11-08), moved into `gold/` by [f8be2c6](https://github.com/xlang-ai/Spider2/commit/f8be2c664d6ebefc3da0af4d5e495003ef9c377f) (2024-11-10)) → [5fa8a51](https://github.com/xlang-ai/Spider2/commit/5fa8a5179c411c22ff8fd902c9e01c5bc2bf6c47) (2025-11-02) "update spider2lite eval": deleted bq102.csv; added bq102_a.csv; added bq102_b.csv
- Lite eval line: cc=[], ignore_order=true at first release
- Snow (sf_bq102) gold CSV commits: [d09411d](https://github.com/xlang-ai/Spider2/commit/d09411d5f6e670a7e0270299bcf0a06138cb5751) (2024-11-09) "update examples 1108": added sf_bq102.csv → [575a7a4](https://github.com/xlang-ai/Spider2/commit/575a7a4fab3515fc81e806481cd2164d05a26292) (2025-10-29) "update 1029": deleted sf_bq102.csv; added sf_bq102_a.csv; added sf_bq102_b.csv; no Snow gold SQL
- Snow eval line: cc=[], ignore_order=true at first release
- Pre-rewrite gold (Lite, at 5fa8a517^): `bq102.csv`: 48 data rows, header `id`
- Gold at main: 2 file(s) (_a, _b), byte-identical to the Snow twin's; no pre-rewrite file survives byte-for-byte
- Question-text edits (context): Lite none after first release; Snow none after first release

#### bq130 — our verdict: two_readings
- Our audit flag (not an official source): All eight current files require the state ranking plus the county ranking (10 or more rows, frequency and rank scored), while the question ends with 'identify its top five counties' and the gold SQL and pre-rewrite gold return onl…
- Lite gold SQL: added [d72b6a2](https://github.com/xlang-ai/Spider2/commit/d72b6a2f29079cd3f6abb72dc89eff3216cb5394) (2025-02-27); never modified afterwards
- Lite gold CSV commits: first published in the Nov 2024 release ([c62529c](https://github.com/xlang-ai/Spider2/commit/c62529ceb020dbde672e09be5ce28bf0787fc2bd) (2024-11-08), moved into `gold/` by [f8be2c6](https://github.com/xlang-ai/Spider2/commit/f8be2c664d6ebefc3da0af4d5e495003ef9c377f) (2024-11-10)) → [5fa8a51](https://github.com/xlang-ai/Spider2/commit/5fa8a5179c411c22ff8fd902c9e01c5bc2bf6c47) (2025-11-02) "update spider2lite eval": deleted bq130.csv; added bq130_a.csv; added bq130_b.csv; added bq130_c.csv; added bq130_d.csv; added bq130_e.csv; added bq130_f.csv; added bq130_g.csv; added bq130_h.csv
- Lite eval line: cc=[], ignore_order=true at first release; [5fa8a51](https://github.com/xlang-ai/Spider2/commit/5fa8a5179c411c22ff8fd902c9e01c5bc2bf6c47) (2025-11-02): cc=[], ignore_order=true → cc=[2,3], ignore_order=true
- Snow (sf_bq130) gold CSV commits: [d09411d](https://github.com/xlang-ai/Spider2/commit/d09411d5f6e670a7e0270299bcf0a06138cb5751) (2024-11-09) "update examples 1108": added sf_bq130.csv → [575a7a4](https://github.com/xlang-ai/Spider2/commit/575a7a4fab3515fc81e806481cd2164d05a26292) (2025-10-29) "update 1029": deleted sf_bq130.csv; added sf_bq130_a.csv; added sf_bq130_b.csv; added sf_bq130_c.csv; added sf_bq130_d.csv; added sf_bq130_e.csv; added sf_bq130_f.csv; added sf_bq130_g.csv; added sf_bq130_h.csv; no Snow gold SQL
- Snow eval line: cc=[], ignore_order=true at first release; [575a7a4](https://github.com/xlang-ai/Spider2/commit/575a7a4fab3515fc81e806481cd2164d05a26292) (2025-10-29): cc=[], ignore_order=true → cc=[2,3], ignore_order=true
- Pre-rewrite gold (Lite, at 5fa8a517^): `bq130.csv`: `county | Cook | Lake | DuPage | Kane | Will`
- Gold at main: 8 file(s) (_a, _b, _c, _d, _e, _f, _g, _h), byte-identical to the Snow twin's; no pre-rewrite file survives byte-for-byte
- Question-text edits (context): Lite none after first release; Snow none after first release

#### bq165 — our verdict: two_readings
- Our audit flag (not an official source): The Nov 2025 files replaced the original breast-adenocarcinoma cohort (Morph 3111 AND Topo 0401, 783 samples) with a 3,377-sample cohort that is not limited to breast tumours, consistent with Morph 3111 OR Topo 0401; the wording a…
- Lite gold SQL: none in the repo (never published)
- Lite gold CSV commits: [ef559e1](https://github.com/xlang-ai/Spider2/commit/ef559e1c56c8bb13d12ed3d97a5c5481c05690d7) (2024-12-12) "upload spider2 full examples and answer": added bq165.csv → [5fa8a51](https://github.com/xlang-ai/Spider2/commit/5fa8a5179c411c22ff8fd902c9e01c5bc2bf6c47) (2025-11-02) "update spider2lite eval": deleted bq165.csv; added bq165_a.csv; added bq165_b.csv
- Lite eval line: cc=[1,3,4,6,7,8,9,10,11,12,13], ignore_order=false at first release; [5fa8a51](https://github.com/xlang-ai/Spider2/commit/5fa8a5179c411c22ff8fd902c9e01c5bc2bf6c47) (2025-11-02): cc=[1,3,4,6,7,8,9,10,11,12,13], ignore_order=false → cc=[1,3,4,6,7,8,9,10,11], ignore_order=true
- Snow (sf_bq165) gold CSV commits: [9615ebf](https://github.com/xlang-ai/Spider2/commit/9615ebfbe8bcafcd690321a560e98737f5105ff0) (2024-12-12) "release gold answers": added sf_bq165.csv → [575a7a4](https://github.com/xlang-ai/Spider2/commit/575a7a4fab3515fc81e806481cd2164d05a26292) (2025-10-29) "update 1029": deleted sf_bq165.csv; added sf_bq165_a.csv; added sf_bq165_b.csv; no Snow gold SQL
- Snow eval line: cc=[1,3,4,6,7,8,9,10,11,12,13], ignore_order=false at first release; [575a7a4](https://github.com/xlang-ai/Spider2/commit/575a7a4fab3515fc81e806481cd2164d05a26292) (2025-10-29): cc=[1,3,4,6,7,8,9,10,11,12,13], ignore_order=false → cc=[1,3,4,6,7,8,9,10,11], ignore_order=true
- Pre-rewrite gold (Lite, at 5fa8a517^): `bq165.csv`: 320 data rows, header `chromosome,chr_ord,cytoband_name,hg38_start,hg38_stop,sCount,total_gai`
- Gold at main: 2 file(s) (_a, _b), byte-identical to the Snow twin's; no pre-rewrite file survives byte-for-byte
- Question-text edits (context): Lite none after first release; Snow none after first release

#### bq185 — our verdict: two_readings
- Our audit flag (not an official source): All answers use the same 19 trips: file b averages exact durations (101.0026 min), file a averages Snowflake's whole-minute DATEDIFF (101.0526), and lanes 0, 1 and 3 average BigQuery's whole-minute TIMESTAMP_DIFF(MINUTE), which tr…
- Lite gold SQL: added [d9d2878](https://github.com/xlang-ai/Spider2/commit/d9d287824b95a6048d0d93a3c35590748dd0880b) (2024-11-13); never modified afterwards
- Lite gold CSV commits: first published in the Nov 2024 release ([c62529c](https://github.com/xlang-ai/Spider2/commit/c62529ceb020dbde672e09be5ce28bf0787fc2bd) (2024-11-08), moved into `gold/` by [f8be2c6](https://github.com/xlang-ai/Spider2/commit/f8be2c664d6ebefc3da0af4d5e495003ef9c377f) (2024-11-10)) → [5fa8a51](https://github.com/xlang-ai/Spider2/commit/5fa8a5179c411c22ff8fd902c9e01c5bc2bf6c47) (2025-11-02) "update spider2lite eval": deleted bq185.csv; added bq185_a.csv; added bq185_b.csv
- Lite eval line: cc=[], ignore_order=false at first release; [5fa8a51](https://github.com/xlang-ai/Spider2/commit/5fa8a5179c411c22ff8fd902c9e01c5bc2bf6c47) (2025-11-02): cc=[], ignore_order=false → cc=[], ignore_order=true
- Snow (sf_bq185) gold CSV commits: [d09411d](https://github.com/xlang-ai/Spider2/commit/d09411d5f6e670a7e0270299bcf0a06138cb5751) (2024-11-09) "update examples 1108": added sf_bq185.csv → [575a7a4](https://github.com/xlang-ai/Spider2/commit/575a7a4fab3515fc81e806481cd2164d05a26292) (2025-10-29) "update 1029": deleted sf_bq185.csv; added sf_bq185_a.csv; added sf_bq185_b.csv; no Snow gold SQL
- Snow eval line: cc=[], ignore_order=false at first release; [575a7a4](https://github.com/xlang-ai/Spider2/commit/575a7a4fab3515fc81e806481cd2164d05a26292) (2025-10-29): cc=[], ignore_order=false → cc=[], ignore_order=true
- Pre-rewrite gold (Lite, at 5fa8a517^): `bq185.csv`: `output | 127.86190476190477`
- Gold at main: 2 file(s) (_a, _b), byte-identical to the Snow twin's; no pre-rewrite file survives byte-for-byte
- Question-text edits (context): Lite 2025-01-28, 2025-02-10; Snow 2025-01-28, 2025-02-10, 2025-04-01, 2025-07-14

#### bq220 — our verdict: two_readings
- Our audit flag (not an official source): The question names plot_tree as a source table; lane 3 joins it, which weights each condition by its plot's tree count, and reproduces the pre-Nov-2025 gold to six decimals, while all five current files equal the computation witho…
- Lite gold SQL: none in the repo (never published)
- Lite gold CSV commits: [ef559e1](https://github.com/xlang-ai/Spider2/commit/ef559e1c56c8bb13d12ed3d97a5c5481c05690d7) (2024-12-12) "upload spider2 full examples and answer": added bq220.csv → [5fa8a51](https://github.com/xlang-ai/Spider2/commit/5fa8a5179c411c22ff8fd902c9e01c5bc2bf6c47) (2025-11-02) "update spider2lite eval": deleted bq220.csv; added bq220_a.csv; added bq220_b.csv; added bq220_c.csv; added bq220_d.csv; added bq220_e.csv
- Lite eval line: cc=[], ignore_order=false at first release; [1ba1fa0](https://github.com/xlang-ai/Spider2/commit/1ba1fa0aabfb9d9830e1e226f24f42e5d48cb6c7) (2025-05-22): cc=[], ignore_order=false → cc=[], ignore_order=true; [5fa8a51](https://github.com/xlang-ai/Spider2/commit/5fa8a5179c411c22ff8fd902c9e01c5bc2bf6c47) (2025-11-02): cc=[], ignore_order=true → cc=[3], ignore_order=true
- Snow (sf_bq220) gold CSV commits: [9615ebf](https://github.com/xlang-ai/Spider2/commit/9615ebfbe8bcafcd690321a560e98737f5105ff0) (2024-12-12) "release gold answers": added sf_bq220.csv → [575a7a4](https://github.com/xlang-ai/Spider2/commit/575a7a4fab3515fc81e806481cd2164d05a26292) (2025-10-29) "update 1029": deleted sf_bq220.csv; added sf_bq220_a.csv; added sf_bq220_b.csv; added sf_bq220_c.csv; added sf_bq220_d.csv; added sf_bq220_e.csv; no Snow gold SQL
- Snow eval line: cc=[], ignore_order=false at first release; [575a7a4](https://github.com/xlang-ai/Spider2/commit/575a7a4fab3515fc81e806481cd2164d05a26292) (2025-10-29): cc=[], ignore_order=false → cc=[3], ignore_order=true
- Pre-rewrite gold (Lite, at 5fa8a517^): `bq220.csv`: 6 data rows, header `inventory_year,state_name,value`
- Gold at main: 5 file(s) (_a, _b, _c, _d, _e), byte-identical to the Snow twin's; no pre-rewrite file survives byte-for-byte
- Question-text edits (context): Lite 2025-02-10; Snow 2025-02-10, 2025-04-01, 2025-07-14

#### bq230 — our verdict: two_readings
- Our audit flag (not an official source): Lanes 2 and 3 return exactly the gold totals but stacked, one row per state and commodity, instead of one row per state with two columns; no file accepts that layout.
- Lite gold SQL: none in the repo (never published)
- Lite gold CSV commits: [ef559e1](https://github.com/xlang-ai/Spider2/commit/ef559e1c56c8bb13d12ed3d97a5c5481c05690d7) (2024-12-12) "upload spider2 full examples and answer": added bq230.csv → [5fa8a51](https://github.com/xlang-ai/Spider2/commit/5fa8a5179c411c22ff8fd902c9e01c5bc2bf6c47) (2025-11-02) "update spider2lite eval": deleted bq230.csv; added bq230_a.csv; added bq230_b.csv; added bq230_c.csv
- Lite eval line: cc=[], ignore_order=true at first release; [5fa8a51](https://github.com/xlang-ai/Spider2/commit/5fa8a5179c411c22ff8fd902c9e01c5bc2bf6c47) (2025-11-02): cc=[], ignore_order=true → cc=[[1,2],[2,3],[1,2]], ignore_order=true
- Snow (sf_bq230) gold CSV commits: [9615ebf](https://github.com/xlang-ai/Spider2/commit/9615ebfbe8bcafcd690321a560e98737f5105ff0) (2024-12-12) "release gold answers": added sf_bq230.csv → [575a7a4](https://github.com/xlang-ai/Spider2/commit/575a7a4fab3515fc81e806481cd2164d05a26292) (2025-10-29) "update 1029": deleted sf_bq230.csv; added sf_bq230_a.csv; added sf_bq230_b.csv; added sf_bq230_c.csv; no Snow gold SQL
- Snow eval line: cc=[], ignore_order=true at first release; [575a7a4](https://github.com/xlang-ai/Spider2/commit/575a7a4fab3515fc81e806481cd2164d05a26292) (2025-10-29): cc=[], ignore_order=true → cc=[[1,2],[2,3],[1,2]], ignore_order=true
- Pre-rewrite gold (Lite, at 5fa8a517^): `bq230.csv`: 9 data rows, header `state_name,corn_total_prod,mushrooms_total_prod`
- Gold at main: 3 file(s) (_a, _b, _c), byte-identical to the Snow twin's; no pre-rewrite file survives byte-for-byte
- Question-text edits (context): Lite 2025-02-10; Snow 2025-02-10, 2025-04-01, 2025-07-14

#### bq234 — our verdict: two_readings
- Our audit flag (not an official source): The gold ranks medications by generic_name (active ingredient); lanes 0, 1 and 3 rank by drug_name, which CMS defines as 'the name of the drug filled' (brand or generic) and uses to organise its own state drug tables, and this cha…
- Lite gold SQL: added [d72b6a2](https://github.com/xlang-ai/Spider2/commit/d72b6a2f29079cd3f6abb72dc89eff3216cb5394) (2025-02-27); never modified afterwards
- Lite gold CSV commits: [ef559e1](https://github.com/xlang-ai/Spider2/commit/ef559e1c56c8bb13d12ed3d97a5c5481c05690d7) (2024-12-12) "upload spider2 full examples and answer": added bq234.csv → [5fa8a51](https://github.com/xlang-ai/Spider2/commit/5fa8a5179c411c22ff8fd902c9e01c5bc2bf6c47) (2025-11-02) "update spider2lite eval": deleted bq234.csv; added bq234_a.csv; added bq234_b.csv
- Lite eval line: cc=[], ignore_order=true at first release; [5fa8a51](https://github.com/xlang-ai/Spider2/commit/5fa8a5179c411c22ff8fd902c9e01c5bc2bf6c47) (2025-11-02): cc=[], ignore_order=true → cc=[1,2], ignore_order=true
- Snow (sf_bq234) gold CSV commits: [9615ebf](https://github.com/xlang-ai/Spider2/commit/9615ebfbe8bcafcd690321a560e98737f5105ff0) (2024-12-12) "release gold answers": added sf_bq234.csv → [575a7a4](https://github.com/xlang-ai/Spider2/commit/575a7a4fab3515fc81e806481cd2164d05a26292) (2025-10-29) "update 1029": deleted sf_bq234.csv; added sf_bq234_a.csv; added sf_bq234_b.csv; no Snow gold SQL
- Snow eval line: cc=[], ignore_order=true at first release; [575a7a4](https://github.com/xlang-ai/Spider2/commit/575a7a4fab3515fc81e806481cd2164d05a26292) (2025-10-29): cc=[], ignore_order=true → cc=[1,2], ignore_order=true
- Pre-rewrite gold (Lite, at 5fa8a517^): `bq234.csv`: 61 data rows, header `state,drug_name`
- Gold at main: 2 file(s) (_a, _b), byte-identical to the Snow twin's; no pre-rewrite file survives byte-for-byte
- Question-text edits (context): Lite none after first release; Snow none after first release

#### bq278 — our verdict: two_readings
- Our audit flag (not an official source): Every file treats each state_name value as a state, including 20 Puerto Rico municipalities and Baja California (37 of 139 rows); lane 1 reads 'each state' as the 50 states plus DC and matches the files on all of those rows.
- Lite gold SQL: none in the repo (never published)
- Lite gold CSV commits: first published in the Nov 2024 release ([c62529c](https://github.com/xlang-ai/Spider2/commit/c62529ceb020dbde672e09be5ce28bf0787fc2bd) (2024-11-08), moved into `gold/` by [f8be2c6](https://github.com/xlang-ai/Spider2/commit/f8be2c664d6ebefc3da0af4d5e495003ef9c377f) (2024-11-10)) → [d79b85e](https://github.com/xlang-ai/Spider2/commit/d79b85e97be4bf68f62ba1e87e77531bdb3719c6) (2025-05-22) "update lite eval bq022 bq034 bq055 bq169": renamed bq278.csv → bq278_a.csv; added bq278_b.csv → [5fa8a51](https://github.com/xlang-ai/Spider2/commit/5fa8a5179c411c22ff8fd902c9e01c5bc2bf6c47) (2025-11-02) "update spider2lite eval": modified bq278_a.csv; modified bq278_b.csv; added bq278_c.csv; added bq278_d.csv; added bq278_e.csv; added bq278_f.csv; added bq278_g.csv
- Lite eval line: cc=[0,2,3,4,5,6,7,8,9,10], ignore_order=false at first release; [5fa8a51](https://github.com/xlang-ai/Spider2/commit/5fa8a5179c411c22ff8fd902c9e01c5bc2bf6c47) (2025-11-02): cc=[0,2,3,4,5,6,7,8,9,10], ignore_order=false → cc=[0,2,3,4,5,6,7,8,9,10], ignore_order=true
- Snow (sf_bq278) gold CSV commits: [d09411d](https://github.com/xlang-ai/Spider2/commit/d09411d5f6e670a7e0270299bcf0a06138cb5751) (2024-11-09) "update examples 1108": added sf_bq278.csv → [575a7a4](https://github.com/xlang-ai/Spider2/commit/575a7a4fab3515fc81e806481cd2164d05a26292) (2025-10-29) "update 1029": deleted sf_bq278.csv; added sf_bq278_a.csv; added sf_bq278_b.csv; added sf_bq278_c.csv; added sf_bq278_d.csv; added sf_bq278_e.csv; added sf_bq278_f.csv; added sf_bq278_g.csv; no Snow gold SQL
- Snow eval line: cc=[0,2,3,4,5,6,7,8,9,10], ignore_order=false at first release; [575a7a4](https://github.com/xlang-ai/Spider2/commit/575a7a4fab3515fc81e806481cd2164d05a26292) (2025-10-29): cc=[0,2,3,4,5,6,7,8,9,10], ignore_order=false → cc=[0,2,3,4,5,6,7,8,9,10], ignore_order=true
- Pre-rewrite gold (Lite, at 5fa8a517^): `bq278_a.csv`: 1 data rows, header `state_name,Google_Maps_Buildings_Avail_for_Solar,Percent_GMap_Covered_`; `bq278_b.csv`: 139 data rows, header `State,Data_Level,Buildings_Avail_for_Solar,Percent_GMap_Covered_by_Pro`. **Snow differed** (at 575a7a4f^): `sf_bq278.csv`: `state_name,Google_Maps_Buildings_Avail_for_Solar,Percent_GMap_Covered_by_Proj_Sunroof,Percent_Covered_that_Suitable_for_Solar,Available_Buildings,Total_Panels_Potential,Kw_total_all_panel_250w,Total_Energy_Potential,Carbon_Offset,Current_Buildings_with_Solar_Panel,Building_Gap | California,8607224,89.8,88.4,6832690,652983168,163245792.0,242638396940.61914,66878632,331274,6501416`
- Gold at main: 7 file(s) (_a, _b, _c, _d, _e, _f, _g), byte-identical to the Snow twin's; no pre-rewrite file survives byte-for-byte
- Question-text edits (context): Lite 2025-01-28; Snow 2025-01-28, 2025-04-01, 2025-07-14

#### bq293 — our verdict: two_readings
- Our audit flag (not an official source): The file's 168-hour and 336-hour lags and 14/21-day moving averages for 1 January 2015 come from December 2014 trips, which the named table tlc_yellow_trips_2015 does not hold; a 2015-table-only reading gives empty lookbacks inste…
- Lite gold SQL: none in the repo (never published)
- Lite gold CSV commits: [ef559e1](https://github.com/xlang-ai/Spider2/commit/ef559e1c56c8bb13d12ed3d97a5c5481c05690d7) (2024-12-12) "upload spider2 full examples and answer": added bq293.csv → [8208a4d](https://github.com/xlang-ai/Spider2/commit/8208a4d8091f764f32303b75a05a3594035d2318) (2025-01-28) "update snow": modified bq293.csv → [d79b85e](https://github.com/xlang-ai/Spider2/commit/d79b85e97be4bf68f62ba1e87e77531bdb3719c6) (2025-05-22) "update lite eval bq022 bq034 bq055 bq169": renamed bq293.csv → bq293_a.csv; added bq293_b.csv → [5fa8a51](https://github.com/xlang-ai/Spider2/commit/5fa8a5179c411c22ff8fd902c9e01c5bc2bf6c47) (2025-11-02) "update spider2lite eval": modified bq293_a.csv; deleted bq293_b.csv
- Lite eval line: cc=[5,6,7,8,9,13], ignore_order=true at first release; [5fa8a51](https://github.com/xlang-ai/Spider2/commit/5fa8a5179c411c22ff8fd902c9e01c5bc2bf6c47) (2025-11-02): cc=[5,6,7,8,9,13], ignore_order=true → cc=[5,6,7,8,9], ignore_order=true
- Snow (sf_bq293) gold CSV commits: [9615ebf](https://github.com/xlang-ai/Spider2/commit/9615ebfbe8bcafcd690321a560e98737f5105ff0) (2024-12-12) "release gold answers": added sf_bq293.csv → [8208a4d](https://github.com/xlang-ai/Spider2/commit/8208a4d8091f764f32303b75a05a3594035d2318) (2025-01-28) "update snow": modified sf_bq293.csv → [575a7a4](https://github.com/xlang-ai/Spider2/commit/575a7a4fab3515fc81e806481cd2164d05a26292) (2025-10-29) "update 1029": deleted sf_bq293.csv; added sf_bq293_a.csv; no Snow gold SQL
- Snow eval line: cc=[5,6,7,8,9,13], ignore_order=true at first release; [575a7a4](https://github.com/xlang-ai/Spider2/commit/575a7a4fab3515fc81e806481cd2164d05a26292) (2025-10-29): cc=[5,6,7,8,9,13], ignore_order=true → cc=[5,6,7,8,9], ignore_order=true
- Pre-rewrite gold (Lite, at 5fa8a517^): `bq293_a.csv`: 15 data rows, header `zip_code,pickup_hour,month,day,weekday,hour,is_weekend,cnt,lag_1h_cnt,`; `bq293_b.csv`: 5 data rows, header `zip_code,pickup_hour,month,day,weekday,hour,is_weekend,cnt,lag_1h_cnt,`. **Snow differed** (at 575a7a4f^): `sf_bq293.csv`: 15 data rows, header `zip_code,pickup_hour,month,day,weekday,hour,is_weekend,cnt,lag_1h_cnt,`
- Gold at main: 1 file(s) (_a), byte-identical to the Snow twin's; no pre-rewrite file survives byte-for-byte
- Question-text edits (context): Lite 2025-01-10, 2025-01-28, 2025-04-01; Snow 2025-01-10, 2025-01-28, 2025-04-01, 2025-05-29, 2025-07-14

#### bq330 — our verdict: two_readings
- Our audit flag (not an official source): The document's last step reads either as the maximum over block groups within each ZIP (current files: 80111, the ZIP with the most locations) or as the ZIP with the highest per-block-group aggregate (the gold SQL's sum gave the p…
- Lite gold SQL: added [d72b6a2](https://github.com/xlang-ai/Spider2/commit/d72b6a2f29079cd3f6abb72dc89eff3216cb5394) (2025-02-27); never modified afterwards
- Lite gold CSV commits: [ef559e1](https://github.com/xlang-ai/Spider2/commit/ef559e1c56c8bb13d12ed3d97a5c5481c05690d7) (2024-12-12) "upload spider2 full examples and answer": added bq330.csv → [5fa8a51](https://github.com/xlang-ai/Spider2/commit/5fa8a5179c411c22ff8fd902c9e01c5bc2bf6c47) (2025-11-02) "update spider2lite eval": renamed bq330.csv → bq330_a.csv; added bq330_b.csv
- Lite eval line: cc=[], ignore_order=false at first release; [5fa8a51](https://github.com/xlang-ai/Spider2/commit/5fa8a5179c411c22ff8fd902c9e01c5bc2bf6c47) (2025-11-02): cc=[], ignore_order=false → cc=[], ignore_order=true
- Snow (sf_bq330) gold CSV commits: [9615ebf](https://github.com/xlang-ai/Spider2/commit/9615ebfbe8bcafcd690321a560e98737f5105ff0) (2024-12-12) "release gold answers": added sf_bq330.csv → [575a7a4](https://github.com/xlang-ai/Spider2/commit/575a7a4fab3515fc81e806481cd2164d05a26292) (2025-10-29) "update 1029": renamed sf_bq330.csv → sf_bq330_a.csv; added sf_bq330_b.csv; no Snow gold SQL
- Snow eval line: cc=[], ignore_order=false at first release; [575a7a4](https://github.com/xlang-ai/Spider2/commit/575a7a4fab3515fc81e806481cd2164d05a26292) (2025-10-29): cc=[], ignore_order=false → cc=[], ignore_order=true
- Pre-rewrite gold (Lite, at 5fa8a517^): `bq330.csv`: `zip_code | 80501`
- Gold at main: 2 file(s) (_a, _b), byte-identical to the Snow twin's; no pre-rewrite file survives byte-for-byte
- Question-text edits (context): Lite none after first release; Snow none after first release

#### bq354 — our verdict: two_readings
- Our audit flag (not an official source): The current files also map the ICD-10-CM subcategory codes (L20.x, L40.x) before taking descendants (atopic dermatitis 64,672, psoriasis 136,413 participants); lanes 0 and 3 map only the four category codes and take descendants, w…
- Lite gold SQL: added [d9d2878](https://github.com/xlang-ai/Spider2/commit/d9d287824b95a6048d0d93a3c35590748dd0880b) (2024-11-13); never modified afterwards
- Lite gold CSV commits: first published in the Nov 2024 release ([c62529c](https://github.com/xlang-ai/Spider2/commit/c62529ceb020dbde672e09be5ce28bf0787fc2bd) (2024-11-08), moved into `gold/` by [f8be2c6](https://github.com/xlang-ai/Spider2/commit/f8be2c664d6ebefc3da0af4d5e495003ef9c377f) (2024-11-10)) → [5fa8a51](https://github.com/xlang-ai/Spider2/commit/5fa8a5179c411c22ff8fd902c9e01c5bc2bf6c47) (2025-11-02) "update spider2lite eval": deleted bq354.csv; added bq354_a.csv; added bq354_b.csv
- Lite eval line: cc=[], ignore_order=true at first release
- Snow (sf_bq354) gold CSV commits: [d09411d](https://github.com/xlang-ai/Spider2/commit/d09411d5f6e670a7e0270299bcf0a06138cb5751) (2024-11-09) "update examples 1108": added sf_bq354.csv → [575a7a4](https://github.com/xlang-ai/Spider2/commit/575a7a4fab3515fc81e806481cd2164d05a26292) (2025-10-29) "update 1029": deleted sf_bq354.csv; added sf_bq354_a.csv; added sf_bq354_b.csv; no Snow gold SQL
- Snow eval line: cc=[], ignore_order=true at first release
- Pre-rewrite gold (Lite, at 5fa8a517^): `bq354.csv`: `skin_condition,percentage_of_participants | Vitiligo,1.3485149059503467 | Psoriasis,1.7187999601178585 | Acne,1.1599342632290095 | Atopic dermatitis,2.6032122314401924`
- Gold at main: 2 file(s) (_a, _b), byte-identical to the Snow twin's; no pre-rewrite file survives byte-for-byte
- Question-text edits (context): Lite 2025-01-28; Snow 2025-01-28, 2025-04-01, 2025-07-14

#### bq366 — our verdict: two_readings
- Our audit flag (not an official source): The files apply the 500-artwork threshold to each label across the whole collection and list the top three labels for all 1,494 periods (counts down to 1), while the lanes, the gold SQL and the pre-rewrite gold apply it to each pe…
- Lite gold SQL: added [d72b6a2](https://github.com/xlang-ai/Spider2/commit/d72b6a2f29079cd3f6abb72dc89eff3216cb5394) (2025-02-27); never modified afterwards
- Lite gold CSV commits: [ef559e1](https://github.com/xlang-ai/Spider2/commit/ef559e1c56c8bb13d12ed3d97a5c5481c05690d7) (2024-12-12) "upload spider2 full examples and answer": added bq366.csv → [5fa8a51](https://github.com/xlang-ai/Spider2/commit/5fa8a5179c411c22ff8fd902c9e01c5bc2bf6c47) (2025-11-02) "update spider2lite eval": deleted bq366.csv; added bq366_a.csv; added bq366_b.csv; added bq366_c.csv; added bq366_d.csv; added bq366_e.csv
- Lite eval line: cc=[], ignore_order=true at first release; [5fa8a51](https://github.com/xlang-ai/Spider2/commit/5fa8a5179c411c22ff8fd902c9e01c5bc2bf6c47) (2025-11-02): cc=[], ignore_order=true → cc=[2], ignore_order=true
- Snow (sf_bq366) gold CSV commits: [9615ebf](https://github.com/xlang-ai/Spider2/commit/9615ebfbe8bcafcd690321a560e98737f5105ff0) (2024-12-12) "release gold answers": added sf_bq366.csv → [575a7a4](https://github.com/xlang-ai/Spider2/commit/575a7a4fab3515fc81e806481cd2164d05a26292) (2025-10-29) "update 1029": deleted sf_bq366.csv; added sf_bq366_a.csv; added sf_bq366_b.csv; added sf_bq366_c.csv; added sf_bq366_d.csv; added sf_bq366_e.csv; no Snow gold SQL
- Snow eval line: cc=[], ignore_order=true at first release; [575a7a4](https://github.com/xlang-ai/Spider2/commit/575a7a4fab3515fc81e806481cd2164d05a26292) (2025-10-29): cc=[], ignore_order=true → cc=[2], ignore_order=true
- Pre-rewrite gold (Lite, at 5fa8a517^): `bq366.csv`: 17 data rows, header `period,description,c`
- Gold at main: 5 file(s) (_a, _b, _c, _d, _e), byte-identical to the Snow twin's; no pre-rewrite file survives byte-for-byte
- Question-text edits (context): Lite 2025-01-28; Snow 2025-01-28, 2025-04-01, 2025-07-14

#### bq393 — our verdict: two_readings
- Our audit flag (not an official source): The question allows the first inactive month after the last activity or the latest empty month inside the activity span, numbered from 1 or as months since first activity; the files accept only the first with 1-based numbering (21…
- Lite gold SQL: none in the repo (never published)
- Lite gold CSV commits: [ef559e1](https://github.com/xlang-ai/Spider2/commit/ef559e1c56c8bb13d12ed3d97a5c5481c05690d7) (2024-12-12) "upload spider2 full examples and answer": added bq393.csv → [5fa8a51](https://github.com/xlang-ai/Spider2/commit/5fa8a5179c411c22ff8fd902c9e01c5bc2bf6c47) (2025-11-02) "update spider2lite eval": deleted bq393.csv; added bq393_a.csv; added bq393_b.csv
- Lite eval line: cc=[], ignore_order=false at first release; [5fa8a51](https://github.com/xlang-ai/Spider2/commit/5fa8a5179c411c22ff8fd902c9e01c5bc2bf6c47) (2025-11-02): cc=[], ignore_order=false → cc=[1], ignore_order=true
- Snow (sf_bq393) gold CSV commits: [9615ebf](https://github.com/xlang-ai/Spider2/commit/9615ebfbe8bcafcd690321a560e98737f5105ff0) (2024-12-12) "release gold answers": added sf_bq393.csv → [575a7a4](https://github.com/xlang-ai/Spider2/commit/575a7a4fab3515fc81e806481cd2164d05a26292) (2025-10-29) "update 1029": deleted sf_bq393.csv; added sf_bq393_a.csv; added sf_bq393_b.csv; no Snow gold SQL
- Snow eval line: cc=[], ignore_order=false at first release; [575a7a4](https://github.com/xlang-ai/Spider2/commit/575a7a4fab3515fc81e806481cd2164d05a26292) (2025-10-29): cc=[], ignore_order=false → cc=[1], ignore_order=true
- Pre-rewrite gold (Lite, at 5fa8a517^): `bq393.csv`: `userid,month_number | gaborcselle,213`
- Gold at main: 2 file(s) (_a, _b), byte-identical to the Snow twin's; no pre-rewrite file survives byte-for-byte
- Question-text edits (context): Lite 2025-04-01; Snow 2025-07-14

#### ga019 — our verdict: two_readings
- Our audit flag (not an official source): The current files measure installs differently (cohorts of 3,082 and 3,255 users; file a takes install time from user_first_touch_timestamp) and dropped the first_open-event reading, which was the official answer until Nov 2025 an…
- Lite gold SQL: added [d9d2878](https://github.com/xlang-ai/Spider2/commit/d9d287824b95a6048d0d93a3c35590748dd0880b) (2024-11-13); never modified afterwards
- Lite gold CSV commits: first published in the Nov 2024 release ([c62529c](https://github.com/xlang-ai/Spider2/commit/c62529ceb020dbde672e09be5ce28bf0787fc2bd) (2024-11-08), moved into `gold/` by [f8be2c6](https://github.com/xlang-ai/Spider2/commit/f8be2c664d6ebefc3da0af4d5e495003ef9c377f) (2024-11-10)) → [4c41c40](https://github.com/xlang-ai/Spider2/commit/4c41c40b3e7df06c98c818e1648fb4cfd07295c0) (2025-01-22) "update lite and snow examples 0121": deleted ga019.csv; added ga019_a.csv; added ga019_b.csv → [5fa8a51](https://github.com/xlang-ai/Spider2/commit/5fa8a5179c411c22ff8fd902c9e01c5bc2bf6c47) (2025-11-02) "update spider2lite eval": modified ga019_a.csv; modified ga019_b.csv; added ga019_c.csv; added ga019_d.csv
- Lite eval line: cc=[], ignore_order=false at first release; [5fa8a51](https://github.com/xlang-ai/Spider2/commit/5fa8a5179c411c22ff8fd902c9e01c5bc2bf6c47) (2025-11-02): cc=[], ignore_order=false → cc=[], ignore_order=true
- Snow (sf_ga019) gold CSV commits: [d09411d](https://github.com/xlang-ai/Spider2/commit/d09411d5f6e670a7e0270299bcf0a06138cb5751) (2024-11-09) "update examples 1108": added sf_ga019.csv → [4c41c40](https://github.com/xlang-ai/Spider2/commit/4c41c40b3e7df06c98c818e1648fb4cfd07295c0) (2025-01-22) "update lite and snow examples ": deleted sf_ga019.csv; added sf_ga019_a.csv; added sf_ga019_b.csv → [575a7a4](https://github.com/xlang-ai/Spider2/commit/575a7a4fab3515fc81e806481cd2164d05a26292) (2025-10-29) "update 1029": modified sf_ga019_a.csv; modified sf_ga019_b.csv; added sf_ga019_c.csv; added sf_ga019_d.csv; no Snow gold SQL
- Snow eval line: cc=[], ignore_order=false at first release; [575a7a4](https://github.com/xlang-ai/Spider2/commit/575a7a4fab3515fc81e806481cd2164d05a26292) (2025-10-29): cc=[], ignore_order=false → cc=[], ignore_order=true
- Pre-rewrite gold (Lite, at 5fa8a517^): `ga019_a.csv`: `answer | 70.45712127`; `ga019_b.csv`: `answer | 70.5705`
- Gold at main: 4 file(s) (_a, _b, _c, _d), byte-identical to the Snow twin's; no pre-rewrite file survives byte-for-byte
- Question-text edits (context): Lite none after first release; Snow none after first release

#### bq064 — our verdict: unclear
- Our audit flag (not an official source): The files were computed on an older version of the zip-code boundaries (98155 passes the gold's own 5-mile filter in the files but not in today's table, and population moves between neighbouring zips), so no lane can reproduce the…
- Lite gold SQL: added [d72b6a2](https://github.com/xlang-ai/Spider2/commit/d72b6a2f29079cd3f6abb72dc89eff3216cb5394) (2025-02-27); never modified afterwards
- Lite gold CSV commits: [ef559e1](https://github.com/xlang-ai/Spider2/commit/ef559e1c56c8bb13d12ed3d97a5c5481c05690d7) (2024-12-12) "upload spider2 full examples and answer": added bq064.csv → [5fa8a51](https://github.com/xlang-ai/Spider2/commit/5fa8a5179c411c22ff8fd902c9e01c5bc2bf6c47) (2025-11-02) "update spider2lite eval": added bq064_a.csv; renamed bq064.csv → bq064_b.csv
- Lite eval line: cc=[], ignore_order=false at first release; [5fa8a51](https://github.com/xlang-ai/Spider2/commit/5fa8a5179c411c22ff8fd902c9e01c5bc2bf6c47) (2025-11-02): cc=[], ignore_order=false → cc=[2], ignore_order=true
- Snow (sf_bq064) gold CSV commits: [9615ebf](https://github.com/xlang-ai/Spider2/commit/9615ebfbe8bcafcd690321a560e98737f5105ff0) (2024-12-12) "release gold answers": added sf_bq064.csv → [575a7a4](https://github.com/xlang-ai/Spider2/commit/575a7a4fab3515fc81e806481cd2164d05a26292) (2025-10-29) "update 1029": added sf_bq064_a.csv; renamed sf_bq064.csv → sf_bq064_b.csv; no Snow gold SQL
- Snow eval line: cc=[], ignore_order=false at first release; [575a7a4](https://github.com/xlang-ai/Spider2/commit/575a7a4fab3515fc81e806481cd2164d05a26292) (2025-10-29): cc=[], ignore_order=false → cc=[2], ignore_order=true
- Pre-rewrite gold (Lite, at 5fa8a517^): `bq064.csv`: 17 data rows, header `zip_code,zip_population,average_income`
- Gold at main: 2 file(s) (_a, _b), byte-identical to the Snow twin's; no pre-rewrite file survives byte-for-byte
- Question-text edits (context): Lite 2025-01-10, 2025-01-28, 2025-02-10; Snow 2025-01-28, 2025-02-10, 2025-04-01, 2025-05-29, 2025-07-14

#### bq287 — our verdict: unclear
- Our audit flag (not an official source): Labels are right (no lane reports an employment rate), but the gold value cannot be checked: the 2017 ACS table it needs is outside the question's database, 'the ZIP code that has the fewest' locations is a 42-way tie (172 of 299 …
- Lite gold SQL: none in the repo (never published)
- Lite gold CSV commits: [ef559e1](https://github.com/xlang-ai/Spider2/commit/ef559e1c56c8bb13d12ed3d97a5c5481c05690d7) (2024-12-12) "upload spider2 full examples and answer": added bq287.csv → [c0ddf3d](https://github.com/xlang-ai/Spider2/commit/c0ddf3d8b19ca0414592c047c0a590a980ee3071) (2025-02-13) "gold answer small change for percentage": renamed bq287.csv → bq287_a.csv; added bq287_b.csv → [5fa8a51](https://github.com/xlang-ai/Spider2/commit/5fa8a5179c411c22ff8fd902c9e01c5bc2bf6c47) (2025-11-02) "update spider2lite eval": modified bq287_a.csv; modified bq287_b.csv
- Lite eval line: cc=[], ignore_order=false at first release; [5fa8a51](https://github.com/xlang-ai/Spider2/commit/5fa8a5179c411c22ff8fd902c9e01c5bc2bf6c47) (2025-11-02): cc=[], ignore_order=false → cc=[], ignore_order=true
- Snow (sf_bq287) gold CSV commits: [9615ebf](https://github.com/xlang-ai/Spider2/commit/9615ebfbe8bcafcd690321a560e98737f5105ff0) (2024-12-12) "release gold answers": added sf_bq287.csv → [c0ddf3d](https://github.com/xlang-ai/Spider2/commit/c0ddf3d8b19ca0414592c047c0a590a980ee3071) (2025-02-13) "gold answer small change for p": renamed sf_bq287.csv → sf_bq287_a.csv; added sf_bq287_b.csv → [575a7a4](https://github.com/xlang-ai/Spider2/commit/575a7a4fab3515fc81e806481cd2164d05a26292) (2025-10-29) "update 1029": modified sf_bq287_a.csv; modified sf_bq287_b.csv; no Snow gold SQL
- Snow eval line: cc=[], ignore_order=false at first release; [575a7a4](https://github.com/xlang-ai/Spider2/commit/575a7a4fab3515fc81e806481cd2164d05a26292) (2025-10-29): cc=[], ignore_order=false → cc=[], ignore_order=true
- Pre-rewrite gold (Lite, at 5fa8a517^): `bq287_a.csv`: `output | 0.6395`; `bq287_b.csv`: `output | 63.95`
- Gold at main: 2 file(s) (_a, _b), byte-identical to the Snow twin's; no pre-rewrite file survives byte-for-byte
- Question-text edits (context): Lite 2025-02-10, 2025-04-19; Snow 2025-02-10, 2025-04-01, 2025-04-19, 2025-07-14

#### ga009 — our verdict: unclear
- Our audit flag (not an official source): Neither file can be reproduced from the question's definition, and the pre-rewrite gold that followed it was replaced; but every gold version divides by all December users, while all lanes divide only by users with an engaged sess…
- Lite gold SQL: none in the repo (never published)
- Lite gold CSV commits: [ef559e1](https://github.com/xlang-ai/Spider2/commit/ef559e1c56c8bb13d12ed3d97a5c5481c05690d7) (2024-12-12) "upload spider2 full examples and answer": added ga009.csv → [5fa8a51](https://github.com/xlang-ai/Spider2/commit/5fa8a5179c411c22ff8fd902c9e01c5bc2bf6c47) (2025-11-02) "update spider2lite eval": deleted ga009.csv; added ga009_a.csv; added ga009_b.csv
- Lite eval line: cc=[], ignore_order=false at first release; [5fa8a51](https://github.com/xlang-ai/Spider2/commit/5fa8a5179c411c22ff8fd902c9e01c5bc2bf6c47) (2025-11-02): cc=[], ignore_order=false → cc=[], ignore_order=true
- Snow (sf_ga009) gold CSV commits: [9615ebf](https://github.com/xlang-ai/Spider2/commit/9615ebfbe8bcafcd690321a560e98737f5105ff0) (2024-12-12) "release gold answers": added sf_ga009.csv → [575a7a4](https://github.com/xlang-ai/Spider2/commit/575a7a4fab3515fc81e806481cd2164d05a26292) (2025-10-29) "update 1029": deleted sf_ga009.csv; added sf_ga009_a.csv; added sf_ga009_b.csv; no Snow gold SQL
- Snow eval line: cc=[], ignore_order=false at first release; [575a7a4](https://github.com/xlang-ai/Spider2/commit/575a7a4fab3515fc81e806481cd2164d05a26292) (2025-10-29): cc=[], ignore_order=false → cc=[], ignore_order=true
- Pre-rewrite gold (Lite, at 5fa8a517^): `ga009.csv`: `engaged_sessions_per_user | 0.69250826822604616`
- Gold at main: 2 file(s) (_a, _b), byte-identical to the Snow twin's; no pre-rewrite file survives byte-for-byte
- Question-text edits (context): Lite 2025-01-22, 2025-02-10; Snow 2025-01-22, 2025-02-10, 2025-04-01, 2025-07-14

#### bq045 — our verdict: (Nov 18 audit)
- Lite gold SQL: added [d72b6a2](https://github.com/xlang-ai/Spider2/commit/d72b6a2f29079cd3f6abb72dc89eff3216cb5394) (2025-02-27); never modified afterwards
- Lite gold CSV commits: [ef559e1](https://github.com/xlang-ai/Spider2/commit/ef559e1c56c8bb13d12ed3d97a5c5481c05690d7) (2024-12-12) "upload spider2 full examples and answer": added bq045.csv → [5fa8a51](https://github.com/xlang-ai/Spider2/commit/5fa8a5179c411c22ff8fd902c9e01c5bc2bf6c47) (2025-11-02) "update spider2lite eval": deleted bq045.csv; added bq045_a.csv; added bq045_b.csv; added bq045_c.csv; added bq045_d.csv
- Lite eval line: cc=[], ignore_order=true at first release; [5fa8a51](https://github.com/xlang-ai/Spider2/commit/5fa8a5179c411c22ff8fd902c9e01c5bc2bf6c47) (2025-11-02): cc=[], ignore_order=true → cc=[[1],[2],[0],[1]], ignore_order=true
- Snow (sf_bq045) gold CSV commits: [9615ebf](https://github.com/xlang-ai/Spider2/commit/9615ebfbe8bcafcd690321a560e98737f5105ff0) (2024-12-12) "release gold answers": added sf_bq045.csv → [575a7a4](https://github.com/xlang-ai/Spider2/commit/575a7a4fab3515fc81e806481cd2164d05a26292) (2025-10-29) "update 1029": deleted sf_bq045.csv; added sf_bq045_a.csv; added sf_bq045_b.csv; added sf_bq045_c.csv; added sf_bq045_d.csv; no Snow gold SQL
- Snow eval line: cc=[], ignore_order=true at first release; [575a7a4](https://github.com/xlang-ai/Spider2/commit/575a7a4fab3515fc81e806481cd2164d05a26292) (2025-10-29): cc=[], ignore_order=true → cc=[[1],[2],[0],[1]], ignore_order=true
- Pre-rewrite gold (Lite, at 5fa8a517^): `bq045.csv`: `name | STAMPASS PASS FLTWO | QUILLAYUTE AIRPORT`
- Gold at main: 4 file(s) (_a, _b, _c, _d), byte-identical to the Snow twin's; no pre-rewrite file survives byte-for-byte
- Question-text edits (context): Lite 2025-01-28, 2025-02-10; Snow 2025-01-28, 2025-02-10, 2025-04-01, 2025-07-14

#### bq397 — our verdict: (Nov 18 audit)
- Lite gold SQL: added [d72b6a2](https://github.com/xlang-ai/Spider2/commit/d72b6a2f29079cd3f6abb72dc89eff3216cb5394) (2025-02-27); never modified afterwards
- Lite gold CSV commits: first published in the Nov 2024 release ([c62529c](https://github.com/xlang-ai/Spider2/commit/c62529ceb020dbde672e09be5ce28bf0787fc2bd) (2024-11-08), moved into `gold/` by [f8be2c6](https://github.com/xlang-ai/Spider2/commit/f8be2c664d6ebefc3da0af4d5e495003ef9c377f) (2024-11-10)) → [5fa8a51](https://github.com/xlang-ai/Spider2/commit/5fa8a5179c411c22ff8fd902c9e01c5bc2bf6c47) (2025-11-02) "update spider2lite eval": deleted bq397.csv; added bq397_a.csv; added bq397_b.csv; added bq397_c.csv; added bq397_d.csv
- Lite eval line: cc=[], ignore_order=true at first release; [5fa8a51](https://github.com/xlang-ai/Spider2/commit/5fa8a5179c411c22ff8fd902c9e01c5bc2bf6c47) (2025-11-02): cc=[], ignore_order=true → cc=[2], ignore_order=true
- Snow (sf_bq397) gold CSV commits: [d09411d](https://github.com/xlang-ai/Spider2/commit/d09411d5f6e670a7e0270299bcf0a06138cb5751) (2024-11-09) "update examples 1108": added sf_bq397.csv → [575a7a4](https://github.com/xlang-ai/Spider2/commit/575a7a4fab3515fc81e806481cd2164d05a26292) (2025-10-29) "update 1029": deleted sf_bq397.csv; added sf_bq397_a.csv; added sf_bq397_b.csv; added sf_bq397_c.csv; added sf_bq397_d.csv; no Snow gold SQL
- Snow eval line: cc=[], ignore_order=true at first release; [575a7a4](https://github.com/xlang-ai/Spider2/commit/575a7a4fab3515fc81e806481cd2164d05a26292) (2025-10-29): cc=[], ignore_order=true → cc=[2], ignore_order=true
- Pre-rewrite gold (Lite, at 5fa8a517^): `bq397.csv`: 6 data rows, header `channelGrouping,Country,TotalTransaction`
- Gold at main: 4 file(s) (_a, _b, _c, _d), byte-identical to the Snow twin's; no pre-rewrite file survives byte-for-byte
- Question-text edits (context): Lite 2025-01-28, 2025-02-10; Snow 2025-01-28, 2025-02-10, 2025-04-01, 2025-07-14

#### bq151 — our verdict: (Nov 18 audit)
- Lite gold SQL: added [d72b6a2](https://github.com/xlang-ai/Spider2/commit/d72b6a2f29079cd3f6abb72dc89eff3216cb5394) (2025-02-27); never modified afterwards
- Lite gold CSV commits: [ef559e1](https://github.com/xlang-ai/Spider2/commit/ef559e1c56c8bb13d12ed3d97a5c5481c05690d7) (2024-12-12) "upload spider2 full examples and answer": added bq151.csv → [5fa8a51](https://github.com/xlang-ai/Spider2/commit/5fa8a5179c411c22ff8fd902c9e01c5bc2bf6c47) (2025-11-02) "update spider2lite eval": deleted bq151.csv; added bq151_a.csv; added bq151_b.csv; added bq151_c.csv
- Lite eval line: cc=[], ignore_order=false at first release; [5fa8a51](https://github.com/xlang-ai/Spider2/commit/5fa8a5179c411c22ff8fd902c9e01c5bc2bf6c47) (2025-11-02): cc=[], ignore_order=false → cc=[], ignore_order=true
- Snow (sf_bq151) gold CSV commits: [9615ebf](https://github.com/xlang-ai/Spider2/commit/9615ebfbe8bcafcd690321a560e98737f5105ff0) (2024-12-12) "release gold answers": added sf_bq151.csv → [575a7a4](https://github.com/xlang-ai/Spider2/commit/575a7a4fab3515fc81e806481cd2164d05a26292) (2025-10-29) "update 1029": deleted sf_bq151.csv; added sf_bq151_a.csv; added sf_bq151_b.csv; added sf_bq151_c.csv; no Snow gold SQL
- Snow eval line: cc=[], ignore_order=false at first release; [575a7a4](https://github.com/xlang-ai/Spider2/commit/575a7a4fab3515fc81e806481cd2164d05a26292) (2025-10-29): cc=[], ignore_order=false → cc=[], ignore_order=true
- Pre-rewrite gold (Lite, at 5fa8a517^): `bq151.csv`: `output | 46.52221206`
- Gold at main: 3 file(s) (_a, _b, _c), byte-identical to the Snow twin's; no pre-rewrite file survives byte-for-byte
- Question-text edits (context): Lite none after first release; Snow none after first release

#### bq308 — our verdict: (Nov 18 audit)
- Lite gold SQL: added [d72b6a2](https://github.com/xlang-ai/Spider2/commit/d72b6a2f29079cd3f6abb72dc89eff3216cb5394) (2025-02-27); never modified afterwards
- Lite gold CSV commits: first published in the Nov 2024 release ([c62529c](https://github.com/xlang-ai/Spider2/commit/c62529ceb020dbde672e09be5ce28bf0787fc2bd) (2024-11-08), moved into `gold/` by [f8be2c6](https://github.com/xlang-ai/Spider2/commit/f8be2c664d6ebefc3da0af4d5e495003ef9c377f) (2024-11-10)) → [d79b85e](https://github.com/xlang-ai/Spider2/commit/d79b85e97be4bf68f62ba1e87e77531bdb3719c6) (2025-05-22) "update lite eval bq022 bq034 bq055 bq169": renamed bq308.csv → bq308_a.csv; added bq308_b.csv → [5fa8a51](https://github.com/xlang-ai/Spider2/commit/5fa8a5179c411c22ff8fd902c9e01c5bc2bf6c47) (2025-11-02) "update spider2lite eval": modified bq308_a.csv; modified bq308_b.csv; added bq308_c.csv; added bq308_d.csv
- Lite eval line: cc=[1,2,3], ignore_order=true at first release; [5fa8a51](https://github.com/xlang-ai/Spider2/commit/5fa8a5179c411c22ff8fd902c9e01c5bc2bf6c47) (2025-11-02): cc=[1,2,3], ignore_order=true → cc=[[1,2,3],[2,3,4],[1,2,3],[2,3,4]], ignore_order=true
- Snow (sf_bq308) gold CSV commits: [d09411d](https://github.com/xlang-ai/Spider2/commit/d09411d5f6e670a7e0270299bcf0a06138cb5751) (2024-11-09) "update examples 1108": added sf_bq308.csv → [575a7a4](https://github.com/xlang-ai/Spider2/commit/575a7a4fab3515fc81e806481cd2164d05a26292) (2025-10-29) "update 1029": deleted sf_bq308.csv; added sf_bq308_a.csv; added sf_bq308_b.csv; added sf_bq308_c.csv; added sf_bq308_d.csv; no Snow gold SQL
- Snow eval line: cc=[1,2,3], ignore_order=true at first release; [575a7a4](https://github.com/xlang-ai/Spider2/commit/575a7a4fab3515fc81e806481cd2164d05a26292) (2025-10-29): cc=[1,2,3], ignore_order=true → cc=[[1,2,3],[2,3,4],[1,2,3],[2,3,4]], ignore_order=true
- Pre-rewrite gold (Lite, at 5fa8a517^): `bq308_a.csv`: 7 data rows, header `Day_of_Week,Num_Questions,Num_Answered_in_1H,Percent_Answered_in_1H`; `bq308_b.csv`: 7 data rows, header `Day_of_Week,Num_Questions,Num_Answered_in_1H,Percent_Answered_in_1H`. **Snow differed** (at 575a7a4f^): `sf_bq308.csv`: 7 data rows, header `Day_of_Week,Num_Questions,Num_Answered_in_1H,Percent_Answered_in_1H`
- Gold at main: 4 file(s) (_a, _b, _c, _d), byte-identical to the Snow twin's; no pre-rewrite file survives byte-for-byte
- Question-text edits (context): Lite none after first release; Snow none after first release

#### bq002 — our verdict: (Nov 18 audit)
- Lite gold SQL: added [d72b6a2](https://github.com/xlang-ai/Spider2/commit/d72b6a2f29079cd3f6abb72dc89eff3216cb5394) (2025-02-27); never modified afterwards
- Lite gold CSV commits: [ef559e1](https://github.com/xlang-ai/Spider2/commit/ef559e1c56c8bb13d12ed3d97a5c5481c05690d7) (2024-12-12) "upload spider2 full examples and answer": added bq002_a.csv; added bq002_b.csv → [5fa8a51](https://github.com/xlang-ai/Spider2/commit/5fa8a5179c411c22ff8fd902c9e01c5bc2bf6c47) (2025-11-02) "update spider2lite eval": modified bq002_a.csv; modified bq002_b.csv; added bq002_c.csv
- Lite eval line: cc=[], ignore_order=true at first release; [5fa8a51](https://github.com/xlang-ai/Spider2/commit/5fa8a5179c411c22ff8fd902c9e01c5bc2bf6c47) (2025-11-02): cc=[], ignore_order=true → cc=[[1,2,3],[1,2,3],[0]], ignore_order=true
- Snow (sf_bq002) gold CSV commits: [9615ebf](https://github.com/xlang-ai/Spider2/commit/9615ebfbe8bcafcd690321a560e98737f5105ff0) (2024-12-12) "release gold answers": added sf_bq002_a.csv; added sf_bq002_b.csv → [575a7a4](https://github.com/xlang-ai/Spider2/commit/575a7a4fab3515fc81e806481cd2164d05a26292) (2025-10-29) "update 1029": modified sf_bq002_a.csv; modified sf_bq002_b.csv; added sf_bq002_c.csv; no Snow gold SQL
- Snow eval line: cc=[], ignore_order=true at first release; [575a7a4](https://github.com/xlang-ai/Spider2/commit/575a7a4fab3515fc81e806481cd2164d05a26292) (2025-10-29): cc=[], ignore_order=true → cc=[[1,2,3],[1,2,3],[0]], ignore_order=true
- Pre-rewrite gold (Lite, at 5fa8a517^): `bq002_a.csv`: `max_revenue | 99301.439749999961 | 35854.639935 | 21148.42998`; `bq002_b.csv`: `monthly_max_revenue,weekly_max_revenue,daily_max_revenue | 99301.43974999999,35854.639935,21148.42998`
- Gold at main: 3 file(s) (_a, _b, _c), byte-identical to the Snow twin's; no pre-rewrite file survives byte-for-byte
- Question-text edits (context): Lite 2025-01-24, 2025-02-10; Snow 2025-01-24, 2025-02-10, 2025-04-01, 2025-07-14

#### bq035 — our verdict: (Nov 18 audit)
- Lite gold SQL: added [d9d2878](https://github.com/xlang-ai/Spider2/commit/d9d287824b95a6048d0d93a3c35590748dd0880b) (2024-11-13); never modified afterwards
- Lite gold CSV commits: first published in the Nov 2024 release ([c62529c](https://github.com/xlang-ai/Spider2/commit/c62529ceb020dbde672e09be5ce28bf0787fc2bd) (2024-11-08), moved into `gold/` by [f8be2c6](https://github.com/xlang-ai/Spider2/commit/f8be2c664d6ebefc3da0af4d5e495003ef9c377f) (2024-11-10)) → [5fa8a51](https://github.com/xlang-ai/Spider2/commit/5fa8a5179c411c22ff8fd902c9e01c5bc2bf6c47) (2025-11-02) "update spider2lite eval": deleted bq035.csv; added bq035_a.csv; added bq035_b.csv
- Lite eval line: cc=[0,2], ignore_order=true at first release; [5fa8a51](https://github.com/xlang-ai/Spider2/commit/5fa8a5179c411c22ff8fd902c9e01c5bc2bf6c47) (2025-11-02): cc=[0,2], ignore_order=true → cc=[[1],[1,2]], ignore_order=true
- Snow (sf_bq035) gold CSV commits: [d09411d](https://github.com/xlang-ai/Spider2/commit/d09411d5f6e670a7e0270299bcf0a06138cb5751) (2024-11-09) "update examples 1108": added sf_bq035.csv → [575a7a4](https://github.com/xlang-ai/Spider2/commit/575a7a4fab3515fc81e806481cd2164d05a26292) (2025-10-29) "update 1029": deleted sf_bq035.csv; added sf_bq035_a.csv; added sf_bq035_b.csv; no Snow gold SQL
- Snow eval line: cc=[0,2], ignore_order=true at first release; [575a7a4](https://github.com/xlang-ai/Spider2/commit/575a7a4fab3515fc81e806481cd2164d05a26292) (2025-10-29): cc=[0,2], ignore_order=true → cc=[[1],[1,2]], ignore_order=true
- Pre-rewrite gold (Lite, at 5fa8a517^): `bq035.csv`: 700 data rows, header `bike_number,avg_dist_m,total_dist_m`
- Gold at main: 2 file(s) (_a, _b), byte-identical to the Snow twin's; no pre-rewrite file survives byte-for-byte
- Question-text edits (context): Lite 2025-05-21; Snow 2025-05-21

#### bq051 — our verdict: (Nov 18 audit)
- Lite gold SQL: none in the repo (never published)
- Lite gold CSV commits: [ef559e1](https://github.com/xlang-ai/Spider2/commit/ef559e1c56c8bb13d12ed3d97a5c5481c05690d7) (2024-12-12) "upload spider2 full examples and answer": added bq051.csv → [5fa8a51](https://github.com/xlang-ai/Spider2/commit/5fa8a5179c411c22ff8fd902c9e01c5bc2bf6c47) (2025-11-02) "update spider2lite eval": modified bq051.csv
- Lite eval line: cc=[0], ignore_order=true at first release; [5fa8a51](https://github.com/xlang-ai/Spider2/commit/5fa8a5179c411c22ff8fd902c9e01c5bc2bf6c47) (2025-11-02): cc=[0], ignore_order=true → cc=[1], ignore_order=true
- Snow (sf_bq051) gold CSV commits: [9615ebf](https://github.com/xlang-ai/Spider2/commit/9615ebfbe8bcafcd690321a560e98737f5105ff0) (2024-12-12) "release gold answers": added sf_bq051.csv → [575a7a4](https://github.com/xlang-ai/Spider2/commit/575a7a4fab3515fc81e806481cd2164d05a26292) (2025-10-29) "update 1029": modified sf_bq051.csv; no Snow gold SQL
- Snow eval line: cc=[0], ignore_order=true at first release; [575a7a4](https://github.com/xlang-ai/Spider2/commit/575a7a4fab3515fc81e806481cd2164d05a26292) (2025-10-29): cc=[0], ignore_order=true → cc=[1], ignore_order=true
- Pre-rewrite gold (Lite, at 5fa8a517^): `bq051.csv`: `num_trips,rainy | 38669.0,false | 36181.0,true`
- Gold at main: 1 file(s) (base), byte-identical to the Snow twin's; no pre-rewrite file survives byte-for-byte
- Question-text edits (context): Lite 2025-01-28, 2025-02-10; Snow 2025-01-28, 2025-02-10, 2025-04-01, 2025-07-14

#### bq055 — our verdict: (Nov 18 audit)
- Lite gold SQL: none in the repo (never published)
- Lite gold CSV commits: [ef559e1](https://github.com/xlang-ai/Spider2/commit/ef559e1c56c8bb13d12ed3d97a5c5481c05690d7) (2024-12-12) "upload spider2 full examples and answer": added bq055.csv → [d79b85e](https://github.com/xlang-ai/Spider2/commit/d79b85e97be4bf68f62ba1e87e77531bdb3719c6) (2025-05-22) "update lite eval bq022 bq034 bq055 bq169": renamed bq055.csv → bq055_a.csv; added bq055_b.csv → [5fa8a51](https://github.com/xlang-ai/Spider2/commit/5fa8a5179c411c22ff8fd902c9e01c5bc2bf6c47) (2025-11-02) "update spider2lite eval": modified bq055_a.csv; modified bq055_b.csv; added bq055_c.csv; added bq055_d.csv; added bq055_e.csv; added bq055_f.csv
- Lite eval line: cc=[], ignore_order=false at first release; [84b0c22](https://github.com/xlang-ai/Spider2/commit/84b0c220c465c23910a2a5e20dd4d471c0478a87) (2025-05-21): cc=[], ignore_order=false → cc=[1], ignore_order=false; [5fa8a51](https://github.com/xlang-ai/Spider2/commit/5fa8a5179c411c22ff8fd902c9e01c5bc2bf6c47) (2025-11-02): cc=[1], ignore_order=false → cc=[[1,2,3],[1],[1,2,3],[1,2],[1,2],[1,2,3,4]], ignore_order=true
- Snow (sf_bq055) gold CSV commits: [9615ebf](https://github.com/xlang-ai/Spider2/commit/9615ebfbe8bcafcd690321a560e98737f5105ff0) (2024-12-12) "release gold answers": added sf_bq055.csv → [575a7a4](https://github.com/xlang-ai/Spider2/commit/575a7a4fab3515fc81e806481cd2164d05a26292) (2025-10-29) "update 1029": deleted sf_bq055.csv; added sf_bq055_a.csv; added sf_bq055_b.csv; added sf_bq055_c.csv; added sf_bq055_d.csv; added sf_bq055_e.csv; added sf_bq055_f.csv; no Snow gold SQL
- Snow eval line: cc=[], ignore_order=false at first release; [84b0c22](https://github.com/xlang-ai/Spider2/commit/84b0c220c465c23910a2a5e20dd4d471c0478a87) (2025-05-21): cc=[], ignore_order=false → cc=[1], ignore_order=false; [575a7a4](https://github.com/xlang-ai/Spider2/commit/575a7a4fab3515fc81e806481cd2164d05a26292) (2025-10-29): cc=[1], ignore_order=false → cc=[[1,2,3],[1],[1,2,3],[1,2],[1,2],[1,2,3,4]], ignore_order=true
- Pre-rewrite gold (Lite, at 5fa8a517^): `bq055_a.csv`: `race,diff | white,0.23249999999999998 | asian,0.20124999999999998 | black,0.01949999999999999`; `bq055_b.csv`: `race,diff | white,0.23249999999999998 | asian,0.20124999999999998 | black,0.01949999999999999 | hispanic_latinx,0.0012500000000000011 | native_american,`. **Snow differed** (at 575a7a4f^): `sf_bq055.csv`: `race,diff | white,0.23249999999999998 | asian,0.20124999999999998 | black,0.01949999999999999`
- Gold at main: 6 file(s) (_a, _b, _c, _d, _e, _f), byte-identical to the Snow twin's; no pre-rewrite file survives byte-for-byte
- Question-text edits (context): Lite 2025-02-10; Snow 2025-02-10, 2025-04-01, 2025-07-14

#### bq208 — our verdict: (Nov 18 audit)
- Lite gold SQL: none in the repo (never published)
- Lite gold CSV commits: first published in the Nov 2024 release ([c62529c](https://github.com/xlang-ai/Spider2/commit/c62529ceb020dbde672e09be5ce28bf0787fc2bd) (2024-11-08), moved into `gold/` by [f8be2c6](https://github.com/xlang-ai/Spider2/commit/f8be2c664d6ebefc3da0af4d5e495003ef9c377f) (2024-11-10)) → [5fa8a51](https://github.com/xlang-ai/Spider2/commit/5fa8a5179c411c22ff8fd902c9e01c5bc2bf6c47) (2025-11-02) "update spider2lite eval": deleted bq208.csv; added bq208_a.csv; added bq208_b.csv
- Lite eval line: cc=[], ignore_order=false at first release; [5fa8a51](https://github.com/xlang-ai/Spider2/commit/5fa8a5179c411c22ff8fd902c9e01c5bc2bf6c47) (2025-11-02): cc=[], ignore_order=false → cc=[[4],[3]], ignore_order=true
- Snow (sf_bq208) gold CSV commits: [d09411d](https://github.com/xlang-ai/Spider2/commit/d09411d5f6e670a7e0270299bcf0a06138cb5751) (2024-11-09) "update examples 1108": added sf_bq208.csv → [575a7a4](https://github.com/xlang-ai/Spider2/commit/575a7a4fab3515fc81e806481cd2164d05a26292) (2025-10-29) "update 1029": deleted sf_bq208.csv; added sf_bq208_a.csv; added sf_bq208_b.csv; no Snow gold SQL
- Snow eval line: cc=[], ignore_order=false at first release; [575a7a4](https://github.com/xlang-ai/Spider2/commit/575a7a4fab3515fc81e806481cd2164d05a26292) (2025-10-29): cc=[], ignore_order=false → cc=[[4],[3]], ignore_order=true
- Pre-rewrite gold (Lite, at 5fa8a517^): `bq208.csv`: `Data_Points | 3652 | 3649 | 1530`
- Gold at main: 2 file(s) (_a, _b), byte-identical to the Snow twin's; no pre-rewrite file survives byte-for-byte
- Question-text edits (context): Lite 2025-01-10, 2025-01-28; Snow 2025-01-10, 2025-01-28, 2025-04-01, 2025-05-29, 2025-07-14

#### ga010 — our verdict: (Nov 18 audit)
- Lite gold SQL: added [d9d2878](https://github.com/xlang-ai/Spider2/commit/d9d287824b95a6048d0d93a3c35590748dd0880b) (2024-11-13); never modified afterwards
- Lite gold CSV commits: first published in the Nov 2024 release ([c62529c](https://github.com/xlang-ai/Spider2/commit/c62529ceb020dbde672e09be5ce28bf0787fc2bd) (2024-11-08), moved into `gold/` by [f8be2c6](https://github.com/xlang-ai/Spider2/commit/f8be2c664d6ebefc3da0af4d5e495003ef9c377f) (2024-11-10)) → [5fa8a51](https://github.com/xlang-ai/Spider2/commit/5fa8a5179c411c22ff8fd902c9e01c5bc2bf6c47) (2025-11-02) "update spider2lite eval": deleted ga010.csv; added ga010_a.csv; added ga010_b.csv; added ga010_c.csv; added ga010_d.csv
- Lite eval line: cc=[], ignore_order=false at first release; [5fa8a51](https://github.com/xlang-ai/Spider2/commit/5fa8a5179c411c22ff8fd902c9e01c5bc2bf6c47) (2025-11-02): cc=[], ignore_order=false → cc=[], ignore_order=true
- Snow (sf_ga010) gold CSV commits: [d09411d](https://github.com/xlang-ai/Spider2/commit/d09411d5f6e670a7e0270299bcf0a06138cb5751) (2024-11-09) "update examples 1108": added sf_ga010.csv → [575a7a4](https://github.com/xlang-ai/Spider2/commit/575a7a4fab3515fc81e806481cd2164d05a26292) (2025-10-29) "update 1029": deleted sf_ga010.csv; added sf_ga010_a.csv; added sf_ga010_b.csv; added sf_ga010_c.csv; added sf_ga010_d.csv; no Snow gold SQL
- Snow eval line: cc=[], ignore_order=false at first release; [575a7a4](https://github.com/xlang-ai/Spider2/commit/575a7a4fab3515fc81e806481cd2164d05a26292) (2025-10-29): cc=[], ignore_order=false → cc=[], ignore_order=true
- Pre-rewrite gold (Lite, at 5fa8a517^): `ga010.csv`: `output | Referral`
- Gold at main: 4 file(s) (_a, _b, _c, _d), byte-identical to the Snow twin's; no pre-rewrite file survives byte-for-byte
- Question-text edits (context): Lite none after first release; Snow none after first release

#### bq424 — our verdict: (Nov 18 audit)
- Lite gold SQL: added [d72b6a2](https://github.com/xlang-ai/Spider2/commit/d72b6a2f29079cd3f6abb72dc89eff3216cb5394) (2025-02-27); never modified afterwards
- Lite gold CSV commits: first published in the Nov 2024 release ([c62529c](https://github.com/xlang-ai/Spider2/commit/c62529ceb020dbde672e09be5ce28bf0787fc2bd) (2024-11-08), moved into `gold/` by [f8be2c6](https://github.com/xlang-ai/Spider2/commit/f8be2c664d6ebefc3da0af4d5e495003ef9c377f) (2024-11-10)) → [5fa8a51](https://github.com/xlang-ai/Spider2/commit/5fa8a5179c411c22ff8fd902c9e01c5bc2bf6c47) (2025-11-02) "update spider2lite eval": deleted bq424.csv; added bq424_a.csv; added bq424_b.csv; added bq424_c.csv; added bq424_d.csv
- Lite eval line: cc=[0], ignore_order=false at first release; [5fa8a51](https://github.com/xlang-ai/Spider2/commit/5fa8a5179c411c22ff8fd902c9e01c5bc2bf6c47) (2025-11-02): cc=[0], ignore_order=false → cc=[[2],[3],[1],[1]], ignore_order=true
- Snow (sf_bq424) gold CSV commits: [d09411d](https://github.com/xlang-ai/Spider2/commit/d09411d5f6e670a7e0270299bcf0a06138cb5751) (2024-11-09) "update examples 1108": added sf_bq424.csv → [575a7a4](https://github.com/xlang-ai/Spider2/commit/575a7a4fab3515fc81e806481cd2164d05a26292) (2025-10-29) "update 1029": deleted sf_bq424.csv; added sf_bq424_a.csv; added sf_bq424_b.csv; added sf_bq424_c.csv; added sf_bq424_d.csv; no Snow gold SQL
- Snow eval line: cc=[0], ignore_order=false at first release; [575a7a4](https://github.com/xlang-ai/Spider2/commit/575a7a4fab3515fc81e806481cd2164d05a26292) (2025-10-29): cc=[0], ignore_order=false → cc=[[2],[3],[1],[1]], ignore_order=true
- Pre-rewrite gold (Lite, at 5fa8a517^): `bq424.csv`: 10 data rows, header `country_name,debt`
- Gold at main: 4 file(s) (_a, _b, _c, _d), byte-identical to the Snow twin's; no pre-rewrite file survives byte-for-byte
- Question-text edits (context): Lite none after first release; Snow none after first release

#### bq389 — our verdict: (Nov 18 audit)
- Lite gold SQL: added [d72b6a2](https://github.com/xlang-ai/Spider2/commit/d72b6a2f29079cd3f6abb72dc89eff3216cb5394) (2025-02-27); never modified afterwards
- Lite gold CSV commits: [ef559e1](https://github.com/xlang-ai/Spider2/commit/ef559e1c56c8bb13d12ed3d97a5c5481c05690d7) (2024-12-12) "upload spider2 full examples and answer": added bq389.csv → [5fa8a51](https://github.com/xlang-ai/Spider2/commit/5fa8a5179c411c22ff8fd902c9e01c5bc2bf6c47) (2025-11-02) "update spider2lite eval": deleted bq389.csv; added bq389_a.csv; added bq389_b.csv; added bq389_c.csv; added bq389_d.csv; added bq389_e.csv; added bq389_f.csv; added bq389_g.csv
- Lite eval line: cc=[1,2,3,4,5,6], ignore_order=true at first release
- Snow (sf_bq389) gold CSV commits: [9615ebf](https://github.com/xlang-ai/Spider2/commit/9615ebfbe8bcafcd690321a560e98737f5105ff0) (2024-12-12) "release gold answers": added sf_bq389.csv → [575a7a4](https://github.com/xlang-ai/Spider2/commit/575a7a4fab3515fc81e806481cd2164d05a26292) (2025-10-29) "update 1029": deleted sf_bq389.csv; added sf_bq389_a.csv; added sf_bq389_b.csv; added sf_bq389_c.csv; added sf_bq389_d.csv; added sf_bq389_e.csv; added sf_bq389_f.csv; added sf_bq389_g.csv; no Snow gold SQL
- Snow eval line: cc=[1,2,3,4,5,6], ignore_order=true at first release
- Pre-rewrite gold (Lite, at 5fa8a517^): `bq389.csv`: 12 data rows, header `month,pm10,pm25_frm,pm25_nonfrm,co,so2,lead`
- Gold at main: 7 file(s) (_a, _b, _c, _d, _e, _f, _g), byte-identical to the Snow twin's; no pre-rewrite file survives byte-for-byte
- Question-text edits (context): Lite none after first release; Snow none after first release

#### bq356 — our verdict: (Nov 18 audit)
- Lite gold SQL: none in the repo (never published)
- Lite gold CSV commits: [ef559e1](https://github.com/xlang-ai/Spider2/commit/ef559e1c56c8bb13d12ed3d97a5c5481c05690d7) (2024-12-12) "upload spider2 full examples and answer": added bq356.csv → [5fa8a51](https://github.com/xlang-ai/Spider2/commit/5fa8a5179c411c22ff8fd902c9e01c5bc2bf6c47) (2025-11-02) "update spider2lite eval": deleted bq356.csv; added bq356_a.csv; added bq356_b.csv
- Lite eval line: cc=[], ignore_order=false at first release; [5fa8a51](https://github.com/xlang-ai/Spider2/commit/5fa8a5179c411c22ff8fd902c9e01c5bc2bf6c47) (2025-11-02): cc=[], ignore_order=false → cc=[], ignore_order=true
- Snow (sf_bq356) gold CSV commits: [9615ebf](https://github.com/xlang-ai/Spider2/commit/9615ebfbe8bcafcd690321a560e98737f5105ff0) (2024-12-12) "release gold answers": added sf_bq356.csv → [575a7a4](https://github.com/xlang-ai/Spider2/commit/575a7a4fab3515fc81e806481cd2164d05a26292) (2025-10-29) "update 1029": deleted sf_bq356.csv; added sf_bq356_a.csv; added sf_bq356_b.csv; no Snow gold SQL
- Snow eval line: cc=[], ignore_order=false at first release; [575a7a4](https://github.com/xlang-ai/Spider2/commit/575a7a4fab3515fc81e806481cd2164d05a26292) (2025-10-29): cc=[], ignore_order=false → cc=[], ignore_order=true
- Pre-rewrite gold (Lite, at 5fa8a517^): `bq356.csv`: `output | 6573`
- Gold at main: 2 file(s) (_a, _b), byte-identical to the Snow twin's; no pre-rewrite file survives byte-for-byte
- Question-text edits (context): Lite 2025-02-10; Snow 2025-02-10, 2025-04-01, 2025-07-14


### Inferences
- **The Nov 2025 rewrite is the decisive event for all 73.** Every file our audit judged was created or rewritten in it. The official record gives no per-question reason, so official sources cannot tell whether a given new file is a correction, an added reading or a regression.
- **The 45 Lite gold SQL files are fossils of the pre-rewrite gold.** They were never updated when the files were replaced. For example, our audit found that bq009's gold SQL reproduces the pre-rewrite value 118,015.76, while both current files give 4,659.15. This repeats the Nov 18 finding for the 13.
- **In May 2025 the maintainers briefly accepted newer-data answers in Lite, and the rewrite reverted them.** The Lite-only `_b` of bq034 (457 stations) became a 100-row file; bq169's 142-row `_b` became 119 rows; bq293's `_b` was deleted. Inference: this sits well with our audit's drift findings for bq034 and bq169, where today's tables hold more stations or clones than the accepted files.
- **git is the only record for several changes.** The update log omits c0ddf3d, d79b85e, 1ba1fa0, b92f19e and both bulk commits.

### Gaps
- No commit message, README item, log entry or thread explains why any of the 73 golds changed in Oct/Nov 2025.
- Whether a frozen gold SQL reproduces any current variant needs execution on BigQuery, which was out of scope.
- Which data snapshot or engine produced each new variant is not recorded anywhere official. Upper-case headers in 71 of the 241 current files (41 of the 73 questions) suggest Snowflake output, but that is a guess from headers.

## Q3. Has upstream main changed any gold, config or evaluator file since 01a4c67c, as of 2026-11-19?

### Takeaway
No. `main` is still cafb867 (2026-08-12). The only commits after 01a4c67c are three README edits, and nothing under `spider2-lite/` or `spider2-snow/` differs from the local pin. No issue or PR has been opened since #234 (2026-11-05). No maintainer has commented anywhere in the tracker since 2025-11-13, and none of the open gold-correction PRs has been merged.

### Cited Findings
- **The three later commits.** On 2026-11-19 the upstream clone had three commits after 01a4c67c, all by Fangyu Lei on 2026-08-12 and all touching only README.md: 4e74f73 "Update README.md", deba6e3 "Highlight ongoing Spider 2.0-Snow access issues" and cafb867 "Remove HTML span tags from news section". — [compare 01a4c67c...main](https://github.com/xlang-ai/Spider2/compare/01a4c67c1e3f6ab9032716b050a927abbb245f65...main); [commit cafb867](https://github.com/xlang-ai/Spider2/commit/cafb867313aab4e674652054198f383cf4018943)
- **No data or evaluator changes.** `git diff --stat 01a4c67c origin/main -- spider2-lite spider2-snow` is empty, so every gold CSV, gold SQL, eval config, question file and evaluate.py is unchanged since the pin. The repo has a single branch (`main`) and no tags; `pushed_at` is 2026-08-12. — [repo API](https://api.github.com/repos/xlang-ai/Spider2)
- **The new README item** (2026-08-12): "We sincerely apologize for the ongoing disruption to Spider 2.0-Snow access. The Snowflake evaluation account is currently experiencing an unexpected suspension issue, and we are working urgently with the Snowflake team to resolve it as quickly as possible." — [README at main](https://github.com/xlang-ai/Spider2/blob/cafb867313aab4e674652054198f383cf4018943/README.md)
- **Issue tracker.** It has the same 233 items as on Nov 18. The newest issue is #234 (2026-11-05, Snowflake access) and the newest comment is on #234 (2026-11-18, "same problem").
  - The last maintainer comment anywhere is lfy79001 on #154 (2025-11-13): "Thank you for your suggestion. We will review it as soon as possible. In the meantime, you may use Spider2-snow first." — [#154 comment](https://github.com/xlang-ai/Spider2/issues/154#issuecomment-3525250942)
  - A user comment on #231 (2026-10-10) asks: "Is the benchmark no longer maintained? If so, which benchmark should I move to?" It has no maintainer answer. — [#231](https://github.com/xlang-ai/Spider2/issues/231)
- **Open, unmerged PRs** include #191 (Snow gold corrections, 2026-05-05), #220 (`--relax` comparator, 2026-09-17) and #137 (sf_bq236/sf_bq320, 2025-08-18). None has a maintainer comment. — [PR #191](https://github.com/xlang-ai/Spider2/pull/191); [PR #220](https://github.com/xlang-ai/Spider2/pull/220); [PR #137](https://github.com/xlang-ai/Spider2/pull/137)

### Inferences
- The local pin 01a4c67c is current for every gold, eval-config and evaluator file. Nothing in our audit needs updating for upstream changes.
- No maintainer has commented on gold or evaluation since Nov 2025. The only maintainer activity in 2026 concerns Snowflake access, so a quick official response to our flags should not be expected (inference).

### Gaps
- GitHub cannot show unpushed maintainer work or private leaderboard re-scoring.

## Q4. What do the README news, the data update log, the website and the paper say about annotation quality, verification, gold fixes or known errors? (Plus scorer rules, gold SQL versus gold files, evaluator bugs, counts of fixed examples, and reports in our problem categories)

### Takeaway
- **The paper.** It describes a six-step annotation by eight authors and a quality check with at least three reviewers per example: 45% of examples had errors at the first validation, 5% after the second, then "we correct all errors". It also describes a "red team" check of the evaluator. It concedes that some tables are "dynamic tables that are updated daily" and that unambiguity and naturalness are "mutually exclusive".
- **The reviews.** The four ICLR reviewers (all rated 8) did not question gold correctness. One suggested an audit by real data engineers; a public comment noted that verification steps are not well documented.
- **README, website and log.** The README and website say only that the evaluation suite was "fixed" on 2025-10-29 (the website dates it 2024-10-29) and that scores "may change slightly over time". The update log documents per-question changes only up to 2025-08-06. No official source gives a count of corrected examples.
- **Maintainer statements in threads.**
  - Multiple gold files exist "due to question ambiguity or data version issues".
  - Listing several accepted answers is preferred to an LLM judge.
  - The gold result, not the gold SQL, is the reference.
  - Only "sfxxx" (not "sf_xxx") databases are dynamic.
- **The scorer.** It works column by column, uses an absolute 0.01 tolerance, treats NULL as 0, ignores extra predicted columns, and accepts a prediction that matches any listed variant. Reports in all four of our problem categories exist for other questions, and most of them have no maintainer reply.

### Cited Findings

#### The paper (arXiv 2411.07763 v2, 2025-03-17; the same wording is in v1, 2024-11-12): annotation and verification
- "Eight authors majoring in computer science, all highly proficient in SQL, carry out the data annotation process." — [arXiv v2 §2.2](https://arxiv.org/html/2411.07763v2); [v1](https://arxiv.org/html/2411.07763v1)
- **SQL rewrite.** "annotators are required to rewrite each SQL and verify that they are bug-free"; "84.2% of the examples underwent surface-level rewriting, while 42% experienced semantic-level rewriting. Annotators must ensure that the rewritten SQL executes successfully, completes in an acceptable time, and returns non-empty results." — [arXiv v2 §2.2](https://arxiv.org/html/2411.07763v2)
- **Instructions.** "The instructions are designed to balance both naturalness and unambiguity"; annotators remove "ambiguity in the expected results" and ensure "that all SQL conditions are clearly mentioned". — [arXiv v2 §2.2](https://arxiv.org/html/2411.07763v2)
- **Evaluation scripts.** "annotators are required to obtain results from the databases programmatically and write evaluation scripts … the evaluation scripts are specifically focused on the essential components of the answers, ignoring non-essential columns … thus significantly reducing the occurrence of false negatives." — [arXiv v2 §2.2](https://arxiv.org/html/2411.07763v2)
- **Quality control.** "each instruction, the gold SQL query, and evaluation script are reviewed by at least three annotators … Consequently, 45% of the examples have errors identified by the first validators. After discussions and corrections, following the second round of iteration with the second validators, only 5% of the examples contain errors. Then we correct all errors and refine all annotations, and ultimately, all examples are deemed fully annotated."
  - Also: "we perform a "red team" assessment of our automatic evaluation by providing a set of false results to determine if they would be correctly classified as false, along with various correctly formatted results to verify their classification as true." — [arXiv v2 §2.2](https://arxiv.org/html/2411.07763v2)
- **Dynamic data.** "these databases are characterized by complex schema structures … and dynamic tables that are updated daily." — [arXiv v2 §2.3](https://arxiv.org/html/2411.07763v2)
- **Evaluation method (App. A).** "we employ an execution-based focused evaluation, which measures whether all columns in the gold value are present in the output of the predicted SQL query … Empirically, this evaluation method significantly reduces the false negative rate without increasing the number of false positives."
  - On `condition_cols` and `ignore_order`: "Maintaining naturalness and unambiguity is often a conflicting challenge … which is why we incorporate this mechanism into our evaluation scripts."
  - Table 11 says: "Multiple potential gold answers are supported."
  - The paper gives no numeric tolerance. — [arXiv v2 App. A](https://arxiv.org/html/2411.07763v2)
- **App. B.6.** "During the annotation process, we found that unambiguity and naturalness are two mutually exclusive concepts. Therefore, in Spider 2.0-Lite, we emphasize unambiguity". — [arXiv v2 App. B.6](https://arxiv.org/html/2411.07763v2)
- **The paper's error analysis** (§4.2) covers model errors, not gold errors. Maintainer in #96 (2025-06-04): "due to the update of the data version, the results of the error analysis are no longer applicable." — [#96 comment](https://github.com/xlang-ai/Spider2/issues/96#issuecomment-2938109643)

#### OpenReview (ICLR 2025, Oral)
- **The reviews.** Four official reviews, each rated 8: c1AS (2024-10-28), Bdrh (2024-11-04), XhZP (2024-11-05) and mvyZ (2024-11-11). None reports wrong gold answers or data drift.
  - c1AS: "Including real data engineers to audit the benchmark or participate in the benchmark generation process can make it more convincing."
  - XhZP: data complexity includes "any question/data ambiguity, etc." and "associating some tags to each task would help".
  - — [forum](https://openreview.net/forum?id=XmProj9cPs); [review c1AS](https://openreview.net/forum?id=XmProj9cPs&noteId=0ffYzEz68U); [review XhZP](https://openreview.net/forum?id=XmProj9cPs&noteId=0FsBybIUTr)
- **Authors' responses** (2024-11-21).
  - To c1AS: "In the first round of data collection, we identified 1,021 queries. Subsequently, we performed data filtering … ultimately retaining approximately 540 examples."
  - To XhZP: "we will also tag each example with its characteristics in a metadata JSON file".
  - They do not address auditing by outside engineers. — [response to c1AS](https://openreview.net/forum?id=XmProj9cPs&noteId=ZwJfwiRlSO); [response to XhZP](https://openreview.net/forum?id=XmProj9cPs&noteId=cd6dzhHKqL)
- **Meta-review** (Area Chair, 2024-12-22): "The benchmark creation is solid and clearly presented … All reviewers agree the acceptance of this paper." — [meta-review](https://openreview.net/forum?id=XmProj9cPs&noteId=AsmESsW8Ja)
- **Public comment** (not a reviewer, 2025-02-26): "Limited Human Evaluation Details: The study mentions manual annotation, but inter-annotator agreement, annotator expertise, and verification steps are not well-documented." No author reply was among the retrieved notes. — [public comment](https://openreview.net/forum?id=XmProj9cPs&noteId=tDz6yPI1Xo)

#### README and website
- **README, 2025-10-29:** "Major update! 1. We fixed the evaluation-suite issue, so scores are now more accurate and stable. We also refreshed the affected methods on the leaderboard." It gives no count of fixed examples and does not mention multiple gold files. — [README at main](https://github.com/xlang-ai/Spider2/blob/cafb867313aab4e674652054198f383cf4018943/README.md)
- **README, other items:**
  - 2025-07-13: Snow questions updated "to resolve ambiguities".
  - 2025-01-10: "Please refer to the data update log to track changes in the evaluation examples. The leaderboard results will also change dynamically accordingly."
  - 2024-12-24: "release all examples and gold answers for self-evaluation. However, only a small amount of gold SQL is available."
  - A commented-out 2025-01-07 note: "we do not recommend using the Spider 2.0 Gold SQL we released for SFT".
  - The Leaderboard Submission section still says "We only release the gold answer of about partial examples of Spider 2.0-Lite, Spider 2.0-Snow and Spider 2.0-DBT", which conflicts with the 2024-12-24 item.
  - — [README at main](https://github.com/xlang-ai/Spider2/blob/cafb867313aab4e674652054198f383cf4018943/README.md)
- **Website.**
  - It dates the same news item "2024-10-29: Major update! We fixed the evaluation-suite issue…", which conflicts with the README and the commits (2025-10-29).
  - It says: "Since we continually check the accuracy of the evaluation metrics (while the questions remain fixed), the scores may change slightly over time."
  - Methods marked "-*" use ground-truth tables and are not ranked.
  - — [spider2-sql.github.io](https://spider2-sql.github.io/)

#### Data update log
- **Purpose:** "This is a document for recording changes in Spider 2.0 data, including updates to natural language questions, gold SQL, gold answers, and evaluation scripts. All changes will be documented here to help users keep their projects up-to-date."
- **Lite and Snow:** "**Spider2-lite** and **Spider2-snow** are updated simultaneously. If **bq341** is updated, **sf_bq341** will be updated by default as well. The leaderboard results will also be updated when the data changes." — [data update log](https://docs.google.com/document/d/1a69mxO7m1nMndXp8H_-aggvYDbcbiS3rV9GPXEw-DeM/edit?usp=sharing)
- **Entries naming our 73:**
  - The big unexplained id lists of 2025-01-28 and 2025-02-10 (most of the Dec-2024 questions).
  - 2025-01-21: "question: ga005, ga030, …, ga014, ga009, …, ga022, …" and "answer edit: ga013, ga011, ga019, ga022".
  - 2025-01-23 (bq002, bq008).
  - 2025-02-25: "'Bq275': update question".
  - 2025-03-11: "bq019".
  - 2025-03-31: a question-fix list including bq293, bq363, bq169, ga005, bq393.
  - 2025-05-21: "update eval config: …, bq419, …".
  - 2025-07-12: "sf_bq112, add table, fix gold table" (the oracle gold-tables list; see Q2).
  - — [data update log](https://docs.google.com/document/d/1a69mxO7m1nMndXp8H_-aggvYDbcbiS3rV9GPXEw-DeM/edit?usp=sharing)
- **Never in the log:** bq034, bq374, bq103, bq161, bq227, bq362, ga004, bq090, bq102, bq130, bq165, bq234, bq330 (and, from the 13, bq151, bq308, ga010, bq424, bq389).
- **The last entry** is "2025-08-06: sf_bq294, fix eval". The 2025-02-13, 2025-05-22, 2025-08-05, 2025-10-29/30 and 2025-11-02 gold commits are not logged. — [data update log](https://docs.google.com/document/d/1a69mxO7m1nMndXp8H_-aggvYDbcbiS3rV9GPXEw-DeM/edit?usp=sharing)

#### Why some questions have several accepted files (maintainer statements)
- #98 (2025-06-13): "_a, _b — this is because there are multiple correct answers due to question ambiguity or data version issues." — [#98 comment](https://github.com/xlang-ai/Spider2/issues/98#issuecomment-2968801552)
- #127 (2025-08-03), answering a request for an LLM judge: "considering the instability of LLM-as-a-judge and its additional cost, for cases like the example you mentioned, we instead enumerate multiple possible answers. We have already adopted this strategy in several other examples." — [#127 comment](https://github.com/xlang-ai/Spider2/issues/127#issuecomment-3147038257)
- **Accepted alternatives in other threads:**
  - #97 (2025-06-12, sf_bq414): "found that your answer is correct. We have fixed the evaluation result." — [#97 comment](https://github.com/xlang-ai/Spider2/issues/97#issuecomment-2964740126)
  - #99 (2025-06-15, sf_bq030): "this might be due to some loss in the answer data, so we have added additional gold results for bq030." — [#99 comment](https://github.com/xlang-ai/Spider2/issues/99#issuecomment-2973541328)
- **#44 (2025-01-08)** describes how multi-file configs work: "we use "condition_cols": [0, 1, 2]. The evaluation scripts can then be extended accordingly. ( [0,1,2] -> [[0,1,2],[0,1,2]])". — [#44 comment](https://github.com/xlang-ai/Spider2/issues/44#issuecomment-2576859652)

#### The scorer's rules (spider2-lite/evaluation_suite/evaluate.py, identical at 01a4c67c and main)
- **Tolerance.** `tolerance = 1e-2` and `math.isclose(float(a), float(b), abs_tol=tol)`: an absolute 0.01 tolerance for numbers. Everything else is compared exactly (`elif a != b: return False`). — [L84–111](https://github.com/xlang-ai/Spider2/blob/cafb867313aab4e674652054198f383cf4018943/spider2-lite/evaluation_suite/evaluate.py#L84-L111)
- **NULLs.** `def normalize(value): if pd.isna(value): return 0`, so NULL and 0 are equal. — [L87–90](https://github.com/xlang-ai/Spider2/blob/cafb867313aab4e674652054198f383cf4018943/spider2-lite/evaluation_suite/evaluate.py#L87-L90)
- **condition_cols.** `gold_cols = gold.iloc[:, condition_cols]` keeps only the listed gold columns, or all of them when the list is empty. Each kept gold column must equal some predicted column: `if not any(vectors_match(gold_vector, pred_vector, …) for pred_vector in t_pred_list): score = 0`. So extra predicted columns are ignored and column names are never compared. — [L113–130](https://github.com/xlang-ai/Spider2/blob/cafb867313aab4e674652054198f383cf4018943/spider2-lite/evaluation_suite/evaluate.py#L113-L130)
- **ignore_order.** Both vectors are sorted with key `(x is None, str(x), isinstance(x, (int, float)))`, that is, by string form, before the element-wise comparison. Lengths must be equal. — [L96–101](https://github.com/xlang-ai/Spider2/blob/cafb867313aab4e674652054198f383cf4018943/spider2-lite/evaluation_suite/evaluate.py#L96-L101)
- **Multiple variants.**
  - `{iid}.csv` is used if it exists; otherwise the sorted `{iid}_[a-z].csv` files.
  - The instance scores 1 if any variant matches.
  - A flat `condition_cols` list is copied to every variant; a list of lists is indexed by variant position.
  - Any exception inside the multi-variant comparison sets the score to 0 ("Python Script Error").
  - — [L67–81](https://github.com/xlang-ai/Spider2/blob/cafb867313aab4e674652054198f383cf4018943/spider2-lite/evaluation_suite/evaluate.py#L67-L81); [L209–223](https://github.com/xlang-ai/Spider2/blob/cafb867313aab4e674652054198f383cf4018943/spider2-lite/evaluation_suite/evaluate.py#L209-L223); [L308–317](https://github.com/xlang-ai/Spider2/blob/cafb867313aab4e674652054198f383cf4018943/spider2-lite/evaluation_suite/evaluate.py#L308-L317)
- **Tolerance history.**
  - #25 (2024-11-26): "We have updated the `1e-3` in the evaluation scripts to `1e-2`. In the paper experiments, we used `1e-2`, but we forgot to update it in the public repo." — [#25 comment](https://github.com/xlang-ai/Spider2/issues/25#issuecomment-2500016922)
  - The Snow evaluator briefly used `1e-1`: it was set in 575a7a4f (2025-10-29) and reverted by 76b85e5d, "fix eval tolerance 1e-2" (2025-10-30). — [commit 76b85e5d](https://github.com/xlang-ai/Spider2/commit/76b85e5d225fdae2c8f335a8f2eac30ee17d617c)

#### Gold SQL versus gold files (maintainer statements)
- #94 (2025-05-21): "For sf_bq083, please use the gold result as the reference and ignore the gold SQL." and "For sf012, sf_bq093, sf_bq193, sf_bq260, and local003, we have updated the gold result." — [#94 comment](https://github.com/xlang-ai/Spider2/issues/94#issuecomment-2897676610)
- #88 (2025-05-21, bq011): "There was an error in our gold SQL, but we found that changing '20210105' to '20210106' does not affect the execution results, so we believe this does not impact the evaluation." — [#88 comment](https://github.com/xlang-ai/Spider2/issues/88#issuecomment-2897748197)
- #2 (2024-09-26): "there may be multiple gold SQL queries that can solve a task". #23 (2024-11-13): "we won't be releasing all of the gold SQL for now". — [#2 comment](https://github.com/xlang-ai/Spider2/issues/2#issuecomment-2376933603); [#23 comment](https://github.com/xlang-ai/Spider2/issues/23#issuecomment-2472445726)

#### Known evaluator bugs and announcements of fixes
- **Fixed or acknowledged:**
  - #25: tolerance changed from 1e-3 to 1e-2.
  - #44 (2025-01): a `condition_cols` index error, CSV-order mismatch and "%" compared as strings, all fixed.
  - #71 (2025-03-17): maintainer agrees an inner `break` "doesn't actually serve any purpose … and has no impact on the final result".
  - Merged PR #123 (2025-07-26) catches exceptions in vector matching, but only in `spider2-dbt/evaluation_suite/eval_utils.py`, not in Lite or Snow.
  - — [#44](https://github.com/xlang-ai/Spider2/issues/44); [#71 comment](https://github.com/xlang-ai/Spider2/issues/71#issuecomment-2729715738); [PR #123](https://github.com/xlang-ai/Spider2/pull/123)
- **Open, no maintainer reply:**
  - #151: `condition_cols` and variant counts are inconsistent.
  - #157 (2025-11-23): "NULL values incorrectly treated as 0", claiming "161 out of 1,544 files (10.43%) contain NULL values".
  - PR #191 §4b/4c: "Upstream short-circuits any predicted SQL returning zero rows as a failure, even when the gold is also empty", and a crash "with `IndexError`" when `condition_cols` has fewer entries than files.
  - PR #220: "`compare_pandas_table` already exists in four different versions across five files".
  - — [#151](https://github.com/xlang-ai/Spider2/issues/151); [#157](https://github.com/xlang-ai/Spider2/issues/157); [PR #191](https://github.com/xlang-ai/Spider2/pull/191); [PR #220](https://github.com/xlang-ai/Spider2/pull/220)
- **Counts.** No official count of fixed or corrected examples exists for any update. The only numbers are the paper's pre-release validation rates (45% and 5%). The 2025-10-29 README note gives none. — [README at main](https://github.com/xlang-ai/Spider2/blob/cafb867313aab4e674652054198f383cf4018943/README.md); [arXiv v2 §2.2](https://arxiv.org/html/2411.07763v2)

#### Reports in our problem categories (other questions)
- **Stale data in changing tables.**
  - #47 (2025-01-21): "Spider 2.0 includes a small number of dynamically changing databases … We have already updated the answers in the gold folder." A user later wrote (2025-10-17), "the date is no longer available at all". — [#47 comment](https://github.com/xlang-ai/Spider2/issues/47#issuecomment-2603521461)
  - #82 (2025-04-15): "cause the database of sf001 is dynamic, the answer has changed. Let's ignore this example for now. Most databases are not dynamic." — [#82](https://github.com/xlang-ai/Spider2/issues/82)
  - #94 (2025-05-21): "examples with IDs starting with "sf" use a dynamically updated database … Please focus more on examples starting with "sf_", as their database values are fixed and more stable." — [#94 comment](https://github.com/xlang-ai/Spider2/issues/94#issuecomment-2897676610)
  - #104 (2025-06-26): "for examples with IDs starting with "sf" (but not "sf_"), the database data for these examples is dynamic". — [#104](https://github.com/xlang-ai/Spider2/issues/104)
  - #125 (2025-08-03): "Maybe only "sfxxx" could be dynamic, while "sf_xxx" are all fixed. There are probably fewer than 10 dynamic ones, so no need to worry." A user asked for the list on 2026-03-18; there is no reply. — [#125](https://github.com/xlang-ai/Spider2/issues/125)
  - **Open, no reply:**
    - #141, sf_bq117 "past 15 years" is relative to 2024. — [#141](https://github.com/xlang-ai/Spider2/issues/141)
    - #135 and PR #137, sf_bq236 "past 10 years". — [#135](https://github.com/xlang-ai/Spider2/issues/135)
    - #136, sf_bq294's age depends on the current year. — [#136](https://github.com/xlang-ai/Spider2/issues/136)
    - #203 (2026-07-22), sf012's gold SQL now gives a different result. — [#203](https://github.com/xlang-ai/Spider2/issues/203)
    - #186 (2026-04-07): "Is the gold_result strictly deterministic, or could there be variations due to factors such as data updates…?" — [#186](https://github.com/xlang-ai/Spider2/issues/186)
    - PR #191 §1b lists 20 drifted Snow instances. — [PR #191](https://github.com/xlang-ai/Spider2/pull/191)
  - No thread addresses drift in the live BigQuery public tables that Lite queries.
- **Snowflake-versus-BigQuery differences.**
  - #106 (2025-07-07, open, no maintainer reply): "the questions in the lite version seem much more descriptive, and Snowflake version is more ambiguous. But answers are same for both." Follow-up: "Noticing many questions can be solved using lite that cannot be solved with snowflake." — [#106](https://github.com/xlang-ai/Spider2/issues/106)
  - PR #191 §3: "Snowflake legitimately produces different output from the upstream gold because of engine differences". Its examples: "BigQuery `corr_pvalue` UDF has no Snowflake equivalent", "`UNNEST` vs `LATERAL FLATTEN` of article-vector arrays drops different rows". — [PR #191](https://github.com/xlang-ai/Spider2/pull/191)
  - #115 (2025-07-16): "multiple BigQuery datasets are treated as a single database … For Snowflake, we manually store its physical form in the same database." — [#115 comment](https://github.com/xlang-ai/Spider2/issues/115#issuecomment-3076995557)
  - PR #220: "Snow and Lite ship the same 1,542 gold results under different ids". — [PR #220](https://github.com/xlang-ai/Spider2/pull/220)
- **Unrequested or mandatory columns, and format.**
  - #63 (2025-02-25, bq383): "We have updated the eval scripts to ignore this column." — [#63 comment](https://github.com/xlang-ai/Spider2/issues/63#issuecomment-2681220480)
  - #127 (sf_bq279, same values in long rather than wide format) was handled by enumerating answers. — [#127](https://github.com/xlang-ai/Spider2/issues/127)
  - #35 (2024-12): `ignore_order`/`condition_cols` corrected for bq066, sf_bq350 and sf_bq085. — [#35](https://github.com/xlang-ai/Spider2/issues/35)
  - PR #220: "Currency symbols, thousands separators, percent signs and unit scales are deliberately *not* folded — how a figure is written is part of the answer". — [PR #220](https://github.com/xlang-ai/Spider2/pull/220)
- **Contradictory accepted files.**
  - #149 (2025-10-22, open, no reply), about bq018_a/_b: "What does this mean? Which one is the correct answer?" — [#149](https://github.com/xlang-ai/Spider2/issues/149)
  - PR #220 (2026-09-17): "502 of the 981 pairs match in row and column count and still differ in the values, and 183 more report different measures. Those are different answers". — [PR #220](https://github.com/xlang-ai/Spider2/pull/220)
  - #186 (same-shape results differing by a few units; open). — [#186](https://github.com/xlang-ai/Spider2/issues/186)

### Inferences
- **The paper's quality-control claims cover the 2024 annotations only.** The Nov 2025 files, which our audit judged, were added after publication with no documented verification. Nothing official describes how the 440 multi-variant sets were produced or checked (440 is the Nov 18 note's count from git).
- **The App. A claim of no added false positives predates the expansion to many variants.** With up to 8 accepted files per question, as for bq461 and bq130, and NULL treated as 0, the chance of accidentally matching some variant is higher than when the claim was made (inference; not measured).
- **"Fixed data" means the Snowflake copies.** The maintainers' "sf_xxx are all fixed" refers to Snowflake copies. Lite queries live BigQuery public tables, which the paper itself calls "dynamic tables that are updated daily". So the drift our audit found in Lite (bq022, bq362, bq363, bq034, bq169, bq064) concerns a source no maintainer statement covers.
- **The website's claim is wrong.** "while the questions remain fixed" contradicts the git history: the question lines of 53 of the 73 changed after first release, and 43 of the 60 changed in the 2025-01-28 and 2025-02-10 rewrites.
- **Our categories already have public precedent.** All four were raised publicly for other questions, mostly after mid-2025, and mostly without a maintainer reply. A report on our 73 would add evidence rather than open a new topic (inference).

### Gaps
- **OpenReview.** The decision note was not retrieved: the forum page and per-forum API endpoints demand a browser challenge, and the public search returned 12 notes. "ICLR 2025 Oral" comes from the submission metadata. Other replies may exist.
- **Paper numbers in formulas.** Numbers inside math (e.g. column and token thresholds in §2.2) were lost in the HTML-to-text step. They are not needed for the points above.
- **Leaderboard.** It does not record which gold version each entry was scored against.
- **Counts.** No official count of corrected examples exists for the Oct/Nov 2025 update. The counts in Q2 are my own, from git.
