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
