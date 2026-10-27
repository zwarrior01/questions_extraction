# Task: build an in-app "Check solution" player as a page in this project (blueprint with ONE question)

Read `/home/san/projects/questions_extraction/notes.md` first. It has the goal, the owner's feedback, and the architecture decisions. Follow it, and update it as you go.

## What we want
When a student gets a question wrong, "Check solution" opens a page (served by this project, shown in the Flutter app the same way the notes page is)
that explains the solution step by step, smoothly animated, as the student scrolls: a figure that changes with each step, the working written out,
and optional narration audio per step. It should feel like our Manim videos (3Blue1Brown style) but with no render time.

## Scope of this pass: a blueprint, not the whole system
Build the player and ONE complete solution so the owner can judge it and later questions are "add data only".
Blueprint question: **SECA_Q003** (Model 1, from `~/manim-test/pipeline2/q1b_a.py`). If you find it a poor showcase, pick another from
`q1b_a/b/c.py` and say why.

## Reuse (do not redo)
- Solution content: the question dict in `~/manim-test/pipeline2/q1b_*.py` (steps, say, tex, stage, predict, check, trap, concept) and the flow in `solve2.py`. Convert to a versioned JSON spec.
- Figures: `~/manim-test/pipeline2/figs*.py` define what each figure is. Describe the figure once as parameters plus named states, computed from the verified numbers; draw it in the page (SVG/canvas). No hand-typed numbers.
- Audio: cleaned narration clips in `~/manim-test/pipeline2/audio/clips/<cid>.wav`, where `cid` = `md5(text)[:12]` (see `kit.py`). Copy only the clips this question needs into this project, convert to AAC/Opus, reference them from the spec. Do NOT call any TTS API or spend money; do not regenerate clips.
- Notes page: find how notes are served and embedded in the Flutter app (auth, routes) and reuse that pattern and any shared primitives.

## Requirements
- Step-based, scroll-triggered animation (not frame-scrubbing). Formulas written in progressively; figure moves to the right state with each step.
- Start with a "try it yourself" gate (a few seconds, skippable), before any working. Never show the answer before solving.
- Colours: green = given, yellow = unknown/answer.
- Audio is optional: all text always on screen, "play narration" per step with replay, plays only after a tap. Handle steps with no audio yet.
- Include the extras that exist for the question: the prediction beat, the sanity-check line, the "common mistake" callout, and the pointer to the model concept.
- Correctness: a checker that validates the spec (schema, numbers recomputed with sympy or equivalent, figure labels). Diagrams and graphs must have NO mistakes; an earlier stress-strain curve had wrong elastic/plastic/breaking points, so graphs need a labelled-point spec plus a check.
- Mobile first: works at phone width, light, no heavy dependencies.

## Constraints
- No git commits or pushes. No DB writes (read-only is fine). No new external API spend.
- Keep new work in a new folder in this project (suggested `experiments/solution_player/`) unless the notes-page pattern says otherwise.

## Deliver
1. The player page plus the SECA_Q003 spec, runnable locally, with a short command to open it.
2. The spec schema (versioned) and the checker.
3. A short README: how to add another question by editing data only, so a cheaper model can do the rest.
4. Updates to `notes.md` (decisions made, open questions, what you would do next).
Then tell the owner what to look at and what you were unsure about.
