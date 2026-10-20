# Extracted datasets

`examside_questions.csv` is the single target archive for the dedicated scraper in
`webscraping/examside/`. The 3.83 GB raw CSV is generated locally and Git-ignored.
The complete dataset is published losslessly as two XZ parts below GitHub's per-file
limit, with checksums in `examside_questions.archive.json`. No Git LFS is required.
Restore the original CSV after cloning with Python's standard library:

```bash
python webscraping/examside/dataset_archive.py restore
```

`dataset_archive.py verify` decompresses and verifies all original bytes without
replacing the CSV. `pack` rebuilds the compressed publication after a new crawl.

**Current state (20 October 2026):** 128,277 rows representing 88,837 native
questions across 26 exam categories. The pass and retry finished, but 190 source
URLs still return HTTP 404. The run report intentionally remains `partial`;
full-site coverage is not claimed. CSV structural validation passes. See
[examside_questions.audit.md](examside_questions.audit.md) for counts and limitations,
plus the `.validation.json`, `.coverage.json` and `.languages.json` evidence.
Unresolved answers are JSON null, never guessed.

Run from the repository root after live page validation:

```bash
python webscraping/examside/archive.py
python webscraping/examside/validate_csv.py
python webscraping/examside/audit_coverage.py
python webscraping/examside/audit_languages.py
```

The full setup, representative probes, schema, limitations and resume commands
are documented in `webscraping/examside/README.md`. Checkpoints, raw HTML and probe
exports are kept under ignored `work/examside/`, outside this versioned dataset.
