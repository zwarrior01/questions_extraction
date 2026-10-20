# Inspection and validation record

## Resumed live validation — 20 October 2026

Handoff commit `883e857d2083ac182c31bb5a6ec9ae05a1a2c400` was fetched from
`codex/examside-scraper-handoff-20261020` and cherry-picked as `18632b5`, preserving
the existing working files. The original 23 synthetic tests passed, but actual
responses exposed zero-card parsing, lost header metadata, an SVG namespace error,
lost MathJax text/glyphs, keypad buttons mistaken for numerical options and the
CSV reader's 128 KiB field limit. These were reproduced and corrected.

Both robots.txt and the homepage returned HTTP 200 through the supported proxy.
General collection is allowed by the wildcard robots rule; AI training is
disallowed by the source content signal. No authentication, API key, paid service,
LLM call, CAPTCHA bypass or proxy bypass is used. Requests to the separate terms
and question-script CDN hosts were denied by the environment's CONNECT policy;
domain additions were saved for environment review, but were not yet enforced.
Extraction therefore relies on public rendered HTML and flags unavailable keys.

**59 regression tests pass:** 23 original synthetic tests, one bounded read-timeout
retry regression, one archive round-trip/corruption regression, and 34 tests backed by
actual captured HTML (including an identical-stem collision scenario). Unmodified
compressed HTTP bodies, URLs and SHA-256 hashes are in `tests/fixtures/`. The
fixtures exercise adjacent cards, tables, formulas and shared SVG glyph definitions,
English/Hindi language navigation, numerical/subjective/fill-in-the-blanks Answer
sections, multiple-correct uncertainty, diagrams, paper indexes and cross-view IDs.
Shared comprehension passages and their figures are retained in full even where
the corresponding index preview contains only the final subquestion. The coverage
audit checks that subquestion separately instead of dropping the passage.
The bulk audit also exposed a written-key bug: decimal and coordinate results
(`Answer: 4.73`, `Answer: (3, 6)`) were being read as option numbers. Real fixtures
now check those failures, explicit trailing `(Option A)` keys, `is: Option A`
conclusions and `Option B: 33` label/value formatting. Bare numeric results do not
establish option positions. Derived answer fields were recomputed offline with
before/after journals under `work/examside/all/written-answer-repairs/`; original
question, option and explanation content was preserved. Five wrongly read keys
were corrected and nine ambiguous keys withdrawn from the original repair snapshot.
The broader corpus also exposed a single-correct question whose conclusion was
`A and C Only` (statement content, not option A). A real regression fixture verifies
that such continuations remain unresolved unless the source names an option.
A genuine image-only TS EAMCET stem was captured during the full run and added as
a regression fixture: its markup and image URL are preserved, it is flagged as
image-only rather than missing, and no transcription is fabricated. The original
synthetic image-only test remains as well.
Another real four-card Hindi fixture checks that storing its first translated
question cannot mark the whole page covered. Every linked translated practice page
is fetched, and the coverage audit independently rejects any merely inferred
translated-page coverage.
Another captured page requested Bengali while all four cards offered only English
and Hindi. The runner now preserves a carried locale on Next only while that
locale is offered on the current question cards. Otherwise it follows the source's
literal Next link and continues collecting all advertised language choices. This
prevents unsupported locale parameters spreading across unrelated question banks.
Supported Hindi pagination and the four-card coverage guard remain tested.
English language-switch links now retain obligations for every advertised native
question ID. A known first English card cannot hide three missing counterparts;
a real four-card regression checks reopening, guarded coverage and idempotency.
An offline comparison of 13,641 cached English/translation response pairs found
17 pairs with different native card sequences; another 9,726 translated responses
had no matching cached English URL. The reason for the differences is unknown
(ordering or source updates are possible). The runner therefore retains direct
retrieval of translated pages rather than assuming their adjacent cards match an
English response. Evidence: `work/examside/all/language-card-sequence-proof.json`.
A real WB JEE Bengali response exposed another adjacent-card case: one translated
card was followed by an English-only card without a language selector. Language is
now taken from each card, with English as the source fallback. The offline
`repair_language_fallbacks.py` migration journals and merges false translation
identities using cached evidence. Its regression verifies dry-run safety and
idempotency. The coverage audit independently rereads every translated response,
checking both missing cards and unsupported translation identities.
The final audit found 64 references whose rows had been merged before their
indexes: their native ID fields in the references were blank. Audit resolution
requires one exact exam/paper/math-and-image-aware stem match and the same retained
record pointer; ambiguous or cross-exam matches fail. No row is invented.
Another 83 Hindi rows were supported by earlier sample captures, rather than the
newer bulk response for the same URL. Their exact native IDs, actual per-card
language and original question HTML were compared with production rows. Forty-one
immutable responses are retained under `work/examside/all/source-snapshots/`, with
URLs, original cache paths and body hashes. Audits read and hash-check these
responses without replacing bulk snapshots. Regressions reject corrupted evidence,
ambiguous aliases and missing rows in retained snapshots.
The independent coverage audit also rereads raw chapter/paper sections, compares
their stated question totals with all preview cards, and checks that every preview
has a registered extraction reference. Regression cases detect both a dropped
reference and a changed source count. These checks run across the whole saved site,
in addition to the complete sample-paper comparisons below.

All five bounded smoke samples pass CSV audits. Complete paper comparisons check
EVERY source question ID and its math/image-aware stem against the raw paper index:

| Paper | English | Hindi | Missing / extra / stem mismatch | Source answers explicit / unresolved |
|---|---:|---:|---|---|
| JEE Main 2026, 8 April evening | 75 | 75 | 0 / 0 / 0 | 70 / 80 |
| GATE CSE 2026, Set 2 | 65 | — | 0 / 0 / 0 | 26 / 39 |
| NEET 2025 | 180 | 180 | 0 / 0 / 0 | 8 / 352 |

These are full-paper source comparisons, not independent answer-key verification.
English/Hindi keys are collected only from explicit attributes, literal source
conclusions or dedicated Answer sections. Generic hidden Correct/Your answer badges
are never keys. A single letter in a multiple-correct explanation is insufficient.
Similar stems do not prove identity: 144 ambiguous alias groups were identified
during discovery and queued for direct retrieval, rather than speculative merging.

The full crawl has read all 97 published sitemaps (91,969 entries before URL
deduplication) and follows additional public index, question and language links.
The all-exam pass and a failed-page retry finished at 128,277 CSV rows. All 190
failed URLs returned HTTP 404 twice, so the report remains partial and full-site
coverage is not claimed. Final measured results are in
[`data/examside_questions.audit.md`](../../data/examside_questions.audit.md).
Run `validate_csv.py`, `audit_languages.py` and `audit_coverage.py` after any new
collection. The latter
compares official URLs, indexed source IDs/stems, exam coverage and CSV/checkpoint
counts instead of inferring completeness from queue exhaustion.
The final runner also fills blank subject/chapter fields from another language
version only when the exam and native question ID match and sibling values agree.
This repair is journaled, transactional and idempotent; it preserves question,
option, answer and explanation content. Tests reject cross-exam and conflicting
metadata. Fields without supported source metadata remain flagged.
`audit_languages.py` independently checks advertised native-ID/language pairs from
cached card headers. It can detect a missing language version even if its source
URL was fetched successfully. Its report separates source availability assertions
from independent translation or answer-key verification.
The resumed bulk run encountered a socket read timeout on one page. Transport
retries now cover read timeouts as well as wrapped connection errors; exhaustion
remains bounded. Failed pages are retried after the main discovery pass.

Reproduce complete paper comparisons without network access:

```bash
.venv/bin/python webscraping/examside/compare_paper.py \
  --state work/examside/papers/jee-main \
  --paper https://questions.examside.com/past-years/year-wise/jee/jee-main/jee-main-2026-online-8th-april-evening-shift
```

Parser corrections can be applied to saved responses with `archive.py --replay-cache`
(plus the matching `--state` and `--output`). Never run a replay/export writer against
an actively written checkpoint. Source-question IDs and evidence remain preserved.

The sections below record the original handoff's earlier, blocked attempt.

## Original handoff: manual browser inspection

Inspected on 20 October 2026 using the available browser reader, which exposes
page text and links but not raw HTML. These observations informed the crawler's
route handling and semantic parser. They do not validate its raw HTML selectors.

| Case | Observed structure |
| --- | --- |
| [Homepage](https://questions.examside.com/) | Multiple exam families, plus CBSE; separate chapter-wise and paper-wise entry links |
| [JEE Main paper index](https://questions.examside.com/past-years/year-wise/jee/jee-main) | Years and dated paper links |
| [JEE Main sample paper](https://questions.examside.com/past-years/year-wise/jee/jee-main/jee-main-2026-online-8th-april-evening-shift) | Subject sections listing 25 Chemistry, 25 Mathematics, 25 Physics questions |
| [JEE Main paper practice page](https://questions.examside.com/past-years/year-wise/jee/jee-main/jee-main-2026-online-8th-april-evening-shift/mnsik6vv) | Multiple adjacent question cards, English/Hindi links, answer controls, separate explanation headings and Next navigation |
| [JEE Physics chapter index](https://questions.examside.com/past-years/jee/jee-main/physics) | Chapter links grouped under units such as Mechanics and Electricity |
| [Units & Measurements](https://questions.examside.com/past-years/jee/jee-main/physics/units-and-measurements) | Type groups, paper metadata, historical counts/weightage tables, question links using a different `/question/` route |
| [JEE chapter question](https://questions.examside.com/past-years/jee/question/pa-new-unit--alpha--of-length-is-chosen-such-that-it-jee-main-physics-units-and-measurements-bmoapcrwhuqsejpo) | Several adjacent cards; title contains chapter/subject; sidebar links group Numerical/single-correct/multiple-correct types |
| [NEET sample paper](https://questions.examside.com/past-years/year-wise/medical/neet/neet-2025) | Paper overview, subject question links and language availability |
| [GATE CSE sample paper](https://questions.examside.com/past-years/year-wise/gate/gate-cse/gate-cse-2026-set-2) | 55 GATE CSE and 10 General Aptitude questions, including numerical and multiple-correct wording |
| [GATE practice page](https://questions.examside.com/past-years/year-wise/gate/gate-cse/gate-cse-2026-set-2/mmz0zl84) | Alternate year-wise practice route with a short question identifier |
| [SSC Important Days](https://questions.examside.com/past-years/ssc/ssc-cgl-tier-i/general-awareness/important-days) | Small chapter listing with paper/shift metadata |
| [SSC question](https://questions.examside.com/past-years/ssc/question/in-which-year-did-narendra-modi-propose-to-celebrate-a-day-f-ssc-cgl-tier-i-general-awareness-widjns0dtviagzms) | Numeric option labels, adjacent cards and bilingual links |

The browser's plain text dropped formulas from several questions. It also exposed
the words “Correct Your answer” for every option, including incorrect options.
These are why plain text alone is unsuitable for building a reliable archive.
Question bodies were not manually copied into the production CSV.

## Executed checks

- `python -m unittest discover -s webscraping/examside/tests -v`: synthetic parser,
  persistence and error-path tests; **23 tests passed**. Fixtures are explicitly
  marked synthetic.
- `python -m py_compile webscraping/examside/scraper.py`: syntax check.
- `python webscraping/examside/scraper.py crawl --max-pages 3 --attempts 1 --timeout 20`:
  stopped at the robots request with `Tunnel connection failed: 403 Forbidden`.
  The report correctly records `status: blocked`, zero rows and one pending root.
- Rechecked network access after the user reported unrestricted permissions.
  The attached environment still reported a restricted domain list, and a real
  HTTPS request still received the proxy's `403`.
- `python webscraping/examside/smoke.py --pages 3`: first probe stopped at the
  same proxy denial; its report is in `work/examside/smoke/smoke.report.json`.
- `python webscraping/examside/validate_csv.py`: returned exit code 2, correctly
  rejecting the header-only CSV as an incomplete extraction.

## Remaining live acceptance checks

1. Verify that the running environment can GET `https://questions.examside.com/robots.txt`
   and ordinary pages through its configured proxy.
2. Run `smoke.py`. Inspect the cached HTML if any representative layout produces
   zero cards, missing options, mixed question/explanation text or absent metadata.
3. Manually compare the entire 75-question JEE sample paper, 65-question GATE sample
   paper and the full NEET sample paper against CSV rows, accounting for language
   versions. Compare a chapter and paper view of the same question to confirm
   merged provenance. Test at least one numeric and multiple-correct source key.
4. Resolve or explicitly retain reported missing answer keys. The current parser
   supports explicit DOM answer attributes and unambiguous written single-option
   keys; other embedded JavaScript answer formats may need a site-specific adapter.
5. Run all-exam discovery, retry failed pages and audit the final CSV. Compare
   discovered paper/question totals per exam against the site's listings.

At the original handoff, there was no evidence of a completed live extraction.
The resumed results at the top supersede that historical status; unavailable URLs
and unresolved source keys still prevent an unconditional completeness claim.
