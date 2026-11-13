# Task for Codex: make a chapter

Chapter: **<the chapter's name, as the owner gives it>**

1. Pull `claude/question-factory`, then work on a new branch `codex/qf-<slug>-<date>`.
2. Read `experiments/question_factory/CODEX_FACTORY.md` completely, then `experiments/figkit/FIGKIT.md` (you will
   need it if a figure tool is missing).
3. From `experiments/question_factory/`: `./qf.sh chapters <words of the chapter name>` gives the slug.
4. Do steps 1–7 of CODEX_FACTORY.md. Commit after each step that passes.
5. Stop after `./qf.sh blind pack <slug>`: write `chapters/<slug>/NOTES.md`, commit, push, and report the branch and
   that the blind solve needs a new session (CODEX_TASK_BLIND.md).
