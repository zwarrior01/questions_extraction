# Skill-to-capability coverage map, revision r2

Status words: **IQ** implemented and already used to produce evaluated questions; **IN** implemented (checked by a probe) but never used
by a question generator; **EX** small extension; **NEW** new work; **DEF** deferred. A capability is counted as reusable only after the
Stage 2 transfer test (`STAGE2_PLAN.md`).

## Capabilities

| Id | Capability | Status | Evidence | Second-chapter transfer test |
|---|---|---|---|---|
| K1 | Numeric MCQ assembly with computed distractors and cue control | IQ | v3/common.py (choose_distractors, rank balancing), v3/verify.py generic checks; 42 UM items evaluated | already used in UM; Stage 2 uses it unchanged for LoM |
| K2 | Quantity-generic vector and force-balance solver (components, net force, equilibrium, springs) | NEW | JS vector formulas are tied to one quantity each and have no quadrant-aware angle tool (coverage audit probes); free_body adds vectors but checks no physics (FM5) | Motion in a Plane: vector components and resultant (PHY-MP-02, 04) without code change |
| K3 | Friction decision engine (moves or not; static value; kinetic acceleration; direction) | NEW | friction_ramp returns limits but decides nothing; pulley_blocks decides only two cases (Stage 1 probes) | none available yet in the three built chapters; checked across LoM skills only (stated limitation) |
| K4 | Connected-body solver (strings, pulleys, contact; constraints between accelerations) | EX | two-equation solver handles two bodies only; no constraint builder (Stage 1 probes) | deferred with its skills |
| K5 | Momentum bookkeeping (conservation along axes, relative velocities, mass flow) | EX | momentum and impulse formulas exist (IN); no relative-velocity or mass-flow relation | planned for Stage 3 |
| K6 | Circular-dynamics and accelerating-frame relations (centripetal from real forces; pseudo-force) | EX | centripetal and banking formulas exist (IN); conical pendulum, vertical circle and pseudo-force relations missing | planned for Stage 3 |
| K7 | Statement bank with stored truth, explanation links and conditions; assembly into statement sets, assertion-reason and classification items | NEW | solve-build theory kinds compute a key from verdicts but trust the verdicts and accept malformed records (FM2) | Units and Measurements conceptual rules (PHY-UM-01, UM-19) and Motion in a Straight Line (PHY-SL-02, 03) |
| K8 | Free-body-diagram items: interaction model -> valid force set; diagram error operators; physical-validity checker; code-drawn figures with neutral labels | NEW | free_body draws any arrows and accepts physically invalid diagrams (FM5); default labels leak formulas (FM3) | Motion in a Plane: forces on a projectile at the top and on a body in uniform circular motion (PHY-MP-15, MP-23) |
| K9 | Graph-stimulus items: piecewise-linear graphs generated from the problem, read slope/area/intercept, leak-safe rendering | NEW | figure tools render graphs (IN) but no item binds a graph to its data with readability and leak checks (coverage audit) | Motion in a Straight Line v-t and a-t areas (PHY-SL-18, 19) |
| K10 | Comparison and scaling items (what happens to X if Y doubles; rank cases) | NEW | no comparison pattern exists in v3; MP has one compare family (PROJ-COMPARE) built as a template | planned for Stage 3 |
| K11 | Decision items (which case applies: moves or not, slack or taut, contact or not) with the decision computed by an engine | NEW | none | planned for Stage 3 |

## Totals

Planned stage: Stage 2 18, Stage 3 13, Owner decision 4, Deferred 3.
Calculation support (Stage 1 agent's probe-verified scores, re-labelled): NEW 10, EX 15, IN 11, n/a (conceptual) 2.
No LoM question has been produced by any capability yet, so no LoM skill is IQ in any dimension.

## Skills

| Skill | Stage | Capabilities | Calculation | Distractors (value/choice/statement/diagram; executable) | Verification | Reason |
|---|---|---|---|---|---|---|
| LOM-01 | Stage 2 | K7 (NEW) | NEW | 0/1/3/0; 0 | NEW: statement-bank review / diagram validity checker | conceptual pattern (statement bank) |
| LOM-02 | Stage 3 | K2 (NEW), K10 (NEW), K1 (IQ) | EX | 1/2/0/0; 1 | NEW: independent reference solver per capability (pattern IQ: experiments/qb/reference.py); blind solve IQ for L2-L3 only (Exp 2) | needs the comparison pattern |
| LOM-03 | Stage 2 | K2 (NEW), K1 (IQ) | IN | 3/1/0/0; 3 | NEW: independent reference solver per capability (pattern IQ: experiments/qb/reference.py); blind solve IQ for L2-L3 only (Exp 2) | core numeric use of the force-balance engine |
| LOM-04 | Stage 3 | K2 (NEW), K5 (EX), K1 (IQ) | IN | 4/0/0/0; 4 | NEW: independent reference solver per capability (pattern IQ: experiments/qb/reference.py); blind solve IQ for L2-L3 only (Exp 2) | vector momentum change; follows K2 |
| LOM-05 | Stage 3 | K5 (EX), K1 (IQ), K7 (NEW) | IN | 3/0/1/0; 3 | NEW: independent reference solver per capability (pattern IQ: experiments/qb/reference.py); blind solve IQ for L2-L3 only (Exp 2) | impulse; qualitative part via K7 |
| LOM-06 | Stage 2 | K9 (NEW), K1 (IQ) | NEW | 4/0/0/0; 4 | NEW: independent reference solver per capability (pattern IQ: experiments/qb/reference.py); blind solve IQ for L2-L3 only (Exp 2) | graph pattern (area) |
| LOM-07 | Stage 2 | K9 (NEW), K1 (IQ) | EX | 3/0/1/0; 3 | NEW: independent reference solver per capability (pattern IQ: experiments/qb/reference.py); blind solve IQ for L2-L3 only (Exp 2) | graph pattern (slope) |
| LOM-08 | Owner decision | K5 (EX), K1 (IQ) | NEW | 4/0/0/0; 4 | NEW: independent reference solver per capability (pattern IQ: experiments/qb/reference.py); blind solve IQ for L2-L3 only (Exp 2) | variable mass is outside the NEET wording (JEE Advanced); keep or drop |
| LOM-09 | Stage 2 | K7 (NEW), K8 (NEW) | NEW | 1/1/2/0; 1 | NEW: independent reference solver per capability (pattern IQ: experiments/qb/reference.py); blind solve IQ for L2-L3 only (Exp 2) | conceptual and diagram patterns |
| LOM-10 | Stage 3 | K4 (EX), K1 (IQ) | IN | 3/1/0/0; 3 | NEW: independent reference solver per capability (pattern IQ: experiments/qb/reference.py); blind solve IQ for L2-L3 only (Exp 2) | connected bodies; follows K4 |
| LOM-11 | Stage 3 | K5 (EX), K1 (IQ) | IN | 4/0/0/0; 3 | NEW: independent reference solver per capability (pattern IQ: experiments/qb/reference.py); blind solve IQ for L2-L3 only (Exp 2) | momentum bookkeeping |
| LOM-12 | Stage 3 | K5 (EX), K1 (IQ) | EX | 4/0/0/0; 4 | NEW: independent reference solver per capability (pattern IQ: experiments/qb/reference.py); blind solve IQ for L2-L3 only (Exp 2) | momentum bookkeeping with relative velocity |
| LOM-13 | Stage 2 | K7 (NEW), K4 (EX) | NEW | 1/0/3/0; 1 | NEW: independent reference solver per capability (pattern IQ: experiments/qb/reference.py); blind solve IQ for L2-L3 only (Exp 2) | conceptual part via K7; numeric part in Stage 3 |
| LOM-14 | Stage 2 | K8 (NEW) | n/a (conceptual) | 0/0/0/6; 0 | NEW: statement-bank review / diagram validity checker | free-body-diagram pattern |
| LOM-15 | Stage 2 | K2 (NEW), K1 (IQ) | EX | 4/0/0/0; 4 | NEW: independent reference solver per capability (pattern IQ: experiments/qb/reference.py); blind solve IQ for L2-L3 only (Exp 2) | equilibrium via K2 |
| LOM-16 | Stage 2 | K2 (NEW), K1 (IQ) | IN | 2/1/0/0; 2 | NEW: independent reference solver per capability (pattern IQ: experiments/qb/reference.py); blind solve IQ for L2-L3 only (Exp 2) | resultant and equilibrant via K2 |
| LOM-17 | Stage 2 | K3 (NEW), K11 (NEW), K1 (IQ) | EX | 4/0/0/0; 4 | NEW: independent reference solver per capability (pattern IQ: experiments/qb/reference.py); blind solve IQ for L2-L3 only (Exp 2) | friction decision engine |
| LOM-18 | Stage 2 | K2 (NEW), K3 (NEW), K1 (IQ) | IN | 5/0/0/0; 5 | NEW: independent reference solver per capability (pattern IQ: experiments/qb/reference.py); blind solve IQ for L2-L3 only (Exp 2) | normal force from the perpendicular balance |
| LOM-19 | Stage 3 | K2 (NEW), K3 (NEW), K1 (IQ) | NEW | 3/0/0/0; 3 | NEW: independent reference solver per capability (pattern IQ: experiments/qb/reference.py); blind solve IQ for L2-L3 only (Exp 2) | optimisation (best angle); assigned (was unassigned in Stage 1) |
| LOM-20 | Stage 2 | K3 (NEW), K1 (IQ) | EX | 3/1/0/0; 3 | NEW: independent reference solver per capability (pattern IQ: experiments/qb/reference.py); blind solve IQ for L2-L3 only (Exp 2) | friction decision engine |
| LOM-21 | Stage 2 | K3 (NEW), K11 (NEW), K1 (IQ) | EX | 4/1/0/0; 4 | NEW: independent reference solver per capability (pattern IQ: experiments/qb/reference.py); blind solve IQ for L2-L3 only (Exp 2) | friction on an incline |
| LOM-22 | Stage 2 | K3 (NEW), K7 (NEW), K1 (IQ) | EX | 2/1/1/0; 2 | NEW: independent reference solver per capability (pattern IQ: experiments/qb/reference.py); blind solve IQ for L2-L3 only (Exp 2) | friction direction (decision) and limit |
| LOM-23 | Stage 2 | K7 (NEW) | n/a (conceptual) | 0/0/5/0; 0 | NEW: statement-bank review / diagram validity checker | conceptual pattern |
| LOM-24 | Stage 3 | K3 (NEW), K4 (EX), K11 (NEW), K1 (IQ) | NEW | 3/1/0/0; 3 | NEW: independent reference solver per capability (pattern IQ: experiments/qb/reference.py); blind solve IQ for L2-L3 only (Exp 2) | needs K3 and K4 together |
| LOM-25 | Stage 3 | K4 (EX), K1 (IQ) | IN | 4/0/0/0; 4 | NEW: independent reference solver per capability (pattern IQ: experiments/qb/reference.py); blind solve IQ for L2-L3 only (Exp 2) | connected bodies |
| LOM-26 | Stage 3 | K4 (EX), K3 (NEW), K11 (NEW), K1 (IQ) | EX | 5/0/0/0; 5 | NEW: independent reference solver per capability (pattern IQ: experiments/qb/reference.py); blind solve IQ for L2-L3 only (Exp 2) | connected bodies with a friction decision |
| LOM-27 | Deferred | K4 (EX) | EX | 3/1/0/0; 3 | NEW: independent reference solver per capability (pattern IQ: experiments/qb/reference.py); blind solve IQ for L2-L3 only (Exp 2) | JEE Advanced constraint problems; needs a constraint builder; low NEET value |
| LOM-28 | Deferred | K4 (EX) | NEW | 3/0/0/0; 3 | NEW: independent reference solver per capability (pattern IQ: experiments/qb/reference.py); blind solve IQ for L2-L3 only (Exp 2) | massive rope (continuous mass); JEE level; low NEET value |
| LOM-29 | Stage 2 | K2 (NEW), K1 (IQ) | EX | 3/1/0/0; 3 | NEW: independent reference solver per capability (pattern IQ: experiments/qb/reference.py); blind solve IQ for L2-L3 only (Exp 2) | spring force and balance readings via K2; assigned (was unassigned in Stage 1) |
| LOM-30 | Deferred | K4 (EX), K2 (NEW) | NEW | 4/0/0/0; 2 | NEW: independent reference solver per capability (pattern IQ: experiments/qb/reference.py); blind solve IQ for L2-L3 only (Exp 2) | instantaneous accelerations after a cut; JEE Advanced |
| LOM-31 | Stage 2 | K2 (NEW), K1 (IQ) | IN | 4/0/0/0; 4 | NEW: independent reference solver per capability (pattern IQ: experiments/qb/reference.py); blind solve IQ for L2-L3 only (Exp 2) | normal force in an accelerating lift via K2 |
| LOM-32 | Owner decision | K6 (EX), K2 (NEW), K1 (IQ) | EX | 4/1/0/0; 4 | NEW: independent reference solver per capability (pattern IQ: experiments/qb/reference.py); blind solve IQ for L2-L3 only (Exp 2) | pseudo-forces: JEE Advanced syllabus, not NEET/CBSE wording; keep or drop |
| LOM-33 | Stage 2 | K7 (NEW), K8 (NEW) | NEW | 0/1/2/1; 0 | NEW: statement-bank review / diagram validity checker | conceptual and diagram patterns |
| LOM-34 | Stage 3 | K6 (EX), K1 (IQ) | EX | 4/0/0/0; 4 | NEW: independent reference solver per capability (pattern IQ: experiments/qb/reference.py); blind solve IQ for L2-L3 only (Exp 2) | circular dynamics relations |
| LOM-35 | Stage 3 | K6 (EX), K3 (NEW), K1 (IQ) | IN | 2/1/1/0; 2 | NEW: independent reference solver per capability (pattern IQ: experiments/qb/reference.py); blind solve IQ for L2-L3 only (Exp 2) | circular dynamics with friction |
| LOM-36 | Stage 3 | K6 (EX), K2 (NEW), K1 (IQ) | IN | 4/0/0/0; 3 | NEW: independent reference solver per capability (pattern IQ: experiments/qb/reference.py); blind solve IQ for L2-L3 only (Exp 2) | banking |
| LOM-37 | Owner decision | K6 (EX), K2 (NEW), K1 (IQ) | EX | 4/0/0/0; 4 | NEW: independent reference solver per capability (pattern IQ: experiments/qb/reference.py); blind solve IQ for L2-L3 only (Exp 2) | conical pendulum: not named in any syllabus line; standard in JEE coaching |
| LOM-38 | Owner decision | K6 (EX), K1 (IQ) | EX | 4/0/0/0; 4 | NEW: independent reference solver per capability (pattern IQ: experiments/qb/reference.py); blind solve IQ for L2-L3 only (Exp 2) | vertical circle: NEET lists it under Work, Energy and Power; hump/dip is Laws of Motion |