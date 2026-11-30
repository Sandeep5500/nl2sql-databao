# Spider 2.0 gold-answer problems reported outside the Spider2 repository and outside papers: company posts, community platforms, Hugging Face, and other open-source repositories

Research run 2026-11-19 to 2026-11-20. Scope: the whole web except the xlang-ai/Spider2 repository and academic papers (papers get one line at most). The earlier notes in `Spider2 Lite BigQuery gold errors/` already covered three of these sources: the Kang Substack post, the Emergence AI blog with its Spider2-E repo, and FengMaXu/data_agent PR #175. I re-opened the first two so that I could quote them here.

How the search was done, so that "nothing found" carries weight:
- **Web search:** about 45 queries in English and Chinese. They paired company names with "Spider 2.0", combined the benchmark name with words like gold, wrong, ambiguous, drift and evaluation, and named platforms (Reddit, X, LinkedIn, Medium, Substack, YouTube, Kaggle, DEV, Zhihu).
- **Hacker News:** Algolia API over stories and comments, 15 phrasings.
- **Reddit:** the public JSON API refused automated access (HTTP 403), so only web search was possible.
- **Hugging Face:**
  - API listing of datasets matching "spider2": 39 in total, 11 of them Spider2-related.
  - The discussion tabs of all 11.
  - The paper pages of Spider 2.0, the UIUC audit and Spider 2.0-AIFunc.
- **GitHub** (read-only, excluding xlang-ai/Spider2):
  - Issue and PR search for all 146 id forms (the 73 Lite ids and their 73 `sf_` twins). This gave 138 hits, all screened by hand.
  - 21 phrase searches, for example "spider2 gold wrong", "spider2 condition_cols" and "Spider2-E". I downloaded the 223 relevant threads with their comments and grepped them.
  - Code search for all 146 id forms. I filtered the hits to 128 Spider2-related repositories and read every file that names one of our ids and is not a plain dataset copy.
  - Coverage limits: 70 of the 73 `sf_` forms returned 100 or fewer code hits, so their results are complete. Every Lite form returned 661 to 38,272 hits, mostly mirrors or unrelated tokens such as "ga005", and only the top 100 per query were read.
- **Pages that refused automated access:** Oracle's blog and JetBrains' blog (I read Wayback Machine copies instead), plus Snowflake's engineering blog, the CACM blog and Towards Data Science (not read).
- Nothing was posted anywhere, and no cloud database was queried.

## 1. Have leaderboard submitters (companies and labs) written about wrong or ambiguous gold answers, excluded instances, or evaluation problems in Spider 2.0-Lite or Snow?

### Takeaway
No company or lab on the leaderboard has published a claim that specific Spider 2.0-Lite or Snow gold answers are wrong. Their posts treat ambiguity as a problem for the agent to solve:
- Oracle: April 2026.
- Hao AI Lab with Snowflake: April 2025.
- JetBrains: February 2026, about Spider 2.0-DBT.

The clearest lab-side evidence is in code, not posts:
- Snowflake-Labs/ReFoRCE briefly carried two unexplained skip lists in May–July 2025. One of them included bq374.
- NVIDIA's NeMo Gym measured in November 2026 that 8 of the 24 public local gold SQL queries do not reproduce their own gold CSVs.

The only company post that blames the benchmark itself is Emergence AI's, from May 2026. It covers Snow, and Emergence is not on the leaderboard snapshot I read.

### Cited Findings
**Leaderboard context**
- **Leaderboard snapshot** read 2026-11-19. The page gives no date for any entry.
  - Lite: Tencent's "Tianqiong Data Agent + GLM 5.2" leads at 76.23, followed by Oracle "SOMA-SQL" 72.02, JetBrains "Databao Agent" 69.65 and Hao AI Lab x Snowflake "ReFoRCE + o3" 55.21.
  - Snow: Genloop "Sentinel Agent v2 Pro" leads at 96.70, followed by usenative.ai "Native mini" 96.53, DAQUV "QUVI-3 + Gemini-3-pro-preview" 94.15 and Tencent Cloud "TCDataAgent-SQL" 93.97.

  — [Spider 2.0 leaderboard](https://spider2-sql.github.io/)
- **Leaderboard notes on evaluation.** The site's only notes are these:
  - "We fixed the evaluation-suite issue, so scores are now more accurate and stable" (dated 2024-10-29 on the page).
  - "Since we continually check the accuracy of the evaluation metrics".

  There are no notes about individual instances. — [Spider 2.0 leaderboard](https://spider2-sql.github.io/)

**Oracle (SOMA-SQL)**
- **"OCI Generative AI Tops Spider 2.0 Lite, Strengthening its NL2SQL leadership for Enterprise Data"**, April 23, 2026. Authors: Marianne Liu, Sai Ashish Somayajula, Chuan Lei, Jason Creighton, Ankan Bansal, Tao Sheng, Syed Fahad Allam Shah, Sujith Ravi and Dan Roth.
  - The post frames ambiguity as a property of enterprise data that the agent has to resolve: "Beyond scale and complexity, ambiguity is a central issue in enterprise data."
  - "These ambiguities often lead to SQL that is syntactically correct but semantically incorrect, a failure mode that is not addressed by standard generation or planning approaches."
  - It lists "Frequent ambiguity in user intent" (aggregation rules, filtering scope, metric definitions) as a trait of Spider 2.0-Lite.
  - The method relies on "Ambiguity-Driven Probing (Execution-Grounded Resolution)".
  - The post makes no claim that any gold answer is wrong and names no instances.
  - The live page returns 403. — [Wayback copy, ai-and-datascience blog](https://web.archive.org/web/20260519132328/https://blogs.oracle.com/ai-and-datascience/oci-gen-ai-tops-spider-2-lite); [Wayback copy, cloud-infrastructure blog](https://web.archive.org/web/20261027163724id_/https://blogs.oracle.com/cloud-infrastructure/oci-gen-ai-tops-spider-2-lite)

**Hao AI Lab x Snowflake (ReFoRCE)**
- **Blog post "ReFoRCE: A Text-to-SQL Agent with Self-Refinement, Format Restriction, and Column Exploration"**, April 10, 2025. Authors: Minghang Deng, Ashwin Ramachandran, Canwen Xu, Lanxiang Hu, Zhewei Yao, Anupam Datta and Hao Zhang.
  - Quote: "performance on Spider 2.0 remains capped at ~25%, underscoring the need for systems that can handle ambiguous queries".
  - Quote: "Spider 2.0 incorporates multiple SQL dialects, nested columns, external knowledge, and ambiguous queries".
  - It has no discussion of gold errors and names no instance ids. — [Hao AI Lab blog](https://haoailab.com/blogs/reforce)
- **ReFoRCE's own code** did carry unexplained exclusion lists. See section 5.

**JetBrains (Databao Agent, #7 on Lite)**
- **Post "#1 on Spider 2.0–DBT Benchmark – How Databao Agent Did It"**, URL dated 2026/02. It is about the DBT split, not Lite.
  - Quote: "The second was natural ambiguity. Human language is fuzzy by nature. Even with good instructions, there can be multiple reasonable ways to solve a task, but only one of them matches the benchmark's expected answer. You can't fully eliminate this kind of uncertainty."
  - Also: "In the version we ran, the benchmark had 68 tasks."
  - The live blog returns 403 to automated fetches. — [Wayback copy](https://web.archive.org/web/20261027153207/https://blog.jetbrains.com/databao/2026/02/how-databao-agent-ranked-1-spider-2-0-dbt/)
- **No Lite write-up.** Searches found no JetBrains post about the 69.65 Lite entry. — [search results only; the DBT post above is the only JetBrains benchmark post found]

**Tencent (Lite #1, Snow #4, ProSPy)**
- **AlphaSignal newsroom, June 4, 2026**, on Tencent's ProSPy: "It achieves 60.15% and 60.51% execution accuracy on Spider 2.0-Lite and Spider 2.0-Snow with Claude Opus 4.5". The only quality complaint is about the databases themselves: "metadata is often wrong or missing". Nothing about gold answers. — [AlphaSignal](https://alphasignal.ai/news/tencent-s-prospy-solves-real-enterprise-databases-where-every-other-ai-agent)
- **Chinese-language coverage** that I opened says nothing about Spider 2.0 gold or annotation problems:
  - QQ News, 2026-07-10, on AgenticDataBench.
  - TMTPost on Tencent WorkBuddy.
  - NetEase, 2025-06-28, a Tencent Cloud executive interview.

  — [QQ News](https://news.qq.com/rain/a/20260710A09JAX00); [TMTPost](https://www.tmtpost.com/8083780.html); [NetEase](https://www.163.com/dy/article/K3400P9305118O92.html)

**Alibaba (PAI-DataSurfer)**
- **Repost on besthub.dev, August 28, 2025**, attributed to "Alibaba Cloud Big Data AI Platform": "Achieved 59.78% execution accuracy on the Spider 2.0‑Snow benchmark, ranking first as of August 2025." No discussion of gold, labels or drift. — [besthub.dev](https://besthub.dev/articles/how-db-surfer-s-agentic-nl2sql-beats-the-spider-2-0-benchmark-7fdf8709d49e)

**RelationalAI with AT&T ("Ask Data with Relational Knowledge Graph", Snow 86.28)**
- **RelationalAI post**, which carries the dates May 30 and June 3, 2025: "In collaboration with AT&T, we recently demonstrated state-of-the-art text-to-SQL performance on the Spider 2.0…" No discussion of gold. — [RelationalAI](https://www.relational.ai/post/unlock-enterprise-ai-with-relational-intelligence-for-the-snowflake-cloud)

**Google**
- **GoogleCloudPlatform/BigQuery-Agent-Analytics-SDK issue #435**, opened 2026-08-18 by a Google account. It is an RFC for "AgentForensics", which would auto-categorise failures in traces from "KramaBench, LakeQA, Spider 2.0".
  - A reviewer remarks that "Spider 2.0 plausibly has a dominant wrong-SQL mode".
  - The thread's "tasks with a wrong or ambiguous final gold excluded" comes from a WashU team's KramaBench study (comment of 2026-11-19), not from Spider 2.0.
  - Nothing in the thread claims a Spider 2.0 gold error. — [issue #435](https://github.com/GoogleCloudPlatform/BigQuery-Agent-Analytics-SDK/issues/435)
- **Gemini-SQL2.** The only Hacker News story about it is titled "Google Gemini-SQL2 tops text-to-SQL benchmarks" (2026-06-13). Search snippets describe it as a BIRD result. I did not open the article. — [HN Algolia search results](https://hn.algolia.com/api/v1/search?query=text-to-sql%20benchmark&tags=story)

**NVIDIA (NeMo Gym; a lab harness, not a leaderboard entry)**
- **PR #864**, merged 2026-03-11: "Scorer correctness is validated by the oracle test: all 24 tasks with public gold SQL return reward=1.0". That test ran in `gold_sql` mode, where the gold SQL is executed. — [NeMo Gym PR #864](https://github.com/NVIDIA-NeMo/Gym/pull/864)
- **PR #6392**, merged 2026-11-19. Its table shows the gold SQL scoring 1.000 in `gold_sql` mode but 0.667 in `gold_result` mode, which compares against the precomputed gold CSVs. Quote: "The 8 of 24 gold SQLs that do not match their pre-computed CSV in `gold_result` mode are the same with both." Here "both" means the old and new implementations. — [NeMo Gym PR #6392](https://github.com/NVIDIA-NeMo/Gym/pull/6392)
- **PR #5449**, opened 2026-11-02 and still open: "This adds the 205 BigQuery tasks." Also: "On BigQuery, the predicted SQL runs as a live query and is compared with the precomputed `gold_result`." And: "Every rollout completed. None were masked or failed." The PR does not exclude any instance and does not discuss drift. — [NeMo Gym PR #5449](https://github.com/NVIDIA-NeMo/Gym/pull/5449)

**Kaelio (ktx, Lite #3 at 73.67)**
- **PR #312**, 2026-06-24: "Implements a batch of ktx capability improvements developed against the Spider 2.0-Lite benchmark and tracked in the new `spider2-specs/` handoff backlog". — [ktx PR #312](https://github.com/Kaelio/ktx/pull/312)
- **A leak guard in the tests.** A ktx test requires that generated dialect notes contain no benchmark words: `expect(notes).not.toMatch(/\bspider\b|\bbenchmark\b|\bgold\b|\bgrader\b/i)`. — [ktx test file](https://github.com/Kaelio/ktx/blob/main/packages/cli/test/context/mcp/dialect-notes.test.ts)
- **Hacker News, 2026-05-28:** "we're currently working on Spider 2 submission, hope to have first results soon." No gold claims anywhere. — [HN Algolia search results](https://hn.algolia.com/api/v1/search?query=spider2&tags=comment)

**Emergence AI** (company; Snow run; not on the leaderboard snapshot)
- **Post "Spider2 Under the Microscope: Data Drift, Engine Gaps, and the Case for Spider2-E"** by Pralhad Deshpande, Ayan Bhowmick, Jeremy Hartman and Paul Haley. The page shows "May 15" with no year; the companion repo's README commits run from 2026-04-28 to 2026-05-05.
  - Quote: "Of the 32 mismatches we investigated, 28 were caused by issues in the benchmark itself rather than query reasoning failures."
  - Breakdown: 20 data drift, 5 engine differences, 3 databases unavailable, and 4 query-logic errors (the system's fault).
  - The post names all 32 instance ids. Seven of ours are among them; see section 6. — [Emergence blog](https://www.emergence.ai/blog/spider2-under-the-microscope-data-drift-engine-gaps-and-the-case-for-spider2-e)

**No relevant posts found** for these submitters. I searched each company name with "Spider 2.0", and checked open repos where they exist:
- Genloop, usenative.ai, DAQUV, C3 AI, Chicory AI, DecisionX, Nodal Data, nGenux and Samsung SDS.
- Paytm: its public `paytm/prism` repo contains no Spider2 files.
- ByteDance (ByteBrain, Sophon), Ant Group (Deepinsight, LingXi, QiSi-SQL), Meituan and Kuaishou.
- Databricks and AWS.

— [search results; Paytm repo tree checked via GitHub API](https://github.com/paytm/prism)

### Inferences
- **Ambiguity is framed as the agent's job.** Companies describe the same phenomenon our audit calls "two readings":
  - Oracle resolves it with "ambiguity-driven probing".
  - ReFoRCE uses consensus and column exploration.
  - JetBrains says only one of several reasonable solutions "matches the benchmark's expected answer".

  None of them measure how often the benchmark picked the weaker reading. (Inference.)
- **High Snow scores need an explanation.** Snow scores above 90% (Genloop 96.70) are hard to square with a 62.8% audited error rate, unless the multi-variant gold introduced after October 2025 accepts many readings or these entries used settings the page does not describe. Note that the audited rate covers only the 121 Snow instances with public gold SQL and predates the rewrite. No entrant has explained this publicly. (Inference.)
- **The best measured evidence comes from harness builders.** The firmest numbers come from people building evaluation harnesses (NVIDIA, sieval in section 3), not from leaderboard competitors. Competitors have little incentive to publish that the answer key is wrong. (Inference.)

### Gaps
- **Snowflake engineering blog.** Posts such as Arctic-Text2SQL-R2 and the Snowflake Intelligence text-to-SQL post returned 403 and were not read. I cannot say whether they discuss Spider 2.0 labels.
- **No Lite write-ups found** from several top Lite entrants: Tencent Tianqiong (#1), DecisionX, Kaelio, DivSkill-SQL (Snowflake x UCSD), Databao or Nodal Data.
- **Not read:** Oracle's SOMA-SQL preprint (arXiv 2606.11424) and Bloomberg's PExA preprint (arXiv 2604.22934). Both are papers and out of scope.

## 2. Are there Hacker News, Reddit, X/Twitter, LinkedIn, Medium, Substack, YouTube, Kaggle or Hugging Face discussions that mention specific instance ids or give corrected answers?

### Takeaway
No. Searches found no community thread on any platform that names a Spider 2.0 instance id or gives a corrected answer.
- **Hacker News:** only passing mentions of the leaderboard.
- **Hugging Face:** the discussion tabs hold bot PRs and a 2024 question about the release date.
- **Substack, DEV and a personal blog:** they restate the UIUC error rate without ids.
- **Reddit, X, LinkedIn, YouTube, Kaggle, Medium and Zhihu:** nothing found.

### Cited Findings
**Hacker News** (Algolia API, stories and comments)
- **2025-10-28 comment** on "Text-to-SQL is dead, long live text-to-SQL" (comment id 45736681): "The current benchmark for real world text to sql is https://spider2-sql.github.io/ and the SOTA is at 64% Anyone selling you 99% accuracy can prove it there first." — [HN Algolia search results](https://hn.algolia.com/api/v1/search?query=spider2&tags=comment); [HN item](https://news.ycombinator.com/item?id=45736681)
- **Other mentions:** 2026-05-28, the Ktx comment quoted in section 1; 2026-04-07 (id 47678256): "There's Spider 2.0 but it's for text-to-SQL." Neither discusses labels. — [HN Algolia search results](https://hn.algolia.com/api/v1/search?query=spider%202.0&tags=comment)
- **No HN discussion of the UIUC audit.** Queries for "pervasive annotation errors", "text-to-sql benchmarks are broken" and "annotation errors text-to-sql" returned no matching story or comment. — [HN Algolia search results](https://hn.algolia.com/api/v1/search?query=pervasive%20annotation%20errors&tags=story)
- **Related HN stories don't concern Spider 2.0 gold:** BEAVER (2026-05-16 and 2026-06-15), Motley's BIRD-Interact post (2026-07-07), Gemini-SQL2 (2026-06-13) and a CACM blog (2026-07-22). — [HN Algolia search results](https://hn.algolia.com/api/v1/search?query=text-to-sql%20benchmark&tags=story)

**Reddit, X/Twitter, LinkedIn, YouTube, Kaggle and Medium**
- **Reddit:** the JSON search API refused access (HTTP 403), and web searches with Reddit phrasing returned no Reddit threads.
- **X, LinkedIn, YouTube, Kaggle and Medium:** web searches returned only papers and official pages. — [search results only]

**Substack**
- **Daniel Kang, "Pervasive Annotation Errors Break Text-to-SQL Benchmarks and Leaderboards"**, July 27, 2026.
  - Quote: "Spider 2.0-Snow (August 20, 2025 date cutoff) has an annotation error rate of 62.8%".
  - Method: "(1) an AI agent producing per-annotation diagnostic reports; (2) human SQL experts adjudicating all cases flagged by the agent and assigning final correctness labels".
  - It names no instance ids and reports no response from the Spider 2.0 team. — [Substack](https://ddkang.substack.com/p/pervasive-annotation-errors-break)

**DEV Community and personal blogs**
- **Muhammed Rasin O M, "Half the answer keys in text-to-SQL benchmarks are wrong. So I generated the database from the answer key."** Dated "Jul 10" with no year. The same author opened an issue on the UIUC repo on 2026-07-10, so the year is 2026.
  - Quote: "52.8% of BIRD Mini-Dev annotations and 62.8% of Spider 2.0-Snow annotations are wrong."
  - Quote: "Not ambiguous. Wrong, as adjudicated by human SQL experts after an agent flagged them."
  - No ids, and no evidence of their own about Spider 2.0. — [DEV post](https://dev.to/rasinmuhammed/half-the-answer-keys-in-text-to-sql-benchmarks-are-wrong-so-i-generated-the-database-from-the-3431); [UIUC repo issue #8](https://github.com/uiuc-kang-lab/text_to_sql_benchmarks/issues/8)
- **Tomasz Tunguz, "Spider 2.0 benchmark trends"**, published 2025-08-13. It covers leaderboard progress only, for example "Spider 2.0-Lite spans BigQuery, Snowflake, and SQLite with another 547 examples, reaching only 37.84%." Nothing on labels. — [tomtunguz.com](https://www.tomtunguz.com/spider-2-benchmark-trends/index.md)

**Hugging Face**
- **Dataset discussions.**
  - `xlangai/spider2-lite` has three: "Full Dataset Release Date" (2024-10-02) and two bot PRs.
  - Every other Spider2-related dataset has only bot PRs or owner PRs. Examples: `vxef/spider2-snow-temperature-sweep` #2 and #3 add evaluation files; `tianyang/spider2-aifunc` #2 adds metadata.
  - None of them discusses gold errors.

  — [spider2-lite discussions API](https://huggingface.co/api/datasets/xlangai/spider2-lite/discussions); [vxef discussions API](https://huggingface.co/api/datasets/vxef/spider2-snow-temperature-sweep/discussions)
- **Paper pages.** The pages for Spider 2.0 (2 upvotes), the UIUC audit (0) and Spider 2.0-AIFunc (0) showed no comment threads. — [HF papers API: 2411.07763](https://huggingface.co/api/papers/2411.07763); [2601.08778](https://huggingface.co/api/papers/2601.08778)

**Other pages**
- **aiwiki.ai Spider 2 page**, updated 2026-05-31. Its "Limitations" section says execution accuracy "still rewards only answers that reproduce the expected result". It makes no gold-error claims and names no ids. — [aiwiki.ai](https://www.aiwiki.ai/wiki/spider_2/raw)
- **interfaze.ai Spider-2.0-Lite leaderboard.** Its only methodology line: "Execution accuracy — fraction of generated SQL queries that return the correct result against the live DB." — [interfaze.ai](https://interfaze.ai/leaderboards/spider-2-lite.md)
- **AI-written research briefs** in chamaya00/background-research-agents, 2026-09-23. Issue #40 describes arXiv 2601.08778 as arguing "that the gold answers themselves are wrong", but the brief did not read the paper. — [issue #40](https://github.com/chamaya00/background-research-agents/issues/40)

### Inferences
- **Discussion stays technical.** Talk about Spider 2.0 gold quality happens in GitHub issues, PRs and code comments (sections 3 and 5), not on social or community platforms. (Inference from what the searches did and did not return.)
- **Secondary sources inherit an outdated date.** Every non-paper restatement of an error rate traces back to the UIUC 62.8% figure, whose cutoff is August 20, 2025. None of them mentions that the gold was rewritten afterwards. (Inference.)

### Gaps
- **Reddit, X/Twitter and LinkedIn** could not be searched directly. The Reddit API returned 403, and the other two need a login. Absence on these platforms reflects search limits, not a confirmed absence.
- **Not searched:** Discord, Slack and WeChat groups, which are not reachable; YouTube video content (only search listings were seen).
- **Not readable:** Towards Data Science, "Why 90% accuracy in text-to-SQL is 100% useless", returned 403. Its title suggests a production-accuracy argument, but I could not check whether it mentions Spider 2.0.

## 3. Does any post discuss the Nov 2025 gold rewrite, Snowflake-versus-BigQuery differences in shared gold files, or data drift in live BigQuery public tables?

### Takeaway
No blog, forum post or outside repo discusses the October 29 / November 2, 2025 gold rewrite by name. None mentions that Lite and Snow share gold files.

Three technical sources touch the rewrite indirectly:
- **scitix/sieval (August 2026)** cites the "2025-10-29 accuracy fix" in `evaluate.py`. It reports that a second comparison function lacks the fix, and that the pinned Lite evaluator cannot score 207 of the 547 instances.
- **megagonlabs/tabulaflow (2026)** patches the inconsistent `condition_cols` of exactly the four ids that Spider2 issue #151 reported on the day of the Lite update. Two of them, bq169 and bq389, are ours.
- **Emergence AI / Spider2-E (May 2026)** document drift on the Snowflake copies, including seven of our ids, plus BigQuery-to-Snowflake engine gaps.

No one has measured drift on the live BigQuery public tables that Lite queries. One repo notes a BigQuery dataset deprecated in July 2025. It affects bq109, which is not on our list.

### Cited Findings
**Evaluator and gold-file issues after the rewrite**
- **scitix/sieval PR #125**, "feat(tasks): add Spider 2.0-lite — enterprise text-to-SQL over three engines". Opened 2026-08-22, merged 2026-09-04, pinned to Spider2 commit `cafb867`. The checklist marks it as containing AI-generated code.
  - **Leaderboard comparison:** "The pinned evaluator cannot reproduce the leaderboard's own numbers. `evaluate.py` at `cafb867` routes only `bq`/`ga` and `local` and sends every other prefix to `"Unsupported instance id prefix"` — 207 of 547 — while still printing `correct/547`. Its theoretical ceiling is therefore 340/547 = 62.16%, and the public board's top entry is 76.23%. Those numbers came from a different (Snowflake-capable) evaluator."
  - **Two comparison functions:** "The repo ships two `compare_pandas_table` functions, same name, same directory. Only `evaluate.py`'s carries the 2025-10-29 accuracy fix — a `normalize` mapping NaN to 0, an early `break`, an empty-gold guard. `evaluate_utils.py`'s has none of the three and scores differently."
  - **Single-gold routing:** "`is_single` is a filename shape, not a gold count… 3 of 547 — so 544 instances go to `compare_multi_pandas_table`, including 104 that have exactly one gold file."
  - **Gold CSV count:** "1,544 gold CSVs covering all 547 instances (every one of the 547 resolves to ≥1 gold)."
  - **Stale gold SQL:** "24 of 24 verdicts agree, including the 8 that score 0 — upstream's `gold/sql` is stale against its own `gold/exec_result`".
  - **Instance counts:** "BigQuery 205 (`bq`/`ga`), Snowflake 207 (`sf_bq`/`sf`), local SQLite 135… Counts are from the ids, not the upstream README's approximate table (which says BigQuery 214 / Snowflake 198)."

  — [sieval PR #125](https://github.com/scitix/sieval/pull/125)
- **megagonlabs/tabulaflow, `spider2_lite.py`.**
  - Comment: "Patches for spider2lite_eval.jsonl where condition_cols length does not match the number of exec_result CSV files, or column indices are out of range for some CSVs (upstream data inconsistency)."
  - The patches cover `sf_bq236`, `bq060`, `bq169` and `bq389`. The Snow loader repeats them for `sf_bq060`, `sf_bq389` and `sf_bq169`.
  - Dates: the oldest commit touching the file is 2026-06-05, and the repo was created on GitHub 2026-09-24. — [spider2_lite.py](https://github.com/megagonlabs/tabulaflow/blob/main/tabulaflow/research/benchmarks/spider2_lite.py); [spider2_snow.py](https://github.com/megagonlabs/tabulaflow/blob/main/tabulaflow/research/benchmarks/spider2_snow.py)
- **Overlap with Spider2 issue #151.** That issue, filed 2025-11-02 and covered in the earlier notes, named `sf_bq236`, `bq169`, `bq060` and `bq389`. I re-opened it through the GitHub API on 2026-11-20 to confirm these four ids. They are the same four that tabulaflow patches. — [Spider2 issue #151](https://github.com/xlang-ai/Spider2/issues/151) (cited only to show the overlap; the Spider2 repo is covered by other researchers)

**Engine differences and drift on the Snowflake copies**
- **Emergence blog, engine differences.**
  - "Spider2-Snow inherits queries originally designed for BigQuery."
  - "However, SQL is not perfectly portable across engines."
  - "Some BigQuery behaviors (like struct serialization) cannot be replicated exactly."
  - "Small differences in floating-point or geospatial computations can change results." — [Emergence blog](https://www.emergence.ai/blog/spider2-under-the-microscope-data-drift-engine-gaps-and-the-case-for-spider2-e)
- **Emergence blog, drift.**
  - "Many Spider2 datasets are live and continuously updated, while the "correct" answers are based on a fixed snapshot from an unknown point in time."
  - "Some queries reference datasets that were never mirrored into Snowflake."
  - "An identical system evaluated at different times may receive different scores." — [Emergence blog](https://www.emergence.ai/blog/spider2-under-the-microscope-data-drift-engine-gaps-and-the-case-for-spider2-e)
- **Spider2-E README, section "1b. Live data drift — gold no longer reproducible (20)".**
  - It describes the mechanism as "the underlying Snowflake table has drifted (rolling time windows, refreshed counts, regenerated identifiers, granularity shifts) since the upstream gold result was captured".
  - For each of the 20: "test-set entry removed, eval-config row removed, all gold result CSV variants deleted". — [Spider2-E README](https://github.com/EmergenceAI/Spider2-E)

**Live BigQuery changes**
- **tabulaflow excludes a deprecated BigQuery dataset:** `EXCLUDE_DBS = [... "open_targets_genetics_1",  # BigQuery dataset deprecated July 2025]`. — [spider2_lite.py](https://github.com/megagonlabs/tabulaflow/blob/main/tabulaflow/research/benchmarks/spider2_lite.py)
  - In the local Spider2 clone, the only Lite question on `open_targets_genetics_1` is `bq109`. I checked this by grepping `spider2-lite/spider2-lite.jsonl`.
- **NVIDIA's BigQuery engine.** It compares live BigQuery query results with the precomputed gold CSVs. The PR does not mention drift. — [NeMo Gym PR #5449](https://github.com/NVIDIA-NeMo/Gym/pull/5449)

### Inferences
- **tabulaflow independently confirms issue #151.** An unrelated team hit the same `condition_cols` and gold-file inconsistency for the same four ids, including our bq169 and bq389, after the November 2025 update. Their fix supplies one condition-column list per gold variant. (Inference.)
- **Drift on Snowflake may also affect Lite.** Seven of our ids show drift on Snowflake. The earlier notes found Lite and Snow gold CSVs byte-identical for the 13 ids audited on Nov 18. If the same holds for these seven, their shared gold was captured from data that has since changed in at least one warehouse. Whether the BigQuery side has drifted too is unmeasured. (Inference.)
- **The repo evaluator and the leaderboard may not match.** If sieval's routing claim holds, scores from the repo's Lite evaluator and the leaderboard's Lite numbers are not directly comparable. (Inference; I did not verify the claim, and the repo-focused researchers can.)
- **A possible source of the 204-question count.** sieval and NVIDIA both count 205 BigQuery Lite ids. A harness that drops bq109, whose dataset was deprecated, has 204 left. That may explain the 204-question BigQuery set in this project, which should be checked locally. (Inference.)
- **This project's own port.** Per sieval, a port copied from `evaluate_utils.py` scores differently from `evaluate.py`. lakeday-org/walleye PR #71, from 2026-09-18, says its functions are "copied verbatim from `spider2-lite/evaluation_suite/evaluate_utils.py`". Which function the project's `nl2sql/eval.py` was ported from is worth checking. (Inference; not checked.) — [walleye PR #71](https://github.com/lakeday-org/walleye/pull/71)

### Gaps
- No outside post discusses that Lite and Snow use the same gold CSVs, or the commits 575a7a4f and 5fa8a517 as such.
- No measurement of drift on the BigQuery public datasets that Lite uses was found. Emergence's 20 drift cases are all on Snowflake.

## 4. Do posts critiquing AI benchmarks in general include Spider 2.0 findings, and what general label-noise claims circulate?

### Takeaway
Only one general evaluation-critique post includes Spider 2.0: a November 1, 2026 post on the tomron.github.io blog (GitHub user `tomron`; the author's full name is not stated in the parts I read). It restates the UIUC figure. Every general "X% is wrong" claim about Spider 2.0 outside papers comes from one of three sources:
- **UIUC's 62.8%** for Snow, measured on gold SQL with an August 20, 2025 cutoff, before both rewrites.
- **Emergence's 28 of 32** benchmark-caused misses, from their own Snow run in May 2026, after the rewrite.
- **The local gold SQL check:** two independent harnesses, in August and November 2026, found that 8 of the 24 public local gold SQL queries fail against their own gold CSVs.

### Cited Findings
**Claims, who made them, how they were measured, and timing relative to the November 2025 rewrite**

| Claim | Who and where (non-paper) | Date | How measured | Before or after the rewrite (Snow Oct 29, Lite Nov 2, 2025) |
|---|---|---|---|---|
| "Spider 2.0-Snow (August 20, 2025 date cutoff) has an annotation error rate of 62.8%" | Daniel Kang, Substack | 2026-07-27 | AI agent flags, then human SQL experts adjudicate (the paper's base is the 121 Snow instances with public gold SQL, per the earlier notes) | **Before.** Cutoff 2025-08-20; a figure is captioned "data cutoff: October 20, 2025". It audits gold SQL, which the rewrite did not edit. |
| Same 62.8%: "Not ambiguous. Wrong, as adjudicated by human SQL experts after an agent flagged them." | DEV Community post | 2026-07-10 | Restates UIUC | Restated after; measured before |
| Same 62.8%, in a general list of eval failure modes | tomron.github.io blog | 2026-11-01 | Restates UIUC | Restated after; measured before |
| "Of the 32 mismatches we investigated, 28 were caused by issues in the benchmark itself" | Emergence AI blog | May 2026 | Manual review of their own Snow run's 32 non-exact matches | After |
| 8 of 24 public local gold SQLs do not reproduce their own gold CSVs | scitix/sieval PR #125; NVIDIA NeMo Gym PR #6392 | 2026-08-22; 2026-11-18/19 | Ran the gold SQL on the official SQLite databases and compared with the official comparison | After |
| Pinned Lite evaluator can score at most 340/547 = 62.16% | scitix/sieval PR #125 | 2026-08-22 | Read the routing in `evaluate.py` at `cafb867` | After |

Sources: [Kang Substack](https://ddkang.substack.com/p/pervasive-annotation-errors-break); [DEV](https://dev.to/rasinmuhammed/half-the-answer-keys-in-text-to-sql-benchmarks-are-wrong-so-i-generated-the-database-from-the-3431); [tomron.github.io post source](https://github.com/tomron/tomron.github.io/blob/main/src/content/blog/2026-11-01-llm-eval-failure-modes-sql-agent.md); [Emergence](https://www.emergence.ai/blog/spider2-under-the-microscope-data-drift-engine-gaps-and-the-case-for-spider2-e); [sieval PR #125](https://github.com/scitix/sieval/pull/125); [NeMo Gym PR #6392](https://github.com/NVIDIA-NeMo/Gym/pull/6392)

**tomron.github.io, "Green Eval, Wrong Answer: Eleven Ways an Agent Eval Lies"**
- pubDate 2026-11-01; merged as PR #33 on 2026-11-01. I read the post's source file.
- Quote: "Gold queries are written by people, and people make mistakes… Text-to-SQL is no better. A January 2026 study reported annotation error rates of 52.8% in BIRD's Mini-Dev split and 62.8% in Spider 2.0-Snow, and showed that correcting a subset of BIRD's dev set moved agents' leaderboard positions by up to nine places in either direction."
- No ids. — [post source](https://github.com/tomron/tomron.github.io/blob/main/src/content/blog/2026-11-01-llm-eval-failure-modes-sql-agent.md); [PR #33](https://github.com/tomron/tomron.github.io/pull/33)

**Adjacent benchmark, not Spider 2.0**
- **Motley AI on BIRD-Interact** (Egor Kraev, 2026-06-22): "A substantial share of the benchmark's gold answers are wrong, so we built an annotation agent and report results against both the original and the annotated answers." The post does not mention Spider 2.0. — [Motley](https://motley.ai/blog-posts/bird-interact-benchmark-top-score/)

**UIUC audit repo**
- **Per-question labels were requested but not provided.** An outside user asked on 2026-03-12 that each question be labelled with its error type: "It appears there isn't such labelling." The issue has had no reply. — [UIUC repo issue #5](https://github.com/uiuc-kang-lab/text_to_sql_benchmarks/issues/5)

**Papers, one line each (out of scope; from the earlier notes)**
- The UIUC CIDR version reports 66.1% before the July 13, 2025 question update.
- Spider 2.0-AIFunc reports annotation issues in 7 of 30 tasks that every strong model fails.
- The Spider 2.0 paper reports its own validation error rates falling from 45% to 5%.

### Inferences
- **Every rate predates the rewrite.** No non-paper source gives an error rate measured after the October/November 2025 gold rewrite. The UIUC rate measures gold SQL and questions. The rewrite replaced gold CSVs and left gold SQL alone, so it cannot have fixed SQL-level errors, though new CSV variants may now accept answers the old gold rejected. (Inference.)
- **A risk for the project's oracle ablation.** The 8-of-24 local finding matters directly here: per CLAUDE.md, the project's oracle ablation runs on the 24 locals with public gold SQL. If 8 of those gold SQLs do not reproduce the gold CSVs, oracle runs on them can score 0 even with the "right" SQL. (Inference; worth a local check.)

### Gaps
- I did not find Daniel Kang's broader agent-benchmark critiques, for example posts arguing that agent benchmarks are broken, mentioning Spider 2.0. Searches returned only the text-to-SQL work.
- No general AI-benchmark article in the press or on Medium was found citing Spider 2.0 label problems.

## 5. Do open-source agent repositories (READMEs, issue trackers, code comments, eval scripts) mention skipping, patching or re-labelling particular Spider 2.0 instances?

### Takeaway
Yes, in a handful of places. Only one touches our ids with a stated reason (tabulaflow, bq169 and bq389), and one touches them without a reason (ReFoRCE, bq374).
- **Snowflake-Labs/ReFoRCE** briefly hard-coded `WRONG_GOLD_TABLES` and `SKIP_GOLD_SQLS`, May 23 to July 2025. They applied only to its oracle-schema settings, gave no reasons, and the second list included bq374.
- **megagonlabs/tabulaflow** patches `condition_cols` for bq169, bq389, bq060 and sf_bq236, and excludes the deprecated BigQuery dataset.
- **Emergence's Spider2-E** removes 23 Snow instances, seven of them ours, and adds engine-difference gold variants.
- **Harbor** excludes four Spider2-DBT tasks with broken gold databases and does not support Lite or Snow.
- **vdavamse/schemagraph** reports bq287's gold table missing from the Lite schema files, and calls bq094 a schema-linking scoring artifact.

Nobody re-labels a Lite BigQuery answer.

### Cited Findings
**Snowflake-Labs/ReFoRCE (Snowflake / Hao AI Lab)**
- **The lists.** At commit `60c8c934` ("Update formal version", 2025-05-23), `methods/ReFoRCE/reconstruct_data.py` defines:
  - `WRONG_GOLD_TABLES = ["bq095", "bq350", "bq379", "bq396", "sf_bq084", "sf_bq200","sf_bq226", "sf_bq295", "sf_bq358"]`
  - `SKIP_GOLD_SQLS = ["bq350", "local039", "bq095", "bq374", "bq379", "bq396", "bq403", "bq406", "sf_bq233", "sf_bq273", "sf_local039", "sf_bq295"]`
- **How they are used.**
  - With gold tables, an instance in `WRONG_GOLD_TABLES` is deleted from the example folder and printed as "Miss gold table".
  - With gold schema, an instance in `SKIP_GOLD_SQLS` is deleted and skipped.
  - There are no comments giving reasons. — [reconstruct_data.py at 60c8c934](https://github.com/Snowflake-Labs/ReFoRCE/blob/60c8c934/methods/ReFoRCE/reconstruct_data.py)
- **Lifespan.** The lists are still present at `9d3d46b7` (2025-07-02). They are gone at `b3bfd434` ("Fix bugs in reconstruct_data and add alerts in compression", 2025-07-31) on the default branch `o3`, and absent on `main`. — [commit b3bfd434](https://github.com/Snowflake-Labs/ReFoRCE/commit/b3bfd434)
- **A copy elsewhere.** The same lists, with Korean comments, appear in Hyubbbb/T2S_reforce, a June 2025 copy of ReFoRCE. GitHub code search finds `SKIP_GOLD_SQLS` only in this repo's two files. — [Hyubbbb reconstruct_data.py](https://github.com/Hyubbbb/T2S_reforce/blob/main/methods/ReFoRCE/reconstruct_data.py)

**megagonlabs/tabulaflow (Megagon Labs)**
- **`EVAL_STANDARD_PATCHES`** for bq169 and bq389, with the "upstream data inconsistency" comment quoted in section 3:
  - `"bq169": {"condition_cols": [[1, 3, 7, 8, 13], [0, 1, 13], [1, 3, 7, 8, 13], [1, 3, 7, 8, 13]]}`
  - `"bq389": {"condition_cols": [[1, 2, 3, 4, 5, 6], [3], [2], [1, 2, 3, 4, 5, 6], [1, 2, 3, 4, 5, 6], [2], [2]]}`
- **Excluded databases:** `EXCLUDE_DBS` drops `AMAZON_VENDOR_ANALYTICS__SAMPLE_DATASET`, `NETHERLANDS_OPEN_MAP_DATA` and `open_targets_genetics_1`.
- **Snow loader comment:** "Workaround until https://github.com/xlang-ai/Spider2/issues/178 is fixed." — [spider2_lite.py](https://github.com/megagonlabs/tabulaflow/blob/main/tabulaflow/research/benchmarks/spider2_lite.py); [spider2_snow.py](https://github.com/megagonlabs/tabulaflow/blob/main/tabulaflow/research/benchmarks/spider2_snow.py)

**EmergenceAI/Spider2-E** (README commits 2026-04-28 to 2026-05-05)
- **Removals:** 3 unavailable databases and 20 drift cases.
- **Gold SQL changes:** 3 gold SQLs removed as non-deterministic; one of them, sf_bq294, was replaced.
- **Evaluator change:** an anti-hardcoding patch.
- **Retained instances:** "For every instance not listed in §1–§3, the upstream gold artifacts are kept verbatim" (per the earlier notes).
- **Reclassification:** a commit of 2026-04-29 reads "Reclassify per updated RESULTS_ANALYSIS: re-add sf001, remove sf012 + sf_bq165".

— [Spider2-E README](https://github.com/EmergenceAI/Spider2-E)

**Harbor (harbor-framework/harbor), Spider2-DBT adapter** (PR #452 merged 2026-01-09)
- **Excluded tasks.** README: "4 tasks are excluded from this adapter due to upstream data bugs in Spider2-DBT - their gold databases don't contain the expected output tables." The four are chinook001, biketheft001, google_ads001 and gitcoin001, the last with "No gold.duckdb at all".
- **Lite and Snow unsupported:** "the remaining splits (Snow and Lite) are not supported by our adapter. This is primarily due to their tight integration with Snowflake and BigQuery."
- The exclusion wording in PR #419 comes from the Gemini Code Assist bot's summary. The README text above is the author's own. — [adapter README](https://github.com/harbor-framework/harbor/blob/main/adapters/spider2-dbt/README.md); [PR #452](https://github.com/harbor-framework/harbor/pull/452); [PR #419](https://github.com/harbor-framework/harbor/pull/419)

**NVIDIA NeMo Gym**
- **No exclusions.** The BigQuery engine PR states "None were masked or failed". The 8-of-24 local mismatch is recorded, not patched. — [PR #5449](https://github.com/NVIDIA-NeMo/Gym/pull/5449); [PR #6392](https://github.com/NVIDIA-NeMo/Gym/pull/6392)

**scitix/sieval**
- **Vendored evaluator.** It vendors `evaluate.py` "byte-identical (sha256 match against the pinned raw file); no deviation at all" and ships the task as `status="experimental"`.
- **A resource-file crash on two of our ids:** "`bigquery/pancancer_atlas_2` holds a single `ddl` value longer than the 131,072-character default (it renders to 147,830), so `DictReader` raised `_csv.Error` and `bq151`/`bq161` died at prompt time." — [PR #125](https://github.com/scitix/sieval/pull/125)

**vdavamse/schemagraph** (a schema-linking benchmark over Spider 2.0; README last updated 2026-09-30)
- **bq094:** "bq094 (recall 0) is partly a scoring artifact. The FEC dataset ships each year twice, under coded names (`cm16`, `cn16`, `ccl16`, `indiv16`, the gold) and readable names (`committee_2016`, `candidate_2016`, `candidate_committee_2016`, `individuals_2016`) with identical column lists. The linker returns the readable copies of all four; the gold list names only the coded ones."
- **Missing gold tables:** a table row reads "gold table absent from the shipped schema files | 4 | bq277, bq111, bq287, sf_bq455 | unwinnable on Lite; the Snow files include most of these". — [bench_results/README.md](https://github.com/vdavamse/schemagraph/blob/main/bench_results/README.md); [PR #4](https://github.com/vdavamse/schemagraph/pull/4)

**Other repos: mentions without gold claims**
- **FengMaXu/yourdb PR #176** (2026-10-15) audits the agent's own 118 historical wrong answers. It reports "confirmed errors (61), gold markers and agent patterns". No per-id gold verdicts are in the PR body. — [PR #176](https://github.com/FengMaXu/yourdb/pull/176)
- **AshwinRamachandran2002/spider_snowflake** (Dec 2024 to Feb 2025; the owner's name matches a ReFoRCE co-author). It holds run-management lists (`to_run`, skip lists, commented `incorrect_but_reviewed` and `dont_see` lists) with no stated reasons. — [run_ashwin.py](https://github.com/AshwinRamachandran2002/spider_snowflake/blob/main/run_ashwin.py)
- **Kaelio/ktx:** a leak-guard test, quoted in section 1.

### Inferences
- **The ReFoRCE lists hint at known gold problems.** ReFoRCE's `WRONG_GOLD_TABLES` and `SKIP_GOLD_SQLS` show that the Snowflake/Hao AI Lab team knew in May 2025 that some gold SQL or gold-table files were unusable for its oracle settings. Neither list carries a reason. Listing bq374 in `SKIP_GOLD_SQLS` says only that its gold SQL was unusable for gold-schema extraction, not that its answer is wrong. (Inference.)
- **A missing gold table on Lite.** If schemagraph is right that bq287's gold table is missing from Lite's shipped schema files, a Lite agent that relies only on the provided schema cannot find it. That fits our "unclear" verdict. An agent that inspects the live BigQuery dataset might still find it. (Inference.)

### Gaps
- I did not open Spider2-E's per-instance analysis files beyond the README. Code search found none of our ids in its other non-gold files.
- Code search covers only default branches and the legacy search index. For the Lite id forms, only the top 100 hits per id were read.

## 6. Which of the 73 flagged ids (or their sf_ twins) are mentioned anywhere outside the Spider2 repo, and with what claim?

### Takeaway
28 of the 73 ids are mentioned somewhere outside the Spider2 repo, ignoring dataset copies, structural censuses, test fixtures and run-bookkeeping lists. Only 12 of these mentions say anything about the benchmark item itself:
- **Data drift, seven ids:** bq009, bq102, bq130, bq165, bq275, bq366 and ga014, all from Emergence and Spider2-E, on Snowflake.
- **Eval-config patch, two ids:** bq169 and bq389, from tabulaflow.
- **Unexplained gold-SQL skip, one id:** bq374, from ReFoRCE.
- **Schema-file and schema-linking issues, two ids:** bq287 and bq094, from schemagraph.

No source gives a corrected Lite answer for any of the 73. The other 16 mentions are run results, failure attributions or harness quirks. The remaining 45 ids have no outside mention at all.

### Cited Findings
**Claims about the benchmark item**

| Id (our flag) | Where | What is claimed | Corrected answer or evidence? |
|---|---|---|---|
| bq009 (gold_wrong) | Spider2-E README; Emergence blog (May 2026) | sf_bq009 removed for data drift: "Revenue difference value drifted (4659.15 → 32785.17)" | Old vs. live value on Snowflake; instance removed, no new gold |
| bq275 (gold_wrong) | Spider2-E; Emergence | "GA360 sessions are rolling/dynamic — `fullVisitorId` set changes per capture" | Drift symptom only |
| ga014 (gold_wrong) | Spider2-E; Emergence | "Live GA4 session counts drift slightly between captures" | Drift symptom only |
| bq374 (gold_wrong) | Snowflake-Labs/ReFoRCE `60c8c934` to `9d3d46b7` (2025-05-23 to 07-02); Hyubbbb/T2S_reforce | In `SKIP_GOLD_SQLS`; dropped from the gold-schema oracle setting | No reason, no evidence |
| bq169 (scoring_defect) | megagonlabs/tabulaflow | `condition_cols` patched to `[[1,3,7,8,13],[0,1,13],[1,3,7,8,13],[1,3,7,8,13]]` because of an "upstream data inconsistency" | Gives a patched eval config |
| bq389 (audited Nov 18) | megagonlabs/tabulaflow | `condition_cols` patched to `[[1,2,3,4,5,6],[3],[2],[1,2,3,4,5,6],[1,2,3,4,5,6],[2],[2]]` | Gives a patched eval config |
| bq102 (two_readings) | Spider2-E; Emergence | "Genomic start position moved (41197780 → 41276093) — assembly/annotation update" | Old vs. live value on Snowflake |
| bq130 (two_readings) | Spider2-E; Emergence | "Result granularity shifted from county-level to state-level" | Drift symptom only |
| bq165 (two_readings) | Spider2-E; Emergence | "MITELMAN cohort total changed (3373 → 3377); 6 of 320 chromosomal bands now have ±1 count differences" | Old vs. live counts on Snowflake |
| bq366 (two_readings) | Spider2-E; Emergence | "Same rows as gold, different ordering (font/drawing swap)" | Drift symptom; an ordering difference only |
| bq094 (two_readings) | vdavamse/schemagraph README and PR #4 (Sep 2026) | "partly a scoring artifact": coded and readable FEC copies have identical columns, and the gold table list names only the coded ones | About gold-table lists for schema linking, not answers |
| bq287 (unclear) | vdavamse/schemagraph README | "gold table absent from the shipped schema files … unwinnable on Lite; the Snow files include most of these" | Their inspection of the schema files |

Sources: [Spider2-E README](https://github.com/EmergenceAI/Spider2-E); [Emergence blog](https://www.emergence.ai/blog/spider2-under-the-microscope-data-drift-engine-gaps-and-the-case-for-spider2-e); [ReFoRCE at 60c8c934](https://github.com/Snowflake-Labs/ReFoRCE/blob/60c8c934/methods/ReFoRCE/reconstruct_data.py); [Hyubbbb copy](https://github.com/Hyubbbb/T2S_reforce/blob/main/methods/ReFoRCE/reconstruct_data.py); [tabulaflow spider2_lite.py](https://github.com/megagonlabs/tabulaflow/blob/main/tabulaflow/research/benchmarks/spider2_lite.py); [schemagraph README](https://github.com/vdavamse/schemagraph/blob/main/bench_results/README.md)

**Run results, failure attributions and harness quirks**

These make no claim about the gold.
- **Pavlovskiy master's thesis** (HSE University, 2026; apavlovskii/TEXT2SQL), a Snow agent compared with ReFoRCE.
  - **sf_bq419 (gold_wrong):** "SnowRAG-Agent succeeds thanks to the CTE-pipeline compiler; ReFoRCE spends 6.5M tokens and does not reach the correct answer". So one agent matched the sf_bq419 gold.
  - **sf_bq045 and sf_bq290:** the comparison table marks SnowRAG ✓ and ReFoRCE ✗.
  - **sf_bq208:** "Both systems fell short of gold-match: a typical LLM problem with geospatial semantics."
  - **GA360 failures blamed on the system.** The error analysis of run 6 attributes all of these to the system:
    - sf_bq009: "the gold SQL uses a different VARIANT path… a multi-step CTE that the LLM consistently gets wrong".
    - sf_bq374: "The calculation of the percentage denominator (all new users vs filtered new users) is consistently wrong".
    - sf_bq002: "Wrong column, right shape".
    - sf_bq008: all candidates failed compilation.
    - sf_bq275: "38 empty results".

  — [THESIS_EN.md](https://github.com/apavlovskii/TEXT2SQL/blob/main/docs/THESIS_EN.md); [error_analysis.md](https://github.com/apavlovskii/TEXT2SQL/blob/main/rag_snow_agent/reports/experiments/benchmark_run_6/error_analysis.md); [reforce_comparison_report.md](https://github.com/apavlovskii/TEXT2SQL/blob/main/rag_snow_agent/reports/experiments/benchmark_run_12/reforce_comparison_report.md)
- **QJK-BUAA/graphwalker-sql README** (July 2026), in Chinese.
  - Ten questions were "stably correct in both P2 runs", among them bq002 and ga004 (my translation of "10 题在 P2 两跑中稳定正确（bq002/…/ga004/…）").
  - Elsewhere, bq002 still flips "at temperature=0 because of run-to-run nondeterminism in deepseek-chat/the cloud (rows 1→0)" (my translation). — [README](https://github.com/QJK-BUAA/graphwalker-sql/blob/main/README.md)
- **scitix/sieval PR #125:** bq151 and bq161 crash at prompt time on an oversized DDL.csv field. This is a harness issue. — [PR #125](https://github.com/scitix/sieval/pull/125)
- **wojoe-444/Kumo-BigQuery-Prover PR #17** (2026-11-12): "Still empty on development: `bq031` (emulator nil-pointer crash), `bq397` (schema guess), `bq045`, `ga010`, `ga028`". This concerns their synthetic test data for SQL-equivalence proofs, not the gold. — [PR #17](https://github.com/wojoe-444/Kumo-BigQuery-Prover/pull/17)
- **vdavamse/schemagraph:** bq064 (gold rank 81 of 87 tables), bq354 (23 of 38) and bq389 (25 of 32) appear as schema-linking misses ("vocabulary gaps"). — [README](https://github.com/vdavamse/schemagraph/blob/main/bench_results/README.md)
- **Snowflake-Labs/ReFoRCE issue #2** (2025-06-26) uses bq102 only as an example of table filtering. — [issue #2](https://github.com/Snowflake-Labs/ReFoRCE/issues/2)
- **SHUBINDENIS/nl2sql-research:** bq008, bq009, bq019 and bq185 appear in run reports that measure parse and dry-run validity, not gold matches. — [REPORT_SPIDER2_V19.md](https://github.com/SHUBINDENIS/nl2sql-research/blob/main/outputs/REPORT_SPIDER2_V19.md)
- **EstherYang2000/ReCAPAgent README:** ga010 and ga022 appear only as links to example reference documents (`ga4_dimensions_and_metrics.md`, `retention_rate.md`). — [README_SPIDER2.0.md](https://github.com/EstherYang2000/ReCAPAgent/blob/main/README_SPIDER2.0.md)

**No outside mention found (45 ids)**

Apart from plain dataset copies, structural censuses, test fixtures and run-bookkeeping lists without reasons, these ids have no outside mention. Examples of the excluded kinds: TextQLLabs Argo-Bench/Decision-Bench `spider2_shape.json`, Datus-agent test fixtures naming sf_ga005, sf_ga019, sf_ga022 and sf_ga030, and AshwinRamachandran2002/spider_snowflake lists.
- **gold_wrong:** bq034, bq108, bq120, bq203, bq326, bq376, ga005, ga030, ga031.
- **scoring_defect:** bq022, bq067, bq076, bq086, bq103, bq112, bq162, bq186, bq198, bq199, bq202, bq227, bq360, bq362, bq363, bq432, bq461, ga020.
- **two_readings:** bq053, bq054, bq090, bq220, bq230, bq234, bq278, bq293, bq330, bq393, ga019.
- **unclear:** ga009.
- **audited Nov 18:** bq308, bq035, bq051, bq055, bq424, bq356.

— [GitHub issue search API, 146 id forms, run 2026-11-19](https://api.github.com/search/issues?q=%22sf_bq356%22+-repo:xlang-ai/Spider2); [GitHub code search API, 146 id forms](https://api.github.com/search/code?q=sf_bq356)

### Inferences
- **Drift conflicts with three of our gold_wrong verdicts.** Three of the 16 gold_wrong ids (bq009, bq275, ga014) are classified by Emergence as Snowflake-side drift rather than wrong gold. Where both apply, the gold may have matched the data when it was captured but no longer does. For bq009, the thesis instead blames its own system. These two explanations, wrong gold and drift, predict different things for the BigQuery side. (Inference.)
- **Drift overlaps with our two_readings verdicts.** Four of our two_readings ids (bq102, bq130, bq165, bq366) show Snowflake-side drift. For bq130, Emergence reports a granularity shift from county to state, which could look like a reading difference. (Inference.)
- **Matching the gold does not validate it.** An outside agent matched the gold for sf_bq419, sf_bq045, sf_bq290, bq002 and ga004. That shows each gold is reproducible by some system, not that it is correct. An agent can share the same misreading. (Inference.)
- **One fix is already written.** For bq169, our scoring_defect verdict and tabulaflow's patch point the same way. Their patched `condition_cols` lists are a ready-made fix to compare against. (Inference.)

### Gaps
- **Coverage limits.** For Lite id forms, code search saw only the top 100 hits per id. GitHub issue search covers issue and PR titles, bodies and comments, but not discussions, wikis or gists.
- **Outside GitHub.** No instance ids were found in any blog, forum or social post. Platforms behind logins (X, LinkedIn, Discord, WeChat) could not be checked.
- **Unverified claims.** I did not independently check any of the drift values, patches or schema-file claims above against the data. No cloud queries were run, by design.
