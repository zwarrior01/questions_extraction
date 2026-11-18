# Picture templates: one per turn

The lessons you wrote name 15 picture templates in `visual` / `explore` blocks. The app draws them from the params you
gave, so each template is a small JavaScript function. `tank_jet.js` is finished; build the rest, one per turn, with the
same care as your Bernoulli v2 diagrams.

## Each turn
1. Open `explain_notes/templates/queue_templates.csv`; take the FIRST row with status `pending` (or `fix`). Only that template.
2. Read in this folder: `helpers.js` (esc, md, fn(expr) → function of x, num(v, x), f2), `tank_jet.js` (the reference: copy
   its style), `uses.json` (every real use of every template from your lessons: params, labels, caption, and for `explore`
   a slider whose x may appear inside params as a string like "x" or "1-x"). `drafts/<name>.js` is a weak first draft by
   another model: reuse ideas or rewrite completely.
3. Write `explain_notes/templates/<name>.js` with `function <name>(p, labels, x) { ... return html; }` returning
   `<svg class="fig" viewBox="...">` (width 350 units, height as needed), optionally followed by a `<div class="legend">`
   colour key like tank_jet.
4. **Render every use with your code tool and look at each picture** (put helpers.js + your file in a page with these CSS
   variables: --ink #1f2d3a, --water #dbeafe, --blue #1c7ed6, --green #2f9e44, --accent #d9480f, --muted #5b6b78,
   --card #fff). Fix until every use is right. Then set the queue row to `done` with `done_at` and a one-line comment,
   commit only this template as `template <name>`, stop and report in 2 lines.

## Rules
- Accept every param name variant that appears in uses.json for this template (you chose them freely in the lessons), with
  sensible defaults; evaluate values with `num(v, x)`. Geometry is computed from params, to scale where physics allows.
- Colours only via the CSS variables above in `style` attributes (no literal colours), so dark mode works.
- Labels sit next to what they name (short leader line if needed), never on top of a line/curve/other text, nothing
  clipped (fit the viewBox to all text), font-size ≥ 11. Long notes go in the legend or caption, not on the drawing.
- No raw LaTeX: turn `$...$` and simple TeX into Unicode (λ, Φ, ρ, Δ, ², subscript text).
- Forces start where they act (weight at G, buoyancy at B, drag on the body). Physics must be right: streamlines never cross
  and crowd where the pipe narrows; Poiseuille profile is parabolic; Rutherford alphas are repelled (hyperbola-like paths
  bending away, a head-on one bounces back); photons strike the metal and electrons leave only above threshold;
  emission arrows point down, absorption up; Bohr radius ∝ n²/Z; water meniscus concave and rises, mercury convex and falls;
  terminal velocity is a constant non-zero speed with weight = buoyancy + drag.
- Every `explore` use must visibly change as x moves.

Never touch main or other branches, never open a pull request, never edit lessons or other templates.
When I say "next", do the next pending/fix row.
