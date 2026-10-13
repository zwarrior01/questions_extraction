# Stage 2 build plan: Laws of Motion item models

Exp 3, Stage 1 deliverable. Builds on `construct_map.md` (38 skills), `coverage.md` (engine full 11 / partial 15 /
none 12; design full 27 / partial 11) and `inventory.md`. Nothing here is built yet. Stage 2 starts only after Gate 1.

## 0. Decisions the owner should make before Stage 2

1. **Where new physics lives.** New LOM relations (spring force, momentum conservation, thrust, a friction decision, a
   2x2 equilibrium) cannot be added to the JS formula library without editing `frontend/notes/math-formulas.js`
   (its declaration functions are not exported). The protocol forbids touching production code, so I plan to keep
   all new physics in Python under `exp3_lom/` (v3 style), call the JS engines only through `node` for what already
   exists, and list the JS additions as a later, separate production change. Please confirm.
2. **Figures in Stage 2 or not.** 11 skills are design-partial mainly because items cannot carry a figure (no field in
   the v3 record or the export; a default `aria-label` that states the formula). I propose text-only items in Stage 2,
   plus one figure archetype (free-body-diagram choice) as a measured pilot, and no graph items yet.
3. **Verifier models.** v3's layer 3 uses DeepSeek and Gemini; Gemini is excluded here. I propose DeepSeek for the ask
   round trip and one blind solver, and GPT-5.6 Terra only where a measured need appears, all through `v3/llm.py` with
   `measure.log_ai_calls`.
4. **Syllabus edges** (`EFFORT.md`, judgement list): keep or drop LOM-08 (variable mass), LOM-32 (pseudo-forces),
   LOM-37 (conical pendulum), LOM-38 (vertical circle, which NEET lists under Work, Energy and Power).

## 1. Architecture for Stage 2 (reuse first)

```
construct card (construct_map.json)                 owner-approved, read by the item model and by the reference solver
        |
item model (Python, exp3_lom/models/*.py) = v3 pattern: generate(rng, variant, level) -> v3 common.problem(...)
        |-- key + intermediates: existing JS engines via one bridge   (math-*.js formulas, SIM, figures compute)
        |                        or new Python engine where none exists (exp3_lom/engines/*.py)
        |-- distractors: one function per error operator in the card, choose_distractors(require_any = central error)
        |-- must_not_state: patterns written from T; must_state: from 'may state'
        |-- steps: guided steps from the engine's working
wording: v4 exp1 approach (Muse drafts K templates per signature, checked on other instances) or per-item v3 realize
checks:  v3 verify layers 1-2 unchanged; layer 3 with non-Gemini models; production linter via export.to_q_obj
reference: a separate agent writes exp3_lom/reference.py from the construct cards alone (stdlib only, no shared code)
```

One small new piece of shared plumbing: `exp3_lom/engines/js.py`, a Python wrapper that sends `{tool|formula, params}`
to a single long-lived `node` process (one process for all calls; `figtools.js compute` already proves the pattern) and
returns exact values. Every call pins its formulas (the route-finder's unpinned chain gave -16.32 m for a 16 m answer).

## 2. Item models, in build order (exam value per unit of new code)

"Reuse" says what is existing code; "new" what must be written. Effort is agent time including offline tests.

| # | Item model | Skills | Reuse | New | Exam value | Effort |
|---|---|---|---|---|---|---|
| 1 | `lift_reading` | 31, 02 | `lift_scale`, `body_up/down` (sign slip = central misconception) | motion-description -> sign of a; comparison variant | NEET, JEE Main high | 0.5 h |
| 2 | `pulley_pair` | 26 (table, Atwood), 25 | `atwood_*`, `body_*` + SIM, `pulley_blocks` (at-rest case) | error operators (T = m2 g, one-mass denominator, a = g, clamp force T) | high | 1 h |
| 3 | `curve_speed` | 35, 36, 34 | `banking*`, `banked_road`, `centripetal`, `friction` | omega/rpm form; N = mg cos(theta) operator | high | 1 h |
| 4 | `impulse_force` | 05, 04 | `impulse*`, `momentum`, `wall_bounce`, `vector_diagram` | rebound bookkeeping; height-to-speed variant via `eq3` | high | 0.75 h |
| 5 | `contact_and_strings` | 10, 25 | PLAN `combine` + `newton2`, `body_table(_rough)` | n-block parameterisation; which-interface variants | high | 0.75 h |
| 6 | `net_force` | 03, 16 | `newton2`, `net_force`, `resultant`, `free_body` and `vector_diagram` computes | i, j variant; remove-one-force variant | medium-high | 0.75 h |
| 7 | `recoil_explosion` | 11 | `recoil`, `vector_diagram` | fragment geometry; scalar-sum operator | high | 0.75 h |
| 8 | `friction_decision` (engine + items) | 17, 20, 21, 22 (numeric), 18 | `friction`, `normal_pull`, `incline_*`, `body_incline_*_rough`, `eq3` | **engine E1** (moves or not; static value; kinetic acceleration; direction), incline and level variants | high | 2 h |
| 9 | `string_equilibrium` | 15 | `rope_pull`, `vector_diagram` (checks only) | **engine E2** 2x2 component equilibrium; Lami and sin/cos operators | high | 1.25 h |
| 10 | `statement_sets` (archetype) | 01, 09, 13, 23, 33, 22 (direction), 05 (qualitative) | SB theory kinds (key from verdicts), v3 options and cue checks | **archetype A1** proposition bank (~120 propositions, each with truth, reason, misconception id) and assembly into statements / assertion-reason / match; schema check that SB lacks | high (NEET) | 3.5 h + owner review |
| 11 | `circular_extras` | 37, 38, 34 | `banking`, `vertical_circle`, `centripetal` | **engine E3** conical geometry and period; top/bottom/hump forces | medium-high | 1.25 h |
| 12 | `momentum_exchange` | 12, 08 | PLAN arithmetic | **engine E4** ground/relative velocity bookkeeping; mass-flow force | medium | 1.25 h |
| 13 | `pseudo_frames` | 32 | `train_drop` | pendulum-in-vehicle, wedge condition (E5, small) | JEE | 1 h |
| 14 | `stacked_blocks` | 24 | E1 | **engine E6** together-or-slipping case analysis | JEE high | 1.5 h |
| 15 | `fbd_choice` (archetype, pilot) | 14 (and 09, 33 diagrams) | `free_body` render (wrong diagrams are parameter edits) | **archetype A2**: interaction model -> force list; diagram operators; figure field in the record and export; SVG text leak scan; label override | CBSE, NEET medium | 5 h |
| 16 | `force_graphs` | 06, 07 | `position` derivative | **engine E7** piecewise-linear signed area and slope; needs a graph in the item (A3) | medium | 3 h (with A3) |
| 17 | later: `pulley_constraints`, `cut_support`, `massive_rope` | 27, 30, 28 | SIM movable-pulley formulas | constraint builder; instant-acceleration solver; figures | JEE | 4 h |

**Reuse ratio forecast.** Of the 17 rows, 1-7 (7) are built mainly from existing components; 8, 9, 11 reuse existing
formulas for most outputs but add a small engine; 10, 15 and 16 are new archetypes. Counting rows 1-7 plus 8 and 11
(existing formulas compute most keys), about **9 of 17 = 53%**: just above the protocol's 50% threshold, and below it if
the owner counts only rows 1-7 (41%). This is the main risk to the "Go" criterion and should be measured, not argued.

## 3. New engines and archetypes: chapter-specific or general

| Id | What | Scope | Serves outside LOM |
|---|---|---|---|
| E1 | static/kinetic friction decision (moves or not, friction value and direction, acceleration) for one body under given forces on a level or inclined surface | general mechanics | Work-energy (friction work), rotation (rolling without slipping threshold) |
| E2 | 2D equilibrium of a point under n forces with two unknown magnitudes (component solve, exact) | general | statics in rotation chapter, electrostatics (charged bob on threads) |
| E3 | circular-motion geometry: conical pendulum, top/bottom of a vertical circle, hump/dip | chapter-specific (some reuse in gravitation/WEP) | WEP vertical circle |
| E4 | momentum bookkeeping with ground/relative velocities and mass flow | general | systems of particles, collisions |
| E5 | accelerating-frame helper (pseudo-force -ma added to a free body) | general | rotation (rolling on accelerating planks), fluids (liquid surface in accelerating tank) |
| E6 | two stacked bodies with friction: together-or-slip case analysis | chapter-specific (JEE) | rotation (plank and cylinder) with extension |
| E7 | piecewise-linear graph area and slope | general | SL (v-t, a-t), WEP (F-x work), thermodynamics (P-V work) |
| A1 | proposition bank + statement-set / assertion-reason / match assembly with stored truth | general | every chapter, every subject |
| A2 | free-body-diagram choice with code-drawn figures and diagram error operators | general (mechanics) | any force chapter |
| A3 | graph or figure inside an item (record field, export field, alt-text leak scan) | general | every chapter with diagrams |

## 4. Verification plan

**Independent reference.** As the protocol prescribes, a separate agent receives only `construct_map.json` (statements,
T, error operators) and writes `exp3_lom/reference.py`: stdlib Python, exact fractions where possible, closed forms
written from physics (not from the item models or the JS library). For every generated item it recomputes the key, each
intermediate a guided step asks for, and each distractor from its `error_id`. Disagreement fails the item. This mirrors
`experiments/qb/reference.py`, which agreed with every MP pool instance.

**Offline tests per item model** (v3 `test_models.py` pattern): every variant generates for 40 seeds; options distinct;
key flagged once; TeX valid; implied quantities physically plausible (e.g. tension positive, mu between 0.05 and 1.2,
banking angle below 45 degrees, speeds below 40 m/s on roads); the central misconception present (`require_any`).

**Metamorphic tests** (no reference needed; each catches a different class of engine bug):

| Relation | Applies to |
|---|---|
| scale all masses by k: accelerations unchanged, forces times k | 03, 10, 25, 26, 31, 34, 36 |
| swap the two Atwood masses: a changes sign, T unchanged | 26 |
| mu -> 0 gives the smooth-surface result; banking with mu = 0 gives v_max = v_min = v0 | 17, 21, 26, 36 |
| incline angle -> 0 gives the level-surface result; at tan theta = mu_s the block is on the edge (a = 0, f = mu_s N) | 20, 21 |
| lift a -> -a reflects the reading about mg; a = -g gives 0 | 31 |
| push from the other side: contact force m2 a becomes m1 a | 10 |
| total momentum before = after, recomputed from the item's numbers | 11, 12 |
| increasing mu never increases the down-slope acceleration; increasing a breaking tension never lowers v_max | 21, 34 |
| every key's dimensions match the asked quantity (v3 `kb` dimension algebra) | all numeric |
| a distractor equal to the key under a plausible rounding is rejected (tolerance sweep) | all numeric |

**Propositions (A1).** Each proposition is written with its truth value, reason and source principle; a second agent
labels truth blind; disagreements go to the owner; negation pairs must receive opposite labels; owner reviews the whole
bank once (it is the item-model review for conceptual items).

**Diagrams (A2).** The forces drawn in the key diagram, summed by `free_body.compute`, must equal m*a from the physics
engine (equilibrium items: zero); every wrong diagram must differ from the key by exactly one named diagram operator;
the rendered SVG text (labels, title, alt text) is scanned against `must_not_state`.

**Wording.** v3 record checks R1-R5 and generic cue checks G1-G6 unchanged; must_not_state patterns written from each
T and tested with paraphrased leak sentences (v3's 11/42 pattern recall on another vendor's paraphrases says patterns
alone are weak, so the owner reviews templates once per item model).

## 5. Effort estimate

| Work | Agent time | Owner time |
|---|---|---|
| Gate 1 review of 38 construct cards (timed sheet) | - | 60-90 min |
| Bridge `engines/js.py` + shared test harness | 1 h | - |
| Item models 1-9 (text, reuse-heavy) | 8-9 h | - |
| A1 proposition bank (~120 propositions) + statement items | 3.5 h | 45-60 min (bank review) |
| Item models 11-14 | 5 h | - |
| A2 FBD pilot (if approved) | 5 h | 15 min (diagram sample) |
| Separate reference-solver agent | 2-3 h | - |
| Sample sheet, 15-20 items per item model (Gate 2) | 1 h | 15 item models x ~6 min = about 90 min |
| **Total (without rows 16-17)** | **about 26-28 h** | **about 3.5-4.5 h** |

Owner time stays under the 8 h "Go" bound if the construct map needs at most one revision round. Model cost for wording
is small (v3: $0.0005 per item with Muse; template wording near zero at run time).

## 6. Risks

- **Reuse is borderline** (section 2): the claim "about 50% of item models on existing components" depends on how the
  owner counts rows 8 and 11.
- **JS engine trust:** two silent failures found in Stage 1 (route-finder physics-free chain; assertion-reason key from
  misnamed fields). Every JS call must be pinned and re-derived by the reference solver.
- **Error-operator realism:** generic formula slips are often not real misconceptions (Atwood slips give +-10 m/s^2).
  Each item model needs hand-chosen operators from the construct card; their plausibility is an owner judgement.
- **Leaks through figures** if figures are used (default alt text states formulas).
- **Rank balancing vs priors** in `choose_distractors` can drop the most common error; add a rule.
