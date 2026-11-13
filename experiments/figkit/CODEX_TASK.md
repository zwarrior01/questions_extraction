# Task for Codex: make figure tools with figkit

You are making figure tools for the QXFigures library of this repository. Students see these figures in their
practice questions on a phone, so each one must be as clear, correct and well drawn as the library's best
tools. A reviewer (Claude) checks your work afterwards and finishes what is not right; aim to leave nothing
for the reviewer.

## Setup
- Work on a new branch from `claude/question-factory` (pull it first): `codex/figkit-<date>-2`.
- Read, in this order and completely: `experiments/figkit/FIGKIT.md`, `experiments/figkit/REVIEW.md`.
- From `experiments/figkit/`: `./run.sh check kit_demo` and `./run.sh check hanging_wires`, then open both
  `out/<tool>/sheet.png` files and look at them: that is the standard.

## The tools for this session
Session 1 (2026-11-13: pulley_wire, rods_between_plates, torsion_shaft) is reviewed and promoted; read the
"Reviewer" section at the end of `reviews/<tool>.md` for each, and the new rows of the mistakes table in
FIGKIT.md: the reviewer had to fix those things, do not make them again.

Make these, one at a time, in this order (each has a brief in `experiments/figkit/briefs/`):

1. `string_drop`
2. `wire_load_tests`
3. `rotating_rod`
4. `oblique_section`
5. `rod_end_load`
6. `columns_compare`
7. `mountain_pair`

For each tool:
1. Read its brief and look at the sheets of its `similar_tools`.
2. `./run.sh new <tool>` and draw it in `frontend/notes/figures-lab.js` (only inside its own block).
3. Loop: `./run.sh check <tool> --brief briefs/<tool>.json`, read `out/<tool>/report.md`, **open
   `out/<tool>/sheet.png` and look at every example**, answer REVIEW.md in `experiments/figkit/reviews/<tool>.md`,
   fix, check again. Stop when there are 0 errors, every warning is fixed or explained in the review, and every
   answer is "yes" after your last change.
4. Commit: `figkit: <tool>` (figures-lab.js and reviews/<tool>.md only).

## Rules
- Change only `frontend/notes/figures-lab.js` (your tools' blocks) and `experiments/figkit/reviews/`. If the kit
  or figkit gets in your way, do not change them: write it in the review under "kit requests" or "figkit issues".
- Never run `promote`. Never edit the book packs (`figures-phys.js`, `figures.js` ...).
- Do not weaken a check to make it pass; draw better instead.
- When all tools are done: write `experiments/figkit/reviews/SESSION.md` (what you made, what you are unsure of,
  how many check rounds each took), push the branch, and stop.
