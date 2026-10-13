# Exp 3 effort log: Laws of Motion onboarding (agent: Claude Opus 5.5)

Stage 1 only, stopped at Gate 1. Wall-clock about 21:21 to 21:45 local on 2026-10-13 (file timestamps; exact agent
tokens and time are for the owner to take from the transcript). **No model calls** were made. No git commands. Files
written only under `exp3_lom/`: `EFFORT.md` and `stage1/` (deliverables, their Python source, `scratch/` probes). Test
runs used `PYTHONDONTWRITEBYTECODE=1 -B` so no `__pycache__` was created elsewhere; Node scripts only read.

## What I did

1. Read the protocol, `v3/REPORT.md`, the architecture assessment's engine and construct-card sections, all v3 Python
   modules, the v4 exp1/exp2 code, and the named JS engines (`qb-generic.js`, `qb-core.js`, `math-*.js`,
   `solve-build.js`, `figures.js`/`figures-phys.js`), `formula_banks.json` and `experiments/qb/reference.py`.
2. Ran the existing suites: v3 `test_models.py` 6/6; `formula_check.js` (98 formulas, 636 rearrangements, consistent);
   Node tests `qb_generic` 17, `qb_core` 23, `qb_stage2` 7, `qb_fixes` 7, `guided_solve` 16, `solve_twin` 4,
   `solve_twin_roles` 8, all passing; `solve_check.js` all pass; `test_qb_reference.py` 7/7; `reference.py` all pools agree.
3. Wrote 14 throwaway probes (`stage1/scratch/`), each on my own numbers with a hand calculation, to test what the
   components compute for LOM (formulas and slips, simultaneous and route, solve-build numerical and theory, qb-generic
   validation of LOM-shaped templates, 15 figure computes, figure alt-text leaks, v3 machinery on a LOM item, the
   Python-to-Node bridge).
4. Wrote the construct map (38 skills, 153 misconceptions with error operators, 22 of them non-computable) and the
   coverage scores as Python data (`construct_data.py`, `coverage_data.py`); `build_stage1.py` checks them (unique ids,
   known prerequisite ids, non-empty fields, level labels, coverage ids match) and emits the JSON and Markdown files.
5. Wrote `inventory.md` and `plan.md`.

Sources used for the construct map: the NMC NEET-UG, CBSE XI, NTA JEE Main and JEE Advanced syllabus lines (from my own
knowledge of them; I did not fetch the documents), the chapter's section headings from the repo outline, block titles of
the repo's own LOM notes (scope check only), and physics. Not opened: any `*.bank_text.json`, database pulls,
`experiments/solve_db/**`, `banks/*_textbook.py`, `frontend/notes/data/solve/samples.json`, previous-year papers.

## What was hard or surprising

- **Defining "engine full" usefully.** Under a strict reading ("existing code computes every distractor") almost
  nothing is full, because generic formula slips are rarely the real misconceptions; even v3's UM models each wrote their
  own error operators. I fixed a definition before scoring (`coverage_data.py` docstring): full = key and the
  intermediates every error operator needs exist, leaving only one-line operators. The owner may prefer the strict
  reading; then most "full" become "partial".
- **Silent wrong answers in existing JS engines** (found only by running):
  - the route-finder, unpinned, solved a friction-stopping record through `angle_of_repose` and `incline_acc` and
    returned -16.32 m (correct 16 m);
  - solve-build built an assertion-reason record whose verdicts were under unexpected field names with `ok: true`
    and the wrong key;
  - figure SVGs in question mode carry the tool title as `aria-label`, which for four LOM tools states the tested
    formula.
- **No way to add formulas to the JS library from outside**: the declaration helpers are private, so any new LOM
  relation means editing a production file. This shapes the Stage 2 plan (Python engines).
- **Probe API guessing cost time:** the route-finder's stage format is not the plan format of `QXMath.solve`; the figure
  catalog needs `{}` not `{subject: 'physics'}`; one probe used the wrong assertion-reason field names (which is how
  the silent-key defect surfaced).

## Judgements the owner should check (Gate 1)

Skill list and boundaries
1. **38 skills** may be too fine for some areas. Candidates to merge: LOM-02 into LOM-31 (both are "direction of net
   force from motion"); LOM-06 with LOM-07 (graphs); LOM-18 with LOM-17; LOM-35 with LOM-36. Candidates to split:
   LOM-26 (Atwood vs table vs incline are often treated as separate item types).
2. **Syllabus edges, my placement:** LOM-08 variable mass (not in NEET wording; JEE Advanced yes), LOM-32 pseudo-forces
   (JEE Advanced syllabus says "inertial and uniformly accelerated frames"; not NEET/CBSE wording), LOM-37 conical
   pendulum (not named in any syllabus line; standard in JEE coaching), LOM-38 vertical circle (NEET lists it under
   Work, Energy and Power; hump/dip is LOM dynamics), LOM-28 massive rope and LOM-30 cut-support (principle-based JEE
   items, not syllabus lines). I quoted syllabus lines from memory, not from the current PDFs.
3. **Missing on purpose:** dimensional analysis of force/impulse units (UM prerequisite), work by friction (WEP),
   collisions and coefficient of restitution (WEP/systems of particles), rolling (rotation), springs in series/parallel
   (SHM). Check you agree.

Tested-knowledge statements
4. Where T depends on the **item variant**, I wrote it into "may state": LOM-31 (direction of the lift's acceleration is
   T only when the item gives the motion as "speeding up/slowing down"), LOM-04 and LOM-15 (the angle's reference line
   must be stated, its sine/cosine choice is T), LOM-12 (whether a velocity is relative to the trolley is data; the
   conversion is T). Check these boundaries; they decide what counts as a leak.
5. T statements include standard results that some exam setters treat as allowed "given" knowledge at higher levels
   (e.g. Atwood formulas in LOM-26, v_max formulas in LOM-36, F_min in LOM-19). I treat them as tested at every level.

Misconceptions
6. Most beliefs are standard in physics-education research (impetus, "motion implies force", third-law dominance,
   centrifugal force, N = mg always, friction opposes motion, tension = weight of the hanging body). Less certain that
   students actually hold them, rather than just slip: LOM-08 "per minute not converted", LOM-11 "bullet mass included
   in the recoiling mass", LOM-15 "adjacent angle in Lami", LOM-19 "best angle 45 degrees", LOM-29 "extension = m/k",
   LOM-36 "degrees/radians slip". These are better called slips; tell me if they should be kept as distractor sources.
7. Exam-relevance labels (high/medium/low per exam) are my judgement, not data.

Coverage
8. Eight coverage scores rest on reading only (`verified_by_running: false`: LOM-06, 09, 13, 22, 24, 28, 30, 33). All
   are "none" or "partial", where reading is enough to see a component is absent, but they are unverified.
9. Design "full" assumes text-only items are acceptable for skills where exam items usually carry a diagram (LOM-15,
   26, 37, 38). If you require figures there, those move to partial.

## Uncertainty

- Probes covered one or two cases per tool; a figure compute that matched my hand values on one case is not tested.
  The figure computes have no unit tests of their own.
- I did not check numerical behaviour at edges (e.g. `banking_min` when tan(theta) < mu, `pulley_blocks` exactly at the
  static limit).
- The reuse forecast in `plan.md` (about 53%, or 41% on a stricter count) is an estimate before any item model exists.
