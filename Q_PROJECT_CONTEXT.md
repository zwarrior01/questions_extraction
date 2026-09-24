# PROJECT CONTEXT: Q-Extract AI (`question_extract`)

---

## 1. WHAT THIS PROJECT IS

**Q-Extract AI (`question_extract`)** is an educational content ingestion, question synthesis, and automated quality assurance platform designed for competitive STEM examinations (such as NEET and JEE Main/Advanced in India). It serves curriculum architects, subject-matter experts, and downstream student assessment platforms by producing two core capabilities:
1. **High-Fidelity Document Extraction**: Digitizes scanned physical exam papers, PDFs, and answer keys using multimodal LLMs, stitching multi-page broken stems, standardizing mathematical formulas into LaTeX (`$...$` / `\(...\)`), and cropping figure/diagram bounding boxes for cloud storage.
2. **End-to-End AI Generation & QA Verification Pipeline**: Synthesizes original questions across multiple question types (`mcq`, `theory`, `tof`, `mtf`) guided by 3-Tier source constraints (Textbook Truth, PYQ Style Standards, and Cognitive Traps), subjects them to an independent first-principles verification solver, manages automated multi-attempt repair cycles, and promotes verified questions into the production database.

---

## 2. ARCHITECTURE OVERVIEW

### Hybrid Persistence Architecture

The system utilizes two distinct database layers:

```
+-------------------------------------------------------------------------+
|                              FRONTEND SPA                               |
|        (HITL Extraction Wizard, AI Generation Studio, Review UI)        |
+--------------------+--------------------------------+-------------------+
                     |                                |
                     v                                v
+------------------------------------+  +---------------------------------+
|        LOCAL SQLITE DATABASE       |  |      SUPABASE CLOUD (PGSQL)     |
|      (`backend/questions.db`)      |  |  (Relational Taxonomy & Staging)|
+------------------------------------+  +---------------------------------+
| - Offline & local extraction state |  | - Curriculum Taxonomy Hierarchy |
| - Step-by-step wizard checkpoints  |  | - `staged_questions` & sessions |
| - Local uploaded file tracking     |  | - Asynchronous verification locks|
| - API token telemetry logs         |  | - Production `questions` bank   |
+------------------------------------+  +---------------------------------+
```

1. **Local SQLite (`backend/questions.db`)**:
   - Manages interactive Human-in-the-Loop (HITL) extraction sessions, uploaded file references, bounding-box crops, and local draft edits.
   - Logs token usage telemetry for analytics and provides an offline fallback when cloud connectivity is unavailable.
   - Synchronizes bidirectionally with Supabase staging on startup and demand.
2. **Supabase Cloud (PostgreSQL & Storage)**:
   - Stores the master hierarchical curriculum taxonomy (`boards` → `classes` → `subjects` → `chapters` → `topics` → `subtopics`).
   - Powers the asynchronous staging state machine (`staged_questions`, `staged_sessions`) and distributed batch verification locks.
   - Houses the public production question bank (`questions`) and cloud media storage (`question-media` bucket).

---

### The Five Pipeline Stages

```
   [1. Ingestion]  -->  [2. Generation]  -->  [3. Verification]
(PDFs, PYQs, Text)     (Meta/Muse LLM)       (Gemini GenAI QA)
                                                     |
                                                     v
   [5. Promotion]  <------------------------  [4. Staging]
(Live 'questions')    (Verified & Approved)   (staged_questions)
```

| Pipeline Stage | Primary File Path | Responsibility Summary |
|---|---|---|
| **1. Source Ingestion** | `backend/services/extractor.py`<br>`backend/services/llm_generation_service.py`<br>`backend/services/cropper.py` | Ingests exam page images, answer key tables, and 3-Tier reference documents (Textbooks, PYQs, notes). Extracts text via `pypdf`, crops diagram bounding boxes, and uploads media to Supabase Storage. |
| **2. Question Generation** | `backend/services/llm_generation_service.py`<br>`backend/routers/generation.py` | Synthesizes original questions across MCQ, Theory, TOF, and MTF formats using Meta/Muse LLMs (`muse-spark-1.3-contributor`). Dynamically classifies subtopics, assigns difficulty levels (1–5), and tags micro-diagnostic keywords. |
| **3. Answer Verification** | `backend/services/verification_batch_service.py`<br>`backend/routers/generation.py` | Acts as an independent First-Principles Solver using Google GenAI (`gemini-3.6-flash`). Solves questions blindly in a `<scratchpad>`, checks scientific correctness, validates LaTeX math formatting, and evaluates distractor plausibility. |
| **4. Staging & Review** | `backend/database.py`<br>`backend/services/supabase_service.py` | Persists pre-production drafts in `staged_questions`. Manages automated retry loops (up to 2 attempts), flags persistently failing items for human review, and synchronizes state between SQLite and Supabase. |
| **5. Production Promotion** | `backend/services/verification_batch_service.py`<br>`backend/routers/generation.py` | Normalizes Unicode math to standard delimited LaTeX, transforms staging schemas to production mobile app schemas, inserts rows into production `questions`, and marks staged rows as promoted. |

---

### Asynchronous & Background Job Patterns

1. **Google GenAI Asynchronous Batch Verification State Machine**:
   - **Files**: `backend/services/verification_batch_service.py` (`submit_verification_batch`, `poll_and_process_batches`), `backend/routers/generation.py` (`/submit-batch`, `/poll-batches`)
   - **Mechanism**: Serializes unverified staged questions into a `.jsonl` batch, uploads it to Google GenAI Files API, and creates a batch job via `client_genai.batches.create()`. Locks corresponding rows in `staged_questions` with `verification_batch_id` and records a session in `staged_sessions` with status `"polling"`. An external cron endpoint (`GET /api/generation/poll-batches`) checks `client_genai.batches.get()`, downloads output files upon completion, parses verdicts, updates question verification state, and releases batch locks.
2. **Background Curriculum Blueprint Execution**:
   - **Files**: `backend/routers/generation.py` (`/execute-plan`), `backend/services/llm_generation_service.py` (`execute_curriculum_blueprint`)
   - **Mechanism**: Accepts an approved multi-slot curriculum matrix and dispatches execution to FastAPI `BackgroundTasks`. The background worker flattens, sorts, and groups targets into chunks of up to 15 questions per LLM call to prevent gateway timeouts (502s) and automatically stages generated items into Supabase.
3. **Background Multi-Page Extraction Worker**:
   - **Files**: `backend/main.py` (`run_background_extraction_task`, `/api/hitl/session/start-background`, `/api/hitl/session/{session_id}/resume-background`)
   - **Mechanism**: Dispatches long-running vision OCR across multi-page exam documents using FastAPI `BackgroundTasks`. Tracks real-time page progress in memory (`active_background_jobs`) and mirrors state to SQLite `extraction_sessions` for crash resilience and resumption.

---

## 3. FULL CURRENT DATABASE SCHEMA

### A. Local SQLite Schema (`backend/questions.db`)

#### 1. `questions`
```sql
CREATE TABLE questions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    paper_title TEXT,
    question_number TEXT,
    question_type TEXT DEFAULT 'mcq',          -- 'mcq', 'theory', 'tof', 'mtf', 'subjective'
    question_text TEXT NOT NULL,
    explanation TEXT,                          -- Plaintext string or JSON-serialized object
    answer_key TEXT,
    source_page TEXT,
    has_figure INTEGER DEFAULT 0,
    figure_url TEXT,
    figure_box TEXT,                           -- JSON array: [ymin, xmin, ymax, xmax] (0..1000)
    subject TEXT DEFAULT 'General',
    subtopic_id TEXT,                          -- UUID string referencing Supabase subtopics.id
    session_id TEXT,                           -- Extraction or generation session UUID
    page_number TEXT,
    export_status TEXT DEFAULT 'pending',      -- 'pending', 'exported', 'failed'
    export_error TEXT DEFAULT NULL,
    export_batch TEXT DEFAULT NULL,
    is_incomplete INTEGER DEFAULT 0,
    is_continuation INTEGER DEFAULT 0,
    predicted_answer TEXT DEFAULT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

#### 2. `options`
```sql
CREATE TABLE options (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    question_id INTEGER NOT NULL,
    option_label TEXT NOT NULL,                -- 'A', 'B', 'C', 'D' (or '1', '2', '3', '4')
    option_text TEXT NOT NULL,
    FOREIGN KEY (question_id) REFERENCES questions (id) ON DELETE CASCADE
);
```

#### 3. `extractions`
```sql
CREATE TABLE extractions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    paper_title TEXT,
    status TEXT,
    question_count INTEGER,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

#### 4. `token_usage`
```sql
CREATE TABLE token_usage (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    timestamp TEXT,
    action TEXT,
    model_name TEXT,
    items_count INTEGER,
    prompt_tokens INTEGER,
    output_tokens INTEGER,
    total_tokens INTEGER
);
```

#### 5. `extraction_sessions`
```sql
CREATE TABLE extraction_sessions (
    session_id TEXT PRIMARY KEY,
    paper_title TEXT,
    model_name TEXT,
    answer_mode TEXT,
    page_order TEXT,                           -- JSON array of page indices
    confirmed_key_map TEXT,                    -- JSON object: {"1": "A", "2": "C"}
    sections TEXT,                             -- JSON array of section definitions
    current_page_idx INTEGER DEFAULT 0,
    batch_size INTEGER DEFAULT 1,
    is_automatic INTEGER DEFAULT 0,
    page_files TEXT DEFAULT NULL,              -- JSON array of uploaded file URLs
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

---

### B. Supabase Cloud Schema (PostgreSQL)

#### 1. Curriculum Taxonomy Hierarchy
```sql
CREATE TABLE public.boards (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    name TEXT NOT NULL,
    created_at TIMESTAMPTZ DEFAULT now()
);

CREATE TABLE public.classes (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    name TEXT NOT NULL,
    created_at TIMESTAMPTZ DEFAULT now()
);

CREATE TABLE public.subjects (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    name TEXT NOT NULL,
    board_id UUID REFERENCES public.boards(id) ON DELETE CASCADE,
    class_id UUID REFERENCES public.classes(id) ON DELETE CASCADE,
    created_at TIMESTAMPTZ DEFAULT now()
);

CREATE TABLE public.chapters (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    name TEXT NOT NULL,
    subject_id UUID REFERENCES public.subjects(id) ON DELETE CASCADE,
    sequence_order INTEGER DEFAULT 0,
    created_at TIMESTAMPTZ DEFAULT now()
);

CREATE TABLE public.topics (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    name TEXT NOT NULL,
    chapter_id UUID REFERENCES public.chapters(id) ON DELETE CASCADE,
    created_at TIMESTAMPTZ DEFAULT now()
);

CREATE TABLE public.subtopics (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    name TEXT NOT NULL,
    topic_id UUID REFERENCES public.topics(id) ON DELETE CASCADE,
    focus_concepts JSONB DEFAULT '[]'::jsonb,
    created_at TIMESTAMPTZ DEFAULT now()
);
```

#### 2. Staging & Tracking Tables
```sql
CREATE TABLE public.staged_sessions (
    session_id TEXT PRIMARY KEY,
    session_data JSONB NOT NULL,
    created_at TIMESTAMPTZ DEFAULT now()
);

CREATE TABLE public.staged_questions (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    session_id TEXT NOT NULL,
    question_number TEXT,
    page_number TEXT,
    question_data JSONB NOT NULL,
    verified BOOLEAN DEFAULT NULL,             -- NULL = Pending, TRUE = Passed, FALSE = Failed
    verification_batch_id TEXT DEFAULT NULL,   -- Active lock ID during batch verification
    verification_data JSONB DEFAULT '{
        "remarks": null,
        "regeneration_attempts": 0,
        "needs_human_review": false,
        "history": []
    }'::jsonb,
    sources JSONB DEFAULT '[]'::jsonb,
    created_at TIMESTAMPTZ DEFAULT now()
);
```

#### 3. Production Table
```sql
CREATE TABLE public.questions (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    question_text TEXT NOT NULL,
    question_type TEXT NOT NULL DEFAULT 'mcq', -- 'mcq', 'theory', 'tof', 'mtf'
    correct_answer TEXT,
    question_data JSONB NOT NULL,
    subtopic_id UUID REFERENCES public.subtopics(id) ON DELETE SET NULL,
    batch TEXT,
    media_url TEXT,
    is_ai_generated BOOLEAN DEFAULT TRUE,
    explanation JSONB,
    verified BOOLEAN DEFAULT TRUE,
    verification_data JSONB,
    sources JSONB DEFAULT '[]'::jsonb,
    required_keywords JSONB DEFAULT '[]'::jsonb,
    difficulty_level INTEGER DEFAULT 3,
    section_label TEXT,
    section_index INTEGER DEFAULT 0,
    created_at TIMESTAMPTZ DEFAULT now()
);
```

---

### Taxonomy Foreign Key Confirmation

`subtopic_id` on the `questions` table links all the way up the relational chain to `subjects`, `classes`, and `boards`:

```
questions.subtopic_id 
       │
       ▼
subtopics (id) ────► topic_id 
                         │
                         ▼
                     topics (id) ────► chapter_id 
                                           │
                                           ▼
                                       chapters (id) ────► subject_id 
                                                               │
                                                               ▼
                                                           subjects (id) ───┬─► board_id ──► boards(id)
                                                                            └─► class_id ──► classes(id)
```

---

### JSON Structure Specifications

#### 1. `question_data` by `question_type`

##### Multiple Choice Question (`mcq`)
```json
{
  "options": [
    "\\( \\sin^{-1}(n_2 / n_1) \\)",
    "\\( \\sin^{-1}(n_1 / n_2) \\)",
    "\\( \\cos^{-1}(n_2 / n_1) \\)",
    "\\( \\tan^{-1}(n_2 / n_1) \\)"
  ],
  "correct_answer": "\\( \\sin^{-1}(n_2 / n_1) \\)"
}
```

##### Theory / Subjective (`theory`)
```json
{
  "correct_answer": "Complete theoretical derivation, step-by-step mathematical proof, and final equation."
}
```

##### True / False (`tof`)
```json
{
  "correct_answer": "True"
}
```

##### Match the Following (`mtf`)
*In `staged_questions.question_data` (Generation & Staging Schema):*
```json
{
  "left_column": [
    {"id": "1", "text": "Brewster's Law"},
    {"id": "2", "text": "Malus's Law"}
  ],
  "right_column": [
    {"id": "A", "text": "\\( \\mu = \\tan(i_p) \\)"},
    {"id": "B", "text": "\\( I = I_0 \\cos^2(\\theta) \\)"}
  ],
  "correct_pairs": [
    {"left_id": "1", "right_id": "A"},
    {"left_id": "2", "right_id": "B"}
  ],
  "options": [
    "1-A, 2-B",
    "1-B, 2-A"
  ],
  "correct_answer": "1-A, 2-B"
}
```

*In `questions.question_data` (Production Schema mapped during promotion):*
```json
{
  "column_a": [
    {"id": "1", "text": "Brewster's Law"},
    {"id": "2", "text": "Malus's Law"}
  ],
  "column_b": [
    {"id": "A", "text": "\\( \\mu = \\tan(i_p) \\)"},
    {"id": "B", "text": "\\( I = I_0 \\cos^2(\\theta) \\)"}
  ],
  "correct_matches": {
    "1": "A",
    "2": "B"
  },
  "options": [
    "1-A, 2-B",
    "1-B, 2-A"
  ],
  "correct_answer": "1-A, 2-B"
}
```

---

#### 2. `explanation` JSON Schema
```json
{
  "summary": "Applying Snell's Law at the interface gives the critical angle condition.",
  "definition": "Total internal reflection occurs when the angle of incidence in a denser medium exceeds the critical angle.",
  "steps": [
    {
      "step_number": 1,
      "title": "State Snell's Law",
      "text": "By Snell's Law, \\( n_1 \\sin(\\theta_c) = n_2 \\sin(90^\\circ) \\)."
    },
    {
      "step_number": 2,
      "title": "Solve for Critical Angle",
      "text": "Since \\( \\sin(90^\\circ) = 1 \\), we have \\( \\theta_c = \\sin^{-1}(n_2 / n_1) \\)."
    }
  ],
  "common_mistake": "Inverting the refractive index ratio, resulting in an undefined arcsin argument."
}
```

---

#### 3. `sources` JSON Schema
```json
[
  {
    "cache_id": "mcache_textbook_a1b2c3d4e5f60718",
    "type": "textbook",
    "title": "NCERT Class 12 Physics - Ray Optics and Optical Instruments",
    "url": "https://ncert.nic.in/textbook/pdf/leph201.pdf"
  },
  {
    "cache_id": "mcache_open_source_qa_9f8e7d6c5b4a3210",
    "type": "open_source_qa",
    "title": "JEE Main 2024 Past Year Questions - Optics",
    "url": "https://example.com/pyq/jee_2024_optics.pdf"
  },
  {
    "cache_id": "mcache_private_reference_1122334455667788",
    "type": "private_reference",
    "title": "Advanced Optics Problem Solving Traps",
    "url": "https://example.com/notes/optics_traps.pdf"
  }
]
```

---

## 4. KEY ENTRY POINTS & API ROUTES

### Primary Endpoints Map

| Method | Endpoint Path | One-Line Purpose |
|---|---|---|
| `POST` | `/api/generation/generate` | Synthesizes questions via Meta AI using 3-Tier source caching, dynamic subtopic mapping, and auto-staging to Supabase. |
| `POST` | `/api/generation/plan` | Generates a balanced curriculum blueprint matrix distributing target questions across topics, types, and difficulty levels. |
| `POST` | `/api/generation/execute-plan` | Asynchronously executes a curriculum blueprint in background chunks of ≤15 questions per LLM call. |
| `POST` | `/api/generation/extract-taxonomy`| Extracts canonical Topics and Subtopics with micro-concepts from textbook reference text using Meta AI. |
| `POST` | `/api/generation/save-taxonomy` | Persists approved Topics and Subtopics directly into Supabase `topics` and `subtopics` tables. |
| `POST` | `/api/generation/submit-batch` | Submits all pending unverified staged questions to Google GenAI Batch API with verification locks. |
| `GET` | `/api/generation/poll-batches` | Polls active Google GenAI verification batches, parses verdicts, and updates staged questions (cron entry point). |
| `POST` | `/api/generation/process-corrections`| Automated loop that regenerates failed staged questions injecting the QA verifier critique as strict constraints. |
| `POST` | `/api/generation/human-correct` | Human-directed regeneration endpoint applying custom reviewer guidance while enforcing retry attempt caps. |
| `POST` | `/api/generation/auto-fix-bulk` | Bulk auto-fixes flagged staged questions using Meta AI based on itemized verifier feedback. |
| `GET` | `/api/generation/staged-questions`| Fetches staged questions from Supabase with status filtering (`all`, `verified`, `failed`, `unverified`). |
| `GET` | `/api/generation/manual-review` | Retrieves questions locked for human review (`needs_human_review = True`). |
| `PUT` | `/api/generation/staged-questions/{id}` | Updates an individual staged question or approves it directly with human reviewer remarks. |
| `POST` | `/api/generation/promote-to-production`| Promotes verified and approved staged questions to the live production `questions` table. |
| `POST` | `/api/hitl/extract-page` | Wizard endpoint performing vision extraction and LaTeX formatting for exam page images. |
| `POST` | `/api/hitl/extract-key` | Wizard endpoint extracting structured answer keys from answer key images or text. |
| `POST` | `/api/hitl/session/start-background` | Initiates background sequential multi-page extraction for large exam papers. |
| `POST` | `/api/supabase/export` | Direct manual export endpoint pushing edited questions from the wizard UI to Supabase production. |

---

### Function Signature: `promote_verified_questions()`

- **File Location**: `backend/services/verification_batch_service.py` (lines 801–981)
- **Signature**:
  ```python
  def promote_verified_questions(
      question_ids: Optional[List[str]] = None
  ) -> Dict[str, Any]:
      """
      Promotes verified and approved AI-generated questions from staged_questions into the production
      `questions` table. Applies Unicode->LaTeX normalization, delimiter checks, and backslash escaping.
      Uses Python-side JSONB filtering to safely check needs_human_review and promoted_to_production.
      """
  ```

---

## 5. KNOWN CONSTRAINTS & GOTCHAS

### A. Document & PDF Assumptions (Critical for New Source Types)

The codebase currently assumes source material is a static document or page-based image:
1. **Document Cache Detection (`backend/services/llm_generation_service.py`)**:
   - `MetaCacheManager.upload_and_cache_source()` explicitly checks `url.lower().endswith(".pdf")` or magic bytes `b"%PDF"` and invokes `pypdf.PdfReader`.
   - Non-PDF URLs are fetched as raw text strings. There are **no handlers** for video streams, audio files, YouTube/Vimeo URLs, SRT/VTT subtitle tracks, or timestamped transcripts.
2. **Page & Coordinate Assumptions**:
   - Extraction (`extractor.py`, `cropper.py`, `main.py`) expects page images and 2D spatial bounding boxes `[ymin, xmin, ymax, xmax]` in pixel coordinates.
   - Tables (`staged_questions`, `questions`, `extraction_sessions`) contain dedicated columns named `page_number`, `source_page`, `page_files`, and `page_order`.
   - *For Video / Non-PDF Sources*: Source tracking must be generalized beyond `page_number` to include temporal parameters (`timestamp_start`, `timestamp_end`, `video_id`, `video_url`, `segment_id`).

---

### B. Batch Verification State Machine (current behaviour)

1. **Local gate before Gemini**: `submit_verification_batch()` runs `question_quality.prepare_for_verification()` on every pending row. Mechanical issues are repaired in place; structural defects mark the row failed with `[LOCAL_CHECK]` remarks without spending tokens.
2. **Grouped requests**: rows are packed `VERIFIER_GROUP_SIZE` per request (`key` = `g0`, `g1`, ...). The group → ordered staged-id mapping is stored in `staged_sessions.session_data.groups` (`format: "grouped_v2"`). Legacy one-question batches (`custom_id` = staged id) are still parsed.
3. **Verdicts**: schema-constrained JSON `[{id, ok, ans, cat, fix}]`. Missing verdicts release the lock (`verification_batch_id = NULL`) so the question is retried rather than failed.
4. **History preserved on pass**: `apply_verification_result()` keeps `history` and `regeneration_attempts` when a question passes (previously wiped).
5. **Attempt cap**: each failure (local or Gemini) increments `regeneration_attempts`; at 2 the row is parked with `needs_human_review = True`. Automated fix endpoints skip parked rows until a human approves/edits them.
6. **Promotion**: invalid or fake subtopic ids are re-resolved against the question's `chapter_id` taxonomy; `question_subtopics` is filled with the primary and secondary subtopics; exemplar rows are promoted with `is_ai_generated = false`.

### C. Subtopic linking

All pipelines tag questions with short catalog keys (`S1`, `S2`, ...) instead of UUIDs; `taxonomy_resolver.resolve_subtopic_id()` maps keys, UUIDs, truncated UUIDs and (fuzzy) names back to real ids. Unresolvable values stay `NULL` (surfaced as "No subtopic" in Review, fixable with *Link Subtopics*); they are never defaulted to the chapter's first subtopic.

### D. NCERT Exemplar answers across chapter files

Answer PDFs are split arbitrarily between chapters. Each answer entry is tagged with the chapter heading in force when printed; entries before a file's first heading inherit the previous file's last heading. Prefixed numbers (`3.12`) decide membership directly. Neighbouring chapters' answer files are fetched only when answers are still missing, and all Gemini PDF extractions are cached per file under `backend/data/exemplar_cache/`.
