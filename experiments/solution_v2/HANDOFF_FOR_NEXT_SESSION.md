# Handoff: solution page redesign (written 2026-11-01 for a fresh session, e.g. Opus)

The owner wants worked solutions for NCERT exemplar questions that read as a **silent visual lesson**: Given (one quantity per line, explained with the diagram),
Find, Formula (with the unknown on the left), values dropping in, calculation transitions, Answer. One colour per quantity. The diagram stays pinned.
Wording only where it truly helps. They have rejected paragraph-style output several times. They review on a phone through published Artifacts.

## Where things are (all pushed)
| What | Branch / path |
|---|---|
| Maths and figure tools (formula_sub, calc_lines, frac_div, trig_value, unit_convert, derive_steps, **frac_pq**, R.parse) | `feature/chem-fig-phone-text`, `frontend/notes/figures-sci.js` (frac_pq and R.parse are on `claude/v2-scroll-pin`, not yet merged here); checks: `node experiments/notes_gen/check_maths.js` (23,949 pass) |
| Original solution player (pinned figure, scroll-driven, legend chips, tap-to-jump) | `feature/chem-fig-phone-text`, `frontend/solution/` |
| Recipe pipeline: author writes a short recipe, Terra (gpt-5.6-terra) expands it, node validates, Terra compares answers | `experiments/notes_gen/recipe/` (`expand.py`, `check_recipe.py`, `run_all.py`), format in `experiments/notes_gen/SOLUTION_RECIPE_FORMAT.md` |
| Codex round 1: 28 recipes for Motion in a Plane (check_recipe 28/28, expander 27/28, 4.25 fails) | branch `codex/mplane-recipes`, review `experiments/notes_gen/codex_log/mplane_recipes/03_review.md` |
| Codex free design, Motion in a Straight Line (polished, learning loop, but text-heavy, figure not tied to steps) | branch `codex/mline-free-design` |
| Astra redesign "solution v2" (scene per idea, one row per given, claim cards; ten hand-built samples) | branch `astra/solution-v2`, `frontend/solution_v2/`, `experiments/solution_v2/` |
| **My edits on Astra's v2**: pinned figure + scroll-driven scenes, Back/Next removed, formula-first fixes, `formula_chain` plan scenes (4.1, 4.5, 4.31, 4.35), `frac_pq` | branch `claude/v2-scroll-pin` (last commit 016c978) |
| Published review pages | v2: https://claude.ai/artifact/Fn9eKWM6smtmtX7s7PFxUq ; recipe pages for the whole chapter: https://claude.ai/artifact/2wveeZzAiMnqQyDwabfEzN |

## What the owner liked / disliked
- Liked: two ChatGPT pages in `experiments/solution_v2/examples/` (tap a word lights the diagram part, tap a part jumps to the step, quantity legend, live scrubber).
- Liked in review: formula shown first, then values; a plan scene showing how formulas connect (`formula_chain`); the round dot in A·B.
- Disliked: paragraphs; the diagram scrolling out of view; Back/Next buttons and a transition slider in the page; a formula section that does not show how formulas connect.
- The last message from the owner: "this is not working, I'll design it with Opus."

## Known problems
- Scenes in v2 are hand-authored (`experiments/solution_v2/tools/build.py`), not generated from recipes; the migration to recipes is not done.
- Nothing has been tested on a real phone. All checks were scripted screenshots at 390 px.
- A wrong formula chosen by the author passes every automatic check; a human or stronger model must spot-check.
- Diagram labels in `vector_diagram`/`projectile` are small and in an old handwriting font; figure colours do not always match the variable colours.
- 4.25 fails to expand (big-number arithmetic); 4.3 and 4.9 and 4.12, 4.20, 4.22, 4.26, 4.29 are held (see `codex_log` and `MOTION_PLANE_HOLDS.md`).
- Do not take any other agent's limitation as fact without checking it (owner's standing rule). Codex must not run `load` or upload PNGs.

## Suggested start
Open the v2 artifact on a phone, list what is wrong in the owner's words, and decide whether to keep Astra's scene model or start again from `frontend/solution/`.
