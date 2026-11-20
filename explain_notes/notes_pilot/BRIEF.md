# Notes pilot: the best chapter notes you can make — Mechanical Properties of Solids (Class 11 Physics)

We are choosing how SadhanaPath's chapter notes will be made from now on. Three makers write notes for the SAME
chapter from this SAME brief, and the best one wins. You have **full freedom** in how you teach: structure, order,
voice, pictures, examples, interactivity. Do it the way you believe ANY student — weak or strong, NEET or JEE — will
truly understand and remember. You are not copying a format; there is no template to fill.

## The chapter (cover everything here, for NEET and JEE Main)
1. **8.1 Introduction**: elastic and plastic deformation; why elastic properties matter in engineering.
2. **8.2 Stress and strain**: restoring force, stress and its units; longitudinal stress and strain; shearing stress
   and strain; hydraulic stress and volume strain.
3. **8.3 Hooke's law**: Hooke's law and modulus of elasticity.
4. **8.4 Stress–strain curve**: the test and the elastic region; yield point and permanent set; ultimate tensile
   strength, fracture, ductile vs brittle; elastomers.
5. **8.5 Elastic moduli**:
   - Young's modulus and the extension of rods and connected wires; comparing materials.
   - Shear modulus.
   - Bulk modulus and compressibility.
   - Poisson's ratio.
   - Elastic potential energy of a stretched wire (energy density).
6. **8.6 Applications**: yield strength, cable design and safety factor; beam bending ($\delta = W l^3 / 4 b d^3 Y$),
   buckling and I-sections; columns; the maximum height of a mountain.

**What students get asked:** `explain_notes/content/phy11-solids/*/questions.json`, about 180 real questions. Read them.
Your notes must leave a student able to answer every one of them. Do not copy any question in as an example; write your
own examples.

## What the notes must be
- **Section pages.** One page per section: 6 HTML files, `01-introduction.html` … `06-applications.html`.
- **Self-contained.**
  - Inline CSS. **You draw every picture yourself** as inline SVG.
  - No images from the internet and no external files.
  - **Allowed scripts:**
    - KaTeX 0.16.8 from `https://cdn.jsdelivr.net/npm/katex@0.16.8/dist/` for math (the `katex.min.js` and
      `contrib/auto-render.min.js` scripts plus the CSS).
    - Small inline `<script>` for anything interactive: sliders, show/hide, quizzes.
  - Nothing else external except one Google Fonts stylesheet if you want one.
- **Phone first.**
  - Readable at 360 px wide with **no sideways scrolling** of the page.
  - **Pictures shrink to fit the phone width** (SVG `viewBox` with `width:100%; height:auto`, no fixed or minimum width). If labels get too small, redraw the picture taller or stack its parts. Only wide tables may scroll sideways inside their own box.
  - Viewport meta tag. Body text at least 16 px.
- **Clean font** (system sans-serif, Inter or similar): **no handwriting fonts**, in the text or inside the pictures.
- **Light and dark mode.** Follow `prefers-color-scheme`, and let `<html data-theme="light|dark">` override it.
  Pictures must be readable in both, so use CSS variables or `currentColor`, not fixed black on transparent.
- **Size:** under 400 KB per page.
- **Correct.** Every number, unit, formula, graph shape and sign is checked. Recompute every worked example with your
  code tool.
- **Original.** Your own words and drawings. NCERT terms and standard formulas are fine; do not reproduce textbook or
  coaching text, figures or questions.
- **Pages link to each other:** a previous/next link at the bottom of each section.

## Folders and the queue (on branch `chatgpt/explain-notes`, never main, never a PR)
`explain_notes/notes_pilot/queue.csv` has one row per section per maker (columns: `row,way,section,file,status,done_at,comment`).
- **way `chatgpt`:** you, alone. Write to `explain_notes/notes_pilot/chatgpt/`.
- **way `guided`:** you, following the teaching guide in `explain_notes/notes_pilot/guide/`. Write to
  `explain_notes/notes_pilot/guided/`. Do these rows only when told to; they stay `blocked` until the guide exists.
- **way `sol`:** written by another maker. Do not touch.

## After your own pages: way `guided` (same chat)
When no `chatgpt` row is `pending` or `fix`, continue with the `guided` rows (N07–N12), one per turn, the same way.
For each one, first read the teaching guide for that section, `explain_notes/notes_pilot/guide/<same number and name>.md`
(for example `guide/01-introduction.md`), and follow it closely: its order, the doubts it names, its pictures, its worked
examples and its exit check. **Write each page fresh from the guide. Do not open, copy or adapt your `chatgpt/` pages**:
this is a separate maker in the comparison. The rest of this brief (format, phone, checks, commit) applies unchanged.

## Each turn (for the ChatGPT maker)
1. Take the FIRST row of your way whose status is `pending` or `fix`. Do only that section.
2. Write the page, then use your code tool to check:
   - the HTML parses;
   - every `$...$` and `$$...$$` is valid KaTeX;
   - every SVG parses;
   - every number in your examples is recomputed;
   - every quiz answer is right.
   Fix anything wrong.
3. Set the row to `done` with `done_at` and a one-line comment. Commit only that page and the queue as
   `notes pilot <way> <section>`.
4. Stop and report in 3 lines. When I say "next", do the next row.
