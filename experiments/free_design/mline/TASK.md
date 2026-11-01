# Open design task: explain the Motion in a Straight Line exemplar, your own way

We want to know whether there is a better way to present worked solutions than the one we have. **Design the page yourself, from scratch.**
We are deliberately not telling you our design. Decide what a student on a phone needs in order to understand, remember and be able to solve the next
question like it, and build that.

## The job
- Chapter: NCERT Exemplar, Class 11 Physics, **Motion in a Straight Line**. All 26 questions are in `questions.json` (text, options, type, section, a note on any figure).
- Solve **every** question correctly and explain it. Derive each answer yourself. If a question is ambiguous, malformed, or depends on a figure we do not have, hold it
  with a one-line reason instead of guessing.
- The audience is a Class 11 student (also useful for Class 12 and JEE/NEET repeaters) using a phone, one hand, often on a weak connection.

## Freedom
- Layout, interaction, number of steps, how much text, colours, animation, whether it scrolls, taps, drags or plays: all your call.
- Use our figure and maths tools wherever they help (`TOOLS.md`, `FIGURE_PARTS.md`). You may also **build your own tools** (see `TOOLS.md`); if we like them we will add them.
- You may use any web technique that works offline in a plain browser. No external libraries, no network calls, no CDNs, no fonts from the internet.
- One page for the whole chapter or one per question: your choice. A different design per question type is fine.

## Hard limits
- **No API calls of any kind** and no network access from the page. Everything you need is in this repository.
- Do not run `load`, do not upload PNGs, do not touch the database, do not merge to `main`. Work on branch `codex/mline-free-design` and push to it.
- Put everything under `experiments/free_design/mline/` (page(s) in `pages/`, your own tools in `tools/`). It must open straight from `pages/index.html` in a browser with relative paths to `frontend/notes/` and `frontend/shared/`.
- Do not edit the existing files under `frontend/` or `experiments/notes_gen/`. Copy and change if you want to.

## Deliver
1. The page(s) and any tools.
2. `DESIGN_NOTES.md`: what you designed and why; what you decided a student needs; what you tried and dropped; what our tools did well and where they got in your way; which tools you wished existed; which of your own tools are worth adding.
3. `ANSWERS.md`: for every question the answer you derived, the idea in one line, which tool or figure you used, and every hold with its reason.
4. A line at the end saying exactly what you could and could not test (can you run a browser, node, python?). Do not claim anything you did not run.
