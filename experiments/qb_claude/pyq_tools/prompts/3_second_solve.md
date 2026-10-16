# Prompt: independent second solve for questions without an official key

Give the agent a packet WITHOUT any answers (ref, qtype, stem, options, figure, figure_page). Never let it open the
first solver's file. Two matching solves are a screen, not validation: these answers still go to expert review.

---
Independent second solver for {N} {EXAM} physics questions that have no official answer key.

Read ONLY {PACKET}. For every entry open its "figure_page" image ({PAGES_DIR}) with the Read tool, check that the
transcription matches the original exactly (report any difference), and read any figure from the image. Do NOT
open any other file in that folder: another solver's answers are there.

Solve each with working; give the answer, confidence, and "convention_note" if the answer depends on a
convention (state both). Write a JSON list to {OUT}: {"ref","answer","confidence","working","convention_note",
"transcription_issues"}. Reply with a table: ref | answer | confidence | notes.
