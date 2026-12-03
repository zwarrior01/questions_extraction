# Master CSV extraction workflow

The canonical dataset for every 2026 paper is `questions.csv` (one row per question). `papers.csv` is the paper-level progress tracker. No per-paper CSV files.

**Current pilot:** JEE Advanced 2026 Paper 1 has 48 first-pass transcriptions and 20 linked PNG figure crops. The second independent QA pass is still pending. This is **not** production-ready.

### What counts as extracted

- A question is transcribed when `question_text` contains its full written statement, options are populated (except numerical questions), and `source_pdf_page` points to the original page.
- For structure/graph questions, the linked `figure_file_name` is an essential part of the complete question.
- A question is verified only after a second visual check of the text, LaTeX, options, figure and official key; the first-pass flag is not verification.
- A paper is finished only when all of its questions have passed that QA and `papers.csv` records finished.

### Cropping

- The `figure_crop_bbox` field holds x0,y0,x1,y1 pixel coordinates in a 1.6x PyMuPDF render.
- `crop_p1_figures_from_master.py` crops images only, using an authorized local PDF. It does not extract text.
- The 20 crops were previewed together in a contact sheet before their GitHub Actions commit.

### Next steps

Independently verify the 48 pilot questions and answer keys; resolve any transcription/figure discrepancies; then begin JEE Advanced Paper 2 and other 2026 exams. Keep Supabase untouched and defer taxonomy/pattern mapping.

Public availability and attribution are not blanket republication permission. Rights are tracked in `papers.csv`.


## All-2026 source-first gate

The `papers.csv` tracker must include all 10 January JEE Main B.Tech shifts, all 9 April shifts, JEE Advanced P1/P2 and the 21 June NEET re-exam. The cancelled 3 May NEET original is tracked as excluded and should not be mistaken for the scored re-examination.

Use `source_index_url`, `question_pdf_status`, `answer_key_status`, `source_evidence` and `source_artifact_run` for source provenance. A secondary archive landing page is not a verified PDF download: leave `question_pdf_url` blank until the file itself has been downloaded and checked for date/shift, question count, page count and readable figures. No per-paper CSV is allowed; all verified questions go to `questions.csv`.
