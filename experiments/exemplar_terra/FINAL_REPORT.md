# Class 11 Physics exemplar: final questions (Terra reconcile)

`final/<chapter>.json`: 476 questions in 14 chapters. Each question was written from the page image (and the next page),
with ChatGPT's raw draft and Terra's earlier read only as drafts. Run: `exemplar_terra.py` (page read), then
`reconcile.py` (final version). Nothing is in the database. Not yet checked by a person.

Known from the ChatGPT first pass: Motion in a Plane has 37 questions (4.36 and 4.37 were missing), so 474 -> 476.

Checks that pass for all 476: text present, `$` balanced, no broken LaTeX escapes (\b \f \r \t), every number once.

Six questions were corrected by Claude against the page images (`checked_against_page: claude`): 2.14 (5 options, two on
the next page), 14.3 (the four relations are the options), 3.12 (a match question, graphs in Fig 3.1), 4.31 and 6.15
(figures noted; the options of 6.15 are diagrams), 5.14 (options confirmed against the text layer).

Option counts: MCQ II questions (`mcq_multi`) legitimately have 4 to 6 options in the book (3.8, 5.10, 5.11, 6.20, 8.16, 15.17).
