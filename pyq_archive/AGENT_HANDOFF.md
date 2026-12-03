# PYQ collection — coding-agent handoff

**2026-10-20 · questions_extraction · draft PR #10 · branch data/pyq-source-archive-2026-10**

## What was changed

The 75 original exam-authority PDF/link records and 139 secondary education-provider year-index records were normalized into 49 `exams/<exam>/<year>/sources.json` manifests, 214 total source leads. The original 48 authority-only year JSON files are preserved verbatim in `source_snapshots/official_2026-10-19/`. The original CSV research snapshots remain at their historical paths, unchanged.

DO NOT treat 139 provider entries as 139 actual PDFs; each is a website/year lead. DO NOT treat 61 question-paper direct URL entries as 61 downloaded or verified papers; language variants and broken URLs may occur. All direct links are **candidate PDF URLs, unchecked**.

## Next actions

1. Run `python pyq_archive/tools/archive.py validate`, `stats` and the regression tests.
2. Resolve year-specific institute pages to actual paper URLs, prioritizing NEET 2013–2026 and JEE Main 2013–2025, including every shift, set and language.
3. Validate all 70 candidate official PDF URLs and 5 missing official URLs. Match original source year and actual paper identity.
4. Preserve `provenance`, and add review evidence, booklet, date, shift, exam variant, code and final-key counterpart before any download.
5. Review local storage/redistribution rights first; then optionally fetch authorized files with the manual downloader (not automatically).
6. Record download byte size, SHA256 and manual PDF/image QA. Build extraction of questions, options, equations, figures, and matched answer keys in a later PR.
7. Compare against existing SadhanaPath DB questions using read-only checks; request approval before *any* production DB insert or modification.

## Safety

No changes to `main`, main_server, production, deployment, Supabase or existing question tables were requested or performed in this organization phase. Do not silently ingest sample papers, rely on memory-based reconstructions, or confuse coaching keys with final exam authority keys. Do not merge this draft PR without review.

## Success criteria

One canonical year file for every research year; every old source record recoverable by CSV row; origin and link type explicit; counts and quality gates auditable without network; no new PDF binary or live-data effect.
