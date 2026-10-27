# Solution player ("Check solution"), blueprint

A web page, opened by the Flutter app in a web view the same way as the notes page, that walks a student through one
worked solution: question, an 8 s "try it yourself" gate, then the working. Each step becomes active as it is
scrolled to: its formula is written in chunk by chunk, the sticky figure moves to the step's named state, and a
Listen button plays the step's narration. Narration never autoplays; "Narrate" (a tap) plays each step as you reach it.

Blueprint question: **SECA_Q003** (Model 1, V1.2: radii 2:1, same force, stress ratio 1:4).

## Open it

```bash
cd ~/projects/questions_extraction/experiments/solution_player
python3 -m http.server 8020 --bind 127.0.0.1 --directory .
# phone-like view: open in a browser and use device mode (390 px wide)
#   http://127.0.0.1:8020/player/?q=SECA_Q003
#   http://127.0.0.1:8020/player/?q=SECA_Q003&picked=2       (as if the student chose option 2)
#   http://127.0.0.1:8020/player/?q=SECA_Q003&theme=dark
#   http://127.0.0.1:8020/player/figlab.html                 (every figure state + stress-strain fixtures)
```

URL parameters: `q` (question id), `picked` (the student's wrong option; its slip is shown first), `embed=1`
(inside the app), `theme=light|dark` (otherwise `qx_theme` from the notes pages, then the system), `gate=0` (tests only).

## Files

| path | what |
|---|---|
| `schema/solution.schema.json` | the contract, `qx-solution` version 1.0 |
| `questions/<id>.json` | authored spec (edit this) |
| `player/data/<id>.json` | built spec (never edit; `solspec.py build` writes it, with `computed` and audio filled in) |
| `player/audio/<key>.m4a`, `.webm` | narration, AAC 48 kb/s + Opus 24 kb/s copy; `key = md5(say)[:12]` as in pipeline2 `kit.py` |
| `player/index.html`, `player.js`, `player.css` | the player (no build step; KaTeX from the CDN like the notes pages) |
| `player/figures.js` | figure renderers: `compare_wires`, `stress_strain` |
| `tools/solspec.py` | build + checker (needs sympy: `PY=~/manim-test/.venv/bin/python`) |
| `tools/import_q1b.py` | drafts a spec from a pipeline2 question dict |
| `tools/import_audio.py` | copies + converts the clips a spec needs (no TTS, no network) |
| `fixtures/stress_strain_*.json` | one correct curve and two wrong ones (the M5 curve as drawn, and typical slips) |
| `tests/browser_check.py` | Playwright check at phone and desktop size, light and dark |

## Add another question (data only)

For a Model 1 question that already has a video (`q1b_a/b/c.py`):

1. Draft: `python3 tools/import_q1b.py q1b_a SECA_Q010 > questions/SECA_Q010.json`.
   Every `say` is copied **verbatim**. Do not reword them, or the audio key no longer matches (the checker then
   drops the clip and the step shows "No narration yet").
2. Fill in what the draft lists in `source.todo`. Use `questions/SECA_Q003.json` as the worked example.
   - `math.symbols`: free letters (`r`, `F`, `L` ...) with a `sample` value used only for drawing to scale.
   - `math.quantities`: every quantity a label or step uses, with `expr` (sympy syntax), `tex`, and `role`
     (`given` is drawn green; `unknown`/`answer` yellow; `derived` ink). Use `relative_to` for a label like `4σ₁`.
   - `math.answer.expr`, plus `phrases`: every way the answer is written or spoken ("1:4", "one to four", "quarter").
   - Each option: `value` (a ratio `a:b` is written `a/b`), and `why_wrong` for every wrong option.
   - Every `step` and `check` beat: `equal` (the sides of its formula, left to right, as sympy expressions) or
     `holds` (`"A1 == 4*A2"`). If a step cannot be written this way, the step is too vague. Split it.
   - Exactly one beat gets `"reveals_answer": true`: the first one whose formula or figure shows the answer.
   - `figure`: the wires point at quantity **names** (`"radius": "r1"`), never at drawn sizes. `states` name the
     layers visible at each stage; beats pick a state with `"fig": {"state": "radii"}` or flash with `{"fx": "pulse"}`.
     Delete the `source.manim_figure_args` hint once done.
3. `python3 tools/import_audio.py SECA_Q010`
4. `$PY tools/solspec.py build SECA_Q010`. It must say PASS. Fix every FAIL by correcting the data, never by
   loosening the checker.
5. Look at `player/figlab.html` and the page itself. From the repo root, run `.venv/bin/python experiments/solution_player/tests/browser_check.py` with the
   server running.

Figure types available: `compare_wires` (layers `base L r F dots stress`) and `stress_strain` (labelled points).
A question that needs a new figure (a stretch `dl` brace, a cut wire, four wires, a graph with an unloading line)
needs a new renderer in `figures.js` plus its computed block in `solspec.py`. That is a code change, not a
data-only edit.

## What the checker enforces

The full list is in the `tools/solspec.py` docstring. In short:

- **Schema:** the spec matches the schema.
- **Answer:** sympy derives the answer; the keyed option equals it, and no other option does.
- **Working:** every step's equalities are proved.
- **No early answer:** no answer phrase and no answer-role figure label appears before the `reveals_answer` beat, and the gate comes first.
- **Drawn sizes:** computed from the quantities, and the drawn ratio equals the quantity ratio.
- **Narration:** audio is attached only when its key matches the current text.
- **Stress-strain graphs:** points must be in the order O, proportional limit, elastic limit, yield, ultimate, fracture, with strain increasing. The ultimate point is the single highest stress. The curve ends at fracture. Elastic runs O to the elastic limit; plastic runs from the elastic limit to fracture. Labels must use the standard names ("breaking point" is rejected as ambiguous). The renderer draws O to P straight, then a monotone cubic, so the curve cannot overshoot a labelled point.

## In the app (not done here)

The page already speaks the notes page's host protocol: it posts `qx-solution:ready | step | concept | done` to the
`QXNotesHost` channel or the parent frame. The Flutter side needs:

- a route that opens `…/solution/?q=<id>&embed=1&picked=<n>` after a wrong answer;
- a handler for `qx-solution:concept`, which opens the model video at the given time.

For production, `data/<id>.json` and the audio should come from an authenticated, post-test API (see notes.md D3), not from static files.
