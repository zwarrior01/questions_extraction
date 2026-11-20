# Chapter notes for the app (phone first): how to write each chapter

These pages ARE the chapter notes in our app: students read them on a phone, one page per group of sections.
Make them the best explanation a student can get: as clear and friendly as your best chat answers, and complete
enough to solve NEET and JEE Main questions.

## For each page
1. **Read the teaching guide first.** It is `guide/<same number>-….md` in the chapter folder. Follow its order, its
   student doubts, its pictures, its worked examples and its exit check. Write every page fresh, in your own words.
2. **Use real teaching techniques, every page** (these are required; the checker looks for them):
   - **At least one comparison table** (`<table>`): e.g. linear vs rotational quantities, two similar ideas side by
     side, "when to use which formula".
   - **At least one flowchart** for a method or a decision, e.g. "which conservation law do I use?" or "steps for any
     torque problem". Draw it as inline SVG or as HTML boxes and arrows, and give it `class="flow"`.
   - Where they genuinely help: a concept map, an analogy, a "spot the difference" box, a mnemonic, a
     "common mistake → correct thinking" pair.
   - **Student doubt boxes** in the student's own words, each answered.
   - **Worked examples** from easy to exam level, each showing the method and why, not only the arithmetic.
3. **NCERT Exemplar problems, solved where they belong.** Under the section they test, solve the NCERT Exemplar
   problems (Class 11 Physics, this chapter) that belong to that page. Use a box with `class="exemplar"`:
   - Heading "Exemplar <number>" (the problem number in the Exemplar book).
   - **Restate each problem briefly in your own words**, with its numbers and options. Do not copy the book's text.
   - Then the full step-by-step solution and the answer, with the key idea named.
   - Include only problems you are sure belong to this chapter, and that you remember correctly.
   - Aim for 3–8 per page: MCQs first, then short and long answers.
   - Check every answer with your code tool.
4. **Quick check at the end:** 3–5 questions with hidden answers (`<details>`).

## Lessons from the Solids pilot (apply these)
- **Core route first, full methods nearby.** Keep each page's main path short for a first reading: intuition,
  definition, one easy example, one transfer example, recap. Put the longer JEE multi-step methods on the same
  page in clearly named collapsible boxes ("JEE method: …"), linked from a contents list at the top.
- **A decision before substitution.** Before each formula, ask the deciding question (e.g. "about which axis?",
  "is any external torque acting?"). Teach what is held equal or conserved, and why.
- **Pictures drawn from the real numbers.** Plot curves from their equations. Keep perpendiculars perpendicular
  after scaling, and keep landmarks on the curve. A tall single-column picture with large labels beats a wide collage.
- **Recaps as careful as the text.** A short recap line must keep its condition (e.g. "about a fixed axis").
- **New numbers.** Use your own numbers in examples, not the question bank's or another maker's.

## Format (same rules as before)
- **Self-contained HTML.**
  - Inline CSS. Inline SVG pictures you draw yourself.
  - No external files except KaTeX 0.16.8 from cdn.jsdelivr.net and one Google Fonts stylesheet.
  - A clean sans-serif font (no handwriting fonts).
- **Phone first.**
  - Readable at 360 px with no sideways scrolling.
  - **Pictures shrink to fit the phone width.** Only tables may scroll inside their own box.
  - Picture labels never overlap, stay inside the picture, and are at least about 9 px tall on the phone.
- **Light and dark** (`prefers-color-scheme`, overridable by `html[data-theme]`).
- Under 400 KB per page.
- Previous/next links between pages.
- **Correct:** recompute every number with your code tool.
- **Original:** your own words and drawings. Do not copy textbook or coaching text.

## Each turn
1. Take the FIRST row of `explain_notes/notes_pilot/queue.csv` whose way is the one I name and whose status is
   `pending` or `fix`. Write that page to the row's `file`.
2. Check it with your code tool:
   - the HTML and SVG parse;
   - numbers are recomputed;
   - quiz and Exemplar answers are right;
   - the required table, `.flow` and `.exemplar` are present.
3. Set the row to `done`. Commit only that page and the queue as `chapter notes <chapter> <page>`. Report in 3 lines.
On branch `chatgpt/explain-notes` only: never main, never a PR.
