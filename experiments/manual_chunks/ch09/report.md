# NCERT Class 11 Physics — Chapter 9: Mechanical Properties of Fluids

**Status:** All **22/22 PDF pages** were manually transcribed and **68 mapped source-text chunks** committed. This is a **first-pass transcription**; line-by-line fidelity, mathematical notation and figure position QA remain outstanding, so do not ingest automatically.

- Source: **user-uploaded** `keph202.pdf` (PDF pages 1–22; printed 180–201)
- Supabase chapter: `a86895d0-746b-4822-854c-ac99a47a776b`
- Branch: `chatgpt/manual-ncert-phys11-audit-20261106`, unmerged
- `pages/page_001.md`–`page_022.md`: source page transcriptions, left then right column
- `chunks/0000_0004.json` through `chunks/0063_0067.json`: 14 files, sequential `chunk_index` 0–67, 68 manually mapped source-text records; complete cross-page worked examples kept together
- `chunks.json` is an **index** pointing to actual chunk JSON files; its own `chunks:[]` is intentionally empty
- Existing topic and subtopic IDs from `taxonomy.json` only; **no Supabase writes, topic/subtopic creation, OCR, Python, scripts to extract PDFs, model or embedding APIs, crop operations, or merges**. Previously reviewed `backend/services/terra_textbook.py` without executing it.

## Book inventory (visually checked)
| Item | Count | Printed label sequence |
|---|---:|---|
| Pages | 22 | Printed 180–201 |
| Figures | 21 | Fig. 9.1–9.21 |
| Numbered tables | 3 | Table 9.1–9.3 |
| Unnumbered summary table | 1 | Printed page 199 |
| Numbered equations | 29 | (9.1)–(9.29) |
| Worked examples | 10 | 9.1–9.10, all with original printed answers |
| Exercises | 20 | 9.1–9.20, unsolved |
| Summary points | 11 | 1–11 |
| Points to ponder | 8 | 1–8 |

No printed numbering gaps were found in numbered equations, examples, figures, tables, or exercises. Source PDF contents panel lists 'Additional exercises' and 'Appendix' even though the supplied PDF stops at exercise 9.20.

## Topic/subtopic mapping and proposals
All existing named subtopics have represented text in the visually reviewed source. **Four genuinely unmapped substantial introductions** are preserved with `subtopic_id:null`, rather than forced:

- P1: pressure definition before Pascal’s law, parent §9.2
- P2: Bernoulli equation and energy derivation before Torricelli and Dynamic Lift, parent §9.4
- P3: general viscosity theory, fluid layers, shear rate, coefficient of viscosity **distinct from existing Stokes’ Law**, parent §9.5
- P4: surface tension introductory phenomena, parent §9.6

See `proposals.json` for exact existing parent topic UUIDs and supporting page ranges; **no records created**.

`SUMMARY`, `POINTS TO PONDER` and `EXERCISES` text chunks have null topic and subtopic IDs, as requested; `items.json` separately lists all worked examples and exercises with thematic subtopic mapping, without generating solutions.

## Figures, unreadable passages, and QA limits

`figures.json` contains the full figure label sequence, approximate 0–1000 full-page boxes, associated captions when printed (Fig. 9.20–9.21 are uncaptioned exercise diagrams). No figures were cropped. Fig. 9.8 belongs to Streamline Flow 9.3 rather than the adjacent Bernoulli heading, so the manifest was corrected to the subtopic illustrating actual content.

- `[UNREADABLE]` occurs for the small **interstellar space** numerical density value in Table 9.1 (printed page 181) and a single unverified remark cell in the unnumbered physical-quantities summary table (printed page 199). These were not guessed.
- The original PDF contains possible **sign/convention inconsistency** around Eqs. (9.27)–(9.29) and discussion of pressure across a curved meniscus: source signs were preserved; recheck before interpreting physical results.
- Page 7 refers to “Fig 9.7” alongside a car lift, but that numbered figure is printed for streamline flow. Keep original cross-reference until a source-verified erratum is decided.
- The source’s spelling (e.g. “spining”, “poiseiulle”, “disolved”, “Toricelli”) is retained; no silent corrections.
- Some examples and tables carry symbols, signs, visually tiny subscripts, or units requiring second-pass fidelity verification. The `[UNREADABLE]` markers do not certify error-free remaining text.
- The 2500-character target is **approximate**. Oversized indivisible original examples must remain whole. Full automatic size validation was intentionally not performed under the user’s no-scripts constraint.

**Next chapter:** Chapter 8 (Mechanical Properties of Solids, user-uploaded `keph201.pdf`). Do not write to Supabase or merge this branch.
