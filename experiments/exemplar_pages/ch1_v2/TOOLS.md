# Ch1 v2 — independent figure functions

All presentation functions are **new** and are defined inside `index.html` so the student page works offline. The function registry is `namedTools` and question-to-tool data is `visuals`. Every visual function accepts exactly **one plain JSON object**, returns a self-contained accessible SVG string, and uses `svgFrame`/`tx` for common low-level markup. This does **not** import or reuse the project's existing notes/pages/figure tools.

| Function | What it teaches | Example JSON input | Used for | Current limits |
|---|---|---|---|---|
| `digitSignificance(d)` | Highlights which digits count as significant | `{"digits":["0",".","0","6","9","0","0"]}` | 2.1 | Highlight boundary at fourth character is tuned to this number; generalize with an explicit mask |
| `additionColumns(d)` | Lays out a sum before precision rounding | `{"rows":["436.32","227.2","0.301"],"sum":"663.821"}` | 2.2 | Caption and final-rounding label are fixed; no column-by-column animation |
| `densityFraction(d)` | Labelled ratio with result | `{"label":"density","top":"4.237 g","bottom":"2.5 cm³","result":"1.7 g/cm³"}` | 2.3 | Not a division calculator; inputs are labels |
| `tiesToEven(d)` | Contrasts two halfway rounding cases | `{}` | 2.4 | Present examples fixed to source values |
| `rectangleArea(d)` | Shows measured sides and area concept | `{"top":"16.2 cm","side":"10.1 cm"}` | 2.5 | Schematic, not to scale; measurement uncertainty assumption must be disclosed |
| `dimensionCompare(d)` | Side-by-side dimensional formulas and exponent cancellation | `{"rows":[["quantity A","M L T⁻²"],["quantity B","M T⁻²"]]}` | 2.6, 2.12, 2.14, 2.15, 2.17, 2.39, 2.40 | Maximum 3 entries shown, truncates longer cases |
| `relativeError(d)` | Shows how percentage uncertainty contributions add | `{"rows":[["ΔA/A",20],["ΔB/B",10]],"final":"30%"}` | 2.7, 2.8, 2.38 | Bar width caps at 210px; percentages expected nonnegative, no propagated uncertainty calculator |
| `precisionRuler(d)` | Gives a visual anchor for resolution versus accuracy | `{"title":"Which is closest?","note":"0.01 mm is finest"}` | 2.9, 2.10, 2.35 | Ruler is a qualitative diagram, not a precise measurement display |
| `dimlessArgument(d)` | Demonstrates that sine's argument must be dimensionless | `{"argument":"ωt − kx","footer":"[ω]=T⁻¹" }` | 2.13, 2.23, 2.34 | Formula text only, no symbolic parser |
| `distanceScale(d)` | Connects apparent angle, size, and distance | `{"left":"Earth","right":"Moon","distance":"60 R","note":"angle ≈ size/distance"}` | 2.20, 2.25, 2.29, 2.43 | Diagram is schematic, not physically to scale |
| `vernierLeastCount(d)` | Shows two offset graduation sets | `{}` | 2.28 | Symbolic divisions; not a faithful 50-tick instrument |
| `arcSector(d)` | Links arc length, radius, and central angle | `{}` | 2.32 | Fixed π/6 example; geometric angles are illustrative |
| `solidAngleTile(d)` | Visualizes A/r² as a cone toward a patch | `{}` | 2.33 | Small-area, perpendicular, far-field approximation only |
| `orbitComparison(d)` | Relates orbital radius to period and surface gravity | `{}` | 2.41 | Circular schematic only; no orbital simulation or derivation of k |
| `dilutionSteps(d)` | Tracks two sequential dilutions | `{"titles":["1 in 20","1 in 20","1 in 400"]}` | 2.42 | Concentration labels only; no drop measurement interaction |
| `timeTravel(d)` | Illustrates distance divided by speed | `{"top":"distance / speed","bottom":"3.33 × 10¹⁶ s"}` | 2.27 | Schematic; ignores cosmological expansion |
| `unitBridge(d)` | Emphasizes changes of units and unit dimensions | `{"from":"SI","left":"N/m²","to":"CGS","right":"dyne/cm²","note":"×10"}` | 2.11, 2.36, 2.44 | Fixed conversion arrow is pictorial; values must come from the calculation |

## Nonvisual rendering helpers
`mathTex(tex)` renders a constrained subset of the original TeX offline (fractions, exponents, roots, Greek letters, and basic commands). `rich(text)` splits normal prose from inline `$…$` TeX. `plain(text)` renders worked-answer plain maths, `stepHTML(text)` converts the existing worked-solution headings, equation lines, and bullets to mobile-readable blocks. `oneCard(question,index)` assembles a full question from independent **source question data** and **worked-answer facts**. `filter()`, `go(index)`, and `setTheme(theme)` handle navigation; they are UI functions, not physics tools.

## Boundaries / future extraction
- The source question array and the answer facts are separately embedded JSON script tags (`sourceData` and `solutionData`), not interwoven with renderer/tool code.
- Move each pure SVG function into a shared library later without modifying the question or answer objects. Replace the fixed visual captions/example labels with explicit data fields before generalizing.
- This build deliberately avoids animations, an external TeX engine, network fonts, existing SadhanaPath figure tools, or external library dependencies. Some raw LaTeX commands beyond the documented subset may render as text.
- HTML itself is offline. Testing can optionally use external Playwright in a development environment; it is not a runtime dependency.

## Test and audit
`python3 verify_exact.py` independently checks central values, uncertainty propagation, rounding, unit conversion, dimensional exponents, and long-answer numerical results with Fraction/Decimal. `python3 browser_smoke.py` exercises 390 × 844 viewport, page/element overflow, console/page errors, search, jump, and theme when Playwright + Chromium are installed. See `disagreements.md` for all observed answer-key conflicts.
