# Teach this chapter the way you teach in chat, from the NCERT source

Students using our app can't ask you questions. We want them to get **your best chat explanation** for every
section of the chapter, so they never need to re-ask: the story, the intuition, the interactive pictures, the "what
is happening here" narration, the worked examples, the exam angle.

**No format rules.** Teach however you think works best for a student of any level, so it is never boring and
always understandable. Use interactive widgets, sliders, live graphs, diagrams, analogies and questions to the
reader: whatever you would do in chat.

**One rule: stay grounded.** Each section's NCERT text is in `phy11-rotation/source/6.NN.md`. The same text is also in Supabase, table `textbook_chunks`, with chapter_id `947d3c10-b14d-41c0-a23c-59db601bf2be` and `section_number` like `6.7`, plus `formulas`, `key_terms` and `figures`. Use whichever you prefer.
- Everything you teach must agree with that source.
- Cover every idea in it.
- You may go beyond it (deeper intuition, JEE extensions, extra examples). Mark anything outside the NCERT text as "Beyond NCERT".
- Explain in your own words; do not copy the book's text.

## Each turn
1. Take the first `pending` row of `explain_notes/chapter_notes_v2/queue.csv` and read its source file.
2. **Teach that section to me right here in the chat**, exactly as you would to a Class 11 student who asked you
   about it, with your interactive explanation and pictures.
3. Then save that same lesson (same words, same widgets) as one self-contained HTML page at the row's `file`:
   - inline CSS and JS;
   - KaTeX from cdn.jsdelivr.net is fine;
   - make it work on a phone screen.
   Set the row to `done` and commit both files to branch `chatgpt/explain-notes` (never main, never a PR).
4. If something you need isn't in the source, say so instead of guessing.
