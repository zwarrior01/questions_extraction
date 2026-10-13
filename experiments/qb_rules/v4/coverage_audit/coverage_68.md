# Coverage audit: 68 Physics rules, engine vs question design (2026-10-13)

Independent reviewer, read-only on the repository except `experiments/qb_rules/v4/coverage_audit/`. This audit tests the 'about seven engines' estimate in `ARCHITECTURE_ASSESSMENT_2026-10-13.md` section 2. Data: `coverage_68.json` (written by `build.py`); probes: `scratch/`. No LLM calls, no stored question text read.

## Scales

- **Engine**: `exists` = a component computes the key and the computable wrong answers today; `small` = a small extension of an existing component (new formula declarations, a missing root, KB entries, a helper); `new` = no component to extend; `not computable` = correctness rests on judgement.
- **Design**: `exists` = a working item model (v3 model or MP template family) already covers the micro-skill; `configurable` = an existing archetype (v3 numeric/tuple/selection MCQ with error operators, qx-qb-template chain with mistakes, va_dir concept choice) plus new data, setups and operators. This includes writing a new v3-style Python model in an existing archetype, which is code, not data; the note says which route. `new design` = needs a new archetype, representation, answer type or verification method; `hard` = no reliable automated design known.
- Representation rule: a situation diagram that only depicts what the text states is treated as optional. A graph whose reading is the skill, or that carries the data, is essential. Five rules whose representation is a graph but whose skill survives in equation form are scored leniently, and the strict alternative is reported.

## Totals

| Axis | exists | small | new | not computable |
|---|---|---|---|---|
| Engine (68) | 39 | 23 | 5 | 1 |

| Axis | exists | configurable | new design | hard |
|---|---|---|---|---|
| Design (68), lenient on graph representation | 19 | 38 | 9 | 2 |
| Design (68), strict: graph representation required | 19 | 33 | 14 | 2 |

By chapter:

| Chapter | Engine exists/small/new/not computable | Design exists/configurable/new design/hard |
|---|---|---|
| Units and Measurements (20) | 12 / 6 / 2 / 0 | 10 / 7 / 3 / 0 |
| Motion in a Straight Line (22) | 11 / 9 / 2 / 0 | 0 / 17 / 5 / 0 |
| Motion in a Plane (26) | 16 / 8 / 1 / 1 | 9 / 14 / 1 / 2 |

Verified by running code: 49/68 rules (the rest by reading code; marked per rule).

**Both axes good** (engine exists and design exists): 19 rules. **Engine computable today but no item model** (engine exists, design not exists): 20 rules.

## Engine families (my grouping)

| Family | Rules | Count | exists / small / new / not computable |
|---|---|---|---|
| dimension-vector algebra | UM-02, UM-03, UM-13, UM-14, UM-15, UM-16, UM-17, UM-18, UM-19, UM-20 | 10 | 8 / 2 / 0 / 0 |
| 1-D kinematics (formula chains, phases, two bodies, events) | SL-01, SL-04, SL-05, SL-06, SL-07, SL-09, SL-10, SL-11, SL-12, SL-21 | 10 | 8 / 1 / 1 / 0 |
| 2-D vector algebra | MP-02, MP-03, MP-04, MP-05, MP-06, MP-07, MP-09, MP-10, MP-11, MP-22 | 10 | 5 / 5 / 0 / 0 |
| 2-D kinematics and projectiles | MP-08, MP-13, MP-14, MP-15, MP-16, MP-17, MP-18, MP-19, MP-20, MP-21 | 10 | 9 / 1 / 0 / 0 |
| calculus on motion functions | SL-13, SL-14, SL-15, SL-16, SL-22 | 5 | 1 / 4 / 0 / 0 |
| motion graphs (construct, read, areas, admissibility) | SL-17, SL-18, SL-19, SL-20 | 4 | 1 / 2 / 1 / 0 |
| decimal precision and rounding | UM-05, UM-06, UM-12 | 3 | 1 / 2 / 0 / 0 |
| uncertainty propagation | UM-09, UM-10, UM-11 | 3 | 3 / 0 / 0 / 0 |
| kinematic state at an instant (signs and directions of v, a) | SL-02, SL-03, SL-08 | 3 | 1 / 2 / 0 / 0 |
| circular kinematics | MP-23, MP-24, MP-25 | 3 | 2 / 1 / 0 / 0 |
| curated fact tables (classification) | UM-01, MP-01 | 2 | 0 / 2 / 0 / 0 |
| measurement data models (statistics, simulated readings) | UM-07, UM-08 | 2 | 0 / 0 / 2 / 0 |
| angle units and small-angle geometry | UM-04 | 1 | 0 / 1 / 0 / 0 |
| pursuit by symmetry (ODE) | MP-12 | 1 | 0 / 0 / 1 / 0 |
| propositions / assertion-reason | MP-26 | 1 | 0 / 0 / 0 / 1 |

**Against the earlier estimate (seven engines plus propositions plus bespoke).** The grouping into families broadly holds: I count 15 families, several of them tiny. What does not hold is the claim that these are engines in the sense of reusable components:
- dimension algebra is one real engine (kb.py);
- kinematics is a declared-formula library with a route-finder, typed per physical dimension;
- vector algebra is a handful of dimension-typed formulas, with no quadrant-aware angle;
- calculus covers cubic polynomials, with no integration;
- measurement numerics is one function set per v3 model, not a shared engine.

Differences in assignment:
- SL-02, SL-03 and SL-08 are computable from a kinematic state, not propositions.
- UM-01 and MP-01 are fact tables (deterministic once curated), not propositions.
- Only MP-26 is genuinely not computable.
- UM-07 and UM-08 need small data-model engines that do not exist.

## Most common design gaps

1. **No Motion in a Straight Line item model or template exists.** All 22 SL rules have design score 'configurable' or worse; none 'exists'. The kinematics engines (route, position) have never been used by a generator.
2. **Two machineries that do not meet.** The kinematics and vector engines are JavaScript (math-*.js, qb-generic chains). The MCQ assembly with anti-cue selection (choose_distractors, rank balancing), the must_state/must_not_state leak contract and the generic cue checks are Python (v3). Every 'configurable' SL/MP rule that must be a single-correct MCQ needs a port in one direction or the other, or a bridge. The qx-qb-template chain also cannot call the position tool, which blocks the calculus rules from the JSON route.
3. **Graph and figure as stimulus.** SL-17, 18, 19, 20 need it outright; SL-07, 09, 14, 15 and 22 need it under a strict reading; UM-08 needs it with an instrument figure. figures-phys.js renders the curves (verified), but no item model binds a figure to instance data with a readability and no-answer-reveal check. qb-generic accepts 3 figure builders.
4. **Verified propositions, statements and categorical judgements.** MP-26 (hard), UM-19, SL-02 (statement truth on a computed motion), UM-07 and UM-08 (categorical verdict from data and a stated criterion), SL-20 (graph options). The only statement machinery (solve-build theory kinds) takes LLM-written verdicts.
5. **Dimension-typed formulas instead of a vector engine.** comp_x/comp_y accept only velocities, pythagoras only lengths, resultant_perp only forces, and atan has no quadrant handling (all verified by running). MP-05, 06, 07, 11, 22 and 24 each hit this. A small dimension-generic vector module would clear most of them. The earlier 'vector algebra engine' is an aspiration, not a component.
6. **Calculus limited to polynomial x(t) of degree 3 or less, with no integration and no CAS.** SL-14, 15, 16 and 22 and general MP-21 trajectories. Polynomial integration is easy; anything else needs sympy or similar (not installed).
7. **Rule text in conflict with a leak-free design.** UM-06 and UM-12 ask to state the convention that is being tested.
8. **L5 insight items.** MP-12 (hard), MP-18, SL-22 and MP-21 are computable, but no archetype produces the insight the level claims.

## Per-rule table

| Rule | Engine | Engine family | Design | Missing for design | Ran |
|---|---|---|---|---|---|
| PHY-UM-01 | small | curated fact tables (classification) | configurable | A selection item model on a base-quantity/unit table (the dim_equiv selection archetype with a new truth source). The distractors mix units with quantities, for example 'kelvin' offered as a quantity. | yes |
| PHY-UM-02 | exists | dimension-vector algebra | exists | - | yes |
| PHY-UM-03 | exists | dimension-vector algebra | exists | - | yes |
| PHY-UM-04 | small | angle units and small-angle geometry | configurable | A qx-qb-template family (chain: convert + new formula) or a v3 model. The error operators would be: degrees used as radians, diameter for radius, a missed arcsec conversion. | yes |
| PHY-UM-05 | exists | decimal precision and rounding | configurable | A counting/zero-placement variant whose error operators are the rule's misconception (leading zeros counted, trailing decimal zeros dropped, ambiguous trailing integer zeros). | yes |
| PHY-UM-06 | small | decimal precision and rounding | configurable | Tie-case setups plus a half-up versus half-even operator in the sigfig archetype. | yes |
| PHY-UM-07 | new | measurement data models (statistics, simulated readings) | new design | A data-table representation of readings, and a categorical answer (accurate/precise/both/neither) decided by a stated numeric criterion against a reference value. | no |
| PHY-UM-08 | new | measurement data models (statistics, simulated readings) | new design | An instrument figure (or reading table) as the stimulus, bound to instance data and checked for consistency. The answer is categorical (systematic/random; correct by subtraction or by repetition). | no |
| PHY-UM-09 | exists | uncertainty propagation | exists | - | yes |
| PHY-UM-10 | exists | uncertainty propagation | exists | - | yes |
| PHY-UM-11 | exists | uncertainty propagation | exists | - | yes |
| PHY-UM-12 | small | decimal precision and rounding | configurable | A numeric MCQ in the v3 archetype. Operators: exponent read as order, boundary misapplied, wrong rounding. | no |
| PHY-UM-13 | exists | dimension-vector algebra | exists | - | yes |
| PHY-UM-14 | exists | dimension-vector algebra | exists | - | yes |
| PHY-UM-15 | exists | dimension-vector algebra | exists | - | yes |
| PHY-UM-16 | exists | dimension-vector algebra | exists | - | yes |
| PHY-UM-17 | exists | dimension-vector algebra | configurable | dim_power with the new basis as factors (an exponent-tuple answer). A selection variant ('which set cannot serve as fundamental units') would reuse the dim_equiv selection pattern with a rank check. | yes |
| PHY-UM-18 | exists | dimension-vector algebra | exists | - | yes |
| PHY-UM-19 | small | dimension-vector algebra | new design | A 'cannot be ruled out by dimensions' multi-candidate pattern, or a verified-proposition assertion-reason archetype. Neither exists. | no |
| PHY-UM-20 | small | dimension-vector algebra | configurable | dim_power, dim_const or dim_equiv with cross-domain kb entries and relations. The defining law must be supplied in the stem when it lies outside Class 11. | yes |
| PHY-SL-01 | exists | 1-D kinematics (formula chains, phases, two bodies, events) | configurable | A new qx-qb-template family (itinerary legs; mistake: net displacement reported as the distance, or the reverse). | yes |
| PHY-SL-02 | exists | kinematic state at an instant (signs and directions of v, a) | new design | A statement-judgement archetype whose truths are evaluated on a code-generated motion (counterexample search). va_dir's direction choices are the nearest pattern but are hard-coded to projectile/UCM. | yes |
| PHY-SL-03 | small | kinematic state at an instant (signs and directions of v, a) | configurable | A new 1-D variant in va_dir (concept_choice). generateConcept/motionAt are hard-coded per variant, so this is small code, not JSON. | no |
| PHY-SL-04 | exists | 1-D kinematics (formula chains, phases, two bodies, events) | configurable | A qx-qb-template family (equal distances vs equal times; mistake: arithmetic mean). | yes |
| PHY-SL-05 | exists | 1-D kinematics (formula chains, phases, two bodies, events) | configurable | A qx-qb-template family. Mistakes: u taken as 0, the formula's slipped forms (formulaSlips). | yes |
| PHY-SL-06 | exists | 1-D kinematics (formula chains, phases, two bodies, events) | configurable | A template with a 'linear scaling' mistake (s2 = s1*u2/u1) and a ratio variant. | yes |
| PHY-SL-07 | exists | 1-D kinematics (formula chains, phases, two bodies, events) | configurable | A template per phase topology. Mistake: velocity reset to 0 at the phase boundary. | yes |
| PHY-SL-08 | small | kinematic state at an instant (signs and directions of v, a) | configurable | A vertical variant in va_dir (concept_choice; small qb-core code). Distractor: 'a = 0 at the top'. | no |
| PHY-SL-09 | small | 1-D kinematics (formula chains, phases, two bodies, events) | configurable | A template whose answer uses both roots; mistakes: ascent time only, sum vs difference of times. | yes |
| PHY-SL-10 | exists | 1-D kinematics (formula chains, phases, two bodies, events) | configurable | A template: phase-1 platform motion, then free fall with u = v_release. Mistake: u = 0. | yes |
| PHY-SL-11 | new | 1-D kinematics (formula chains, phases, two bodies, events) | configurable | Once a meeting formula or tool exists, a template with these mistakes: delay ignored, wrong time origin, root outside the interval. | yes |
| PHY-SL-12 | exists | 1-D kinematics (formula chains, phases, two bodies, events) | configurable | A template with an interval-length parameter. | yes |
| PHY-SL-13 | exists | calculus on motion functions | configurable | A new item model. The qx-qb-template chain cannot call the position tool, so this is a v3-style Python model (polynomial calculus is trivial) or a chain-DSL extension. Operators: x or a reported for v, wrong time, power-rule slip. | yes |
| PHY-SL-14 | small | calculus on motion functions | configurable | A v3-style model with a polynomial v(t). Mistake: the signed integral reported as distance. | yes |
| PHY-SL-15 | small | calculus on motion functions | configurable | A v3-style model. Operators: integration constant omitted, v0 or x0 dropped. | yes |
| PHY-SL-16 | small | calculus on motion functions | configurable | A v3-style model. Operators: dv/dx given as a; v^2 used without the 1/2 (energy-style slip); sign/domain errors. | no |
| PHY-SL-17 | exists | motion graphs (construct, read, areas, admissibility) | new design | A graph-as-stimulus pattern: the figure is bound to instance data, the labelled points carry the answer, and a perceptual-margin check makes sure slopes and extrema are distinguishable by eye without revealing the answer. qb-generic accepts only 3 figure builders (vector_heading, two_vectors, river). | yes |
| PHY-SL-18 | small | motion graphs (construct, read, areas, admissibility) | new design | A graph stimulus with gridlines/ticks so that the areas are exactly readable; a read-off verification method; the signed-vs-unsigned area operator. | yes |
| PHY-SL-19 | small | motion graphs (construct, read, areas, admissibility) | new design | Graph stimulus as SL-18. Operator: the area reported as the final velocity (v0 forgotten). | no |
| PHY-SL-20 | new | motion graphs (construct, read, areas, admissibility) | new design | Options that are graphs (multi-graph figure options), a generator of plausible-but-invalid curves by named violation, and a categorical key. | no |
| PHY-SL-21 | exists | 1-D kinematics (formula chains, phases, two bodies, events) | configurable | A template with several starting offsets. Mistake: speeds subtracted when they should be added, or the reverse. | yes |
| PHY-SL-22 | small | calculus on motion functions | configurable | A v3-style model. Operators: first stationary point taken as the maximum, endpoint ignored, minimum reported. | no |
| PHY-MP-01 | small | curated fact tables (classification) | configurable | A selection item model (dim_equiv pattern) on the table. Distractor: 'has a direction, so it is a vector'. | no |
| PHY-MP-02 | exists | 2-D vector algebra | exists | - | yes |
| PHY-MP-03 | exists | 2-D vector algebra | exists | - | yes |
| PHY-MP-04 | exists | 2-D vector algebra | exists | - | yes |
| PHY-MP-05 | small | 2-D vector algebra | configurable | A template with a tuple answer and these operators: active rotation used for passive, angle sign, sin/cos swap. | yes |
| PHY-MP-06 | small | 2-D vector algebra | configurable | A template whose operators are the rule's misconception: wrong quadrant, ratio inverted, sign dropped. | yes |
| PHY-MP-07 | small | 2-D vector algebra | configurable | A template. Operators: sin for cos, a vector reported for a scalar, sign for obtuse angles, wrong order in the cross product. | yes |
| PHY-MP-08 | exists | 2-D kinematics and projectiles | configurable | A DISP-2D template (deferred in MP COVERAGE). Mistake: average speed reported as average velocity, and the reverse; unit conversion. | no |
| PHY-MP-09 | exists | 2-D vector algebra | configurable | New rel_vel contexts (car-to-car, aircraft and wind). Mistakes: velocities added instead of subtracted, frame reversed. | no |
| PHY-MP-10 | exists | 2-D vector algebra | exists | - | yes |
| PHY-MP-11 | small | 2-D vector algebra | configurable | A rel_vel-style template (umbrella or flag angle). Operators: angle from the wrong axis (complement), velocities added. | no |
| PHY-MP-12 | new | pursuit by symmetry (ODE) | hard | An insight archetype; novelty beyond the classic polygon setups. | no |
| PHY-MP-13 | exists | 2-D kinematics and projectiles | exists | - | yes |
| PHY-MP-14 | exists | 2-D kinematics and projectiles | exists | - | yes |
| PHY-MP-15 | exists | 2-D kinematics and projectiles | configurable | A find_H variant. Mistake: total velocity set to 0 at the apex, giving u^2/2g. The apex-speed check reuses va_dir's top phase. | yes |
| PHY-MP-16 | exists | 2-D kinematics and projectiles | exists | - | yes |
| PHY-MP-17 | exists | 2-D kinematics and projectiles | exists | - | yes |
| PHY-MP-18 | small | 2-D kinematics and projectiles | new design | Construction of observation sets with a proof of uniqueness (or explicit two-solution answers); an answer type with several valid solutions; distractors from the discarded root. | no |
| PHY-MP-19 | exists | 2-D kinematics and projectiles | configurable | A template. Operator: mean of the endpoint speeds. 'Path length / time' is not chain-computable (arc length), so that distractor needs new code or is omitted. | no |
| PHY-MP-20 | exists | 2-D kinematics and projectiles | configurable | A template with a magnitude + direction answer. The direction is a choice part. Operator: m*(change in speed), which is 0 for a full level flight (a strong distractor). | yes |
| PHY-MP-21 | exists | 2-D kinematics and projectiles | configurable | A template (projectile only). Operator: v^2/g (total acceleration used as normal). | no |
| PHY-MP-22 | small | 2-D vector algebra | configurable | A template, plus a va_dir-style direction choice. Operators: dv = 0 ('constant speed means constant velocity'), arc length v*dtheta, 2v. | yes |
| PHY-MP-23 | exists | circular kinematics | exists | - | yes |
| PHY-MP-24 | small | circular kinematics | configurable | A template. Operators: radial only, tangential only, magnitudes added. | yes |
| PHY-MP-25 | exists | circular kinematics | configurable | New ucm_num variants asking for omega, T, f or the angle swept. Operator: 2*pi forgotten (no_2pi exists). | yes |
| PHY-MP-26 | not computable | propositions / assertion-reason | hard | A verified proposition bank with expert-approved truth and explanation links; a leak-safe A-R generator. | no |

Per-rule notes, components and evidence are in `coverage_68.json`.

## Where I am unsure

- **PHY-UM-05**: Scored design 'configurable' although v3 evaluated sigfig under this rule. The model tests precision-in-arithmetic, not zero counting, and lacks the rule's misconception. If 'covers the topic' is enough, it is 'exists'.
- **PHY-UM-06, PHY-UM-12**: Construct conflict: the rule asks to state the convention, and stating it reveals the tested knowledge. 'Configurable' assumes the convention is tested without being named. If the rule text is binding, the design is 'hard' (reading comprehension only).
- **PHY-UM-07, PHY-UM-08**: Engine 'new' although the code is tiny. The score reflects that nothing exists to extend, not the effort. The design depends on stating a criterion that does not give the answer away.
- **PHY-UM-17**: Engine 'exists', but a singular basis is reported as 'inconsistent' or 'underdetermined', not as rank-deficient. Items explaining why a basis is invalid need that fixed.
- **PHY-UM-19**: Scored as a computable 'cannot be ruled out' variant plus new design. The rule asks for assertion-reason; in that form it is 'not computable / hard' like MP-26.
- **PHY-SL-07, SL-09, SL-14, SL-15, SL-22**: Design 'configurable' only for a text or equation form. Their representations are graphs (v_time, time_height, a_time, equation_and_graph). Under a strict reading all five are 'new design' (see the strict totals).
- **PHY-SL-11**: 'new' vs 'small' engine: a two-body meeting formula with delay could be hand-declared as one FORMULAS entry with a custom root selector. I scored 'new' because route and simultaneous cannot express it and event checks inside intervals do not exist.
- **PHY-SL-22, PHY-MP-18, PHY-MP-21**: Computable and designable as numerics, but the L5 depth the rules target is unlikely to emerge from chained formulas. The difficulty claims are unsupported.
- **PHY-MP-12**: 'hard' rather than 'new design': the item is buildable, but it fails the originality constraint by nature.
- **PHY-MP-08, MP-19, MP-21**: Engine 'exists' by reasoning about chain composition (typed formulas, product/sum). Not run as templates.
- **All 'exists' design scores from MP families (MP-02, 03, 04, 10, 13, 14, 16, 17, 23)**: These are guided numeric-entry or multi-select items, status in_review, and the owner review found repetition and layout leaks. Several variants have only 1-2 computed wrong answers, enough for numeric entry but not for a 4-option single-correct MCQ. The MP stems have no v3-style must_not_state contract; leak control is by review.
- **All 'exists' design scores from v3 (UM-02, 03, 09, 10, 11, 13, 14, 15, 16, 18)**: The usability figures come from a single non-blind reviewer (the author). UM-10 and UM-16 lack the rule's named misconception as an operator. UM-03 uses hypothetical, not real, unit systems.

## What was run (scratch/)

- `v3/test_models.py` (offline; all tests ok) and `v3/kb.py` (relations validate). These cover the 11 v3-evaluated rules.
- `node experiments/qb/build_pool.js --check` (pools byte-identical) and `python3 experiments/qb/reference.py` (every MP instance and hand case agrees).
- `scratch/mp_instances.js`: one instance per MP variant (stem, key, computed wrong answers, choice parts).
- `scratch/list_formulas.js`: the 98 declared formulas.
- `scratch/probe_kinematics.js`: position-tool derivatives and distance; degree-4 and non-polynomial refusals; route for SL-05, 06 and 07; s_nth; eq2's single root; the failed delayed-meeting route.
- `scratch/probe_vectors.js`: dimension typing of comp_x, pythagoras and resultant_perp; atan without quadrant; work_angle; relative-motion route.
- `scratch/probe_misc.js`: release from a balloon; QXMath.poly contents; H via eq3; product chains for dp and omega; no |dv| formula.
- `scratch/probe_units.js`: deg->rad works; arcsec, AU, ly, dyn and erg are not parsed.
- `scratch/probe_kb.py`: alternate bases and singular-basis reporting; missing cross-domain quantities; base-quantity classification by dimensions fails; rounding conventions.
- `scratch/probe_figures.js`: motion_plot x-t with labelled points, piecewise v-t with areas, vector_diagram, vernier with zero error, target_shots.

## Component legend

v3 = `experiments/qb_rules/v3/`; qb-generic.js, qb-core.js, math-*.js, solve-*.js and figures-phys.js are in `frontend/notes/`; templates are in `frontend/notes/data/qb/templates/`.
