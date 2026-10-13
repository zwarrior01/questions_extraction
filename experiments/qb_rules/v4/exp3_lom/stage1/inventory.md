# Inventory: existing components that could generate or verify Laws of Motion questions

Exp 3, Stage 1. Every component below was read; the ones marked **[ran]** were also exercised by code I ran, either the
component's own test suite or a throwaway probe in `scratch/` with my own numbers and an independent hand calculation.
**[read]** means the statement comes from reading the code only. No model calls were made. Nothing outside `exp3_lom/` was
written (test runs used `PYTHONDONTWRITEBYTECODE=1 -B`; the Node tests and probes only read files).

## Summary

| Component | Language | Computes | LOM relevance | Callable from a Python generator | Tests | Status |
|---|---|---|---|---|---|---|
| `v3/common.py` | Python | Problem record, distractors from named errors under anti-cue constraints, number formatting | domain-agnostic: reusable unchanged | yes (import) | via `v3/test_models.py` | [ran] |
| `v3/verify.py` layers 1-2 | Python | generic MCQ cue checks G1-G6; record checks R1-R5 (slots, writer-added maths, must-state, leak patterns) | reusable unchanged | yes (import; importing `llm` only loads `.env`) | none of its own; mutation runs in `v3/mutate.py` | [ran] |
| `v3/verify.py` layer 3 | Python | cross-vendor ask round trip, blind solves, critic | reusable (needs model calls) | yes | measured in REPORT section 4 | [read] |
| `v3/realize.py` | Python | Muse writer prompt and slot filling | reusable unchanged | yes | none | [ran] `fill` only |
| `v3/export.py` | Python | v3 item -> production question object | reusable unchanged; no figure field | yes | REPORT: all 42 v3 items pass the production linter | [ran] |
| `v3/kb.py` | Python | exact dimension algebra, 48 quantities with mistaken dimensions, 24 power laws | small: force, tension, momentum, impulse, spring constant dimensions | yes | `test_relations_validate` | [ran] |
| `v3/models/*.py` | Python | 7 UM item models (patterns to copy) | pattern only | yes | `v3/test_models.py` (6 tests) | [ran] 6/6 pass |
| `frontend/notes/math-*.js` | JavaScript | exact quantities, units, 98 formulas with rearrangements and generic slips, two-unknown solver, route-finder, polynomial derivatives | **high**: 30+ LOM formulas already registered | via `node` subprocess (no Python bridge for it yet) | `notes_gen/formula_check.js`, `solve_check.js`, `tests/*.test.js` | [ran] |
| `frontend/notes/solve-build.js` | JavaScript | guided "solve" moves, slips, new-number twins, theory items (statements, assertion-reason, pick one, match) | medium | via `node` | `tests/guided_solve`, `solve_twin*` | [ran] |
| `frontend/notes/data/solve/formula_banks.json` | JSON | per-chapter formula lists (`phy11-ch5` = Laws of Motion, 38 formulas) | index of which formulas a LOM item may use | yes (read JSON) | none | [read] |
| `frontend/notes/qb-generic.js` + `qb-core.js` | JavaScript | template schema v2 for MP families: params, chains of single formulas, rule-checked choices, guided steps, figures from three builders | low for LOM: no multi-body step, no FBD builder, numerical only | via `node` | `tests/qb_generic`, `qb_core`, `qb_stage2`, `qb_fixes` | [ran] |
| `experiments/qb/reference.py` | Python | independent reference solver for the MP pools | pattern only (MP-specific maths) | yes | `notes_gen/tests/test_qb_reference.py` | [ran] 7/7 pass; all pools agree |
| `frontend/notes/figures.js` + `figures-phys.js` | JavaScript | SVG figures with `compute()`; `free_body`, `vector_diagram` and about 17 other LOM-related tools | **high** for numbers and drawings; drawings not wired into items | via `node experiments/notes_gen/figtools.js compute -` | no unit tests for the LOM computes found | [ran] |
| `experiments/notes_gen/figtools.js` | JavaScript | Python-to-Node CLI: `catalog`, `check`, `compute` | the bridge a Python generator needs | yes (subprocess, JSON in/out) | none | [ran] |
| `v4/exp2_verification/constructs.py`, `checks.py` | Python | UM construct cards (T, M); fail-closed leak checks | pattern for LOM construct cards and leak checks | yes | exp2 pre-registration | [read] |
| `v4/exp1_templates/templates.py` | Python | Muse drafts reusable wording templates per signature, checked on other instances | reusable for LOM wording | yes | exp1 runs | [read] |
| `v4/measure.py` | Python | cost ledger (`log_ai_calls`) | required for any Stage 2 model call | yes | none | [read] (not run: it writes the ledger outside `exp3_lom/`) |
| `backend/services/question_quality.py: lint_question` | Python | production linter | final gate for exported items | yes | REPORT | [read] |

## 1. v3 item-model pipeline (`experiments/qb_rules/v3`)

### `common.py` [ran]
- **Computes:** `candidate(value, error_id, why, prior)`; `choose_distractors(key, cands, rng, same, ...)` picks 3 distractors
  from error-derived candidates under constraints (distinct, no component-wise-majority key for tuple answers, the rule's
  central misconception required via `require_any`, key rank balanced across the pool via `balance_rank`);
  `assemble_options`; `problem(...)` (the record: facts as slots, ask, must_state, must_not_state, options, key, steps,
  brief); number formatting (`sig`, `num_tex`, `notation_for`).
- **Inputs/outputs:** Python values -> dicts. Pure functions, seeded `random.Random`.
- **Tests:** indirectly through `test_models.py` (I ran it: 6/6 pass).
- **Python:** yes. `scratch/probe_v3_reuse.py` built a LOM lift item (scale reading in a lift accelerating downward) with
  four named-error candidates and got four distinct options with the velocity-sign error present.
- **Observed:** with `balance_rank`, the chosen set excluded the most common error ('reading = mg', prior 3) in order to
  balance the key's rank; rank balancing and prior weighting pull against each other. Worth a rule in Stage 2 (e.g. never
  drop the error named in `require_any` plus the top-prior error at the same time).

### `verify.py` [ran layers 1-2, read layer 3]
- **Layer 1, `generic_checks(stem, options, key_index)`:** G1 distinct options, G2 unique form, G3 longest key, G4
  convergence, G5 key in stem, G6 TeX outside maths. Works on any MCQ.
- **Layer 2, `record_checks(p, realized)`:** R1 every slot once, R2 the writer added no digits or LaTeX, R3 must-state
  phrases present, R4 no leak pattern from `must_not_state`, R5 balanced `$`.
- **Layer 3:** `ask_roundtrip`, `blind_solves`, `critic`, `decide` (model calls; DeepSeek and Gemini). Per the protocol,
  Gemini must not be used in this experiment, so layer 3 needs new model choices before reuse. REPORT erratum: `decide`
  treats an errored critic call as a pass (fail-open); v4 `exp2_verification/checks.py` fails closed.
- **Python:** yes. On my lift item, a clean template passed R1-R5 and G1-G6; the same template with "The scale shows the
  normal force." added failed R4 (leak), as intended (`probe_v3_reuse.py`).

### `realize.py` [ran `fill` only]
Muse writer prompt (`SYSTEM`), `writer_payload`, `fill(template, p)`, `write(p, tag)`. The writer never sees answer or
options and cannot type numbers. Domain-agnostic except that the prompt says "physics question for Indian Class 11
students preparing for NEET or JEE Main", which fits LOM.

### `export.py` [ran]
`to_q_obj(item, n)` -> production question object with explanation steps and `design.guided_steps` /
`design.distractors`. Ran on the probe item: correct key letter and fields. **No figure field**: LOM items that need a
diagram cannot be exported with one today.

### `kb.py` [ran]
Exact dimension algebra and a quantity library with commonly mistaken dimensions; `validate()` passes. LOM use is
limited to dimension-check items (force, impulse, momentum, spring constant are present).

### Item models `models/*.py` and `test_models.py` [ran]
Seven UM models (dim_power, unit_sys, err_prop, abs_unc, sigfig, dim_const, dim_equiv). None computes LOM physics; they
are the pattern a LOM item model copies: `generate(rng, variant, level) -> problem(...)`, error candidates, physical
plausibility guards (`err_prop.IMPLIED`), and offline tests that re-derive the key independently.

### `run.py`, `llm.py`, `mutate.py`, `leak_paraphrase.py`, `packet.py`, `review_sheet.py`, `analysis.py` [read]
Batch generation and evaluation harness. `llm.py` is the required single gateway for model calls (provider routing,
usage rows). `run.py` hard-codes the UM model list and uses DeepSeek/Gemini verifiers.

## 2. Template engine (`frontend/notes/qb-generic.js`, `qb-core.js`, `experiments/qb/reference.py`)

- **Computes:** instances of a JSON template (`qx-qb-template/v2`): parameters, contexts with limits, a `chain` of
  calculation steps (each a named formula from `QXMath.qty.FORMULAS` or a local `product`/`sum`/`convert`), variants,
  rule-checked choice parts, alternatives, and a figure from one of three builders (`vector_heading`, `two_vectors`,
  `river`). `qb-core.checkInstance` runs dimension, sign, limit, rounding, distractor, text, figure and freshness checks.
- **Language / IO:** JavaScript, template JSON + seed -> instance JSON. `build_pool.js` writes pools (not run: it writes
  into `frontend/`).
- **Tests [ran]:** `tests/qb_generic` 17/17, `qb_core` 23/23, `qb_stage2` 7/7, `qb_fixes` 7/7 pass. The independent
  Python reference `experiments/qb/reference.py` agrees with every pool instance and hand-worked case; its own test file
  passes 7/7.
- **Python:** only through `node`.
- **LOM fit [ran, `scratch/probe_qbgeneric.js`]:** mutating an MP template in memory, a chain step with
  `formula: incline_acc_friction` is accepted (it failed only for missing parameters), but `local: simultaneous` is
  rejected ("local must be product, sum, convert"), `figure.builder: free_body` is rejected (three builders only), and
  `kind: conceptual` is rejected (schema v2 is numerical only). So two-body systems, free-body diagrams and conceptual LOM
  items cannot be templated without engine changes. `reference.py` is MP-specific; it is a model for a LOM reference
  solver, not reusable code.

## 3. Solve tools (`frontend/notes/math-*.js`, `solve-build.js`, `data/solve/formula_banks.json`)

### `math-core.js`, `math-quantity.js` [ran]
Tool registry with worked steps (`QXMath.run`, `QXMath.solve(plan)`, `"$id"` references), exact rationals (`{n, d}`
until a non-exact root), units and conversion, `combine`, `formula`. A plan `combine -> newton2 -> newton2` gave the
contact force between two pushed blocks (9 N, hand value 9 N; `scratch/probe_contact.js`).

### `math-formulas.js` [ran]
- **Computes:** 98 formulas declared by shape (`mono`, `lin`, `recip`, `sum`, `expr`), each solvable for every symbol
  that appears once, with LaTeX, a substitution template, confusions and **generic slips** (sign of a term, sin<->cos,
  square forgotten, upside down, root forgotten).
- **LOM formulas present:** newton2, momentum, weight, impulse, impulse_momentum, net_force, friction, centripetal,
  resultant(_perp), incline_force/normal/acc/acc_friction, angle_of_repose, banking, banking_max/min, normal_pull,
  body_down/up/table/table_rough/incline_up/down(_rough), body_movable_up/down, body_free_down/up/table,
  movable_constraint, atwood_acc, atwood_tension.
- **Absent [ran search]:** spring force (no `k` symbol), momentum conservation, recoil, apparent weight, pseudo-force,
  vertical circle, conical pendulum (only via `banking`), thrust, static-friction decision, Lami, wedge, massive rope.
- **Important limit [read]:** `mono`, `expr` etc. are not exported; the only way to add a formula is to edit this
  production file. Stage 2 must either get the owner's permission to extend it or keep new physics in Python.
- **Slips vs misconceptions [ran]:** generic slips coincide with real misconceptions in some places (body_up's sign slip
  = "apparent weight sign from the velocity"; banking_max's sign slips = wrong friction direction; normal_pull's sign
  slip = the push case) but not in others (atwood_acc's slips give 10 and -10 m/s^2 for 3 kg/5 kg, not "divided by one
  mass" or "T = m2 g"). Physics-specific error operators are needed per item model, as in v3.
- **Tests [ran]:** `formula_check.js`: "98 formulas, 636 rearrangements checked, all consistent".

### `math-route.js` [ran]
`simultaneous` (two formula instances, two unknowns, checked linear, eliminated exactly) and `route` (shortest chain of
formulas to the wanted symbols, with `same` links between cases and pinned formulas like `body_down@1`).
- Two bodies over a pulley with friction: a = 2.8 m/s^2, T = 14.4 N (hand values). Atwood 5 kg/3 kg: route planned one
  simultaneous stage; executed: a = 2.5, T = 37.5 (hand values). Movable pulley 4 kg/3 kg: aM = -1.25 m/s^2,
  T = 22.5 N (hand values); the negative sign means the assumed direction was wrong, which the tool does not flag.
- **Defect found [ran]:** for a block sliding to rest on a rough floor (u 8 m/s, mu 0.2, g 10 m/s^2, find s) with no
  formula list, the route-finder chained mu -> `angle_of_repose` -> `incline_acc` -> `eq3` and solve-build returned
  **-16.32 m** (correct: 16 m). With formulas pinned it returned 16 m. The route-finder matches symbols, not physics;
  a generator must always pin formulas.
- Only two unknowns: three-body systems (a, T1, T2) have no tool.

### `math-motion.js` [ran]
`position` tool: polynomial x(t) -> v, a, turning points, distance. d/dt(2t^2 + 3t) at 2 s = 11 (right), labelled "v =
11 m/s" (wrong quantity for a p(t) item). Usable for F = dp/dt with relabelling.

### `solve-build.js` [ran]
- **Numerical:** a record (given values with source phrases, find, optional formula list or stages) -> moves (plan,
  given, units, relation, substitute, compute, check, answer), slips, and `twin(item, seed)` new-number MCQs. A
  two-body record built correctly (14.4 N); `twin` refused it ("new numbers are made for single-formula chains only");
  a rough-incline record produced a twin with four options from the formula's slips.
- **Theory:** `statements`, `assertion_reason`, `pick_one`, `eliminate` (incl. match the columns), `chain`: code derives
  the key from verdicts written into the record. A three-statement friction item built correctly. **Defect found:** an
  assertion-reason record with verdicts under different field names than the builder reads (`assertion.verdict` instead
  of `a_true`) built with `ok: true` and the key "Both A and R are false"; there is no schema check, so a malformed record
  silently produces a wrong key.
- **Tests [ran]:** `guided_solve` 16/16, `solve_twin` 4/4, `solve_twin_roles` 8/8; `solve_check.js` "all samples pass".

### `data/solve/formula_banks.json` [read]
Per-chapter formula lists with symbols. `phy11-ch5` is Laws of Motion (38 formulas, including eq1/eq3 and the
projectile/vector ones). An index, not an engine.

## 4. Figure tools (`frontend/notes/figures.js`, `figures-phys.js`; bridge `experiments/notes_gen/figtools.js`)

- **API:** `render(tool, params, {label})` -> SVG string; `compute(tool, params)` -> numbers; `validate`; `catalog`.
  96 tools in total.
- **`free_body` [ran]:** forces as `{label, mag, dir|angle, unknown}` on a box/ball/car/dot, optional surface angle,
  components, net force, mass. `compute` sums the forces (via `vector_diagram`'s sum) and gives net force, components
  along/across the surface and a = F_net/m. Incline check: net along slope 11.34 N for 4 kg, 30 degrees, mu 0.25,
  i.e. a = 2.835 m/s^2 (hand value). It does **not** solve unknown forces ("forces without mag are drawn but left out of
  the sums") and does **not** decide which forces act. A deliberately wrong diagram (N vertical, extra force along the
  motion) validates and renders, so misconception diagrams are parameter edits.
- **`vector_diagram` [ran]:** vectors and their sums: three 10 N forces at 0/120/240 degrees sum to 0; without the first,
  10 N at 180 degrees.
- **Other LOM tools with `compute()` [ran]:** `pulley_blocks` (table+hanging with static check, Atwood; all three of my
  cases right), `lift_scale` (720 N; 0 N in free fall), `banked_road` (level v_max, banked v_max and v_opt; right),
  `vertical_circle` (least v0, bottom tension, slack angle 165 degrees; right, but returns display strings keyed by
  labels), `friction_ramp` (returns N, f_s,max, f_k only, not the friction for the given F), `incline_tilt` (theta_max
  only), `recoil`, `impulse_catch`, `wall_bounce` (angle measured from the normal), `spring_block` (F = -kx; its friction
  line uses g = 9.8 with no g parameter), `train_drop` (0.4 m behind), `rope_pull`. Draw-only: `contact_forces`,
  `friction_reducers`. Also `galileo_planes`, `circular_motion`.
- **Leak found [ran]:** in question mode (`hints: false`) the SVG's `aria-label` defaults to the tool title, which for
  `lift_scale`, `incline_tilt`, `banked_road` and `impulse_catch` contains the tested formula (e.g. "apparent weight N =
  m(g + a)", "tan theta_max = mu_s"). Passing `{label: ...}` removes it. Any item that embeds a figure must set the label
  and scan all SVG text against `must_not_state`.
- **Python:** `node experiments/notes_gen/figtools.js compute -` with `{"tool", "params"}` on stdin returns
  `{"ok": true, "result": ...}` (ran from Python on `pulley_blocks`).
- **Tests:** none found for the LOM computes; `figtools.js check` validates parameters only.

## 5. Other relevant material

- `experiments/qb_rules/v4/exp2_verification/constructs.py` [read]: the UM construct cards (T and M per rule) used by the
  leak checks; the LOM construct map follows the same "tested knowledge" idea.
- `experiments/qb_rules/v4/exp1_templates/templates.py` [read]: Muse drafts K reusable wording templates per structural
  signature, checked on 5 other instances; a cheaper wording route for LOM than per-item writing.
- `experiments/qb_rules/rules/physics_rules.json` [read]: 68 rules for UM, SL, MP only (no LOM). Used for prerequisite ids.
- `experiments/notes_gen/outlines/70e43fcc-...json` [read, headings only] and `claude_notes/phy11_ch4` [read, block titles
  only]: section headings 4.1-4.11 (inertia, three laws, momentum conservation, equilibrium of a particle, common forces
  with friction, circular motion, solving problems) and planned extra rows "connected systems, pulley constraints",
  "ideal springs and pseudo forces". Used as a scope check only.
- Not opened, by the protocol: `*.bank_text.json`, database pulls, `experiments/solve_db/**`, `banks/*_textbook.py`,
  `frontend/notes/data/solve/samples.json` (may hold stored question text), previous-year papers.
