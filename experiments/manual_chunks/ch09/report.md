# Chapter 9 — Mechanical Properties of Fluids

**Status:** 22/22 pages visually inspected; metadata inventory committed, **not a verbatim textbook transcription**, **not ingest-ready**. PDF [NCERT keph202.pdf](https://ncert.nic.in/textbook/pdf/keph202.pdf), pages 1–22 (printed pages 180–201).

## Scope and constraints

- Reviewed visually in PDF order, **left column followed by right**. No Python, OCR, source code execution, or model/embedding APIs for PDF reading. Supabase queries were read-only; no tables were changed. No figure crops.
- `backend/services/terra_textbook.py` was read only for reference. Existing `textbook_pages`, `textbook_chunks_terra`, `textbook_figures` were inspected (22, 49, 21 records) without running ingestion code.
- Source repository branch `chatgpt/manual-ncert-phys11-audit-20261106`, not merged.
- `taxonomy.json` existing IDs; `pages.json` 22-page inventory; `figures.json` approximate normalized bboxes; `items.json` examples/exercises; `proposals.json` unmapped sections; `chunks.json` page mapping only (empty chunks).

## Inventory

| Category | Count | Sequence | Number gaps |
|---|---:|---|---|
| PDF pages | 22 | 1–22 / printed 180–201 | none |
| Numbered figures | 21 | Fig. 9.1–9.21 | none |
| Numbered tables | 3 | Table 9.1–9.3 | none |
| Unnumbered tables | 1 | physical-quantities summary, printed 199 | N/A |
| Numbered equations | 29 | (9.1)–(9.29) | none |
| Worked examples | 10 | 9.1–9.10 | none |
| Exercises | 20 | 9.1–9.20 | none |
| Summary points | 11 | 1–11, printed 197–198 | none |
| Points to ponder | 8 | 1–8, printed 198–199 | none |

## Mapping review and proposals

No existing named subtopic was wholly absent at the section level. However **four substantial introductory passage groups have no accurate existing subtopic ID**:

- **P1 §9.2:** Pressure definition/physical properties prior to Pascal's law (PDF pages 1–2)
- **P2 §9.4:** Derivation of Bernoulli's equation and energy principle, before Efflux subsection (pages 8–9)
- **P3 §9.5:** Viscosity theory, relative motion of layers, shear rate, coefficient; existing §9.5.1 covers **only Stokes’ Law** (pages 11–13)
- **P4 §9.6:** Wetting and general free-surface observations prior to §9.6.1 Surface Energy (pages 13–14)

All four are `subtopic_id:null`, with parent topic IDs in `proposals.json`. These entries are proposals only, no DB inserts.

Summary, points to ponder, and exercises have **null topic/subtopic** in the passage map. `items.json` separately links exercise labels to concepts, including multi-topic parts.

## Page-order and source layout notes

- Fig. 9.5 and Fig. 9.6 contain spatially separated subfigures on a page; `additional_boxes` records secondary regions, not crops.
- Fig. 9.11 has three side-by-side parts (a)–(c); one bounding box covers the composite.
- Fig. 9.20 and 9.21 occur within Exercises on PDF page 22 and have no separate explanatory caption prose; they still appear in the inventory.
- Example 9.4 crosses pages 5–6; example 9.5 pages 6–7; example 9.8 pages 12–13. Exercises 9.2 and 9.15 cross pages. These should never be split as objects.
- The originally stored `textbook_pages` and `textbook_chunks_terra` from the earlier **manual-visual-20261028-fluids-v1** run explicitly identify **faithful paraphrase**, **not verbatim source**. Do not mislabel them as exact transcriptions.

## Book errors, unreadability, and limits

- **Printed numbering:** no gaps detected in figures, tables, numbered equations, examples, or exercises.
- **Suspected book errors:** none sufficiently substantiated in the inspected figure/numbering inventory. This does **not** certify a line-level typo audit.
- **Unreadable numbered item labels:** none encountered.
- **Unverified content:** exact complete prose, caption words, bold, unit typography and formula typesetting have **not** been transcribed or line-verified, so no claim of zero unreadable characters is made.
- **Bounding boxes:** approximate full-page normalized coordinates, not pixel-validated. All captions remain locatable at the associated PDF pages; exact text is not republished.

## Verbatim copying limitation

The requested complete reproduction of the publicly hosted NCERT textbook into a fresh digital package is excluded because NCERT prohibits unauthorized digital republication. Therefore `chunks.json` records source section/page mappings but has **zero textual chunks**. It must **not** be imported to Supabase as textbook content. For complete ingestion, obtain the necessary permission and follow NCERT's licensing terms.
