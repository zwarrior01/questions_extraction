# Claude-Codex log

One folder per chapter, files numbered in order: `01_task.md` (prompt to Codex), `02_report.md` (Codex's report, commit
hash on line 1), `03_review.md` (Claude's review: commands run, output, verdict, fix list), `04_task.md` if another
round is needed. `INDEX.md` has one line per round. `LESSONS.md` has one line per mistake and the rule that prevents it:
when a review finds a new mistake, add it there and put the rule in the prompt or the checker.
The owner mediates: tells Claude "Codex finished <chapter>", Claude reads the report from Git and writes the review.
Codex's own chat is not captured, only what it commits.
