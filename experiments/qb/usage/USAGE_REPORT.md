# Claude usage in the question-bank pilot: findings (2026-10-10)

**Sources.** The Claude Code session transcripts for this pilot, summarised by `session_usage.py` in this folder. The
transcripts themselves stay in `~/.claude/projects/…` and are not copied into the repo. The per-session summaries are
`session_*.json`, and the count of how often Muse files entered my context is `muse_reads.json`. Muse usage is in
`experiments/qb/muse_log.json`.

**What is measured and what is not.**
- *Measured:* the token counts the transcript records for each API response (input, cache write, cache read and
  output), counted once per response.
- *Not available:* the five-hour allowance, how much of it was used, and how the allowance weights cache reads
  against output. No tool in this session shows them, so no allowance percentage is given.
- *Estimates (labelled):* tool-result sizes are counted in **characters**, not tokens. A rough rule of thumb is about
  4 characters per token for English and code; this is an estimate, not a measurement.

## 1. Measured totals (three pilot sessions)

| Session | API responses | Output tokens (incl. reasoning) | Cache-read tokens | Cache-write tokens | Context per response: median / max |
|---|---|---|---|---|---|
| `5a28f3da` (Phase A) | 286 | 282,793 | 87.6 M | 1.09 M | 323 k / 561 k |
| `68f2ecb4` (expansion, batches 1–4) | 194 | 318,459 | 33.4 M | 0.66 M | 193 k / 318 k |
| `3db941c8` (review, Stage 1, Stage 2) | 369 | 704,154 | 166.8 M | 2.56 M | 439 k / 966 k |

Uncached input is negligible (under 1,000 tokens per session).

## 2. What consumes the most (session `3db941c8`)

**The main driver is the size of the context, multiplied by the number of steps.** Every tool call is one API
response, and each response re-reads the whole conversation so far: about 440 k tokens at the median, and up to
966 k. So any output that enters the context, such as a pool dump, a diff or a test log, is paid for again on every
later step until the context is compacted. That is why cache reads (166.8 M) are about 240 times the output (0.70 M).

Responses grouped by the tool they called. "Output" includes the reasoning written before that call.

| Activity | Responses | Output tokens | Cache read | Share of cache read |
|---|---|---|---|---|
| Rebuilding pools and running the reference (`build_pool.js`, `reference.py`) | 67 | 71 k | 34.5 M | 20.7% |
| Inspecting pools and data (`python -c`, `grep`, `sed`) | 100 | 157 k | 33.2 M | 19.9% |
| Browser checks and screenshots | 44 | 46 k | 18.1 M | 10.9% |
| Muse (skeletons, drafts, merge, review) | 22 | 73 k | 16.6 M | 10.0% |
| Other shell commands | 25 | 55 k | 12.4 M | 7.4% |
| Unit tests (node, pytest) | 27 | 35 k | 12.2 M | 7.3% |
| Writing files (templates, docs, tests) | 23 | 165 k | 9.2 M | 5.5% |
| Edits by script / Edit tool | 22 | 36 k | 10.0 M | 6.0% |
| Final replies, git, web, reading files, other tools | 39 | 67 k | 20.4 M | 12.2% |

Sizes of tool results (characters, not tokens):

| Activity | Results | Characters |
|---|---|---|
| Inspecting pools and data | 114 | 353 k |
| Rebuild and reference output | 68 | 72 k |
| Muse files | 23 | 58 k |
| Reading files | 17 | 48 k |
| Browser checks | 46 | 45 k |
| Web search | 8 | 28 k |
| Tests | 30 | 11 k |

Answers to the questions:
- **Reading files:** small directly (17 reads), but each read stays in the context and is re-read on every later step.
- **Reasoning and writing code:** this is most of the *output* (Write 165 k, inspection steps 157 k), but output is
  under 0.5% of the tokens processed.
- **Reviewing Muse drafts:** about 10% of cache reads, 22 steps.
- **Tests and tool output:** pool inspection is the largest single source of context (353 k characters, roughly 90 k
  tokens *(estimate)*). Unit tests are small, because their output was filtered to pass/fail lines.
- **Browser checks:** 11% (44 steps, including debugging the check itself and screenshots).
- **Repeated debugging:** the rebuild → inspect → fix loop (about 167 steps, 41% of cache reads) is the largest
  category.

## 3. Necessary versus reducible work

**Necessary:** writing the templates and tests; one rebuild and one reference run per real change; reading each
Muse draft once in full against the physics; one full suite run before each commit; one visual check per new
question type.

**Reducible (observed in this session):**
1. **Rebuild loops.** There were 67 rebuild/reference steps. Several were one-line fixes, each followed by a full
   rebuild of all ten families and a fresh inspection. Each step costs a full context read, about 440 k tokens at the
   median.
2. **Ad-hoc pool inspection.** There were 100 one-off `python -c` dumps, and some printed whole instances when one
   field was needed.
3. **Re-reading the same files.** The rel_vel skeleton was read 4 times, and several Muse drafts and reviews 2–3
   times, partly because the context was compacted and partly because of re-checks.
4. **Debugging the harness rather than the content.** Examples: the browser check failing on a missing library path,
   a too-narrow test pattern, and the sed quoting in an edit. Each fix costs several full-context steps.
5. **Very long sessions.** One session reached 966 k tokens of context. After the halfway point, every step costs
   about twice as much as early in the session.

## 4. Is Muse output read into the context more than once?

Yes, but it is a small share. Each draft (`*.muse.json`) entered the context **2–3 times** (for example, rel_vel 3,
xy_const 2, proj_constrained 2), adding about 58 k characters in this session. The raw replies (`*.muse.raw.txt`,
11–20 k characters each) were never read in full; only a 747-character excerpt was read once while debugging the
JSON. The repeats came from (a) reading the draft, then reading it again to write the review record, and (b)
re-reading after context compaction. Muse's own spend is separate and small: 7 calls, USD 0.0195 at the confirmed
price.

## 5. Recommendations for future batches (correctness unchanged)

1. **One session per batch, started fresh from `CHECKPOINT.md`.** Context size is the dominant cost, so short
   sessions cost less per step. Hand over through the checkpoint, not through a long conversation.
2. **Make the summary scripts the standard way to look at results**, instead of ad-hoc dumps. For example:
   - `build_pool.js` already prints one line per family;
   - add a `--family <id>` option that rebuilds and checks only the family being changed, then run the full
     rebuild and `--check` once before the commit;
   - a small `pool_summary.py <family>` that prints answer spread, repeats and outcome-by-setting tables, so the
     standard pool-quality questions take one command.
3. **Batch the edits:** collect several fixes and then rebuild once, rather than rebuild after each fix.
4. **Muse review in one pass:** produce the review record with a script that lists only the changed fields, read the
   draft once, and never re-print the full draft.
5. **Filter test and browser output** to failures and the summary line (already done for most suites). Keep the
   browser check's environment (`LD_LIBRARY_PATH`) in a wrapper script so it is not rediscovered.
6. **Full suites only at commit points.** Between commits, run only the test file and family that changed. The
   deterministic checks (engine checks, the independent reference and `--check` reproducibility) still run on every
   rebuild of the family, so correctness checking is not weakened.
7. **Screenshots:** capture only the element under review. A full-page capture was unreadable and had to be redone.
