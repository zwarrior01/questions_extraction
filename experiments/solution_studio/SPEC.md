# Solution Studio (v3): how to write a solution

Page: `frontend/solution_v3/index.html` (samples in `examples.js`). Fraction Lab: `frontend/solution_v3/lab.html`.
Engine: `frontend/shared/qxexpr.js` (plain-text maths → KaTeX, substitution, change marks, checks). KaTeX is vendored in `frontend/shared/vendor/katex/` (0.16.11).

## Checks (run both before publishing)
```
node experiments/solution_studio/test_qxexpr.js     # the maths language
node experiments/solution_studio/check_examples.js  # every sample: each line equals the line before, answer matches, figures valid, KaTeX renders
python3 experiments/solution_studio/bundle.py OUT    # flat folder for a claude.ai Artifact
```

## The maths language
| Write | You get |
|---|---|
| `(a+bc-c)/(cd-e)` | a stacked fraction; brackets around a whole top/bottom are dropped |
| `a/bc` · `1/2 mv^2` · `5/4 × 8/5` | a over bc · ½·mv² · two fractions times each other |
| `u^2 sin 2θ / g` | (u² sin 2θ) over g |
| `x^2` `10^-3` `x^{n+1}` `v_1` `v_max` `R₂` | powers and subscripts (unicode works too) |
| `√(b^2-4ac)` `|A|` `30°` `vec(F)` `cancel(m)` `A·B` | root, modulus, degrees, vector, struck-out, dot product |
| `9.8 "m s^-2"` | a unit (quotes = upright text; units are used by the check) |
| `frac(p, q)` or a line `{lhs, p, q}` | any p over any q |

Rule of thumb: no space binds tighter than `/`; a space or `×` ends a numerator or denominator.

## A solution
```js
{ id, subject, source, title, question: 'text with $maths$', options: [...], answer: 2,
  q: { theta_1: {name, value: '15°', part: 'path'}, R_2: {name, find: true, value: '100', unit: 'm'} },
  figure: {tool: 'projectile', params: {...}},          // any QXFigures tool; pinned
  steps: [
    {kind: 'given'}, {kind: 'find'},                     // built from q
    {kind: 'formula', title, math: ['R = u^2 sin 2θ / g'], say},
    {kind: 'work', title, lines: ['R_2 = 2 × R_1', {sub: ['R_1']}, '= 100 "m"'], fig: {light: ['others']}},
    {kind: 'text', title, points: [...], compare: {cols, rows}},   // theory
    {kind: 'answer', math: 'R_2 = 100 "m"', say: 'Option **C**.'} ] }
```
- A line starting with `=` or `≈` continues the chain; use `≈` after a rounded number (the check allows the rounding shown).
- `{sub: true}` puts in every known value; `{sub: ['theta_1']}` only those; `{sub: {V: '0.5 "L"'}}` a value written another way (checked to be equal).
- A `find` quantity's `value` is the expected answer: the build fails if the working does not reach it.
- What changed since the line before glows amber; values keep their quantity's colour; tapping a chip lights its symbols and figure part.

## Moves (automatic: write the next line, the engine finds what happened)
| From line → next line | What the student sees |
|---|---|
| `4 + 3 × 2 - 2` → `4 + 6 - 2` | `3 × 2` shrinks into `6` (amber), the rest keeps its colours |
| `22 - 7` → `15`, `8/4` → `2` | the old piece collapses into its result |
| `1/2` → `2/4` | `(1 × 2)/(2 × 2)` appears with the 2s in amber, then becomes `2/4` |
| `18/24` → `3/4` | `(3 × 6)/(4 × 6)` with the 6s struck out, then `3/4` |
| `10/12 + 3/12` → `(10 + 3)/12` | both numerators fly into one numerator; the shared 12 flies down, the other fades |
| `5/4 × 8/5` → `cancel(5)/4 × 8/cancel(5)` | the pair glows, then a red strike draws across each |
| `(5/4)/(5/8)` → `5/4 × 8/5` | the bottom fraction flies up and turns over |
| `3x + 7 = 22` → `3x = 22 - 7` | `+7` flies across "=" and lands as a red `−7` (a `−` term lands green `+`) |
| `3x = 15` → `x = 15/3` | the 3 flies under 15; `x/3 = 4` → `x = 4 × 3` brings it up |

Whole equations (`3x + 7 = 22`, then `3x = 22 - 7`, …) are checked once x is found: every line must be true for it.
Scrolling decides which line the reader has reached (110 px per line, reversible). Once reached, a line's moves play to the end on a clock (about 0.65 s), so a piece never freezes half way over another line. Maths tool pictures work the same way (120 px per move, about 0.7 s each).
Only one copy of a moving piece is ever on screen, and a morph's old piece sits in the line and closes up rather than being drawn over its result.
Reduced-motion settings show the final lines without movement.
