# Solution player ("Check solution"), blueprint, version 2 (written, linked, no narration)

A web page, opened by the Flutter app in a web view the same way as the notes page, that walks a student through one
worked solution: question, an 8 s "try it yourself" gate, then the working. There is no audio. The figure and the
maths tell the story together:

- Each beat becomes active as it is scrolled to. The sticky figure moves to the beat's named state.
- Each line is written in: first a short reason (*why* we write it), then the formula, piece by piece.
- **Every quantity in a formula is linked to the figure.** While a piece is written, the quantities it names light up
  in the figure (r₁ → the radius of wire 1, A₁ → its cross-section, σ₁ → its force dots) and in the Given chips, and
  the readout under the figure says what they are ("A₁ = 4πr² · cross-section area of wire 1").
- Tap any symbol, piece of a formula, chip or part of the figure to light up the others.
- A "think first" beat asks the student to pick before the working (the right pick is worked out by the build).

Blueprint question: **SECA_Q003** (Model 1, V1.2: radii 2:1, same force, stress ratio 1:4).
The narrated version 1 (audio per step) is kept, untouched, in `archive/narrated_v1/`.

## Open it

```bash
cd ~/projects/questions_extraction/experiments/solution_player
python3 -m http.server 8020 --bind 127.0.0.1 --directory .
#   http://127.0.0.1:8020/player/?q=SECA_Q003
#   http://127.0.0.1:8020/player/?q=SECA_Q003&picked=2       (as if the student chose option 2)
#   http://127.0.0.1:8020/player/?q=SECA_Q003&theme=dark
#   http://127.0.0.1:8020/player/figlab.html                 (every figure state + stress-strain fixtures)
```

The project lives on a VPS, so the owner reviews it as a claude.ai artifact (a copy of `player/` with the KaTeX
stylesheet and fonts bundled), not on localhost.

URL parameters: `q` (question id), `picked` (the student's wrong option; its slip is shown first), `embed=1`
(inside the app), `theme=light|dark` (otherwise `qx_theme` from the notes pages, then the system), `gate=0` (tests only).

## Files

| path | what |
|---|---|
| `schema/solution.schema.json` | the contract, `qx-solution` version 2.0 |
| `questions/<id>.json` | authored spec (edit this) |
| `player/data/<id>.json` | built spec (never edit; `solspec.py build` writes it, with `computed` filled in: rendered lines, links, figure sizes, the predict answer) |
| `player/index.html`, `player.js`, `player.css` | the player (no build step; KaTeX from the CDN like the notes pages) |
| `player/figures.js` | figure renderers: `compare_wires`, `stress_strain`; linked parts carry `data-q` |
| `tools/solspec.py` | build + checker (needs sympy: `PY=~/manim-test/.venv/bin/python`) |
| `tools/import_q1b.py` | drafts a v2 spec from a pipeline2 question dict |
| `fixtures/stress_strain_*.json` | one correct curve and two wrong ones (the M5 curve as drawn, and typical slips) |
| `tests/browser_check.py` | Playwright check at phone and desktop size, light and dark |
| `archive/narrated_v1/` | version 1 with narration, for reference |

## How a formula is written: `eq` chains

The working is written as **sympy chains**, not TeX. The build proves each chain *and renders the TeX from it*, so
the formula on screen is exactly the one that was proved, and every quantity in it is linked:

```json
{"eq": ["A1", "pi*r1**2", "pi*v(r1)**2", "v(A1)"], "why": "A wire's cross-section is a circle, so $A = \\pi r^2$."}
```
renders as  A₁ = π r₁² = π (2r)² = 4πr²  where `A1` links to A₁, `r1` to r₁ and `v(r1)` prints r₁'s *value*
(2r), still linked to r₁. Rules:

- A quantity name prints as its `sym`; `v(name)` prints its value; plain letters (`r`, `F`) print as themselves.
- `a/b` is a fraction; `(a/b)*(c/d)` prints with ×; factors stay in the order written.
- Use hand TeX only for what a chain cannot show (a ratio `a:b`, `= ?`): `{"tex": "\\q{r1}:\\q{r2}=2:1", "holds": ["r1/r2 == 2"]}`.
  `\q{name}` prints the symbol, `\v{name}` the value, both linked. In given/step/check beats hand TeX needs `holds`.

## Add another question (data only)

For a Model 1 question that already has a video (`q1b_a/b/c.py`):

1. Draft: `python3 tools/import_q1b.py q1b_a SECA_Q010 > questions/SECA_Q010.json`.
   The video's narration lands in `source.narration`, as reference only. Write the `why` lines as short written
   sentences, not speech.
2. Fill in what `source.todo` lists. Use `questions/SECA_Q003.json` as the worked example.
   - `math.symbols`: free letters (`r`, `F`, `L` ...) with a `sample` value used only for drawing to scale.
   - `math.quantities`: every quantity a line or label uses, with `expr` (sympy), `sym` (TeX symbol), `role`
     (`given` → green and a chip; `unknown`/`answer` → yellow; `derived` → ink) and `label` (plain words, shown when
     the student taps it). Use `relative_to` for a figure label like `4σ₁`.
   - `math.answer`: `expr`, `tex` (the Find chip, e.g. `\q{sigma1}:\q{sigma2}=\ ?`), and `phrases` (every way the
     answer is written: "1:4", "one quarter").
   - Each option: `value` (a ratio `a:b` is written `a/b`), and `why_wrong` for every wrong option.
   - Every given/step/check beat: `lines`, each an `eq` chain (preferred) or hand `tex` + `holds`, with a `why`.
     One idea per line; if a line cannot be written as a chain, it is probably two steps.
   - A predict beat: `compare` (two quantities) and three `options` in the order [first larger, second larger, same].
   - Exactly one beat gets `"reveals_answer": true`: the first one whose formula or figure shows the answer.
   - `figure`: wires point at quantity **names** (`"radius": "r1"`, `"labels": {"r": "r1", "A": "A1", "stress": "sigma1"}`),
     never at drawn sizes. `states` name the layers visible at each stage; beats pick one with `"fig": {"state": "area"}`.
     Delete `source.manim_figure_args` once done.
3. `$PY tools/solspec.py build SECA_Q010`. It must say PASS. Fix every FAIL by correcting the data, never by
   loosening the checker. Read the "quantities linked ... the figure shows N of them" note: a linked quantity with
   no figure part lights nothing up.
4. Look at `player/figlab.html` and the page itself. From the repo root, run
   `.venv/bin/python experiments/solution_player/tests/browser_check.py` with the server running.

Figure types available: `compare_wires` (layers `base L r A F dots stress`) and `stress_strain` (labelled points).
A question that needs a new figure (a stretch `dl` brace, a cut wire, four wires, a graph with an unloading line)
needs a new renderer in `figures.js` (each linked part in a `<g class="part" data-q="name">`) plus its computed
block in `solspec.py`. That is a code change, not a data-only edit.

## What the checker enforces

The full list is in the `tools/solspec.py` docstring. In short:

- **Schema:** the spec matches the schema.
- **Answer:** sympy derives the answer; the keyed option equals it, and no other option does.
- **Working:** every line of a given/step/check beat is proved. `eq` lines are rendered from the proof itself.
- **Links:** every `\q{}` / `\v{}` names a real quantity; every quantity has a symbol and words.
- **No early answer:** no answer phrase, no line whose value equals the answer, and no answer label in the figure
  before the `reveals_answer` beat; the gate comes first.
- **Predict:** the right option is computed from the two quantities, never typed.
- **Drawn sizes:** computed from the quantities, and the drawn ratio equals the quantity ratio.
- **Stress-strain graphs:** points in the order O, proportional limit, elastic limit, yield, ultimate, fracture, with
  strain increasing; the ultimate point is the single highest stress; the curve ends at fracture; elastic runs O to the
  elastic limit, plastic from there to fracture; standard labels only ("breaking point" is rejected).

## In the app (not done here)

The page already speaks the notes page's host protocol: it posts `qx-solution:ready | step | concept | done` to the
`QXNotesHost` channel or the parent frame. The Flutter side needs:

- a route that opens `…/solution/?q=<id>&embed=1&picked=<n>` after a wrong answer;
- a handler for `qx-solution:concept`, which opens the model video at the given time.

For production, `data/<id>.json` should come from an authenticated, post-test API (see notes.md D3), not from static files.
