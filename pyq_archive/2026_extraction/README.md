# 2026 PYQ extraction — single master CSV

**Updated:** 2026-10-20. The only canonical question table is **`questions.csv`**; the paper-level status tracker is **`papers.csv`**. Append questions for every exam, year, session and shift to the same `questions.csv`. There is no per-paper question CSV or folder. Cropped figures live alongside these files with distinct filenames.

## JEE Advanced 2026 Paper 1 pilot

- **48/48 question texts transcribed from visually inspected official PDF page images**: 16 Mathematics, 16 Physics, 16 Chemistry. Equations and options are represented with inline LaTeX in the CSV.
- **20/20 required figures and graph/structure panels cropped and committed**, using reviewed page coordinates from `questions.csv`.
- **48/48 official final-key answers indexed**. Physics Q4 accepts A **or** B, and numeric intervals are preserved.
- **Status: second independent visual verification still pending**. The first visual transcription pass is done; do not mark this paper `finished` or import to production until the second pass is complete. Some chemistry structure questions depend on their attached figure instead of a complete machine-readable structure representation.
- Official source: https://jeeadv.ac.in/documents/p1_english.pdf ; final annotated key: https://jeeadv.ac.in/documents/p1_solutions_final.pdf
- The GitHub Actions run [39365984281](https://github.com/zwarrior01/questions_extraction/actions/runs/39365984281) rendered the 34-page source PDF into temporary review images. The figure-commit run [39366609382](https://github.com/zwarrior01/questions_extraction/actions/runs/39366609382) cropped 20 figure assets and updated both CSVs. Both runs succeeded. No PDF was committed.
- A failed archive validation run occurred while CI still expected zero transcriptions; the updated CI now checks 48 texts and 20 cropped images.


## Other 2026 papers — current extraction queue

- JEE Advanced 2026 Paper 2: 29 source pages rendered and archived temporarily; first **3/54** Mathematics questions manually transcribed into the same `questions.csv`, with final-key answers. Remaining 51 questions pending.
- JEE Main 2026 Session 2: **nine official shift papers rendered successfully**; question transcription has not started. GitHub Actions [batch run 39367035445](https://github.com/zwarrior01/questions_extraction/actions/runs/39367035445) succeeded after fixing lowercase shift identifiers.
- The batch page-image artifacts are **temporary (7-day retention)**, not permanent source storage. They may need to be re-rendered if the review is not finished before expiry.
- JEE Main Session 1 and NEET 2026 question-paper URLs remain collection gaps; the current 12-paper tracker is not a complete list of every 2026 paper.
- No user needs to manually run each paper's render workflow. Source staging is separate from accurate manual transcription and independent QA.

## Extraction rules

1. Use the official source visually as the authority. Do not blindly trust Python/PDF text extraction, particularly mathematical fractions, superscripts, molecular structures and graph labels.
2. Use Python **only for image cropping** by default. `crop_p1_figures_from_master.py` reads the reviewed `figure_crop_bbox` fields in the canonical CSV, downloads nothing and does not extract text.
3. Every row has a source PDF page, `transcription_passes`, `text_review_status`, `figure_status` and `extraction_issue` field. A second reviewer or separate independent visual pass must check each text and its diagram against the original source.
4. Preserve the official answer key exactly, including alternative accepted answers and numeric ranges.
5. When a new paper is added, append to `questions.csv` and update one row in `papers.csv`. Do not create another per-paper CSV.
6. Do not perform chapter/topic/subtopic/pattern mapping or database writes in this phase. Provisional older columns may remain but are not reviewed.
7. Exam PDFs are not automatically copyright-free. Record rights review in the existing `copyright_status` column.

**No production Supabase changes, deployment or merge.**
