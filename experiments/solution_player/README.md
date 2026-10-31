# Solution page ("Check solution"), version 3

A web page, opened by the Flutter app in a web view the same way as the notes page, that walks a student through one
worked solution. No audio, no video: the written maths and a live figure explain each other.

**What the student sees**

1. The question, then a short "try it yourself" countdown (8 s, skippable). Nothing of the answer before it.
2. **Given / Find**, and one sentence of plan. Optionally a **think first** question ("which wire is under more
   stress?"); a wrong tap is struck through, the right one is marked.
3. **Numbered steps on a rail, revealed by scrolling.** Each step has a plain title ("Area of each
   cross-section"), short reasons, and formulas. When a step is reached it stays pinned under the figure, and each
   short scroll (or each tap on Next) reveals one more piece: a reason, then each part of the formula. Scrolling
   back folds the pieces away again, so the student sets the pace and can rewind inside a step. Steps not yet
   reached show only their title. On the step that reveals the answer, the answer labels in the figure wait for
   its last piece.
4. A sticky **figure** that grows with the solution: a part appears when the solution first uses its quantity, and
   whatever the current piece of formula names lights up in it. The line under the figure says what is lit
   ("A₁ = 4πr²  cross-section area of wire 1"). Tap any symbol, a part of the figure, or a Given entry to link them.
5. The **answer** (with the option number), why each other option is wrong (the student's pick first), the common
   mistake, the one thing to remember, a link to the model video, and the full working (folded).

Blueprint question: **SECA_Q003** (Model 1, V1.2: radii 2:1, same force, stress ratio 1:4).
Earlier versions are kept in `archive/`: `narrated_v1` (audio per step) and `linked_v2` (cards, chips).

## Where it lives

The page is **`frontend/solution/`**, next to `frontend/notes/`, and is deployed with the rest of `frontend/` (Vercel).
This folder (`experiments/solution_player/`) holds what builds and checks it: the schema, the authored questions, the
build/checker, the importer and the browser test. The build writes `frontend/solution/data/<id>.json`.

```bash
cd ~/projects/questions_extraction
python3 -m http.server 8020 --bind 127.0.0.1 --directory frontend
#   http://127.0.0.1:8020/solution/?q=SECA_Q003            (&picked=2 as if the student chose option 2, &theme=dark)
#   http://127.0.0.1:8020/solution/figlab.html             (the figure at every step of every solution + graph fixtures)
```
The project lives on a VPS, so the owner reviews it as a claude.ai artifact (a copy of `player/` with the KaTeX
stylesheet and fonts bundled), not on localhost.

## Files

| path | what |
|---|---|
| `questions/<id>.json` | **the only thing an author writes** (about 100 lines per question) |
| `frontend/solution/data/<id>.json` | built by `solspec.py build`; never edit |
| `schema/solution.schema.json` | the contract, `qx-solution` 3.0 |
| `tools/solspec.py` | build + checker (needs sympy: `PY=~/manim-test/.venv/bin/python`) |
| `tools/import_q1b.py` | drafts a spec from a pipeline2 question dict |
| `tools/moves.py`, `frontend/shared/moves.js`/`.css` | move detection (build) and the shared move animations (page) |
| `frontend/solution/index.html`, `player.js`, `player.css`, `figures.js` | the page (no build step; KaTeX from the CDN like the notes pages) |
| `frontend/solution/figlab.html`, `fixtures/stress_strain_*.json` | figure contact sheet; one correct stress-strain curve and two wrong ones |
| `tests/browser_check.py` | Playwright check at phone and desktop size, light and dark (numericals) |
| `explain_tools/`, `tools/blocks.py`, `schema/solution-blocks.schema.json` | theory solutions made of explanation tools (3.2); see below |
| `AGENT_GUIDE.md`, `tools/intake.py`, `intake/*.csv` | **the workflow for coding agents**: the owner's question CSV (format: `intake/sample_questions.csv`) → finished questions → solutions → Supabase |

## What the author writes, and what the build works out

| author writes | build works out (and checks) |
|---|---|
| quantities: `expr`, `sym`, `role`, `label` | the **Given** line (given quantities; equal values share one entry: F₁ = F₂ = F) |
| `math.answer.tex` (`\q{sigma1}:\q{sigma2}`) | **Find** (`… = ?`) and the **answer line** (`… = 1:4, option (3)`) from the keyed option |
| steps: `title` + `lines` of `eq` chains + `why` | the **TeX** of every formula, rendered from the chain that sympy proved; the links in it |
| `think.compare` (two quantities) | which think-first option is **right** |
| `figure.wires` (which quantity each part shows) | drawn **sizes** (to scale) and **what the figure shows at each step** |
| `reveals_answer` on one step | that nothing before it names or equals the answer |

### Writing a formula: `eq` chains

```json
{"eq": ["A1", "pi*r1**2", "pi*v(r1)**2", "v(A1)"], "why": "The cut end of a wire is a circle, so $A = \\pi r^2$."}
```
renders as **A₁ = π r₁² = π (2r)² = 4πr²**. Each side is sympy syntax and must equal the next (the build proves it).
A quantity name prints as its symbol; `v(name)` prints its value, still linked to it; `(a/b)*(c/d)` prints with ×.
Only for what a chain cannot show (a ratio `a : b`, `= ?`) use hand TeX with `holds`:
`{"tex": "\\q{r1}:\\q{r2}=2:1", "holds": ["r1/r2 == 2"]}` (`\q{name}` symbol, `\v{name}` value, both linked).

## Moves: reusable animations for one '=' (written once, used by every question)

Between two sides of an `=` the build works out what happened (`tools/moves.py`), and the page plays a tool for it
from the shared file `frontend/shared/moves.js` + `moves.css` (shared so the notes and Solve-with-me can load it too).
Nothing is authored per question, and a move is reported only when it is exactly true.

| move | when the build reports it | on the page |
|---|---|---|
| `substitute` | the next side is this side with quantities replaced by their values (`r1` -> `v(r1)`) | the value drops in, tinted; note "PUT IN r₁ = 2r" |
| `cancel` | the next side is this side minus factors whose product on top equals the product below (`2F/F` -> `2`) | its own scroll stop: the factors are struck through in red, note "CANCEL F/F = 1"; then the result appears |

Not built yet (next): `compute` (4/2 -> 2, 2² -> 4) and `flip` (dividing by a fraction). Each is one detector in
`moves.py` and one animation in `moves.js`. Tests: `tests/test_moves.py` (detector) and the browser check (on the page).

## Add another question

For a Model 1 question that already has a video (`q1b_a/b/c.py`):

1. `python3 tools/import_q1b.py q1b_a SECA_Q010 > questions/SECA_Q010.json`. The video's narration and formulas land
   in `source.narration` as reference. Write titles and `why` lines as short written sentences, not speech.
2. Fill in every `TODO`, using `questions/SECA_Q003.json` as the worked example:
   - `math.symbols` (free letters with a `sample` value, used only to draw to scale) and `math.quantities`
     (`given` → green and in the Given line; `answer`/`unknown` → yellow; `derived` → ink; `label` = plain words).
   - Option `value`s (a ratio `a:b` is `a/b`) and a `why_wrong` for every wrong option.
   - Steps: one idea per step, two or three lines at most. If a line cannot be an `eq` chain, it is probably two steps.
     Exactly one step has `"reveals_answer": true`. A second way to confirm goes last, as `"kind": "check"`.
   - `figure.wires`: the quantity each part shows (`"labels": {"r": "r1", "F": "F1", "A": "A1", "stress": "sigma1"}`).
3. `$PY tools/solspec.py build SECA_Q010` until it says PASS. Fix the data, never the checker. Read the notes it prints:
   which figure parts each step adds, and whether any linked quantity has no part in the figure.
4. Look at `/solution/figlab.html` and the page. From the repo root, with the server running:
   `.venv/bin/python experiments/solution_player/tests/browser_check.py`.

Figure types available: `compare_wires` (parts `r L A F stress`) and `stress_strain` (labelled points). A new kind
of figure (a stretch brace, four wires, a graph with an unloading line) is a code change: a renderer in `figures.js`
with each linked part in `<g class="part" data-q="name">`, its computed block in `solspec.py`, and its
`layer_quantities` so the build can decide what shows when.

## What the checker enforces

The list is in the `tools/solspec.py` docstring. In short: the schema; the answer and that only the keyed option
matches it; every line proved (and `eq` lines rendered from the proof); every link names a quantity; nothing names
or equals the answer before the revealing step, check steps after it, answer labels in the figure only from it on;
the think-first answer computed, not typed; sizes drawn to scale from the quantities; stress-strain graphs follow
the physics (order of points, ultimate is the highest, ends at fracture, elastic/plastic regions, standard names).

## Theory questions: explanation tools (schema 3.2, pilot)

Every question that is not a numerical (conceptual MCQ, statements, assertion-reason, match, true/false, written
answers, labelled figures) uses `schema/solution-blocks.schema.json` and the checker `tools/blocks.py`;
`solspec.py build` hands any spec with `"schema_version": "3.2"` to it. Numericals (3.0) never reach it.

A solution is a few **steps**; each step is one to four **blocks** `{"tool": "<name>", "data": {...}}`, picked freely.
Six tools, kept simple on purpose, plus a pinned figure:

| tool | for | notes |
|---|---|---|
| `text` | a short explanation, one line per idea | |
| `compare` | two or three things side by side, point by point | |
| `venn` | only A, only B, both | |
| `flowchart` | processes, cause chains, yes/no tests, sorting keys | colour groups with a key (`groups`: blue, green, amber, red, purple, grey); a box with `detail` opens on a tap; Expand all / Collapse all |
| `reaction` | a chemical equation as plain text: `"2Mg(s) + O2(g) -> 2MgO(s)"`, `<=>` for equilibrium | names under formulas, condition over/under the arrow, type, notes, "Check the balance"; the build refuses an equation that does not balance **as written** (and says the balanced form), using `frontend/notes/chem-core.js` |
| `maths` | a calculation that moves with the scroll: `{"eq": "3x + 7 = 22", "solve": "x"}` (terms cross "=", factors cancel; `"strategy": "decimal"`, `"mixed": true`), `{"longdiv": [1, 3]}` (long division past the point), or any maths figure of the notes `{"tool": "fraction_bar", "params": {...}, "beats": 3}` | three scroll stops per move; the picture follows the scroll smoothly and rewinds; the build draws every frame with the page's own code (`frontend/shared/mathmotion.js`). A numerical's line can be one too: `{"why": "…", "maths": {...}}` instead of `eq`/`tex`. Examples: `questions/MATH_Q001`–`Q003` |

**Every calculation uses `maths`, whatever the subject.** In any numerical or theory solution (physics, chemistry,
biology, maths; Class 6 to 12), rearranging a formula, multiplying, dividing, cancelling, fraction to decimal, long
division, HCF/LCM and prime factors are `maths` blocks or `{"why", "maths"}` lines linked with `in`/`out`, never
typed-out arithmetic. Powers of 10, roots, logarithms, decimal addition and units have no tool yet: plain lines, plus a
request in `experiments/notes_gen/FIGURE_REQUESTS.md`.

**Figures work like the numericals'**: `figure` at the top of the spec pins ONE figure in the sticky stage while the
steps scroll: a figure of the notes' library (`{"fig": "anatomy", "params": {...}}`; 133 tools: cells and organs
with `label_mode: "numbers"` for identify-the-part, `taxonomic_hierarchy`, `binomial_name`, `cycle`, `graph`,
apparatus …), or the question's own diagram (`{"image": url, "alt": …}`). Words written `[[part|words]]` link to the
library figure's parts: the newest line lights them, a tap on a word or a part lights both. A step may change the
figure's params (`"figure": {"params": {"label_mode": "text"}}`). The build checks the figure at every step with
`QXFigures.validate` (plus "every param is one the tool takes") and every link against the drawn figure's parts.
A question can carry its own figure too (`question.figure: {fig, params}`), e.g. numbered parts to identify.
Figures and equations are checked by `tools/check_node.js`, which runs the page's own JavaScript in Node (needs `node`).
The page loads the figure library / chem-core from `frontend/notes/` only when a solution uses them.

The `answer`: `option` (MCQ-like types, must be the key), `value` (true/false or a word, must be the key), or
`model` (a written answer's sentences); an optional `note` (e.g. the statement, corrected). Options may carry
`why_wrong` ("Why not the others"). `mistake` and `remember` are shown at the end.

Files: `explain_tools/<name>.json` (purpose, format with length caps, examples from classes 6 to 12),
`frontend/solution/tools.js` + `tools.css` (drawing; each beat is a scroll stop), `frontend/solution/tools.html`
(+ `gallery.js`/`.css`: every tool on its own with its examples and JSON). A new tool: its JSON file, a renderer in
`tools.js`, styles in `tools.css` (classes prefixed with the tool's short name), then `$PY tools/blocks.py catalog`.
Changing how a tool looks never touches stored data; add fields rather than rename them.

Pilot specs (real `questions` rows, `source.question_id`, except `LABL_Q001`, a sample): `LABL_Q001` (identify the
parts, figure), `BINO_Q001` (binomial name, figure), `SEQU_Q001` (sequence, flowchart), `CONC_Q001`, `STMT_Q001`,
`ASRN_Q001`, `MTCH_Q001`, `TRUF_Q001`, `HIER_Q001`, `OPEN_Q001`, `DEFN_Q001`. Tests: `tests/test_blocks.py` and
`tests/browser_check_tools.py` (every question and the gallery, phone and desktop, light and dark).

## In the database

Like the notes (`chapter_notes`), solutions live in their own table, **not** in `questions.explanation`:

- `backend/migrations/20261026_question_solutions.sql` (**not applied yet**): table `question_solutions`, one row per
  question per version, `spec jsonb` = the built file, status `draft | published | superseded`, keyed by `source_key`
  (the CSV key, `AAK_PHY_P03_CH09_SECA_Q003`) with `question_id` linking to `questions` once the question is loaded.
  Row-level security: anyone can read published rows; only the service role writes.
- Saving: `tools/publish_solution.py <id> [--publish] [--question-id <uuid>] [--dry-run]` (project `.venv`, needs
  `SUPABASE_SERVICE_ROLE_KEY`). It refuses files the build did not write and builds older than their source.
- Serving: `GET /api/solutions/<key>.json` (`backend/routers/solutions.py`): key = DB id, source key or short id.
  404 = no published solution. The page asks the API first and falls back to `data/<id>.json` next to it.
- `questions.explanation` and everything that writes or reads it are unchanged; it stays the fallback.

## In the Flutter app

Open it exactly like the notes page, in the same web view, on the same host:

```
https://<frontend host>/solution/index.html?q=<question id or source key>&embed=1&picked=<option the student chose>
```
- `embed=1` hides the page's own top bar behaviour for the app (as on the notes page).
- `theme` follows `qx_theme` in local storage (shared with the notes pages), or `&theme=light|dark`.
- The page posts JSON strings to the `QXNotesHost` JavaScript channel (or `postMessage` to a parent frame):
  `{"type":"qx-solution:ready","id"}`, `{"type":"qx-solution:step","id","index","beat"}`, `{"type":"qx-solution:done","id"}`,
  `{"type":"qx-solution:missing","id"}` (no solution for that id yet: show the app's own fallback), and
  `{"type":"qx-solution:concept","id","video","at","label"}` (open the model video at that time).
- Show the "Check solution" button only for ids listed in `/solution/data/index.json`.

**A question's figure, drawn live** (no stored picture to make by hand): `questions.figure_spec`
(`backend/migrations/20261028_question_figure_spec.sql`, **not applied yet**) holds `{fig, params, caption?}` for the
notes' figure library. Show it below the question in a web view, always on white:

```
https://<frontend host>/solution/figure.html?q=<question id>&embed=1
```
- The page reads `GET /api/solutions/figures/<id>.json` (`backend/routers/question_figures.py`: the question text,
  options, `figure_spec` and `media_url`, never the key) and draws the figure with `frontend/shared/qfigure.js`; without
  a `figure_spec` it shows `media_url`. It sends `{"type":"qx-figure:ready","height","figure"}` to `QXNotesHost`.
- `media_url` stays filled with a PNG of the same figure (`intake.py figure <sheet> <id> --render`), for screens that
  cannot run it. Without `&embed=1` the page shows the question, the figure and the options (a preview).
- Any page can draw one: `QXQuestionFigure.mount(host, figure_spec)` (`frontend/shared/qfigure.js`). The solution page
  draws `question.figure` on the same white card.

Not done here: the Flutter route and handlers. Later, `data/<id>.json` should come from an authenticated, post-test
API instead of static files, because it contains the answer (the notes data is public, this is not meant to be).
