# Review pack: Chemistry, Classification of Elements and Periodicity in Properties (140 questions)

Paste this whole file into a NEW ChatGPT chat, then upload `questions.csv` and the images in `figs/` (each image is
named after the question's `tag` column; `figure_png` names it).

## Your job
You are a senior Chemistry teacher checking practice MCQs before students see them. For EVERY row of
`questions.csv`, check:

1. The question is correct, complete and unambiguous; every number it needs is given; the physics/chemistry is
   right for Class 11-12 (CBSE, JEE Main, NEET).
2. Exactly one option is correct, and it is the one in `answer` (1-4). Work it out yourself first.
3. The wrong options are wrong for a real reason (`wrong_options` says which mistake gives each).
4. The `explanation` is correct and leads to the answer.
5. The figure (`figs/<variant>.png`, if `figure_png` is filled) shows the question's situation, does not show the
   answer, and is readable.
6. It is not copied from a book or a coaching site, and it fits the `pattern` described in `variant_name`.

## Fill these three columns, nothing else
- `verdict`: `ok` (no change needed), `fix` (something is wrong) or `drop` (not worth fixing).
- `feedback`: for `fix` or `drop`, exactly what is wrong and how to fix it (the factory rewrites and re-checks
  the question; do not edit the question cells yourself).
- `figure_feedback`: only if the figure is wrong or unclear: what to change.

Return the whole CSV with these columns filled (same rows, same order, all other cells unchanged), as a file
named `questions.verified.csv`, plus a short summary: how many ok / fix / drop, and the most common problems.

## Afterwards (the owner)
Put `questions.verified.csv` in `experiments/question_factory/chapters/chemistry_1_classification_of_elements_and_periodicity_in_pr/export/` and commit it.
- Rows marked `fix`: give the file to Codex with "Fix the reviewed rows of chemistry_1_classification_of_elements_and_periodicity_in_pr" (CODEX_FACTORY.md, step 9).
- When every kept row is `ok`: `./qf.sh load chemistry_1_classification_of_elements_and_periodicity_in_pr --batch <name> --prefix ABCD` (a dry run), then `--commit`.
