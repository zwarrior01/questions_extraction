# Codex task: pilot, 10 exemplar solutions (Class 11 Physics, Motion in a Plane, 4.1 to 4.10)

Branch: check out `claude/exemplar-pilot-base`, then create `codex/exemplar-pilot-mplane` from it and push only that branch.
It holds everything you need: the solution player, the figure and maths tools (including `trig_value`, `unit_convert`,
`math_expr`, `sci_notation`, `square_root`, `equation_steps`), the checked questions and the tool plan.

## Read first
1. `experiments/solution_player/AGENT_GUIDE.md` (sections 2 to 4) and `OWNER_SHEET_GUIDE.md` (the sheet columns), plus
   `experiments/solution_player/README.md` (what the checker enforces) and `explain_tools/*.json` (every block you can use).
2. `experiments/notes_gen/CODEX_NOTES_HANDOFF.md`: figure tool and maths tool lists and rules (read "Science arithmetic").
3. `experiments/notes_gen/codex_log/LESSONS.md`: mistakes already made once.
4. The questions: `experiments/exemplar_terra/pilot/motion_in_a_plane_pilot.csv` (10 MCQs, copied from the checked
   `final/motion_in_a_plane.json`; `answer` is blank on purpose) and the tool plan `plans/motion_in_a_plane.json`
   (a first guess by another model: use it as a starting point, not as an order; change a pick when a better tool fits and say why).

## Do
1. `PY=.venv/bin/python; T=experiments/solution_player/tools/intake.py`. Import the CSV: batch `exemplar_phy11_ch4`, prefix `MIPL`
   (ids `MIPL_Q001` ... follow the row order: 4.1 is Q001). Find the subtopic ids with `find` (read-only). Pick the nearest
   subtopic per question and say so in `notes` if it is a stretch.
2. Work out each answer yourself, from the question, using tools (below). Fill `answer` (the option number). If your result
   matches no option or two options, stop on that question and report it. Do not guess and do not copy an answer from anywhere.
3. A question with a diagram: write its `figure` cell with the figure tool that draws it (`{"fig": "...", "params": {...}}`).
   Never label a part with the answer. Do not run `figure --render` or upload anything (that writes to storage).
4. `check`, `stub`, then write each solution spec (`questions/MIPL_Qnnn.json`) and `solspec.py build` until it passes.
   Look at the page: `python3 -m http.server 8027 --directory frontend`, `/solution/?q=MIPL_Q001`, and run
   `tests/browser_check_tools.py --only MIPL_Q001` for each.
5. Do not run `load`. No database writes, no API calls, no edits to figure or maths tool code or to `final/*.json`.
   A missing tool: write the request in `experiments/notes_gen/FIGURE_REQUESTS.md` and use the nearest tool.

## Quality bar (the owner reads these on a phone, as a student meeting the topic for the first time)
- **Every calculation uses a maths tool** (a `maths` block): angles and values with `trig_value`, unit changes with
  `unit_convert`, equations with `equation_steps`/`eq`, roots and powers with `square_root`/`sci_notation`. A fraction or a
  root written inside a figure uses `math_expr` (never type `sqrt2/2`). Never type a result that did not come from a tool.
- **Every figure uses a figure tool**: `vectors`, `vector_add`, `projectile`, `circular_motion`, `dot_product`, `cross_product` ...
  Reuse before asking for a new one. When a step needs a picture, the picture changes with the step.
- **Textbook forms**: 1/√2 and 1/√3 (not rationalised), −1/2, √3/2. Plain readable wording, short sentences, one idea per step,
  say why and not only what. A wrong option gets `why_wrong` (the exact slip that leads to it).
- **Rough work stays out of the steps**: side calculations go in a separate, labelled block, never inline with the method.
- A concept question (no calculation) still gets the right picture where one helps, but no invented numbers.
- Do not paste the explanation of one question into another; each is its own solution.

## Report (then stop and wait for review)
A table: question, the answer you got, the figure tool(s), the maths tool(s), checks (build, browser), and any doubt (wrong
key, ambiguous wording, a figure the tools cannot draw). Also: how many tool requests you wrote, and anything in the
guide that did not work as written. Commit per 5 questions, push, and give the commit hash. Do not start 4.11 onwards.
