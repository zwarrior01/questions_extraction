# Units & Measurement — complete visual pass

Branch: `gpt/exemplar-ch1-visual-complete`
Page: `experiments/exemplar_pages/ch1_v2/index.html`

## Result
- All **44 original questions**, in book order 2.1–2.44, are embedded in the independent, offline HTML page.
- All **44 questions have a generated accessible SVG**, mapped to **30 independent visual functions**; none render the empty visual fallback.
- Added diagrams for the ten previously unillustrated questions: **2.16, 2.18, 2.19, 2.21, 2.22, 2.24, 2.26, 2.30, 2.31, and 2.37**.
- Improved question-specific visuals for **2.13 (dimensionless arguments and notation ambiguity), 2.20 (atom/nucleus scale), 2.41 (correct orbit-period relation), and 2.43 (star vs Mars resolution)**.
- Added **Quick view / Show full steps**. Default remains detailed; quick view shows question, key idea, SVG and result while hiding lengthy worked steps and side panels.
- Existing wording, options, answer baseline, search, section filters, theme control and question jump list are retained.
- Existing answer-key disagreements remain visible and were **not silently resolved**.

## Validation performed
- Parsed embedded source arrays: **44 questions**; **44 answer records**.
- Checked question numbers contiguous from 2.1 to 2.44.
- Compiled the page's JavaScript successfully.
- Invoked all 44 SVG renderers in a JavaScript sandbox; verified their self-contained `<svg>` output, `viewBox`, accessible `aria-label`, and visible text annotations.
- Found zero missing renderer keys and zero generation exceptions.
- Question types in the stored source: {"mcq":13,"mcq_multi":6,"short":13,"numerical":8,"long":4}.

**Limitations:** This pass did not rerun Chromium browser automation or visual screenshot reviews after modification. Generated diagrams are explanatory schematics; they are not all to physical scale. For any production integration, test at 320px/390px mobile widths and confirm actual formula rendering.

## Scientific caveats to disclose to students
- 2.13: If the printed symbol is velocity `v`, option (b) is also dimensionally invalid; if it is frequency `ν`, option (b) is valid.
- 2.15: Angular impulse (b) has the same dimensions as Planck constant, in addition to angular momentum (d).
- 2.16: Electron or proton mass also works as a third independent dimension along with `h,c`, as does `G`.
- 2.44: Coarse constants printed in the question produce 939.375 MeV, versus the intended 931.5 MeV from more accurate constants.
- 2.5: `±0.1 cm` uncertainty for each side is assumed rather than stated.
- 2.35: Precision/repeatability is not the same as externally verified accuracy.
- 2.43: Mars angular diameter uses approximate astronomical constants not explicitly provided.

## Open
Open the `index.html` file in any modern browser, or save GitHub's Raw view as an HTML file and open it locally. It uses no CDN or external JavaScript. This work is on a separate branch; it does not change production `main`.
