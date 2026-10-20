# Manim explainer videos (experiment)

3Blue1Brown-style, no-audio explainer videos for physics/maths questions, rendered with Manim CE on the CPU VPS.
Kept separate from the app until proven. The working copy lives in `~/manim-test` (venv in `~/manim-test/.venv`);
this folder is a snapshot of its source, without renders.

## Setup
System packages: ffmpeg, cairo, pango, TeX Live (full). Then:

    python3 -m venv .venv && .venv/bin/pip install -r requirements.txt

`terra_draft.py` needs `OPENAI_API_KEY` (loaded from the repo-root `.env`).

## Layout
- `common.py`: palette, captions, `BeatScene` (safe-area check), `CalcPanel` (current step + 2 earlier steps, notes, full-working summary)
- `video_a/`, `video_b/`: the two hand-built videos (quadratic formula, projectile on an incline)
- `pipeline/`: the reusable spec pipeline
  - `SPEC_GUIDE.md`: the rules the spec writer (Terra) follows
  - `check_spec.py`: sympy checker (every equation true, answers match the key, no spoilers, givens in the picture)
  - `preflight.py`: compiles all LaTeX before rendering
  - `terra_draft.py`: drafts a spec with gpt-5.6-terra and repairs it until the checker passes
  - `render_spec.py` + `templates.py`: one Manim scene per beat (`vt_graph`, `motion_1d` templates)
  - `run_spec.sh <spec> qa|final`: low-quality QA render with contact sheets, or the 1080p30 final
  - `specs/`: current specs (`v1`–`v3` are older versions, `tests/` holds Terra test drafts); `jobs/`: Terra inputs

## Problem-video rules (from the owner)
- Never reveal answers before they are solved. The opening still animates the full motion, but every answer value is shown as "?".
  The end replays the motion as a revision, and each "?" flips to its value at the moment the motion reaches it.
- Every given value is labelled in the picture, so the video makes sense without audio.
- Colour code: green = given, yellow = unknown / answer.
- Calculations: keep 2 earlier steps visible, show the arithmetic, and end with the full working.

## Open items
- Pacing: problem videos run about 3.5–4 min against a 60–90 s target.
- Templates still needed for chapter 3: vectors, projectile, circular motion.
- Run a batch of about 20 real questions through Terra.
- Voice clone (optional, later).
