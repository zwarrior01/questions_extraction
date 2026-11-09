# Wordless numerical solutions: handoff for a new session

Read this first, then `WORDLESS.md` (full procedure, file map, rules, lessons). Built 2026-11-08/09.

## What it is
Practice solutions for numericals with **no voice and no explanatory text**. One colour per quantity links the
question, the Given chips, the figure and every line of working; values fly to where they are used and fold into
results. Concept explanation lives in the Manim videos; these pages show how to solve.

A solving model (any: Claude, Luna, Muse) writes only a small JSON **plan** (quantities with quotes from the
question, equations in solving order, which figure tool and which quantity on which part). Code does everything
else: units and conversions, rearranging (sympy), substitution, step-by-step folding, rounding, unit checks of every
equation, back-substitution, answer key, MCQ options, figure binding checks. Errors come with hints; one repair call.

## Owner decisions (keep to them)
1. No voice, no text in practice solutions.
2. No formula library: the model writes its own equations; the program handles the maths.
3. Numericals only for now (no theory, no assertion-reason).
4. Figures are **tools** (code). Models never draw; they bind quantities to a tool's slots, so every model and every
   effort gives the identical drawing.
5. A **new figure type is made once, checked and frozen** in the library (2026-11-09). Who makes it:
   **Claude Sonnet or Opus at medium effort, in a Claude session** (verified to work well without any API).
   **Fallback when Claude usage is limited:** Luna (`gpt-5.6-luna`) or Muse (`muse-spark-1.3-contributor`) write 2–3
   candidates with `figauthor/run.py`, the checks filter them, the owner or Claude picks one to freeze.
6. When no tool fits a question, the model should leave the figure out and describe the figure it needs (a
   "figure request"), so it goes to the tool-making step. **Agreed, not built yet.**

## Status
- Pilot, 25 numericals (Physics 11 fluids + Chemistry 11 Unit 2), all six setups after one repair: Sonnet 24,
  Haiku 24, Luna low 23, Luna high 24, Muse low 23, Muse high 23 of 25 (the 25th is the book misprint in exemplar
  10.22; Meta's filter blocks 10.23 for Muse).
- Review pages: pilot solutions https://claude.ai/artifact/52q5j14wEz7wtAQraFNggL (built before the 2026-11-09
  checks; rebuild with `pilot/make_review.py`), figure consistency test https://claude.ai/artifact/6cRXXJ4KdrdLUnriFous9f
- 16 figure tools (fluids, photons, waves, moving ball) + 3 test tools in `figauthor/claude/tools.js` (HotAirBalloon,
  AirColumn, EnergyLevels; not yet in `figtools.js`/`figtools.json`).

## Running it
- Python: create a venv in this folder with `sympy pint jsonschema openai python-dotenv` (the original lived at
  `~/manim-test/wordless/.venv`). Browser QA uses Playwright's Chromium (`CHROME` env var or the default cache path).
- `build.py` copies KaTeX from `~/manim-test/webplayer/vendor/package/dist` (KaTeX 0.16 npm package). If that path is
  gone, unpack KaTeX there or change `KX` in `build.py`. `experiments/wordless_webplayer/` is the earlier voiced
  lesson-player prototype (vendor folder not committed).
- Check one plan: `python -m wsp.cli check plan.json --key key.json`
- Build + QA: `python -m wsp.cli build OUT plans...` then `python -m wsp.qa OUT`
- Solve through the API (Luna/Muse, keys from the project `.env`): `python pilot/api_run.py <tag> <model> <effort>`
- Figure gallery QA after any figure change: `python -m wsp.figgallery OUT`
- Kit for solving models: `python -m wsp.promptkit` -> `prompt/SOLVER_PROMPT.md`
- New figure tool by a model: `python figauthor/run.py ask <tag> <model> <effort>` then `qa <tag>`

## Left to do (in order)
1. **Figure request**: plan field when `figure` is null (what to draw, which quantities on which parts); a collector
   that groups requests by figure type for the tool-making step.
2. **QA: labels covering drawn lines** (current QA only checks label vs label, label inside figure, every slot
   labelled). Needed before judging model-written tools automatically.
3. Freeze the three test tools (review them, add to `figtools.js` + `figtools.json`, gallery QA), then re-run
   10.21 and 10.23, which have no figure today.
4. Decide what to do with "figure: null" when a tool fits (some Luna/Muse runs skipped figures).
5. Production wiring: store compiled specs in `question_solutions`, pick the solving model per budget, run ~100
   questions to confirm the rates at scale.
6. Per chapter: list the figures its numericals need, make the tools (decision 5), pilot ~25 keyed questions, scale.
