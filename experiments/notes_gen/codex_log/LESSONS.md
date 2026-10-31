# Lessons (mistake -> rule that prevents it)

1. Keyword check crashed in every topic (`'NoneType' object has no attribute 'group'`, PDF url not Drive-style) and Codex
   reported "problems: none". -> Reports must paste checker output verbatim and list skipped checks; a skipped check is
   done by hand (keyword table in the report).
2. Worked examples were typed arithmetic. -> Hard rule 7 (maths tools / `solved_example`); the supervisor script counts
   example steps with no `in`/`out` picture.
3. Topics with no figure had no links at all (Solutions 1.1, 1.2, 1.7; Classification 3.1, 3.4, 3.5). -> The report says per
   topic why no figure or tool fits.
4. Figure with `parts: []` cannot be linked (Fig 1.4). -> Codex files a FIGURE_REQUESTS entry, Claude adds part ids; Codex never invents ids.
5. Notes for a chapter existed only in the database (Classification). -> Every round commits `.note.json` and builders to Git.
6. Builder modules left outside Git (Solutions). -> Builders are committed under `claude_notes/<slug>/`.
7. A source number differs from the arithmetic (Example 1.11: 61039 vs book 61022). -> Report says which was used and why.
8. Rebuilt examples got generated "Using $n$, ..." lines added after the book's own working (12 of 15). -> Each calculation
   line appears once, in the book's words; no generated narration around a picture.
9. Long-division pictures showed `0.000005...` / `0.322580...` for values the book rounds. -> Lines carry the book's rounded
   value; ellipses only when the book itself writes a repeating decimal.
10. Pictures divide numbers scaled by powers of ten without telling the student. -> Say the scaling once in the line, or use
    the book's numbers directly.
11. Answer line placed before the line that computes it. -> Compute, then state.
12. Report's first-line hash is the implementation commit, the pushed head is a later report-only commit. -> Fine; the
    reviewer checks both (`git log` shows the report-only commit changes only codex_log).
13. (positive) Round 3 fixed all four wording points in one round because the task listed each as a numbered, checkable rule.
    -> Keep review fix lists as numbered rules that a script can recount (here: "Using" lines = 0, ellipses = 0).
14. Owner decision 2026-10-31: do not review each chapter by hand. A chapter is published when the checker reports 0 problems,
    scope is clean, and the example numbers and answers match the source text (script). Old note versions are deleted on
    publish (owner's choice), so the Git branch is the only history: merge the Codex branch to main.
15. (positive) Chapter 3 passed on its first rework round, with the lessons and the Solutions reviews named in the task.
    -> Every new task file lists LESSONS.md and the previous reviews as required reading.
