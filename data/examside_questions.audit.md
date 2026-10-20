# ExamSIDE extraction audit — 20 October 2026

The all-exam crawl and one separate failed-page retry finished. The CSV is populated and structurally valid. **Full-site coverage is not claimed:** 190 discovered URLs still return HTTP 404. The production run report intentionally remains `partial`.

## Measured dataset

- CSV: [examside_questions.csv](examside_questions.csv), **128,277 rows**, 88,837 distinct native questions across 26 exam categories.
- Size: 3,833,546,439 bytes (3.83 GB decimal). UTF-8 with BOM, one header, stable exam/native-ID/language identities.
- Languages: 88,837 English, 36,861 Hindi, 2,579 Bengali. Language versions are separate rows; chapter and paper views merge provenance.
- Answers: 43,441 explicit source keys; **84,836 unresolved** (JSON null). Explicit keys are source assertions, not independently verified solutions.
- Remaining source metadata/content gaps: 633 missing chapter labels; 25 image-only stems; 9,058 absent source explanations. Image URLs occur in 26,235 rows.
- Original question/option/answer/explanation HTML, semantic math text, SVG glyph definitions, tables, image URLs, metadata, language and source URLs are preserved. Original TeX is exported only where actually supplied; SVG reconstruction is not represented as original TeX. External images are URLs, not bundled image binaries.
- SHA-256: `6ab078212fbc0e7324f9dd921dfe883f264fd69ae9677cdf4f7e171b75952181`.

## Exam coverage

Counts below include translations. Distinct native-question counts are independent of language.

| Exam | Native questions | English | Hindi | Bengali | Total rows |
| --- | ---: | ---: | ---: | ---: | ---: |
| aiims | 420 | 420 | 0 | 0 | 420 |
| ap-eapcet | 4,800 | 4,800 | 0 | 0 | 4,800 |
| bitsat | 950 | 950 | 0 | 0 | 950 |
| class-12 | 385 | 385 | 0 | 0 | 385 |
| comedk | 2,340 | 2,340 | 0 | 0 | 2,340 |
| gate-ce | 1,494 | 1,494 | 0 | 0 | 1,494 |
| gate-cse | 2,738 | 2,738 | 0 | 0 | 2,738 |
| gate-da | 195 | 195 | 0 | 0 | 195 |
| gate-ece | 2,749 | 2,749 | 0 | 0 | 2,749 |
| gate-ee | 2,286 | 2,286 | 0 | 0 | 2,286 |
| gate-in | 100 | 100 | 0 | 0 | 100 |
| gate-me | 2,316 | 2,316 | 4 | 0 | 2,320 |
| gate-pi | 644 | 644 | 0 | 0 | 644 |
| iat-iiser | 360 | 360 | 0 | 0 | 360 |
| jee-advanced | 3,960 | 3,960 | 2,326 | 0 | 6,286 |
| jee-main | 16,650 | 16,650 | 16,650 | 991 | 34,291 |
| kcet | 1,800 | 1,800 | 0 | 0 | 1,800 |
| mht-cet | 13,050 | 13,050 | 0 | 0 | 13,050 |
| mht-cet-biology | 800 | 800 | 0 | 0 | 800 |
| nda | 5,271 | 5,271 | 2,315 | 0 | 7,586 |
| neet | 6,764 | 6,764 | 6,764 | 0 | 13,528 |
| ssc-cgl-tier-i | 10,300 | 10,300 | 7,722 | 0 | 18,022 |
| ts-eamcet | 4,642 | 4,642 | 0 | 0 | 4,642 |
| upsc-civil-service | 1,080 | 1,080 | 1,080 | 0 | 2,160 |
| viteee | 625 | 625 | 0 | 0 | 625 |
| wb-jee | 2,118 | 2,118 | 0 | 1,588 | 3,706 |

## Executed validation

- CSV validator: valid=True, 0 structural errors, 128,277 rows. [Validation JSON](examside_questions.validation.json).
- 59 regression tests pass: original synthetic cases, bounded timeout handling and captured source HTML/evidence regressions. Tests do not call paid or LLM APIs.
- Complete cached paper comparisons pass: JEE Main 2026 April 8 evening (75 English + 75 Hindi), GATE CSE 2026 Set 2 (65 English), NEET 2025 (180 English + 180 Hindi). No missing/extra native IDs or math/image-aware stem mismatches; expected subject totals agree. These are source-content comparisons, not independent answer solving.
- Official inventory: 97 sitemaps, 91,969 entries, 69,596 unique URLs. Indexed papers: 941.
- Independently inspected 3,985 raw index pages, 8,160 sections and 243,950 preview references; full counts/IDs/stems checked. Shared passages retained; 4,722 index comparisons checked the subquestion separately.
- Language availability audit: passed=True; 58,314 bulk responses and 41 immutable earlier responses, 128,211 distinct advertised pairs, 0 missing advertised versions. [Language JSON](examside_questions.languages.json).
- Translated bulk responses: 31,101; every registered translated URL actually fetched. Earlier sample evidence: 41 hash-checked immutable responses support 83 Hindi rows, with exact native ID, actual card language and question HTML checked against production. Sixty-four early references resolve only through unique exact exam/paper/stem evidence and their retained record pointer.
- Source comparison checks (zero means no detected gap):

| Check | Findings |
| --- | ---: |
| duplicate_native_identities | 0 |
| exams_missing_rows | 0 |
| missing_index_references | 0 |
| index_stem_mismatches | 0 |
| source_ids_reused_across_distinct_papers | 0 |
| raw_index_count_mismatches | 0 |
| raw_index_missing_references | 0 |
| raw_index_missing_caches | 0 |
| uncovered_index_pagination_urls | 0 |
| translated_urls_not_fetched | 0 |
| translated_cards_missing_records | 0 |
| translated_response_missing_caches | 0 |
| unsupported_translated_identities | 0 |

CSV/checkpoint count match: True. Full URL coverage verified: **False**, because unavailable URLs remain. [Coverage JSON](examside_questions.coverage.json).

## Failed pages and limitations

- All 190 failed URLs returned HTTP 404 in both the main pass and the separate retry: 182 civil-services links, four defence links, one GATE link and three relative links in JEE content. Of these, 187 are official sitemap entries. None is a registered chapter/paper preview reference. Their contents cannot be inferred, and whether they contain additional unique questions remains unknown.
- The complete URL/error list is retained in [the run report](examside_questions.report.json). No failure was marked done to improve coverage statistics. No pending/running queue entries remain.
- The environment permits main-site HTML. Separate terms/CDN script requests encountered environment CONNECT 403 restrictions. Extraction respects robots/access controls and does not bypass these restrictions or guess client-side keys. Source availability or content can change after capture.
- “Correct / Your answer” text on every option is ignored. Unresolved, ambiguous and conflicting keys are not fabricated. Written numeric/coordinate/statement-list key misreads were repaired from retained HTML with before/after journals.
- This covers the public inventory discovered through the saved sitemaps, indexes and navigation; hidden/unlisted/inaccessible content cannot be promised. Translation accuracy and mathematical answer correctness have not been independently established.
- No API keys, paid APIs, LLM APIs, Supabase writes or application/student/assignment changes were used for extraction. Existing unrelated repository changes were preserved.

## Reuse and publication

The complete original CSV is published losslessly as two XZ parts (94,371,840 and 69,647,564 bytes), each below GitHub’s per-file limit. [The archive manifest](examside_questions.archive.json) records part checksums and the original CSV size/SHA-256. The 3.83 GB raw CSV remains local and Git-ignored. Restore after cloning with `python webscraping/examside/dataset_archive.py restore`; verify every decompressed byte with `dataset_archive.py verify`. No Git LFS or paid storage is required. The archive round-trip/corruption regression is included in the 59 passing tests.

Keep `work/examside/all/` (SQLite checkpoint, gzip cache, robots, sitemap manifest, immutable source-snapshot manifest and repair journals) together for reproducible offline audits/resumption. Temporary outputs remain under `work/examside/`. Code, raw-HTML regression fixtures and setup are in [the scraper README](../webscraping/examside/README.md). The dependency is free `lxml` plus Python’s standard library.

After the source changes, retry with `archive.py --retry-failed` using the existing checkpoint, then rerun CSV, coverage and language audits. Never start a second checkpoint writer or overwrite retained evidence.
