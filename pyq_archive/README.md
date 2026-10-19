# PYQ Archive — SadhanaPath

**Status:** source-discovery staging, not a complete question bank. Organized 2026-10-20.

## Where to start

- [NEET UG](exams/neet-ug/) — year-wise source manifests
- [JEE Main](exams/jee-main/) — year-wise source manifests
- [JEE Advanced and legacy IIT-JEE](exams/jee-advanced/) — year-wise source manifests
- [Coverage snapshot](catalog/coverage.json)
- [Workflow / QA gates](WORKFLOW.md)
- [Coding-agent handoff](AGENT_HANDOFF.md)
- [Manifest schema](schemas/exam-year.schema.json)

Example: `exams/jee-main/2026/sources.json`. Each year file is the **only editable source of truth** for that exam/year. Original CSVs are immutable provenance snapshots.

## Layout

```text
pyq_archive/
  exams/<exam>/<year>/sources.json   # EDIT THESE for ongoing source discovery
  catalog/coverage.json              # historical snapshot; CLI gives live counts
  schemas/exam-year.schema.json       # data-contract reference
  source_snapshots/official_2026-10-19/ # original official-only year files
  SOURCES.csv                         # original official CSV, preserved
  SECONDARY_SOURCES.csv               # original institute references, preserved
  SECONDARY_RESEARCH.md               # original research notes, preserved
  CATALOG_SUMMARY.json                # original historical counts, NOT live
  WORKFLOW.md, AGENT_HANDOFF.md
  tools/archive.py                    # offline validation, reports and CSV export
  tools/download_sources.py           # optional local-only, opt-in PDF fetch
  tests/test_archive.py               # regression tests
  pdfs/                               # locally ignored; no PDFs committed
```

## What exists

**214 source records**, not 214 question papers: 75 exam-authority entries, including 70 candidate direct PDF URLs (61 paper entries and 9 key entries) plus 5 direct URLs unresolved; and 139 institute/year landing-page leads. The latter are NOT direct PDFs. The directory has 49 exam/year manifests, including older IIT-JEE resource leads.

**No PDFs committed, no paper contents extracted, no individual question counts known.** Some previous link labels sounded verified, but no file-by-file HTTP/content checks are recorded. All current direct URLs therefore carry `candidate_pdf_unchecked`. Do not infer that an official-looking URL resolves successfully.

Original CSVs remain unchanged at their paths for existing bookmarks and reference checks. Original official-only year JSON files have been moved (unchanged) under `source_snapshots/` so new agents do not confuse them with canonical manifests.

## Commands from repository root

```bash
python pyq_archive/tools/archive.py validate
python pyq_archive/tools/archive.py stats
python pyq_archive/tools/archive.py next --exam neet-ug --year 2025
python pyq_archive/tools/archive.py export --output /tmp/pyq-index.csv
python -m unittest discover -s pyq_archive/tests -v
python pyq_archive/tools/download_sources.py --list --exam jee-advanced --year 2026
```

PDF downloads require explicit `--download --confirm-authorized-use`, and are stored locally under ignored `pdfs/`; they never modify Supabase or Git. Only retain/redistribute content with appropriate rights; institute worked solutions and original exam papers may have independent copyright restrictions.

**Boundaries:** no production deployment, no DB writes, no changes to existing questions, no merging the PR without review. Validate keys against the correct final official key, never just a coaching institute's answer.
