# Question-count audit — 2026-10-20

This audit counts **questions represented by identified paper links**, rather than source references or database question rows. It is not an extraction QA report.

**Candidate direct-link scope:** 49 distinct paper/shift entries, **3,099 questions** (older Advanced counts are third-party source-reported; 2020 NEET, 2026 JEE Main, and 2018/2026 Advanced were structurally checked).

| Exam | Distinct papers in candidate direct-link scope | Questions |
|---|---:|---:|
| NEET UG (2020 Set E1) | 1 | 180 |
| JEE Main (2026 Session 2) | 9 | 675 |
| JEE Advanced/IIT-JEE (2007–2026, with 2017 Paper 2 link missing) | 39 | 2,244 |
| **Total** | **49** | **3,099** |

2017 JEE Advanced Paper 2 contributes an additional *source-reported* 54 questions when its direct link is recovered. Full historical scope would then total 3,153, **before** resolving institute archives and other missing exam years.

## JEE Advanced year-wise source-reported counts

| Year | Both-paper source count | Paper(s) with recorded direct PDF link, represented questions |
|---|---:|---:|
| 2007 | 132 | 132 |
| 2008 | 135 | 135 |
| 2009 | 117 | 117 |
| 2010 | 141 | 141 |
| 2011 | 129 | 129 |
| 2012 | 120 | 120 |
| 2013 | 120 | 120 |
| 2014 | 120 | 120 |
| 2015 | 120 | 120 |
| 2016 | 108 | 108 |
| 2017 | 108 | 54 |
| 2018 | 108 | 108 |
| 2019 | 108 | 108 |
| 2020 | 108 | 108 |
| 2021 | 114 | 114 |
| 2022 | 108 | 108 |
| 2023 | 102 | 102 |
| 2024 | 102 | 102 |
| 2025 | 96 | 96 |
| 2026 | 102 | 102 |

## QA and caveats

- PDF URLs are candidates, not individually downloaded/file-hashed PDF binaries. `pdf_checked` remains false in canonical year records; **don't promote the source manifest QA status based solely on this audit**.
- The JEE Advanced year totals (other than 2018 and 2026) come from the year-wise published [MARKS archive](https://www.getmarks.app/exams/jee-advanced/previous-year-papers), not a complete independent re-count of every official PDF. Count structures and even paper types change by year; cross-check during ingestion.
- For JEE Main 2026 each of nine NTA PDFs ends at Question Number 75 (25 each in Physics, Chemistry, Mathematics); NEET 2020 English Set E1 official booklet says it contains 180 questions.
- Year 2017 Paper 2 English direct PDF link was not found in `SOURCES.csv`; the other missing 4 official source entries are language variants and not additional unique exams.
- **139 third-party provider/year records** cannot be summed into the question total, because their exact papers/sets/shifts remain unresolved and they overlap official sources.
- No question has been extracted from these PDFs in this work and no production data was changed. Do not confuse this paper-count audit with the existing 60 PYQs in Supabase.

See [`question_count_audit_2026-10-20.json`](question_count_audit_2026-10-20.json) for machine-readable year-wise counts and source links.
