# Prompt: find and transcribe a chapter's questions on rendered pages (JEE Advanced, scans, other papers)

---
You are cataloguing official {EXAM} physics questions about {CHAPTER}.

Folder: {PAGES_DIR} — PNG page images named <paper>_p<page>.png (pages.json lists them), picked by a broad keyword
search, so many contain nothing relevant.

Open every page with the Read tool. Find each PHYSICS question whose tested skill is: {SKILLS}. If a question
continues on a page not in the folder, the PDFs are in {PDF_DIR}. Paragraph questions: include the paragraph.
Skip questions where the chapter's ideas are only incidental (say which ones you skipped, and why).

For each: transcribe faithfully (stem, LaTeX in $...$; options in printed order; question type as printed;
one-line figure description or null; "figure_page"; "figure_box" [x0,y0,x1,y1] in that image's pixels if there is
a figure). Assign "topic" from: {TOPICS}. Record an answer printed on the page ("Answer: B", answer boxes, bubbles)
or in {KEY_FILES} as "official_key" with where it came from; else null. Solve every question yourself:
"our_answer", "working", "key_check" ("agree" / "disagree: why" / "no official key"), "convention_note" (if the
answer depends on a convention, give both answers).

Write a JSON list to {OUT}: {"ref","year","paper","qno","qtype","skill","topic","secondary_chapter","stem",
"options","figure","figure_page","figure_box","official_key","our_answer","working","key_check","convention_note"}.
Reply with a table: ref | skill | answer | notes.
