# ExamSIDE public PYQ scraper

Dedicated Python project for <https://questions.examside.com/>. It does not import
the application's AI services, read API keys, or use paid APIs. Its only external
Python dependency is the open-source `lxml` HTML parser.

**Current validation status:** browser inspection was possible, but this session's
Python HTTP requests received an environment proxy `403 Forbidden`. The production
CSV currently contains a header and **zero questions**. The parser has passed
synthetic regression tests; its selectors have **not** been validated against raw
live ExamSIDE HTML. Do not treat this as a completed or live-verified extraction.
See [VALIDATION.md](VALIDATION.md) for evidence and the remaining checks.

## Install and run

From the repository root, with Python 3.10 or newer:

```bash
python -m venv webscraping/examside/.venv
webscraping/examside/.venv/bin/python -m pip install -r webscraping/examside/requirements.txt
webscraping/examside/.venv/bin/python -m unittest discover -s webscraping/examside/tests -v
```

Windows users can use `webscraping/examside/.venv/Scripts/python.exe` in place of
the `bin/python` path. The rest of the arguments are the same.

First run the bounded representative probes:

```bash
webscraping/examside/.venv/bin/python webscraping/examside/smoke.py
```

This tests up to six pages each from a JEE paper, JEE chapter, NEET paper, GATE
paper and SSC chapter. Probe CSVs and reports stay under `work/examside/smoke/`;
they do not overwrite the production CSV. Inspect `smoke.report.json` and compare
several extracted questions, options, equations and explanations against the
original pages before starting the full crawl. A positive probe does not establish
that every question type, exam or language works.

Once access and the page selectors have been validated, start or resume discovery
of **all exams linked on the website**:

```bash
webscraping/examside/.venv/bin/python webscraping/examside/scraper.py crawl
```

Output: **`data/examside_questions.csv`**, one CSV, sorted by exam group, exam,
subject, chapter, year, paper, language and record ID. The accompanying
`data/examside_questions.report.json` records counts, errors, unresolved answers
and whether discovery is partial or blocked. The `.gitignore` exception permits
this CSV to be versioned; caches and checkpoints are ignored.

The crawler saves after every page and exports after every 20 pages and on exit.
Ctrl+C stops gracefully. Repeat the identical command to resume. Default rate:
one request every 1.5 seconds, or slower if required by robots.txt. Large archives
can take many hours or days; this is a sequential crawler.

## Supervision and recovery

```bash
python webscraping/examside/scraper.py status
python webscraping/examside/validate_csv.py
python webscraping/examside/validate_csv.py --strict
python webscraping/examside/scraper.py crawl --retry-failed
python webscraping/examside/scraper.py export
```

The validator rejects an empty CSV, broken JSON, duplicate IDs, malformed options,
and invalid answer labels. `--strict` also fails on unresolved answers or any
quality flags. `status` and `export` work offline. Failed URLs and error messages
appear in the run report; unknown layouts are cached for debugging and marked as
failed rather than counted as successfully extracted.

To work in bounded batches, add `--max-pages 500`. Exit code **2** means blocked,
empty, partial or failed discovery; code **0** means the configured queue was
exhausted successfully. Queue exhaustion alone does not prove complete site
coverage or fully resolved answer keys. Ctrl+C returns **130**.

To extract only a specific exam or paper, use a separate checkpoint and explicit
output so the all-exams CSV is not replaced:

```bash
python webscraping/examside/scraper.py --exam neet --state work/examside/neet --output work/examside/neet/questions.csv
python webscraping/examside/scraper.py --seed https://questions.examside.com/past-years/year-wise/gate/gate-cse/gate-cse-2026-set-2 --state work/examside/gate-sample --output work/examside/gate-sample/questions.csv
```

`--exam` accepts URL slugs, can be repeated, and is applied during link discovery.
`--seed` can be repeated and confines discovery to those roots and their linked
canonical question routes. A checkpoint cannot be reused with a different scope.

## What the CSV preserves

One row represents one language version of a question appearing in an exam paper.
It includes:

| Columns | Meaning |
| --- | --- |
| `exam_group`, `exam`, `subject`, `chapter`, `paper`, `year`, `language` | Filterable source metadata; exam/group values use route slugs |
| `question_type`, `question_number` | Original type and displayed number; numbering can differ by view |
| `question_text`, `question_html` | Readable text and preserved HTML, including tables and diagrams |
| `options_json`, `option_a` … `option_d` | Every option with label/text/HTML; convenience columns contain the first four in source order |
| `answer_json`, `answer_status`, `answer_source` | Explicit source key or JSON `null` when it cannot be established |
| `explanation_text`, `explanation_html` | Source explanation, without asking an AI to solve it |
| `question_latex_json`, `explanation_latex_json` | Original LaTeX annotations, where the HTML provides them |
| `image_urls_json` | Original media URLs for question, options and explanation |
| `source_urls_json`, `contexts_json` | All merged provenance, including view-specific numbering |
| `quality_flags_json` | Missing metadata/options, unresolved keys and source key conflicts |
| `record_id`, `content_sha256`, `scraped_at` | Deduplication identity, normalized content digest and UTC collection time |

Fields ending in `_json` are JSON inside a properly quoted CSV cell. The CSV is
UTF-8 with BOM for Excel compatibility. `answer_json` is a list of source option
labels for MCQs, or a source-provided string/value for numeric answers. It is
`null` if unresolved.

The crawler keeps flagged rows so that missing source data is visible. It does
not guess numeric answers from explanation numbers or interpret generic hidden
“Correct” badges as answer keys. Multiple-correct questions require a complete
machine-readable key; ambiguous keys are flagged. Images are referenced by URL,
not downloaded or OCRed. Source HTML is retained as data, not executed locally.

Duplicates across chapter and paper views merge only when exam, paper, language,
question content and options agree. Questions from different papers remain
separate. Incomplete metadata prevents aggressive cross-page merging; inspect
quality flags for possible remaining duplicates.

## How discovery and parsing work

1. Check public `robots.txt`. A failed check, explicit disallow, login requirement,
   challenge or access-denied response stops crawling; no bypass is attempted.
2. Start at the homepage, discover `/past-years/` links on the same host, and keep
   chapter, paper, practice, pagination and language URLs. Strip tracking tags and
   fragments, retaining functional query parameters. External ads/PDF services
   are not crawled.
3. Read source metadata from the route, question title and question card header.
   Find question cards around the explanation heading and answer controls.
   Separate options from question and explanation; preserve original HTML and
   replace duplicate KaTeX rendering with its LaTeX annotation in readable text.
4. Store normalized rows and provenance in a local SQLite checkpoint. Export a
   single deterministic CSV and a coverage/quality report.

The link graph only covers publicly linked material. It cannot establish coverage
of unlinked, login-only or dynamically hidden content. Public page templates can
change, so unexplained zero rows or missing options require parser investigation.

Inspect a saved raw HTML file without network access:

```bash
python webscraping/examside/scraper.py parse-file --html work/examside/sample.html --url https://questions.examside.com/past-years/year-wise/gate/gate-cse/gate-cse-2026-set-2/mmz0zl84
```

Raw responses are cached as `work/examside/all/cache/<url-sha256>.html.gz`. Use the
page URL in the report/checkpoint to identify the hash. Keep TLS verification and
normal environment proxy settings enabled. If the environment proxy returns
`CONNECT tunnel failed: 403`, apply the network configuration to the running cloud
environment and verify access before retrying.
