# Task for Codex: fix a chapter's questions

Chapter slug: **<slug>**   Branch: **<branch>**

The questions to fix are either:
- rows of `chapters/<slug>/export/questions.verified.csv` with `verdict` = `fix` (the reviewer's `feedback` and
  `figure_feedback` say what is wrong), or
- questions the blind solve disagreed with (`./qf.sh blind check <slug>` lists them).

For each, find its variant (the `pattern` column, or the variant in the id) and edit the item in
`chapters/<slug>/drafts/<level>.json`: rewrite the question, options, key, figure or solution as the feedback says
(a numerical's plan must change with its numbers). Rows marked `drop`: rewrite them as a new question of the same
variant. Then, from `experiments/question_factory/`:

1. `./qf.sh check level <slug> <level>` for every level you changed, until they pass.
2. `./qf.sh finalize <slug>`, then `./qf.sh blind pack <slug>` (only the changed questions are packed).
3. Commit, push, and report: the changed questions need a blind solve in a new session (CODEX_TASK_BLIND.md); the
   export after it keeps the reviewer's earlier "ok" on every unchanged row, so the owner reviews only these.

Rules as in CODEX_FACTORY.md: never get around a check; never edit `questions.verified.csv`.
