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
