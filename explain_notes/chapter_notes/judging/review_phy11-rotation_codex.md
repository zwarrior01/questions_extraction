# Review: System of Particles and Rotational Motion

Run: `963acb817711478b825b9fa5814960cd` · 20 November 2026

**Verdict: not ready for independent student use.** The explanations often teach the right decision before the formula, and the worked numerical answers are largely excellent. However, several solutions teach an incorrect conservation or contact argument, some Exemplar questions cannot be answered from their restatements, and multiple diagrams contradict the accompanying physics. Fix these before release; correct arithmetic alone does not make this chapter safe to learn from.

## Scope and verification

I read all nine HTML files, BRIEF_CHAPTER.md and RUBRIC.md. I did not open the Exemplar book or use an online copy. No `guide/`, `questions/*.json`, queue or other maker's notes were supplied. Therefore guide fidelity, question-bank completeness, originality against other material and a comparison between makers cannot be established.

The accompanying [review_checks.py](/home/san/data/notes_pilot/judge6/review_checks.py) runs offline with Python's standard library; [review_checks.json](/home/san/data/notes_pilot/judge6/review_checks.json) records the results. Run `python3 review_checks.py` from this directory. It passes **173 numerical/model assertions**: 128 checks covering the original worked/JEE calculations, all **37 quick checks**, all **28 Exemplar boxes** including duplicates, standard inertia formulas and counterexamples; plus the **45 new transfer questions** below. Inputs are transcribed from the notes; the script is not an automatic extractor or proof of every verbal claim. These are assertions, not 173 distinct original problems. Qualitative or under-specified problems were checked through models and counterexamples, not given artificial numerical “passes.” The SVG coordinate checks are recorded separately.

All HTML files pass a basic nesting check; all 25 inline SVGs parse as XML; all local/fragment links resolve. This is not a full HTML conformance test. I inspected SVG geometry and targeted raster previews. Chromium launch was blocked by sandbox restrictions, so **360 px browser layout, actual browser font metrics and dark-mode screenshots remain unverified**. Phone scores use source layout, scaling calculations and figure inspection, not a claimed device test.

Page references:

| ID | File |
|---|---|
| P01 | [Rigid bodies and centre of mass](/home/san/data/notes_pilot/judge6/pages/01-rigid-bodies-centre-of-mass.html) |
| P02 | [Motion of CM and momentum](/home/san/data/notes_pilot/judge6/pages/02-motion-of-cm-momentum.html) |
| P03 | [Vector product and angular velocity](/home/san/data/notes_pilot/judge6/pages/03-vector-product-angular-velocity.html) |
| P04 | [Torque and angular momentum](/home/san/data/notes_pilot/judge6/pages/04-torque-angular-momentum.html) |
| P05 | [Equilibrium](/home/san/data/notes_pilot/judge6/pages/05-equilibrium.html) |
| P06 | [Moment of inertia](/home/san/data/notes_pilot/judge6/pages/06-moment-of-inertia.html) |
| P07 | [Fixed-axis rotation](/home/san/data/notes_pilot/judge6/pages/07-fixed-axis-rotation.html) |
| P08 | [Angular momentum conservation](/home/san/data/notes_pilot/judge6/pages/08-angular-momentum-conservation.html) |
| P09 | [Revision sheet](/home/san/data/notes_pilot/judge6/pages/09-revision-sheet.html) |

## Scores from the students' side

Scores: 1 poor, 2 substantial problems, 3 usable with help, 4 strong, 5 excellent. These follow the rubric's eight criteria: understanding primarily represents Asha; problem solving and readiness consider both Asha and Ravi. Evidence for every score follows. Coverage scores are judgments against typical chapter tasks, not against the unavailable question bank.

| Page | First understanding | Pictures | Misconceptions | Problem solving | Exam readiness | Correctness | Phone reading* | Coverage |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| P01 | 4 | 2 | 5 | 4 | 4 | 3 | 3 | 4 |
| P02 | 4 | 2 | 4 | 4 | 3 | 2 | 3 | 4 |
| P03 | 4 | 2 | 5 | 4 | 4 | 3 | 3 | 4 |
| P04 | 4 | 2 | 4 | 3 | 3 | 2 | 3 | 3 |
| P05 | 4 | 3 | 4 | 4 | 3 | 2 | 3 | 4 |
| P06 | 5 | 3 | 5 | 4 | 4 | 3 | 3 | 4 |
| P07 | 4 | 2 | 4 | 4 | 3 | 2 | 3 | 4 |
| P08 | 4 | 3 | 4 | 4 | 4 | 2 | 3 | 4 |
| P09 | 3 | 3 | 4 | 3 | 4 | 3 | 4 | 3 |

*Phone scores are provisional for the reason stated above. Correctness includes diagrams, stated conditions and completeness of the problem statement, not only numerical keys.*

### P01 evidence

- **Understanding 4:** Asha gets a balance-point intuition and a prediction before the weighted average; “first moment” arrives later without a clear first definition.
- **Pictures 2:** The 3 kg/5 kg CM is correctly scaled, but the cutout CM and fixed-pin illustration are wrong (D01–D02).
- **Misconceptions 5:** Curved translation, unequal-mass averaging and an empty ring centre each get a direct student question and answer.
- **Problem solving 4:** Easy two-particle → 2D → variable density → cutout is a useful progression for both students; curved-wire transfer is weak.
- **Exam readiness 4:** Recaps, inverse-distance check and four hidden checks help; shape distinctions and density units need tightening.
- **Correctness 3:** The numerical and integral answers check out; the wire element needs a condition, and the cutout drawing gives a different answer.
- **Phone reading 3:** Clear cards and collapsibles, but about 2,085 whitespace-separated words including SVG labels, six open Exemplar solutions, and a nested SVG with labels below 9 px.
- **Coverage 4:** Strong discrete/composite CM coverage; no worked bent/curved wire, triangular lamina or general 3D composite example.

### P02 evidence

- **Understanding 4:** Asha is taught to circle the system before counting forces; the advanced rotational Exemplar questions interrupt that progression.
- **Pictures 2:** Skater force arrows point inward and the boat's CM guide is misplaced; the final passenger is beyond the deck.
- **Misconceptions 4:** Zero impulse versus zero force and momentum versus energy are well separated; the half-wheel answer introduces a new wrong idea.
- **Problem solving 4:** Collision, impulse, boat and explosion calculations are correct and explain the system choice; Ravi lacks a worked 2D example.
- **Exam readiness 3:** Good conservation-condition table and checks, but two Exemplar explanations are unreliable or under-specified.
- **Correctness 2:** The blanket half-wheel torque claim is false; the building/lake classification lacks a scale and tolerance.
- **Phone reading 3:** Consistent 17 px text and collapsed JEE methods help; small nested labels and long open Exemplar explanations weaken the first read.
- **Coverage 4:** Main CM/momentum tools are present; force-time graph application and moving-projectile fragmentation need an explicit transfer example.

### P03 evidence

- **Understanding 4:** The inner/outer-dot story helps Asha; the first cross-product formula would benefit from a small vector-plane picture before the table.
- **Pictures 2:** Turntable tangent arrows are correct but its curved arrow is clockwise; the side-view velocity points in the wrong projected direction.
- **Misconceptions 5:** Thumb versus point velocity, negative alpha versus clockwise motion, and axial offset versus radius are explicitly resolved.
- **Problem solving 4:** Ravi gets off-axis vector velocity and both acceleration components; Asha needs one arbitrary-component expansion and one resultant-acceleration calculation.
- **Exam readiness 4:** Unit-vector cycles, rpm conversion, traps and hidden checks are useful; the graph Exemplar lacks its convention.
- **Correctness 3:** Cross products and accelerations recompute correctly; the diagram and the signed-speed recap do not match that care.
- **Phone reading 3:** Shorter text than most pages, but nested 520-unit SVG labels scale to about 8.1 px at 360 px page width.
- **Coverage 4:** Core vector/angular relations are there; arc length and a worked nonconstant theta(t) example are missing.

### P04 evidence

- **Understanding 4:** “How far does the line miss O?” is an excellent link between torque and particle angular momentum for Asha.
- **Pictures 2:** The central teaching diagram does not put the lever arm perpendicular to the actual force line; the puck diagram is otherwise useful.
- **Misconceptions 4:** Straight-path angular momentum and zero torque versus zero L are explained; the two-path Exemplar falsely asserts opposite L directions.
- **Problem solving 3:** The numerical examples work, but two of three Exemplar boxes give Ravi an unsafe geometry/sign shortcut or an incomplete statement.
- **Exam readiness 3:** Useful component formula and graph-area method; missing figure data make the practice unreliable.
- **Correctness 2:** Lever-arm geometry and the two-path sign argument require substantive correction.
- **Phone reading 3:** Good method cards; small JEE graph text and a text/line collision in the lever-arm drawing limit readability.
- **Coverage 3:** Needs an explicit two-path angular-momentum case split and a complete two-origin torque comparison.

### P05 evidence

- **Understanding 4:** Asha gets a clear reason for needing force and torque balance, followed by a smart-pivot example.
- **Pictures 3:** Couple directions, ladder forces and the beam FBD are useful; beam supports and ladder aspect ratio do not match their numbers.
- **Misconceptions 4:** Pivot force versus pivot torque and adjustable static friction are well taught; the cube explanation wrongly treats failed static contact as complete lift-off.
- **Problem solving 4:** Seesaw → loaded beam → limiting-friction ladder is a strong sequence for both students; applied-force tipping needs a numerical example.
- **Exam readiness 3:** Contact checks are a real strength, but the cube match key and its dynamic interpretation are unsafe.
- **Correctness 2:** The static cube equations are correct within their range; the F>mg conclusion is not justified and can be false.
- **Phone reading 3:** Scannable equations, but a beam sentence extends beyond its SVG and the ladder labels shrink below the brief's target.
- **Coverage 4:** Covers planar equilibrium, couple, CG, ladder and contact limits; lacks a full slip-versus-tip calculation.

### P06 evidence

- **Understanding 5:** Axis → perpendicular distance → square → add is concrete enough for Asha, with a correctly scaled bead comparison.
- **Pictures 3:** Bead and cutout geometry help, but the parallel-axis illustration places the supposed CM axis off the uniform ellipse's centre.
- **Misconceptions 5:** Mass alone, mean radius versus RMS radius, and subtracting inertias about different axes each get a precise correction.
- **Problem solving 4:** Ravi gets catalogue use, both theorems and a full cutout calculation; a composite-rods example would make transfer more reliable.
- **Exam readiness 4:** Axis labels and inertia units are consistently foregrounded; add a compact dimensions/annulus reference and exact finite-piece reasoning.
- **Correctness 3:** Numerical inertias and both theorem conditions are correct; one diagram and the hollow-cylinder/finite-piece assumptions need repair.
- **Phone reading 3:** Catalogue scrolling is contained, but nested diagrams produce small labels and the core route is still followed by several open solutions.
- **Coverage 4:** Broad standard-body/theorem coverage; annulus and bent/composite-rod applications are missing.

### P07 evidence

- **Understanding 4:** Asha gets a useful tool choice: kinematics, dynamics or energy; reversal is explained with signed area.
- **Pictures 2:** Both plotted graphs have inconsistent numerical scales, and the drum's “T on rim” arrow represents the wrong body's force.
- **Misconceptions 4:** Omega zero versus alpha zero, nonconstant alpha, and tension versus mg are addressed; the tension picture undermines the last explanation.
- **Problem solving 4:** Reversal, variable torque, drum and rolling friction span useful JEE types; some Exemplar assumptions are absent from the question.
- **Exam readiness 3:** Correct numerical keys and graph-meaning table; inaccurate graphs and an ambiguous disc orientation make practice less dependable.
- **Correctness 2:** Text arithmetic passes, but diagram physics and essential rolling-model conditions fail.
- **Phone reading 3:** Collapsible methods help; graphs are wide in coordinate space, and expanded JEE/exemplar content is long for a phone.
- **Coverage 4:** Good fixed-axis coverage plus rolling applications; add a two-tension massive-pulley example and a worked general rolling decision.

### P08 evidence

- **Understanding 4:** System + axis + external angular impulse is a sound first route; Asha is then told to conserve L during a strike that changes it.
- **Pictures 3:** Rolling top/contact directions are right, but arrow lengths are not 2:1 and the impact picture needs an explicit positive axis.
- **Misconceptions 4:** Angular momentum versus energy and axle force versus axial torque are well distinguished; the strike instruction is a serious exception.
- **Problem solving 4:** Ravi gets changing inertia, counter-sense impact, disc coupling, point velocity and incline rolling with a friction check.
- **Exam readiness 4:** The conservation/energy table and incline feasibility test are strong; remove the contradictory conservation wording before use.
- **Correctness 2:** The strike solution's arithmetic is right but its named conservation law is wrong; rolling and impact signs need explicit conventions.
- **Phone reading 3:** The main route is well signposted; nested rolling graphics and three open Exemplar solutions remain a substantial scroll.
- **Coverage 4:** Broad conservation and rolling content; more arbitrary rim points, rolling acceleration and an explicitly failed no-slip case would help.

### P09 evidence

- **Understanding 3:** Useful after studying the chapter; a first-contact Asha cannot learn torque or inertia from the analogy map alone.
- **Pictures 3:** The comparison map is readable and useful, but scalar axial L needs a clear label and the map does not test physical geometry.
- **Misconceptions 4:** Ten concise traps cover the important habits; these are corrections, not answered first-person doubt boxes.
- **Problem solving 3:** Seven sprint calculations check recall, but do not require Ravi to choose and combine laws in an exam-style transfer problem.
- **Exam readiness 4:** The formula sheet, axis table and decision map are useful; local conditions, dimensions and a timed mixed check are missing.
- **Correctness 3:** Sprint and quick-check numbers pass; rolling acceleration scope and the energy identity's applicability need clarification.
- **Phone reading 4:** Responsive single-column cards, contained table scrolling and a compact 320-unit map are good source-level choices; browser testing remains outstanding.
- **Coverage 3:** Good summary of formulas, but no cutout recipe, general rolling acceleration, dimensions grid or Exemplar box.

## Correctness findings: text, solutions and conditions

“Error” below includes missing information that makes a stated answer unjustifiable. Minor precision repairs are labelled as such; an unverified source number is not itself proof that a problem is fabricated.

| ID | Page / exact quote | Finding and fix |
|---|---|---|
| C01 | P02, E7.20: “For the half-wheel, mass is not symmetrically distributed about the rotation axis. Maintaining the specified uniform rotation generally requires an external torque” | **False criterion.** A planar semicircular wheel can rotate uniformly about the normal through its CM: that normal is a principal axis, L is axial and constant, and no resultant external torque is needed. Lack of circular mass symmetry does not establish a torque requirement. Specify the actual shape and axis; explain nonprincipal-axis rotation only with geometry that produces transverse L. |
| C02 | P05, E7.17: “If F > mg, N would be negative ... so the cube lifts.” | **Static equations used after static equilibrium has already failed.** Above F=mg/2 the cube can tip, so N=mg−F is no longer valid. An upward edge force greater than mg does not guarantee immediate complete detachment. For the stated cube on a frictionless floor, initially at rest, I_CM=ma²/6, a_CM,y=alpha a/2 and I_CM alpha=(F−N)a/2 give **N=(F+2mg)/5>0**, while alpha=6(2F−mg)/(5ma). At F=2mg, N=0.8mg: the edge remains in contact initially while the CM rises. Retain the static threshold, then analyse tipping dynamics separately; do not call this an established whole-body lift-off condition. |
| C03 | P08, E7.18: “conserve angular momentum about the sphere's CM for the impulsive calculation” | **Wrong law.** The off-centre strike supplies nonzero angular impulse about the CM. Use **Delta L_CM=J(h−R)** with clockwise positive for a rightward strike; initially L=0. The equations below this sentence actually use that impulse law and correctly yield h=7R/5. Replace the instruction, not the answer. |
| C04 | P04, E7.10: “The two angular momenta point in opposite ±z directions ... depends on d₂−d₁” | **Not generally true.** With p₁=+mv i and p₂=−mv i on y=y₁,y₂, L_z=mv(y₂−y₁). If O lies between the paths, the two angular momenta have the **same** sign and the magnitude uses the sum of the unsigned distances. If O is outside, they oppose. Define signed y coordinates or restore a figure and state where A is; do not use a difference of unsigned distances universally. |
| C05 | P03, E7.16: “In the Exemplar's stated angular convention, positive θ corresponds to clockwise rotation.” | **The convention and graph are absent from this page's question.** A positive theta–t slope establishes positive omega, not a universal clockwise direction. Include a self-contained graph and explicit positive sense, or answer “cannot decide CW/CCW without the convention.” The claimed book convention/number is unverified. |
| C06 | P04, E7.12: “P is closer to z′ than to z” and “In the Exemplar geometry ... Answer: (b) and (c).” | **Missing geometry.** Distance from an axis to P does not establish the perpendicular distance to the force line, nor the torque sign. Supply positions, force direction and a right-handed axis convention. For example P=(2,0), F=(5,0), axes through (0,0) and (1,1): the closer axis has torque +5 while the farther has zero. The current key cannot be derived from its restatement. |
| C07 | P05, E7.17: “(a)→(ii), (b)→(iii), (c)→(i), (d)→(iv).” | **Undefined output labels.** The restatement names outcomes without assigning (i)–(iv), so the match key is unusable. Also F>mg is a subset of F>mg/2; explain the intended matching logic and motion stages. Define all labels and repair C02 before retaining a match answer. |
| C08 | P07, E7.25: “A disc ... spins ... about its central symmetry axis perpendicular to its plane and is gently placed on a rough horizontal table.” | **Essential orientation omitted.** The derived a=mu_k g and spin-to-roll time require a disc standing vertically on its rim, axle horizontal, with the chosen spin sense. A disc laid flat has distributed friction and can slow its spin without translating. State the rim-upright model. Also finish the requested contact-speed answer: for clockwise-positive rim rolling, v_bottom=mu_k gt−R[omega₀−(mu_k mgR/I)t], initially −R omega₀ and zero at rolling; for a uniform disc t=R omega₀/(3mu_k g), v_f=R omega₀/3 and omega_f=omega₀/3. |
| C09 | P07, E7.26: “upward on the smaller drum and downward on the larger drum in the standard figure.” | **No figure or senses are supplied.** The relative conclusion—speed up the smaller surface, slow the larger—is sound. Absolute up/down directions require left/right placement and initial rotation arrows. Supply them or give only relative directions; keep final angular-speed magnitudes in ratio 2:1, with opposite rotation senses. |
| C10 | P02, E7.14: “Small means the object's vertical extent is tiny compared with Earth's radius” and “building and shallow pond ... deep lake and mountain” | **Incomplete criterion and unjustified approximate classification.** Both field magnitude and direction matter, so horizontal extent also matters. All four ordinary examples can have CG approximately equal to CM at a suitable tolerance. A 1 km height changes g by only about 0.031%, and 9 km by about 0.283%. State dimensions/accuracy or say exact equality is not guaranteed in any nonuniform field; do not draw a categorical approximation boundary from the nouns alone. |
| C11 | P01, density table: “Thin rod / wire ... dm = λ dx” | **Needs a geometry condition.** This is correct for a straight wire aligned with x, not a general curved wire. Use dm=lambda ds; for a straight x-directed rod ds=dx, and for a circular wire ds=R dphi. This missing distinction blocks the semicircular-wire transfer task. |
| C12 | P03 recap: “its linear speed is ω times its perpendicular distance” | **Signed omega is used elsewhere.** Speed is **abs(omega) r_perp**; an appropriately oriented tangential velocity component can be omega r_perp. Make that distinction explicit, as P09's speed formula already does. |
| C13 | P05: “remain at rest (or keep constant linear and angular velocities)” followed by zero net force and torque | **Overbroad for general 3D rotation.** Constant angular velocity about a nonprincipal fixed axis can require a nonzero torque because L changes direction. Restrict this statement to static/planar equilibrium or fixed principal-axis rotation. For the general statement, zero torque means constant L, not necessarily constant angular-velocity vector. |
| C14 | P07: “rolling without slipping: v_CM=Rω, a_CM=Rα”; P09: “a_CM=R\|α\|” | **Surface, component and sign conditions missing.** Use a stationary straight surface and explicit signs. With +x right and +z out, a wheel rolling right has v_CM,x=−R omega_z and a_CM,x=−R alpha_z. Magnitudes agree in this straight-surface case. No-slip rolling on a curved track does not make the total CM acceleration magnitude R abs(alpha). Add the full point-acceleration relation when discussing contact acceleration. |
| C15 | P09, rolling card: “K=½MV²+½I_CMω²” followed by “Use only when there is no slipping” | **Overrestricts the energy identity.** For planar rigid-body motion this CM decomposition also holds during slipping. No-slip is required for V=R abs(omega), not for the kinetic-energy decomposition. Separate the statements so students can solve slip-to-roll problems. |
| C16 | P07 E7.18 / P08 E7.18: “receives a horizontal impulse” / “struck horizontally”; P07: “pure rolling without energy loss” | **Unstated modelling assumptions.** Specify a rightward applied impulse and negligible tangential floor impulse during the strike. Otherwise the applied impulse alone need not determine both J=mv and the angular impulse as used. Say “no subsequent sliding-friction loss,” rather than guaranteeing no loss in the impact itself. These repairs preserve h=7R/5. |
| C17 | P06, E7.15: “In the hollow cylinder, essentially all mass is at ... R, so I=MR².” | **Thin wall required.** A finite-thickness hollow cylinder has I=M(R_o²+R_i²)/2. Either call it a thin-walled cylinder or use that expression. The solid sphere still has smaller I for the same M and outer R. |
| C18 | P06, E7.5: “compare the same mass element ... distance ... decreases to nearly zero” | **Approximation presented instead of the exact finite-piece argument.** Specify that the piece's centroid is translated onto the axis without changing its shape. Its self-inertia remains: I_before=I_piece,CM+md² and I_after=I_piece,CM, so the exact decrease is md². Individual elements need not all end at the axis or all move closer. |
| C19 | P05, JEE tipping box: “required reaction inside base → equilibrium feasible” | **Only passes one feasibility test.** Also require N>=0, friction within its static limit and all other force balances. Replace “equilibrium feasible” with “passes the tipping/contact-location test; check the remaining contact conditions.” |
| C20 | P01, E7.7: “1 m rod ... ρ(x)=a(1+bx²) ... 3(2+b)/[4(3+b)]” | **Minor dimensional notation repair.** This is the correct numerical SI-coordinate expression when length is set to 1 and the value of b is expressed in m^-2. For a dimensional formula write x_CM=3L(2+bL²)/[4(3+bL²)], with a in kg/m and b in m^-2; require nonnegative density and nonzero total mass. |
| C21 | P09 concept map: “L = Iω”; work/power card: “W_net=Δ(½Iω²)” | **Minor local-scope repair.** The nearby bridge does say axial angular momentum and fixed-axis rotation. Carry those labels into the map/cards: L_axis=I_axis omega; for the displayed work-energy law use rigid rotation about the stated fixed axis. The map must not suggest vector L is always parallel to omega. Label r as r_perp and distinguish net torque from a particular applied torque. |

## Diagram and phone-figure errors

Coordinates here are SVG viewBox units, so the checks are reproducible independently of screen size.

| ID | Page / quote identifying the picture | Error and concrete repair |
|---|---|---|
| D01 | P01: “rotation about a fixed pin”; “off-axis points trace circles around the axis” | The pin at (258,340) is painted **before** an opaque rotated rectangle that covers it. The green sticker (307,353) inverse-transforms to y≈367.51, outside the unrotated rectangle's bottom y=361. The dashed radius-118 arc endpoints are about 87 and 105 units from the pin, so it is not a circle about that pin. Group the body and material stickers under the same transform, draw the pin last, and generate the circular path from its true centre. |
| D02 | P01 cutout: “remaining CM shifts left”; “geometry ... example scale” | Original centre x=250, hole centre x=303, removed fraction 1/4 give **x_CM=(250−303/4)/(3/4)=232.33**, not the plotted 215. The latter depicts roughly −2 cm rather than −1 cm. Put the CM at 232.33 using the actual rounded drawing, or at 232.5 with exact centre offset 52.5. |
| D03 | P02: “before push”; “CM unchanged”; “arrows use real values” | Internal force arrows point **toward** each other, inconsistent with pushing apart. Reverse them. The marked skater positions give CM x=240 before and **236.875 after**, while the CM marker remains at 240. For a final left mass at 145, put the right mass at 398.33 to preserve CM=240. Velocity-arrow lengths 52 and 66 do not represent the stated 1.2:2.0 ratio; either draw them in 3:5 proportion or explicitly mark arrows schematic. |
| D04 | P02 boat: “system CM guide remains fixed” | The symmetric boat and passenger are initially both centred at x=260, so their CM is 260; final boat centre 185 and passenger 385 also give 260. The red guide is at **235**. Moreover, the final deck ends at 295 while the passenger is at 385. One complete repair: passenger starts at 160 and ends at 285; keep boats at their existing positions and put the guide at **222.5**. This preserves boat −75, person +125 and relative walk +200 units while keeping the passenger on the deck. |
| D05 | P03 turntable: “90 rpm counterclockwise”; “same angular sweep” | The curved red arrow runs clockwise near the upper-right quadrant, contrary to the label and upward right-edge velocity arrows. Reverse its sweep and arrowhead. Retain the correct radial ratio 170:68 and tangent-arrow ratio 100:40. |
| D06 | P03 side view: “v = +8j m/s”; “same 2:5 ... ratio” | In an x–z side view, +y is **normal to the picture**, not the horizontal +x direction shown. Use a dot/cross glyph with a declared viewing direction. The drawn perpendicular/axial offsets are 120:240=1:2, not 2:5; use dx=96 for dz=240, or dx=120 for dz=300. |
| D07 | P04 torque picture: “d⊥ = 0.45 sin40°”; “uses the worked values” | O=(90,155), application point=(390,155), force direction=(85,−71). The dashed “force line” direction (163,−257) is not parallel to the force and does not pass through its application point. The supposed perpendicular from O has direction (222,186); its dot product with the force is **5664**, not zero. For an exact 40° force, the correct perpendicular foot is approximately **(213.953,302.721)**. Construct that foot by projection and draw the right-angle marker there. |
| D08 | P04 puck / P08 tangential-impact pictures: right-angle glyphs | The little corner glyphs are displaced below/above the actual intersection instead of joining the vertical lever arm to the horizontal momentum line. Move each corner onto the true perpendicular intersection. The puck's main momentum direction and L into the page are otherwise correct. |
| D09 | P05 beam: “drawn positions are the actual worked values ... 1.5 m from A” | Beam endpoints are x=60,460 but supports/reactions are at **75,445**. Thus the stated 5 m support span and load arm do not match: the load at 180 is only 1.419 m from A on the drawn support scale, giving R_B≈111.08 N rather than 114 N. Place supports, reaction arrows and pivot at 60 and 460. Weight at 260 and load at 180 then match the worked numbers. |
| D10 | P05 ladder: “geometry is a 2.4–3.2–4.0 triangle” | Actual rise/run is 400/320=1.25, instead of 3.2/2.4=4/3. Move the foot from x=110 to 130 while retaining the top at (430,120) and floor y=520; move CG to (280,320), with the floor forces at the new foot. This produces run 300 and rise 400 at one scale. Force directions in the existing sketch are correct. |
| D11 | P06 parallel-axis illustration: “CM axis” | The ellipse is geometrically centred at **(260,175)**, but the marked CM axis passes through **(220,175)**. This can represent a nonuniform body, but no density/asymmetry cue is supplied; it is misleading if read as the usual uniform lamina. Either label/show a nonuniform distribution or put the CM axis and marker at x=260. In the latter repair its separation from x=350 is 90, not 130. This is a missing visual assumption, not proof that an ellipse's CM must always be at its geometric centre. |
| D12 | P07 omega–t: “graph is drawn from ω(t)=8−2t” | It is collinear but not on one consistent pair of numerical scales. Using (0,8)=(70,80) and (4,0)=(350,280), the drawn endpoint (455,355) means **t=5.5, omega=−3**, not (6,−4). One repair: retain t=6 at x=455, use t=4 at x=326.667, and omega=−4 at y=380. Regenerate fills/guides from the same mapping. Written areas 16, −4, net 12 and total 20 rad are correct. |
| D13 | P07 torque–angle: “real linear torque law joining ... (0,1) and (6,5)” | Zero is y=340; tau=1 is y=285 (55 units per N m), while tau=5 is y=105 (47 per N m). No one vertical scale fits. With 47 units per N m, move the first point to **y=293** and retain the last at 105; update the fill and label. The correct work is 18 J. |
| D14 | P07 drum: “T on rim” | Upward arrow is drawn on the hanging cord near the block. The **force of the cord on the disc** is downward at the right-hand rim, producing clockwise torque; upward tension belongs on the block FBD. Draw both bodies' forces separately, including block weight and the axle reaction if showing a full disc FBD. The current aria-label also promises a separate block FBD that is absent. |
| D15 | P08 impact: “incoming L_z is negative”; lump below O moving right | With the earlier +z-out convention, r_y<0 and p_x>0 give **L_z=−r_y p_x=+mvR**, not negative. The disc's curved stroke has no arrowhead. Choosing +z **into** the page and clockwise-positive can make this picture consistent with the arithmetic, but that choice must be explicit. Prefer consistency across pages: +z out, disc CCW, incoming lump above O moving right. Keep the intended counter-sense L contributions +1.8 and −1.0. |
| D16 | P08 rolling: “top ... 5.0 m/s”; “V_CM=2.5” | Directions and contact v=0 are correct, but top/CM arrow lengths are **190/130≈1.462**, not 2. Use lengths 190 and 95, or explicitly label vectors schematic. Several rotation arcs in P01/P04/P07/P08 also have no arrowhead, so a path's drawing order cannot teach spin sense; add arrowheads and the appropriate axis glyph. |
| D17 | P01–P08 nested SVGs; P05 beam: “Since the extra 180 N load is nearer A, expect R_A > R_B.” | At 360 px, main width is 340 px. A typical nested JEE figure has about **280 px** available, so 15-unit text in a 520-unit viewBox becomes **8.08 px**; P01's 540-unit cutout gives **7.78 px**. This fails the brief's roughly 9 px label target. The beam sentence begins at x=105 and measures about 439 units even in regular DejaVu Sans at 15, ending around 544 outside its 520-unit SVG; the styled weight can be wider. Move long explanations into captions, enlarge/reflow labels, and verify actual browser rendering at 360 px in both themes. |

The correct pictures should also be kept: P01's 3 kg/5 kg weighted position; P03's two radii and tangent-speed ratio; P04's horizontal passing puck and into-page L; P05's couple-force directions; P06's bead radii, hoop/disc ordering and cutout radii; P08's rightward top velocity, zero contact velocity, and the note that zero contact velocity does not imply zero contact acceleration.

## Recomputed answers: original worked examples and quick checks

All values below were computed from the given inputs, not accepted from the displayed answers. The separate Exemplar table covers every `.exemplar` box. “Correct” here means the arithmetic/key under the identified physical model; it does not cancel the findings above.

| Page | Worked/JEE calculations, including intermediate checks | End-of-page quick checks, in order |
|---|---|---|
| P01 | Two masses: 5 m; 2D: (1,2) m; lambda=kx rod: 2L/3=1.6 m; cutout: removed fraction 1/4, CM=(−1,0) cm. **All correct.** | 3:1; (2,1) cm; vertical bisector only from symmetry; shift left. **All correct.** |
| P02 | Skaters: −60,+60 kg m/s. Collision: P=13, v=2.6 m/s, K_i=38.5 J, K_f=16.9 J, loss=21.6 J. Push: J=−4 N s, P_f=9, V_f=1.8 m/s, a=−2 m/s². Boat: −1.5,+2.5 m. Explosion: −3 m/s. **All correct.** | −8/3 m/s; g downward; zero endpoint impulse need not mean zero force throughout; horizontal conservation only. **All correct in the stated chapter setting.** |
| P03 | Cross products ±10k; 90 rpm=3pi rad/s, v=0.75pi≈2.356 m/s; off-axis v=8j; a_t=−6j and a_c=−32i m/s². **All correct.** | 0; 2 s; both double; −x. **All correct.** |
| P04 | d=0.289254 m, torque=+3.471053 N m; puck p=4.2 and L_z=−10.5 kg m²/s; triangular angular impulse +6 and L_f=+3; apsis speed 2.5 km/s. **All correct.** | 0; 3 km/s; 0; constant L may be nonzero. **All correct about the specified common fixed reference.** |
| P05 | Seesaw d=0.6 m, R=250 N; beam R_B=114 N, R_A=186 N; ladder length=4 m, N_wall=f=90 N, N_floor=240 N, mu_min=0.375. **All correct for the text geometry.** Tipping box is a necessary contact-location check, with C19 qualification. | 2 N m; weight's moment eliminated; CG shifts toward larger g; 80 N required versus 100 N capacity is not limiting slip. **All correct in the parallel-field/contact models.** |
| P06 | Beads I=0.018, k=0.15 m, K=0.324 J; disc I=0.135, k≈0.212132 m, hoop I=0.270; disc diameter MR²/4, ring in-plane tangent 3MR²/2. Cutout: m_removed=1.25 kg, I_full=0.625, I_piece,CM=0.0390625, I_piece,O=0.1171875, I_remaining,O=0.5078125 kg m². **All correct.** | 4I; hoop; 3MR²/2; cannot use the plane-lamina theorem for a solid sphere. **All correct.** |
| P07 | Stop at 4 s; angle to stop=16 rad=8/pi≈2.54648 turns; after 6 s omega=−4, net angle=12, total=20 rad. Torque-angle work=18 J, omega=sqrt(12)≈3.4641, power≈17.3205 W. Drum I=0.1875, a=4, T=12, alpha=16; v²=6.4, block/disc energies 6.4/9.6 J, total 16 J. **All correct.** Rolling contact equations need C14. | +6 rad/s²; −10 W; net power zero while motor supplies frictional loss; angular impulse versus work. **All correct.** |
| P08 | Rider L=13.5, omega_f=7.5, K_i=16.875, K_f=50.625, added work=33.75 J. Impact L=1.8−1=0.8, I_f=0.8, omega_f=1, K_i=5.2, K_f=0.4, loss=4.8 J. Rolling top/CM/contact: 5/2.5/0 m/s. Incline disc: V²=18, V≈4.24264, a=10/3, f=Mg/6 uphill, mu_min=1/(3sqrt(3))≈0.19245. **All correct for the intended models and signs.** | omega and rotational K halve; incoming L=0; 6 and 0 m/s; solid disc arrives before hoop. **All correct.** |
| P09 | Sprint: x_CM=1.4 m; recoil v=−4 m/s; 45 rpm=3pi/2 rad/s; torque=4 N m; bead I=0.080; alpha=5; conserved-L omega_f=8. Disc-diameter checkpoint MR²/4 correct. **All correct.** | 0; yes; omega/K both halve between rigidly rotating states; 8 and 0 m/s; angular impulse versus work. **All correct.** |

The catalogue formulas also check independently by integration: uniform rod transverse centre/end coefficients 1/12 and 1/3, disc normal 1/2, solid sphere diameter 2/5, thin spherical shell diameter 2/3; thin hoop normal coefficient 1 follows from every mass element having radius R. Radius-of-gyration entries follow from k=sqrt(I/M). Parallel-axis and perpendicular-axis formulas retain their stated CM/parallel and plane-lamina/concurrent-axis conditions. Cross-product order, the puck's negative L_z, the elastic reversal's positive Delta L_x, and the incline friction direction all pass.

## Exemplar provenance and solution audit: every box

**Chapter relevance is not source authentication.** All these topics belong to this chapter's physics, but that does not prove each restatement/number is in NCERT Exemplar. I recognize the bangle item labelled 7.1 and the constant-angular-velocity false-statement item labelled 7.4 as familiar Exemplar questions from memory; even these are not source-verified. Every other exact problem number is **unverified** here. No claim of a forged number is made. The notes should not present uncertain recollections as authenticated book questions: use a clearly labelled original/adapted practice box until provenance can be checked by someone with the book.

| Page | Heading | Provenance judgment without opening the book | Independent solution judgment |
|---|---|---|---|
| P01 | 7.1 | Recognizable memory match, likely genuine chapter item; not source-verified. | **Correct:** (d), uniform bangle centre can be empty. |
| P01 | 7.2 | **Unverified** exact number, materials and candidate geometry. | **Qualitatively correct:** C is the plausible below-centre choice. Uniform sand alone has CM at −3R/8; a centred shell and upper air shift the total toward zero. No exact C coordinate follows without masses/densities. D at −78R/105 is impossible in this model. |
| P01 | 7.6 | **Unverified** exact number/options. | **Correct:** moved first moment −q r_Q makes both coordinates negative, quadrant III. |
| P01 | 7.7 | **Unverified** exact number/options/units. | **Correct algebra:** 3(2+b)/[4(3+b)] in the stated numerical coordinate convention; dimensional version and density restrictions in C20. |
| P01 | 7.22 | **Unverified** exact number; familiar missing-vertex construction. | **Correct:** R_CM=−a/(n−1); checked regular polygons n=3 through 15. |
| P01 | 7.23 | **Unverified**, especially whether these are the original shapes/subparts. | **Correct for these laminas:** half-disc (0,4R/(3pi)); quarter-disc (4R/(3pi),4R/(3pi)). Not the semicircular-wire value 2R/pi. |
| P02 | 7.9 | **Unverified** exact number and rewritten alternatives. | **Correct:** (a),(c). A fixed axis alone does not guarantee full-vector L parallel to omega; p is parallel to v for positive scalar mass. Better placed with P08's axial-component distinction. |
| P02 | 7.14 | **Unverified** number and categorical choices. | **Mixed:** uniform-field criterion is right; “small” must include field direction and an accuracy scale. The named-object classification is not determined as written (C10). |
| P02 | 7.20 | **Unverified**, with potentially material loss of axis/shape information. | Full-wheel CM/internal-force explanation is sound. **Half-wheel conclusion unjustified/false in an allowed planar model** (C01). |
| P03 | 7.3 | **Unverified** exact number and original impact geometry. | **Correct for the restatement:** L_i=−amv i, L_f=+amv i, Delta L=+2amv i. |
| P03 | 7.4 | Recognizable memory match, likely genuine chapter item; not source-verified. | **Correct:** (d) false; rotating with constant omega vector gives alpha=0. |
| P03 | 7.16 | **Unverified** number, absent graph and alleged clockwise convention. | **Under-specified:** positive slope gives positive omega; clockwise answer requires the omitted convention (C05). |
| P04 | 7.10 | **Unverified** exact figure/options. | Individual magnitude mvd₁ is correct. **Unconditional opposite-direction/difference argument is wrong**; use signed coordinates or supply A's location (C04). |
| P04 | 7.11 | **Unverified** exact alternatives. | **Correct as an axis-component compatibility question:** all four situations can give zero net axial torque. Do not upgrade this to every full torque vector being zero. |
| P04 | 7.12 | **Unverified** number and missing figure. | **Not decidable as restated:** (b),(c) rely on unavailable force-line geometry (C06). |
| P05 | 7.17 | **Unverified**, particularly force placement, match alternatives and claimed lift outcome. | Static x=a[(mg/2)−F]/(mg−F), x=a/3 at F=mg/4, and threshold mg/2 are right. **Dynamic lift inference and undefined match key are not** (C02,C07). |
| P05 | 7.19 | **Unverified** exact number. | **Correct:** tau_B=tau_A−a×F_net; zero torque at A need not mean zero at B. Some B along F_net do share zero torque; the answer correctly says “need not.” |
| P05 | 7.21 | **Unverified** exact number and completeness of original question. | **Correct for the question given:** weight produces no torque component along a vertical hinge, although its full torque vector about a point on the hinge can be nonzero. |
| P06 | 7.5 | **Unverified** exact number/options. | Decrease is **correct** for an off-axis piece whose centroid moves to the axis. Replace the point-piece approximation with exact parallel-axis reasoning (C18). |
| P06 | 7.15 | **Unverified** exact cylinder model/number. | Sphere-smaller conclusion is **correct**; I_hollow=MR² needs a thin wall (C17). |
| P06 | 7.27 | **Unverified** exact number, axes and subparts. | **Correct** with side a along x, b along y: ratios b/a<1, a/b>1, and I_zR−I_zS=M(a−b)²/12>0. Define that orientation explicitly. |
| P07 | 7.18 | **Unverified** number and match wording. | **Correct initial spin senses** for a rightward strike: R/2 anticlockwise, R no spin, 3R/2 clockwise; immediate rolling at 7R/5. Those initial spin labels are not a statement about the later final rolling sense. Apply C16 assumptions; “no loss” means no subsequent sliding-friction loss. |
| P07 | 7.25 | **Unverified** exact number/model orientation. | Formula t=R omega₀/[mu_k g(1+mR²/I)] and uniform-disc result are **correct for a vertical rim-supported disc**. Flat-disc interpretation gives different motion; contact-speed answer is incomplete (C08). |
| P07 | 7.26 | **Unverified** exact number and absent standard figure. | **Correct magnitude ratio 2:1**; relative friction effects correct; absolute up/down requires the figure. Support reactions can supply external torque, so blind total-L conservation is unsafe. |
| P07 | 7.28 | **Unverified** exact number. | **Correct:** for a uniform disc pulled through its CM, friction opposes translation, f=F/3, F_max=3mu Mg; assumes horizontal level floor and sufficient static contact. |
| P08 | 7.11 | **Unverified** number; duplicate of P04 box. | **Correct** axis-component cases, as above. Cross-link instead of treating it as fresh practice. |
| P08 | 7.18 | **Unverified** number; adapted subset of P07 box. | **Correct answer h=7R/5, wrong named conservation step.** Use angular impulse about CM (C03,C16). |
| P08 | 7.24 | **Unverified** exact number/subparts; familiar coupled-disc construction. | **Correct:** omega_f=(I₁omega₁+I₂omega₂)/(I₁+I₂); loss=I₁I₂(omega₁−omega₂)²/[2(I₁+I₂)], including counter-rotation. Loss is nonnegative and can be **zero** if initial speeds already agree. |

There are **26 unique labels** in the 28 boxes: 7.11 and 7.18 recur. No boxes labelled 7.8 or 7.13 appear. Without the source, this is an inventory observation, not a claim that every number through 7.28 must be included or that the two absent items have a particular topic.

## “Can they solve it?”: 45 new question types

These are independently written probes, not copied book/bank questions. All numerical answers are checked in the script. This is an expert prediction of transfer after reading, **not an observed trial with real students**. Read each page with earlier chapter pages available; P09 assumes the preceding eight pages have been studied.

**I** = page supplies a reliable method for independent transfer; **G** = method is available but that student probably needs a hint or another worked transfer; **N** = a needed shape/method is not taught explicitly; **M** = an existing statement/picture is likely to mislead. These assess teaching support, not the student's eventual ability.

### P01: position of CM

| Probe | Question and checked answer | Asha / Ravi | Teaching evidence |
|---|---|---|---|
| T1: weighted 2D coordinates | Masses 2,3,5 kg at (−2,0),(4,0),(0,6) m. **CM=(0.8,3) m.** | I / I | Direct extension of Worked 2. |
| T2: variable density | Straight 3 m rod, lambda=kx². **x_CM=3L/4=2.25 m.** | G / I | JEE lambda=kx method transfers by changing integrands. |
| T3: circular cutout | Uniform disc R=4 cm; remove radius-2 cm hole centred at (+2,0) cm. **CM=(−2/3,0) cm.** | G / I | Correct negative-mass algebra, but D02 can confuse the visual check. |
| T4: curved wire | Uniform upper semicircular wire R=0.30 m. Find CM height. **2R/pi≈0.19099 m.** | N / G | Symmetry check gives the line only; dm=lambda R dphi is not taught. |
| T5: distributed triangular plate | Uniform triangular lamina with vertices (0,0),(6,0),(0,3) cm. **CM=(2,1) cm.** | N / G | No triangular-lamina derivation/catalogue entry; averaging vertices needs justification for a uniform lamina. |

**Missing/weak types:** curved and bent wires, triangular lamina, 3D composite mass distributions. Keep the mass-weighted prediction and negative-mass method. Must fix the cutout and pin drawings before Asha uses them as checks.

### P02: motion of CM and momentum

| Probe | Question and checked answer | Asha / Ravi | Teaching evidence |
|---|---|---|---|
| T1: vector CM velocity | 2 kg has v=(3,1), 3 kg has v=(−2,4) m/s. **V_CM=(0,2.8) m/s.** | G / I | Vector identity supplied; no worked 2D velocity example. |
| T2: inelastic collision plus loss | 1 kg at +6 m/s sticks to 2 kg at rest on a smooth track. **v_f=+2 m/s; loss=12 J.** | I / I | Same system/energy distinction as Worked 1. |
| T3: relative displacement | A 60 kg person walks 5 m right relative to a 90 kg initially stationary boat. **Boat −2 m; person +3 m relative to shore.** | G / I | Correct JEE equations; existing passenger drawing is physically impossible. |
| T4: explosion of moving projectile | At its apex a 3 kg projectile has horizontal velocity 6 m/s. It splits: 1 kg is instantly at rest. **Other piece: +9 m/s horizontally; CM acceleration remains g downward.** | G / I | Combine explosion conservation over the instant with the falling-CM check. |
| T5: particle versus CM acceleration | An isolated planar semicircular wheel rotates uniformly about its CM normal. Must asymmetry demand a resultant external torque? **No; that normal is principal and L is constant.** | M / M | E7.20 explicitly teaches the wrong criterion. |

**Missing/weak types:** a worked vector-velocity/explosion example and a force-time area example. The half-wheel needs a corrected shape/axis argument. Keep the component-wise impulse table and boat displacement equations.

### P03: vector and angular kinematics

| Probe | Question and checked answer | Asha / Ravi | Teaching evidence |
|---|---|---|---|
| T1: arbitrary cross product | A=2i+3j, B=4i−j. **A×B=−14k.** | G / I | Unit cycles and distributivity suffice; one expanded numerical example would help Asha. |
| T2: rpm and radius | 120 rpm, r_perp=0.15 m. **v=0.6pi≈1.885 m/s.** | I / I | Directly taught. |
| T3: axial offset | omega=3k rad/s, r=2i+4k m. **v=6j m/s.** | M / I | Formula/example are right; side-view arrow points along the wrong projected axis. |
| T4: resultant acceleration | omega=4k, alpha=−3k, r=0.5i in SI units. **a=−8i−1.5j m/s²; magnitude=sqrt(66.25)≈8.139 m/s².** | G / I | Both perpendicular components are taught; vector addition/magnitude is left to transfer. |
| T5: nonconstant angular rate | theta=2t³−3t² rad; CCW positive. At t=2 s? **omega=12 rad/s; alpha=18 rad/s²; CCW and speeding up.** | G / I | Derivative definitions support Ravi; no worked functional example for Asha. |

**Missing/weak types:** a worked component expansion, theta(t) differentiation, resultant acceleration and explicit s=r_perp theta. Keep the axis-offset cancellation and slowing-rotor sign doubt.

### P04: torque and angular momentum

| Probe | Question and checked answer | Asha / Ravi | Teaching evidence |
|---|---|---|---|
| T1: Cartesian torque | r=(0.3,0.4) m, F=(10,−5) N. **tau_z=−5.5 N m.** | G / I | Component formula is present; an arbitrary-component worked example is absent. |
| T2: straight-line L | A 2 kg particle moves at 3 m/s along +x on y=2 m. **L_z=−12 kg m²/s.** | I / I | Passing-puck example transfers directly. |
| T3: angular impulse graph | Torque rises linearly from 2 to 6 N m in 3 s; L_i=−4. **Delta L=12, L_f=8 kg m²/s.** | G / I | Triangle-area method extends to a trapezium. |
| T4: origin between opposite paths | Equal momenta: +4i on y=+1 m, −4i on y=−2 m. **L_total,z=−4−8=−12 kg m²/s.** | M / M | E7.10's unconditional opposite-L claim leads to a difference instead of this sum. |
| T5: closer point versus lever arm | F=5i N acts at P=(2,0) m. Compare normal axes through A=(0,0), B=(1,1). **tau_A=0, tau_B=+5 N m, although B is nearer P.** | M / G | Correct formula permits the answer; E7.12's missing-figure shortcut makes distance-to-P seem decisive. |

**Missing/weak types:** both origin-between and origin-outside parallel-path cases; a complete two-axis force-line diagram; numerical Cartesian torque. Keep the “miss distance” concept after its main diagram is repaired.

### P05: equilibrium and feasible contact

| Probe | Question and checked answer | Asha / Ravi | Teaching evidence |
|---|---|---|---|
| T1: seesaw and reaction | Light bar: 80 N at 0.30 m left of pivot; 120 N on right. **d=0.20 m; reaction=200 N.** | I / I | Both balances explicitly taught. |
| T2: loaded beam | 4 m uniform beam weighs 100 N; 200 N added 3 m from A. End supports. **R_B=200 N, R_A=100 N.** | I / I | Text method transfers; diagram coordinates still need repair. |
| T3: limiting ladder friction | Uniform 5 m ladder, base 3 m, top 4 m, weight 300 N, smooth wall. **N_wall=112.5 N; mu_min=0.375.** | G / I | Direct JEE method with new numbers. |
| T4: slip versus tip | Block weight 100 N, base width 0.40 m; horizontal push at height 1 m; mu_s=0.5. **Tip threshold 20 N, slip threshold 50 N; tipping occurs first.** | G / G | General balance/contact rules exist, but no numerical comparison of these competing thresholds. |
| T5: invalid lift inference | Uniform cube initially at rest on a frictionless floor; upward force 1.2mg at far edge. Does its entire base immediately leave the floor? **No: initial edge contact can have N=0.64mg; alpha=1.68g/a.** | M / M | E7.17 incorrectly uses N=mg−F beyond the static regime. This is the harder contact/dynamics boundary probe. |

**Missing/weak types:** numerical horizontal-push tipping versus sliding, loss of one support reaction, and clearly separated static/dynamic cube cases. Keep smart pivots and the static-friction feasibility check.

### P06: moment of inertia and axis choice

| Probe | Question and checked answer | Asha / Ravi | Teaching evidence |
|---|---|---|---|
| T1: unequal radii and RMS | Two 0.20 kg beads at radii 0.10 and 0.30 m. **I=0.020 kg m²; k=sqrt(0.05)≈0.22361 m.** | I / I | Correct definition extends the symmetric worked example. |
| T2: shifted rod axis | Uniform 3 kg, 2 m rod about a transverse end axis. **I=4 kg m².** | I / I | Catalogue and parallel-axis theorem agree. |
| T3: diameter versus in-plane tangent | Uniform disc M=2 kg, R=0.40 m. **I_diameter=0.080; I_tangent,in-plane=0.400 kg m².** | G / I | Both theorem conditions and the ring-tangent analogue are given. |
| T4: cutout, then new CM axis | Original disc M=8 kg, R=0.40 m; remove r=0.20 m hole centred 0.20 m right. **I_original-axis=0.520; x_CM=−1/15 m; I_new-CM-normal=37/75≈0.49333 kg m².** | G / I | Requires chaining P01's CM with P06's same-axis subtraction and parallel shift. |
| T5: composite rods | Two 1 kg, 1 m thin rods form an L from a common endpoint. Normal axis through corner, then through their CM? **I_corner=2/3; CM=(0.25,0.25) m; I_CM=5/12 kg m².** | G / G | The tools are present, but no worked composite-rods assembly shows what to add before shifting. |

**Missing/weak types:** bent/composite rods, finite annulus and a cutout followed by a shift to the remaining body's CM. Keep the RMS explanation and complete numerical cutout example.

### P07: fixed-axis dynamics and frictional spin-to-roll

| Probe | Question and checked answer | Asha / Ravi | Teaching evidence |
|---|---|---|---|
| T1: reversal | omega₀=6, alpha=−3 in SI units for 4 s. **omega_f=−6; signed angle=0; total angle=12 rad.** | I / I | Written reversal method is strong despite the erroneous original graph. |
| T2: net torque versus motor torque | I=2 kg m², motor torque +5, friction torque −1 N m, rest initially; after 3 s? **alpha=2, omega=6, net work=36 J.** | G / I | Net torque is emphasised; combines dynamics and energy. |
| T3: variable torque with angle | tau=2+theta N m from theta=0 to 4 rad; I=4, initially rest. **W=16 J; omega=sqrt(8); endpoint net power=6sqrt(8)≈16.971 W.** | G / I | Trapezium/work method directly applies. |
| T4: massive drum | I=0.20 kg m², R=0.20 m, hanging mass 2 kg, g=10, no slip. **a=20/7 m/s², T=100/7 N, alpha=100/7 rad/s².** | G / I | Correct separated-body equations; drum-force picture needs correction. |
| T5: spin into rolling | **Vertical rim-supported** uniform disc R=0.30 m, clockwise omega₀=20, v_CM=0, mu_k=0.20, g=10. **t=1 s; v_f=2 m/s; omega_f=20/3 rad/s; contact speed zero.** | G / I | E7.25 formulas work once the omitted orientation is explicitly supplied. |

**Missing/weak types:** two different tensions over a massive pulley, a complete block/disc FBD and explicit during-slip contact velocity. Keep signed angular area, work-angle choice and the numerical energy check for the drum.

### P08: conservation and rolling transfer

| Probe | Question and checked answer | Asha / Ravi | Teaching evidence |
|---|---|---|---|
| T1: changing I and work | I changes 3→1 kg m², omega_i=4, negligible external axial torque. **omega_f=12 rad/s; rotational-energy increase=48 J.** | I / I | Direct rider example. |
| T2: signed impact with energy loss | Disc I=0.50, omega=+4; 0.50 kg point lump at 4 m/s strikes tangentially at R=0.50 m in the opposite sense and sticks. **omega_f=+1.6 rad/s; energy loss=7.2 J.** | G / I | Sign-first text method works; picture needs a declared axis. |
| T3: counter-rotating discs | I₁=1, I₂=3; omega₁=+6, omega₂=−2. Press together without external axial torque. **omega_f=0; energy loss=24 J.** | G / I | Full signed formula and loss expression are supplied. |
| T4: arbitrary rolling point/acceleration | Wheel R=0.50 m rolls right steadily at 3 m/s. Rightmost rim point velocity? Contact-point acceleration? **v=(3,−3) m/s, speed=3sqrt(2); instantaneous material contact-point acceleration=18 m/s² upward.** | G / I | Vector velocity addition plus the contact-acceleration note support transfer; a worked acceleration picture is absent. |
| T5: change rolling body | Uniform solid sphere rolls from rest down a 30° incline through vertical drop 1.4 m; g=10. **a=25/7 m/s², V=sqrt(20) m/s, mu_min=2/(7sqrt(3))≈0.16496.** | G / I | Disc derivation transfers using I/(MR²)=2/5 from P06. |

**Missing/weak types:** explicit non-rolling failure, arbitrary contact/point acceleration, and a worked impulse-versus-conservation choice. Keep the energy/torque table and incline friction test; repair the sphere strike instruction.

### P09: mixed revision

| Probe | Question and checked answer | Asha / Ravi | Teaching evidence |
|---|---|---|---|
| T1: CM plus inertia cutout | Uniform disc M=4 kg, R=2 m; remove radius-1 m hole centred 1 m right. **x_CM=−1/3 m; I_about-original-normal=6.5 kg m².** | G / I | Needs P01/P06; revision sheet has no cutout recipe of its own. |
| T2: distinguish force and momentum cross products | At r=(2,1) m, F=(3,−4) N; separately a 2 kg particle there has v=3i m/s. **tau_z=−11 N m; L_z=−6 kg m²/s.** | G / I | Formula cards suffice, but sprint never makes the student choose these two different cross products. |
| T3: two equilibrium equations | 6 m uniform beam weighs 120 N, extra 60 N at 4 m from A. **R_B=100 N, R_A=80 N.** | G / I | Uses the earlier worked beam; formula sheet lists balances but offers no mixed equilibrium sprint. |
| T4: connect torque to stopping angle | I=2, omega₀=10, constant net brake torque −5 N m. **stop time 4 s; angle 20 rad.** | G / I | Requires choosing dynamics then kinematics; current sprint asks them separately. |
| T5: rolling energy and point speeds | Uniform 2 kg disc, R=0.50 m, rolls without slipping at 4 m/s. **Total K=24 J; top speed 8 m/s; contact speed 0.** | G / I | Formula sheet combines the needed identities once the rolling scope is repaired. |

**Missing/weak types:** timed mixed-law selection, cutout recipe, unit/dimension discrimination and a question where the tempting conservation law fails. The five probes above would be a much stronger exit task than seven isolated substitutions.

## Brief compliance

| Page | Tables | `.flow` | `.exemplar` | Collapsible `.jee-method` | First-person `.doubt` | Hidden end checks |
|---|---:|---:|---:|---:|---:|---:|
| P01 | 2 | 1 | 6 | 2 | 3 | 4 |
| P02 | 1 | 1 | 3 | 2 | 3 | 4 |
| P03 | 1 | 1 | 3 | 2 | 3 | 4 |
| P04 | 1 | 1 | 3 | 2 | 2 | 4 |
| P05 | 1 | 1 | 3 | 2 | 2 | 4 |
| P06 | 1 | 1 | 3 | 2 | 3 | 4 |
| P07 | 1 | 1 | 4 | 2 | 2 | 4 |
| P08 | 1 | 1 | 3 | 2 | 2 | 4 |
| P09 | 1 | 1 | 0 | 2 | 0 | 5 |

- **Tables and flowcharts:** present on every page. Tables have local horizontal-scroll containers. Some “decision” flows are linear rows with alternatives rather than actual yes/no branches; add branches where choosing the wrong conservation law is the main risk.
- **Core route plus JEE methods:** P01–P08 explicitly identify a core route and have two named, collapsible “JEE method” sections linked in the contents. P09 has two “JEE checkpoint” sections, but neither has an ID/direct contents link; the contents points only to the surrounding standards section. Add direct links and consistent method naming.
- **Core length:** first intuition/definition/easy example/transfer/recap is generally present. However, the Exemplar bank is open on the main path. Keep the recap and exit check reachable without scrolling through every long solution; make practice solutions individually revealable, and explicitly link them from the contents. P01 is especially long for Asha's first contact.
- **Doubts:** P01–P08 pass. P09 has ten mistake/correction boxes but no first-person doubt and answer; this misses the literal every-page requirement. Add a short “Which law do I use when both translation and rotation happen?” doubt.
- **Quick checks:** every page has the required 3–5 end questions with hidden `<details>` answers. Existing keys pass in their intended contexts. More checks should force a decision rather than only recall a formula.
- **Exemplar requirements:** P01–P08 hit the 3–8 count target; P09 has none. There is no explicit revision-page exception in the brief. Either document that exception or add appropriate review practice. More seriously, source certainty is not demonstrated; incomplete options/figures violate self-contained restatement. P05's roman match labels are undefined. Many boxes have no MCQ options because they are presented as short answers, which is acceptable only if that is their actual source form. Exact source fidelity remains unverified.
- **Placement:** P02's rotational-direction item 7.9 and half-wheel torque discussion are better placed after torque/axial L is introduced; CG/CM 7.14 belongs naturally with P05. Duplicated 7.11 and 7.18 should be linked/revisited deliberately, rather than counted as independent chapter coverage.
- **Decision before substitution:** a strong recurring habit, especially system boundary, common origin, axis choice and static-friction limit. It is not maintained in P08's strike instruction and is weakened where missing figures are replaced by “in the Exemplar geometry.”
- **Numerical pictures:** fails for the geometry/scales listed in D01–D16. Correct perpendicular geometry and equation-generated graph coordinates are explicit brief requirements, not optional polish.
- **Phone format:** self-contained HTML, inline CSS/SVG, viewport meta tags, responsive one-column layouts and system sans-serif fonts are present. No external resources were found. File sizes range **19,178–26,762 bytes**, far below 400 KB. Previous/next links resolve, with sensible chapter start/restart endpoints.
- **Light/dark:** all nine pages include `prefers-color-scheme` and explicit `html[data-theme="light"]` / `html[data-theme="dark"]` overrides, and SVGs generally use theme-aware colours. This passes the source requirement; visual contrast and actual dark rendering were not browser-verified.
- **Phone geometry/readability:** nested SVG font sizes fail the approximate 9 px requirement; at least one SVG line is clipped. Source rules suggest contained table scrolling, but page-level no-overflow at 360 px is still unverified. Run an actual mobile browser check after repairs.
- **Fresh writing/new numbers/guide fidelity:** cannot be verified against absent guide, source bank or other maker. The numerical examples are internally consistent; this does not establish originality. Queue, branch and commit instructions describe the original authoring workflow and are not applicable to this requested review.

## Top 10 fixes, ordered by student impact

1. **Correct the named law in the sphere-strike solution (P08, C03).** Teach angular impulse about CM, with the applied strike included. Preserve the correct 7R/5 result and state the impact assumptions on both pages.
2. **Replace the cube's lift-off/matching explanation (P05, C02,C07).** Separate static balance from post-tipping dynamics; define every match label. This is exactly the kind of plausible argument Ravi may memorise and reuse incorrectly.
3. **Rebuild the torque lever-arm picture from projection coordinates (P04, D07).** Asha should see one actual force line, an actual perpendicular and an unambiguous torque sense.
4. **Repair the two-path angular-momentum solution and supply missing question geometry (P04/P03/P07, C04–C09).** Show inside/outside origins; restore the theta convention, two-axis force diagram and drum orientations. Every exercise must be answerable from its own page.
5. **Remove the asymmetric-half-wheel torque rule (P02, C01).** Explain principal-axis geometry or keep only the sound individual-particle/CM acceleration distinction.
6. **Correct force and velocity directions in the remaining key diagrams (P02/P03/P07/P08).** Outward skater push; normal-to-plane side-view velocity; downward rim tension; explicit impact axis and true rotation arrowheads.
7. **Regenerate all claimed numerical geometry/graphs from one scale (D01–D04,D09–D13,D16).** Fix CM positions, keep the passenger on the boat, align beam supports, use the proper ladder ratio and CM axis, and plot both P07 graphs from equations.
8. **Make rolling conditions and energy applicability precise (C08,C14–C16).** State stationary straight surface, rim-upright disc and sign convention; keep the CM energy decomposition available during slipping. Show contact slip speed evolving to zero.
9. **Resolve Exemplar provenance and restatement completeness.** Mark doubtful numbers unverified; relabel uncertain recollections as original/adapted practice until authenticated. Remove false authority from solutions that currently refer to missing book figures.
10. **Finish the phone/transfer pass.** Enlarge nested labels to at least about 9 px, move long text out of SVGs, test 360 px light/dark with every collapsible open, and add the highest-value gaps: curved-wire element, slip-versus-tip example, composite rods and a mixed-law exit set. Add P09's doubt and direct JEE links.

## What to keep, and how to finish

Only one maker was supplied, so there is **no defensible maker winner or overall ranking**. The most useful page as a teaching model is P06, after its axis diagram and assumptions are fixed; this does not make its present release ready. The strongest reusable ideas are P01's prediction before CM calculation, P02's impulse-versus-force table, P03's axial-component cancellation, P04's miss-distance analogy, P05's smart pivot plus contact check, P06's RMS/cutout method, P07's law-selection explanation, P08's separate energy check and incline friction test, and P09's decision map.

For Asha, these notes can build understanding when the first picture agrees with the explanation, unfamiliar terms are introduced gently, and the core route reaches a check quickly. For Ravi, they can support many typical calculations, but confidence depends on explicit systems, axes, signed quantities and contact models. The current failures occur precisely at those transfer boundaries: a correct final number is attached to the wrong law, an omitted figure supplies an unstated assumption, or a drawing supplies different data from the text.

For future chapters, retain the intuition → decision → easy example → transfer example → recap route; put longer methods and revealed practice nearby. Before release, independently recompute every answer, generate numerical figures from shared equations/coordinates, and run five varied transfer probes per page. Keep a separate record of source confidence so an invented/adapted exercise is never accidentally labelled an authenticated Exemplar.

**Release decision:** hold for correction and a mobile-browser recheck. Most numerical content can be retained, but the conservation/contact errors, missing problem data and misleading figures must be fixed before students rely on these pages without a teacher.
