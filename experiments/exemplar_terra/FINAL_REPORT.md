# Class 11 Physics exemplar: final questions (Terra reconcile)

`final/<chapter>.json`: 476 questions in 14 chapters. Each question was written from the page image (and the next page),
with ChatGPT's raw draft and Terra's earlier read only as drafts. Run: `exemplar_terra.py` (page read), then
`reconcile.py` (final version). Nothing is in the database. Not yet checked by a person.

Known from the ChatGPT first pass: Motion in a Plane has 37 questions (4.36 and 4.37 were missing), so 474 -> 476.

Checks that pass for all 476: text present, `$` balanced, no broken LaTeX escapes (\b \f \r \t), every number once.

Flagged by the reader (`unsure: true`): 3.12, 4.31, 5.14, 6.15 (figure or options not fully visible).
MCQs without 4 options and no `options_in_figure`: 2.14 (2), 3.8 (5), 5.10 (5), 5.11 (5), 6.20 (6), 8.16 (5), 14.3 (0), 15.17 (5).
These 12 need a look at the page first.
