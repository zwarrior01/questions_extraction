# Extracted datasets

`examside_questions.csv` is the single target archive for the dedicated scraper in
`webscraping/examside/`. Its `.gitignore` exception allows versioning this file.

**Current state:** header only, zero extracted questions. Python requests to the
source were denied by the environment proxy. See `examside_questions.report.json`
for the recorded attempt. This is not a completed dataset.

Run from the repository root after live page validation:

```bash
python webscraping/examside/scraper.py crawl
python webscraping/examside/validate_csv.py
```

The full setup, representative probes, schema, limitations and resume commands
are documented in `webscraping/examside/README.md`. Checkpoints, raw HTML and probe
exports are kept under ignored `work/examside/`, outside this versioned dataset.
