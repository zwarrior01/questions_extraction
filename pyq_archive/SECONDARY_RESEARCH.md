# Secondary PYQ source research — 2026-10-20

These are **independent education-provider source pages**, not official exam-authority PDFs. Read this alongside `SOURCES.csv`. The original official-URL archive and year JSON files remain unchanged.

## Findings

- **AglaSem Docs:** JEE Main [question-paper collection](https://docs.aglasem.com/org/nta/jee-main/question-paper) lists **432** documents (2013–2026); NEET UG [question-paper collection](https://docs.aglasem.com/org/nta/neet-ug/question-paper) lists **67** documents (2013–2026). The totals count _documents_, including shifts, languages and B.Arch/B.Planning variants—not unique papers. These are provider-reported counts, *not PDFs downloaded or QA-checked by us*. The separate AglaSem year overview has counts that differ from its central Docs index; do not assume counts are internally consistent.
- **AglaSem year archives:** confirmed links to JEE Main **2015–2026** and NEET **2016–2026** years, with multiple date, shift, set and language variants where available. NEET 2013/2014 appear on Docs collection but 2015 is not present there.
- **Resonance:** [JEE Main archive](https://www.resonance.ac.in/answer-key-solutions/jee-main.aspx) lists 2013–2025; [JEE Advanced archive](https://www.resonance.ac.in/answer-key-solutions/JEE-Advanced.aspx) lists 2012–2026. These can supplement official keys with expert worked solutions. Individual PDF links remain to be resolved.
- **FIITJEE:** [historical JEE solutions](https://old.fiitjee.com/downloads/samplepapers) include 2006–08, 2012 and 2013–24 selections. Year listing does not mean all Paper 1/Paper 2 PDFs were captured.
- **Careers360:** [NEET 2016–2026 code-wise paper listings and solutions](https://medicine.careers360.com/articles/neet-previous-year-question-paper-with-solution). Downloads may require registration.
- **Vedantu:** [JEE Main year/shift solutions](https://www.vedantu.com/jee-main/previous-year-question-paper) spanning 2014–2026; **memory-based** reconstructed shifts must not be labeled verbatim official papers.
- **Embibe:** [NEET collection](https://www.embibe.com/exams/neet-previous-year-papers/) includes 2020–23 paper/key examples, 2021 multiple codes.
- **Physics Wallah:** [NEET index](https://www.pw.live/neet/exams/neet-previous-year-question-papers) labels 2014–2026, but some years have **placeholder 'Download' text** rather than verified PDF downloads. The [2025 article](https://www.pw.live/neet/exams/neet-2025-question-paper) separately lists Code 45 questions and coaching answers.
- **ALLEN:** some [sample-paper listings](https://www.allen.ac.in/sample-papers/) name exam years, but **sample papers are not automatically PYQs**. These rows are recorded as excluded/needs validation, not discovered real PYQ PDFs.
- **NEET 2026 caution:** the May exam and June re-exam sources can be conflated by third-party websites. Always record exam session/date, set code, **final** vs provisional key; never merge keys blindly.

## What counts mean

- `139` records in `SECONDARY_SOURCES.csv` are **provider × exam × year SOURCE INDEX references**, not 139 unique paper PDFs and not extracted questions.
- A provider page can appear in multiple year rows because it lists multiple years. These records are navigation leads.
- `verified_individual_pdf_count=0` on every record correctly reflects that **no private-provider PDF has yet been fetched, file-hashed, OCR/diagram-checked, or individually matched to its examination date/shift**.
- The original `SOURCES.csv` holds the separately assembled direct official PDF URLs. Keep these counts independent. Do not sum AglaSem's site document counts and official links: they overlap.

## Processing rules for next phase

1. Resolve each provider/year/shift/set index to an **individual question PDF** and a **matching final official answer key** when available.
2. Normalize identity as `exam + year + date + session + paper + shift + language + booklet/set + question_number`, and record `is_memory_based` and `is_official_exam_content` separately.
3. Keep separate `question_paper`, `official_final_key`, `coaching_key`, `worked_solution`, and `reconstructed_paper` entries. Do not treat provisional coaching answers as authoritative.
4. Verify document access/rights and PDF integrity before downloading/storing; retain URLs even where PDF replication is not authorized.
5. Never copy a coaching provider's proprietary explanations into the SadhanaPath paid app without permission. Generate original worked solutions if later authorized.
6. No Supabase or deployment changes in this research phase.

## CSV field meaning

- `review`: what was verified (year-specific page opened vs year mentioned in a provider index).
- `access`: whether access is likely free or may require registration.
- `verified_individual_pdf_count`: intentionally zero pending paper-level QA.
- `type`: classifies paper vs coaching key vs reconstruction vs excluded sample material.

**Coverage references:** {"jee-main":53,"jee-advanced":31,"neet-ug":55} by exam (provider-year index records, not paper counts).
