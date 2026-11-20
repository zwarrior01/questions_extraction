# Release check

Run id: `32cc2516c5534ee392c3bee1ffadd29d`

## Verdicts

| Chapter | Verdict | Reason |
|---|---|---|
| Mechanical Properties of Solids — 6 pages and `questions/*.json` | **NOT READY** | Seven standalone questions lack their required graphs. Two further questions omit a response-law condition needed to obtain their keyed answer. |
| System of Particles and Rotational Motion — 9 pages | **NOT READY** | The final revision table drops the uniform-mass condition for standard moments of inertia. The checked calculations and SVG geometry otherwise passed. |

Scope: all 15 HTML pages, 54 inline SVGs, and all 161 question records. Verdicts concern the supplied release files; there are no accompanying question-image files or image/figure-reference fields in the JSON records. A graph described only in a hidden solution does not make the question self-contained.

## Blocking issues

### S1. Missing question graphs — solids pages 4 and 5 question banks

Each entry below requires its own graph or equivalent data in its **statement**. None of these seven records includes either. The HTML teaching diagrams are not associated with the individual question records; in particular, there is no K/M plot or four-wire plot in the supplied HTML. The keys cannot be independently established from these statements.

| Page / file | Question and exact quote | Fix |
|---|---|---|
| Page 4; `questions/t04-8-4-stress-strain-curve.json` | `QSOB_Q057`: “Young’s modulus of the material whose stress–strain graph is shown is” | Attach the calibrated graph, or add to the statement that the linear elastic line passes through the origin and `(strain 0.10%, stress 80 MPa)`. Then `Y = 80×10⁶/0.001 = 8×10¹⁰ Pa`, matching the key. Those coordinates currently appear only in the solution. |
| Page 4; same file | `QSOB_Q058`: “The stress–strain curves of materials K and M are shown. Which statement about their Young’s moduli and ultimate tensile stresses is correct?” | Include the K/M graph on common calibrated axes, with identifiable initial slopes and maxima. To retain the present key, K must have both the greater initial slope and the greater maximum stress. Do not substitute the page’s P/Q graph: that graph has the opposite ordering of slope and maximum. |
| Page 4; same file | `QSOB_Q059`: “For the stress–strain curve shown, which statement is incorrect?” | Include the lettered metal curve, explicitly showing OA proportional, recovery through B, D as maximum engineering stress, and later fracture E below D. The keyed false statement about E exceeding D then follows. |
| Page 4; same file | `QSOL_Q021`: “The two tensile stress–strain curves are drawn on common axes with the same scales. The ends of the curves represent fracture.” | Attach the P/Q graph. The page’s `rank-materials` figure supplies suitable data: initial slopes P = 150 GPa and Q = 75 GPa; maxima P = 180 MPa and Q = 240 MPa. Alternatively put those measurements in the statement. These establish the existing key. |
| Page 4; same file | `QSOL_Q022`: “For the schematic metal stress–strain curve, identify in order the proportional limit, yield point, ultimate tensile strength point and fracture point. Use the lettered landmarks on the graph.” | Attach the actual lettered curve, such as the page’s `metal-curve` schematic. Without it, the letters A–E have no definition. The existing A → B → D → E key is consistent with that supplied schematic. |
| Page 5; `questions/t05-8-5-elastic-moduli.json` | `QSOB_Q064`: “The force–extension graphs shown are for four wires A, B, C and D of the same material and length. Which wire has the smallest diameter?” | Attach the four-wire F–x plot or supply its four slopes in the statement. For the current key “Wire B”, B must have the smallest slope, because `F/x = YA/L` and `A ∝ d²`. |
| Page 5; same file | `QSOL_Q026`: “The force F against extension x graphs represent four wires with the same material and natural length, each in the linear elastic regime. Which wire has the smallest cross-sectional area?” | Include a labelled P/Q/R/S plot or its four slopes. To retain “Wire S”, S must have the smallest F–x slope. |

`QSOL_Q020` is **not** affected: although it mentions a graph, its statement already supplies the coordinates needed to compute its answer.

### S2. Elastic limit does not establish linearity up to that limit

**Page 4 question bank:** `questions/t04-8-4-stress-strain-curve.json`, `QSOB_Q060`.

> An alloy wire is $65\,\text{cm}$ long. Its elastic limit is $1.8 \times 10^{8}\,\text{Pa}$ and Young’s modulus $9.0 \times 10^{10}\,\text{Pa}$. What is the greatest extension without permanent deformation?

The key is **1.3 mm**, calculated using `εlimit = σlimit/Y`. That requires the stress–strain law to remain linear up to the elastic limit. The chapter correctly teaches that a recoverable nonlinear interval can exist between proportional and elastic limits, so the omitted condition matters here.

**Code counterexample:** with the same initial modulus, a recoverable law `σ = 9×10¹⁰ ε + 9×10¹³ ε²` reaches the stated `180 MPa` at `ε = 0.001`, giving **0.65 mm**, rather than 1.3 mm. Both initial modulus and limiting stress are unchanged.

**Fix:** add “Assume the stress–strain relation is linear up to the elastic limit.” Retain **1.3 mm**. The parallel question `QSOL_Q023` already includes this condition.

### S3. An endpoint force and extension do not determine stored energy

**Page 5 question bank:** `questions/t05-8-5-elastic-moduli.json`, `QSOB_Q097`.

> A wire is slowly stretched from its natural length. The force reaches $75\,\text{N}$ when the extension is $0.12\,\text{cm}$. What elastic energy is stored in the wire?

The key **0.045 J** assumes a straight force–extension line through the origin. “Slowly” does not establish that law.

**Code counterexample:** put `x₀ = 0.0012 m`. Both `F(x) = 75(x/x₀)` and `F(x) = 75(x/x₀)²` reach the stated endpoint and can describe reversible elastic loading. Their integrals are respectively **0.045 J** and **0.030 J**. Thus the statement does not select one answer.

**Fix:** add “The wire obeys Hooke’s law throughout the stretching.” Retain **0.045 J**. `QSOL_Q037` already states the corresponding assumption.

### R1. Revision table drops the uniform-mass condition

**Rotation page 9:** `rotation/09-revision-sheet.html`, section `#standards`, lines 154–163.

Exact table entries include:

- “Disc / solid cylinder” — “central symmetry axis” — “½MR²”.
- “Solid sphere” — “diameter” — “⅖MR²”.
- “Thin rod” — “transverse through centre” — “Mℓ²/12”.

The recap labels these simply as “Body / theorem”; it omits the **uniform mass distribution** condition that page 6 explicitly preserves in its “Uniform body” table heading. These results are not determined by shape, total mass and outer dimensions alone.

**Code counterexample:** a disc with surface density proportional to `r²` still has a central symmetry axis, but integration gives

`I/(MR²) = [∫₀¹ r⁵ dr]/[∫₀¹ r³ dr] = 2/3`, not `1/2`.

A symmetric thin rod with linear density proportional to `x²`, over `−L/2 ≤ x ≤ L/2`, similarly gives `I/(ML²) = 3/20`, not `1/12`.

**Fix:** change the body heading to **“Uniform body / theorem”**, or state immediately above the table: **“The standard body formulas below assume uniform mass distribution.”** Keep the existing axis and theorem conditions.

## Minor issues — separate from release blockers

- **Solids page 6 question bank, `QSOB_Q107`:** the question asks for “longitudinal compressive strain” while the key is positive `5.12×10⁻⁵`. The computed magnitude is correct; signed strain is `−5.12×10⁻⁵`. Ask explicitly for the **magnitude**, consistent with `QSOL_Q045`, to avoid ambiguity with the notes’ signed convention.
- **Solids page 5 question bank, `QSOB_Q078`, explanation:** “The rod widens sideways, so its transverse strain is positive” assumes positive Poisson ratio. Add “For an ordinary positive-ν material”. The keyed general formula `ν = −εt/εl` is correct, including for auxetic materials.

## Recomputed evidence

The companion `release_check_calculations.py` runs with Python 3’s standard library from this directory:

```sh
python3 release_check_calculations.py
```

It reads the actual JSON and SVG coordinates, recalculates 87 numerical question results, checks key membership in options for all 161 records, and evaluates the geometry and counterexamples above. Numerical keys agree to their displayed precision **under their intended response laws**; the blockers above concern missing inputs/conditions rather than a demonstrated arithmetic key error.

| Check | Recomputed result |
|---|---|
| Solids inclined face: normalized dot product of drawn cut and normal | `−2.14×10⁻⁶`, consistent with perpendicularity within coordinate rounding; normal angle is 30°. |
| Solids nonlinear elastic and elastomer paths | Every plotted vertex agrees with the stated square-root/cubic law within `7×10⁻⁶ MPa`. |
| Solids gas-process paths | Vertex errors below `0.00033 kPa`; both decrease and are convex in physical p–V coordinates. |
| Solids metal curve | Actual maximum at `(0.70%, 230 MPa)`; unloading joins `(0.30%, 0)` to `(0.45%, 180 MPa)` with 120 GPa slope. |
| Solids beam and inverse-depth paths | Match the central-point-load deflection shape and `d⁻³` law; reference sag `0.20 mm`. |
| Solids bending fibres / I-section | Arc lengths increase upper → neutral → lower; metal-area ratio `0.325`, bending-inertia ratio `0.6203125`. |
| Rotation CM figures | Skater CM x-coordinate remains 240; boat/passenger CM remains 222.5; disc-cutout CM and sand CM match the stated mass-weighted positions. |
| Rotation directions and perpendiculars | All annotated circular-arc endpoints and SVG sweep directions agree; torque/puck/impact lever arms are perpendicular to their lines of action. |
| Rotation ladder | Drawn 2.4:3.2 geometry and midpoint CM agree; wall normal `90 N`, minimum friction coefficient `0.375`. |
| Rotation cube initial tipping | Independent force, torque and contact equations give `N=(F+2mg)/5`, `α=6(2F−mg)/(5ma)`; for `F=2mg`, `N=0.8mg`, `α=3.6g/a`. |
| Rotation kinematics / drum / massive pulley | Net angle `12 rad`, travelled angle `20 rad`; drum `a=4 m/s²`, `T=12 N`; pulley `a=10/3 m/s²`, tensions `20 N`, `40/3 N`. |
| Rotation cutout / impact / rolling | Remaining-CM inertia `0.481770833 kg m²`; impact final `ω=1 rad/s`, loss `4.8 J`; incline rolling threshold `μs=0.19245009`. |

No further release-blocking physics, arithmetic, answer-key or figure contradiction was found in the supplied files.
