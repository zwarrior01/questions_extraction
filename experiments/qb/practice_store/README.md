# Subtopic-linked interactive practice storage

## Current checkpoint: Guided Solve Phase 1

**Stop for owner review.** [The Phase 1 report](redesign/README.md) is the current preview and validation guide. Five new family versions supply 22 Guided Solve questions; the other 102 packages are unchanged. Run `python3 -m http.server 8014 --bind 127.0.0.1 --directory frontend` and open http://localhost:8014/notes/case-guided.html. The importer defaults to the mixed versioned package; `compile.js --legacy` retains original packaging. The API read selection now includes `schema_version` for the new reader. No migration was applied and no rows were inserted. Phase 2 and live database loading remain paused.

The application/import commands below document the earlier delivery work; they are not instructions to run them during this owner-review pause.

This is a bounded database delivery pilot for the existing **124 Motion in a Plane questions**: 99 numerical and 25 conceptual/diagram items, 22 blueprint families, mapped to 18 primary subtopics. It does not generate a new bank or approve content. Every imported row is `in_review`.

## What changed

- `interactive_practice_questions` is a new table. The existing `questions` and `chapter_notes` tables are untouched.
- Each row links to a primary `subtopic_id` in its chapter. It stores the complete supplied question, steps, answers, options, grading rules, figure parameters and reopening snapshot together in `payload`.
- Identity is stable and tied to the chapter, blueprint version, case and variant. Content cannot be updated in place. Re-importing identical content inserts nothing; changed content requires a new blueprint version. Existing review/approval status is preserved.
- Source links contain textbook chunk IDs and content hashes only. No textbook or institute question text is added to the stored original questions. Source IDs are historical citations: later re-extraction may replace them without breaking saved questions.
- The old fixture preview still works. `?source=db` explicitly loads database questions. A database error never silently falls back to files.
- Guided mode, independent questions, close-answer treatment, colour rules, figures and local attempt export use the existing renderer. Attempts now include the database question ID and primary subtopic. Reopening uses the saved snapshot and starts a new attempt, preserving the old record.

## Apply and try

The configured anon/service-role REST keys can read/insert rows, **not create SQL tables**. Run this migration as the database owner in Supabase SQL Editor:

`backend/migrations/20261010_interactive_practice_questions.sql`

Then, from this branch with the existing Supabase environment variables:

```sh
# Read-only preparation, including independent answer checks; no paid model call.
python experiments/qb/practice_store/import_questions.py --output /tmp/qx-practice-ready

# Inserts only missing rows; read-back verifies content hashes. Never publishes or deletes.
python experiments/qb/practice_store/import_questions.py --output /tmp/qx-practice-ready --apply

# Isolated preview: does not start the extractor's database sync or other startup jobs.
python -m uvicorn backend.practice_preview:app --host 127.0.0.1 --port 8014
```

Open `/notes/llm-case-pilot.html?source=db&preview=1` through the existing localhost SSH tunnel. Choose a subtopic, then Guided or On your own. The banner explicitly states the delivery source. No frontend key configuration is needed.

Do not run the isolated preview on a public listen address. In-review reads require an enabled preview, a loopback client, a localhost host name and a compatible Origin. Production API reads use the anon key and explicitly select only approved rows. The new table's RLS also limits anon/authenticated readers to approved rows and denies their writes. The service-role key stays on the server.

The standard extractor app includes the read router, but preview is off unless `QX_PRACTICE_PREVIEW=1`. Prefer the isolated preview for owner testing. Do not enable its review read through a public reverse proxy. Anonymous users currently see no new questions because nothing has been approved.

## Taxonomy and source readiness

`chapter3-links.json` records the mapping for each family, variant and relevant conceptual item. Most links use existing subtopics. Two missing skill labels are prepared under existing topics: **Scalar and vector products** and **Relative velocity in a plane**. Existing names/IDs are never renamed. A matching existing label is reused. Both families are labelled `syllabus_extension`; this is not a new verification of any current exam syllabus.

The primary link is the main assessed skill, not every prerequisite. It is author-mapped and pending owner review. Questions can involve several relations. Adding a many-to-many assessed-skill table later is preferable to duplicating question rows if adaptive practice needs secondary skills.

The live content audit found 742 main textbook chunks in 15 chapters; all have summaries and embeddings. There are 285 topics and 698 subtopics. The two motion chapters contain 39 and 66 chunks. Terra's 279 rows are an alternate representation of five chapters already included in the main chunks, not 279 additional unique chunks.

There are still source-quality issues elsewhere: three rotational-motion chunks have conflicting topic/subtopic parents; overlapping manual/textbook topic groups exist; a stored banked-road speed formula in Laws of Motion is missing a square root. None of those rows is changed by this pilot. Extracted formulas are source material, not a trusted formula registry. Knowledge cards with symbol definitions, units, applicability and reasoning links remain the next authoring layer. This delivery batch deliberately reuses the independently checked original questions instead of deriving new questions from unchecked extraction.

The API/table are chapter-independent; the current import mapping and existing two bank files are specific to this chapter. A new chapter still needs original supplied cases and its own checked concept/blueprint mapping. This pilot makes no guarantee of full institute coverage or exam difficulty.

## Validation and limitations

Dry-run packaging independently checks both authoring banks and verifies equality with the actual frontend bank files before compiling presentation plans. All 124 stored identities/snapshots are validated, and every primary subtopic is checked against its chapter. Import output goes outside Git by default recommendation, not into another duplicated bank file.

Validation for this change:

- Seven Python tests: preview access, public filtering, invalid IDs, missing-table errors, whole-chapter skill filters, conflict rejection, idempotency and reuse of an existing skill label.
- Four Node tests, including a real isolated PostgreSQL/PGlite migration test: all 124 rows, rerunnable migration, foreign-chapter/source rejection, immutable content, anonymous/authenticated RLS, status-only updates and citation replacement. This is **not** a live Supabase insertion test.
- Four browser tests using real prepared plans and a mocked API contract: guided wrong answers/hints/close results, independent multi-selection retries, database IDs in records, snapshot reopening, subtopic filtering, phone layout and visible missing-migration errors.
- Existing supplied-case and core regression suites also rerun. Exact totals and live-import state are recorded in `DELIVERY_REPORT.json`.

Reproduce the new tests:

```sh
python experiments/notes_gen/tests/test_interactive_practice_store.py

# Install this validation dependency outside the repository, once.
npm install --prefix /tmp/qx-pglite --cache /tmp/qx-npm-cache @electric-sql/pglite --no-audit --no-fund
QB_PGLITE_DIR=/tmp/qx-pglite/node_modules/@electric-sql/pglite QB_PRACTICE_READY=/tmp/qx-practice-ready node experiments/notes_gen/tests/interactive_practice_store.test.js

QB_CHROMIUM_EXECUTABLE=/usr/bin/chromium QB_KATEX_DIR=/path/to/katex/dist QB_PRACTICE_READY=/tmp/qx-practice-ready python experiments/notes_gen/tests/interactive_practice_browser_check.py
```

Attempts remain in one browser and export locally. Server-side student attempt storage and cross-device progress require the main app's identity/attempt endpoint, which is a separate integration. The browser receives practice answers, so this is not secure graded examination delivery. Human review/approval is still pending. New Muse/embedding calls and costs: **zero**. Codex billing tokens/cost are unavailable, not zero.

## Claude review handover

### Simpler first step (owner correction)

Numerical guided questions now begin with **Match the values**: each variable has a compact value selector, for example launch speed `u = [20 m/s]`, `sin θ = [0.6]`, `cos θ = [0.8]`, acceleration `g = [10 m/s²]`, and time of flight `T = [To find (?)]`. Choices contain only stated givens and the unknown marker; calculated answers are not offered. Students can reuse a value when two givens are equal. Wrong selections allow retries and a worked reveal after two misses. No event-identification questions are added.

This reuses the existing matching walkthrough and colour/formula/calculation steps. The simpler flow is a display adapter: saved plans, hashes, supplied answers and question versions are untouched, including when reopened. Conceptual questions keep their existing decision steps. The database remains unmodified and the live import remains paused.

Review this small storage change rather than recomputing the unchanged bank. Focus on the migration/RLS, the 18 skill mappings and two extension labels, importer conflict safety, exact snapshot delivery, local preview protection and student flow. The bank/specification files and existing production notes are unchanged. Do not approve, migrate, publish or change student records as part of a read-only review.
