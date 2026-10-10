# Stage 2: XY-CONST and PROJ-CONSTRAINED (2026-10-10)

Two new families on the pilot branch, both `in_review`. Local preview only: nothing deployed, no migration, the
questions table and production notes are untouched. Claude's review is not human approval.

Readable review sheet for just these two families: `frontend/notes/data/qb/review/review-sheet-stage2.html` (36
instances, each with its question, answer, solving path, hints, recognised wrong answers, feedback and check results).
Open it in a browser from the local preview (`/notes/data/qb/review/review-sheet-stage2.html`).

## 1. Syllabus check (provisional)

| Source | Status | What it says for these families |
|---|---|---|
| CBSE Class XI 2025-26, Physics Unit II Ch 3 (official PDF) | Read | "Motion in a plane, cases of uniform velocity and uniform acceleration - projectile motion, uniform circular motion". Covers both families. No relative velocity. |
| CBSE Class XI 2026-27 | **Not found** at the expected cbseacademic.nic.in address (404) | Not verified |
| NMC NEET UG 2025, Physics Unit 2 (official PDF) | Read | "Motion in a plane … Projectile Motion …", plus Relative Velocity |
| NEET UG 2026 / 2027 | 2026: secondary reports only ("unchanged"); 2027: not published | Not verified |
| JEE Main (NTA) | Sites return 403 to automated access | Not verified |

**Alignment is therefore labelled provisional** in both templates (`syllabus.alignment: "provisional"`) and here.
Exam-specific distinctions are kept: REL-VEL remains a NEET-syllabus topic that is not in the current CBSE/NCERT
chapter. XY-CONST and PROJ-CONSTRAINED sit inside the CBSE chapter text (sections 3.8 and 3.9), so they do not depend
on an exam syllabus.

## 2. XY-CONST: motion in a plane with constant acceleration

Treat each axis on its own. Settings: an ice puck pushed by a steady wind; a drone in a horizontal plane.

| Variant (level) | What is asked | How the requirement is met |
|---|---|---|
| velocity (foundational) | v_x, v_y at time t, then the speed | one relation per axis, then Pythagoras |
| position (foundational) | coordinates at time t | **the stem always states the starting point** at t = 0; "forgot the start" is a recognised wrong value |
| displacement (intermediate) | how far it is from **where it was at t = 0** | asks explicitly for displacement; "distance from the origin" is a recognised wrong value |
| parallel (intermediate) | when it moves parallel to the x- or y-axis | the time must be positive (physical limit 0.5–30 s); both axes are asked across the pool |
| spot_error (intermediate) | find the first wrong line in a student's position working and correct it | the axes are independent: an x mistake leaves the y line right, so only the faulty line is corrected (no "final answer" step that the fault never reaches) |

Example (displacement, puck): *At t = 0 it is at the point (−4, −5) m and moving with velocity u = (−3î + 6ĵ) m/s. A
steady wind gives it a constant acceleration a = (0.5î − 1ĵ) m/s². How far is the puck from where it was at t = 0, at
t = 2 s?* Answer: 11.18 m.

Example (spot the error): the shown solution is
1. x = u_x t + ½a_x t² = (5)(3) + ½(0.5)(3)² = 17.25 m
2. y = y₀ + u_y t + ½a_y t² = 3 + (−1)(3) + ½(1)(3)² = 4.5 m

Line 1 has the first mistake (the start x₀ = −2 m was left out); the correct value is x = 15.25 m.
**Known limitation:** with only two parallel lines, a missing term can be spotted by comparing the lines' shapes.
That is partly the skill being taught (treat both axes the same way), but it makes the item easier than a single-line
check. The faulty line is now spread between line 1 and line 2 so its position is not a clue. A reviewer may prefer to
drop this variant or add a third line (the speed or distance) to it.

## 3. PROJ-CONSTRAINED: projectiles with a condition

Settings: a football kicked to a teammate or over a wall; water from a hose over a hedge. Every stem states level
ground (or a nozzle at ground level), no air resistance and **g = 10 m/s²**. The hose uses 10 m/s² so that the target
distances are exact.

| Variant (level) | What is asked | How the requirement is met |
|---|---|---|
| clear (intermediate) | height when it reaches the obstacle, then over / hits / lands before it | **the obstacle is reached during the flight**: physical limits require the crossing time to be before landing (D < R) and the height there to be positive; both outcomes (over, hits) occur in each setting; a second path (the trajectory equation) must agree |
| two_angles (intermediate) | both launch angles for a given range | sin 2θ = gR/u² below 1 gives **two angles, θ and 90° − θ**. The stem states the **permitted interval** (above the horizontal, 0° to 90°). 180° − θ is a recognised slip, explained as "not a launch angle between 0° and 90°". Five different angle pairs are available |
| possible (intermediate) | how many angles give this range: two, one or none | compares the range with R_max = u²/g. **Two** (smaller range), **exactly one, 45°** (equal: the single maximum-range solution), **none** (larger: impossible). All three occur in each setting, and the answer position varies |

Examples:
- *A football is kicked from level ground at 18 m/s at θ with sin θ = 0.8, cos θ = 0.6. A wall 2 m high stands 22 m
  away … Ignore air resistance and take g = 10 m/s².* Answer: height at the wall y = 8.59 m, so it passes over.
- *A footballer can kick the ball at 15 m/s. A teammate stands 18 m away on the same level … Launch angles are above
  the horizontal, between 0° and 90°.* Answer: θ₁ = 26.6° or θ₂ = 63.4°.
- *Water leaves a hose at ground level at 8 m/s. Can it reach a spot 6.4 m away?* Answer: exactly one angle, 45°
  (6.4 m = u²/g).
- *A footballer kicks at 19 m/s and wants the ball to land 39.71 m away.* Answer: none; R_max = 36.1 m.

## 4. Validation

| Check | Result |
|---|---|
| Engine checks on every instance (dimensions, signs, limits, rounding margin, distractors, text, givens, assumptions stated, unknown not revealed, unique answer, alternative path) | all pass: XY-CONST 20, PROJ-CONSTRAINED 16 |
| Independent Python reference (`experiments/qb/reference.py`, closed forms written separately) | agrees with all 36 instances and 6 hand-worked cases. It now also compares the stored answer value (before, it compared only the parts and the displayed answer) |
| Tamper tests (pytest) | a 180° − θ answer, a wrongly marked outcome (clear, possible) and a wrong position are all caught |
| `qb_stage2.test.js` (7 tests) | start point stated; displacement measured from the start; parallel time positive with the other component zero; spot-error independent axes; g and assumptions stated; obstacle crossing during the flight with both paths equal; two / one / none per setting; both angles add to 90° and give the stated range |
| Browser check (`qb_browser_check.py`, now 65 checks) | two angles (interval stated, 180° − θ explained, both angles in the review), an impossible range, "lands before the obstacle" explained, XY spot-the-error, all XY variants render without maths errors, the notes card's optional list |
| Older committed pools | byte-identical after rebuilding (`build_pool.js --check`) |

Muse drafted the wording for both families (2 calls; 14,476 input and 33,710 output tokens; USD 0.0082 at the
project's recorded price). Claude's review edits are in `experiments/qb/muse/xy_const.review.json` and
`proj_constrained.review.json`. One example: a draft intro said that "the starting coordinates are not needed" for
displacement, which gave away the point being tested.

Problems found and fixed in this stage:
- The same seed gave identical numbers in both settings, and a spot-error copied a position question. Fixed with an
  opt-in `seed_per_variant: "variant_context"`; the older templates are unchanged.
- The spot-error's faulty line was always line 1. Fixed with the opt-in pool rule `fault_line_spread`.
- "How many angles" answers followed the setting (every hose question was "one"). Fixed with the opt-in rule
  `setting_mix`.
- The spot-error question promised "the correct coordinates" when only the faulty line was checked. The question
  text now matches what is checked.
- The obstacle question asked for a height but its answer line gave only the decision. It now gives both.
- Target distances were printed as plain text rather than typeset like the other givens. Fixed.

## 5. In the notes: a small card with optional further practice

Implemented in the local preview (`qb-notes.js`, fixture `data/chapters/qb-0c443508`, shown only with `?qb=1`):
- Each card stays small: one family, with **Guided practice** and **Fresh question on your own**.
- Under it, a collapsed **More practice (optional)** list. For the range card, this lists:
  - is the range possible;
  - both launch angles;
  - comparing two projectiles;
  - launched from a height.

  For the circular-motion card, it lists the UCM-NUM variants. Each item shows its level and has Guided and On your
  own buttons.
- Harder (intermediate) items are **recommended after foundational practice**. Until the student finishes a guided
  question on the card, the list says they are "suggested after a guided question above; you can start any of them
  now". Afterwards it says they are "recommended next". **Nothing is locked**: students can open any item directly.
- XY-CONST belongs beside section 3.8, which is not in the two-topic fixture. It would be added there when 3.8 is
  included.

Not checked in the browser: the switch to "recommended next" after a completed guided question. It follows from the
same records the status line uses, but no automated check covers it.

## 6. Still provisional / not claimed

- The benchmark stays provisional (`BENCHMARK.md`). Short extracts without complete figures or options do not establish
  comprehensive Exemplar coverage. The new families address patterns 7, 11 and 12 only partly, and only by Claude's
  classification.
- No difficulty claim against NEET/JEE. The levels are our rubric.
- Everything is `in_review`; nothing is approved, deployed or migrated.
