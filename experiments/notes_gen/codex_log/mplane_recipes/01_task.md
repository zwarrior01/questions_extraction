# Task for Codex: Motion in a Plane solutions as recipes (round 1)

Branch: work on `codex/mplane-recipes` (already created from `feature/chem-fig-phone-text`, pushed). Pull it first: it gets updates. Push your commits to the same branch.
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

## Your questions: the WHOLE chapter exemplar (37 questions, 4.1 to 4.37)
This round tests the limits and the efficiency of the format, so do the whole chapter, in book order, committing after every 5 questions.
- Source of all 37 questions (text, options, type, section, figure note): `experiments/notes_gen/recipe/chapter/motion_in_a_plane_questions.json`.
  The 8 pilot questions also have `experiments/solution_player/questions/MIPL_Q00x.json` (with an answer) and an old solution in `recipe/reference_old/` (reasoning only).
- Already done, do not redo: 4.1 and 4.5 (`recipes/q4_1.json`, `recipes/q4_5.json`).
- Held already, do not touch: 4.3 (diagram direction unknown) and 4.9 (option 4 malformed), see `MOTION_PLANE_HOLDS.md`.
- Everything else (33 questions): write `experiments/notes_gen/recipe/recipes/mplane/MIPL_Q0nn.json`, with `nn` = the question number zero-padded
  (4.12 -> `MIPL_Q012`, 4.2 -> `MIPL_Q002`). The `qid` inside must match.
- **Derive every answer yourself.** Only the pilot questions have an old answer; the other 25 have none, so state how you got each answer in the report.
  If a question is ambiguous, malformed, or its figure cannot be built with the existing tools, hold it with a one-line reason (and a figure request) and carry on. Do not guess.
- Question kinds in this chapter beyond the pilot: `mcq_multi` (several options true: use `claims` with more than one `true`), short and long written answers (VSA, SA, LA),
  match-the-column, and numericals. There is no special recipe kind for written answers or matching yet. Use the closest kind (`claims` for statements or pairs, `work`/`derive`
  for calculations, `text` for a short reasoned answer) and **write down every place the format could not express what you needed** in the report. That list is the main product of this round.

## Connect everything to the diagram (hard rule)
Every solution is pinned to ONE diagram (`figure`) and everything you show points at it, exactly as the notes link words to figure parts:
- Choose the figure tool from `experiments/notes_gen/recipe/FIGURE_PARTS.md` (every tool, its parts, its parameters; regenerate with `node experiments/notes_gen/recipe/list_figures.js`).
  Motion in a plane has `vector_diagram`, `vector_add`, `vectors`, `projectile`, `circular_motion`, `motion_plot`, `graph`, `line_motion`, `position_vectors_3d`.
- Every `given` variable and every claim has `part` = the figure part it is about (`vector-1`, `path`, `launch`, `points` …). Every Given/Find line has at least one
  `[[part|word]]` link. Every claim that is about a thing in the picture links it and changes the figure for that option (`figure` params: show the counterexample, the vector, the angle).
- The same quantity has the same colour in the figure (vector `color`), in `variables[].colour` and in the text. A blue vector is blue everywhere.
- A conceptual recipe with a diagram that does not help the student see the reason is not acceptable. If the existing tools cannot show the idea, hold the question with a figure request.
- `check_recipe.py` rejects an unknown part and a recipe with nothing linked; fix those, do not work around them.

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
