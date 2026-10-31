# Codex task: exemplar solutions, Class 11 Physics (pilot: Motion in a Plane, keep304)

Read first: `experiments/solution_player/AGENT_GUIDE.md` (sections 3 and 4, the solution spec and `solspec.py build`),
`experiments/solution_player/README.md` ("Add another question"), `experiments/notes_gen/CODEX_NOTES_HANDOFF.md` (the figure and
maths tool lists and their rules), `experiments/notes_gen/codex_log/LESSONS.md` (mistakes not to repeat).

Input: `experiments/exemplar_terra/final/<chapter>.json` on this branch (questions copied from the NCERT exemplar PDF, kept next to
the PDF in `experiments/exemplar_terra/phys11/keepNNN/`). The questions have no answer key: you work the answers out.

## Hard rules
1. Branch `codex/exemplar-phys11-<chapter>` from this branch. No database writes (read-only), no API calls, no changes to figure or
   maths tool code, no edits to `final/*.json` (a question that is wrong goes in your report).
2. Every calculation uses a maths tool (`maths` block: `eq`, `longdiv`, and the science tools `sci_notation`, `decimal_column`,
   `square_root`, `multiply_model`...). Never type a result you did not get from a tool. Powers of ten and decimals use `sci_notation`
   and `decimal_column`.
3. Every figure the question has or the solution needs uses a figure tool (list in the handoff; reuse `vectors`, `incline`, `graph`,
   `lab_setup`... before asking for a new one). If a tool is missing, write the request in `FIGURE_REQUESTS.md` and use the nearest tool.
   A question with `has_figure` and a picture you cannot reproduce with a tool: say so in the plan, do not skip it.
4. The answer: for an MCQ, work it out, and give a `why_wrong` for every other option. Do not copy an answer from anywhere. If your
   result matches none of the options, or two, stop on that question and report it.

## Pass 1: the plan (no values, no solutions)
Write `experiments/exemplar_terra/plans/<chapter>.json`: one record per question:
`{"number": "4.7", "kind": "numerical|concept|graph|match|statements|assertion_reason|proof", "layout": "<the solution layout you will use>",
 "figure_tools": ["vectors"], "maths_tools": ["eq", "sci_notation"], "why": "one line", "needs_new_tool": null}`.
Pick the tools from the catalogue; do not enter any values. Read each tool's definition once. Add `plans/<chapter>.md`: tools used
(count), any `needs_new_tool`, questions you think are wrong or unreadable. Commit, push, and **stop**: Claude reviews the plan.

## Pass 2: the solutions (after the plan is approved)
For each question: `questions/<id>.json` by the guide (ids `PHY` + chapter letters + `_Q001`... as Claude gives them), the question
block comes from `final/<chapter>.json` (never retyped by hand), then the solution with the tools you planned. Build each with
`solspec.py build` until it passes; `check_chapter`-style: report how many solutions build, how many use a maths tool, how many a figure.
Commit per 10 questions. Final report: per question the answer you got, tools used, anything uncertain. Push and stop.
