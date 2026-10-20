# Q-Extract AI

Question-bank pipeline for NEET / JEE: extract questions from exam papers and NCERT Exemplar PDFs, generate new questions from the NCERT textbook, verify them with an independent solver, and publish them to Supabase linked to the curriculum taxonomy (board → class → subject → chapter → topic → subtopic).

## How the pipeline fits together

```
chapters row (textbook_url, exemplar_questions, exemplar_answers)
        │
        ├── Generate   → AI questions grounded on the chapter textbook (auto-loaded)
        ├── Exemplar   → official exemplar questions + official answers + explanations
        └── Wizard     → questions extracted from scanned papers / PDFs
                │
                ▼
       staged_questions ──► local quality gate (free) ──► Gemini batch verification
                │                                              │
                │◄──────── auto-fix / human review ◄───────────┘ (failures)
                ▼
      questions (production) + question_subtopics
```

Every path links questions to a subtopic of the chapter through one shared resolver (`backend/services/taxonomy_resolver.py`), so no question is promoted with a missing or invented subtopic.

## Features

| Area | What it does |
|---|---|
| **Generation Studio** | Pick a chapter; its textbook is read from `chapters.textbook_url` (Google Drive links supported) with no pasting required. Choose the target exam (NEET, JEE Main, JEE Advanced, Board, Mixed), question type, and difficulty from 1 to 5. Only the textbook sections relevant to the requested subtopics are sent to the model. |
| **Blueprint planning** | A matrix of topic × type × difficulty slots, which you review before generation runs in the background. |
| **NCERT Exemplar import** | One click per chapter. Pages are rendered to images and Gemini Flash-Lite extracts every question plus figure boxes; figures are cropped with the existing cropper and attached. Official answers are matched, including answers that continue in neighbouring chapters' answer files. Explanations are written to reach the official answer and subtopics are linked. **No Gemini verification**: questions passing the free local checks are staged as verified, and anything doubtful is parked for review. |
| **Verification** | Local structural checks first (0 tokens). Survivors go to the Gemini Batch API in grouped, compact requests that return a schema-constrained verdict. Token usage is logged to Analytics. |
| **Review queue** | Subtopic, exemplar, difficulty (L1-L5) and rigor-flag badges on each question, plus the item's design (archetype, concepts, distractor traps). Queue actions (fetch, verify, promote all) are separated from selection actions (approve, auto-fix, resend, link subtopics, promote, delete). |
| **Settings → Models** | One place to choose the model (and fallback) for every task. The header model chip switches the main ones before a run. |
| **Extraction Wizard** | HITL extraction from page images. Export auto-links each question to a subtopic of the selected chapter. |
| **YouTube Ingest / Embedding Studio** | Video topic localisation and pgvector embeddings for textbook chunks and questions. |

## Question quality engine

Generated items are held to an explicit standard (`backend/services/item_writing.py`), not just a JSON format:

1. **Rigor ladder.** `difficulty_level` is a contract. L1 is recall only; L3 (NEET) needs two or more linked ideas or reasoning steps; L4 and L5 add multi-concept integration and non-standard models. Recall stems ("What is the SI unit of…", "Define…", "…is called") are banned above L1. When you pick a difficulty, the prompt pins it instead of letting the model "vary" it downward.
2. **Archetypes and distractor rules.** The prompt covers these item types: statement analysis, assertion-reason, graph/table reading, proportional reasoning, limiting case, misconception diagnosis and others. Every wrong option must model one named student error. Options are parallel, and "all/none of the above" is never used.
3. **Design first.** Each item starts with a short `design` block (archetype, concepts, steps, traps), so the model plans depth before writing. Reviewers see it on the card.
4. **Style anchors and anti-repetition** (`bank_context.py`). The chapter's hardest relevant NCERT Exemplar items are shown as calibration, together with the concepts the bank already covers heavily. This costs about 400 prompt tokens and is cached per chapter.
5. **Zero-token rigor gate.** Recall stems, give-away keys, catch-all options and thin designs are detected locally. Only those items get one rewrite, sent in the same conversation so the provider's prompt cache covers the prefix. Anything still flagged is stored in `quality_flags` for review. Set `GEN_RIGOR_UPGRADE=0` to turn the rewrite off.

## Publication gate

A question reaches students only through these checks (details: SadhanaPath backend `docs/assessment/grading_reliability.md`):

1. **Lint before verification** (`question_quality.py`): structure, plus corrupted markup. That is a tab, backspace or form feed left by JSON escaping of `\text`, `\beta` or `\frac`; unbalanced braces, `$`, `\( \)` or `\left`/`\right`; or double-escaped commands. Option labels such as "(A)" inside option text are also blocked. Notation style is never checked.
2. **Verification is the gate.** The existing answer-key auditor (`verification_batch_service`) already solves each question and compares it with the key. When it passes an MCQ or true/false AND the answer it derived names the key (letter or option text, checked locally), the verdict is stored as `verification_data.key_verification`, tied to a fingerprint of the stem, options and key it saw. No additional model is called. The *Blind check* (`POST /api/generation/blind-check`, `blind_check.py`, Settings → Models → *Blind solve*) still exists but is **optional**; nothing requires it.
3. **Promotion** requires a `key_verification` for the current content (or an optional agreeing blind check). Failed, missing, stale (stem, options or key edited after the verdict) or key-contradicting verification keeps the question out unless a named reviewer overrides it with a reason (the *Save & Approve* dialog asks; plain, bulk and quick approvals never override). Questions verified before this change carry no fingerprint and need re-verification or a reviewer decision.
4. **Database check:** promotion runs SQL `question_content_issues` on the exact row it will insert (after LaTeX normalisation) and publishes nothing if that check is unavailable. A trigger on `questions` applies the same rules to every other writer, and quarantines anything that fails.
5. **Tied to the content:** the published row carries `content_sha256` (`db_content_sha256`: stem, the set of options, the key) on its `key_verification`. The database recomputes it (migration 20261022090000), so a later change to any of those takes the question out of circulation until it is verified again. A reviewer override is recorded in the database through `approve_question_key`, with the reviewer's name.

The pipeline needs the **server key** (`SUPABASE_SERVICE_ROLE_KEY` in `backend/.env`): public clients cannot write question tables once SadhanaPath migration `20261020090000` is applied.

`scripts/blind_check_live_eval.py --env-file backend/.env` runs the blind check against the real provider on original synthetic questions (wrong keys, numeric options, LaTeX, true/false, no correct option, shuffles), with no database. Tests (`pytest backend/tests`) cannot reach any remote host; see `backend/tests/isolation.py`.

Review-form edits to options or the key are copied into `question_data`, which is what gets published. A key that names no option is refused. The Wizard export writes one text key and stores LaTeX as written.

## Models per task

`backend/services/model_registry.py` defines every task: generation, planning, taxonomy, exemplar conversion, auto-fix, subtopic linking, verification, paper extraction, exemplar reading and video topic detection. Each has a default and a fallback. Choices made in **Settings → Models** or the header chip are saved to `backend/model_settings.json` (gitignored). A model is resolved in this order: per-request choice, then saved setting, then `<TASK>_MODEL` env var (`VERIFIER_MODEL` and `EXEMPLAR_MODEL` still work), then the built-in default. API: `GET/PUT /api/settings/models`, `POST /api/settings/models/reset`.

## Using the app

- **Overview** (home) shows the pipeline (awaiting verification → needs attention → verified → production), quick starts, the models in use, and 7-day token usage.
- **Navigation:** the sidebar is grouped by job (Create, Review, Sources, Insights). Collapse it with `[`; on phones it becomes a drawer.
- **Keyboard:** `Ctrl/⌘ K` opens the command palette; `G` then a letter jumps to a page (`G G` Generate, `G R` Review, `G B` Question bank, `G S` Settings…); `Shift T` toggles the theme; `?` lists every shortcut.
- **Theme:** light, dark, or match system (Settings → Preferences), applied before first paint.

## Setup

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp .env.example backend/.env        # fill in Supabase + provider keys
uvicorn backend.main:app --reload --port 8000
# open http://localhost:8000
```

The frontend is static (`frontend/`) and is served by the same FastAPI app.

## Verification cost controls

Old verifier input was ~1.4k tokens of system prompt plus pretty-printed JSON for **every** question, followed by a written `<scratchpad>` on output. The verifier now:

1. **Checks locally first.** `question_quality.py` repairs mechanical issues: letter answers, True/False casing, unicode math. It also rejects structural defects (missing options, answer not among options, broken match pairs, unbalanced `$`) before any tokens are spent. Rejected questions go to the cheap auto-fix path.
2. **Groups questions.** `VERIFIER_GROUP_SIZE` questions share one request, so the compact system instruction is paid once per group.
3. **Sends compact text.** No JSON indentation, no duplicated options, no keywords/section metadata.
4. **Returns a short structured verdict.** JSON schema output (`ok`, `ans`, `cat`, `fix`) replaces the written scratchpad. Internal reasoning can optionally be capped with `VERIFIER_THINKING_LEVEL` / `VERIFIER_THINKING_BUDGET`.
5. **Verifies only what you select.** With questions selected in Review, *Submit Batch Verification* verifies only those.

On a representative MCQ this cuts verifier input by about 90% per question. Real per-batch usage appears in Analytics as `Batch Verification (N questions)`.

## Key API endpoints

| Method | Path | Purpose |
|---|---|---|
| GET/PUT | `/api/settings/models` | Model per task (Settings → Models) |
| GET | `/api/overview` | Home dashboard: pipeline counts, 7-day token usage, models in use |
| GET | `/api/chapters/{id}/sources` | Textbook/exemplar links and processing status for a chapter |
| POST | `/api/exemplar/import` · GET `/api/exemplar/status/{job}` | Background NCERT Exemplar import |
| POST | `/api/generation/generate` | Direct generation (`exam_target`, `difficulty_level`, `question_type`, ...) |
| POST | `/api/generation/plan` · `/execute-plan` | Blueprint planning and background execution |
| POST | `/api/generation/extract-taxonomy` · `/save-taxonomy` | Topic/subtopic extraction from the full chapter textbook |
| POST | `/api/generation/submit-batch` · GET `/poll-batches` | Batch verification (optional `question_ids` / `session_id`) |
| POST | `/api/generation/relink-subtopics` | Re-link staged questions to subtopics |
| POST | `/api/generation/promote-to-production` | Promote verified questions (fills `question_subtopics`) |
| POST | `/api/supabase/export` | Wizard export (`chapter_id` enables subtopic auto-linking) |

See `Q_PROJECT_CONTEXT.md` for schemas and data-flow details.

## Question types

The app serves `mcq` (single correct), `theory` (short typed/spoken answer), `tof` and `mtf`. Exemplar items are converted to fit them, with the official answer as ground truth:

| Exemplar item | Becomes | Verification |
|---|---|---|
| MCQ-I | `mcq` as extracted | none (official key) |
| MCQ-II (multiple correct) | `mcq` in NEET statement format, e.g. "(i) and (iii) only" (deterministic) | none |
| Short conceptual answer | `theory` with a concise, speakable model answer | Gemini (grouped) |
| Numerical | one self-contained `mcq` per computed part: official value plus 3 mistake-based distractors | Gemini (grouped) |
| Long answer / derivation | 2-4 atomic items: `theory`, `tof`, `mtf` and an `mcq` on the final result | Gemini (grouped) |

Converted items are numbered `<original>-<n>` (e.g. `3.25-1`) and keep `derived_from`.

## Tests

The standalone, free ExamSIDE crawler lives in
[`webscraping/examside/`](webscraping/examside/README.md). It targets one CSV at
`data/examside_questions.csv` and has its own queue, validation tools and setup.
Live Python access and complete sample-paper comparisons now work. The all-exam
CSV contains 128,277 rows across 26 exam categories. The pass and retry finished,
but 190 source URLs return HTTP 404; full-site coverage remains qualified. See
[data/examside_questions.audit.md](data/examside_questions.audit.md) for measured
coverage and unresolved source answers.

```bash
pytest backend/tests -q
```

Four legacy tests need a live Supabase project and fail offline. All other tests run offline, with models and database mocked.

## Repository layout

```
backend/
  main.py                      FastAPI app, HITL extraction, Supabase export
  routers/                     generation, exemplar, youtube, video_ingest, embedding
  services/
    chapter_sources.py         chapter → textbook/exemplar PDFs, relevant-section selection
    exemplar_service.py        NCERT Exemplar extraction, cross-chapter answer matching
    taxonomy_resolver.py       subtopic keys, resolution, LLM/lexical classification
    question_quality.py        zero-token repair + lint gate
    llm_generation_service.py  generation, blueprints, taxonomy extraction, auto-fix
    verification_batch_service.py  grouped Gemini batch verification, promotion
  tests/
frontend/                      static SPA (index.html, app.js, styles.css)
scripts/                       standalone diagnostics
```
