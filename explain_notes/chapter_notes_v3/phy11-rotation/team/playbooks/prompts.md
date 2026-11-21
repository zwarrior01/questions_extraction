# Playbook: prompts to ChatGPT (used by the Lead and the Designers)

1. [owner] Never limit ChatGPT's length. Ask for depth, not brevity. The page may be long if every part teaches.
2. [owner] Ground every section in the NCERT source: prompt 1 must make ChatGPT read the source first and cover every idea in it.
3. [owner] Narration first. Each prompt reads like a curious student asking a great teacher ("I keep thinking X, but then Y happens. Why?"). It never reads like a checklist of formulas.
4. [owner] Ask for interactive animated SVG labs with precise specs: controls, ranges, what updates live, labels. Tabs that show two views side by side in the same SVG work well (the owner's rolling-wheel lab).
5. [owner] STEP-BY-STEP SOLUTION FORMAT for every worked example and Exemplar problem. Never just a calculation:
   - **Given:** every quantity with symbol and unit (and what is implied, e.g. "starts from rest ⇒ u = 0").
   - **To find:** what is asked.
   - **Picture:** a small diagram or sketch description when it helps (axes, forces, the pivot).
   - **Idea:** which law or concept applies, and WHY this one (and why not the tempting wrong one).
   - **Steps:** numbered. One move per step: equation → substitute with units → simplify.
   - **Answer:** boxed, with unit. For MCQ, the option(s) and why each other option is wrong.
   - **Check:** units, a limiting case, or a sanity estimate.
   - **Common mistake:** the trap this question sets.
6. [owner] Use comparison tables where two ideas get confused, and flowcharts for decisions (which law, which axis, which equation).
7. [owner] Solve the NCERT Exemplar problems assigned to the section under that section, with their real numbers (7.N) from the Exemplar book. Ask ChatGPT to open the Exemplar PDF to see each figure, then redraw it as an SVG.
8. The final prompt asks for ONE self-contained HTML file at the exact path, with all labs kept working, KaTeX for maths, readable at 390 px. It then updates the queue row and commits to branch chatgpt/explain-notes only.
9. Vectors: write them as bold letters or with an arrow drawn over the letter in KaTeX (\vec{r}). Never use the Unicode combining arrow (U+20D7): it shows as a box on phones.
10. Each section starts in a fresh ChatGPT chat (improvement rounds stay in it). Prompt 1 starts with "[Section 6.N …]". The save prompt must limit itself to what was taught from that message onward, so earlier sections don't leak into the page.
11. [owner] Never ASCII or text-art diagrams, in the chat or on the page. Every picture is a real SVG. Every lab is runnable HTML/SVG in a code block the owner can open with Preview, so the chat itself looks like the finished page. Every prompt that asks for a picture must say this.
12. Keep assignment, source-routing and chat/queue instructions out of student-facing prose. Translate scope into learning goals and named next topics; attribution links and genuine problem numbers may remain. (6.1: 6.1 Scope exposed the team's Exemplar assignment; say what rigid-body motion teaches and point to centre of mass in 6.2 instead.)
13. Animation geometry must obey the physics described by its arrows. Derive linked translation and rotation from one state; never scale travel independently to fit a scene. (6.1: 6.1 rollScene multiplies travel by .55 while rotating material points through the full phase, so its claimed no-slip motion visibly slips. Use travel = radius times angle in radians and enlarge or pan the scene.)
14. Keep a continuous animation state separate from stepped controls. Test visible progress over several frames at 60 and 120 Hz, plus pause, resume, scrub and reset; rounding a range input must not erase frame increments. (6.1: 6.1 motionTick and fTick read back step=1 range values each frame; increments 14/60 and 18/60 are below half a step and can leave playback stationary.)
15. Reuse repaired labs by retaining one physical state for linked geometry, persistent material identities and a separate continuous animation clock; keep these safeguards when repairing layout. (6.1 r1: 6.1 r1: rolling now uses travel=Rθ with changing contact identity, and Slide/Fig. 6.6 advance floating-point state outside the scrubbers. Preserve these repairs in the final layout round.)
16. Define whether each symbol is a physical quantity or a numerical value before substitution. Quantity equations already carry units through their symbols; do not append another unit to a symbolic sum. Keep assumptions and the reference frame beside velocity statements. (6.1 r2: 6.1 r2 Problem 2 leaves V undefined and writes (+V t-hat)+(-V t-hat) followed by m/s. Define V as the centre speed and write v_contact=V t-hat-V t-hat=0 in the ground frame for ideal no-slip rolling. In 6.2 distinguish mass, first moment and position units before dividing.)
17. Check text against its own panel or node bounds as well as moving shapes. Wrap or relocate long captions and inset text, size labels for the rendered SVG scale, and keep captions clear of inset panels. (6.1 r2: 6.1 r2 phone screenshot 04 still clips the ceiling-fan shaft cue at the right edge and places the table-fan caption beneath the inset; screenshot 06 has flowchart text extending beyond some boxes.)
18. [owner] The SAVE prompt must restate the two phone rules ChatGPT broke in 6.2: no combining arrow accents (τ⃗, r⃗): use KaTeX \vec{} or bold. And before committing, check every SVG at 360 px for overlapping labels, especially axis letters (x, y, O) against captions such as "Before"/"After".

19. Lay out long KaTeX displays for 360 and 390 px, including equation-number clearance. Stack coordinate lists and split equality chains; reserve space for tags instead of shrinking mathematics or allowing tags to overlap expressions. (6.2: 6.2 phone screenshot 03 shows Eq. (6.2) colliding with its tag; screenshot 08 shows the same fault at Eq. (6.5a).)

20. Make every horizontally scrolling teaching table discoverable at 360 and 390 px: provide a visible swipe cue naming hidden content or reflow rows into labelled cards. Keep essential totals and result readouts visible and check the rightmost column with actual values, units and signs. (6.2 r1: 6.2 r1 screenshot 03 clips the signed first-moment column without a scroll cue. Apply the fix to both Line and Triangle ledgers; in 6.3 keep signed force and mass-weighted-acceleration contributions discoverable.)
