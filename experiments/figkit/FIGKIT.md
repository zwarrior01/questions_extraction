# figkit: making a figure tool to the library's standard

You are making a **figure tool** for the QXFigures library (`frontend/notes/figures*.js`). A tool is a function
from params to an SVG drawing. One tool serves every question and note of its kind: a question stores
`{"fig": "<tool>", "params": {...}}` and the app draws it. The questions can only be as good as the figures,
and a figure that looks amateur, crowded or wrong spoils every question that uses it. The standard to reach
is the library's best tools (`hanging_wires`, `beam_bending`, `shear_slab`, `stress_strain`) and `kit_demo`.

Read this whole file, then `REVIEW.md`, then your brief (`briefs/<tool>.json`).

## The loop (do every step, every time)

```
./run.sh new <tool>                          # adds the tool's skeleton to frontend/notes/figures-lab.js
# draw it (render) with the kit, below
./run.sh check <tool> --brief briefs/<tool>.json
# -> out/<tool>/report.md   errors (fix all) and warnings (fix, or explain in the review)
# -> out/<tool>/sheet.png   every example at phone (360 px) and laptop (720 px) width: OPEN IT AND LOOK
# answer REVIEW.md for every example, in reviews/<tool>.md; fix what you find; check again
```

Stop only when: `check` shows **0 errors**; every warning is fixed or explained; you have looked at the sheet
after your last change and every REVIEW.md answer is "yes". Then commit. Never run `promote`: the reviewer
does that after reading your review.

Before you start drawing, look at how the library draws similar things: the brief's `similar_tools` (run
`./run.sh check <tool>` on them and open their sheets) and `kit_demo` (`./run.sh check kit_demo`).

## The contract

A tool is one `D.register('<tool>', {...})` block in `frontend/notes/figures-lab.js`, between its banner
comment and the next one (the skeleton from `new` has the right shape). Use the kit's pieces by the names the
file unpacks at its top (`part`, `support`, `pulley` ...): the block is later moved unchanged to
`figures-phys-ext.js`, which unpacks the same names. Do not touch any other file of the
library; if the kit lacks something general, write it in the review under "kit requests" and draw it inside
your tool for now.

| field | what |
|---|---|
| `title` | one line: what is drawn |
| `use_when` | when a question or note should use it, with the book's sections and figures it covers (a search for tools reads this) |
| `params` | every param: `type`, `desc` with its unit ("length of the left portion, m"), `required`, `min`/`max`/`enum` where they apply. Always include `values: D.VALUES` when the figure writes numbers |
| `parts` | the named pieces, comma separated (`wire-<n>` for numbered ones): each drawn inside `part(id, 'name', svg)` so notes and solutions can point at it |
| `example` | one typical, complete set of params |
| `validate(p)` | `return checkParams(this.params, p)` plus your own checks with messages that say how to fix ("tests needs 2–3 entries") |
| `compute(p)` | optional: the numbers the situation works out (tensions, extensions). They are for the readout and the solution text, **never written on the figure** |
| `render(p, id, label)` | returns `figure(id, W, H, body, label, key([...]))` |

A figure is a **pure function of its params**: the same params give the same SVG, every time (no
`Math.random`, no dates, no `document`/`window`).

## The kit (`const D = F.draw`)

Everything the book tools draw with. Coordinates are SVG units, y down. Colour names: `ink` (structure),
`a` (red: forces, loads), `v` (blue: the thing asked about), `green` (tension, results), `amber` (a second
object), `pencil` (guides, notes, dashed originals).

| call | draws |
|---|---|
| `figure(id, W, H, body, label, key(list))` | the whole SVG: the handwriting font, arrow heads, the rough filter, the parts key. `key([['part', 'what it is'], ...])` |
| `part(id, name, svg)` | wraps a piece so it can be pointed at and lit |
| `tx(x, y, s, {size, anchor, color, weight, rotate})` | text. Sub/superscripts as Unicode (`m₁`, `10⁵`, `m s⁻²`). size 17–22 for labels, 14–16 for notes |
| `given(p, sym, v, unit)` / `giv(p, sym, v, unit)` | `"L = 1.5 m"`, or just `"L"` when `p.values === false`. Write every given value with these |
| `ln(x1, y1, x2, y2, color, width, dash)` | a line (`dash: true` or `'4 3'`) |
| `arr(id, x1, y1, x2, y2, color, width, dash)` | an arrow (from 1 to 2) |
| `force(id, x, y, dx, dy, label, color, {place})` | a force arrow from (x, y) along (dx, dy) with its label past the tip |
| `dim(id, x1, y1, x2, y2, color)` / `dimension(id, x1, y1, x2, y2, label, {off})` | a dimension line with two heads (and its label to one side) |
| `arc(cx, cy, r, a0, a1, color)` / `angleMark(cx, cy, r, a0, a1, label)` | an angle arc (degrees, anticlockwise from +x, y up) (with its label) |
| `rightMark(x, y, u, v)` | a right-angle square |
| `support(x1, y1, x2, y2, side)` | a fixed support: a line hatched on `side` ('up' for a ceiling, 'down' for a floor, 'left'/'right' for walls) |
| `ceiling(x1, x2, y)`, `ground(x1, x2, y)`, `wall(x, y1, y2)` | the same, the book's older forms |
| `pulley(cx, cy, r, {mountY})` | a pulley wheel, with a bracket up to a support at `mountY` |
| `ropeOver(cx, cy, r, yL, yR)` | a rope over the top of that pulley down to yL and yR → `{svg, left: [x, y], right: [x, y]}` |
| `load(x, y, label)` | a hook at (x, y) and a block hanging from it, its label beside |
| `bar(x1, y1, x2, y2, thickness, {fill})` | a solid rod or beam between two points, at any angle |
| `box(x, y, w, h, fill, dash)`, `ball(x, y, r, fill)`, `cylinder(cx, top, h, rx, {dash, shift})`, `coil(x1, x2, y, n, r)` | blocks, balls, upright cylinders (shift: sheared top), springs |
| `poly(points, color, width, dash)`, `shade(points, fill, opacity)`, `quad(points, fill, color)` | free shapes from point lists |
| `scaled(x, y, k, svg)` | a piece scaled about (x, y) |
| `meter(x, y, w, frac, text, {limit, color})` | a horizontal bar meter |
| `frame({id, L, R, T, B, x0, x1, y0, y1, xLabel, yLabel, xTicks, yTicks})`, `niceTicks(a, b, n)` | a graph frame → `{X, Y, body}` (map values to SVG) |
| `labelPlacer(W, H)` | `place.segment(...)`, `place.box([x0, y0, x1, y1])` for what is drawn, then `place.label([[x, y]], text, size, gap)` → `{x, y, anchor}`: a spot clear of lines and other labels |
| `magnify(strain, lo, hi)` | a tiny strain (10⁻⁶ … 10⁻¹) as a visible lo … hi px |
| `fmt`, `sig`, `gnum`, `num`, `deg`, `clamp`, `G`, `MODULI`, `modulusOf(p, 'Y')` | numbers, constants, the moduli tables (Tables 8.1–8.3) |
| `ease`, `T_PARAM`, `upTo` | for tools that play over time (`t`) and for sliders in notes |

## The house look

- **Size for a phone.** A question figure is about 336 px wide on a phone. Text shows at `size × 336 / W` px,
  and must stay at least 10 px: **W between 360 and 520**, label size 17–22. Taller is fine.
- **Composition.** The drawing fills its frame (at least half of it), 16 units of margin, nothing touching
  the edges, generous space between pieces, the main object in the middle.
- **Labels.** Next to what they name, never on top of a line or another label; the same thing has the same
  symbol everywhere (the brief's and the question's symbols). Lengths with `dimension`, angles with
  `angleMark`, forces with `force`. Use the `labelPlacer` when a label has no obvious free spot.
- **Lines.** Structure 2–2.4, arrows 2.6–3, guides 1–1.5 dashed in pencil. Supports always hatched.
- **Colour has meaning** (the palette above), never decoration. Colours only through the kit's names (a
  literal like `#c00` ignores the page's theme).
- **Values.** Given values through `given`/`giv`, so `values: false` shows symbols only. Never write a value the
  student is asked to find, or any number the tool works out.
- **Deformations are tiny.** Draw them visible with `magnify` and say so ("extension magnified"); show where
  the ends were with dashed pencil marks.

## The realism rules (the owner's)

1. **Draw from the physical state.** Lengths in proportion to their params (the longer portion looks longer),
   an angle of 45° looks like 45°, a thicker rod is drawn thicker. If one param changes, everything that
   depends on it moves with it.
2. **The mechanism, not just numbers.** Show what the situation is: which end is fixed, which way each force
   acts, what is stretched or twisted. A figure whose only change is a number is not a figure.
3. **Every change is seen and labelled**: before (dashed) and after (solid), with the symbol of the change.
4. **Exactly the situation of the brief.** Count the objects; check which is fixed and which moves.

## Mistakes already made (do not repeat)

| what went wrong | the rule |
|---|---|
| a pulley built from loose shapes: the wire did not go over the wheel | use `pulley` + `ropeOver`; the rope wraps over the top of the wheel |
| one wire tested with two loads drawn as two wires hung one below the other | separate tests are separate panels |
| a block drawn as a cylinder | the shape the question says |
| three hanging wires drawn as hatched walls | supports are hatched, wires are lines |
| a 720-wide drawing whose text was 7 px on a phone | W 360–520, sizes 17–22 |
| labels on top of each other at the narrow width | check the 360 px column of the sheet |
| the answer printed on the figure | worked-out numbers only in `compute`/readout |
| rods of two materials filled with `v` and `amber` (which mean "the asked thing" and "a second object") | materials get neutral fills: `var(--fig-box, #9CCBEA)`, `var(--sticky-gray, #D9D2C3)`, `var(--sticky, #FFF4B8)` |
| a size tied to a param that has nothing to do with it (the pulley wheel shrank with the shorter rope) | fixed sizes for fixed things; clamp a drawn length to a visible minimum instead |
| two captions stacked so one read as belonging to the other panel | every caption sits right above (or below) its own panel, the same way for all panels |
| with values false, a corner list of bare symbols that are already on the drawing | in symbols-only mode, write a symbol once, where it belongs |
| symbols with subscripts a, b while the objects are named P, Q (the question writes h_P) | symbols follow the names the params give, the way the question writes them |
| a note touching the bottom edge, unseen because the machine lacked the handwriting font | figkit now carries the fonts (`fonts/`) and fails when they do not load: never trust a sheet drawn in another font |

## Running figkit

`./run.sh` uses this server's ready Python (Playwright + Pillow + Chromium) when it is there; anywhere else it
installs them once into `.venv` (needs `node` and `python3`). Commands: `new`, `check`, `gallery`, `calibrate`
(the checks on the library's best tools), `promote` (reviewer only).

The checks find what can be measured: overlaps, clipping, tiny text, lines through labels, literal colours,
numbers that leak, crashes on edge cases, a validate that accepts nonsense. They cannot see whether the physics
is drawn right, whether it looks good, or whether it is the situation of the brief. That is REVIEW.md, and it is
half the job.
