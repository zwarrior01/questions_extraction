# Section 6.2 — Centre of mass: teaching plan

## Decision and rationale

Merge A's ruler-and-clip story, accessible core route, contribution ledger and distributed applications with B's method-selection spine, component expansion and precise Exemplar setups. Both critiques support keeping the unequal vertex particles visibly distinct from a filled uniform triangular sheet, and spreading Exemplar work after its prerequisites. Reject B's single final problem dump and split A's crowded last teaching turn into shape reasoning, changed distributions and integral applications. Use seven teaching turns plus an assembly turn (eight prompts total).

Use the Creative's linked Line/Triangle explorer as the main animated SVG lab; retain the refinement animation and strip-to-median reveal because each answers a different conceptual difficulty. Teach first through a prediction, picture, explanation and application; bring the method flowchart together after the methods have meaning. Give a short retrieval question with explained feedback at each teaching turn. Depth has no length cap.

## Grounding and scope

Read README.md, roles/lead.md, playbooks/lead.md, playbooks/prompts.md, chapter_plan.md, source/6.02.md, 01_creative.md, both proposals, both critiques, exemplar/map.md and toolkit.md. Source/6.00-intro.md assigns summary item 8 and NCERT Exercises 6.1, 6.2 and 6.15 here through chapter_plan.md. Incorporate them; keep the exercise numbers distinct from source Examples 6.1–6.3 and Exemplar 7.N. ChatGPT alone writes the page.

The official Exemplar URL timed out during planning; the supplied local exemplar/keep307.pdf was inspected visually on PDF pages 1–2 for Figs. 7.1 and 7.3, with the supplied text/map for the assigned problems. Writer must inspect the linked PDF for figures, using the repository copy if needed. Preserve the printed R/2 annotations in Fig. 7.1 without inferring dimensions from an approximate sketch. Redraw figures as inline SVG; do not substitute a guessed diagram or screenshot. Map answers are checks, not authority over independent reasoning.

Core route: mass-weighted position → separate coordinate sums → vector compression and CM-origin cancellation → continuous elements and symmetry → lamina/composite shapes. Label the nonuniform rod, missing-vertex vector shortcut and half/quarter-disc integrals as JEE/extra depth. Preserve all assigned solutions in the page even when the core route bypasses them. Limit balancing intuition to uniform gravity; detailed CG and torque treatment belongs to 6.8, and CM dynamics to 6.3.

## Eight-turn sequence and source coverage

| Turn | Single teaching move | Coverage and applications |
|---|---|---|
| 1 | Make the shifted balance point calculable | Ruler/clip hook; Fig. 6.7 with O, C, masses and signed positions; weighted-mean definition (6.1), equal-mass midpoint, n-particle sum (6.2), sigma/index/common origin and M. Line lab and easy equal-mass versus 1:3 example at 0 and 10 m. |
| 2 | Carry the same bookkeeping into coordinates and vectors | Eqs. (6.3a,b), equal-three-mass centroid; source Example 6.1/Fig. 6.9, all coordinates, units and results. Triangle lab; Eqs. (6.4a–d), definitions of r_i and R, right-handed axes, expand/recombine components, vector-sum meaning; choose CM origin so sum m_i r_i=0. NCERT Exercise 6.2 (HCl). |
| 3 | Let elements become continuous, then cancel symmetric pairs | Closely packed particles, continuous approximation, Delta m_i coordinate sums, refinement of denominator and all three numerators; (6.5a,b), (6.6) vector and coordinate identities. Homogeneous definition, thin-rod dimensions and Fig. 6.8; equal mirrored elements and thick rods of circular/rectangular section, ring, disc, sphere. Refinement/pairing animation; Exemplar 7.1 and 7.2; NCERT Exercise 6.1. |
| 4 | Locate filled-shape CM by strips and pieces | Source Example 6.2/Fig. 6.10: general uniform triangle LMN, strips parallel MN, midpoint locus median LP, repeat MQ/NR, centroid G. Comparison with unequal/equal vertex masses. Example 6.3/Fig. 6.11: 3 kg L of three 1 m squares; centres, 1 kg each, X=Y=5/6 m, diagonal OD symmetry; explicit unequal-square-mass formula with each square internally uniform. |
| 5 | Update first moments when mass is relocated or removed | Exemplar 7.6 with inherited 7.5 geometry (without teaching its inertia question); Exemplar 7.22 missing n-gon vertex; NCERT Exercise 6.15 circular hole, uniform-gravity CG=CM qualification. Contrast actual denominators and signs; prediction and diagrams before arithmetic. |
| 6 | Apply the continuous rule to a nonuniform rod | Exemplar 7.7, density a(1+bx^2), length 1 m; define mass element and units, separately integrate total mass and first moment, simplify and justify every MCQ option; b=0 check. Mark extra depth. |
| 7 | Choose an area element and integrate a curved lamina | Exemplar 7.23 half-disc and quarter-disc, symmetry/axes, polar element, limits, evaluated integrals and checks. Finish compact formula comparison, method-choice flowchart, mixed retrieval with explained answers, summary item 8 and bridge to 6.3. |
| 8 | Assemble and verify this section only | Exact HTML path, working labs and full coverage; mark queue T02 done after verification, commit only on chatgpt/explain-notes. |

This mapping includes every source equation (6.1)–(6.6), all special equal-mass cases, all first-moment identities, all examples and Figs. 6.7–6.11. Source narration must be paraphrased and explained, not pasted as a coverage list.

## Lab specifications

### Linked Line/Triangle weighted-average explorer

Responsive inline SVG with large Line/Triangle tabs, labelled controls below the picture, reset, play/pause and a useful paused state. Use stepped or smoothly animated mass sweeps whose readouts and CM are always calculated from the currently displayed masses, never eased independently. Line positions span -5 to 10 m; start at 0 and 10 m. Two mass sliders span 1–10 kg in 1 kg steps. Drag positions with equivalent accessible sliders; retain signed coordinates even when particles cross or coincide. Live ledger shows masses, positions, signed first moments (kg m), totals and X; the CM stays between positive-mass particles. Draw first-moment contributions in a separately labelled ledger/scale, not as physical force or position arrows.

Triangle tab fixes O=(0,0), A=(0.5,0), B=(0.25,0.25 sqrt(3)) m. Use independent 50–1000 g mass sliders in 50 g steps, 100/150/200 g source preset and equal-mass preset. Show M, each m_i x_i and m_i y_i, sums and (X,Y), plus distinct CM and geometric-centroid markers. Exact source preset yields (5/18,sqrt(3)/9) m. Mark the vertices as point particles and outline as a guide, not a lamina. Radius scales with square root of mass so marker area conveys mass; numeric labels remain authoritative. Coincident CM/centroid or particle markers need separated labels/leader lines.

### Sum-to-integral and symmetry reveal

Uniform rod centred at origin; refinement steps use 2,4,8,16,32 total equal elements, paired at opposite positions. Play/pause, step, reset and highlight-pair controls. Show sums of mass and coordinate first moments tending separately to their integrals; show pair contributions cancelling. Explain that the weighted-mean limit holds for nonsymmetric distributions too: cancellation is this rod's special feature. Keep dense element labels in a separate selected-element readout. Extend to small labelled static views of homogeneous ring, disc, sphere and thick rods, pairing equal dm at r and -r.

### Triangle strip reveal

Use a general scalene uniform lamina so the median argument does not depend on an equilateral outline. Step/play strips parallel to MN; highlight their midpoints on LP, then overlay the other medians and G. Label strip elements as internally symmetric, not equal in mass to one another. A separate comparison shows source unequal vertex particles, three equal vertex particles and the filled uniform lamina; the latter two share a centroid for different distributions. Keep L-lamina dimensions and square centres in a separate static diagram.

## Solution contract and independent checkpoints

Every worked solution, including qualitative shape examples, follows Given (symbols, units, implied assumptions); To find; Picture; Idea (why this method and why the tempting alternative fails); numbered Steps (one move each: equation, substitution with units, simplification); boxed Answer; Check; Common mistake. Qualitative solutions use reasoning steps rather than invented numbers. MCQs reproduce actual options and justify each individually.

| Item | Checkpoint, not a replacement for derivation |
|---|---|
| Easy line | Equal masses at 0,10 m: 5 m; 1 kg and 3 kg: 7.5 m. |
| Source Example 6.1 | 100/150/200 g at O/A/B: (5/18,sqrt(3)/9) m; not geometric centroid. |
| Source Example 6.2 | Uniform triangular lamina CM at medians' concurrence; symmetry of each strip establishes a median constraint. |
| Source Example 6.3 | Square centres (1/2,1/2),(3/2,1/2),(1/2,3/2) m; equal masses yield (5/6,5/6) m. For masses m1,m2,m3, X=(m1+3m2+m3)/(2M) m, Y=(m1+m2+3m3)/(2M) m; X=Y only when m2=m3. |
| Exemplar 7.1 | (d) Bangle; empty centre is outside material, not necessarily outside outline. |
| Exemplar 7.2 | (c) C. Axial symmetry and sand below centre; combine shell at B with sand CM below B; bound the composite location and reject A/B/D using the actual sketch. Do not infer a unique numerical CM without masses. |
| Exemplar 7.6 | (c) III; new first moment = -m_Q r_Q; total mass M unchanged. The moved finite piece is centred at origin in the intended setup; distinguish its CM from all its particles being at origin. |
| Exemplar 7.7 | (a), 3(2+b)/[4(3+b)] m in the textbook numerical-metre convention. Show the dimensionally explicit L form: X=L[1/2+bL^2/4]/[1+bL^2/3], L=1 m, b in m^-2. If density means volume density, constant cross-sectional area cancels in dm=rho A dx; otherwise state linear-density convention. Require nonnegative density and positive mass. |
| Exemplar 7.22 | R=-a/(n-1), actual mass (n-1)m. Complete polygon vector sum vanishes; remaining sum is -a. Check n=3 or a simple square. |
| Exemplar 7.23 | Half-disc above x-axis: (0,4R/(3pi)); quarter-disc first quadrant: (4R/(3pi),4R/(3pi)). dm=sigma r dr dtheta; M differs by factor two; both point coordinates satisfy material bounds. |
| NCERT Exercise 6.1 | Uniform sphere, cylinder, ring and cube at geometric centres; ring shows CM can be outside material. |
| NCERT Exercise 6.2 | H at x=0, Cl at d=1.27 angstrom; X=(35.5/36.5)d approximately 1.235 angstrom from H, 0.0348 angstrom from Cl. |
| NCERT Exercise 6.15 | Full disc mass M, removed disc M/4 at +R/2; actual remaining mass 3M/4. CM=-R/6 along centre line, away from hole. CG comparison assumes uniform gravitational field. |

## Teaching aids and safeguards

- Contribution ledger makes denominator, zero terms and signed coordinate products explicit. All coordinates use a stated common origin. Negative coordinates are not negative physical masses.
- Expand the vector sum into three scalar components before compressing it. The CM-origin identities express cancellation, not coincident particles. Define every symbol, sigma range, density and mass element.
- Homogeneous means uniformly distributed mass; outline symmetry alone is insufficient. Symmetric nonuniform mass distributions may also have a central CM when mirrored masses match.
- Comparison table: unequal vertex masses / equal vertex masses / uniform lamina; CM / geometric centre / empty-space location; relocation / removal denominators. Formula map connects discrete scalar/vector forms with continuous forms.
- Flowchart: choose system and axes → check mass-distribution symmetry → finite particles (sum), composite pieces (weighted piece centres), continuous distribution (define dm and integrate); removal subtracts first moment and mass, relocation subtracts old/adds new first moment with conserved total mass. Methods can combine.
- Do not treat a finite cut piece as a negative point object; its centre and first moment represent its contribution exactly for CM bookkeeping. No moment-of-inertia derivation from Exemplar 7.5 is needed.
- Each extension follows a core retrieval check. Close with the open question of how CM moves; leave M A=F_ext derivation to 6.3.

## Delivery and verification

Write explain_notes/chapter_notes_v3/phy11-rotation/6.02-centre-of-mass.html; queue explain_notes/chapter_notes_v3/queue.csv row id T02. Save only teaching from this section's opening marker onward in the shared chat. Preserve every substantive explanation, solution, diagram and working lab; no placeholder figures or omitted extensions.

One self-contained HTML file with inline CSS/JS/SVG and bundled KaTeX rendering resources, no required external runtime assets. Render all maths and use bold vectors or KaTeX arrows; never Unicode combining U+20D7. At 390 px, SVG labels render at least 12 px, never overlap or clip; controls stack, touch targets are at least 44 px, tables safely scroll within wrappers. Use keyboard-operable controls, visible units, reduced-motion support, reset/pause and non-colour labels. Follow chapter visual conventions: charcoal position/coordinate axes, dashed grey construction lines, origin cross distinct from filled CM dot and support symbol.

Before marking T02 done, verify all eight prompts' teaching, source coverage and independent results; both tabs, presets, dragging/slider equivalents, coincident points, negative positions, endpoints, refinement/strip animation, play/pause/reset and phone overflow. Commit page and queue update to chatgpt/explain-notes only, never main or a PR. Return commit identifier and changed paths. Planning creates only 04_plan.md and prompts.json.
