# Toolkit: what ChatGPT builds well on a phone (kept by the Lead)

| Pattern | Result | Why / notes |
|---|---|---|
| Tabbed SVG: views side by side in one SVG (rolling = translation + rotation) | worked | owner's best example; tabs + sliders + live velocity vectors |
| Rolling-velocity explorer (reference/v2-6.01) | worked | passed phone checks first time |
| Centre-of-mass explorer (reference/v2-6.02) | worked | needed 1 fix round |
| Unicode combining arrow over letters (r⃗) | failed | shows as a box on phones; use KaTeX \vec{r} or bold |
| SVG labels under 12 px, or overlapping | failed | phone check flags them; keep a 390 px layout in mind |
| Wide tables | worked | fine when inside a horizontally scrolling wrapper |
| Raw LaTeX left in text | failed | KaTeX must render everything; check $…$ delimiters |
| Prediction → animated comparison → explained feedback → worked application → retrieval | worked | 6.1 develops particle-model limits through unchanged versus changing orientation, then checks the same concept on a curved path. |
| SVG caption placed beside a rotated object without bounding-envelope clearance | failed | 6.1 phone screenshot 00 shows the caption touching the tilted book; reserve space below its lowest transformed corner. |
| No-slip rolling driven by independently scaled travel and phase | failed | 6.1 uses travel = .55 R theta while material points rotate by theta; the animation contradicts zero contact velocity. Link both to one physical state. |
| Animation clock stored in a step=1 range control | failed | Code inspection of 6.1 shows sub-half-step frame increments for Slide and Fig. 6.6 at 60 Hz; keep floating-point state outside the control and verify actual playback. |
| Face-on spin disc with an in-plane axis and off-body particle | failed | 6.1 Spin places A outside the drawn disc and depicts the axle as an in-plane line; draw an axis normal to the disc with a clear viewing cue and keep particles on the body. |
| No-slip rolling from one angle state, with persistent material markers and changing contact identity | worked | 6.1 r1 code links centre travel to Rθ and keeps A/B material identities; the ready review confirms the repaired explorer. Retain the separate continuous animation clock. |
| Flowchart with distinct outcomes but a connector crossing another branch node | failed | 6.1 r1 screenshot 06: the central NO path crosses the YES branch decision and Rest box. Reserve connector corridors and trace all branches. |
| Face-on fan placed in the same vertical band as heading and captions | failed | 6.1 r1 screenshot 04: the later-painted opaque fan circle hides the heading/viewing cue; rotating blades enter captions. Separate text bands from the complete swept shape envelope. |
| Quantity equations with explicitly defined symbols and units | failed | 6.1 r2 Problem 2 appends m/s to a symbolic velocity sum without defining V. Define V as a speed with velocity units, then write v_contact=V t-hat-V t-hat=0 without multiplying by another unit; specify ground frame and no slip. |
| Dedicated SVG scene bands and separate flowchart branch corridors | worked | 6.1 r2 supplied phone screenshots 04 and 06 show the repaired fan heading outside the blade sweep and independently traceable routes to distinct outcomes. Preserve these improvements; text fit still needs a separate check. |
| Long SVG labels without wrapping or checking inset and node boundaries | failed | 6.1 r2 screenshot 04 clips the shaft cue at the right edge and overlays part of the bottom fan caption with its inset; screenshot 06 has text outside some flowchart boxes. Check rendered text bounds and inset clearance, not only shape envelopes. |
| Long tagged KaTeX displays with unreserved equation-number space | failed | 6.2 supplied phone screenshots 03 and 08 show collisions at (6.2) and (6.5a). Stack coordinate lists and equality chains and inspect every tag at 360/390 px. |
| Weighted-average SVG with signed first-moment ledger and separate geometric centroid | worked | 6.2 code computes displayed CM and ledger from the same masses and coordinates; screenshot 02 shows readable line controls and CM. The Critic confirms its teaching value; fresh browser playback was not run by the Lead. |
| Scalene triangular-lamina strip-midpoint reveal followed by mass-model comparison | worked | 6.2 staged SVG and narration constrain CM to all three medians and explain unequal strip masses; the Critic praises the proof. Preserve its distinction from vertex point masses. |
| Qualitative option selection from a symmetry axis and an unspecified weighted-mean endpoint | failed | 6.2 r1 7.2 proves downward displacement but does not compare the sand CM with D. State the uniform-fill assumption, bound the sand CM, and identify C as the likely schematic choice rather than an exact coordinate. |
| Horizontally scrolling signed-contribution ledger without a visible scroll cue | failed | 6.2 r1 phone screenshot 03 hides the mᵢxᵢ column at the right edge. Use labelled mobile cards or a visible swipe cue naming hidden columns, with totals and the CM result kept visible. |
| Stacked component equations and split equality chains with separate equation-number space | worked | 6.2 r1 screenshot 02 shows repaired Eq. (6.2) with a clear tag; HTML also stacks Eqs. (6.5a) and (6.6). The supplied screenshots end before those latter displays; fresh rendering and playback were not performed by the Lead. |
