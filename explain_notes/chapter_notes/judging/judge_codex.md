# Mechanical Properties of Solids — student-side judgment

Run id: **7f8c7f41eb8c4e6bac36484b7f015c06**

**Overall: Sol first, ChatGPT second, Guided third, Ours fourth.** Sol is the most useful reference for Ravi and the most complete source of worked methods. Guided has the strongest compact teaching structure, but its incorrect graphs prevent it winning this delivery. None should be published unchanged.

## Basis and limits

I read all 24 section pages, all 161 supplied question stems/options, the answer explanations where needed, the HTML/SVG sources, and all 21 supplied phone captures, including crops through the longer pages. Scores follow RUBRIC.md's eight criteria, equally weighted, 1–5. They assess the delivered notes, without an originality penalty for ChatGPT having seen Sol.

The students are **Asha**, encountering the chapter for the first time on a phone at night, and **Ravi**, a strong JEE Main student revising and transferring methods. Familiar algebra, geometry and earlier mechanics are allowed; missing solids concepts cannot be supplied from another maker or another section. A worked formula is not automatically a usable method for Asha.

Important limitations:

- The question files contain **6, 11, 2, 12, 116 and 14 questions**, respectively: 161, not approximately 180. Section 8.3 cannot supply five distinct questions. I use its two questions plus three explicitly invented transfer checks. There are 30 primary tasks: 27 supplied questions and three supplements.
- Several question stems refer to graphs that are absent from the JSON. I do not pretend to have seen them. The selected 8.4 QSOB_Q059 is marked `*`: its method is assessed using the standard O–A–B–C–D–E schematic described in its supplied explanation. This is conditional method coverage, not a fully executable graphical question. The other 26 selected source questions are usable from their text.
- Ours is assessed as app content, not penalised for being JSON. Its figures, sliders, quizzes and concept links receive credit where described or visible. Only 8.2, 8.4 and 8.5 have screenshots; visual/phone scores for 8.1, 8.3 and 8.6 are provisional. No renderer code or live app session was supplied, so animation trajectories and tap/slider behaviour are not verified.
- I recomputed **223 numerical checks**: 204 checks of note calculations/intermediate results and 19 checks of question-bank answers. All pass at their printed precision. This does **not** certify the physical assumptions: several correct calculations use inadequate assumptions or contradict other content. I separately checked symbolic formulas, signs, SVG geometry and quiz answers. No reversed HTML answer or incorrect JSON answer index was found; defective quiz premises/explanations are identified below.
- The supplied screenshots show light mode. HTML theme CSS was inspected, but dark mode and 360 px layouts were not live-tested. `stats.csv`'s `math=0` is not a defect: these HTML pages render their mathematics directly without KaTeX.

Table headings: **FU** first understanding; **Pic** pictures that teach; **Mis** misconceptions; **PS** problem solving; **Exam** exam readiness; **Cor** correctness; **Phone** phone reading; **Cov** coverage. Every score has its own evidence in its cell. Error identifiers refer to the audit below.

Test cells show **Asha / Ravi**: `Y` sufficient; `△` possible with an inference or independent synthesis the page does not adequately scaffold; `N` missing essential information. Text after each verdict identifies the taught route or the missing step. These are reasoned predictions, not measured student outcomes. Sample pass counts are not whole-bank accuracy estimates.

## 8.1 Introduction

| Maker | FU | Pic | Mis | PS | Exam | Cor | Phone | Cov | /40 |
|---|---|---|---|---|---|---|---|---|---|
| ChatGPT | **5** — Defines deformation before classifying recovery. | **2** — Before/load/after works, but 760-unit drawings shrink labels to roughly 6 px. | **5** — Explicitly separates recovery, proportionality, bulk response and fatigue. | **4** — Three-step decision method; mostly explanation rather than transfer practice. | **4** — Four answered conceptual checks and a usable recap. | **5** — Recovery, nonlinear elasticity and fatigue claims are sound. | **4** — Clear 891-word page, with some repetitive cards. | **5** — Covers all six supplied question variants and engineering motivation. | **34** |
| Guided | **4** — Evidence-first strip task works; “member” and “geometry” are unnecessarily formal opening words. | **4** — Revealed unloaded states and permanent offset teach an observation; labels still need enlargement. | **5** — “It bent, so it must be plastic” is tested and resolved. | **5** — Spring-back subtraction, nonproportional data and fatigue exposure require different decisions. | **4** — Exit checks have reasons; formal definition/recap could be easier to locate. | **5** — 8 mm recovery and 5,760 cycles are correct; cycle count is not misused as life. | **4** — 639 visible words, 5,706 px; long title and closed key reveal add friction. | **5** — All supplied introduction concepts, including independent volume response and fatigue. | **36** |
| Sol | **5** — Starts with real solids and explains restoring forces plainly. | **4** — Tall spring/clay before/load/after drawing remains legible. | **5** — Three tests distinguish recovery, stiffness and failure. | **4** — Good conceptual reasoning; fewer active transfer tasks than Guided. | **4** — Three reasoned checks and a clear final retrieval instruction. | **5** — Correct material/object distinctions and cyclic-loading caution. | **4** — 667 words and section links; navigation delays the first teaching block. | **5** — Covers every supplied introduction question type. | **36** |
| Ours | **4** — Spring/putty plus spring-like bonds give an accessible start. | **3** — Comparison and lattice animations are promising; no supplied capture verifies this page. | **3** — Steel/rubber trap is present; independent bulk response and fatigue are absent. | **2** — Checks mostly identify definitions; two important question families lack teaching. | **3** — Definitions and recap help, but do not cover the bank's engineering traps. | **3** — “Same load” confounds geometry; hard pulling is not guaranteed recoverable (E08–E09). | **3** — Core/more layers may help; no capture permits a firm phone judgment. | **2** — No fatigue or shape-versus-bulk reasoning. | **23** |

### Can they solve it?

| Supplied question and correct result | ChatGPT | Guided | Sol | Ours |
|---|---|---|---|---|
| **QSOL_Q002:** first strip recovers, second retains bend → elastic / plastic. | Y/Y — Classify after release. | Y/Y — Exact observation task is taught. | Y/Y — Before/after comparison supplies criterion. | Y/Y — Both definitions and animation description supply criterion. |
| **QSOB_Q034:** full recovery with nonlinear loading → elastic. | Y/Y — Explicitly rejects proportionality as a recovery requirement. | Y/Y — Nonproportional table returns to zero. | Y/Y — Curved polymer example directly resolves this. | Y/Y — Recovery definition alone is sufficient; explicit contrast would improve confidence. |
| **QSOB_Q007:** permanent shear change → bulk modulus undetermined. | Y/Y — Distinguishes the two experiments and names bulk modulus. | Y/Y — Shape and uniform-pressure tests are separate. | Y/Y — Explicitly says shear observation gives no numerical bulk modulus. | N/N — Bulk modulus and the independence of this response are not introduced here. |
| **QSOB_Q063:** putty retains shape but resists compression → coexistence is possible. | Y/Y — Separate response logic is taught. | Y/Y — Separate measurements are taught. | Y/Y — Moulding-compound example supplies the reasoning. | △/Y — Ravi can combine the observations logically; Asha lacks the explicit shape/volume distinction. |
| **QSOB_Q008:** cracks under repeated sub-limit traffic → fatigue. | Y/Y — Repeated crack growth is explained. | Y/Y — Stress-cycle picture and life caveat supply mechanism. | Y/Y — Names fatigue below the static elastic limit. | N/N — No cyclic-damage mechanism or fatigue term. |

**Winner: Guided, on the active-transfer tie-break with Sol.** It makes the learner identify missing evidence, distinguish proportionality from recovery, and calculate a permanent set; Sol is the better source for the opening definitions.

**Steal list:** ChatGPT's three-step classification method; Guided's 11 mm → 3 mm spring-back task and independent proportionality table; Sol's three-test distinction and readable vertical comparison; Ours' bond-level restoring-force animation, with a static fallback.

**Must fix:** Add fatigue and shape/bulk independence to Ours; qualify all steel/rubber comparisons by equal stress or identical geometry. For the final page, combine an observation task with explicit definitions: Guided alone starts too formally, while ChatGPT's small labels undermine its pictures. No need to introduce numerical moduli here.

## 8.2 Stress and strain

| Maker | FU | Pic | Mis | PS | Exam | Cor | Phone | Cov | /40 |
|---|---|---|---|---|---|---|---|---|---|
| ChatGPT | **5** — Imaginary cut explains internal force before F/A. | **4** — Cut-body and shear figures teach; some long labels approach card edges. | **5** — Handles zero resultant, 2F, final length and wrong loaded face. | **5** — Worked axial, mixed-unit, shear, bulk and inclined-cut problems. | **5** — Dimensions, signs, five keyed checks and a decision summary. | **5** — Recomputed values and both cosine factors are correct. | **4** — Readable, but 8,562 px and a wide comparison table. | **5** — All supplied types plus lateral strain and sign conventions. | **38** |
| Guided | **5** — “Which face?” and “which original dimension?” lead every choice. | **4** — Cut and before/after diagrams are useful; multi-panel shear/compression labels could be larger. | **5** — Forces-cancel and subtract-before-dividing doubts are resolved explicitly. | **5** — Reuses 24 MPa specimen, then changes geometry and loading mode. | **5** — Pa dimensions, N/mm² shortcut, signed strains and answers. | **5** — 18 MPa inclined result, 0.030 mm shear and −1 cm³ compression are correct. | **5** — Best balance here: 843 words, 6,771 px, no observed page clipping. | **5** — Covers the question bank and makes the area/angle conventions explicit. | **39** |
| Sol | **5** — Cut argument and original-dimension rule are clear. | **3** — Tall loading modes work; distorted inclined “normal” is geometrically wrong (E01). | **5** — Explains all major force, face, percent and sign traps. | **5** — Full shear/bulk/inclined examples, including tangential inclined stress. | **5** — Strong conversion box and three answered retrieval checks. | **4** — Formulas/numbers correct; inclined-section drawing loses perpendicularity. | **4** — Readable labels and anchors, but 8,792 px with horizontally scrolling tables. | **5** — Every supplied question type is addressed. | **36** |
| Ours | **4** — Bonds and loading modes explain restoring force before definitions. | **3** — Useful model choices/readouts, but tiny inset atoms and labels in capture. | **4** — Explicitly rejects 2F and dimensional strain; not enough face-choice practice. | **2** — Only simple longitudinal example; no G/B calculation or inclined cut on this page. | **3** — Definitions, units and eight checks; no worked shear or bulk inversion. | **4** — Arithmetic correct; hydraulic recovery needs an elastic-range qualification (E10). | **2** — 11,965 px, repeated controls and handwriting links interrupt continuous reading. | **2** — Lateral strain, inclined projections and two numerical response laws are missing. | **24** |

### Can they solve it?

| Supplied question and independently checked result | ChatGPT | Guided | Sol | Ours |
|---|---|---|---|---|
| **QSOB_Q001:** inclined normal, 600 N / 3 cm², θ=60° → **5×10⁵ Pa**. | Y/Y — Resolve force and enlarge area: cos²θ. | Y/Y — Shows both projections and complementary-angle trap. | Y/Y — Algebra is correct despite the drawing defect. | N/N — Neither area projection nor normal-force resolution is taught. |
| **QSOB_Q033:** opposite 48 N pulls, 0.80 mm² → **60 MPa**. | Y/Y — One transmitted pull, not sum/resultant. | Y/Y — Cut free body and MPa shortcut. | Y/Y — Same force argument and area conversion. | Y/Y — F-not-2F trap plus stress formula are sufficient. |
| **QSOB_Q036:** 75 cm becomes 750.9 mm → **0.0012**. | Y/Y — Convert, subtract, divide by original. | Y/Y — Explicitly teaches final minus initial. | Y/Y — Matching worked mixed-unit example. | △/Y — Formula defines change, but only a supplied-extension example; Asha must invent the mixed-unit subtraction. |
| **QSOB_Q067:** top-loaded lead slab → **0.0268 mm**. | Y/Y — A=width×thickness, x=Fh/(AG). | Y/Y — Face and separation are explicitly selected. | Y/Y — Worked slab gives the complete route. | N/N — γ=x/L exists, but G=τ/γ is absent here. |
| **QSOB_Q070:** 1.5 L aluminium, Δp=28 MPa → **0.60 cm³ lost**. | Y/Y — Bulk relation and volume-unit cancellation. | Y/Y — Signed ΔV/V=−Δp/K, then magnitude. | Y/Y — Complete pressure-to-volume example. | N/N — Volume strain exists, but the supplied B is not connected to it on this page. |

Additional coverage check: the matching questions QSOB_Q035/QSOL_Q003 explicitly include **lateral strain**. The three HTML pages name it here; Ours postpones it to 8.5, so its 8.2 page is not self-contained for these questions.

**Winner: Guided.** Its shorter page still teaches the entire force → face → deformation route and handles all five numerical transfers.

**Steal list:** ChatGPT's imaginary cut and “no factor of 3” bulk warning; Guided's 24 MPa specimen and subtract-first doubt; Sol's compact conversion box and inclined tangential-stress extension; Ours' mode-switching body and material readouts, limited to physically valid loads.

**Must fix:** Repair Sol's cut normal; give Ours the missing G/B bridge formulas and inclined-cut construction. Final diagrams need a genuinely perpendicular normal, a highlighted loaded top face, and separate original length, final length and extension marks. Teach lateral strain here even though Poisson's ratio belongs later.

## 8.3 Hooke's law

| Maker | FU | Pic | Mis | PS | Exam | Cor | Phone | Cov | /40 |
|---|---|---|---|---|---|---|---|---|---|
| ChatGPT | **5** — Explains proportionality as a constant ratio before calculations. | **3** — Useful curved/straight contrast; long specimen caption is too small/near the SVG boundary. | **5** — Material modulus, specimen stiffness and recovery are explicitly separated. | **5** — Slope, cutting and nonconstant-ratio examples build distinct methods. | **5** — Units, dimensions, statement strategy and five answered checks. | **5** — 150 GPa, stiffnesses and nonlinear ratios recompute correctly. | **4** — Clear 819 words, but 6,842 px repeats the same distinction. | **5** — Both source questions and the transfer checks are covered. | **37** |
| Guided | **5** — Builds the law from readings and shows rise/run. | **3** — Paired axes are useful; nonlinear unloading loop is physically wrong (E02). | **5** — Tests extrapolation, geometry and nonlinearity separately. | **5** — Three worked tasks include a one-third-length comparison and changing ratios. | **4** — Good units/exit checks; empirical-law terminology is less explicit than competitors. | **3** — Numeric work correct, but the labelled passive unloading returns excess work. | **4** — Shortest HTML page here; side-by-side graph labels still shrink. | **5** — Supplies the source-test reasoning and geometry transfer. | **34** |
| Sol | **5** — Defines corresponding stress/strain pairs and limits of the empirical law. | **5** — Tall σ–ε and F–x graphs preserve labels and show different slopes. | **5** — Separates proportional/elastic limits, restoring-force sign and geometry. | **4** — One useful worked wire; less numerical ratio practice than the other HTML pages. | **5** — Pa versus N/m, dimensions, conditions and answered checks. | **5** — Correct signs, material-state caveats and numerical results. | **4** — 711 words with good navigation; header/navigation consume early screen space. | **5** — Both source questions and all supplements are supported. | **38** |
| Ours | **4** — Empirical law and wire-as-spring derivation are reasonably direct. | **3** — Described numeric graph can teach slope; no capture verifies it. | **3** — Y versus spring constant is explicit; recovery versus linearity is not explicit on this page. | **3** — One numerical spring example, but little statement or nonlinear-data practice. | **3** — Pa and cutting check present; dimensions/proportional-limit distinction need clearer retrieval. | **4** — Correct arithmetic; “well inside the straight part” lacks an independently given limit (E11). | **3** — Compact JSON content, but rendered phone result is unavailable. | **4** — Core law covered; standalone reasoning about nonlinear recovery remains weak. | **27** |

### Can they solve it?

Only the first two rows below are supplied questions. H1–H3 are judge-created checks, not additional bank items.

| Question and correct result | ChatGPT | Guided | Sol | Ours |
|---|---|---|---|---|
| **QSOB_Q037:** doubling strain, dimensions, cutting Y, recovery/straightness → **I and II only**. | Y/Y — All four claims are explicitly tested. | Y/Y — Three independent worked tests cover the claims. | Y/Y — Constant modulus, dimensions, geometry and nonlinear recovery are stated. | △/△ — Rejecting IV confidently requires the recovery/linearity distinction missing here; rubber's nonlinearity alone is not that explanation. |
| **QSOL_Q005:** units, dimensionless strain, linear regime → **I and III only**. | Y/Y — Unit/dimension derivation plus valid range. | Y/Y — Ratio and dimensionless-strain explanation. | Y/Y — Explicit modulus unit/dimensions and linear law. | Y/Y — Formula's unit note says strain has no units; law names the straight region. |
| **H1:** 18 MPa at ε=3×10⁻⁴ in one Hookean range; stress at ε=9×10⁻⁴? → **54 MPa**. | Y/Y — Scale by the strain ratio. | Y/Y — In-range proportional prediction. | Y/Y — Retrieval check teaches this scaling. | Y/Y — Constant stress/strain ratio suffices. |
| **H2:** L=2 m, A=0.50 mm², Y=160 GPa, F=40 N; cut to 0.40L. Find Y, k and x → **Y unchanged; 100 kN/m; 0.40 mm**. | Y/Y — Material/geometry method and cutting example. | Y/Y — Cutting example plus F/x=YA/L. | Y/Y — Full spring-constant derivation. | Y/Y — Wire derivation and half-wire check transfer to a different fraction. |
| **H3:** σ/ε readings 12 MPa/0.001 and 36 MPa/0.004; full recovery → **elastic, non-Hookean over this range** (ratios 12 and 9 GPa). | Y/Y — Matching two-ratio worked method. | Y/Y — Matching worked claim test; ignore its defective loop drawing. | Y/Y — Defines nonlinear elastic recovery explicitly. | △/△ — Can reject a constant modulus; identifying elasticity relies on a definition outside this page. |

**Winner: Sol.** Its definitions, paired axes, range conditions and signed restoring-force explanation are complete without Guided's incorrect loop.

**Steal list:** ChatGPT's two-data-point non-Hookean test; Guided's gauge marks → stress/strain → rise/run sequence; Sol's tall paired graphs and explanation of −kx versus applied +kx; Ours' derivation of the wire force constant, using kₛ rather than reusing k for modulus.

**Must fix:** Replace Guided's energy-producing unloading curve. Every final version must explicitly say “elastic = recovery; Hookean = proportionality”; maintain Y for modulus and kₛ for specimen stiffness; state a measured proportional range before predicting outside a single reading.

## 8.4 Stress–strain curve

| Maker | FU | Pic | Mis | PS | Exam | Cor | Phone | Cov | /40 |
|---|---|---|---|---|---|---|---|---|---|
| ChatGPT | **5** — Reads slope, recovery, peak and plastic range as separate questions. | **3** — Five useful graphs, but 540–560-unit canvases shrink most labels. | **5** — Explicitly separates peak/fracture, curvature/plasticity and stiffness/strength. | **5** — Percent-axis slope and maximum recoverable extension are worked. | **5** — Landmark table, six reasoned answers and a concise graph-reading recap. | **5** — Numbers, landmark order, unloading intercept and qualitative graph comparisons are sound. | **4** — Clear cards, but 8,378 px and a horizontally scrolling table. | **5** — Covers all question families, including comparison and elastomers. | **37** |
| Guided | **5** — Starts with measurements and the meaning of each graph feature. | **2** — Good intended sequence; loops, unloading slope and final trace contain errors (E03–E05). | **5** — Doubts directly address the bend, peak and percent-axis traps. | **5** — Strong slope, elastic-limit and residual-strain worked sequence. | **5** — Five-feature graph rule and answered exit check. | **3** — Numerical examples correct; drawings contradict passive energy and same-modulus unloading. | **4** — 763 words, 6,535 px; compressed labels and narrow “Feature” column. | **5** — Covers the source types and adds quantitative permanent set. | **34** |
| Sol | **5** — Tensile-test measurements explain engineering axes before landmarks. | **4** — Tall, labelled graph includes a correctly parallel unloading line; comparison figure is readable. | **5** — Separates every major graph inference and warns about actual axis scales. | **5** — Permanent/recovered extension, calibrated Y and elastic-limit extension are worked. | **5** — Correct conditional assumptions, retrieval checks and engineering-stress convention. | **5** — Arithmetic, unloading slope and strength/ductility distinctions check out. | **4** — Good labels and anchors, though 8,448 px remains a long reading. | **5** — All supplied graph, limit, ductility and elastomer families. | **38** |
| Ours | **4** — Following test wire and moving graph point gives a coherent material story. | **3** — Specimen/graph coupling is valuable; actual metal plot labels are very small. | **4** — Correctly distinguishes A/B, recovery/Hooke and peak/fracture. | **2** — No worked calibrated slope, limiting extension or comparison of two materials. | **3** — Many concept checks, but no quantitative graph-reading method. | **3** — D/E-only ductility rule and “no Hooke's law region” overgeneralise (E12–E13). | **2** — 10,337 px with repeated controls; key graph receives little visual space. | **3** — Qualitative story covered; several numerical/comparison types are absent. | **24** |

### Can they solve it?

| Supplied question and correct result | ChatGPT | Guided | Sol | Ours |
|---|---|---|---|---|
| **QSOL_Q020:** endpoint σ=3×10⁸ Pa, ε=2×10⁻³ → **Y=1.5×10¹¹ Pa**. | Y/Y — Initial slope formula and calibration example. | Y/Y — Rise/run with units. | Y/Y — Explicit Y=Δσ/Δε method. | N/N — This page does not identify initial slope as Y or supply Y=σ/ε. A previous page would be needed. |
| **QSOB_Q059***: standard metal schematic → false statement is **“stress at E exceeds that at D.”** | Y*/Y* — D is maximum; E is later and lower. | Y*/Y* — Correct verbal landmark explanation, despite drawing defects. | Y*/Y* — Engineering-stress peak and necking explanation. | Y*/Y* — Explicit maximum-at-D statement suffices. |
| **QSOL_Q023:** L=2.4 m, σₑ=6×10⁸ Pa, Y=2×10¹¹ Pa, linear to limit → **7.2 mm**. | Y/Y — xₘₐₓ=Lσₑ/Y is worked. | Y/Y — Linear-to-limit assumption and conversion are explicit. | Y/Y — Complete example, including why linearity matters. | N/N — No conversion from stress limit to strain and extension here. |
| **QSOL_Q024:** long versus negligible permanent elongation → **P ductile, Q brittle**. | Y/Y — Defines by plastic strain. | Y/Y — Definition and wire-drawing explanation. | Y/Y — Distinguishes plastic range from modulus/strength. | Y/Y — The comparison table states large versus little plastic elongation correctly. |
| **QSOL_Q025:** nonlinear loading, full recovery → **I only**. | Y/Y — Elasticity does not require a constant Y. | Y/Y — Verbal distinction is correct. | Y/Y — Explicit recovery-based classification. | Y/Y — A–B and elastomer discussion supply this distinction. |

`*` Missing source graphic: only the standard-curve method has been assessed. Separately, QSOB_Q058 and QSOL_Q021 test independent ranking of initial slope and peak. All three HTML pages teach that method; Ours does not. Their actual graphs cannot be independently checked from the supplied JSON.

**Winner: Sol.** It combines the strongest physical conventions, a correct unloading construction and worked numerical graph reading. Guided's attractive sequence is not a substitute for correct paths.

**Steal list:** ChatGPT's “four different questions” and common-axis slope/peak contrast; Guided's specimen → data point sequence and 0.45% total minus 0.15% recovery example; Sol's main graph, engineering-stress definition and explicit linear-to-limit caveat; Ours' linked specimen/unloading animation, with enlarged labels.

**Must fix:** Rebuild Guided's three defective paths; add quantitative slope/extension and two-material comparisons to Ours; define ductility by plastic strain, not merely D–E spacing. In the final notes, state that B combines yield/elastic-limit labels only in the school schematic. Do not make 30% fracture strain a universal material fact.

## 8.5 Elastic moduli

| Maker | FU | Pic | Mis | PS | Exam | Cor | Phone | Cov | /40 |
|---|---|---|---|---|---|---|---|---|---|
| ChatGPT | **4** — Matching stress/strain map is good; ten subsections introduce many formulas rapidly. | **3** — Energy triangle helps; few diagrams explain the harder connection/torsion methods. | **5** — Material versus specimen, fixed quantities, signs and state changes are addressed. | **3** — Broad formula coverage but several hard methods are just one-line prompts. | **5** — Strong formulas, identities, bounds, uncertainty and eight answered checks. | **5** — Recomputed calculations and symbolic relations are correct under stated regimes. | **3** — 1,917 visible words, 14,619 px; lacks within-page navigation. | **4** — Nearly all families named; junction torque and multi-rod thermal compatibility are thin/absent. | **32** |
| Guided | **4** — Reuses one wire and asks what is equal; later transitions are too compressed for Asha. | **2** — Four crowded multipanel figures; p–V expansion branch has wrong curvature (E06). | **5** — Fixed volume/force, zeroing, diameter error and thermal restraint are explicit. | **4** — Loaded junction, falling mass and fixed-end torsion are worked; several other methods remain prompts. | **5** — Strong formula coverage, uncertainty distinction, identities, process rules and exit checks. | **3** — Arithmetic correct; gas graph and some quantitative graphic conventions need repair. | **4** — 1,601 words, 12,428 px; shortest HTML version, but no local contents navigation. | **5** — All major question families have at least a usable route for Ravi. | **32** |
| Sol | **4** — Clear local explanations, but 11 subsections are a large first-contact load. | **4** — Separate connection, cord, twist and energy drawings are legible and useful. | **5** — Covers zero offsets, difference errors, junction loads, material state and nonlinear-energy limits. | **5** — Full methods and worked examples for the bank's difficult combined problems. | **5** — Conditions, dimensional distinctions, identities and eight transfer checks are strong. | **5** — Numerical checks, signed formulas and finite-step versus differential bulk caveat are sound. | **2** — 4,341 visible words and 30,625 px: too long as one compulsory phone reading. | **5** — Strongest coverage of all 116 questions, including measurement and coupled constraints. | **35** |
| Ours | **3** — Accessible local models, but long material tables and repeated narration dilute the route. | **3** — Material switching, shear-face and energy-area models help; labels remain small. | **4** — Good tension-below-junction and radius/diameter traps; important broader cases absent. | **3** — Several fully worked basic examples, but few harder transfers. | **3** — Definitions, derivations and 18 checks; many are recall rather than bank-level decisions. | **3** — Wrong shear-face wording, weak G/Y rule, sign inconsistency and elastic-range conflict (E14–E19). | **1** — Supplied capture is 463×28,500; long controls/tables and width mismatch make it the weakest delivery. | **2** — No modulus identities/bounds, gas processes, torsion, thermal restraint or measurement-error method. | **22** |

### Can they solve it? — five primary questions

| Supplied question and independently checked result | ChatGPT | Guided | Sol | Ours |
|---|---|---|---|---|
| **QSOB_Q043:** copper wire, 11 N, 0.85 m, 0.25 mm² → **0.34 mm**. | Y/Y — Convert area and use FL/(AY). | Y/Y — Reused-wire calculation supplies method. | Y/Y — Full direct-extension worked example. | Y/Y — Young's-modulus derivation and rod example suffice. |
| **QSOB_Q050:** loaded joint; upper/lower tensions 40/25 N → bottom movement **0.549 mm**. | △/Y — Ravi can use mechanics; Asha is only shown the equal-tension series case and its exception condition. | Y/Y — Worked example explicitly changes tension across a loaded joint. | Y/Y — Cuts above/below joint, then adds extensions. | Y/Y — Steel/brass mass-at-junction example explicitly teaches loads below each wire. |
| **QSOB_Q088:** p²V³=constant → instantaneous **K=3p/2**. | Y/Y — Rewrite as pV³ᐟ²=constant, then K=np. | Y/Y — Process formula and differential definition are supplied. | Y/Y — Explicit pᵃVᵇ → n=b/a rule. | N/N — No gas-process bulk modulus or derivative route. |
| **QSOB_Q077:** compression magnitude 9×10⁻⁴, ν=0.33 → volume-loss fraction **3.06×10⁻⁴**. | Y/Y — Uses (1−2ν)ε with compression sign. | Y/Y — Same small-volume relation is explicit. | Y/Y — Worked signed volume examples. | N/Y — Asha lacks the volume-strain relation; Ravi can derive it from V∝d²L and the taught lateral contraction. |
| **QSOB_Q103:** falling load/slack cord → **x=0.040 m**. | △/Y — Correct mg(h+x)=kx²/2 is stated, but no falling-load worked solution. | Y/Y — Complete comparable falling-mass example. | Y/Y — Complete example and positive-root formula. | N/△ — Stores elastic energy, but does not teach gravity acting during both slack fall and extension. |

### Extra probes for this unusually broad section

Five primary questions cannot establish coverage of 116 items. These additional supplied questions expose important differences; they are not counted as replacements for the five above.

| Additional question/result | ChatGPT | Guided | Sol | Ours |
|---|---|---|---|---|
| **QSOB_Q045:** two uncertain vernier readings → fractional error **0.066**. | △/Y — General propagation is present; Ravi must add both absolute reading errors before dividing by the difference. | Y/Y — Explicit difference-error rule plus matching exit exercise. | Y/Y — Searle explanation, least-count conversion and worked difference-error example. | N/N — No error propagation or two-reading measurement method. |
| **QSOB_Q029:** two remote-fixed torsion rods → **φ=0.20/π rad**. | N/△ — Single-rod stiffness exists; adding two restoring torques at common rotation is not taught. | Y/Y — Explicitly adds torsional stiffnesses; matching worked joint problem. | Y/Y — Fully explains the shared rotation and added restoring couples. | N/N — Torsional stiffness is absent. |
| **QSOB_Q053:** two different heated rods between walls → **7.78 kN**. | N/Y — Ravi can combine the separate thermal-strain and series-compliance ideas; Asha gets only the one-rod worked case. | △/Y — States total free growth equals total shortening, but no worked two-material thermal assembly. | Y/Y — Full compatibility equation and worked movable-junction example. | N/N — No thermal-strain compatibility or restrained-heating method. |
| **QSOB_Q055:** hanging wire plus its own weight → **0.28 mm**. | △/Y — Both additive formulas present; distributed tension is asserted rather than developed. | △/Y — Gives the mean self-weight tension; student must construct the two contributions. | Y/Y — Local tension, integral and numerical end-load/self-weight sum. | N/N — No variable-tension/self-weight method. |
| **QSOB_Q101:** same force, diameter ratio 1:2 → energy-density ratio **16**. | Y/Y — Explicit u∝1/A². | Y/Y — Explicit u∝d⁻⁴. | Y/Y — Worked same-force versus same-strain comparison. | △/Y — Ravi can combine u=σ²/(2Y), σ=F/A and A∝d²; Asha lacks a worked scaling bridge. |

Other whole-bank coverage: Ours' modulus identities/bounds gap affects QSOB_Q014–Q020 and Q079–Q087; its material-state gap affects Q003–Q005/Q040–Q042, and it lacks spring-balance recalibration. ChatGPT's compactness particularly costs support for changing junction conditions; Guided is more explicit there but still compresses distributed load and thermal compatibility. Sol supplies those methods rather than merely naming them.

**Winner: Sol.** It is the only version that consistently develops the hard modelling step, not just the final formula. Its page length is a delivery failure that should be fixed by progressive disclosure, not by deleting the methods.

**Steal list:** ChatGPT's matching-modulus map and short formula/trap reference; Guided's reused 25 N wire, loaded-joint example, falling load and fixed-end torsion task; Sol's two-reading/error method, multi-rod thermal compatibility, variable-tension derivation and worked energy transfers; Ours' highlighted loaded shear face, material switch and shaded energy area.

**Must fix:** Replace Ours' shear-face sentence and unsafe elastic extrapolation; use exact isotropic identities instead of G≈Y/3; state signed versus magnitude conventions once and use them consistently. Repair Guided's gas curves. No maker provides a sufficiently short, clearly separated first pass and advanced practice route: this section needs both. All numerical formulas must carry their small-strain, linear, isotropic or process assumptions as applicable.

## 8.6 Applications

| Maker | FU | Pic | Mis | PS | Exam | Cor | Phone | Cov | /40 |
|---|---|---|---|---|---|---|---|---|---|
| ChatGPT | **5** — Starts from four distinct design limits. | **3** — Annulus and sag diagrams help; cable strength bars mostly restate prose. | **5** — Safety-factor direction, annular area and stability versus sag are explicit. | **5** — Cable, hollow supports, beam ratios and mountain estimates are worked. | **5** — Formulas, design checklist and six answered checks. | **5** — Calculations and stated ideal breaking-force model are sound. | **4** — 1,190 words and 9,606 px; oversized opening cards cost space. | **5** — Covers all 14 source types. | **37** |
| Guided | **5** — Load path → area → limit gives the best engineering sequence. | **3** — Useful metal-area and fibre concepts; beam panel overlaps labels/graph (E23). | **5** — Separates yielding, breaking, buckling, bending and hydraulic compression. | **5** — Cable strand rounding, signed hollow-post strain and beam rotation are worked. | **5** — Four scaling moves, assumptions and five keyed exit checks. | **5** — 120 mm², five strands, −4.97×10⁻⁵ and 0.20/0.45 mm are correct. | **4** — 988 words, 7,927 px; compact prose but crowded drawings. | **5** — All supplied types, including cut-wire breaking force and columns. | **37** |
| Sol | **5** — Explains what each limit measures and when the model applies. | **4** — Legible beam orientation, end-bearing and mountain diagrams. | **5** — Explicitly warns against using rectangular outer dimensions for an I-section. | **5** — Cable area/radius, beam rotation/ratio, hollow columns and mountain scaling are worked. | **5** — Good assumptions, unit distinctions and reasoned final checks. | **5** — Recomputed results and order-of-magnitude mountain caveat are sound. | **3** — 1,475 words and 12,050 px are excessive for this application set. | **5** — Every supplied family is covered. | **37** |
| Ours | **4** — Crane/beam/mountain models make applications tangible. | **3** — Beam flipping and I-section comparison are useful designs; no supplied capture verifies them. | **4** — Safety-radius scaling, buckling and non-hydraulic mountain loading are discussed. | **3** — Beam ratios and mountains work; hollow-support strain and cut-wire breaking force are missing. | **3** — Good basic recap/checks; general safety-factor and signed column methods need adding. | **3** — Yield-table citation and no-loss-of-strength I-section claim are misleading (E20–E21). | **3** — Interactive controls may help; this page's rendered length/fit are unverified. | **3** — Covers main applications, but two explicit bank families lack their method. | **26** |

### Can they solve it?

| Supplied question and independently checked result | ChatGPT | Guided | Sol | Ours |
|---|---|---|---|---|
| **QSOB_Q105:** 650 kg, safety factor 4, σᵧ=320 MPa → **79.6 mm²**. | Y/Y — A=nMg/σᵧ. | Y/Y — Allowed stress first, then metal area. | Y/Y — Explicit safety factor definition and static assumptions. | △/Y — Tenfold safety example supports transfer; Asha must generalise to arbitrary n. |
| **QSOB_Q107:** four hollow steel legs → compressive strain magnitude **5.12×10⁻⁵**. | Y/Y — Share load, annular area, σ/Y. | Y/Y — Same worked diameter-based support method. | Y/Y — Explicit radii/diameters and strain route. | N/N — Bearing stress is discussed, but no axial strain law or hollow-leg method appears here. |
| **QSOB_Q108:** span×2, breadth×½, depth×2 → sag ratio **2**. | Y/Y — Cubic factors versus linear breadth. | Y/Y — Ratio-first example and scaling summary. | Y/Y — Ratio worked problem plus orientation example. | Y/Y — Sag formula, flip example and scaling table suffice. |
| **QSOB_Q109:** I-section, instability and distributed ends → **I and III only**. | Y/Y — Buckling must be checked separately. | Y/Y — Same distinction and support-end discussion. | Y/Y — Explicitly rejects guaranteed stability from small sag. | Y/Y — Deep-thin buckling and distributed-end explanations cover these claims. |
| **QSOB_Q111:** τc=160 MPa, ρ=3200, g=4 → **12.5 km**. | Y/Y — Uses shear-strength scale and different gravity. | Y/Y — General estimate plus gravity scaling. | Y/Y — Full method and gravity comparison. | Y/Y — Can transfer h=τc/(ρg) beyond the Earth example. |

Coverage outside the sample: QSOB_Q106/QSOL_Q044 require **Fbreak=σbreak A independent of ideal specimen length**. All three HTML pages teach this explicitly; Ours does not. QSOB_Q112/QSOL_Q049 require compression **with a shear component**, rather than pure shear or hydraulic pressure: the HTML explanations are clearer, though Ours does explain free sides.

**Winner: Guided on the three-way numerical tie.** Its shorter load-path sequence and round-up-to-five-strands decision best serve Asha without losing Ravi's required methods. Sol supplies the more precise I-section explanation.

**Steal list:** ChatGPT's four-design-question framing and radius/diameter warning; Guided's strand count, signed post strain and beam rotation calculation; Sol's actual-I warning, explicit beam boundary conditions and strength-versus-modulus distinction; Ours' predict-then-flip beam and section comparison, after correcting the strength claim.

**Must fix:** Give Ours a general safety-factor formula, hollow-column strain and ideal cut-wire breaking force. Remove the absolute no-strength-loss I-section claim. Final graphics must separate bending fibres from the inverse-cube graph. Keep the mountain law an approximate strength estimate, not an exact geological height prediction or a bulk-modulus calculation.

## Error audit

This distinguishes physical contradictions from scope/sign ambiguities and visual delivery defects. A correct local correction does not erase an earlier inconsistent equation, but it does reduce the likely harm. Omissions are itemised in the section tests and must-fix lists rather than mislabeled as false statements. No substantive numerical or symbolic physics error was found in ChatGPT; its confirmed defects are visual. Sol's confirmed physics defect is its inclined-normal drawing.

### Graphs and geometry

| ID | Maker and page | Quote / source evidence | Finding and required correction |
|---|---|---|---|
| **E01** | Sol, `02-stress-and-strain.html`, “Inclined cut” SVG | Label **“normal”**; cut `M240 205 L315 75`, normal `M280 140 L375 195`, both inside `transform="scale(0.5 1)"`. | Before scaling the directions are nearly perpendicular; after unequal horizontal/vertical scaling they meet at about **123°**, not 90°. The formula is right, the actual drawn normal is wrong. Construct perpendicular directions in the final coordinate system; do not squeeze the geometry after drawing it. |
| **E02** | Guided, `03-hookes-law.html`, final SVG | **“loading”**, **“unloading”**, **“returns to origin”**. | The green return path lies predominantly above the blue loading path on σ-versus-ε axes. Numerical integration of the supplied Bézier coordinates gives returned area about **1.135×** input area. That depicts a passive specimen supplying extra energy. For ideal nonlinear elasticity retrace one curve; if illustrating dissipation, place unloading below loading and explain hysteresis. Recovery alone does not license an arbitrary loop. |
| **E03** | Guided, `04-stress-strain-curve.html`, elastomer SVG | **“unloads back to original length”**. | Same problem: the drawn return branch returns approximately **1.136×** loading work. An apparently helpful recovery picture teaches an impossible passive energy cycle. Use a single retraced nonlinear path, or a correctly oriented dissipative loop. |
| **E04** | Guided, `04-stress-strain-curve.html`, main metal SVG | **“unload from C”**; OA from `(64,350)` to `(155,226)`, unloading from `(300,166)` to `(205,350)`. | Initial rise/run is **124/91=1.363**; unloading is **184/95=1.937**, 42% larger. The page's numerical same-wire example uses initial and unloading modulus 120 GPa. For that model the line should be parallel to OA and meet the baseline at x≈**165**, not 205. Alternatively specify a genuinely different unloading modulus; do not silently mix the models. |
| **E05** | Guided, `04-stress-strain-curve.html`, main metal SVG | **“After D, necking occurs and the engineering stress falls until fracture at E.”** Final path: `C477 151 479 185 474 219`. | Minor trace defect: the last segment reaches x≈476.5 then bends left to E at x=474. The stated monotonically increasing tensile strain should continue rightward to fracture. Replot E and controls with nondecreasing strain. This is a geometric repair, not a wrong fracture-stress answer. |
| **E06** | Guided, `05-elastic-moduli.html`, gas SVG | **“Pressure volume graph with isothermal and adiabatic compression curves through one state”**; isothermal right branch `M300 170 C350 194 402 222 455 258`. | The right-hand expansion branch steepens as V increases; for p=C/Vⁿ, n>0, pressure decreases with **positive d²p/dV²** and progressively smaller absolute slope. The rendered branch has the wrong curvature on that side. Generate both paths from pVⁿ=constant through one numerical state, with γ>1; use explicit curve-colour labels. The written K=np equations are correct. |
| **E07** | Guided, `03-hookes-law.html`, cutting comparison SVG | **“short L/3”**; full ray `M55 385 L225 270`, short ray `M55 385 L125 270`. | Secondary quantitative-sketch mismatch: same F gives x-runs 170 and 70, a stiffness ratio **2.43**, whereas the chosen lengths require **3**. Direction is correct, but this is not a quantitatively faithful same-axis illustration. Set the short run to one-third of the long run, or make the sketch explicitly qualitative. |

### Text, assumptions and quiz premises

| ID | Maker and page/block | Quote | Finding and required correction |
|---|---|---|---|
| **E08** | Ours, `8.1.note.json` `ep-tr1`, `ep-chk-q2`, recap; repeated in `8.4.note.json` `el-tr1` | **“stretches less for the same load is more elastic”**. | For arbitrary specimens, load alone does not isolate modulus: x=FL/(AY). A short thick rubber piece can extend less than a long thin steel wire. Say **smaller strain at the same stress**, or explicitly compare identical length and area under the same force. The steel-versus-rubber material ordering is correct; its stated test is incomplete. |
| **E09** | Ours, `8.1.note.json`, `ep-hook` | **“Pull hard enough and it stretches; let go and it comes back.”** | Hard enough can produce permanent deformation or fracture. Replace with “under a sufficiently small load, within its elastic range.” The later gentle-spring example is better qualified, but does not repair this opening generalisation. |
| **E10** | Ours, `8.2.note.json`, `hy-d1` | **“The body restores its size and shape when taken out of the fluid.”** | Needs elastic-range and approximately isotropic-response assumptions. Hydraulic loading is a loading mode, not a guarantee against permanent compaction or damage. Qualify recovery; use the same assumption for the volume-only quiz. No numeric key is reversed. |
| **E11** | Ours, `8.3.note.json`, `hk-ex1` | **“strain 5×10⁻⁴, well inside the straight part”**. | The arithmetic is correct, but the steel's proportional-limit data are not supplied by Y or this strain value. The displayed curve is for a different 75 GPa wire, not the 200 GPa steel example. State that the load is within this specimen's measured proportional range rather than inferring that fact from Y alone. |
| **E12** | Ours, `8.4.note.json`, `fr-d2`, table, recap; `fr-chk-q2` explanation; `8.1` `en-chk-q2` explanation | **“If ... D and E are close ... brittle; if ... far apart ... ductile.”** | A familiar cue for the school sketch is promoted into a general definition. Ductility is substantial **plastic strain before fracture**; considerable plastic strain can accumulate before the ultimate point. The statement “a brittle specimen has little plastic elongation” is correct. Use that as the definition and describe D/E spacing only as a cue in the particular schematic. The close-D/E quiz key fits that schematic, but its explanation should not imply a universal converse. |
| **E13** | Ours, `8.4.note.json`, final recap | **“Elastomers ... no Hooke's law region.”** | Stronger than its own body text, which says they do not obey the law **over most** of the large recoverable range. A nonlinear material can have a small approximately linear interval/local tangent. Say “one constant modulus does not describe the full large-strain curve.” Also keep the figure's “E near 30%” as an illustrative sample scale, not a general fracture strain. |
| **E14** | Ours, `8.5.note.json`, `sm-p2` | **“A is the face the force acts along, not the face it acts on.”** | The second half contradicts the actual loaded-face selection. A is precisely the area of the face **on which** the tangential force is applied; the force acts **parallel** to that face. The worked area 0.5×0.1 m² is correct. Rewrite the sentence and keep the highlighted top face. |
| **E15** | Ours, `8.5.note.json`, `sm-p1`, `sm-chk-q2`, recap | **“for most materials G ≈ Y/3 (steel: 84 against 200 GPa)”**. | This rough textbook mnemonic is unsafe as a general numerical rule. The cited steel gives G/Y=0.42; Y/3=66.7 GPa, about **21% below** 84 GPa. For isotropic linear solids use **G=Y/[2(1+ν)]**. G→Y/3 is the incompressible ν→½ limit, not a universal identity. The quiz's index matches the stated approximation, but it should be replaced by an exact-relation question. |
| **E16** | Ours, `8.5.note.json`, `cp-ex1` | **“ΔV/V = stress/B = ... = 1.36×10⁻²”**. | Positive compression magnitude is incorrectly written as the signed ΔV/V. The nearby `cp-tr1` correctly gives **−1.36×10⁻²**. Write the example as **−ΔV/V** or **|ΔV|/V**, retaining 1.36% as the magnitude. This is an internal notation inconsistency, not a wrong magnitude. |
| **E17** | Ours, `8.5.note.json`, `po-chk-q2`; compare screenshot readout | **“Its lateral strain is:”**, keyed **“0.0006”**; model labels **“lateral strain Δd/d (Poisson)”** with a negative value. | The prose deliberately defines magnitudes, so the positive quiz answer can be accepted in that convention. The same page's readout uses signed strain, making an unqualified question ambiguous. Ask for **magnitude** to retain +0.0006, or ask for signed strain and key **−0.0006**. Define positive diameter decrease separately from signed Δd. |
| **E18** | Ours, `8.5.note.json`, `yg-ex1`, `yg-p2`, `pe-ex1`; same steel input in `8.2` figures | **“100 kN”**, radius **“10 mm”**; steel table yield **“250” MPa**; **“Halve the diameter ... all become four times larger.”** | The worked stress is **318 MPa**, above the page's reference steel yield 250 MPa. Halving diameter predicts **1.27 GPa**, also above its listed ultimate strength 400 MPa. If this reference steel is intended, linear extension and wholly recoverable 80 J cannot be assumed. Specify a suitable different grade/range, or lower the load (e.g. 50 kN gives 159 MPa), and limit slider/rule extrapolation before yield/fracture. The algebra is correct; its unqualified elastic application is not supported. |
| **E19** | Ours, `8.5.note.json`, `yg-chk-q2` | **“The Young's modulus of a wire depends on:”**, keyed **“the material only”**. | Acceptable only with temperature and material state fixed. The bank explicitly tests heating, alloying, annealing and loading history. Add that condition to the stem and teach state dependence; do not let “material only” become “immune to temperature or treatment.” This is a scope defect, not a mistaken geometry comparison. |
| **E20** | Ours, `8.6.note.json`, `cr-p2` versus `8.5` `cm-t1` | **“yield strength ... 300×10⁶ ... (Table 8.1)”**; referenced steel row gives **250 MPa**. | The numerical citation is internally inconsistent. Different steel grades may legitimately have different strengths, but the table does not supply 300 MPa. Label it a separate specified grade, or use one consistent value and recompute. |
| **E21** | Ours, `8.6.note.json`, `bm-p4` | **“reduces the weight without sacrificing strength”**. | Removing material from a solid rectangle of the same outer dimensions reduces I and section modulus; it does not leave identical strength/stiffness. An I-section can retain **much** bending resistance at less mass, or be more efficient at equal mass. State the comparison, and distinguish stiffness, bending strength and stability. |

### Phone/rendering defects

| ID | Maker and page | Quote / visual evidence | Finding and correction |
|---|---|---|---|
| **E22** | ChatGPT, especially `01-introduction.html`; also 03–06 figure labels | **“ELASTIC: spring”**, **“original length returns”**, **“Observation B: volume response”** in 760-unit SVGs. | At roughly 330 rendered pixels across, 14–15-unit labels become about **6–7 px**. Several long right-hand labels extend beyond their panel/viewBox. Later 520–560-unit drawings improve but still shrink labels to around 9–10 px. Redraw as taller single-column panels; measure rendered label size, not the SVG's nominal font size. |
| **E23** | Guided, `03-hookes-law.html`, `04-stress-strain-curve.html`, `05-elastic-moduli.html`, `06-applications.html` | **“stress σ vs strain ε”**, **“engineering strain”**, **“web: connects flanges and carries shear”**. | Several side-by-side plots and long labels run close to/beyond panel bounds. In the 8.6 capture the flange/web explanations overlap the δ-versus-depth plot. The 8.4 table wraps “Feature” into “Featur / e”. Stack the small plots, move long explanation text into captions and give the table's first column adequate width. |
| **E24** | Ours, `8.5.note.json`, supplied `shots/ours-05.png` | Page title **“8.5 Elastic moduli”**; image metadata **463×28,500**, whereas the stated phone width is **390**. | Confirmed artifact-width mismatch and very long page. It is consistent with horizontal overflow, but without the capture harness/live renderer I cannot identify the exact offending element or prove its cause. Require a genuine 390/360 px recapture, measure scrollWidth versus clientWidth, contain table overflow, and retain all content within the viewport. Other Ours captures are 390 px wide. |

The handwriting style itself is not a physics error, and its optional Clean mode is visible. The issue for Asha is the observed combination of dense cursive, dotted links, small diagram labels, repeated controls and large reading distance. A clean default and less compulsory chrome would improve it without removing its useful interactive capabilities.

### Calculation and answer-key notes

Representative recomputations, beyond the independently solved questions above:

| Page | Checked outcomes |
|---|---|
| ChatGPT 02 / Guided 02 / Sol 02 | 60 / 24 / 60 MPa axial stress; 0.090 / 0.030 / 0.090 mm shear shift; bulk losses 0.20 / 1.0 / 0.100 cm³. |
| ChatGPT 03 / Guided 03 / Sol 03 / Ours 03 | Moduli 150 / 125 GPa in the first two examples; Sol k=40 kN/m, x=0.30 mm; Ours k=200 kN/m, x=0.50 mm. Ours' plotted initial slope is separately 75 GPa. |
| ChatGPT 04 / Guided 04 / Sol 04 | Maximum recoverable extensions 1.6 / 0.90 / 2.4 mm. Guided's lasting extension 2.25 mm and Sol's 2.0 mm are arithmetically correct. |
| ChatGPT 05 | 0.70 mm wire extension; 3.89 kN restrained thermal force; 60 m depth; 900 kg/m³ compressed density under the stated finite-step estimate; u=64 kJ/m³. |
| Guided 05 | x=0.40 mm, U=5.0 mJ, u=12.5 kJ/m³; loaded-joint bottom movement 0.44 mm; falling-load x=0.050 m; torsion Ctotal=1.5π N m/rad, φ=0.020 rad, U=0.942 mJ. |
| Sol 05 | Two-material restrained force 8 kN; self-weight+end-load extension 0.170 mm; twist stiffness 0.10294 N m/rad; extra stretch work 0.021 J; released slider 0.40 m/s; fall extension 0.10 m; heating 0.050 K. |
| Ours 05 | Structural-rod x=1.59 mm and U≈80 J algebraically; connected-wire load ≈177 N, correctly rounded to 1.8×10² N; femur compression 4.56×10⁻⁵ m; slab shift 0.161 mm; ocean compression magnitude 1.36%. E16/E18 concern sign and physical applicability. |
| ChatGPT 06 / Guided 06 / Sol 06 | Cable areas 200 / 120 / 160 mm²; corresponding worked column strain magnitudes 2.98 / 4.97 / 4.42 ×10⁻⁵. Guided beam 0.20→0.45 mm; Sol beam 0.488→1.95 mm. |
| Ours 06 | Yield-threshold area 3.27×10⁻⁴ m², r=1.020 cm; bearing stresses 28.3 MPa and 0.637 MPa; ratio 44.4; mountain estimate 10 km. A precisely tenfold margin needs r=3.225 cm: “about 3 cm” is a rough illustration, not an exact minimum safe design. |

All **48 Ours JSON quiz answer indices** point to the intended option. The problems are the premises/conventions of `ep-chk-q2`, `sm-chk-q2`, `po-chk-q2` and `yg-chk-q2`, and the scope of the brittle-material explanations. The HTML reveal answers match their questions. For energy questions, “still elastic” should be tightened to **still in the same linear Hookean range** when using U∝x². The stated small-angle check at 10° is also reasonable: tanθ/θ−1≈1.028%.

All **62 inline SVGs** parse as XML. Parsing does not validate their physics: E01–E07 are why the shapes were checked separately.

## Overall ranking

| Rank | Maker | 8.1 | 8.2 | 8.3 | 8.4 | 8.5 | 8.6 | Total /240 | Mean /5 |
|---|---|---|---|---|---|---|---|---|---|
| **1** | **Sol** | 36 | 36 | 38 | 38 | 35 | 37 | **220** | **4.58** |
| **2** | **ChatGPT** | 34 | 38 | 37 | 37 | 32 | 37 | **215** | **4.48** |
| **3** | **Guided** | 36 | 39 | 34 | 34 | 32 | 37 | **212** | **4.42** |
| **4** | **Ours** | 23 | 24 | 27 | 24 | 22 | 26 | **146** | **3.04** |

The top three are close on the rubric's equal-weight sum; these are editorial judgments, not statistically meaningful differences. Guided's graph corrections could change its position. Ours' provisional rendering scores are a limitation, but its documented missing problem families are substantial and would remain even with excellent unseen animations.

**Asha:** Start from Guided's active observation/decision sequences, after fixing graphics and adding the few missing plain definitions. ChatGPT is generally easy to follow but repeats itself. Sol's short sections are good; its long 8.5 page is a poor compulsory first encounter.

**Ravi:** Sol is clearly the best working reference because the difficult modelling steps are developed. ChatGPT and Guided often contain the required formula but leave him to assemble a multi-constraint argument. Ours serves familiar NCERT-style basics better than unfamiliar combined problems.

The cost of completeness is visible in the captures:

| Maker | Visible words across six HTML pages | Total captured height | Equivalent 844 px screens | 8.5 height |
|---|---|---|---|---|
| Guided | 5,389 | 44,565 px | 52.8 | 12,428 px |
| ChatGPT | 7,082 | 54,476 px | 64.5 | 14,619 px |
| Sol | 9,373 | 71,098 px | 84.2 | 30,625 px |

These are default-render stats; hidden reveal content makes them an incomplete measure of total text. Ours is not in `stats.csv`; its three captures alone are 11,965, 10,337 and 28,500 px tall. More SVGs, more inputs and more scroll do not establish more learning. Sol's “one input” is a **theme selector**, not a physics slider.

There is also evaluation contamination. For example ChatGPT 05's **“span 2.4 m, central drop 0.50 m and m=2.0 kg ... T=26 N”** repeats QSOB_Q006's data/result; ChatGPT 06 repeats QSOL_Q046's beam ratios, QSOL_Q048's mountain values and QSOB_Q111's moon calculation in a quiz. These matches make those particular bank items weak evidence of transfer. I still judge the supplied pages as requested, but would not use this pilot to conclude that one model independently out-teaches another. Future examples and evaluation items need different data and changed constraints.

## What actually helps a student

1. **Require a decision before substitution.** “What remains after unloading?”, “which face carries the force?” and “which displacement is shared?” identify the physical model. Generic instructions to use a formula do not.
2. **Connect one experiment to several representations.** Gauge marks → extension → strain → stress–strain point → slope is a useful teaching chain. Guided's reused wire also connects F–x slope with stiffness and graph area with energy.
3. **Put the wrong idea next to the decisive evidence.** Zero resultant does not mean zero stress: isolate half a rod. Curved loading does not mean plasticity: show the unloaded endpoint. A larger peak does not imply larger modulus: compare two curves on common axes.
4. **Teach the additional constraint in hard problems.** Loaded joints need different tensions; horizontal bars need compatible extension; fixed-end torsion needs added restoring couples; heated assemblies need total compatibility; falling loads need gravity's full travel. These steps account for Sol's advantage.
5. **Explain what is being held equal.** Same force, same stress, same strain and same volume lead to different scalings. This is particularly effective for extension and energy-density questions.
6. **Use diagrams that can be read and trusted.** A tall 320-unit figure can teach more than a dense 760-unit collage. A beautiful diagram with a nonperpendicular normal or negative dissipation teaches a false model. Draw from the same data and equations used in the worked solution.
7. **Give feedback on reasoning, not only confidence.** A hidden answer with a one-sentence reason supports retrieval. Repeated “Got it / Still unsure” controls do not substitute for a new transfer question. Ours' concept links help most when they identify the corresponding force, face or graph feature.
8. **Separate the first pass from the reference.** Asha needs a manageable sequence; Ravi needs the full methods nearby. Sol's 8.5 contains valuable material that should remain accessible behind named advanced anchors/reveals. Deleting the hard examples would erase its main advantage.
9. **Make summaries at least as accurate as the explanation.** Ours' body often gives the right caveat, while a recap removes it: no Hookean region, same load, G≈Y/3. Students revise from those short lines, so the recap needs independent checking.

## Method for every future chapter

**Use a teaching guide plus a complete worked-method reference, followed by physics and phone verification.** For this pilot that means Guided's teaching decisions, Sol's method completeness and the app's selective interactive strengths. Do not standardise on any maker's current page template unchanged.

The production sequence should be:

1. **Map syllabus and question families before drafting.** For each family record the required concept, modelling step, prerequisite, misconception, worked example and independent check. Explicitly mark material that belongs in another section and decide what brief bridge makes the current page self-contained.
2. **Write a short teaching guide.** Specify the observation/question before the formula, which misconception each picture resolves, the worked-example progression and the exit checks. Require plain definitions for first-use terms; do not merely dictate headings or box counts.
3. **Author a core route and named advanced methods.** Keep intuition, minimum derivation, one easy example, one transfer task and recap visible. Put longer combined problems behind accessible “JEE method: ...” anchors/reveals on the same section page. Keep one consistent symbol and assumption scheme.
4. **Build graphics from checked data.** Normal vectors must remain perpendicular after rendering; curve landmarks must lie on the trace; initial/unloading slopes must match the chosen model; ideal-gas paths must obey their equations; passive hysteresis must have nonnegative dissipated work. Avoid independent freehand curves that merely resemble a diagram.
5. **Audit the learner's actual route.** Re-solve varied unseen questions after reading only that section, as Asha and Ravi. Record the missing step, not “formula mentioned”. Check the entire bank for family coverage; use a declared sample to demonstrate transfer. Keep evaluation data/constraints distinct from worked examples.
6. **Run correctness checks at three levels.** Recompute arithmetic and units; verify assumptions/signs/quiz premises; verify graphs and animations against the same model. Independently audit recaps and answer explanations. A second checker should be given the intended model and rendered output, not just a claim that tests passed.
7. **Verify the delivered phone interface.** Capture 360 and 390 px, light/dark, default/open quiz and important slider states. Inspect real rendered label sizes, overflow, scroll burden and controls. Use clean text by default, with handwriting optional. Require no page-level horizontal overflow; contain wide tables locally.

This is a recommendation for a workflow, not evidence that a particular model combination will always win. The current pilot was not independent enough to establish that claim.

## Precise specification for the final chapter notes

Deliver the same six section pages in the app's supported format. Preserve the app's concept links and useful figures, but replace content according to the following sources and corrections. The core route must work without running an animation or opening another section. Advanced worked methods may be collapsed, clearly named and directly linked from an in-page contents list.

### 8.1 — Recovery, permanent set and engineering

**Take:** Guided 01's loaded-strip question, unloaded comparison, 11→3 mm worked task and proportionality table; Sol 01's rigid-body/restoring-force explanation and “three different tests”; ChatGPT 01's short decision method; Ours `ep-p3`/`blk-lat` bond explanation/model.

**Assemble in this order:** (1) before/load/after observation; (2) plain definitions of deformation, elasticity and plasticity; (3) partial recovery with 8 mm recovered and 3 mm permanent set; (4) nonlinear-but-recoverable data; (5) separate shape and volume tests, with bulk modulus introduced only as resistance to volume compression; (6) bridge fatigue below a static limit and why engineers need both stiffness and strength.

**Add/fix:** Put unloaded states in the core route rather than making the essential evidence optional. Qualify small recoverable bond distortion. Use equal stress for steel/rubber or postpone their numerical comparison to 8.5. Retain the 5,760-cycle task only as optional practice: it counts exposure, not fatigue life. Redraw the comparison vertically with a common initial reference line.

**Exit check:** recovery classification; residual set; nonlinear recovery; why shear observation does not determine bulk modulus; repeated-load failure. Every answer includes the deciding observation. Target roughly 450–600 visible words excluding reveals.

### 8.2 — Force, face, original dimension

**Take:** Guided 02 as the main route, including 84 N/3.5 mm² → 24 MPa, gauge-mark subtraction, shear geometry and 30° cut; ChatGPT 02's imaginary-cut explanation and no-factor-of-three warning; Sol 02's conversion box and optional inclined tangential stress; Ours `stress_body` mode switching.

**Required drawings:** whole rod versus isolated half with equal-and-opposite end/internal arrows; separate longitudinal/lateral dimensions before and after; shear block with top face highlighted and width/thickness/height distinguished; isotropic pressure with inward arrows and geometrically similar outlines; inclined face with a true perpendicular normal and clearly defined θ to the rod axis.

**Required equations:** σ=F/A; εL=(Lf−L0)/L0; εt=Δd/d0; γ=s/h=tanθ≈θ in radians; volume strain ΔV/V0; small elastic bridges τ=Gγ and ΔV/V0=−Δp/B; A_inclined=A0/cosθ and σn=(F/A0)cos²θ. Optional τinclined=(F/A0)sinθcosθ. State Pa, [ML⁻¹T⁻²], and dimensionless strain. Include 1 N/mm²=1 MPa and square/cubic conversion traps.

**Add/fix:** Explain lateral strain now. Fix Sol's transformed normal; do not inherit it as an asset. Keep all original/final marks visible and labels at phone size. Pressure recovery is conditional on the elastic regime; volume-only shape preservation assumes isotropy. Give one compression example with its negative sign, and distinguish a positive volume loss from negative ΔV.

**Exit check:** one transmitted pull; mixed-unit final-minus-initial; strain-type matching including lateral; loaded shear face; pressure-to-volume loss; complementary-angle cut. Target roughly 800–1,000 visible words, with the inclined-cut extension collapsible after its basic construction.

### 8.3 — A proportional range, a modulus, a specimen stiffness

**Take:** Guided 03's readings → graph → rise/run sequence and 125 GPa example; Sol 03's empirical-law wording, corresponding stress/strain pairs and restoring-force sign; ChatGPT 03's changing-ratio test; Ours `hk-der` wire-as-spring derivation, with consistent symbols.

**Assemble:** (1) three increasing small pulls and two calibrated stress/strain readings; (2) σ=Yε and Y=Δσ/Δε in the proportional range; (3) units Pa versus kₛ's N/m and dimensions of modulus; (4) derive kₛ=YA/L; (5) cutting comparison on two vertically stacked sets of axes; (6) nonlinear data followed by an actual return-to-zero observation.

**Add/fix:** Use Y/G/B for material moduli and kₛ for wire stiffness. In the one-third-length example use kshort=3kfull, xshort=xfull/3 and identical strain under the same force/area. Replot those actual ratios. For nonlinear elasticity show one curve with direction arrows for loading and return; omit hysteresis here unless its energy accounting is taught. State proportional limit versus elastic limit without implying they always coincide. Do not infer a material's proportional limit from a small strain number alone.

**Exit check:** one proportional prediction; modulus unit/dimensions; cut-wire Y versus kₛ; constant-ratio test; recoverable nonlinear response. Use new values such as H1–H3 rather than copying a bank stem. Target 500–650 visible words plus worked reveals.

### 8.4 — Read a curve as measurements

**Take:** Sol 04's engineering-stress definition, correct main metal/unloading construction and linear-to-limit caveat; Guided 04's specimen-to-point introduction and calibrated-percent/residual-strain numerical sequence; ChatGPT 04's independent slope/peak comparison; Ours `tt`/`reg` specimen-linked unloading model.

**Required core graphic:** vertical axis F/A0, horizontal axis ΔL/L0; OA straight, AB nonlinear/recoverable, B labelled “yield/elastic-limit marker in this school schematic”, C plastic, D actual maximum engineering stress, E lower-stress later fracture. Unloading from C has the **specified** unloading modulus; in the school constant-Y model it is parallel to OA. Its zero-stress intercept is P and OP is permanent strain. Do not horizontally squash the final graph or place labels on a freehand trace independently of its data.

**Worked sequence:** Guided's 0.025%/30 MPa and 0.075%/90 MPa → Y=120 GPa; a tie explicitly linear to 144 MPa → xlimit=0.90 mm at L0=0.75 m; unloading from 180 MPa at total 0.45%, Yunload=120 GPa → recovered 0.15%, residual 0.30%, lasting extension 2.25 mm. Show the graph intercept and wire lengths corresponding to the last result.

**Add/fix:** Two materials on calibrated common axes must distinguish initial slope and peak independently. Define ductility by plastic strain before fracture and show a brittle comparison; D/E spacing is only a schematic cue. A separate elastomer plot needs a different strain scale, a varying slope and a passive return path. State why necking makes engineering stress fall while strain increases. Do not call every elastic-limit stress a true yield measurement, or every nonlinear curve permanently deformed.

**Exit check:** calibrated Y; A/B/D/E meanings; peak versus fracture; residual intercept; independent slope/strength ranking; ductility; nonlinear recovery. Target 750–950 visible words. Keep measurement and graph labels legible even when the specimen animation is present.

### 8.5 — Core moduli plus complete advanced methods

**Take the core spine from Guided 05:** one wire, one extension, one F–x graph, one energy calculation, then changing the constraint. Use ChatGPT 05's matching-modulus map and compact reference. Preserve Sol 05's full worked advanced methods. Use Ours' top-face highlight, material comparison, lateral-contraction and energy-area models after correcting E14–E19.

**Core route, visible:**

1. Match axial/shear/volume response to Y/G/B; Pa for moduli, Pa⁻¹ for κ, dimensionless ν, J/m³=Pa for energy density. Define linear/small-strain assumptions.
2. Reuse Guided's L=0.80 m, A=0.50 mm², Y=100 GPa, F=25 N: x=0.40 mm, σ=50 MPa, ε=0.00050, U=5.0 mJ, u=12.5 kJ/m³. Mark original gauge length and extension separately. Compare equal force, equal stress and equal strain explicitly.
3. Y=FL/(Ax), kₛ=YA/L, circular A∝d², fixed-volume x=FL²/(YV). Include steel≈200, copper≈110 and aluminium≈70 GPa as approximate room-temperature anchors; separate these from strength.
4. Series with/without a joint load; parallel wires on a horizontal bar. Keep Guided's upper/lower 25/10 N example giving total 0.44 mm. Draw a free body for each segment before writing extensions. Use torque equilibrium if a bar is free to tilt.
5. G=τ/γ using the actual loaded top face; B=−Δp/(ΔV/V0), κ=1/B; ν=−εt/εL using signed strains, with a separately named positive diameter decrease. Derive ΔV/V≈εL+2εt=(1−2ν)εL from three small dimension changes.
6. Derive U as graph area: U=½Fx=½kₛx²; u=½σε=½Yε²=σ²/(2Y). Show extra work as a trapezoid/difference of squares, not the square of the extension difference.

**Advanced methods, all retained on this section with named anchors:**

| Method block | Source to retain | Required result/method |
|---|---|---|
| Measurement and uncertainty | Sol 05 §3; Guided's difference-error exit check | Y=LΔF/(AΔx); convert vernier divisions×least count; absolute errors of both readings add; δY/Y=δΔF/ΔF+δL/L+2δd/d+δΔx/Δx. Retain Sol's 4% worked example. |
| Rigid bar and connected wires | Sol 05 §4 plus Guided's loaded-joint worked example | Common extension only for level compatible attachments; force balance and, where needed, torque balance. Include an equal-tension three-wire diameter-ratio task. |
| Actual tension | Sol 05 §5 | Sagging-cord geometry and 2Tsinθ=mg; bottom-of-circle T=mg+mv²/R, with R≈L stated as a small-extension approximation. |
| Distributed self-weight | Sol 05 §5 | T(z)=Mg+ρAgz and x=MgL/(AY)+ρgL²/(2Y); retain 0.150+0.020=0.170 mm example. |
| Restrained thermal growth | Sol 05 §6 | One rod: F=AYαΔT; several rods: F=ΣαiLiΔTi / Σ[Li/(AiYi)]. Retain the 8 kN example showing opposite signed joint-segment changes whose sum is zero. |
| Shear and torsion | Sol 05 §7; Guided's two-fixed-shaft example | γsurface=rφ/L, C=GJ/L, Jsolid=πr⁴/2, Jhollow=π(R⁴−a⁴)/2; remote-fixed joint φ=T/(C1+C2); failure Tlimit=τlimit J/R; equal-mass hollow/solid comparison. Use T for torque and τ for shear stress. |
| Compression, density and depth | Sol 05 §8, shortened using ChatGPT's summary | Δp=ρfluid gh; ρfinal=ρinitial/(1−Δp/B) for the stated initial-volume approximation; distinguish this from an exact constant differential-B law. Show the sign of ΔV. |
| Gas process | Sol 05 §8; Guided gas worked values | B=−Vdp/dV=np for pVⁿ=C, n=b/a for pᵃVᵇ=C; isothermal p, reversible adiabatic γp; finite isothermal changes use p1V1=p2V2. Generate p–V curves from those equations, not the current Guided paths. |
| Isotropic constants | Sol 05 §9; ChatGPT formula summary | Y=2G(1+ν)=3B(1−2ν), Y=9BG/(3B+G), ν=(3B−2G)/[2(3B+G)]; −1<ν<½ and 0<Y/G<3 for finite positive B,G. Explain negative ν and the incompressible limit. Delete the G≈Y/3 quiz. |
| Energy transfer | Sol 05 §10; Guided's 0.050 m fall example | Slider: ½kx²=½mv²; falling load: mg(h+x)=½kx² with positive root; heat: ΔT=u/(ρc); torsion U=½Tφ and differences of squares; energy density at equal force scales as d⁻⁴. Include worked examples, not only formula cards. |
| Material state/calibration | Sol 05 §2, ChatGPT §9, Guided caution | Temperature/state fixed when comparing geometry; ordinary-metal thermal trend qualified; impurity/annealing changes are not determined by hardness alone; weakened spring balance overreads after zeroing and needs wider equal-load marks. |

**Add/fix:** Use a physically consistent material record across Y, G, B, ν and strength, or explicitly say tables describe different approximate samples. Do not use the current reference steel above its listed yield as an automatically recoverable example. Controls must mark the elastic range and stop claiming x∝F beyond it. Retain only a few representative property anchors in the core; move long tables into a reference reveal. Each advanced block needs its model-selection sentence, full worked calculation and one answered transfer task.

**Delivery target:** roughly 1,100–1,400 words in the core; retain the longer worked-method reference in named collapsible blocks. This is not a request to squeeze Sol's 4,341 visible words into smaller text. The core must reach extension, shear, bulk, ν and energy without passing through the entire torsion/gas reference first.

### 8.6 — Design limits and geometry

**Take:** Guided 06's load → area → limit route and 720 kg stranded-cable example; Sol 06's beam assumptions, actual-I warning and explicit strength/stiffness distinction; ChatGPT 06's design checklist; Ours' beam flip and I-section comparison as selective interactions.

**Required sequence and worked tasks:**

1. Stationary cable: σallow=σy/n, Amin=nMg/σy; count only load-bearing metal. Keep Guided's 120 mm² requirement and five 25 mm² strands, explaining round-up. Radius scales as √n. Distinguish yield from breaking strength; Fbreak=σbreak A is independent of ideal undamaged specimen length. State acceleration/self-weight assumptions.
2. Short hollow posts: shared force W/N, A=π(D²−d²)/4 and signed ε=−F/(AY). Keep Guided's three-post calculation: A=256π mm², stress magnitude 4.97 MPa, strain −4.97×10⁻⁵. Explain why this does not test slender-column buckling.
3. Simply supported rectangular beam, central point load, small elastic deflection, negligible self-weight: δ=Wℓ³/(4bd³Y)=Wℓ³/(48YI), I=bd³/12. Keep 400 N, 1.2 m, 40×60 mm, Y=100 GPa → 0.20 mm; rotate → 0.45 mm, ratio 2.25. Separate predicted ratio from calculation before revealing it.
4. Show compressed upper fibres, neutral axis and stretched lower fibres in a dedicated picture. In another picture show flanges/web and explain efficiency relative to a stated solid/equal-mass comparison. Never insert outer b,d into the rectangular formula for an I-section. Place the inverse-cube plot separately. Explain bending versus buckling, and distributed bearing ends without claiming end-contact area alone determines whole-column capacity.
5. Mountain: use Guided's free-side/internal-plane diagram and Sol's approximation caveat. Distinguish vertical overburden compression with a shear component from hydrostatic compression. Use hscale≈τcritical/(ρg); retain Guided's 108 MPa, 3000 kg/m³, g=6 → 6 km, and doubling gravity → 3 km. Identify this as a textbook order-of-magnitude estimate.

**Add/fix:** Make the crane's chosen steel yield consistent with its cited material record. If a tenfold safety margin is ever specified numerically, calculate and round the required area/radius upward rather than treating “about 3 cm” as an exact safe minimum. Delete Ours' no-strength-loss claim. Retain the beam flip only if the same b,d swap drives the picture, formula and numeric readout.

**Exit check:** safety-factor direction; count metal/round strand number; ideal cutting versus breaking force; hollow-section strain; beam ratio; buckling versus bending; mountain strength versus bulk modulus. Target 850–1,050 visible words plus advanced reveals.

### Acceptance criteria for the combined delivery

- All six pages remain self-contained for their assigned question families. Cross-links are enrichment, not a replacement for a required step.
- Every worked number, quiz key, sign convention and graph comes from a checked underlying model; no unresolved E01–E24 defect is inherited. Passive loading/unloading cannot create net energy. Geometric normals, slopes and landmark positions are checked in rendered coordinates.
- Body text is at least 16 px; critical diagram labels remain at least about 13 px **after scaling** at both 360 and 390 px. Split figures when necessary. No page overflow, clipped formulas, overlapping labels or compulsory sideways reading of ordinary text; wide tables have their own scroll container and cue.
- Offer a clean default font, light/dark support, keyboard/tap-accessible answers and static figure fallbacks. Show physics controls only where changing them resolves a specific question: unload from C, compare materials under a chosen fixed quantity, change wire area, or flip a beam. Do not repeat full transport/speed/reset chrome around every static explanation.
- Check default and expanded content, minimum/maximum slider states and yielded/fractured states. The animation, equation, readout and explanation must use the same assumptions and values.
- Re-run the 30 primary tasks and the additional 8.5 probes against the final section alone, then audit the complete 161-question set for uncovered families. Restore missing source graphics before claiming end-to-end graphical-question success. Use additional changed-data/changed-constraint checks to demonstrate transfer beyond copied examples.
