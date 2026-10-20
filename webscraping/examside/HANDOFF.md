# ExamSIDE extraction checkpoint

The user resumed the paused run. The all-exam pass and a separate retry finished
on 20 October 2026. No archive writer should be left running.

- CSV: `data/examside_questions.csv`, 128,277 rows / 88,837 native questions.
- Languages: 88,837 English, 36,861 Hindi, 2,579 Bengali; 26 exam categories.
- 190 source URLs still return HTTP 404. The report stays `partial`; full-site
  coverage is not claimed. Do not mark these failures done to obtain a green audit.
- 84,836 rows have unresolved source answers; 43,441 have explicit source keys.
  Neither category is independently solved/verified. No keys are fabricated.
- CSV validation passes; consult the final coverage/language JSONs and
  `data/examside_questions.audit.md` for source checks and remaining limitations.
- 59 regression tests pass, including raw captured HTML and conservative evidence
  checks. Sample complete-paper comparisons: JEE Main 75, GATE CSE 65, NEET 180,
  plus available Hindi versions in the JEE/NEET samples.
- No paid APIs, LLM APIs, API keys, Supabase changes were used.
- The 3.83 GB raw CSV is Git-ignored locally. The complete dataset is published
  as two lossless XZ parts and a checksum manifest, each part below GitHub's limit.
  Restore with `python webscraping/examside/dataset_archive.py restore`.

## Reuse safely

Repository `/workspace/questions_extraction`, publication branch
`codex/examside-dataset-20261020` (created from local `work`). Handoff commit
883e857d2083ac182c31bb5a6ec9ae05a1a2c400 was cherry-picked as 18632b5. Preserve
unrelated pattern-pipeline files. The original CSV had zero rows; the user's
intermediate pause checkpoint had 83,234, which was resumed without discarding it.

Checkpoint: `work/examside/all/crawl.sqlite3`; raw gzip cache, robots and official
sitemap manifest beside it. Earlier sample evidence is preserved under
`source-snapshots/` with URL/provenance/body hashes. Keep these files together;
never overwrite old evidence with a new response for the same URL.

Inspect git status, README.md and VALIDATION.md first. Confirm no archive.py writer
before any mutation/export. To retry source pages after the site changes:

```bash
.venv/bin/python webscraping/examside/archive.py --delay .25 --workers 4 --checkpoint-every 5000 --retry-failed
.venv/bin/python webscraping/examside/validate_csv.py --report data/examside_questions.validation.json
.venv/bin/python webscraping/examside/audit_coverage.py
.venv/bin/python webscraping/examside/audit_languages.py
```

CSV exports atomically; SQLite commits every page. Exit 2 is expected while source
404s remain. Audit queue exhaustion, all raw indexes, exact source IDs/stems,
language declarations and retained snapshots separately. Unknown answers remain
null. Hidden Correct/Your answer labels on every option are never keys. Source
content changes and unavailable answer scripts must not be guessed around.
