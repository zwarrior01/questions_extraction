**Final chapter notes · run 14d8db75af674b4fa236d358e283b9a7**

The six requested HTML files are written in this folder. Each is standalone, with inline CSS, SVG and JavaScript; there are no font, image, stylesheet or script downloads. Start at [01-introduction.html](01-introduction.html). The source inputs are unchanged.

**What came from each maker — one line per section**

- **8.1:** Guided 01 supplies the before/load/after decision, spring-back task and nonlinear readings; Sol 01 supplies rigid-body/restoring-force definitions and three separate tests; ChatGPT 01 supplies the classification route; Ours `ep-p3`/`blk-lat` becomes a static bond model with qualified recovery.
- **8.2:** Guided 02 supplies force → face → original dimension, gauge subtraction, shear and pressure tasks; ChatGPT 02 supplies the imaginary cut and no-factor-of-three warning; Sol 02 supplies conversions and tangential inclined stress; Ours’ loading modes become separate, readable static figures.
- **8.3:** Guided 03 supplies readings → graph → rise/run and cutting comparisons; Sol 03 supplies the empirical range and restoring-force sign; ChatGPT 03 supplies the changing-ratio test; Ours `hk-der` supplies the wire-as-spring derivation, rewritten with kₛ.
- **8.4:** Sol 04 supplies engineering axes, unloading and the linear-to-limit caveat; Guided 04 supplies calibrated percent, limiting extension and residual-strain tasks; ChatGPT 04 supplies independent slope/peak ranking; Ours’ specimen/unloading coupling becomes a small toggle with a complete static fallback.
- **8.5:** Guided 05 supplies the reused-wire core, loaded joint and energy progression; ChatGPT 05 supplies the response map and compact identities; Sol 05 supplies all eleven named advanced methods; Ours supplies loaded-face, area, lateral-response and energy-area ideas, rebuilt with consistent models and signs.
- **8.6:** Guided 06 supplies load → area → limit, strands, hollow posts, beam rotation and gravity scaling; Sol 06 supplies support assumptions, actual I and stability distinctions; ChatGPT 06 supplies the design route; Ours’ beam flip and section comparison become a bounded control and a quantified static comparison.

All prose and graphics were assembled afresh. The judgment’s explicitly requested calibration examples are retained, including 11→3 mm, the 125 GPa wire, the 120 GPa curve calculations, the core 25 N wire, and the specified application tasks. Additional examples and transfer tasks use fresh datasets. The 4% uncertainty, 8 kN thermal force and 0.170 mm self-weight results are retained with new input datasets. Bank numbers occur in the audit script, not as copied worked examples in the notes.

All **46 original app concept block IDs** remain as deep-link aliases at their revised explanations, with an accessible concept index. No app-specific animation engine is needed to understand the core route.

**Corrections to E01–E24**

| Error | Delivered correction |
|---|---|
| E01 | Inclined cut and its normal are perpendicular in final drawing coordinates; no unequal-axis transformation is used. The actual SVG coordinates and uniformly scaled coordinates are checked. |
| E02 | The nonlinear Hooke-page model retraces one loading path on return; no energy-producing loop. |
| E03 | The elastomer plot also uses a single reversible trace, generated from σ/MPa = 4ε + 8ε³. Real dissipative hysteresis is distinguished in text. |
| E04 | CP uses the specified 120 GPa unloading modulus and is parallel to OA; P is the computed zero-stress intercept. |
| E05 | Metal-model strain strictly increases through fracture; D is the numerical maximum, E is later and lower. |
| E06 | Gas paths are sampled from pVⁿ = constant, with n = 1 and 1.4, through the same state; decreasing pressure and positive second differences are tested. |
| E07 | The one-third-length force–extension line has exactly three times the slope; the stress–strain lines coincide. |
| E08 | Material comparisons specify equal stress, equal strain or identical geometry under equal force. |
| E09 | Bond recovery is limited to sufficiently small, recoverable distortion. |
| E10 | Hydraulic recovery requires the elastic regime; volume-only shape preservation additionally assumes isotropy. |
| E11 | Linear predictions require a stated proportional range; a small strain number alone supplies no limit. |
| E12 | Ductility is defined by plastic strain before fracture, independently of D–E spacing, stiffness and peak stress. |
| E13 | One constant modulus does not cover an entire nonlinear large-strain curve; a small local linear interval remains possible. |
| E14 | Shear area is the face **on which** the tangential force acts, parallel to that face. The top face is highlighted. |
| E15 | The unsafe G≈Y/3 rule is replaced by Y=2G(1+ν), the full isotropic identities and their stability bounds. |
| E16 | Compressive ΔV is negative; positive fractional loss q is explicitly defined separately. |
| E17 | Lateral strain is signed; a positive diameter decrease is separately named. |
| E18 | The area control operates at 25–100 MPa below its specimen’s stated 150 MPa proportional limit. Drawing thickness, extension, labels and readout share its model. No linear result is extrapolated into a yielded/fractured state. |
| E19 | Moduli are compared at fixed temperature and material state; heating, treatment, impurity effects and spring-balance recalibration are taught. |
| E20 | The cable’s specified 180 MPa-yield grade is explicitly distinct from the 250 MPa reference steel. No false table citation remains. |
| E21 | The I-section comparison states its fixed outer dimensions: 32.5% metal and 62.03% I relative to the full rectangle. Removed material does reduce absolute stiffness/section modulus; no “no strength loss” claim remains. |
| E22 | Figures use 300-unit widths and 15-unit labels, giving at least 14.8 px in the narrowest calculated 296 px diagram slot. Pango glyph-bound checks and SVG renders find no clipping. Full browser verification remains uncompleted, as explained below. |
| E23 | Plots are stacked; fibres, I-section and inverse-cube graph are separate. Table headers have minimum widths and local scrolling. SVG text-overlap checks pass. |
| E24 | Width constraints, wrapping, contained table overflow and progressive disclosure replace the old long app layout. Actual browser scrollWidth/clientWidth acceptance is **unverified**, not claimed fixed by a screenshot. |

Additional corrections: F denotes axial force/tension and T torque; a separate 2.4 mm Poisson specimen is not assigned the core wire’s 0.50 mm² area; the tie’s given linear-to-limit test is explicitly distinct from the illustrative metal loading path. The falling-string Exemplar distinguishes taut-interval SHM from the full slack/taut motion. Safe radius specifications round upward. Thermal joint movements have opposite signs and sum to zero. The finite-step density approximation is distinguished from a constant differential-B exponential law.

**Exemplar selection**

There are **23 solved boxes, 21 distinct NCERT problems**, distributed 3 / 3 / 3 / 3 / 8 / 3. Numbers use the older Exemplar chapter numbering, **9.x**, although the current chapter here is 8. Each box restates the problem, retains its numerical data/options where relevant, names the key idea and develops the solution. Repeated 9.14 and 9.17 deliberately revisit material slope and ideal rigidity on the curve page; no invented exercise was given a genuine Exemplar number.

The original NCERT publication was checked through a [reproduction of the NCERT chapter PDF](https://www.faces.org.in/StudyMaterial/xi-chapter-9.pdf) and the [IIT Kanpur SATHEE transcription](https://sathee.iitk.ac.in/hi/ncert-books/neet-ncert-exemplar/ncert_p11_exemplar/chapter9_mechanical_properties_of_solids/). The [official NCERT PDF address](https://ncert.nic.in/pdf/publication/exemplarproblem/classXI/physics/keep309.pdf) is linked in each page; direct fetching of that address timed out here. Solutions were independently derived, rather than accepted solely from an answer key. No inaccessible Exemplar graph was needed for the chosen problems.

**Completed checks and evidence**

- **162 arithmetic assertions** recompute the notes’ worked results, intermediate values and numerical quiz results. Further checks cover elastic identities, bounds, force–extension slope ratios, tree moments and the falling-string solution.
- All six files pass both strict tag-nesting checks and **libgumbo HTML5 parsing with zero errors**. All **28 inline SVGs** parse as XML. IDs, local links, previous/next targets, detail-summary ordering, required classes and file sizes are checked.
- The actual metal/gas SVG path coordinates are compared with their underlying data. Checks establish landmark membership, maximum engineering stress at D, increasing strain, correct unloading slope/intercept, gas curvature, perpendicularity and passive energy accounting.
- **56 checks of the exact delivered inline scripts** pass against a minimal DOM model: theme overrides, direct method opening, all area endpoints, both unloading states and both beam orientations. These are state/logic checks, not a browser rendering substitute.
- Pango/Noto Sans checks find no text-to-text overlap or out-of-bounds SVG labels. **112 standalone SVG raster previews** were generated with librsvg/Cairo: all 28 figures at 296/300 px in light/dark palettes. Representative figures were visually inspected and labels moved away from traces/reference lines where necessary. These are **figure previews, not screenshots of HTML pages**.

| Page | Bytes | Tables | Flows | Exemplar boxes | SVGs | Core words* |
|---|---:|---:|---:|---:|---:|---:|
| 01 Introduction | 20,793 | 2 | 1 | 3 | 2 | 521 |
| 02 Stress and strain | 28,039 | 1 | 1 | 3 | 5 | 826 |
| 03 Hooke’s law | 27,455 | 2 | 1 | 3 | 4 | 631 |
| 04 Stress–strain curve | 38,115 | 1 | 1 | 3 | 5 | 822 |
| 05 Elastic moduli | 62,701 | 3 | 1 | 8 | 6 | 1,415 |
| 06 Applications | 38,800 | 2 | 1 | 3 | 6 | 1,051 |

*Static text count excludes navigation, SVG labels, footer and all details/reveals; it includes captions and visible reference/quick-check headings. Exact final figures are in [static-results.json](validation/static-results.json). All pages are comfortably below 400 KB. Body text is 17 px, table/caption text 16 px; utility text is smaller. Light/dark CSS and explicit theme overrides are included.

**Question-bank audit**

The input contains **161 questions**, distributed **6 / 11 / 2 / 12 / 116 / 14**. Every item has a section-local method route in [question-audit.json](validation/question-audit.json). No uncovered conceptual family was identified in the editorial audit. **88 numerical items** were independently recomputed at the supplied answer precision; remaining items received conceptual/symbolic review. This is method coverage, not a measured student success rate.

The judge’s **30 primary tasks** were revisited against their assigned final section, including H1–H3: 54 MPa; unchanged Y with 100 kN/m and 0.40 mm; nonlinear elastic recovery with 12/9 GPa ratios. The primary set has 29 executable text/supplement tasks and one conditional graphical task, QSOB_Q059. The additional 8.5 probes also match: uncertainty 0.066; junction twist 0.20/π rad; two-rod thermal force about 7.78 kN; self-weight total 0.28 mm; equal-force energy-density ratio 16. Changed-data and changed-constraint practice remains beside each advanced method.

**Uncertainties and acceptance limits**

1. **Browser rendering is unverified.** Installed Chromium binaries exit before page load because this environment denies required `shutdown`/`setsockopt` calls (`Operation not permitted`). The harness [validate_browser.cjs](validate_browser.cjs) is ready to check 360/390 px, light/dark, default/expanded layouts and controls, but produced no page captures here. Therefore page-level overflow, browser-specific glyph fallback, touch/keyboard behavior in a real browser, and actual phone scroll burden cannot be certified. CSS inspection, SVG rasterization and DOM-model tests are the completed substitutes, with the limitations above.
2. **Original bank graphics remain missing.** QSOB_Q057, QSOB_Q058, QSOL_Q021, QSOB_Q064 and QSOL_Q026 need their original figures for a complete item-level answer verification. QSOB_Q059 and QSOL_Q022 are assessed only conditional on the standard labelled school schematic. New teaching figures are not represented as restored source graphics. QSOL_Q020 supplies enough numerical coordinates in its text to be executable without its image.
3. QSOB_Q060’s numerical limit calculation assumes linearity to the elastic limit; the final notes state that condition. QSOB_Q107’s positive bank answer is a compression magnitude; the notes use negative signed axial strain.
4. Exemplar 9.3 is the ordinary-metal qualitative heating trend, not a universal temperature-doubling law. Exemplar 9.4 separates whole-spring longitudinal extension from dominant local torsional shear. Exemplar 9.20 is an ideal restrained, straight, linear rod calculation; its force is compressive despite the source’s word “tension.”
5. No `guide/` files or queue were supplied. The current request and judgment’s precise specification governed this six-page delivery; no queue or repository metadata was changed.

To reproduce the completed checks:

```sh
python3 build_notes.py
python3 validate_notes.py
node validate_controls.cjs
python3 audit_questions.py
```

The page generator, calculation ledger, plot-model data and validation scripts are retained for review. The notes themselves do not depend on these support files.
