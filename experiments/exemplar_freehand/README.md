# NCERT Exemplar Physics XI — free-hand solution studio

**Scope:** *Units and Measurement*, questions **2.1–2.10 only**. Question text and answer choices originate from `experiments/exemplar_solutions/questions/units_and_measurement.json` on `claude/solution-studio` (the source file itself is not changed). Each directory `units_and_measurement/<question-number>/` contains exactly one standalone `index.html`.

**Design philosophy:** Every solution is a self-contained learning surface, not a procedure script or a slideshow. The printed question and four choices appear first; the core idea, numerical working, visual, and final answer remain on the same page. Interactions are local explorations of the concept, **not transitions between scripted steps**.

| Question | Teaching idea and interaction | Existing QX tool ideas reused (inlined/adapted, not imported) | New question-specific visuals |
|---|---|---|---|
| 2.1 | Tap each numeral in **0.06900** to distinguish position-holder zeros from measured trailing zeros. | Place-value/digit-grouping ideas in `figures-math.js`; none loaded at runtime. | Tap-to-inspect significant-digit strip. |
| 2.2 | Stack three decimals, show raw **663.821** versus the tenths-place report **663.8**. | `figures-sci.js` **decimal_column** layout and exact decimal alignment concept. | Two-state sum/report panel and limiting-place tiles. |
| 2.3 | Divide mass by a volume shown as a fill level, then distinguish numerical value from reporting precision. | `figures-math.js` **equation_steps** and the arithmetic conventions from `figures-sci.js`. | Interactive beaker with adjustable volume and recomputed density. |
| 2.4 | Contrast the two exact halfway cases under the nearest-even rounding convention. | `equation_steps` number-state idea; no runtime library. | Switchable pair of half-interval number lines and retained-digit spotlight. |
| 2.5 | Build an area and its first-order worst-case uncertainty from independently uncertain sides. | Physics dimensioned labels plus `equation_steps` style arithmetic. | Custom rectangle with exaggerated uncertainty edge bands. |
| 2.6 | Compare the dimension formulas of each of four proposed quantity pairs, with special focus on force vs force per length. | Physics figure-part/linked-caption principle from `figures.js` and `figures-phys.js`. | Rope-versus-liquid-interface SVG and selectable dimension comparison cards. |
| 2.7 | Show uncertainty in AB as the *sum of two contributions* and explore the uncertainty inputs. | `equation_steps` algebra and exact-decimal arithmetic patterns from `figures-sci.js`. | Two relative-contribution bars with independent uncertainty sliders. |
| 2.8 | See √(AB) as the side of a square of area AB; propagate both fractional errors with the ½ factor. | `figures-sci.js` **square_root** geometric interpretation and `equation_steps` exponent algebra. | Resizable equal-area rectangle and square linked to A and B sliders. |
| 2.9 | Compare reported precision in one unit, millimetres, rather than comparing equal-looking “5.00” text. | Unit conversion/scientific magnitude ideas from `figures-sci.js` **sci_notation**. | Selectable unit chips and logarithmically scaled reported-step bars. |
| 2.10 | Find the nearest measured value to the 5 cm reference, separating accuracy from decimal-place precision. | Concept of `figures-phys.js` **target_shots**, adapted from a 2-D target to a numeric reference. | Clickable measurement markers on a continuous number line. |

## Standalone runtime contract

- **No requests to a server:** no CDNs, external images, hosted fonts, fetched JSON, modules, framework imports, KaTeX loads, or cross-page assets.
- **All HTML, CSS, JavaScript and SVG are inline** in each page, with equivalent HTML/Unicode mathematical notation rather than needing KaTeX fonts.
- **Mobile:** fluid-width layouts, native touch controls, readable text at a 390 px viewport and below, SVG `viewBox` scaling.
- **Themes:** `prefers-color-scheme` initial selection, a manual light/dark toggle, and an optional localStorage preference; works even without storage.
- **Accessibility:** focus-visible outlines, real buttons and labelled sliders, status readouts, explicit units and textual explanations that do not depend on colour.

Because the deliverables must be fully standalone, existing QX tool concepts were *adapted/inlined* rather than importing the project's `figures-math.js`, `figures-sci.js`, `figures-phys.js`, or shared KaTeX runtime. This is a deliberate offline constraint, **not a claim that the original tool packages run inside these pages**.

## Correctness checkpoints

Numerical and dimensional assertions were executed in a script before the respective commits, including decimal integer-scaling checks where appropriate.

| Question | Answer | Verified working |
|---|---|---|
| 2.1 | B | Four significant digits: 6, 9, 0, 0. |
| 2.2 | C | 436.32 + 227.2 + 0.301 = 663.821 → **663.8** (tenths). |
| 2.3 | C | 4.237 / 2.5 = **1.6948** → **1.7 g cm⁻³** (two significant digits). |
| 2.4 | D | 2.745 → **2.74**, 2.735 → **2.74**, exact 5-ties to even. |
| 2.5 | A | 16.2 × 10.1 = **163.62 cm²** → 164; ΔA ≈ 10.1(0.1) + 16.2(0.1) = **2.63 cm²** → 3. |
| 2.6 | C | Force [M L T⁻²] differs from force/length [M T⁻²]; the other three pairs match. |
| 2.7 | A | AB = **0.25 m**; Δ(AB) ≈ 0.10(0.5) + 2.5(0.01) = **0.075 m** → 0.08. |
| 2.8 | D | √2 = **1.41421356 m**; fractional error = (0.2/1.0 + 0.2/2.0)/2 = **0.15**; absolute error ≈ **0.21213 m** → 0.2. |
| 2.9 | A | 0.01 mm = **0.01 mm**; 0.01 cm = **0.1 mm**; 0.01 m = **10 mm**; 0.01 km = **10,000 mm**. |
| 2.10 | A | Absolute deviations from 5 cm = **0.10, 0.195, 0.25, 0.40 cm** respectively. |

**Uncertainty convention for 2.5:** The supplied question does not independently specify instrument tolerances. The Exemplar's solution convention treats the reported tenths-place dimensions as ±0.1 cm each, and reports the first-order worst-case error to one significant digit. If instead a particular instrument had ±0.05 cm uncertainty, that would be a different measurement assumption. The drawing's orange bands are deliberately exaggerated.

**Error convention for 2.7–2.8:** These use textbook *maximum first-order propagated error*, not root-sum-square independent statistical uncertainty. Slider values in explorations need not match the original problem; the answer remains computed from the original printed values.

**What has not been claimed:** No automated browser screenshot, browser-engine interaction test or 390 px visual diff has been run as part of these script-level validations. Manual on-device review remains a useful final UI check.
