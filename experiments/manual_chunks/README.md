# Reviewed NCERT Class 11 Physics chapters

The text, topic/subtopic mappings, source images and image links for Chapters 8–10 were completed and imported on 7 November 2026.

Run: `manual-visual-20261107-fidelity-v2`. **Embeddings remain pending: this environment has no OpenAI API credential.** All 191 active chunks currently have null embeddings; semantic retrieval that requires vectors will need that step.

| Chapter | Pages reviewed | Chunks | Examples | Exercises | Figure crops | Full-page scans | Image links |
|---|---:|---:|---:|---:|---:|---:|---:|
| [8 — Mechanical Properties of Solids](ch08/report.md) | 13 | 52 | 5 | 16 | 11 | 13 | 71 |
| [9 — Mechanical Properties of Fluids](ch09/report.md) | 22 | 68 | 10 | 20 | 21 | 22 | 116 |
| [10 — Thermal Properties of Matter](ch10/report.md) | 24 | 71 | 8 | 20 | 21 | 24 | 112 |
| Total | 59 | 191 | 23 | 56 | 53 | 59 | 299 |

All 59 supplied PDF pages were visually reviewed. Confirmed table, footnote, notation and worked-calculation transcription errors were corrected in the page files and chunks. Both Fluids `[UNREADABLE]` entries were recovered from the original PDF. Original book inconsistencies are documented and retained. This is a reviewed transcription; it is not a claim of zero typographic errors.

All 112 PNGs are stored in the existing public `textbook-figures` bucket under content-addressed paths. Every upload was downloaded publicly and checked against the local PNG's SHA-256. Figure crops retain all panels, drawing labels and captions; separated panels in Figures 9.5 and 9.6 are retained in one original-page context crop. Every chunk links to all its full-page scans, plus applicable diagram crops, through its `figures` labels and the existing `(chapter_id, label)` join.

The six earlier proposals were resolved. Four substantial concepts were added: Fluid Pressure and Density; Bernoulli’s Equation and Energy Conservation; Viscosity and Shear Rate; and Phase Changes, Phase Equilibrium and Triple Point. The Surface Tension introduction and Heat Transfer overview join the next existing subtopic, following `attach_orphans()`. All instructional chunks have a valid subtopic. Summary, points to ponder, exercises and the Solids trailing source fragment remain chapter-level passages; their item inventories carry subject mappings separately.

The active `textbook_chunks` table and the reviewed `textbook_chunks_terra` run both contain 191 matching chunks. `textbook_pages` contains the 59 reviewed pages. Readback checks verified every page and chunk's text hash, mappings and image labels. There are no dangling image links or chunks over 2,500 characters; the maximum is 2,318 characters. The 49 existing active record IDs were preserved, and both previous Terra runs (79 chunks) were retained. [The pre-completion backup](backups/pre_completion.json) preserves the previous active text and figure metadata.

Each chapter folder contains its page files, nested chunk payloads, taxonomy, item/figure inventories, resolved proposals, uploaded image manifest and quality review. The root `chunks.json` in each folder remains an index with `chunks: []`; the actual payloads are under `chunks/`.

Existing downstream file locations were also populated: `backend/data/textbook_figures/<chapter_id>.json` and `backend/data/chunk_reports/<chapter_id>.json`.

Reproducible checks: `python scripts/verify_manual_ncert.py`. [Validation results](validation.json) and [database readback evidence](database_verification.json) are committed. The helper scripts prepare images, apply documented source corrections and export import batches without rerunning the application's extraction/model pipeline. No OCR or model APIs were used for this completion. The Git branch remains unmerged.
