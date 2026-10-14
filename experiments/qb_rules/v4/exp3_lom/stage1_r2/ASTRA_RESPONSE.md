# Response to Astra's review of Stage 1 (2026-10-14)

Astra's full text was not available. I checked each finding as the owner relayed it (`ASTRA_FINDINGS_AS_RECEIVED.md`)
against the code and data myself.

- **Confirmed:** I reproduced or verified it independently.
- **Corrected:** the fix is in this revision (`stage1_r2/`).
- **Disputed:** I disagree, with the reason.

The original Stage 1 files in `../stage1/` are unchanged.

| # | Finding | Verdict | Evidence | What changed |
|---|---|---|---|---|
| 1 | Physics in LOM-02, 09, 18, 23, 31, 33, 36 | **Confirmed, corrected.** All seven have real problems; I found 10 more cards that needed conditions | `CHANGES.md` | 26 recorded changes in 19 skills (7 flagged by Astra, 11 found here, plus the LOM-30 merge); a physical-validity section on every card |
| 2 | "Computable" misconceptions were descriptions, not validated operators; no belief/procedure/slip distinction | **Confirmed, corrected.** Partly qualified: the text formulas were mostly precise enough to implement directly | `operators.py`, `test_operators.py`, `evidence/outputs/operators_report.json` | 155 misconceptions typed and classified; 109 of 113 value-type ones are executable and checked |
| 3 | 41–53% reuse is not implemented question-design reuse | **Confirmed.** No LoM skill has any capability that has already produced questions | `coverage_map_r2.md` | Reuse is now measured on five separate dimensions, plus a transfer test (`STAGE2_PLAN.md`) |
| 4 | LOM-19, LOM-29 unassigned; unclear coverage | **Confirmed, corrected** | `coverage_map_r2.md` | All 38 skills assigned: Stage 2 (18), Stage 3 (13), deferred (3), owner decision (4), each with a reason |
| 5 | Five technical failure modes | **All five confirmed** by focused reproductions. FM5 is qualified (see below) | `evidence/failure_modes/`, `evidence/outputs/` | `SAFEGUARDS.md`: fail-closed proposals; no production change |
| 6 | Scratch probes missing from Git | **Confirmed, corrected.** `.gitignore` line 36 ignores every `scratch/` | `evidence/stage1_probes/`, `evidence/coverage_audit_probes/`, `run_evidence.sh` | All 22 probes preserved and re-run from their tracked location; outputs saved |
| 7 | Stage 2 needs a stronger acceptance test | **Agreed** | `STAGE2_PLAN.md` | Transfer test, anti-template guard, conceptual and visual capabilities in scope, owner-time budget, go/stop table |

## 1. Construct-card physics

### The seven cards Astra named
Mostly missing conditions, with three errors that could have produced false questions:

| Card | Problem | Kind |
|---|---|---|
| LOM-09 | "Same kind (both contact or both gravitational)" would allow a normal force to pair with a friction force. The reaction to a normal force is a normal force | **Error** |
| LOM-23 | Compared kinetic friction with "static friction", which can be anything up to its limit. A statement item built on it could be false. Now compared with *limiting* static friction | **Error** |
| LOM-33 | "Moves off along the tangent" is true only if no other force acts. With gravity the path only *starts* along the tangent | **Overstatement** |
| LOM-02 | The speeding-up/slowing-down rule holds only along a straight line | Missing condition |
| LOM-18 | No lift-off condition. "Pulling is easier than pushing" was not stated precisely. Friction on a block held against a wall equals mg, not μ_s F (that mistake has been added) | Missing conditions |
| LOM-31 | N cannot be negative (a downward acceleration greater than g). Cable tension was mentioned but not covered | Missing conditions |
| LOM-36 | Missing the conditions for v_max and v_min to exist, the direction of friction, and that μ is static. The formulas themselves were correct | Missing conditions |

### Found by this revision's full review of all 38 cards
- **LOM-34 (scenario error):** a bead on a *smooth* rotating rod cannot move in a circle, because nothing pushes it
  inward.
- **Missing conditions or coefficients:**

  | Card | Problem |
  |---|---|
  | LOM-17 | "Friction equals the applied force" holds only for a horizontal force |
  | LOM-22 | Ground friction points forward only while pushing off or accelerating |
  | LOM-14 | The "only these forces" list was too narrow; a normal force needs contact pressure |
  | LOM-06 | The graph must show the net force |
  | LOM-32 | Wedge acceleration direction; the bob must hang steadily |
  | LOM-10 | Applies only while sliding |
  | LOM-21, LOM-26 | Which coefficient (static or kinetic) |
  | LOM-28 | The hanging rope must be at rest |

- **Disputed: severity only.** I agree with all seven of Astra's cards. But LOM-36's and LOM-31's formulas were right;
  what they lacked was the conditions under which the formulas apply.

## 2. Misconception specifications

**What is now in place:**
- Every misconception has a type: **belief** (87), **procedure** (55) or **slip** (13).
- Every misconception has a form: **value** (113), **choice** (16), **statement** (19) or **diagram** (7).
- 109 of the 113 value-type wrong answers are implemented as executable operators. Each was checked against a
  hand-worked case and over 2,000 random valid situations. The sweep is deterministic (fixed seeds); two runs give
  identical reports.

**The validation found real design problems:**

| Problem | Details |
|---|---|
| Can never be a distractor | LOM-11 "includes the bullet's mass": always within 1% of the key with real masses. LOM-25 "ignores friction" on a tension item: the tension does not depend on friction at all |
| Same answer from different mistakes | LOM-30: three listed beliefs give identical answers, so they are merged. LOM-07: "p/t" and "dropped power factor" coincide unless p(t) has a constant term |
| Close to the key in some situations | 18 more operators come within 5% of the key in at least 10% of valid situations. Examples: sin vs tan for banking at small angles (59%); LOM-19 least-force operators at small μ. This is why LOM-19 should ask for the angle |

These are now physical-validity or parameter conditions on the cards.

**Qualification of Astra's point:**
- Calling the old text "classified descriptions" is fair, because nothing had been run.
- But most of the text formulas were precise enough to implement without redefinition. Only LOM-12.3 and LOM-36.1
  needed redefinition, plus the LOM-30 merge.
- Choice, statement and diagram mistakes cannot be executed until their capabilities exist. They are labelled as such
  rather than counted as "computable".

## 3. Reuse
**Agreed in full.** The 41–53% figure counted whether calculation code exists.

The coverage map now separates calculation, parameter construction, distractors, assessment pattern and verification,
using one status vocabulary:
- **IQ:** implemented and already used to produce evaluated questions;
- **IN:** implemented, but never used for questions;
- **EX:** small extension;
- **NEW:** new work;
- **DEF:** deferred.

**Honest result:**
- The only IQ capability relevant to LoM is v3's numeric MCQ assembly (K1).
- Calculation support for LoM skills: 11 IN, 15 EX, 10 NEW, 2 conceptual.
- No LoM skill is IQ in any dimension, because no LoM question has been produced.

## 4. Coverage
- LOM-19 (best pulling angle) is assigned to Stage 3, via the angle item.
- LOM-29 (spring balance) is assigned to Stage 2.
- Every skill now has a stage and a reason.
- Deferred: LOM-27, 28 and 30 (JEE Advanced, needing constraint machinery).
- Owner decisions: LOM-08, 32, 37 and 38 (syllabus edges).

## 5. Failure modes (`evidence/failure_modes/`)

| FM | Reproduced result |
|---|---|
| FM1 | `ok = true` with -16.32 m for a 16 m answer, via angle-of-repose and incline formulas on a level floor |
| FM2 | Verdicts in unread fields; `ok = true`; key "Both false" instead of "A true, R false" |
| FM3 | 4 of 4 question-mode figures put the tested relation in `aria-label`. A custom label removes it |
| FM4 | Five unsafe outcomes in stubbed tests. v3 `decide()` passes a failed critic (known since the erratum). **My own** Exp 2 extract check treats `"true"`, `"yes"` and bare-string clauses as "no leak", so Exp 2's extract figures are lower bounds. Critic and solve checks fail closed |
| FM5 | 6 of 6 physically invalid diagrams pass `free_body.validate()` and render. A control case shows the validator does run (it rejects a bad body type) |

**Qualification on FM5:** `free_body` is a notes drawing tool and draws what it is told. The missing physics check is
a missing *question* capability (K8), not a defect in the notes tool.

## 6. Evidence
- The 14 Stage 1 and 8 coverage-audit probes are copied unchanged, apart from path lines updated for the new folder.
- They live in tracked `evidence/` folders.
- `run_evidence.sh` re-runs every probe and failure mode and writes `outputs/*.txt`, each headed with its commit and
  date. All exit 0.

## 7. Stage 2 acceptance
`STAGE2_PLAN.md`:
- Five capabilities: K1, already used, plus four new ones, including conceptual (K7) and visual (K8 free-body
  diagrams, K9 graphs).
- Reuse measured on five dimensions from the code, not forecast.
- A **transfer test**: each new capability must produce usable items in another chapter without code changes.
- An **anti-template guard**: an item model with more than 40% local code is chapter-specific and does not count.
- Diversity and visual-quality criteria, an owner-time budget, and a go/stop table.

**Stated limitation:** K3 (friction decisions) has no second chapter among those built, so its generality cannot be
shown in Stage 2.
