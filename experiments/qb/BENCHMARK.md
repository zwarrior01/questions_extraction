> Current checkpoint: the three identified core assessment gaps are implemented. Chapter expansion frozen: 22 families / 65 variants / 380 served instances. See [CORE_GAPS_2026-10-10.md](CORE_GAPS_2026-10-10.md). Earlier counts below are historical; no complete exam-level or human-approval claim.

> 2026-10-10 update: whole-chapter implementation now has 19 served families / 60 variants / 340 instances. Read [the completion handover](CHAPTER_COMPLETION_2026-10-10.md) and [the updated bounded benchmark](BENCHMARK_COMPLETION_2026-10-10.md). Earlier counts and metadata-only judgements below describe previous checkpoints. All content remains in review.

# Motion in a Plane pilot: benchmark and comparison report (2026-10-09)

> **Status (added 2026-10-10): this is Claude's classification, not a verified Exemplar comparison.** The 15 patterns
> are Claude's grouping of the 27 Exemplar items stored in this project's database, read only as their first ~260
> characters (no figures, options or answers); the 27 rows were not checked against the printed chapter for
> completeness. "Tested / partly / not" are Claude's judgements by the criteria in `REVIEW_2026-10-10.md` §2. The
> owner (or a reviewer with lawful access) should verify the pattern list against the official Exemplar chapter.

**What this compares:** the reasoning demands of our original question families with the patterns in the NCERT
Exemplar chapter *Motion in a Plane*, the only benchmark that could be reviewed lawfully in this work. No Exemplar
text, scenario, diagram or option set is reproduced here or in any template; Exemplar items are referred to by
abstract pattern only. **Not claimed:** NEET/JEE difficulty, equivalence to any institute's bank, copyright clearance,
or any effect on learning (there is no student data).

## Benchmarks: what was and was not available

| Benchmark | Status | Basis |
|---|---|---|
| NCERT Exemplar, *Motion in a Plane* | Reviewed: 27 extracted items in this project's database, read for abstract concept/skill tags only | Lawful reading for tagging, as authorised; bulk LLM processing of Exemplar is not authorised (none was done; Muse never saw it) |
| Official NEET / JEE Main past papers (NTA) | **Not reviewed**: nta.nic.in sites return HTTP 403 to automated access; third-party copies were not used | Limitation |
| Reputable institute samples | **Not reviewed**: no official, lawfully public sample located | Limitation |
| NMC NEET UG 2025 syllabus | Read (official PDF) | Topic scope only, not difficulty |

> **Update (2026-10-10, Stage 2):** the served versions are now the Stage 1 versions (PROJ-LEVEL v3, VA-DIR v2 and
> v2 of the other six), plus XY-CONST v1 (20) and PROJ-CONSTRAINED v1 (16). By the same provisional classification,
> pattern 7 (constant-acceleration relations) and pattern 11 (raised launch, inverse) move from "no" or "partly" to
> **partly**, and pattern 12 (constraint contexts) moves to **partly**: the wall-clearing and angle-finding questions
> are covered, but not the four-part hill form. This still does not establish comprehensive Exemplar coverage; see
> the status note at the top. The table below is as of 2026-10-09.

## Our families (served pools, all `in_review`)

| Family | Variants (level) | Formats | Served |
|---|---|---|---|
| PROJ-LEVEL v2 | time of flight, range (foundational) | numerical, guided + fresh | 20 |
| VA-DIR v1 | projectile point, circle point (intermediate) | direction choices, speed behaviour | 10 |
| VEC-COMP v1 | east / north component (foundational) | signed numerical, rule-checked choice | 8 |
| VEC-RESULTANT v1 | size at an angle (foundational); which sizes are possible (intermediate) | numerical with a second path; select all | 8 |
| REL-VEL v1 | drift; land opposite; is it possible (intermediate) | numerical, rule-checked yes/no | 12 |
| PROJ-HEIGHT v1 | time of flight, range from a height (intermediate) | numerical, shortcut fails, second path | 8 |
| PROJ-COMPARE v1 | compare two launches (intermediate) | select all true statements | 4 |
| UCM-NUM v1 | from speed (foundational); from rpm (intermediate); spot the error (intermediate) | numerical, second path, error analysis | 12 |

Levels are our rubric (one relation = foundational; two or more linked steps, a method choice or reasoning without
numbers = intermediate; rotated axes or several cases = advanced). They are not calibrated against exam data.

## Pattern-by-pattern comparison

Each row: **Observation** (what the Exemplar items do, as an abstract pattern; Exemplar numbers where the extraction
kept them) → whether a family of ours tests the same skill → differences → our interpretation.

| # | Exemplar pattern (observation) | Our family | Tested? | Differences | Interpretation |
|---|---|---|---|---|---|
| 1 | Conditions on vector sums (\|A+B\| = \|A\|; three vectors summing to zero; \|A+B\| = \|A−B\|), as "which must be true", some multiple-correct (4.9, 4.10, +2) | VEC-RESULTANT possible_R | **Partly** | We test the range \|A−B\| ≤ R ≤ A+B with numbers; the Exemplar tests symbolic conditions and implications | Gap: a statements family on vector conditions (VEC-STATEMENTS, deferred) |
| 2 | Scalars vs vectors classification (1) | — | **No** | — | Low priority (foundational recall); QTY-CLASS deferred |
| 3 | Components and orientation read from a figure; when a component is largest (2) | VEC-COMP | **Partly** | Ours gives the angle in words (reference line and quadrant vary) and asks for signed values; the Exemplar reads orientation from a diagram | Gap: a figure-reading variant of VEC-COMP |
| 4 | Angle between vectors from i, j components (1) | — | **No** | — | Gap; needs a dot-product step (taught later in NCERT) |
| 5 | Dot / cross product vs angle matching (2) | — | **No** | — | Outside this chapter's NCERT text; in the NMC unit. Deferred |
| 6 | "Necessarily true" statements for constant-speed 2-D motion (a ⟂ v) (2) | VA-DIR | **Partly** | Ours asks for directions and the v–a angle at a point of a specific motion; the Exemplar asks for general implications | Our items are more concrete; a statements variant would add the general form |
| 7 | Which general relations between displacement, velocity, acceleration hold only for constant acceleration (1) | — | **No** | — | Gap (XY-CONST / statements) |
| 8 | UCM statements, multiple correct (1) | VA-DIR ucm | **Partly** | Single choices per step, not a multi-correct statement set | Could reuse the PROJ-COMPARE statement mechanism |
| 9 | Comparing two projectiles at the same speed, multiple correct (2) | PROJ-COMPARE | **Yes** | Ours varies the pair (complementary angles, double speed, same u_y…) and computes each statement's truth | Comparable reasoning demand (several dependencies, more than one true statement) |
| 10 | Range at two angles for the same speed (ratio) (1) | PROJ-COMPARE | **Partly** | Ours is qualitative (which is farther / equal); no numerical ratio | Gap: a ratio variant |
| 11 | Launching from a raised point, effect on range (1) | PROJ-HEIGHT | **Partly** | Ours computes T and R from a height (quadratic, shortcut fails); not the inverse (how high to reach a target) | Inverse variant deferred |
| 12 | A multi-part context with constraints (clearing an obstacle: minimum vertical component, time, horizontal component, position) (4 parts) | — | **No** | — | Gap: multi-part constrained contexts are the clearest step up in demand we do not cover |
| 13 | Projectile on an inclined plane: range, time, best angle (3) | — | **No** | — | Advanced (rotated axes); PROJ-INCLINE deferred |
| 14 | Elastic rebound on an incline, component reasoning (2) | — | **No** | — | Advanced; not planned for the pilot |
| 15 | Motion after leaving a curved track (1) | — | **No** | — | Not planned |
| — | (no Exemplar items) relative velocity in 2-D | REL-VEL | n/a | Exemplar has none (topic removed from the current text) | Coverage claim rests on the NMC syllabus only; no difficulty evidence |
| — | (no Exemplar items) error analysis of a worked solution | UCM-NUM spot_error | n/a | Not an Exemplar format | A teaching format we add; no benchmark |

**Coverage count (observation):** of 15 Exemplar patterns, 1 is tested (row 9), 6 partly (rows 1, 3, 6, 8, 10, 11) and
8 not (rows 2, 4, 5, 7, 12–15).

## What the comparison suggests (interpretation)

1. **Formats.** The Exemplar leans on symbolic statements, "which must be true" and multiple-correct items; our pilot
   leans on numerical, step-by-step practice. We now have the machinery for multiple-correct statements (rule-checked,
   PROJ-COMPARE) and can reuse it for rows 1, 6, 7 and 8 without new engine work.
2. **Difficulty.** The clearest step up we lack is multi-part constrained contexts (row 12) and inclined-plane projectiles
   (rows 13–14). Our "intermediate" items are multi-step but single-context. There is no evidence here for any claim
   that our items match NEET or JEE difficulty.
3. **Where we go beyond the benchmark:** relative velocity (syllabus topic with no Exemplar items), recognising an
   impossible case, error analysis, and explicit misconception feedback per distractor.

## Evidence for difficulty claims

None beyond structure: the number of linked steps, whether a method must be chosen, whether a familiar shortcut fails,
and whether more than one answer is correct. These are recorded per variant (`level`, `level_why`). Calibration would
need student attempt data (Phase B) and lawful access to official papers.
