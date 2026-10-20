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
- JEE Main January Session 1 now has **10 shift rows**, each with a verified secondary paper landing page and the NTA official final key, but no confirmed direct question PDF yet. NEET June 21 re-exam (180 Qs) has a published secondary source landing page and the official final key, but no confirmed direct paper PDF. The May 3 cancelled paper is tracked as historical/excluded, not treated as the scored NEET paper.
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

## Source-first completeness correction — 2026-10-20

- **23 tracker records:** 2 JEE Advanced papers; 19 JEE Main B.Tech shifts (10 January and 9 April); 1 NEET June re-exam; 1 cancelled May NEET historical source (excluded).
- **11 official question PDFs already rendered:** 2 JEE Advanced plus 9 April JEE Main. Renders are temporary workflow artifacts, not permanent stored PDFs.
- **10 January shift source landing pages located**; every shift has the same official Jan final key: https://cdnbbsr.s3waas.gov.in/s3f8e59f4b2fe7c5705bf878bbd494ccdf/uploads/2026/02/202602161216637872.pdf . A landing page does not equal a verified direct question PDF.
- **June NEET re-exam** has 180 questions and official final key https://cdnbbsr.s3waas.gov.in/s37bc1ec1d9c3426357e69acd5bf320061/uploads/2026/07/20260716131467523.pdf . Published paper candidates: https://pdf.questions.examgoal.com/past-years/year-wise/medical/neet/re-neet-2026 and https://prepp.in/neet-exam/question-paper-2026 . Their actual question PDF bytes have not yet been checked.
- **No invented questions**: the canonical `questions.csv` still has 51 question rows (48 P1, 3 P2).
- **Next source acquisition priority:** turn the 11 missing Jan/NEET landing pages into verified full-paper PDFs, match question identity/answer key IDs, then transcribe and independently review. No database writes.

## Source download gap resolved — 2026-10-20

The [missing paper staging run](https://github.com/zwarrior01/questions_extraction/actions/runs/39368871570) **downloaded and rendered 11/11 third-party PDFs**: all ten January JEE Main B.Tech shifts (21–25 pages apiece) and the 58-page June NEET re-exam compilation. URLs now recorded per shift in `papers.csv`; source type is explicitly **third-party reconstruction**. NTA final-key PDFs are recorded separately.

**All 22 active paper sources now have either official (11) or third-party (11) downloaded/rendered evidence.** The fifth column records provenance, and review images have **7-day retention**; their source PDFs were deleted from the runner. Source acquisition is NOT question extraction, answer-key verification or publication permission.

**Remain to do:** compare the third-party paper contents and option IDs against official keys; manually transcribe 2026 questions into the one master CSV, identify diagrams and make independently QA-checked crops. The canonical master still has 51 question records; do not claim the year finished.

## 2026 question review staging — 20 October 2026

A source-aware PDF diagnostic found text headers for **1,604 of the 1,605 JEE Main + NEET positions**, plus **all 51 remaining JEE Advanced Paper 2 positions**. All 1,655 provisional machine text candidates are persisted in a single **`2026_candidates_pending_review.jsonl`** file in this same flat folder, with page provenance, missing-option/figure warnings, and `NOT_VERIFIED_DO_NOT_PUBLISH` status. This is a **QA work queue**, not a second canonical question dataset or a per-paper CSV.

The 1,605th item was missing from the ExamGOAL reconstruction of **JEE Main 2026, 4 April Shift 2**. A visual comparison with the official NTA PDF identified the omitted question as **Mathematics Q12, Question ID 695278387**, the maximum of `16 sin(x/2) cos^3(x/2)`; manually transcribed as `JEEMAIN26S2-20260404-S2-NTAQ012` into `questions.csv`, first-pass status only. Because the reconstruction omitted it, its later question sequence is shifted; reconstructed question numbers **must never be assumed to equal official NTA question IDs**. Its answer **B** is now matched against the official NTA final key by exact Question ID 695278387 and correct Option ID 6952781321; independent calculus confirms the same choice. The required second visual text/diagram verification remains pending.

**Current totals:** 1,707 question positions accounted for across the 22 active 2026 papers; **52 manually transcribed first-pass rows** in canonical `questions.csv`, **1,655 unverified machine candidates** in the one JSONL review queue; **zero new fully independently verified** question rows. See `2026_candidate_audit.json` for paper-by-paper source and machine parsing checks. Do not promote any candidate to canonical verified question data without visual text/LaTeX, option/diagram, and official-answer-key ID checks. No production database changes or merge.

## Official answer identifier QA (2026-10-20)

`2026_official_answer_key_ids.json` contains a **noncanonical index** parsed from the official NTA January/April final key PDFs and NEET booklet-specific June key. JEE Main publishes question ID + correct option ID, not a globally stable letter order. The automatically parsed 19-shift index is a **matching aid that still requires structural QA**, not a ready-to-import answer bank. NEET booklet codes 50, 60, 70 and 80 were detected; *do not assume that any ExamGOAL reconstruction has the same booklet or option ordering*. Only the recovered NTA Mathematics Q12 was positively matched to official option B so far.

## Direct model-vision transcription approach (2026-10-20)

**User-requested improvement:** Use the assistant's native visual reading of the actual rendered question page as the primary transcription method. Do **not** rely on blind PyMuPDF text extraction, Tesseract, third-party OCR APIs or an imagined unattended 'assistant OCR' runner. Source pages are PNG images previously rendered from the official PDF using GitHub Actions; the model reads those images directly inside a live ChatGPT session. Python is permissible for PDF-to-page rasterization, figure cropping, resizing, checksum audits and CSV/JSONL writes; it is not the source of truth for question text or mathematical expressions.

**Pilot completed:** Official JEE Advanced 2026 Paper 2 page 10 (Physics Q1–Q3), page 11 (Physics Q4) were directly visually transcribed, including inline LaTeX/options, and appended to the **one** canonical `questions.csv`. They have `transcription_method=assistant_direct_visual_reading_no_OCR_API`, `transcription_passes=1` and `text_review_status=visually_read_once_second_pass_pending`. Provisional independently solved Physics answers C,A,B,A appear only in `solution_verification_status`/reviewer notes; `official_answer` is intentionally BLANK until matched to the final annotated key. Figures: no diagrams on these two pages. Paper 2 now has **7 first-pass transcriptions** (3 Maths + 4 Physics); master has **56 manually transcribed** rows.

**Safety and counting:** This direct-vision method is not a programmable OCR API that can independently run on GitHub Actions. The assistant must actively review pages in conversation batches. `2026_candidates_pending_review.jsonl` is a navigation/QA queue of untrusted text-layer drafts; it must NOT be imported to production or counted as finished. For each page: view image -> transcribe precise question/options/LaTeX -> preserve image-dependent drawings -> compare answer key -> second-pass verify -> only then mark done. Keep source page, method, QA flags and separate official answers.

**Current batch:** 1,707 question positions expected; after adding 4 direct-vision questions, 56 canonical first-pass rows and 1,651 remaining unverified machine candidates, with 0 independently completed second-pass verifications. Source review and final key matching still pending for many positions. No production Supabase changes.

## Verification phase — January 21 JEE Main Shift 1 (2026-10-20)

**Database completely untouched.** Source: ExamGOAL reconstructed PDF (secondary, NOT authenticated NTA question paper). Direct native model-vision reading was performed on source PNGs for the first ten Chemistry questions, preserving original `DRAFT-...` IDs. Original PDF SHA-256 was checked before each GitHub Actions crop/write run. These ten are **first-pass visual transcriptions**, not independently second-pass verified questions, and their `official_answer` values are intentionally blank pending NTA question-ID/option-ID mapping.

- Batch `2026-10-20-JAN21-SHIFT1-CHEM-VISION-Q01-Q05`: Chemistry Q1–Q5, original pages 2–3. Restored reaction formulae, coordination-complex charges, organic molecular formulas and a sulfur-containing side chain. Q4 molecular structures have a cropped options image `jee_main_2026_jan21_shift1_chem_q04_structures.png`. Preliminary reasoned choices for Q1,Q2,Q3,Q5 are C,D,B,B; **NOT verified NTA answers**.
- Batch `2026-10-20-JAN21-SHIFT1-CHEM-VISION-Q06-Q10`: Chemistry Q6–Q10, original pages 4–7. Restored text for reaction identification, coordination chemistry and thermodynamics; visually linked four more source figure crops for organic reactions (Q6), molecular structures (Q8), P–V graphs (Q9), and G-versus-dissociation graph (Q10). No official answers invented.
- The initial 75-paper scan found 31 questions with four nonempty raw machine option fields and 44 that lacked at least one option. Some are numerical-answer questions; absence of choices is NOT always an error. See `2026_first_paper_qa_report.json` and `2026_qa_priority_index.json` for detailed priority flags.
- The resumption point is **Chemistry Q11, source page 7**. Do not repeat Q1–Q10. The ledger `visual_review_batches` stores all 10 IDs and figure assets; `validate_extraction_batches.py` enforces that promoted questions retain their original machine-draft IDs.
- New totals: 1,707 canonical rows = 70 source-visual first-pass rows plus 1,637 still-unverified machine drafts. **0 independently final-verified rows.** The original 60 first-pass rows remain unchanged except previously documented official answer corrections. No production Supabase data, deployment or PR merge changed.

Run evidence: [first 5 QA and figure crop](https://github.com/zwarrior01/questions_extraction/actions/runs/39388175135), [second 5 and four image panels](https://github.com/zwarrior01/questions_extraction/actions/runs/39389057188), [refreshed priority index](https://github.com/zwarrior01/questions_extraction/actions/runs/39389172423).
