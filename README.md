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
| **Review & Format** | Subtopic and exemplar badges on each question. Actions: *Link Subtopics*, approve, auto-fix, resend with guidance, promote. |
| **Extraction Wizard** | HITL extraction from page images. Export auto-links each question to a subtopic of the selected chapter. |
| **YouTube Ingest / Embedding Studio** | Video topic localisation and pgvector embeddings for textbook chunks and questions. |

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
