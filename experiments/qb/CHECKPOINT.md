## Current stopping point — stored-case Chapter 3 core, 2026-10-10

The uploaded three-chapter reference was studied for abstract reasoning only. App Chapter 3 (Motion in a Plane; printed source Chapter 4) now adds 97 stored questions in 16 families to the unchanged 27-question trial. All 124 remain in review. Read [case_authoring/core/README.md](case_authoring/core/README.md), `coverage.json`, `validation.json`, `report.json` and `compatibility.json`. Preview `/notes/llm-case-pilot.html`; owner review `/notes/llm-case-core-review.html`.

New coverage includes vector operations/angles/averages, r(t), trajectory equation, height/inverse/obstacle cases, period-based circular motion, graph slope/area, diagrams, multi-selection and assertion/reason. Runtime presents stored values only; offline authoring and independent validation do arithmetic. No additional Muse calls or cost. Codex counters unavailable. Source PDF/text stays outside Git; no source wording/solutions/figures copied or sent to Muse.

**Next action: review this finite core batch, then try it with students.** Do not expand advanced patterns or the other two chapters now. No institute/exam equivalence, mastery or human approval claim. Existing pools, original 27 cases and production notes are unchanged; no database write, migration or deploy.

---

## Latest checkpoint — supplied-case review fixes

The shared grading/interaction and current 27-question trial are repaired as v2. Read `case_authoring/FIXES.md` and `fixes.review.json`. 17 Python, 21 Node and 10 browser checks pass; 261 arithmetic traces, 558 math renders, no wrong-method coincidences. v1 is archived and saved questions reopen. Additional Muse calls/cost: zero; Codex billing unavailable. The old 380-question pool and production notes are unchanged. Next: inspect the uploaded chapter reference, consolidate core-pattern coverage, then convert the remaining useful older families; do not claim the whole chapter is finished.

## Latest checkpoint — 2026-10-10 supplied-case trial

The owner revised the architecture: the LLM supplies complete case sets, answers, options and concise working; existing tools present them. New isolated trial: `experiments/qb/case_authoring/README.md`, preview `frontend/notes/llm-case-pilot.html`. Six families, 18 case sets, 27 instances, all in review. Earlier frozen chapter pools are unchanged. Actual Muse totals including one empty response: 4,748 input / 88,426 completion tokens, $0.01816. Runtime model calls: zero. Independent authoring checks: 261 traces; 10 Python, 10 Node, 5 browser tests; 552 maths renders. Codex billing counters unavailable. Next: owner review, then measure case-only expansion before estimating curriculum-scale savings.

> Authoring trial started after the chapter freeze: [authoring/README.md](authoring/README.md). Three abstract blueprints; one Muse wording trial; 12 independently checked drafts kept outside the served chapter pool. Next action is human review, not further chapter expansion.

> Current checkpoint: the three identified core assessment gaps are implemented. Chapter expansion frozen: 22 families / 65 variants / 380 served instances. See [CORE_GAPS_2026-10-10.md](CORE_GAPS_2026-10-10.md). Earlier counts below are historical; no complete exam-level or human-approval claim.

> 2026-10-10 update: whole-chapter implementation now has 19 served families / 60 variants / 340 instances. Read [the completion handover](CHAPTER_COMPLETION_2026-10-10.md) and [the updated bounded benchmark](BENCHMARK_COMPLETION_2026-10-10.md). Earlier counts and metadata-only judgements below describe previous checkpoints. All content remains in review.

# Pilot expansion checkpoint

Claude usage: **not visible** in this Claude Code session (no tool reports the five-hour allowance or its reset time),
so work goes in small batches with this file updated after each one. To resume in a new session: read this file and
`experiments/qb/COVERAGE.md`, then continue at "Next action".

Branch: `pilot/qb-motion-in-a-plane`. Nothing deployed; no migration applied; questions table and production notes
untouched.

## Done
- Batch 0: sources checked (NMC syllabus read; NTA 403; Exemplar tags), coverage map and priorities
  (`COVERAGE.md`), Muse integration inspected (configured: `META_API_KEY` set, endpoint api.meta.ai/v1,
  model `muse-spark-1.3-contributor`).

- Batch 1 (committed): generic schema `qx-qb-template/v2` in `frontend/notes/qb-generic.js` (rule-checked and
  multiple-correct choices, parameter units, context limits by kind, alternative paths, figure builders); additive
  `powers` on the guided engine's product step; VEC-COMP (find_x, find_y: 4 + 4) and VEC-RESULTANT (find_R,
  possible_R: 4 + 4); Python references; review sheet; `qb_generic.test.js` (7). All suites green (Node 67,
  pytest 109, qb browser 48, guided 98/96, reference 66 instances + 21 hand cases).

- Batch 2 (committed): REL-VEL (cross_drift, opposite, can_cross: 4 each), the taxonomy-gap topic. Structure,
  numbers and truth rules by Claude; wording drafted by Muse in ONE call (5,776 in / 10,530 out tokens, 62 s,
  USD 0.0027 at the project's recorded price), 72 fields, 6 changed in review (`experiments/qb/muse/rel_vel.review.json`;
  one was a hint that gave the answer away). New guards: options shuffled per instance; answer variety per variant;
  subtopic ids checked against the chapter.

- Batch 3 (committed): PROJ-HEIGHT (find_T 4, find_R 4; T = 2u_y/g and the negative root are named mistakes; an
  "up to the top, then down" path is checked against the quadratic) and PROJ-COMPARE (4; "select all true
  statements", truth computed from T, H, R differences). Muse wording in 2 calls; review changed 0 + 15 fields and
  Claude added 2 statements. Muse so far: 3 calls, 14,561 in / 30,064 out tokens, USD 0.0075 at the recorded price.
  Suites: Node 74, pytest 109, qb browser 48, guided 98/96, reference 100 instances + 31 hand cases.

- Batch 4 (committed): UCM-NUM (find_a 4, find_a_rpm 4; radius vs diameter; rpm → ω with π = 3.14 stated; a path
  through v = ωr) and ERR-SPOT as a reusable `spot_error` variant type (4 instances: four authored faulty lines, first
  wrong line checked independently). Text rules hardened after finding real rendering bugs in batches 2–3 (a plain
  {d} or {g} inside maths was being filled with a value): inside $…$ only {name:num}/{name:tex}/{param.field} are
  filled; a new check catches TeX outside $…$. Muse total: 5 calls, 19,735 in / 46,785 out tokens, ~300 s,
  USD 0.0113. Served: 8 families, 82 instances (the projectile v1 pool of 20 is kept on disk, not served).
  Suites: Node 77, pytest 109, qb browser 48, guided 98/96, notes 51.

- Benchmark report (`BENCHMARK.md`), coverage status (COVERAGE.md 4a) and handover (HANDOFF.md) written and committed.

- Stage 1 fixes (committed): new versions PROJ-LEVEL v3, VA-DIR v2, VEC-COMP v2, VEC-RESULTANT v2, REL-VEL v2,
  PROJ-HEIGHT v2, PROJ-COMPARE v2, UCM-NUM v2; older versions retired but reopenable. See STAGE1_FIXES.md.

- Stage 2 (committed): XY-CONST v1 (20) and PROJ-CONSTRAINED v1 (16), with provisional syllabus alignment, a Stage 2
  review sheet, and a notes card with optional further practice. Muse: 7 calls in total, 34,211 in / 80,495 out tokens,
  USD 0.0195 at the recorded price. Suites: Node 91, pytest 110, qb browser 65, guided 98/96, notes 51, formula check,
  reference (all served and retired pools). See STAGE2.md.

## Next action
- Owner review of STAGE1_FIXES.md and STAGE2.md, using the review sheets. Nothing is approved until the owner says so.
- Candidates afterwards: add section 3.8 to the notes fixture (for XY-CONST); a launch-speed-from-target variant; the
  rain-umbrella case of REL-VEL; the VEC-STATEMENTS family (Exemplar pattern 1).

- Handover and usage (2026-10-10): `REVIEWER_HANDOVER.md` (for another reviewer) and `usage/USAGE_REPORT.md` (Claude
  token usage from the session transcripts; the allowance is not visible). Branch pushed; not merged.

- Codex review fixes (2026-10-10): `CODEX_REVIEW_FIXES_2026-10-10.md` explains neutral option selection in fresh
  questions, first-attempt recording for partial submissions, regression checks and the requested Claude review.
  No question pools, database records or production notes changed; everything remains `in_review`.

## After Claude's review: corrective batch, 2026-10-10

Read `REVIEW_FIXES_2026-10-10.md`. New served versions: motion_statements v2, vec_products v2, graph_vyt v2, proj_synthesis v2, xy_const v3. Original versions and Stage 2 sheet are frozen. Review all changes from `11490e9080a92a6fc8fe53930dfb703f13652788`.

Next content scope: r(t) differentiation; direct trajectory equation; graphical addition. Smaller follow-ups: direction/path variety, angular-speed presentation, family/context configuration. Production/student approval remains separate.


## Database-linked interactive practice delivery

Branch: `pilot/qb-database-practice`, based on `9ff4a75`. Read `experiments/qb/practice_store/README.md` and `DELIVERY_REPORT.json`. The 124 original stored-case questions are prepared for a separate table, linked to 18 primary subtopics, with two missing extension labels prepared. Existing question banks/production notes are unchanged. All new and relevant regression tests pass. The live import was attempted and stopped before any writes because the table is not installed. Current REST keys cannot create tables.

Next: the owner applies `backend/migrations/20261010_interactive_practice_questions.sql` in Supabase SQL Editor (or configures a PostgreSQL connection). Then run the idempotent importer with `--apply`, verify 124 rows by service-role read, verify anon sees zero in-review rows, and run the isolated owner preview. Do not regenerate the bank, change existing extraction data, or approve questions automatically. No new paid model calls have been made.

Owner paused the live database work. A subsequent small display correction replaces numerical guided quantity-identification questions with variable-to-value selectors (**Match the values**). Stored snapshots and bank files remain unchanged; formula colours and later solving steps are retained. Resume database creation/loading only after further discussion with the owner.

## Guided Solve redesign: Phase 1 owner-review stop

On `pilot/qb-database-practice`, five new family versions provide 22 schema-v2 supplied-data questions in Design A. Read `experiments/qb/practice_store/redesign/README.md` and `CHECKS.json` for the before/after images, required response counts, option edits and validation. The original banks, renderers, saved-attempt path and subtopic mappings remain unchanged. Default dry-run packaging contains 22 new plans and 102 unchanged legacy plans; all are `in_review`. No live migration, insert, approval, deploy or merge occurred. No paid model calls.

**STOP here.** Phase 2 has not started. Wait for the owner to review Phase 1 before converting the remaining families or resuming database work. Preview from the repository root: `python3 -m http.server 8014 --bind 127.0.0.1 --directory frontend`, then http://localhost:8014/notes/case-guided.html.

Owner correction: every numerical worked step now shows formula → substitution → result. Components, projectile and obstacle are v4 in `phase1-bank.v3.json`; the prior Phase 1 bank stays frozen. Read `experiments/qb/practice_store/redesign/formula-followup/README.md`. The user's VPS preview and SSH tunnel use port 8015. Phase 2 and live database work remain paused.

Owner correction: the completed activity now shows a full solution recap with green known variables, red current targets and yellow other unknowns. Worked reveals use the same colouring. Read `experiments/qb/practice_store/redesign/solution-followup/README.md`. All 124 payloads/hashes remain unchanged; this is presentation only. Continue to stop for owner review, not Phase 2.
