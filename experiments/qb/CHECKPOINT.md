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

## Next action
- Batch 2: REL-VEL with the Muse pilot: send Muse the abstract REL-VEL specification only (no source questions),
  ask for original contexts, stems, hints and misconception feedback as JSON in the v2 schema; log tokens and cost;
  review and correct; generate 3–4 instances per variant; references; tests.
