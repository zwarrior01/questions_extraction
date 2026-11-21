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
