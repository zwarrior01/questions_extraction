# 2026 PYQ extraction — flat working directory

**Created:** 2026-10-20. **Scope:** NEET UG, JEE Main, JEE Advanced; initial pilot JEE Advanced 2026 Paper 1.

Do not create one folder per paper. Keep a `papers.csv` master tracker and one uniquely named CSV per paper, plus flat `<paper>_qNN_figNN.png` files when cropped/authorized. The existing `../exams/` source archive remains a separate historic research index.

## Progress at this commit

- 12 planned paper entries (2 JEE Advanced, 9 JEE Main Session 2 shifts and 1 NEET 2026 re-examination). This is **not** comprehensive for JEE Main Session 1 or NEET set variants.
- JEE Advanced 2026 Paper 1: **48 question IDs and final-key answers indexed**, divided 16 Mathematics + 16 Physics + 16 Chemistry. Each has a short topic description, a proposed chapter/pattern code and a figure-review flag.
- **0 complete original question texts/options extracted and 0 figures cropped**. Therefore the paper is **not finished** and is not ready for Supabase; do not treat short descriptions as question text.
- All chapter/pattern mappings are preliminary, not checked against live Supabase subtopic IDs, and should not be made canonical without review.
- The Physics Q4 final key accepts **A or B** (alternative single-option answers, not a multi-select). Numerical keys with ranges are preserved as ranges.
- Paper-question numbers repeat within each subject. Use `question_id` or `global_index`, never the local number alone.

## Why is the exact text not here yet?

Official question and annotated-key PDFs were readable through the web source viewer, but binary PDF downloads were blocked in the current runtime. To avoid silently corrupting math, multi-column text, or chemistry figures, the 48 individual questions were **indexed and keyed first**, with a local PDF-extraction helper below. Running that helper against an authorized locally held PDF is the next step for full text and page crops.

## Keep this flat

```text
2026_extraction/
  README.md
  papers.csv
  jee_advanced_2026_p1_index.csv
  extract_2026_p1_local.py
  jee_advanced_2026_p1_raw.csv               # future output; not yet created
  jee_advanced_2026_p1_q001_page01.png      # future illustrative filename
```

## Run the local extraction

With `PyMuPDF` installed and a locally retained authorized `p1_english.pdf`:

```bash
python pyq_archive/2026_extraction/extract_2026_p1_local.py /path/to/p1_english.pdf --out /tmp/jee_advanced_2026_p1_raw.csv --crops-dir /tmp/pyq_p1_crops
```

This command **does not edit `papers.csv`, update Supabase, or claim anything is verified**. It is exploratory raw text/figure-page-crop output requiring human review. It fails if it cannot identify exactly 16 questions in each subject segment.

## Verification and pattern policy

1. Compare exact text, mathematical notation, options and original figure with the PDF. Retain formulas as LaTeX where possible. Preserve shared passages and marking scheme.
2. For diagrams, attach reviewed crops or independently redrawn assets to the question record with filename and provenance.
3. Confirm each official key (including accepted alternatives and numeric ranges) and solve disputed items independently.
4. Resolve real `class/subject/chapter/topic/subtopic` IDs from existing Supabase taxonomy; patterns must be matched to existing `problem_patterns` before adding new definitions.
5. Distinguish same text, same mathematical model, related pattern and same underlying concept. Avoid automatically excluding important spaced revision.
6. Set a paper to `finished` **only when every question, answer, options, figure, provenance and taxonomy/pattern mapping passes QA**.

## Copyright status

Publicly accessible exam PDFs are **not automatically copyright-free**. Attribution of exam/year is not itself a reuse license. JEE Advanced's site carries copyright notices; NTA's published policy requires permission for reproduction, subject to exceptions. The `copyright_status` field in `papers.csv` records rights as unverified or permission review pending. Storage in a private research branch is not a declaration of commercial app rights.

**No PDF binaries, exact copyrighted question reproductions, or figure crops were committed in this starter batch.** No Supabase changes, merges or deployment.
