## New review target — Chapter 3 stored-case core

Review the new commit after `705fcfa5a08ba5d92bcddebe77035148e9154ca5`. Read [case_authoring/core/README.md](case_authoring/core/README.md) first. It supplies 97 additional questions (72 numerical, 25 decision) alongside the unchanged 27 original questions. The private uploaded PDF is not in Git; `reference-study.json` contains only metadata, item IDs and abstract patterns.

Check the new independent references, displayed-value rounding, wrong-method distinctions and dimensions; test decision retries, select-all exact grading, hints/Show me, neutral independent feedback, per-part records and saved snapshots. Confirm original grouped given-matching still works after additive multi-selection support. Inspect diagrams and graphs using only explicit stored geometry. Review `coverage.json` and concise distractor workings: scaling-derived fallback options can be weak. Mathematical checks do not establish good teaching, completeness of institute coverage or exam difficulty.

Preview `/notes/llm-case-pilot.html`; owner decisions export from `/notes/llm-case-core-review.html` and do not approve content automatically. Old chapter pools and production notes are protected by `compatibility.json`. All content stays `in_review`. No paid model calls in this batch; no database/migration/deploy/main change. Both classification definitions and the textual explanatory link in assertion/reason still need subject judgement despite independent arithmetic/geometry checks.

The agreed next step is review and a small student trial, not further chapter expansion.

---

> Review order for this batch: [CORE_GAPS_2026-10-10.md](CORE_GAPS_2026-10-10.md), then [authoring/README.md](authoring/README.md). Three identified gaps are implemented; chapter expansion is frozen. The separate 12-question draft uses no source text in its model request. Review logs include units/hint corrections and a failed Muse call.

> Current checkpoint: the three identified core assessment gaps are implemented. Chapter expansion frozen: 22 families / 65 variants / 380 served instances. See [CORE_GAPS_2026-10-10.md](CORE_GAPS_2026-10-10.md). Earlier counts below are historical; no complete exam-level or human-approval claim.

> 2026-10-10 update: whole-chapter implementation now has 19 served families / 60 variants / 340 instances. Read [the completion handover](CHAPTER_COMPLETION_2026-10-10.md) and [the updated bounded benchmark](BENCHMARK_COMPLETION_2026-10-10.md). Earlier counts and metadata-only judgements below describe previous checkpoints. All content remains in review.

# Reviewer handover: Motion in a Plane question-bank pilot (2026-10-10)

- **Repository:** `git@github.com:zwarrior01/questions_extraction.git` (GitHub: zwarrior01/questions_extraction)
- **Branch:** `pilot/qb-motion-in-a-plane`. Not merged into `main`.
- **Latest commit:** the commit that adds this file (`git log -1`). The content commits are `2f96663` (Stage 1) and
  `33028de` (Stage 2).
- **Status:** a local preview pilot. Every template and instance is `in_review`, and none is approved. Claude's review
  is not owner approval. Nothing is deployed, no migration is applied, and the `questions` table and production notes
  are unchanged. No credentials, keys or student data are in the repo; the API keys in `HANDOFF.md` are the literal
  placeholder `offline`.

## What this is

Reusable question **templates** for Class 11 Physics, *Motion in a Plane*. Each template generates question
**instances** with consistent values, answer, hints, steps, worked solutions and, for some families, a figure. Every
instance passes deterministic checks and agrees with an independently written Python reference. Students meet them as
guided practice (step by step, with hints after a retry, 5% practice tolerance on selected numerical steps) or as a
fresh question on their own (no tolerance).

## Counts (from `frontend/notes/data/qb/instances/index.json`)

**Served: 10 families, 130 instances**

| Family (version) | Instances | Variants |
|---|---|---|
| PROJ-LEVEL v3 | 20 | find_T 10, find_R 10 |
| VA-DIR v2 | 10 | projectile 5, ucm 5 |
| VEC-COMP v2 | 12 | find_x 6, find_y 6 |
| VEC-RESULTANT v2 | 12 | find_R 6, possible_R 6 |
| REL-VEL v2 (NEET-syllabus extension) | 14 | cross_drift 4, opposite 4, can_cross 6 |
| PROJ-HEIGHT v2 | 8 | find_T 4, find_R 4 |
| PROJ-COMPARE v2 | 6 | compare 6 |
| UCM-NUM v2 | 12 | find_a 4, find_a_rpm 4, spot_error 4 |
| XY-CONST v1 (Stage 2) | 20 | velocity, position, displacement, parallel, spot_error: 4 each |
| PROJ-CONSTRAINED v1 (Stage 2) | 16 | clear 6, two_angles 4, possible 6 |

**Retired: 9 earlier versions, 102 instances.** These are PROJ-LEVEL v1 and v2, and v1 of VA-DIR, VEC-COMP,
VEC-RESULTANT, REL-VEL, PROJ-HEIGHT, PROJ-COMPARE and UCM-NUM. They are kept byte-identical on disk so that saved
attempts reopen; they are not listed for new practice. On disk there are 19 templates and 232 instances in total, all
`in_review`.

## Key files

| Path | What |
|---|---|
| `frontend/notes/qb-core.js` | v1 schema, answer judging, figures |
| `frontend/notes/qb-generic.js` | v2 generic schema and every check (used by all families except PROJ-LEVEL and VA-DIR) |
| `frontend/notes/qb-solve.js`, `qb-solve.css` | the student activity (guided and fresh), records kept in localStorage |
| `frontend/notes/qb-pilot.html` | pilot page: every served family, attempts, reopening |
| `frontend/notes/notes-qb.html`, `qb-notes.js` | notes preview with practice cards (only with `?qb=1`) |
| `frontend/notes/data/qb/templates/*.json`, `instances/*.json` | templates and generated pools |
| `frontend/notes/data/qb/review/review-sheet.html` | every served instance, readable |
| `frontend/notes/data/qb/review/review-sheet-stage2.html` | only the two Stage 2 families |
| `experiments/qb/build_pool.js` | generator (`--check` confirms byte-identical rebuilds) |
| `experiments/qb/reference.py` | independent Python reference |
| `experiments/qb/muse_draft.py`, `muse/`, `muse_log.json` | Muse wording drafts, Claude's review edits, usage |
| `experiments/qb/STAGE1_FIXES.md`, `STAGE2.md` | what changed, with examples |
| `experiments/qb/COVERAGE.md`, `BENCHMARK.md` | coverage map; benchmark (provisional, Claude's classification) |
| `experiments/qb/CHECKPOINT.md`, `HANDOFF.md` | progress log; wider project handover |
| `experiments/qb/usage/USAGE_REPORT.md` | Claude token-usage findings |
| `experiments/notes_gen/tests/qb_*.test.js`, `test_qb_reference.py`, `qb_browser_check.py` | tests |

## Preview (local, read-only)

```
git checkout pilot/qb-motion-in-a-plane
python3 -m http.server 8014 --bind 127.0.0.1 --directory frontend
```
Then open:
- http://127.0.0.1:8014/notes/qb-pilot.html (all families, Guided and Fresh)
- http://127.0.0.1:8014/notes/notes-qb.html?chapter=qb-0c443508&topic=3.9&src=files&qb=1 (notes cards; topic=3.10 for
  circular motion)
- http://127.0.0.1:8014/notes/data/qb/review/review-sheet-stage2.html (and `review-sheet.html`)

No backend is needed. Attempts stay in the browser.

## Checks completed (at `33028de`; the later commits change only documentation and the usage script)

| Suite | Result |
|---|---|
| Node tests (`node --test experiments/notes_gen/tests/*.test.js`) | 91 / 91 |
| pytest (`experiments/notes_gen/tests/`) | 110 passed |
| `node experiments/qb/build_pool.js --check` | byte-identical pools |
| `python3 experiments/qb/reference.py` | agrees with every served and retired instance and every hand case |
| `qb_browser_check.py` | 65 / 65 |
| `guided_browser_check.py`, `guided_notes_check.py`, `browser_check.py` | 98 / 98, 96 / 96, 51 / 51 |
| `experiments/notes_gen/formula_check.js` | passes |

On this VPS, Chromium needs:
`LD_LIBRARY_PATH=$HOME/.local/opt/chrome-deps/root/usr/lib/x86_64-linux-gnu`.

## Unresolved issues and decisions for the owner

1. **Approval:** nothing is approved. Review against `STAGE1_FIXES.md`, `STAGE2.md` and the review sheets.
2. **Syllabus alignment is provisional:** CBSE 2026-27 was not found and NEET 2027 is not published; JEE Main sites
   block automated access.
3. **The benchmark is provisional:** short Exemplar extracts without figures or options cannot establish complete
   coverage. No NEET/JEE difficulty claim is made.
4. **XY-CONST spot-the-error:** comparing the two parallel lines can reveal the missing term. Decide whether to keep
   the variant, drop it or add a third line.
5. **Notes card:** the "recommended next" state, shown after a completed guided question, is not covered by an
   automated browser check. XY-CONST has no notes card, because section 3.8 is not in the preview fixture.
6. **PROJ-CONSTRAINED "possible":** the R_max step has no recognised wrong values, so a wrong entry gets only generic
   feedback.
7. **Earlier owner decisions still open (see `HANDOFF.md`):**
   - the provenance of the 75 LLM-converted Exemplar rows (not modified);
   - the permission basis for bulk-processing Exemplar text (none was done);
   - anonymous read access to `notes_attempts`.
8. **Claude usage:** the five-hour allowance is not visible in-session, so it cannot be reported.

## Token-usage findings (details in `experiments/qb/usage/USAGE_REPORT.md`)

- **Measured** (session transcripts): the latest session made 369 API responses. It wrote 0.70 M output tokens
  (including reasoning) and read 166.8 M cached context tokens. The median context per response was about 440 k
  tokens, with a maximum of 966 k.
- **The driver is context length times the number of steps,** not any single activity. The largest categories were:
  - the rebuild → inspect → fix loop (about 41% of context reads);
  - browser checks (11%);
  - Muse drafting and review (10%).
- Muse drafts entered Claude's context 2–3 times each (about 58 k characters in the latest session). That is real
  but minor. Muse's own cost: 7 calls, USD 0.0195.
- **Recommendations:**
  - one fresh session per batch, resumed from `CHECKPOINT.md`;
  - rebuild one family while iterating, and run the full suite only at commits;
  - a standard pool-summary script instead of ad-hoc dumps;
  - batch edits before rebuilding;
  - a one-pass Muse review record;
  - test output filtered to failures;
  - element-only screenshots.

  None of these removes a check.


## Revised architecture trial — 2026-10-10

Read `experiments/qb/case_authoring/README.md` and `report.json` first. Unlike the frozen chapter generator, this isolated trial has Muse-supplied complete tuples and option workings. The page uses `QXSolveView.walkFlow`, existing green/red/amber styles and the vector figure renderer. Additive numeric/hint support in `solve-view.js`; no solver/build engine loaded by the new preview. No production integration or DB import. Review raw replies against `review.json` (29 corrected fields), source associations against `sources.json`, and the 27 guided/independent activities. Independent maths/trace checks are authoring-only. Subject approval and exam difficulty calibration remain pending; no full chapter/Aakash equivalence claim.


## Supplied-case review fixes

Read `experiments/qb/case_authoring/FIXES.md` first. The v2 bank repairs known-mistake tolerance, worked numeric help, independent-mode answer leakage and per-part records; it supplies step grading and repairs degenerate/dimensionally wrong distractors. New instance IDs include @2; old v1 cases are archived and reopenable. `repair.py` and `fixes.review.json` distinguish editorial changes from the unchanged original Muse outputs. 17 Python, 21 Node, 10 browser tests, 261 traces and 558 maths renders pass. No new paid calls. Shared files changed: `solve-view.js` and additive selection CSS; the case adapter and independent delivery script are specific to this isolated trial. Broader unit support, complete core conversion, source/level benchmarking and student review remain pending.
