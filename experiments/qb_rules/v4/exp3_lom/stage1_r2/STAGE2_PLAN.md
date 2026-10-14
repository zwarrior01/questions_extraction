# Stage 2 experiment plan, revised (r2, 2026-10-14). Not started; needs the owner's approval at Gate 1.

## Question Stage 2 must answer

Can an agent build a small set of question-construction capabilities for Laws of Motion that are genuinely reusable,
meaning they produce good questions in another chapter without code changes? And can it do so with a realistic amount
of owner review?

The Stage 1 forecast of "41–53% reuse" measured whether calculation code exists. It is replaced by the measurements
below, which are taken from the code and items Stage 2 actually produces.

## Scope: five capabilities, 18 skills, deliberately mixed

| Capability | What it is | Why it is in scope | LoM skills | Transfer test (another chapter, no code change) |
|---|---|---|---|---|
| K1 numeric MCQ assembly | existing v3 harness (IQ) | the only implemented, already-used capability; tests whether it carries over unchanged | all numeric items | already used in Units and Measurements |
| K2 vector and force-balance engine | new | the engine most likely to serve many chapters | 03, 15, 16, 18, 29, 31 | Motion in a Plane: components and resultant (PHY-MP-02, MP-04) |
| K3 friction decision engine | new | decision logic, not only formulas | 17, 18, 20, 21, 22 | none available in the built chapters; within-LoM only (a stated limitation) |
| K7 statement bank and conceptual items | new | the conceptual capability the system lacks | 01, 09, 13, 22 (direction), 23, 33 | Units and Measurements PHY-UM-01, UM-19; Motion in a Straight Line PHY-SL-02, SL-03 |
| K8 free-body-diagram items | new, visual | visual question with a physical-validity checker | 14 (and diagram parts of 09, 33) | Motion in a Plane: forces at the top of a projectile path, body in uniform circular motion (PHY-MP-15, MP-23) |
| K9 graph-stimulus items | new, visual | visual question with readable, leak-safe graphs | 06, 07 | Motion in a Straight Line: v-t and a-t areas (PHY-SL-18, SL-19) |

Every other skill is assigned to Stage 3, deferred, or waiting on an owner decision, each with a reason
(`coverage_map_r2.md`). Nothing is left unassigned.

## How reuse is measured (from the code and items, not forecast)

For every item model built in Stage 2, the harness records five dimensions:

| Dimension | Measured as |
|---|---|
| R1 Calculation | share of key and intermediate computations done by capability modules (K-modules) rather than item-model code; counted by instrumenting calls on a 200-item run |
| R2 Parameter construction | whether parameters come from a shared constraint sampler driven by the card's validity conditions, or bespoke code; lines of each |
| R3 Distractors | share of the item's wrong options produced by operators that live in a K-module (this revision's `operators.py` becomes their specification and test) |
| R4 Assessment pattern | whether option assembly, statement assembly, diagram or graph item logic comes from a K-module that is used by at least two chapters |
| R5 Verification | share of the item's checks that come from shared modules (generic checks, reference solvers, diagram validity, leak scan) |

Code-size accounting: lines in item-model files compared with lines in K-modules, counted by a script.

**Anti-template guard.** An item model with more than 40% of its non-test lines in item-model-specific code counts as
chapter-specific. Its skill does not count toward reuse, however general its name sounds.

**Transfer test (decisive).**
- Each new capability (K2, K7, K8, K9) is applied to the named rules of another chapter.
- Allowed: configuration and data only, such as quantities, statements and situations. No change to the capability's
  code.
- Pass: at least 80% of 10 transfer items are usable in the owner's blind review, and the code diff of the
  capability is empty.

## Conceptual and structural diversity

- **Pattern diversity:** at least half of the in-scope skills are assessed through two or more different patterns,
  for example numeric and diagram, or numeric and statement.
- **Structural diversity:** distinct solution-graph shapes per skill. This replaces v3's inconsistent signature: the
  shape of the computation with numbers and contexts removed. Reported as distinct shapes per 50 items.
- **Statement bank breadth:** at least 8 statements per conceptual skill, each with a stored truth value, its
  condition, a short reason and the misconception it targets. Assertion–reason explanation links are stored, never
  inferred.

## Visual questions

- **K8 (free-body diagrams):**
  - The correct diagram must pass a physical-validity checker. The checker requires that every force has an agent and
    a type; that normal forces push, are perpendicular to the surface and are non-negative; that friction is parallel
    to the surface and within μ_s N; that tension pulls along the string; that there are no fictitious forces in the
    ground frame; and that ΣF = ma agrees with the stated motion.
  - Each wrong diagram must break exactly one named rule.
  - Measured: checker recall on deliberately invalid diagrams, and the owner's usable rate.
- **K9 (graphs):** generated from the problem's own function. Key features fall on grid points. The answer is
  computed from the function, never read back from the picture.
- **Both:** a leak scan over every text node, title and accessible label, against the card's must-withhold list. All
  labels are neutral.

## Safeguards built into Stage 2

See `SAFEGUARDS.md`. All five reproduced failure modes get a fail-closed check with a regression test, in
experimental code only.

## Owner review: what, when, and a budget

| When | What | Estimated owner time |
|---|---|---|
| Gate 1 (now) | 38 construct cards and 8 decisions | 75–100 min |
| Mid Stage 2 | statement bank, about 120 statements, each judged once | 40–60 min |
| End of Stage 2 | blind sample: 40 numeric, 20 diagram, 20 graph, 20 statement items | 60–80 min |
| End of Stage 2 | transfer-test items, 4 capabilities × 10 | 25–35 min |

**Stage 2 total:** about 2.1–3 h, measured by the sheets' timers. If it passes 6 h, stop and rethink.

## Acceptance criteria (decided before Stage 2 starts)

| Criterion | Go | Stop / rethink |
|---|---|---|
| Wrong keys in the owner's sample | 0 | any |
| Agreement with independent reference solvers | 100% | any disagreement left unexplained |
| Owner usable rate, blind, all Stage 2 items | ≥ 85% | < 75% |
| Transfer tests passed (of K2, K7, K8, K9) | ≥ 3 of 4 | ≤ 1 |
| Item models within the anti-template guard | ≥ 70% | < 50% |
| In-scope skills with ≥ 2 assessment patterns | ≥ 50% | < 30% |
| Diagram checker recall on invalid diagrams; label leaks | ≥ 95%; 0 | < 85%; any |
| Owner time for Stage 2 | ≤ 4 h | > 6 h |

## Measured cost

- **Agent:** tokens and wall time per capability, from transcripts (`measure.py`).
- **Model calls:** priced from `ledger/prices.json`.
- **Owner:** minutes from the sheets.

**Cost per accepted question** is computed per capability, including amortised build cost.

## Not in Stage 2

- Stage 3 and deferred skills.
- Any production change.
- New chapters beyond the transfer-test rules.
- Difficulty calibration with students.
