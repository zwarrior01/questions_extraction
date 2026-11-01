# The tools you may use (figures and maths), and how to load them

Nothing here is mandatory. Use what helps, ignore what does not, and build your own where ours do not fit.

## Figure library (QXFigures)
112 tools: vectors, projectile, motion graphs, circular motion, lab apparatus, geometry, chemistry, biology, plus the maths tools below.
`FIGURE_PARTS.md` (same folder) lists every tool with what it is for, its parameters and the **parts** it exposes (ids you can highlight, link or
dim). Regenerate it with `node experiments/notes_gen/recipe/list_figures.js` if you can run Node.

```
QXFigures.render(tool, params, {id}) -> SVG string (throws on bad params)     QXFigures.renderSafe(...) -> SVG or a visible error box
QXFigures.validate(tool, params)     -> list of problems (empty = fine)        QXFigures.families[tool] -> {title, use_when, params, parts, animate, example}
```
Every drawn element that belongs to a part carries `data-figpart="<id>:<part>"` (so you can highlight, dim, or attach taps to parts).
Tools that move are driven by one parameter, `at` (seconds): render the same tool again with a larger `at` to advance it.
`QXFigures.families[tool].animate.end(params)` is its length in seconds (when present).

Load order in a plain HTML page (all files are under `frontend/notes/`; use relative paths from your page):
`figures.js, math-core.js, ../shared/eqmotion.js, ../shared/longdiv.js, figures-math.js, figures-math2.js, figures-math3.js, figures-math4.js,
figures-math5.js, figures-geom.js, figures-phys.js, figures-sci.js` and the stylesheet `figures.css` (plus `notes.css` for the type used there).
Some tools need their data file or other scripts; if a tool throws, read its section in `figures-*.js`.

## Maths tools (all are figure tools, drawn and animated the same way)
Class 6 to 12 arithmetic and algebra pictures and calculations: see the "Maths chapters" and "Science arithmetic" sections of
`experiments/notes_gen/CODEX_NOTES_HANDOFF.md` for what each is for. The ones most relevant to a worked physics solution:
`formula_sub` (a formula, then the same formula with the values put in), `calc_lines` (arithmetic line by line), `frac_div`, `trig_value`,
`unit_convert`, `derive_steps` (a chain of equations with operation labels), `math_expr`, and the earlier bar/tile/counter tools for school arithmetic.
Their parameters are in `FIGURE_PARTS.md` and in `experiments/notes_gen/check_maths.js` (working examples).

## Making your own tool
Put it in `experiments/free_design/mline/tools/<name>.js`, register it the way the existing ones do (see the end of `frontend/notes/figures-sci.js`:
`F.register('name', {title, use_when, subjects, params, parts, example, validate(p), animate, render(p, id, label)})`), keep it a pure function of its
parameters (and `at`) returning an SVG string. We will review the ones we like and add them to the library.

## Existing pages you may look at (or ignore)
`frontend/notes/` (the theory notes) and `frontend/solution/` (a first solution page). They are examples of what exists, not a brief.
