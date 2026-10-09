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

## Next action
- Batch 3: PROJ-HEIGHT (launch from a height; the shortcut fails) and PROJ-COMPARE (multiple-correct statements
  checked by computation). Muse drafts the wording from skeletons; Claude reviews.
