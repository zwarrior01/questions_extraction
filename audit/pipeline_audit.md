# Video topic-localisation pipeline: audit

Date: 2026-09-28. Read-only audit: no code, config or database was changed, and no paid API was called.
Tags: **[V]** = VERIFIED (seen in code, config, logs or stored output). **[I]** = INFERRED (my reasoning).
Paths are relative to the repo root.

---

## Summary

- The active pipeline is **automatic ingest** in `backend/services/video_auto_ingest.py`, queued by `backend/services/video_auto_jobs.py` and exposed at `/api/video-auto/*` [V]. Two older paths still exist and are still mounted: transcript localisation (`youtube_service.py`, `/api/youtube/localize-*`) and agent ingest (`video_ingest_service.py`, `/api/video-ingest/*`) [V].
- Where your picture differs from the code:
  - Windows are fixed 3-minute buckets with no overlap [V].
  - The LLM describes each window **without seeing the topic list**. Topics are assigned by embedding similarity, and an LLM re-decides only the pieces where that is unsure [V].
  - Code, not an LLM, joins pieces into time ranges [V].
  - **Nothing in this repo matches questions to video segments** [V]. Segment embeddings are stored, but nothing compares them to question embeddings.
- Cost per 12-hour video, estimated from logged tokens: about 400k input and 170k output Muse tokens, or **≈ $0.07** at $0.10/$0.20 per million. That is ≈ $74 per 1,000 videos, plus under $1 of embeddings [I, from [V] logs]. With higher reasoning effort it roughly doubles.
- **The "69%" is defined in code** (`scripts/video_verify_report.py:100-127`). It is agreement with the older agent-ingest path's stored segments, sampled every 30 s on **one** ~2-hour video, and counting duplicate topic names as the same topic [V]. It is not accuracy against ground truth, and not "efficiency".
- **Your "nothing auto-approved" rule is broken in three places:**
  - `/api/youtube/review-queue/generate-questions` approves by default.
  - `/api/youtube/review-queue/batch-generate-questions` approves every selected pending item.
  - `bulk-decide` approves many items in one click.
  - Approving can create topics and subtopics [V].
- **The biggest timestamp risks:**
  - A topic taught in several separate stretches is stored as **one segment covering only its longest stretch**.
  - Part boundaries can only fall on the ~30-second time markers.
  - LLM input is cut at 5,000 characters per window.
  - Unsure pieces with no LLM answer silently take the top embedding candidate [V].
- **Testing on one video is partly possible.** `run_video()` returns every piece with its scores, and the describe step is cached on disk. The raw window text, candidate names and the adjudication answers are not saved, and the existing report scripts only work for videos that already have older-path "gold" segments [V].

---

## Pipeline map

### Active path: automatic ingest

| # | Stage | Code | Input → output | Stored where |
|---|---|---|---|---|
| 0 | Enqueue | `POST /api/video-auto/jobs` → `video_auto_jobs.enqueue()` (`backend/routers/video_auto.py:28-35`; `backend/services/video_auto_jobs.py:67-91`) | chapter_id plus up to 50 URLs (`video_auto.py:33`) → one job per URL | `backend/cache/video_auto_jobs.json` (`video_auto_jobs.py:14,20-25`) [V] |
| 1 | Skip check | `_work()` → `existing_state()` (`video_auto_jobs.py:143-151, 49-64`) | Skips a video if pending review items exist, or if approved/merged items or segments exist and `reprocess` is false | none [V] |
| 2 | Fetch captions | `fetch_youtube_transcript(url, ["hi","en","en-IN"])` (`video_auto_ingest.py:855`; `youtube_service.py:113-160`) | Uses YouTube captions. If none are found in those languages it falls back to any transcript (`youtube_service.py:122-124`); if a fetch fails, a SQLite copy is used (`:128-131`) | memory only; the docstring says raw text is not stored (`video_auto_ingest.py:29`) [V] |
| 3 | Windows | `build_windows()` (`video_auto_ingest.py:161-173`) | Snippets → 180 s buckets by start time (`WINDOW_SEC=180`, `:41`), with a `[h:mm:ss]` marker at most every 30 s (`MARK_SEC=30`, `:42`) and Hindi filler words removed (`squeeze()`, `:105-112`). No overlap | memory [V] |
| 4 | Describe (LLM) | `describe_windows()` (`:261-383`) | 8 windows per call (`DESCRIBE_BATCH`, `:43`), 3 calls in parallel (`:44,295`). Each window's text is cut at 5,000 characters (`:292`), with the last 400 characters of the previous window as context (`:287-290`). Returns 1-3 parts per window: start marker, "continues", kind, English summary (≤22 words), standard concept names, question types, verbatim evidence quotes (`:180-201`) | per-video cache `backend/cache/video_auto/<video>_<model>_w180_v3[_mode][_effort].json` (`:827-846`) [V] |
| 4a | Retry | `:308-324` | Windows with no usable answer are retried twice, 3 per call. Any still missing become "undescribed" pieces (`:353-357`) | cache [V] |
| 4b | Evidence check + re-read | `ground_quotes()` (`:239-254`); strict re-read (`:326-349`) | A window whose teaching parts have no quote found in its own text is re-read once with a strict prompt, 4 per call | cache [V] |
| 5 | Teaching units | `build_units()` (`:386-427`) | A "continues" part is joined to the previous unit only if the kinds are compatible, the unit stays ≤ 25 min (`UNIT_MAX_SEC`, `:219`), the gap is ≤ 5 s, and embedding similarity ≥ 0.50 (`UNIT_JOIN_SIM`, `:220`) | memory [V] |
| 6 | Chapter index | `load_chapter_index()` (`:434-465`) | Topics and subtopics (a topic with no subtopics gets itself as a "virtual" subtopic, `:443-447`) embedded as "topic > subtopic", plus the chapter's stored textbook-chunk vectors, each assigned to its nearest subtopic (`:463`) | cached per job run (`video_auto_jobs.py:133,152-153`) [V] |
| 7 | Match (embedding) | `match_pieces()` (`:476-502`) | Unit text (summary + concepts) is embedded. Score = 0.8 × similarity to the subtopic + 0.2 × best similarity to a textbook chunk mapped to that subtopic, over the top 5 chunks (`:488-493`). Top 5 candidates are kept (`:495`) | memory [V] |
| 8 | Adjudicate (LLM) | `adjudicate()` (`:533-565`) | Unsure units; runs of similar consecutive units are grouped and share one decision (`:516-530`). Groups are sent 20 per call (`:45`). The answer is one of the 5 candidates or "NEW" | memory [V] |
| 9 | Discover (LLM) | `discover()` (`:589-696`) | "NEW" units are grouped by meaning (similarity ≥ 0.74, +0.1 bonus when adjacent, `:600-611`). One LLM call names a parent topic, subtopic name, existing match, and whether it is in scope (`:572-584,625`). Proposed names are checked against the taxonomy by embedding (`:659-678`) | memory [V] |
| 10 | Consolidate (code) | `consolidate()` (`:715-789`) | Short, unsure A-B-A flips are smoothed back to A (`:721-725`). Same-topic units within 180 s become one range (`:728-735`). Each range gets a role (main / practice / revision / preview / revisit / continued, `:748-763`) and sub-segments (`:764-778`). Row confidence = mean unit score (`:779,787`) | memory [V] |
| 11 | Summaries (LLM) | `summarize_rows()` (`:798-817`) | One call for all rows → a concept summary and key concepts per row | memory [V] |
| 12 | Stage for review | `stage_result()` (`:901-944`) → `stage_for_review()` (`video_ingest_service.py:1299-1407`) | One review item per known-topic row, one per new topic, and one per new subtopic. **Item start/end = the row's main range only** (`:921,929` with `:784`); all ranges go in the JSON payload | `subtopic_match_candidates` (status `pending`, kind `agent_ingest`), plus a `video_resources` row created if missing (`video_ingest_service.py:1323`; `review_queue_service.py:145`) [V] |
| 13 | Human decision | `apply_review_decision()` (`review_queue_service.py:388-711`) | On approve: may create a topic or subtopic, embeds the segment description, inserts into `video_subtopic_segments` with `topic_segments_detail` = the sub-segments JSON, then re-orders segments | `topics`, `subtopics`, `video_subtopic_segments` (`:483,525,543,690`) [V] |

`run_video()` itself writes nothing to the database (`video_auto_ingest.py:849-898`) [V]. `video_auto_jobs.py:158-166` stores a stats summary of each job in the jobs JSON [V].

### Other paths still present

- **Transcript localisation** (older). `POST /api/youtube/localize-topics` and `/localize-subtopics` (`backend/routers/youtube.py:213,272`), in `youtube_service.py`.
  - How it works: 6-minute chunks (`:47`) are embedded directly and compared to topic embeddings, with margin-based boundary detection (`:48-55`) and an LLM "boundary refinement" call per boundary (`refine_boundary_with_llm`) [V].
  - Is the UI still wired to it? The frontend comment says the controls were replaced (`frontend/app.js:6435-6436`), but the fetch calls are still in the code (`app.js:6930,6991`) behind an early `return` when the old inputs are missing [V]. Whether that UI can still be reached is an open question.
  - It is the largest token user in the log (`yt_boundary_*`: 612 calls, ~1.6M output tokens, all on `muse-spark-1.2`) [V: `backend/token_usage_log.csv`].
- **Agent ingest** ("Path 2"). `/api/video-ingest/*` (`backend/routers/video_ingest.py:71-276`).
  - How it works: an external agent's pasted breakdown → LLM normalisation → deterministic coverage check → gap prompts → embedding shortlist (top 5 topics and subtopics, 50/50 taxonomy/textbook blend, `video_ingest_service.py:689-690,789,850`) → LLM topic match (`:879-960`) → `stage_for_review()` [V].
  - No frontend file calls `/api/video-ingest` (grep found nothing) [V]. Its stored segments are the "gold" used by the 69% measurement.

---

## Decision points (active path)

| Decision | Who decides | What it sees | What it returns | Code |
|---|---|---|---|---|
| Skip a video | Rule | Review-queue and segment counts for the video and chapter | skip / run | `video_auto_jobs.py:143-151` [V] |
| Caption language | Rule | Tries hi → en → en-IN, then any transcript | snippets | `youtube_service.py:118-124`, `video_auto_ingest.py:855` [V] |
| Window boundaries | Rule | Snippet start times | fixed 180 s buckets | `video_auto_ingest.py:161-173` [V] |
| Part starts inside a window | LLM | ≤ 5,000 characters of window text + 400-character tail of the previous window | an `at` marker; accepted only if strictly inside the window, otherwise that part is **dropped** | `:180-201, 360-364` [V] |
| Keep or skip content (off-topic) | LLM | window text | kind = offtopic → skipped from matching and staging | `:189-191, 485-487, 716` [V] |
| Unit continues previous unit | LLM flag + rule + embedding | "cont" flag, kinds, duration, gap, similarity | join or not | `:398-402` [V] |
| Evidence found | Rule (fuzzy match ≥ 80%) | quotes vs window text | found flags; unbacked → re-read, then `needs_check` | `:239-254, 326-349, 371-372` [V] |
| Which subtopic (confident) | Embedding | unit summary + concepts vs subtopic names + textbook chunks | accept if score ≥ 0.56, lead ≥ 0.05, and evidence-backed | `:498-501` [V] |
| Which subtopic (unsure) | LLM | summary, concepts, ≤ 300 characters of found quotes, 5 candidate names | a candidate key or NEW; consecutive similar units share the answer | `:533-562` [V] |
| No LLM answer for an unsure unit | Rule | — | **silently takes the top embedding candidate** (`method="fallback"`; `needs_check` not set) | `:563-565` [V] |
| New concept → existing / new / out of scope | LLM + embedding | grouped summaries and the syllabus list | existing key, parent topic, names, in_scope; similarity ≥ 0.86 → treated as an existing subtopic | `:625-678, 49` [V] |
| Too small to propose | Rule | total duration < 150 s and no concept/doubt units | folded into the top candidate as "fallback" | `:586, 689-691` [V] |
| Smoothing | Rule | A-B-A with B ≤ 240 s, decided by LLM or fallback, score < 0.56 | B relabelled as A | `:51, 721-725` [V] |
| Range merging | Rule | same topic, gap ≤ 180 s | one range | `:730-735` [V] |
| Main range and roles | Rule | teaching seconds and length per range | main / practice / revision / preview / revisit / continued | `:743-763` [V] |
| Low-confidence flag | Rule | row confidence < 0.70 | `low_confidence` in the queue | `video_ingest_service.py:1381` [V] |
| Approve / reject / rename / retime | **Human** | see Human review | segment row, maybe a new topic or subtopic | `review_queue_service.py:388-711` [V] |
| Duplicate topic/subtopic name at approval | Exact name + embedding | new name vs chapter names | blocks approval unless `allow_similar_name` | `review_queue_service.py:341-371` [V] |
| Duplicate segment at approval | Rule | overlap or within 30 s of an existing segment for the same video and topic | refuses the commit | `review_queue_service.py` `SEGMENT_DUPLICATE_TOLERANCE_SECONDS=30`, `:648-660` [V] |
| **Question ↔ segment match** | **None in this repo** | — | — | grep over `backend/`, `frontend/`, `scripts/` [V] |

---

## LLM and embedding calls, and cost

### Calls per video (active path)

| Stage | Model | Calls per video | Observed size per call (low effort, log 2026-09-27 11:04) | Batching / caching |
|---|---|---|---|---|
| describe | `muse-spark-1.3-contributor` (task `video`, `backend/services/model_registry.py`; `video_auto_ingest.py:119-129`), `reasoning_effort=low` by default (`:129`) | ⌈windows ÷ 8⌉ | ~7.4-9.5k input, 1.8-4.9k output | 8 windows per call, 3 in parallel; disk cache per window (`:827-846`) [V] |
| describe_retry | same | 0 to a few | ~2.7-3.9k input, ~3.1-3.6k output | 3 windows per call, up to 2 rounds [V] |
| recheck | same | 0 to a few | not in the recent log (0 re-reads on the 2-hour test) | 4 windows per call [V] |
| adjudicate | same | ⌈unsure groups ÷ 20⌉; 2-3 calls per 2 h | ~0.3-4.5k input, 0.5-9k output | grouped runs of similar units [V] |
| discover | same | 0-1 | ~0.65k input, 1.6-3.0k output | one call [V] |
| summaries | same | 1 | ~0.8-1.1k input, 1.5-3.4k output | one call [V] |
| embeddings | `text-embedding-3-small` (`backend/services/embedding_service.py:33-44`) | about 3-4 calls (parts, units, discovered names, and the chapter index once per job run) | ~40-50 tokens per text [I] | batched [V] |
| at approval | `text-embedding-3-small` | 1 per approved item, plus 1 per created topic or subtopic | small | — [V] |

Transport retries: up to 3 attempts with 2 s and 4 s back-off, and stop on quota errors (`video_auto_ingest.py:131-154`) [V].

Measured on the 1 h 57 min test video `tx76BJIqOd4` [V]:
- 39 windows, 108,646 transcript characters (≈ 2,785 per window), 53 units.
- **5 units accepted by embeddings, 39 by the LLM**, 1 fallback.
- 322 s wall time.
- Source: `backend/static/reports/video_verify_tx76BJIqOd4_fine.json`.

### Cost estimate [I]

Assumptions:
- Muse contributor costs $0.10 per million input and $0.20 per million output tokens (your figures).
- `text-embedding-3-small` costs $0.02 per million tokens (OpenAI list price, not checked in the repo).
- 12 h = 240 windows = 30 describe calls.
- Low-effort per-call sizes as above.
- Adjudication scales with video length (2-3 calls per 2 h → about 15 per 12 h is the upper end; I used about 6 calls of ~8k input / 3.5k output as typical).
- +20% for retries and re-reads.

| | Input tokens | Output tokens | Cost |
|---|---|---|---|
| describe (30 calls) | ~280k | ~105k | |
| adjudicate | ~50k | ~21k | |
| discover + summaries | ~8k | ~13k | |
| +20% retries | ~68k | ~28k | |
| **Muse per 12 h video** | **~405k** | **~167k** | **≈ $0.074** |
| Embeddings per 12 h video | ~40k | — | ≈ $0.001 |
| **1,000 × 12 h videos** | ~405M | ~167M | **≈ $75** |

- With higher reasoning effort, describe output was 12-18k per call (log 10:12 and 10:47 runs) → about $0.14 per video, or ~$140 per 1,000 [V from log, I for scaling].
- Time for a 12 h video: roughly 6 × 322 s ≈ 30 min [I].
- YouTube caption fetching at 1,000-video scale may run into IP blocking, which the code handles as an error (`youtube_service.py:139-140`) [V code / I risk].

---

## The 69% figure

**It is defined and computed in the repo** [V]:
- `scripts/video_verify_report.py:100-127` (`agreement`). It is shown as "topic agreement (merge-aware)" at `:226`.
- `scripts/test_auto_ingest.py:72` prints the same kind of figure.
- It is referenced in a comment at `backend/services/video_auto_ingest.py:205` ("69% -> 52% agreement").

**What it measures** [V]:
1. "Gold" = the rows in `video_subtopic_segments` for the video, which were stored earlier through the **agent-ingest path** (`video_verify_report.py:54-56`).
2. Every 30 s across the video (`:113`), at points where gold has a topic (`:115-116`), it checks whether the new pipeline's topic at that time equals gold's topic (`:117-118`).
3. "Merge-aware" counts known duplicate custom topics as their NCERT topic, using the `MERGE` map (`video_verify_report.py:23-30`).
4. Result: **merged 0.69 (0.694 in the "fine" run), raw 0.54 / 0.515, 229 samples, one video (`tx76BJIqOd4`, ~1 h 57 min)**. The "lean" variant scored 0.52 (`backend/static/reports/video_verify_tx76BJIqOd4*.json`).

**What it does not measure** [V/I]:
- Accuracy against a human-checked truth. The gold is the older pipeline's output. A project note records that the agent-ingest segments are "not ground truth" [I, from project notes, not code].
- Subtopics. Subtopics are compared separately in the report (`:82-98`) and are not part of the 69%.
- Timestamps, except indirectly through the 30 s sampling.
- Anything at moments where gold has no topic (`:115`): extra or wrongly timed segments there are not penalised.
- It is based on a single video.

---

## Failure points

| # | Where | Why it can give wrong or missing timestamps | Status |
|---|---|---|---|
| 1 | Main range only | Review item and committed segment use the row's **main range** (`video_auto_ingest.py:784, 921, 929`; `review_queue_service.py:53-54, 663-668`). Other stretches of the same topic live only in `topic_segments_detail` / `ranges` JSON. A topic taught twice gets one start/end | [V] code; impact [I] |
| 2 | Part boundary resolution | Parts can only start at the `[h:mm:ss]` markers, at most one every 30 s (`:42, 168-170`). A part whose marker is invalid or outside the window is dropped and its time is absorbed by the previous part (`:362-364`) | [V] |
| 3 | Fixed 3-minute windows, no overlap | Only the first window of each 8-window batch gets the previous window's 400-character tail (`:287-290`). Batches run in parallel, so continuity across batches depends on that tail alone | [V]; effect [I] |
| 4 | 5,000-character cap | Window text is cut at 5,000 characters (`:292, 314, 336`). The average was 2,785, but dense windows can exceed it, and the end of that window is never read | [V] cap; frequency [I] |
| 5 | Silent fallback | Unsure units with no LLM answer take the top embedding candidate as "matched" (`:563-565`); `needs_check` is not set, so the reviewer can't tell | [V] |
| 6 | Embedding accept threshold | The 0.56 / 0.05 cut-offs were tuned on one or two videos (comment `:46-47`). On the test video only 5 of 53 units passed, so the LLM decides almost everything | [V] |
| 7 | Confidence is uninformative | Row confidence = mean cosine score (`:779, 787`), which is usually below 0.70, so almost every item gets flagged `low_confidence` (`video_ingest_service.py:1381`) | [V] formula; "almost every" [I] |
| 8 | Hindi caption quality | Auto-generated Hindi captions write English terms in Devanagari (`video_auto_ingest.py:5-7`). The language fallback can silently use a different language (`youtube_service.py:122-124`). The filler list is hand-written (`:105`) | [V] code; quality impact [I] |
| 9 | Summary quality | Everything after describe works on ≤ 22-word English summaries and concept names. Evidence quotes only gate acceptance; they are not used for matching | [V] |
| 10 | Undescribed windows disappear from review | They are marked "visible gap for the reviewer" (`:353`) but typed `offtopic`, and `consolidate()` drops offtopic pieces (`:716`), so the gap never reaches the review queue | [V] contradiction |
| 11 | Smoothing and merging | A-B-A smoothing (`:721-725`) and 180 s range joining (`:730`) can absorb a real short topic or bridge two separate ones | [V] rule; impact [I] |
| 12 | Unit joining | Joins need similarity ≥ 0.50 and ≤ 25 min (`:219-220`). A wrong "cont" flag can still glue neighbouring units of the same kind | [V] |
| 13 | Discovery folding | New concepts under 150 s that are only practice or revision are folded into the top candidate (`:689-691`) | [V] |

---

## Settings

| Setting | Value | Where |
|---|---|---|
| Window length | 180 s | `backend/services/video_auto_ingest.py:41` |
| Time-marker spacing | 30 s | `:42` |
| Describe batch / workers | 8 / 3 | `:43-44` |
| Window text cap / previous-window tail | 5,000 / 400 characters | `:292, 290` |
| Describe retries | 2 rounds × batches of 3 | `:308-313` |
| Re-read batch | 4 | `:334` |
| Evidence fuzzy match | ≥ 80% of the quote; quotes < 4 characters ignored | `:247-252` |
| Unit max length / join similarity / max gap | 25 min / 0.50 / 5 s | `:219-220, 401` |
| Embedding accept score / margin | 0.56 / 0.05 | `:46, 48` |
| Score weighting | 0.8 subtopic + 0.2 textbook (top 5 chunks) | `:490-493` |
| Candidates kept | top 5 | `:495` |
| Adjudicate batch / block similarity | 20 / 0.80 | `:45, 513` |
| Discovery grouping | similarity ≥ 0.74 (+0.10 if adjacent within 180 s) | `:602-606` |
| Duplicate name (discovery) | 0.86; proposals merged at 0.85 | `:49, 675` |
| Textbook-support similarity | 0.45 (defined but **not used** anywhere else in the file) | `:50` |
| Min new-concept size | 150 s | `:586` |
| Flip smoothing | ≤ 240 s | `:51` |
| Range join gap | 180 s | `:730` |
| Preview / revisit length | < 0.35 × main range; revision when past 85% of the video | `:757-760` |
| LLM retries | 3 attempts, 2 s / 4 s back-off, stop on quota | `:131-154` |
| Reasoning effort | env `VIDEO_REASONING_EFFORT`, default `low` | `:129` |
| Parts mode | env `VIDEO_PARTS_MODE`, default `fine` | `:207` |
| Model | Settings task `video`, default `muse-spark-1.3-contributor` | `backend/services/model_registry.py` (TASKS "video") |
| Low-confidence flag | < 0.70 | `backend/services/video_ingest_service.py:1381` |
| Max URLs per request | 50 | `backend/routers/video_auto.py:33` |
| Segment duplicate tolerance | 30 s | `backend/services/review_queue_service.py` (`SEGMENT_DUPLICATE_TOLERANCE_SECONDS`) |
| Older transcript-localisation path | 6 min chunks, 75 s subtopic chunks, margins 0.005-0.015, z = 2.0, 120 s unmatched | `backend/services/youtube_service.py:47-55, 484, 758` |
| Agent-ingest path | top-5 topics/subtopics, 50/50 blend, 4k/10k max tokens | `backend/services/video_ingest_service.py:689-690, 789, 850, 909, 916` |

---

## Testability

What exists [V]:
- `run_video(url, chapter_id)` runs one video end to end and writes nothing to the database (`video_auto_ingest.py:849-898`).
- For every unit it returns: start, end, summary, keywords, type, kind, evidence quotes with found flags, grounded / needs_check, candidates (**subtopic index + score**), score, margin, status, method, and the chosen subtopic index. Stats include tokens per stage.
- Describe output per window is cached on disk (`backend/cache/video_auto/`), so re-runs don't repeat that cost.
- `scripts/video_verify_report.py` and `scripts/test_auto_ingest.py` run it and save JSON and HTML. However, both **require the video to already have agent-ingest "gold" segments**: `video_verify_report.py:54-56` reads the chapter from `gold[0]`, and `test_auto_ingest.py:42` does the same.

Missing for a manual per-chunk check (not built):
1. No command takes URL + chapter_id **without** gold segments.
2. The **raw window text is not saved** anywhere (`:29`), and neither is the mapping from window to parts after unit-joining.
3. Candidates are saved as subtopic indices, not names (`:495`); names need the chapter index from the same run.
4. The adjudication and discovery LLM answers are not saved, so there's no record of which answer produced which match. Only `method` is kept.
5. The smoothing decision (`smoothed`) is set on the in-memory object only.

---

## Human review

Where approval is needed, and what the reviewer sees [V]:
- Every staged row is `pending` in `subtopic_match_candidates` (`video_ingest_service.py:1388`). Topics, subtopics and segments are written only by `apply_review_decision()` (`review_queue_service.py:388-711`).
- The review card (`frontend/app.js:7977-8210`) shows:
  - topic label and matched topic/subtopic
  - start and end
  - confidence, with a low-confidence badge
  - key-concepts summary
  - new-topic suggestion
  - sub-segments (label, type, start, end)
- Not shown to the reviewer: evidence quotes, `needs_check`, `fallback` method, the other ranges' roles, and transcript text (none of these fields appear in the rendering code, `app.js:8024-8075`).

Paths that break "nothing auto-approved / auto-created" [V]:

| # | Path | What happens |
|---|---|---|
| 1 | `POST /api/youtube/review-queue/generate-questions` | `approve_first` **defaults to True** (`backend/routers/youtube.py:65`), so the item is approved before generating (`:410-411`). For a new-topic or new-subtopic item, approval creates a topic or subtopic (`review_queue_service.py:483, 525, 543`) |
| 2 | `POST /api/youtube/review-queue/batch-generate-questions` | **Approves every pending item passed in** (`routers/youtube.py:571-578`), called from the frontend (`app.js:7901`) |
| 3 | `POST /api/youtube/review-queue/bulk-decide` | Approves or rejects a list of items in one call (`routers/youtube.py:366-381`; `review_queue_service.bulk_apply_decisions`), called from the frontend (`app.js:7829, 7861`). A person triggers it, but it approves many items without each one being opened. The same file's docstring says "No bulk actions by design" (`routers/youtube.py:343`) |
| 4 | Staging creates a `video_resources` row | Created without approval (`video_ingest_service.py:1323` → `review_queue_service.py:145`). It's a video record, not taxonomy |
| 5 | Older path only | `maybe_supersede_topic_level_item()` changes a pending item's status to `superseded_by_subtopics` automatically (`youtube_service.py:1801`; `review_queue_service.py:37-104`) |

Also [V]: a known-topic item is staged with no `matched_subtopic_id` (`video_auto_ingest.py:909-930`), so approving it commits a **topic-level** segment (`subtopic_id` = null). Subtopic detail survives only in `topic_segments_detail` JSON, unless the reviewer picks a target subtopic.

---

## Open questions

1. Where, if anywhere, are questions tied to video segments? Nothing in this repo does it. Is it in the student app or a database function?
2. Can the older transcript-localisation UI (`app.js:6930, 6991`) still be reached? The comment at `app.js:6435` says it was replaced, but the code and endpoints are still there.
3. Is the agent-ingest path still used operationally, given no frontend file calls `/api/video-ingest`? Its output is the gold for the 69%.
4. Were the 12-18k-output describe calls (log 10:12 and 10:47) run at a higher reasoning effort, or with a different parts mode? The cache file names suggest several modes were tried (`backend/cache/video_auto/*_v3*.json`), but the log does not record the effort.
5. Is the "69%" you were told the merge-aware agreement from `video_verify_report.py`, or a different number? This is the only 69% in the repo.
6. `BOOK_SUPPORT_SIM = 0.45` (`video_auto_ingest.py:50`) is defined but unused. Is that intended?
7. Should undescribed windows reach review? The comment at `:353` says yes, but `consolidate()` drops them (`:716`).
