# Review of the attached question figures

Existing tools only: `graph`, `panels` containing two `graph` views, and `table`.
No new tool was required, no library file changed, and nothing was promoted.
The contact sheets were opened and inspected after the last figure changes at both 360 px and 720 px.
The six measurements in measurements.json contain zero errors and zero warnings.

| REVIEW.md criterion | A2.4: stopping-potential graph | E2.2: probability-density plots | E4.1: orbital occupancy |
|---|---|---|---|
| 1. Exactly the situation and parameters? | Yes: positive-slope line starts at a positive frequency intercept. | Yes: the same exact hydrogenic s-density function appears at both vertical scales. | Yes: two up arrows share one orbital, one occupies another, and the third is empty. |
| 2. Proportions and angles faithful? | Yes: straight-line geometry and intercept follow params. | Yes: both plots use the same horizontal scale; enlargement is exactly 30-fold vertically. | Yes: equal orbitals have equal cell widths. |
| 3. Changes shown and labelled? | Yes: static graph; no before/after change is part of this question. | Yes: scale change is labelled; the clipped upper part is stated explicitly. | Yes: static proposed arrangement; no state change is claimed. |
| 4. Teacher would draw it this way? | Yes. | Yes: full curve plus an enlargement exposes the small outer maximum without distorting the full plot. | Yes: each labelled column represents a box/orbital; deliberately invalid filling is the given problem. |
| 5. Phone labels readable and beside their objects? | Yes. | Yes. | Yes. |
| 6. No overlapping labels or lines through labels? | Yes: the intercept label was moved below the axis. | Yes. | Yes. |
| 7. No important clipping or cramped content? | Yes. | Yes: only the explicitly announced upper part of the enlarged curve is clipped. | Yes. |
| 8. Only givens, no worked-out answer? | Yes: no threshold wavelength, work function or answer expression appears. | Yes: no orbital name, n, l or node-count annotation is shown. | Yes: the arrangement is shown without marking its violated rules. |
| 9. Symbols-only values appropriate? | Yes: schematic axes and a symbolic intercept. | Yes: distance ticks and the stated enlargement are input scales, not solved quantities; density is in arbitrary units. | Yes: orbital names and electron arrows only. |
| 10. Nothing points to the correct response? | Yes: the graph supplies evidence for interpretation, without an answer cue. | Yes: the curve supplies the evidence to be interpreted; the orbital identity is absent. | Yes: no correctness marker or rule name appears. |
| 11. Library style? | Yes: existing graph styling and local handwriting fonts. | Yes: existing graph and panels styling. | Yes: existing table styling and handwriting. |
| 12. Calm and balanced composition? | Yes. | Yes: the enlargement has its own caption and enough space. | Yes: three clear equal columns. |
| 13. Relevant cases hold? | Yes: both display widths inspected. | Yes: both widths and both scales inspected. | Yes: both widths inspected. |
| 14. Covers the specified situation? | Yes. | Yes. | Yes. |

Verdict: all three figures OK for their attached questions.

Kit requests: none; reusable tools already cover the situations.

Figkit issues: its stock browser harness does not initialise QXFigures.chem with elements.json, and omits figures.css, which supplies generic graph axis/curve strokes. This caused a browser-only “element data not loaded” failure and missing axis strokes during the initial preview, while the factory's Node validator passed. inspect_figures.py loads the existing CSS and initialises the existing data before invoking the unchanged figkit measurements. No factory or figkit source was modified.

The orbital_boxes puzzle additionally drew unrelated empty shells and interactive instruction text, some too small on a phone. The final question uses a simple table of the specified orbital occupancies, eliminating those ambiguities without changing a library tool.
