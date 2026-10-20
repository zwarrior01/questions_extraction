# 2026 PYQ master questions CSV

**Canonical question table:** `questions.csv`. One row per question, for **all** exams, years, shifts and papers. Filter by `exam`, `year`, `paper_id`, `subject`, `chapter_candidate`, `pattern_code_proposal`, or review flags. Add new columns here instead of creating a separate CSV for each paper.

**Paper progress:** `papers.csv` remains one row per paper and links to `questions.csv` using `paper_id`. `jee_advanced_2026_p1_index.csv` is a historical snapshot, not the editable question source.

**Status:** 48 JEE Advanced 2026 Paper 1 question indexes are migrated. Original question text, options and diagrams remain **unextracted**. Proposed chapters/patterns are **unreviewed**. Do not label this paper complete or import it into Supabase.

**Accuracy-first extraction:**
1. Read and transcribe each question using the official PDF visually and verify against its source page. Never accept a blind PDF text dump.
2. Compare mathematics/chemistry notation, subscripts, fractions, diagrams, options, and any shared passages **before and after** transcription. A second independent verification pass is required for `text_review_status=verified`.
3. Use Python/PyMuPDF **only for page/figure cropping, positioning, image size and checksum** by default. Do not use it to populate `question_text` or `question_latex`.
4. Only if explicitly testing text extraction, store raw output separately and mark it unverified; it cannot overwrite reviewed CSV text.
5. Record figure filenames in `figure_file_name`; use flat names like `jee_advanced_2026_p1_q001_fig01.png` alongside the CSV.
6. Resolve existing Supabase taxonomy/pattern IDs only after mapping review; keep provisional pattern signatures and duplicate-group identifiers distinct.
7. Preserve final-key alternative answers and numerical intervals. An answer index is not a verified worked solution.
8. Update `papers.csv` counts from the canonical CSV; only mark a paper `finished` when every question passes text, option, figure, key, taxonomy and pattern QA.

**Rights:** Public exam papers are not automatically copyright-free. `copyright_status` records review requirements, not permission to republish.

No production Supabase writes.
