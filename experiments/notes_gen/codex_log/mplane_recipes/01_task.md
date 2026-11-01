# Task for Codex: Motion in a Plane solutions as recipes (round 1)

Branch: work on `codex/mplane-recipes` (already created from `feature/chem-fig-phone-text`, pushed). Push your commits to the same branch.
Do NOT run `load`, do not upload PNGs, do not call any API, do not merge to main.

## What changed since the pilot
The pilot solutions were full specs with hand-written arithmetic. That is replaced. You now write a **recipe**: a short JSON with the
physics and the teaching choices. A cheap model expands it into blocks and our tools animate it (colours, transitions, diagram links).
Read these first, in order:
1. `experiments/notes_gen/SOLUTION_RECIPE_FORMAT.md` (the format, tested)
2. the four working examples in `experiments/notes_gen/recipe/recipes/`: `q4_1.json` (numerical, one diagram), `q4_5.json` (ratio with trig),
   `q4_2.json` (conceptual, claims), `derive_vt.json` (calculus). `q4_1` and `q4_5` are already done, do not redo them.
3. `experiments/notes_gen/CODEX_NOTES_HANDOFF.md`, the section on figure tools (`vector_diagram`, `projectile`, the maths tools) so you know what the
   diagram parameters mean. Reuse existing figure tools; only if none fits write a figure request (see `FIGURE_REQUESTS.md`) and hold that question.

## Your questions (6)
4.2, 4.4, 4.6, 4.7, 4.8, 4.10 = `MIPL_Q002`, `MIPL_Q004`, `MIPL_Q006`, `MIPL_Q007`, `MIPL_Q008`, `MIPL_Q010`.
Question text and options: `experiments/solution_player/questions/MIPL_Q00x.json` (and the pilot CSV in `experiments/exemplar_terra/pilot/`).
The previous pilot solutions are in `experiments/notes_gen/recipe/reference_old/MIPL_Q00x.json` for the reasoning only; **re-derive every answer
yourself**. If you disagree with the old answer, say so in the report and hold that question.
Held already, do not touch: 4.3 (diagram direction unknown) and 4.9 (option 4 is malformed). See `MOTION_PLANE_HOLDS.md`.

Output: `experiments/notes_gen/recipe/recipes/mplane/MIPL_Q00x.json`, one file per question.

## The teaching design (this is the point of the task)
A silent lesson: the student sees a diagram, colours and transitions, almost no words. Meaning lives in the figure and the colour.
- Step 1 Given, explained with the diagram (`given_lines` with `[[part|word]]` links and colours). Step 2 Find. Then the working. Then the answer is shown by the player.
- **One colour per quantity, the same in every step** (blue, amber, purple, red, green=result). Put the colour in `variables[].colour` and in your text with `\textcolor{...}`.
- About **8 words per step**. No sentences that repeat what the diagram or colour already shows.
- Numerical or calculus parts: use `formula`+`calculate`, `work` or `derive`. Never write arithmetic lines or maths blocks yourself.
- **Conceptual questions are hybrid**: the diagram AND the reasoning happen together. Use `claims`: one step per option, a tick or cross, a reason of
  at most 10 words, and `figure` params so the pinned diagram changes for each option (e.g. show the counterexample). A conceptual recipe with no diagram
  is not acceptable: choose the existing figure that shows the idea (vectors, projectile path, components, rotated axes via `vector_diagram` params).
  If nothing can show it, hold the question with a figure request.
- Class 11/12 audience: no bar models, tiles, counters.
- Do not use the letter `l` as a symbol.

## Checks you must run before every commit
`python3 experiments/notes_gen/recipe/check_recipe.py experiments/notes_gen/recipe/recipes/mplane/*.json` must print `OK` for every file you wrote.
You cannot run the expander (it needs the API key); Claude will run it and review.

## Report
`experiments/notes_gen/codex_log/mplane_recipes/02_report.md`, commit hash on line 1, then per question: the answer you derived and how, the figure chosen and why,
anything held, any disagreement with the old solution, and any place where the tools or the format limited you (so we can improve them). Add one line to `INDEX.md`.
