# Task for Codex: blind-solve a chapter, then export it

Chapter slug: **<slug>**   Branch: **<the branch the chapter was made on>**

This must be a NEW session that has not seen the chapter's questions.

1. Check out the branch. From `experiments/question_factory/`, read `chapters/<slug>/blind/BLIND.md` and do exactly
   what it says. Do not open `items/`, `drafts/`, `bank.json`, `export/` or `prompts/` of the chapter before your
   answers are written and checked.
2. `./qf.sh blind check <slug>`.
   - All agree: `./qf.sh render <slug>` and `./qf.sh export <slug>`, commit, push. Report: the chapter is ready for
     the owner's review (`chapters/<slug>/export/REVIEW_PACK.md`).
   - Some disagree: commit your answers, push, and report which questions disagree: they go back to a writing
     session (CODEX_TASK_FIX.md). Do not change the questions yourself in this session.
