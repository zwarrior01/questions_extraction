# Chapter 8 — Mechanical Properties of Solids

**Status:** All 13 PDF pages inspected visually, left column then right. This is a **metadata-only audit**, **not complete verbatim transcription**, and no `chunks.json` text is ingest-ready.

- Supabase chapter `dc50d588-a261-4d0e-a68c-5cff99b7cd20`
- `chapters.textbook_url` https://ncert.nic.in/textbook/pdf/keph201.pdf
- PDF pages 1–13; printed pages 167–179
- All records read-only; **no Supabase changes**, no embedding/model API, no Python/OCR/scripts for PDF reading, no crops, no merges
- Reviewed GitHub `backend/services/terra_textbook.py` for schema behavior only; did not execute it
- Existing in Supabase at time of review: **30** `textbook_chunks_terra`, **0** `textbook_pages`, **0** `textbook_figures` (and **0** `textbook_chunks`)
- GitHub branch `chatgpt/manual-ncert-phys11-audit-20261106`

## Inventory and numbering

| Item type | Count | Sequence | Gap / issue |
|---|---:|---|---|
| PDF pages | 13 | 1–13 / 167–179 | none |
| Numbered figures | 11 | 8.1–8.11 | none |
| Numbered tables | 4 | 8.1–8.4 | none |
| Numbered-equation labels | 16 printed **occurrences** | 8.1–8.8, 8.10–8.16, with 8.12 appearing twice | **8.9 absent; 8.12 repeated** |
| Worked examples | 5 | 8.1–8.5 | none |
| Exercises | 16 | 8.1–8.16 | none |
| Summary items | 5 | 1–5, printed 176 | none |
| Points to ponder | 8 | 1–8, printed 177 | none |

Numbered equation occurrences above are labels, not a count of all displayed formulas; many unnumbered formulas appear in worked examples. The two `(8.12)` labels appear at PDF page 6 (shear stress) and PDF page 7 (bulk modulus). **Do not change either printed number** in faithful-source metadata.

## Source discrepancies / possible book errors

These are directly visible and were **not corrected**:

1. **Missing equation (8.9)**: the sequence goes from (8.8) at printed 170 to (8.10) at printed 172.
2. **Duplicate (8.12)**: printed 172 labels a shear-modulus equation (8.12), and printed 173 labels a bulk-modulus equation (8.12).
3. **Cross-chapter table references** around printed 171–172: prose/examples refer to **Table 9.1** and **Table 9.2**, although the local chapter tables are **Table 8.1** and **Table 8.2**.
4. **Cross-chapter equation references** near printed 172: example prose refers to equations **(9.8)** and **(9.4)**, though corresponding local formulas occur under Chapter 8 labels.
5. **Figure cross-reference** near printed 172: Example 8.4 refers to **Fig. 8.6** while the immediately associated shearing slab is numbered **Fig. 8.5**; Fig. 8.6 is the loaded beam on printed 175.
6. **Reprint footer inconsistency**: printed page 171 and 179 show *2025–26* while the surrounding pages show *2026–27*. Footer not included in textbook content records.
7. **Check before flagging as wrong:** example in structural cables uses a sample steel yield strength around `300 × 10^6 Pa`; the tabulated steel entry in Table 8.1 differs. This may be a material-specific assumption; do not automatically 'fix'.

## Taxonomy

The 6 existing topics and 24 existing subtopics have IDs in `taxonomy.json`. All 24 have section-level coverage in the visually inspected chapter, through either explanation, table, figure or example. No substantial unmapped text was identified with confidence; `proposals.json` therefore contains an **empty proposals array**, and **no new topics/subtopics created**.

For example, §8.5's lead-in maps to existing **Overview of Elastic Moduli**, §8.5.1's comparison passage to **Comparing Young's Modulus of Materials**, and its worked connected-wire example to **Longitudinal Deformation of Rods and Connected Wires**. The final end-matter remains `topic_id=null` and `subtopic_id=null` in the source-passage map.

## Individual files

- `taxonomy.json`: all 6 topic and 24 subtopic UUIDs
- `pages.json`: pages 1–13 with labels, formulas, examples, exercises
- `figures.json`: 11 figures with page and approximate normalized [0,1000] bbox; no crops, figure captions not republished
- `items.json`: five examples and sixteen exercises with thematic existing-subtopic IDs; no solutions
- `proposals.json`: no proposed new taxonomy
- `chunks.json`: source section/page mapping, **no verbatim chunks**
- `report.md`: this report

## Limits / unreadability

- The number labels and section titles above were visually legible; **0 unreadable numbered labels** found.
- Not all source prose, formula glyphs and figures' caption characters were transcribed; this is **not** a zero-unreadable-character certification.
- Figure positions are approximate and not pixel-verified.
- Explicit line-level exact transcription, bold preservation, worked-example text, tables copied in full, and ~2,500-character paragraph-boundary chunks are **not completed**, and `chunks.json` must not be imported as actual textbook chunks.

The complete verbatim-copy request would create a new unauthorized digital redistribution of NCERT's textbook; the audit keeps only locators, labels, existing Supabase IDs, mappings and errors, and points to the original PDF. Permission/authorization is required for full-text republication.
