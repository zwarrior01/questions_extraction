# ExamSIDE public PYQ scraper

Dedicated Python project for <https://questions.examside.com/>. It does not import
the application's AI services, read API keys, or use paid APIs. Its only external
Python dependency is the open-source `lxml` HTML parser.

**Current validation status (20 October 2026):** live Python HTTPS access works.
The handoff commit was integrated and its parser failures reproduced against actual
HTML before repair. Five bounded live probes pass CSV audits. Complete raw paper
comparisons pass for JEE Main (75 English + 75 Hindi), GATE CSE (65 English), and
NEET (180 English + 180 Hindi), including every source question ID and normalized
math/image-aware stem. Many source keys remain explicitly unresolved. The all-exam pass and one failed-page retry have finished with 128,277 rows
(88,837 native questions) across 26 exam categories. All 190 failed URLs returned
HTTP 404 again; full-site coverage remains qualified. See
`data/examside_questions.audit.md` and the JSON reports for measured coverage.
See [VALIDATION.md](VALIDATION.md) for evidence and remaining checks.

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
of **all exams linked on the website**, backed by its published sitemaps:

```bash
webscraping/examside/.venv/bin/python webscraping/examside/archive.py
```

Output: **`data/examside_questions.csv`**, one CSV, sorted by exam group, exam,
subject, chapter, year, paper, language and record ID. The accompanying
`data/examside_questions.report.json` records counts, errors, unresolved answers
and whether discovery is partial or blocked. Git tracks the lossless XZ
publication; the raw CSV, caches and checkpoints are
ignored. Two compressed parts and `data/examside_questions.archive.json` preserve
every original CSV byte while staying below GitHub's per-file limit. Restore after
cloning with `python webscraping/examside/dataset_archive.py restore`. Verification
uses `dataset_archive.py verify`; republishing uses `dataset_archive.py pack`.
These commands need only Python's standard library, with no Git LFS or API keys.

The archive runner reuses `scraper.py` and adds two bounded I/O workers, a global
request throttle, sitemap evidence, index-to-question references and tracking of
cards already retrieved on adjacent pages. SQLite commits every page; CSV export
streams rows without holding the full archive in memory, every 1,000 fetched pages
by default and on exit. Production CSV staging stays under
`work/examside/exports/` and is atomically renamed into `data/` on the same
filesystem. For a multi-gigabyte archive, `--checkpoint-every 5000`
reduces repeated CSV export work; SQLite still commits every completed page.
Ctrl+C stops gracefully. Repeat the identical command to resume.
After the queue and failed-page retry pass finish, the runner journals a final
metadata reconciliation across language versions of the same exam/native ID.
Only blank subject/chapter values with unanimous source counterparts are filled;
unsupported or conflicting values remain flagged.
Default rate is one request every 1.5 seconds across all workers, or slower if
robots.txt requires it. `--delay` changes this global interval (minimum 0.25 seconds).
HTTP retries back off and respect Retry-After; access denials/challenges stop the
run. Large archives take hours. Avoid starting duplicate writers on one checkpoint.
Language choices are read from each card. A carried locale is retained on Next
while it is offered; pages that do not offer it follow the literal source link.
The original sequential `scraper.py crawl` remains available for small scoped runs.
When merging earlier checkpoints, retain their immutable source responses under
`work/examside/all/source-snapshots/`, with URL, original-cache provenance and body
SHA-256 in its manifest. Both independent audits validate these snapshots alongside
the bulk cache; they never overwrite a newer response to the same URL. Retained
English aliases require unique exact exam, paper and math/image-aware stem
evidence, plus the existing covered-record pointer. Text similarity alone is
insufficient.

## Supervision and recovery

```bash
python webscraping/examside/scraper.py status
python webscraping/examside/validate_csv.py
python webscraping/examside/audit_languages.py
python webscraping/examside/audit_coverage.py
python webscraping/examside/validate_csv.py --strict
python webscraping/examside/archive.py --retry-failed
python webscraping/examside/archive.py --export-only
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

One row represents one source question ID, exam and language version. Distinct
source IDs are retained even if their wording resembles another question.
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
| `source_question_id` | Actual `data-qid` from each live question card |
| `svg_definitions_html` | Shared glyph definitions required to render the preserved MathJax SVG |
| `answer_html` | Dedicated source Answer section, when provided |

Fields ending in `_json` are JSON inside a properly quoted CSV cell. The CSV is
UTF-8 with BOM for Excel compatibility. `answer_json` is a list of source option
labels for MCQs, or a source-provided string/value for numeric answers. It is
`null` if unresolved.

The crawler keeps flagged rows so that missing source data is visible. It does
not guess numeric answers from explanation numbers or interpret generic hidden
“Correct” badges as answer keys. Multiple-correct questions require a complete
machine-readable key; ambiguous keys are flagged. Images are referenced by URL,
not downloaded or OCRed. Source HTML is retained as data, not executed locally.
In particular, a decimal result or coordinate pair following `Answer:` is not an
option number. Explicit `Option A` statements can identify a key; bare numerical
conclusions remain unresolved. After correcting a written-key rule, stop the writer
and use `repair_written_answers.py` (dry run, then `--apply`) to recompute only these
derived fields from saved explanations, with before/after journals.

Live chapter/paper duplicates merge by actual source ID, exam and language.
Source content is fingerprinted independently. Index references associate the same
question using its actual ID or exact math/image-aware stem plus exam and paper;
they fill missing taxonomy and preserve index provenance. Numbering is retained
per context. The older semantic-layout fallback uses a conservative content-based
identity. Similar wording alone never merges different live question IDs.

Current MathJax pages supply rendered SVG, not original TeX. `*_latex_json` stays
empty when no original annotation is available; readable text is reconstructed
from the SVG semantic tree and must not be mistaken for original LaTeX. HTML
fields preserve the parsed source markup, tables and SVG. To render those fragments,
include that row's `svg_definitions_html`. Original response bytes remain in gzip
caches keyed by source-URL SHA-256. Images are retained as URLs/markup, without OCR.

## How discovery and parsing work

1. Check public `robots.txt`. A failed check, explicit disallow, login requirement,
   challenge or access-denied response stops crawling; no bypass is attempted.
2. Read all 97 published sitemaps (91,969 entries before URL deduplication in the
   inspected snapshot), then start at the homepage, discover `/past-years/` links on the same host, and keep
   chapter, paper, practice, pagination and language URLs. Strip tracking tags and
   fragments, retaining functional query parameters. External ads/PDF services
   are not crawled.
3. Read source metadata from routes, JSON-LD breadcrumbs, paper indexes and card
   headers. Current cards are identified explicitly by `data-question`/`data-qid`;
   all adjacent cards are parsed separately. The older semantic fallback remains.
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
