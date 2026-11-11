# Wordless numerical solutions: the system (wsp-1)

Built 2026-11-08 (night) from the owner's decisions:
1. Practice solutions have **no voice and no explanatory text**. One colour per quantity links the question, the
   Given chips, the diagram and every line of the working; values fly to where they are used; pieces fold into
   their results. The concept videos (Manim pipeline v3) explain; these pages show how to solve.
2. **No formula library.** The solving model writes its own equations. Code does everything exact: units,
   conversions, rearranging, substituting, calculating, rounding, checking.
3. Scope: **numerical questions** (single/multi-part, chained, unit conversions, numerical-option MCQs).

## How it fits together

```
question ──► solving model (any API model, prompt kit) ──► PLAN (JSON, wsp-1)
                                                            │
                         ┌──────────── errors (repair loop) ◄┤ wsp.solve: schema, quotes, units, conversions,
                         ▼                                   │ order, unit check of every equation, sympy solve,
                    model fixes the plan                     │ exact substitution + folding, back-substitution,
                                                             │ answer key, MCQ option match, figure bindings
                                                             ▼
                                                      wsp.compile ──► spec (player language)
                                                             ▼
                                         wordless player (engine.js + figtools.js) ──► wsp.qa (headless)
```

| file | what |
|---|---|
| `wsp/schema.json` | the plan format (JSON Schema, version wsp-1) |
| `wsp/units.py` | textbook units → pint; SI working units; LaTeX for units |
| `wsp/numfmt.py` | values read EXACTLY (0.05 is 1/20); textbook display (sig figs, ×10ⁿ) |
| `wsp/expr.py` | equation parsing (safe ast), display tree in the author's order, sympy conversion, unit check of every term, substitution, folding rounds, LaTeX with the player's marks |
| `wsp/solve.py` | the checker/solver: precise errors `{code, where, message, hint}` |
| `wsp/compile.py` | solved plan → player spec (read, given, convert, formula, rearrange, substitute, compute, answer, check, MCQ choice) |
| `wsp/laws.py`, `laws/<subject>.json` | the plan map: names each equation from the law catalogue (numeric match, any arrangement or ids), builds the need tree (which step fills which unknown); `python -m wsp.laws report plans...` is the mining report (names found, unnamed equations, tree shapes) |
| `wsp/colors.py` | one colour per quantity, the same symbol keeps its colour across a chapter (`chapters/<chapter>.colors.json`) |
| `figtools.json` | figure tool manifest: tools, slots (example unit, label, shown always / when used), alternatives |
| `figtools.js` | the 16 figure tools (browser), automatic label placement in the base class |
| `engine.js`, `index.html` | the wordless player |
| `wsp/qa.py` | headless QA: full playthrough + final screen on laptop and true phone width |
| `wsp/figgallery.py` | every tool with every slot bound and shown, QA-checked (run after any figure change) |
| `wsp/promptkit.py` | builds `prompt/SOLVER_PROMPT.md` (rules + tool catalogue + checked worked examples) and the repair message |
| `wsp/cli.py` | `check plan.json [--key k.json]`, `build out_dir plans...` |
| `pilot/` | 25 real questions with keys, model runs, results |

Python: `~/manim-test/wordless/.venv` (sympy, pint, jsonschema). Browser QA: headless Chromium (playwright cache).

## Solving questions through an API (the production loop)

1. Send `prompt/SOLVER_PROMPT.md` + the question (id, subject, text, options) → the model returns one JSON plan.
2. `wsp.solve.solve_plan(plan, key=answers_if_known, manifest)`.
   - errors → send `wsp.promptkit.repair_message(report)` + the previous plan back to the model (stateless call),
     at most 2 rounds;
   - still failing → human review queue (the report says exactly what is wrong).
3. `wsp.compile.compile_spec(model, manifest, colors_dir)` → spec; store it (e.g. `question_solutions`).
4. `python -m wsp.qa <build_dir>` on the built page before publishing.

A plan is small (typically 1–3 KB). The model never does arithmetic or algebra, so a mid-size model is enough;
see the pilot results below.

## Pilot (2026-11-08 night): 25 real numericals, two models

Questions (`pilot/questions.json`, keys from the earlier verified video work): Physics 11 fluids, NCERT in-text
Examples 9.1–9.10 and exemplar 10.4 (MCQ), 10.13, 10.16, 10.18, 10.20–10.23; Chemistry 11 Unit 2 Examples 2.3,
2.5–2.8, 2.12, 2.16. Each model read only `prompt/SOLVER_PROMPT.md` + the question (fresh call per question), wrote one
plan; the checker scored it against the key; failures got one stateless repair call (kit + old plan + report).

| model | first pass | after 1 repair round | needs a human |
|---|---|---|---|
| Sonnet | 25 / 25 | 25 / 25 | 0 |
| Haiku | 24 / 25 | 25 / 25 | 0 |

- Haiku's one miss (Ch 2.8): it set `work_unit: "nm"` on λ₀ so that the answer would come out in nm; the numbers then
  mixed nm with c in m/s. The checker now rejects that before any key is needed (UNITS_SCALE, below) and the kit says
  answers are always shown in their own unit; the repair call fixed it at once.
- Both models picked the right figure tool and bound slots correctly every time (Pipe: the model's `d2` was the wide
  pipe, bound to the wide slot `d1`: ids are the model's own). Three questions have no fitting tool (exp atmosphere,
  the 5-part surface-energy estimate, the hot-air balloon) and correctly used `"figure": null`.
- The two models' answers agree to the shown figures on every question.
- Records: `pilot/runs_r0/` (first answers), `pilot/runs/` (final), `pilot/results/<model>_r<n>.json`,
  `pilot/repair/`, `pilot/SOLVER_PROMPT_r0.md` (the kit used for the first pass; one line changed since, on work_unit).
- Players with all 50 plans built and QA-clean on laptop and phone. Review page:
  https://claude.ai/artifact/52q5j14wEz7wtAQraFNggL (Sonnet; Haiku on haiku.html), rebuilt with
  `pilot/make_review.py <out_dir>`.

Checker fixes the pilot forced (all regression-checked on the examples and the 50 plans):
1. `°C` was taken for an angle (pint's name `degree_Celsius` contains "degree"): angles are now dimensionless degree
   units only.
2. `sympy.nsimplify` returns **0** for numbers below ~1e-15 (Planck's constant!): never use it on values; `exact()`
   turns floats into rationals at any scale.
3. **UNITS_SCALE**: same dimensions is not enough. Both sides of every equation and every added term must also agree
   in size in the working units (nm next to m/s fails). Covers `work_unit` misuse and inconsistent `as_given` units.
4. Significant figures follow intermediates back to their givens, and stay between 3 and 4 (book data like "10 m s⁻²"
   or "1000 m" count as 1 figure, yet NCERT answers keep 3).
5. Calories are their own kind of quantity: the book's mechanical equivalent J = 4.2 J cal⁻¹ is data (pint's built-in
   4.184 made it a pure "1.0").
6. A declared unit that is already coherent SI stays as written (Pa s, J kg⁻¹, Hz, N m⁻¹), so no "= 0.066 N m⁻¹ =
   0.066 N m⁻¹" lines; conversion lines appear only when the factor is not 1.
7. An answer forced to 1–2 figures is substituted further on with 4, so every shown line can be redone by hand.
8. A checker crash becomes an INTERNAL error in the report (a batch never stops).
9. Player: the page keeps room under the fixed dock (it grows when step icons wrap); QA reports content hidden
   behind the dock.
10. Rearranging: sympy orders symbols alphabetically, so E = F(d′ − d) came back as F = −E/(d − d′) and folded into
    "− −2.047×10⁻¹¹". A leading minus is now absorbed by turning a difference round (F = E/(d′ − d)), and a
    negative number after a minus sign is bracketed.
11. Player: a line still too wide at 60 % (phones) breaks at its middle = or ≈ onto two rows.

## Figure consistency across models (2026-11-09)

Owner's question: other models and efforts must give the same figures. Tested with the API models of the
questions_extraction project (Luna `gpt-5.6-luna`, Muse `muse-spark-1.3-contributor`, each low and high effort),
next to Sonnet and Haiku. Report: https://claude.ai/artifact/6cRXXJ4KdrdLUnriFous9f

- Reusing tools (`pilot/api_run.py <tag> <model> <effort>`, the production loop through the API): every setup picks
  the same tool whenever one fits, and the tool's code draws it, so the drawing is identical. 13 of 25 questions gave
  the identical figure on all six setups (15 among plans that passed); the rest differ only in WHICH parts carry
  labels, which follows the model's solution route (an area worked out as a step gets a label, πr² inside a formula
  does not). Pass rates after one repair: Sonnet 24, Haiku 24, Luna low 23 (14 first try), Luna high 24 (21),
  Muse low 23 (22), Muse high 23 (23) of 25; the 25th is the book's misprint (10.22); Meta's filter blocks 10.23.
- Writing a NEW tool (`figauthor/run.py`: same brief + `AUTHORING_KIT.md` built from figtools.js, same QA and
  screenshots): all 12 model-written tools worked and passed QA, but every author composed a different figure (extra
  thermometers, other colours, hydrogen levels not to scale, labels over lines). The same figure comes only from
  making a tool ONCE, checking it and freezing it in the library.
- Checks added by this test: FIGURE_ORDER (manifest `order`: wide > narrow, big > small), UNBOUND_SLOT (a free slot
  that one of the plan's unshown quantities fits; `"skip": [...]` declines it), QUOTE_UNIT (the value's unit against
  the unit printed in the question: "40g" declared kg, "1,368 kHz" declared Hz, the 10.22 misprint), TEMP_TWICE
  (+273 on a °C value), constant powers like (1/3), values "10^3"/"10³", "%" units. Kit: never convert units by hand.

## Adding a chapter

1. List the figures the chapter's numericals need. Reuse a tool when its slots fit (a hydraulic press uses
   HydraulicLift; a lake uses DepthPressure).
2. New tool: add it to `figtools.json` (summary, slots with an example unit and label, `show`: always/on_use,
   `alt_of` for alternatives) and a class in `figtools.js` (draw every part from state; label each slot with
   `this.lab(s, slot, x, y, ax, ay)`; colour a part with `this.cls(slot)`). Labels are placed automatically
   (no overlap, inside the figure).
3. `python -m wsp.figgallery <dir>`: every tool, all slots, longest values, laptop + phone: must be all OK.
4. `python -m wsp.promptkit`: the kit picks the new tool up. Add one worked example for a new kind of problem
   (not a question you will test on).
5. Pilot ~25 questions with known answers (as in `pilot/`), then scale.

## Rules that keep it correct

- Values are exact rationals until a function or π forces a float; folding shows 4 significant figures, answers
  the fewest significant figures among the givens used, directly or through intermediates (kept 3–4), unless the
  plan sets `sig_figs`.
- Every equation's two sides must have the same dimensions AND the same size in the working units; every added term
  too; functions take pure numbers.
- A step may contain only one unknown (its find); order errors say which step to move.
- After solving, every equation is checked again with the final values (back-substitution).
- With an answer key, every expected answer must match some find of the same kind (the model names its own ids);
  MCQ keys check the chosen option.

## Lessons (do not repeat)

- KaTeX's hidden MathML copy is absolutely positioned: every scrolling strip needs `position: relative`, or the page
  scrolls sideways on phones.
- KaTeX fonts load lazily: labels must be re-placed on every `document.fonts` `loadingdone`, and QA must measure
  after that (2.5 s), or it reports overlaps a real browser never shows.
- Headless Chrome under virtual time does not advance animation frames or the Web Animations clock: QA swaps in
  timers; animated figures redraw 4×/s in QA and the run budget is sized to the number of steps.
- Fixed label positions cannot fit every combination of text lengths: label placement is automatic (rings of
  candidate spots, shrink all labels 10 % when crowded).
- Quote errors must not stop the other checks: one repair round should see every problem.
- Reserve only real clashes as ids (functions, `pi`, Python keywords): our parser maps names to our own symbols,
  so `N`, `E`, `S` are fine.
- Passing the key is not the end of review: look at the built pages. The pilot's visible problems (J = 1.0, a
  redundant unit line, a coarse value feeding later lines, content under the dock) all passed every check.
- Never call `sympy.nsimplify` on a value (tiny numbers become 0). Never test a unit by its name text (`degree` is
  inside `degree_Celsius`).

## The plan map: why each formula, why in this order (2026-11-11)

Owner's point: the working used formulas without saying why. Every plan already holds the answer: each step's
equation, which of its quantities are unknown, and which step finds each one. So code (no model call) builds:
- the **need tree**: the asked formula with its unknowns as dashed holes; under each hole the formula that fills it,
  down to formulas that use only given data (`laws.need_tree`). Numbers on the cards are the solving order.
- **law names**: `laws/<subject>.json` lists laws with their forms and the kind of each quantity. A step matches a form
  when its quantities pair one to one with the form's (same dimensions) and the two equations are the same relation
  (tested numerically with the step's own solution). The model may add `"law"` to a step; it is used only when the
  catalogue has no match, and is flagged LAW_NEW for a human to freeze. Pure sums/differences stay unnamed.
- In the player: a "plan" step after Given builds the map backwards (asked formula first, holes pulse, the cards
  that fill them drop in), then numbers pop in solving order. Each formula step opens with a purpose row
  (number, law, → its result, → the step(s) it feeds, ◎ when it is asked). Holes become solid when found.
  One-formula questions get no map, only the law name on their purpose row.

Pilot: 66 of 71 equations named, the 5 unnamed are bookkeeping. Shapes in the 25: one formula 9, fan-in 9, several
asked 8, same law twice 6, shared result 4, chains of 3-5 levels 3. To extend a subject: run the report on its plans,
add the unnamed laws (name, kind, vars with units, forms), rerun.
