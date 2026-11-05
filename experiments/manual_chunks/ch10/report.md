# Class 11 Physics — Chapter 10: Thermal Properties of Matter

**Status:** Completed a **visual metadata audit** of all 24 PDF pages. **NOT a verbatim transcription** and **NOT an ingest-ready set of textbook chunks**.

- Supabase chapter: `86e2c650-6315-4dac-8f48-02fbedc88b5b`
- PDF from `chapters.textbook_url`: https://ncert.nic.in/textbook/pdf/keph203.pdf
- Pages visually reviewed in reading order, left column then right: PDF pages **1–24**, printed pages **202–225**
- Inspection date: 2026-11-06
- Database writes: **none**
- Code executed from `backend/services/terra_textbook.py`: **none**
- Python, OCR, automated document extraction, embedding/model APIs: **none**
- Figures: **not cropped**
- New topics/subtopics: **none created**
- Branch only: `chatgpt/manual-ncert-phys11-audit-20261106`; not merged

## Files

- `pages.json` — page-by-page section and numbered-item inventory for all 24 pages
- `taxonomy.json` — existing Supabase topic/subtopic IDs (13 subtopics, 10 topics)
- `figures.json` — 20 numbered figures plus one unnumbered phase-diagram illustration; page, label, approximate normalized 0–1000 box, mapping
- `items.json` — every numbered worked example and exercise, with pages and existing subtopic IDs
- `proposals.json` — two proposed subtopics; no DB mutation
- `chunks.json` — section/page-to-subtopic metadata map; `chunks=[]` because verbatim textbook copying is **not** included

## Counts visually confirmed

| Category | Count | Numbered sequence | Gaps |
|---|---:|---|---|
| Pages | 24 | PDF 1–24, printed 202–225 | none |
| Figures | 21 | 10.1–10.20 plus 1 unnumbered phase-diagram illustration | none among numbered |
| Tables | 9 | 10.1–10.6 plus 3 unnumbered (one summary; two exercises) | none among numbered |
| Numbered equations | 23 | (10.1)–(10.23) | none |
| Worked examples | 8 | 10.1–10.8 | none |
| Exercises | 20 | 10.1–10.20 | none |
| Points to ponder | 4 | 1–4 | none |
| Summary numbered points | 11 | 1–11 | none |

The source contents panel mentions **Additional Exercises**, but the 24-page chapter PDF ends after exercise 10.20, without a separately headed Additional Exercises section. This is a **source/contents discrepancy to verify**, not a fabricated continuation.

## Taxonomy review

Every one of the 13 existing subtopics has text belonging to it. No existing subtopic was found wholly absent during this section-level audit.

There are **two passages not fitting any existing subtopic cleanly**:

1. **P1**: `10.8` change-of-state discussion, phase equilibrium/phase diagrams/triple point, PDF pages 9–11, before `10.8.1 Latent Heat`. Proposed under existing topic `45fed198-fcf6-4c4d-bfd6-76cb73644703`; `subtopic_id=null`.
2. **P2**: `10.9` general introduction to all three heat-transfer mechanisms and Fig. 10.13, PDF page 13, before `10.9.1 Conduction`. Proposed under topic `270243d0-8996-44f6-ad33-d5965679895d`; `subtopic_id=null`.

Summary, points to ponder, and exercises remain deliberately unmapped in the **textbook passage map**. In the separate **items inventory**, each exercise has subject-based subtopic links as requested.

## Potential source/book issues (not silently corrected)

1. **PDF page 1 / printed 202:** The introduction appears to spell a word as *proceses*; compare the source visually before any correction.
2. **PDF page 3 / printed 204:** The caption for Fig. 10.4 prints *Comparision* rather than *Comparison*.
3. **PDF page 14 / printed 215:** Prose about the thermal conductivity of air appears to refer to **Table 10.5**, while the conductivity table on that same page is **Table 10.6**. A likely incorrect cross-reference.
4. **PDF page 8 / printed 209:** The calorimeter description points to **Fig. 10.20**, located much later with a Newton-cooling apparatus. This is unusual, but might be intentional because it depicts a calorimeter; review rather than automatically mark wrong.
5. **PDF page 23 / printed 224:** The reprint footer is **2025–26** while adjacent pages have **2026–27**. Footers were excluded from the content inventory but the discrepancy is reported.
6. The contents panel's **Additional Exercises** heading has no corresponding separately headed section in this PDF.

These are observations, not edits to the source.

## Unreadability and verification limits

- **No unreadable numbered item labels** encountered during the visual inventory.
- **Full-word, equation-glyph and caption transcription was not performed**. Therefore this report does **not** certify line-by-line readability or text accuracy; any unexamined characters must not be represented as verified.
- Figure bounding boxes are **approximate visual estimates**, **not pixel-verified** crops. Caption text is referenced in the source rather than duplicated.
- No items were solved, and no missing content was guessed.
- The exact paragraph-level 2,500-character chunks, LaTeX transcription, preserved bold, tables and original worked-example/exercise text remain **uncompleted**, not hidden inside `chunks.json`.

## Why verbatim chunks are absent

NCERT's official textbook terms state that downloaded textbooks may be read as references but **re-creating and redistributing their content as digital packages/software is prohibited without relevant permission**:
https://ncert.nic.in/textbook.php

This audit provides source locators, database mappings, figure positions and question inventories without publishing a substituted full-text book. For an authorised ingest workflow, obtain the necessary permission and preserve the original source reference and attribution.

## Existing database format reviewed

Read-only inspection of:
- `chapters`, `topics`, `subtopics`
- `textbook_pages` fields including `page`, `text`, `figures`, `run_id`, `check_status`
- `textbook_chunks_terra` fields including `chunk_index`, `section_number`, `topic_id`, `subtopic_id`, `page_start/end`, `chunk_text`, `formulas`, `figures`
- `textbook_figures` fields including `page`, `label`, `caption`, `box`, `crop_box`

Reviewed `backend/services/terra_textbook.py` from GitHub **without running it**. Chapter 10 currently had **0** `textbook_pages`, **0** `textbook_chunks_terra`, and **0** `textbook_figures` records at the time of the read-only database check.
