# Database readiness: UM originals (80) and PYQs (86), 2026-10-16

Checked against the two loaders in `backend/services/`: `supabase_service.insert_questions` and the promotion
path in `verification_batch_service.py` (staged_questions -> questions), and against the app's reader
(`SadhanaPath/lib/core/assessment/assessment_question.dart`). Nothing has been loaded.

## Fields the loader writes, and what we have

| `questions` column | What the app/loader expects | Originals (80) | PYQs (86) |
|---|---|---|---|
| `question_type` | `mcq`, `tof`, `fib`, `mtf`, `theory` only | 48 fit `mcq` (single-answer MCQ, assertion-reason, statements, match-list). **32 do not fit**: 11 multi-correct, 21 numerical/integer | 62 fit `mcq`. **24 do not fit**: 12 multi-correct, 12 numerical |
| `question_text` | text, LaTeX in `$...$` (app parser supports it) | have; 14 stems hold a literal `\n` to turn into real line breaks | have; 3 NEET stems use `·` as the decimal point, 2 use Unicode superscripts: normalise (`normalize_latex` in the promotion path) |
| `question_data.options` / `correct_answer` | list of option strings + the correct option's text | have (key index -> text) | have; NEET keys are option numbers 1-4, JEE letters: map to text |
| `correct_answer` | correct option text | derivable | derivable |
| `explanation` | `{summary, definition, steps: [{step_number, title, text}], common_mistake}` | **partial**: one plain `solution` paragraph each; no definition, steps or common mistake | **partial**: agents' working notes only (JEE Main: one-line key checks); needs writing |
| `subtopic_id` (+ `question_subtopics`) | DB subtopic UUID | **missing**: topic key only; the PYQ config rules can assign subtopics | have (rule-based, `subtopic.basis` says which rule) |
| `difficulty_level` | integer 1-5 | have (L1-L5) | **missing** |
| `required_keywords` | list of snake_case concepts | **missing** (a `skill` phrase only) | **missing** (a `skill` phrase only) |
| `media_url` | public image URL | have for all 7 figures (Storage) | 4 crops from official papers not uploaded (reuse rights pending) |
| `batch` | free text; groups a load (`exemplar`, `batch_1`, ...) | to choose, e.g. `claude_um_v1` | to choose, e.g. `pyq_um_v1` |
| `is_ai_generated` | bool | true | false |
| `sources` | list of `{type, title, url, ...}` | to build (original; Exemplar used for coverage only) | have the data (paper URL, key URL, exam/year/Q) |
| `verified`, `verification_data` | bool; `{status, history, remarks, needs_human_review, ...}` | buildable from check.py/check2.py, blind solves, similarity | buildable from answer status, solves, flags; `needs_human_review` true for flagged rows |
| `section_label`, `section_index`, `ai_hint` | optional | none | none |

## Blockers

1. **Question types.** The app has no numerical-answer type and no multiple-correct MCQ. 32 originals and 24
   PYQs cannot be shown correctly until the app adds them (or they are rewritten as single-answer MCQs, which
   loses what JEE tests). Proposed: `numerical` with `question_data.answer` (value) and `tolerance` or an
   accepted range (JEE Advanced 2025/2026 keys give ranges), and `mcq_multi` with `correct_option_indices`.
2. **Explanations** in the four-part shape for all 166 questions.
3. **Keywords** for all, **subtopic** for the originals, **difficulty** for the PYQs.
4. PYQ review flags (derived answers, provisional key, borderline scope, figure reuse) must be cleared first.

Recommended route once reviewed: write rows to `staged_questions` (the project's staging table) and promote with
the existing promotion engine, so the normal verification and LaTeX normalisation apply.

## Originals vs PYQs (closeness and coverage)

`originals_vs_pyq.json`: every original against all 86 PYQs (4-gram overlap, character similarity, shared
numbers). Highest 4-gram overlap 0.10; no copied wording.
- um16 is the same idea as NEET 2021 (M4) Q.9 (new base quantities; similar phrasing, different quantities and
  target). Not a copy, but close: reword it.
- t8-03 shares the instrument (pitch 0.5 mm, 50 divisions) with JEE Advanced 2011 P2 Q.27; different task.
- um05 and t8-05 were false alarms (shared small numbers in unrelated questions).

Skills the exams test that the originals do not yet cover: error propagation through a function (sin θ,
exponential decay, (1-a)/(1+a)); expressing a quantity in fundamental constants (e, h, c, G, ε0: Planck-type
units); non-standard verniers (vernier division longer than a main-scale division, (N+1) VSD = N MSD); error in
an experiment from another chapter (lens, single slit).
