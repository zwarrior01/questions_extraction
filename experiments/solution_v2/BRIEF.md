# Brief: redesign our solution page (Astra, hard setting)

The owner is **not satisfied with how our solution page presents a solution**. This is an open redesign: you may change the architecture of the
page, the player, the solution spec format and the way a solution is authored. The current version stays untouched as the fallback; if the owner likes
yours, it replaces ours.

## What the owner said (their words, lightly cleaned)
- "I see we are giving a lot of wording and not presenting it properly. **Everything is written in one constant paragraph style.**"
- "Say, for example: given A = 1, B = 2, C = 3. Then **why can't we write each of them on a new line?** Why should we write it as a paragraph?"
- "I am totally not satisfied with the presentation we are working on."
- "Wording is useful, but **visual representation is our ultimate goal**, because anyone can easily follow it."
- "It should be like someone is teaching **without any audio**. Use colours, animations, transitions, not words."
- "Step 1 is definitely the **Given**, explained with the diagram, shown diagrammatically. Step 2 is the **Find**. Then the formula, the calculation, the answer.
  Connect the diagram or figure with the explanation, so everything is connected."
- "For Class 11 and 12 calculations use **transitions**, not the lower-class animations (bar models, tiles, counters, add/subtract pictures)."
- "For conceptual questions it should be a **hybrid**: the diagram and the explanation both happen. Visual narration without audio."
- "Show the formula first, then substitute the values. Use colour codes and transition effects to minimise word explanations."
- The owner liked the two pages in `examples/` (made by ChatGPT): tap a word and the diagram part lights, tap a part and it jumps to the step, a live scrubber, a legend of
  quantities, scene per screen. They want something at that level of clarity, with our tools doing the calculation transitions.
- The owner viewed another free design (branch `codex/mline-free-design`, folder `experiments/free_design/mline/`): good polish and learning loop (predict,
  check every option, takeaway, transfer), but too much text, the diagram is not tied to the steps, calculations have no transitions. Not what they want either.

## What you must deliver
Redesign the solution experience for **three families of question** and show it working on the samples:
1. **Numericals** (substitute values into a formula, ratios, trig readings, unit conversion), e.g. `samples/specs/MIPL_Q001R`, `MIPL_Q005R`, `MIPL_Q024R`, `MIPL_Q033R`.
2. **Theory / conceptual** (single-correct and multi-correct MCQ, assertion-reason, true/false claims, short reasoning), e.g. `MIPL_Q011R`, `MIPL_Q017R`, `MIPL_Q002R`.
3. **Everything else**: derivations (`MIPL_Q031R`, `MIPL_Q035R`), match-the-column (`MIPL_Q027R`), long written answers, multi-part questions. Decide how each should look.

`samples/specs/` are solutions in our current spec format (qx-solution 3.2), made by a cheap model from short author recipes. `samples/questions/` has two whole chapters of
exemplar questions (types, options, figure notes) to check that your design generalises, not only the ten samples.
Rebuild at least these ten samples in your design (keep the physics right) and make clear how the other questions of the two chapters would flow.

## Constraints and freedom
- **Use our tools.** Figures and maths tools are in `frontend/notes/` (`figures-*.js`, `math-core.js`, `frontend/shared/`). `experiments/free_design/mline/FIGURE_PARTS.md` (also at
  `experiments/notes_gen/recipe/FIGURE_PARTS.md`) lists all 112 with parts and parameters; `TOOLS.md` in `experiments/free_design/mline/` says how to load them in a page and how the
  `at` parameter animates them. For calculations use `formula_sub`, `calc_lines`, `frac_div`, `trig_value`, `unit_convert`, `derive_steps`.
- **If a tool you need is missing or falls short, build it** and add it to the repository (`experiments/solution_v2/tools/`, registered like the others, see the end of
  `frontend/notes/figures-sci.js`). Say why. We will review it and decide whether to add it to the library.
- You may restructure the player, the spec format, the recipe format (`experiments/notes_gen/SOLUTION_RECIPE_FORMAT.md`) and the expander if your design needs it. Say what changed and why, and
  how the old specs map to the new ones (a converter is welcome).
- One colour per quantity, the same in text, figure and calculation, is the owner's rule. Keep it or replace it with something clearly better, and say which.
- Phone first (one hand, weak connection), works offline in a plain browser: no external libraries, fonts, CDNs or network calls.
- Wording: use it where it truly helps, short lines, one idea per line. Lists of givens are **one per line**, not a sentence.
- Your design decides everything else: layout, scroll or tap, how the figure and the steps relate, what is pinned, animations, transitions.

## Hard limits
- No API calls. No `load`. No PNG uploads. No database. Do not merge to `main`.
- Branch `astra/solution-v2` only. Put your work under `frontend/solution_v2/` (page, player, css, js) and `experiments/solution_v2/` (tools, converter, notes). **Do not modify existing files
  under `frontend/solution/`, `frontend/notes/` or `experiments/notes_gen/`**: they are the fallback. Copy and change.
- Open `frontend/solution_v2/index.html` (or similar) from the repository root with relative paths.

## Deliver
1. The redesigned page and any new tools, working on all ten samples.
2. `experiments/solution_v2/DESIGN.md`: the problem as you see it, your design, why, how it differs from the current page and from the three examples, what you rejected, per question family.
3. `experiments/solution_v2/MIGRATION.md`: what must change in the spec/recipe format and the expander (if anything), and how old specs convert.
4. `experiments/solution_v2/TOOLS_ADDED.md`: each new tool, why, its parameters, how to try it.
5. A last paragraph stating exactly what you could and could not run and test (browser, node, python). Do not claim what you did not run.
