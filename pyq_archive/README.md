# PYQ source archive — NEET UG / JEE Main / JEE Advanced

**Collected:** 2026-10-19. **Purpose:** source-only staging for later extraction, verification, and database mapping. No production changes.

## Status / limitations

- This is an **initial, intentionally incomplete inventory**, NOT all previous-year questions.
- Year-by-year JSON files cover JEE Advanced (including legacy IIT-JEE) 2007–2026, NEET UG 2013–2026, and JEE Main 2013–2026; some years are research placeholders with empty `sources`.
- Direct links point to **official exam-authority PDFs** where checked. The `SOURCES.csv` is a consolidated navigable index.
- Official JEE Advanced archive: https://jeeadv.ac.in/archive.html; 2026 question papers and annotated final keys: https://jeeadv.ac.in/.
- Official JEE Main documents and question-paper links: https://jeemain.nta.nic.in/documents/.
- Official NEET UG archive: https://neet.nta.nic.in/archive/ and https://neet.nta.nic.in/documents/.
- **No third-party coaching solutions, extracted questions/answers, or PDF binaries have been committed.** Paper PDFs/keys may be copyrighted; public access does not grant redistribution/commercial-use rights. Seek rights clearance before any redistribution or bulk publication in SadhanaPath. JEE Advanced states 'All Rights Reserved'.
- `link_status` marks source-link discovery, **not** correctness of an individual answer. Final answer keys should be matched by year, session, shift, booklet/code or question ID.
- Several JEE Advanced links are listed on the official archive but an attempted direct fetch failed; these entries have `url: null` and a reliable `landing_url`.
- **NEET 2026:** There is a re-examination; only the official final re-exam key is cataloged here. Do not pair it with the canceled May examination or provisional keys.
- **JEE Main 2026:** nine official Session 2 B.Tech question papers are indexed. Session 1 paper files, additional sessions/years, and paper-2 sets still need collection.
- **NEET 2020:** official archive contains numerous booklet and language variants; only English E1 is indexed so far.

## Additional education-provider research (2026-10-20)

The file `SECONDARY_SOURCES.csv` catalogs year-specific pages and exam archives from AglaSem, Resonance, FIITJEE, Careers360, Vedantu, Physics Wallah, Embibe and ALLEN. See `SECONDARY_RESEARCH.md` for scope limitations and provider-reported collection counts. **These records are landing-page references, not additional verified PDF files or extracted questions.** The original official PDF catalog remains unchanged.

## Folder structure

```text
pyq_archive/
  README.md
  SOURCES.csv                  # consolidated source URLs
  CATALOG_SUMMARY.json
  jee-advanced/2007.json ... 2026.json
  jee-main/2013.json ... 2026.json
  neet-ug/2013.json ... 2026.json
  tools/download_sources.py   # optional, local only; no git commit or DB write
```

Each year file is the **source of truth**. Fields include `kind` (question_paper/final_answer_key), `code`, `language`, `url`, `landing_url`, `link_status`, and `pdf_committed`.

## Working later

1. Complete source coverage; collect direct question-paper and **final** answer-key URLs for each code/shift.
2. Review download/retention and reproduction rights. Only then run the optional downloader for internal review.
3. Verify PDF integrity (hash), language, booklet and correct paper/key pair. Preserve source metadata and OCR/layout QA results.
4. Extract to reviewed structured records with figures and equations; verify against official final keys; deduplicate with existing DB PYQs.
5. Publish to the SadhanaPath DB only after a separate explicit instruction and QA gate.

**To inspect the index:** open `SOURCES.csv`, filter by exam/year, then follow `url`. Rows with a blank `url` require investigating `landing_url`.

**For local archival after permission review:** run `python pyq_archive/tools/download_sources.py --list` to print the list. Run with `--download` to save to local `pyq_archive/pdfs/`. Do not commit downloaded PDFs until redistribution permissions are confirmed. The downloader does not modify database or Git.
