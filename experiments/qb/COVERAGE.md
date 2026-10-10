> Current checkpoint: the three identified core assessment gaps are implemented. Chapter expansion frozen: 22 families / 65 variants / 380 served instances. See [CORE_GAPS_2026-10-10.md](CORE_GAPS_2026-10-10.md). Earlier counts below are historical; no complete exam-level or human-approval claim.

> 2026-10-10 update: whole-chapter implementation now has 19 served families / 60 variants / 340 instances. Read [the completion handover](CHAPTER_COMPLETION_2026-10-10.md) and [the updated bounded benchmark](BENCHMARK_COMPLETION_2026-10-10.md). Earlier counts and metadata-only judgements below describe previous checkpoints. All content remains in review.

# Motion in a Plane: coverage map and family plan (pilot, 2026-10-09)

Scope: Class 11 Physics, NCERT Ch 3 *Motion in a Plane* (this project's chapter `0c443508-…`), with the exam-syllabus
topics that sit next to it. Status: plan for the local preview pilot; every family and instance is `in_review`.
**Not claimed:** exhaustive coverage, NEET/JEE difficulty, equivalence to any institute's bank, copyright clearance,
or proven learning.

## 1. What the coverage rests on (sources and their limits)

| Source | What was used | Basis / limit |
|---|---|---|
| NMC, *Syllabus for NEET (UG) 2025*, Physics Unit 2 Kinematics (in the NMC e-compendium 2024, nmc.org.in) | Topic list, read directly from the official PDF: "…Scalars and Vectors, Vector addition and subtraction, scalar and vector products, Unit Vector, Resolution of a Vector. Relative Velocity, Motion in a plane, Projectile Motion, Uniform Circular Motion." | Official. 2026 reported unchanged by secondary news (careers360); not verified from NMC. |
| NTA JEE Main syllabus | Not read: jeemain.nta.nic.in returns HTTP 403 to automated access. Secondary sites disagree on whether vectors stay in Kinematics. | **Limitation.** Treat JEE Main topic claims as unverified. |
| Official past-year papers (NTA NEET / JEE Main) | Not read: neet.nta.nic.in and jeemain.nta.nic.in return 403. Third-party copies were not used. | **Limitation.** No PYQ-based difficulty claim is made. |
| NCERT rationalised Class 11 text (current) | This repo's taxonomy and notes (3.1–3.10). Secondary sources (Physics Wallah, Collegedekho) report "Relative velocity in two dimensions" removed from the chapter in the rationalised edition; consistent with the repo's section list. | Section list verified in repo; the deletion is from secondary sources. |
| NCERT Exemplar, *Motion in a Plane* | The 27 `ncert_exemplar` rows already in the database for this chapter, **read by Claude for abstract concept/skill tags only**; no text, scenario, diagram or option set is carried into this repo. The 22 LLM-converted rows were not used. | Bulk LLM processing permission for Exemplar remains unestablished (see HANDOFF); nothing was sent to Muse. |
| Reputable institute samples | Not used: no lawful official public sample was located in this session. | **Limitation.** |

### Exemplar observations (abstract tags; Exemplar question numbers where the extraction kept them)
Direct observations from the 27 items: vector-condition reasoning (|A+B| = |A|, three vectors summing to zero,
|A+B| = |A−B| conditions: 4.9, 4.10 and 2 more); vector/scalar classification (1); components and orientation from a
figure, maximum component (2); angle between vectors from components (1); dot and cross product vs angle matching (2);
"necessarily true" statements for constant-speed 2-D motion (2); general vs constant-acceleration relations, pick the
incorrect ones (1); UCM statements, multiple correct (1); projectile comparisons at the same speed, multiple correct
(2); range at two angles, same speed (1); projectile after a track / launch from a raised point to extend range (2);
a hill-clearing multi-part projectile context (4 parts); projectile on an inclined plane: range, time, best angle (3);
elastic rebound on an incline, components (2). No relative-velocity items (consistent with its removal from the text).
**Interpretation:** the Exemplar leans on *symbolic and statement reasoning, multiple correct answers and
multi-part contexts*, more than on plug-in numericals; several items (inclined-plane projectiles) go beyond the
foundational level.

## 2. Taxonomy gaps found

1. **Relative velocity in 2-D** (river crossing, rain and umbrella): in the NMC syllabus, not in the current NCERT
   chapter, and **absent from this project's taxonomy**. Proposed as an exam-syllabus extension subtopic.
2. **Scalar (dot) and vector (cross) products**: in the NMC kinematics unit; NCERT teaches them in later chapters
   (work; rotation). Our taxonomy has no home for them in this chapter. Proposed: link, do not duplicate.
3. **Projectile launched from a height / onto a level other than the launch level** and **projectile on an incline**:
   appear in Exemplar items; our taxonomy only has level-ground subtopics (time of flight, H, R, path).
4. Duplicate/overlapping subtopics already noted (e.g. "Scalars and Vectors" with 0 questions beside 3.2.1/3.2.2).

## 3. Coverage map

Level labels: **F** foundational = one relation, direct substitution or a single idea; **I** intermediate = two or
more linked steps, a choice of method, or reasoning without numbers; **A** advanced = rotated axes, several cases,
or a non-standard condition. The reason is given per row; labels are ours, not exam claims.

| # | Concept (prerequisite) | Skill and reasoning | Formats | Common misconceptions | Family | Level (why) | Engine |
|---|---|---|---|---|---|---|---|
| 1 | Scalars vs vectors (3.2) | classify by whether direction matters and how they add | single/multiple choice, matching | "has a direction ⇒ vector" (current); "large quantity ⇒ vector" | QTY-CLASS (authored) | F (one idea) | authored choice: **new generic kind** |
| 2 | Resolution, unit vectors (3.5; trig) | which ratio for which axis when the angle's reference line changes; signs by quadrant | numerical (signed), choice | sin/cos swap when the angle is from the vertical / "north of east"; dropping the sign | **VEC-COMP** | F→I (one step, but the reference line and quadrant vary) | product chain: **exists** |
| 3 | Analytical addition (3.6; 2) | law of cosines; or components (alternative path); limits \|A−B\| ≤ R ≤ A+B | numerical, multiple correct ("which could be the magnitude"), statements | adding magnitudes; using the head-to-tail angle (cos sign flip); thinking R > A+B possible | **VEC-RESULTANT** | F (magnitude) / I (range, multiple correct) | `resultant` formula: **exists**; rule-checked choices: **new** |
| 4 | Vector conditions (3.4–3.6) | test statements on conditions (\|A+B\| = \|A−B\| ⇔ ⊥, three vectors summing to zero, equal magnitudes) | statements, multiple correct | "equal magnitudes ⇒ equal vectors"; "\|A+B\| ≥ \|A\| always" | VEC-STATEMENTS (authored, logic-checked) | I (conditions, no numbers) | authored choice + **counterexample search** check: **new** |
| 5 | Position, displacement, average velocity in 2-D (3.7; 3.2) | displacement from coordinates; distance vs displacement; average velocity vs average speed | numerical, choice | path length = displacement; \|v_avg\| = average speed | DISP-2D | F | product/sum chain: **exists** |
| 6 | Velocity and acceleration directions (3.7, 3.9, 3.10) | tangent velocity; a from forces; v·a and speed change | choice (directions), statements | a ∥ v; v = 0 at top; constant speed ⇒ a = 0 | VA-DIR (exists, v1) | I | **exists** |
| 7 | Constant acceleration in 2-D (3.8; 2.4) | treat x and y separately | numerical | mixing components across axes | XY-CONST | I | eq1/eq2 per axis: **exists** |
| 8 | Projectile, level ground (3.9; 2, 7) | T, R, H, own path per unknown | numerical (guided + fresh) | u for u sinθ; T/2 for range | PROJ-LEVEL (exists, v2) | F | **exists** |
| 9 | Projectile from a height / to another level (3.9) | the shortcut T = 2u_y/g fails; quadratic, positive root | numerical, error analysis | using T = 2u_y/g anyway; taking the negative root | **PROJ-HEIGHT** | I (shortcut fails; two roots) | `eq2` positive root: **exists** |
| 10 | Projectile comparisons (3.9) | scaling and symmetry without numbers: double u, complementary angles, same H | multiple correct, statements | complementary angles same T; range ∝ u | **PROJ-COMPARE** | I (no numbers, several statements) | closed forms on sampled pairs: **new rule check** |
| 11 | Projectile, inverse (3.9) | find u from R; angle from T (two angles / impossible) | numerical, choice | single angle answer; sinθ > 1 not noticed | PROJ-INVERSE | I (two or no solutions) | formula solve: **exists**; multi-answer: **new** |
| 12 | Projectile on an incline (Exemplar-level) | rotated axes | numerical, choice | using level-ground R | PROJ-INCLINE | A (rotated axes) | **not supported** (deferred) |
| 13 | UCM quantities (3.10) | a = v²/r = ω²r, T, f, rpm | numerical (guided + fresh) | diameter for radius; rpm not converted; a = v/r | **UCM-NUM** | F | needs product **powers** (r⁻¹): small extension |
| 14 | UCM direction / statements (3.10) | centripetal direction; constant speed, changing velocity | multiple correct statements | constant speed ⇒ a = 0 | VA-DIR + statements | I | exists |
| 15 | Relative velocity 2-D (syllabus extension) | velocity addition; river crossing: shortest time vs zero drift; impossible zero-drift when v_r ≥ v_b; rain-umbrella | numerical, choice, "possible?" | heading straight across ⇒ lands opposite; zero drift always possible | **REL-VEL** | I (two goals, a case where the shortcut is impossible) | `river_*` formulas, impossible case reported: **exists** |
| 16 | Error analysis (any numerical family) | find the wrong line in a worked solution, then fix it | choice + numerical | — (the injected named mistake) | **ERR-SPOT** (generated from a family's mistakes) | I (reasoning about a method) | **new variant type** |
| 17 | Graph representation | v_y–t graph of a projectile: T where v_y = −u_y, H as an area | numerical from a graph | reading H from the graph's height | GRAPH-VYT | I | **new figure** (deferred) |
| 18 | Short explanation | explain why the speed at the top is not zero; why drift does not depend on the heading upstream… | written, key points | — | EXPLAIN (authored key points) | I | self-check UI: **not built**; LLM grading only selectively later |
| 19 | Dot/cross product vs angle | matching values to angles | matching | sign of A·B for obtuse angles | (link to Ch 5/6) | F | deferred (outside this chapter's NCERT text) |

## 4. Priority and batches (most useful first)

1. **Batch 1, vectors:** VEC-COMP (numerical, signed components, angle reference varies) and VEC-RESULTANT
   (magnitude by two valid paths; "which values are possible", multiple correct, rule-checked).
2. **Batch 2, relative velocity:** REL-VEL (crossing time and drift; zero-drift heading; impossible case), with the
   **Muse pilot** drafting original contexts for it from the abstract specification.
3. **Batch 3, beyond the shortcut:** PROJ-HEIGHT (launch from a height) and PROJ-COMPARE (multiple-correct statements,
   checked by computation).
4. **Batch 4, if usage allows:** UCM-NUM, ERR-SPOT.
Deferred and documented: PROJ-INCLINE, GRAPH-VYT, EXPLAIN self-check UI, dot/cross matching, QTY-CLASS, XY-CONST,
DISP-2D, PROJ-INVERSE.

## 4a. Status after batches 1–4 (2026-10-09)

Built and served (all `in_review`): VEC-COMP (row 2), VEC-RESULTANT (row 3, incl. "which sizes are possible"),
REL-VEL (row 15), PROJ-HEIGHT (row 9), PROJ-COMPARE (row 10), UCM-NUM (row 13) and ERR-SPOT as a reusable
`spot_error` variant (row 16, first on UCM-NUM), alongside the earlier PROJ-LEVEL (row 8) and VA-DIR (rows 6, 14).
Still deferred: rows 1, 4, 5, 7, 11, 12, 17, 18, 19 and the rain-umbrella case of row 15. The benchmark comparison is
in `BENCHMARK.md`.

## 4b. Status after Stage 2 (2026-10-10)

Added (all `in_review`): XY-CONST (row 7: velocity, position from a stated start, displacement, "parallel to an axis",
spot the error) and PROJ-CONSTRAINED (rows 11 and 12 in part: clear an obstacle met during the flight; both launch
angles; two / one / none angles). Syllabus alignment is **provisional** (CBSE 2025-26 and NMC NEET 2025 read; the
2026-27 CBSE and NEET 2027 documents were not available). REL-VEL stays a NEET-syllabus extension. Details are in
`STAGE2.md`. Still deferred: rows 1, 4, 5, 12 (the multi-part hill form), 17, 18, 19, the rain-umbrella case of
row 15, and finding a launch speed from a target (an inverse of row 11).

## 5. Engine decisions (keep it maintainable)

- New families use one **generic numerical template schema** (`qx-qb-template/v2`): parameters, contexts with their
  own data and limits, the calculation chain, variants with their own solving steps, signs and limit kinds declared
  in the template. The projectile v1/v2 templates keep the older schema unchanged (their pools must stay reproducible).
- **Rule-checked choices** inside numerical templates: an option's truth comes from a declared comparison with
  calculated values (e.g. "between R_min and R_max"), never typed in by hand; multiple-correct parts allowed.
- **Statement families** are authored items whose truth is re-checked by a counterexample search over random cases.
- Calculation additions are additive and limited: product **powers** (for v²/r). No expression language.
- Independent checks: one plain-Python reference per family in `experiments/qb/reference.py`.
