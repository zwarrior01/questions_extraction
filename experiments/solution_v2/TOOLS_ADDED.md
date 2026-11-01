# Additions for review

Both registered tools live in `experiments/solution_v2/tools/visuals.js`. Load them after the existing figure/math packs. They return SVG as pure functions of parameters; no existing family is overwritten.

## v2_diagram

**Why:** existing figures expose drawing parts, but several parts group multiple physical quantities, and the samples' generic sketches do not always agree with their own physics. This small prototype makes each quantity an independent reciprocal-link target, uses fixed text slots and changes the diagram by teaching scene. It performs no answer arithmetic.

Parameters:

- `mode`: `vectors`, `match`, `range`, `compare`, `scalar`, `projectile`, `bomb`, `rain`, `incline`, or `run`.
- `quantities`: `{id, color}` entries; labels and reverse destinations are owned by the lesson.
- `pose`: a mode-specific scene selector; the match mode uses an angle in degrees.
- `at`: progress from 0 to 1, not elapsed physical seconds.
- `reveal`: show the final right-angle label for the vector example.
- `showVectors`: suppress answer arrows during the projectile Given/Find scenes.

Parts: `quantity-<id>` and `context`. All scene quantities retain stable target groups. Rendered text/geometry is held in those parts. The page adds keyboard semantics and invisible 24 px stroke targets without changing the pure renderer.

```js
QXFigures.render('v2_diagram', {
  mode: 'vectors', at: 0.5,
  quantities: [
    {id:'A', color:'#2F5BB7'},
    {id:'B', color:'#9B5D12'},
    {id:'theta', color:'#7546B8'}
  ]
}, {id:'try-vectors'});
```

Worth extracting later: stable quantity-to-part bindings and immutable poses. The current collection of chapter presets is a prototype, not a proposal to add a new one-off mode for every textbook question. A general version should compose the existing vector/projectile primitives through explicit semantic bindings.

## v2_atan

**Why:** `trig_value` intentionally supports exact special-angle readings. 4.24 needs a non-special inverse tangent, and passing a rounded intermediate would obscure the approximation. This tool retains an exact rational **squared run** as its input and clearly marks the final angle as approximate.

Parameters: positive `rise`, positive rational string `runSquared` (numerator/denominator), `at` from 0 to 4. Parts: `ratio`, `angle`, `result`. `compute` returns `run` and `angle` as numerical approximations. It is deliberately not advertised as exact arbitrary-angle arithmetic.

```js
QXFigures.render('v2_atan', {
  rise:1500, runSquared:'600000000/49', at:4
}, {id:'sight-angle'});
```

This is used only after the exact derivation establishes x² = 600000000/49 m². It returns 23.2029118038…°, shown as approximately 23.20°. The ray sweeps while the approximate reading appears.

## Adapters, not new calculation tools

The player remaps `formula_sub` colour slots to the lesson's quantity IDs and drives all existing tools through their own `animate.end`. Named derivation glyphs are coloured consistently; generic change highlighting is neutralized where it would conflict with quantity identity. No arithmetic engine is copied or rewritten. The file-local MathML writer in `frontend/solution_v2/math-text.js` is for the original question text, not for validating or calculating answers.

I ran Node rendering/validation checks, Python/SymPy physics checks and Chromium browser checks on the new tools. I did not run other browser engines or verify arbitrary user-authored presets; the checked sample domains are documented and the generic-library promotion remains a review decision.
