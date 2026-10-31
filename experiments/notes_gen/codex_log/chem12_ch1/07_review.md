# Review of round 3 (branch codex/rework-chem12-solutions, b666b53; report hash 281ea9a), 2026-10-31, by Claude

Method: checked out the branch read-only, re-dumped sources, reran `check_chapter.py` (no `--fix`), parsed all 7 notes,
read three examples in full (1.5, 1.8, 1.13).

- **Checker reproduced:** `7 notes, 0 problems` (keyword scan still skipped; covered by Codex's manual table in 02_report).
- **Counts:** 15 examples, 66 pictures, 0 "Using ..." lines, 0 ellipses in written lines.
- **Round-3 task items 1-4 all done.** Each calculation is one line then its picture; rounded book values in the lines;
  the power-of-ten scaling is stated in the line; computing lines come before the answer.
- **Scope:** only the log folder, builders and chapter data changed, plus three new maths requests in FIGURE_REQUESTS.md
  (powers of ten and units, decimal addition/subtraction, decimal parsing in equation_steps). Legitimate, open for Claude.
- Codex also removed a latent sentence from `t13.py` so a rebuild equals the committed note: fine, reported.

Remaining small nits (not blocking): Example 1.8 introduces single letters D, k, w, s to fit the equation tool;
Example 1.5 uses 0.2134 in the first division then 0.213 in the next lines (stated in the text).

## Verdict
Ready for the owner's review. Nothing published to the database; publishing the 7 notes as new versions is the owner's
call after reading them. Branch is not merged to main.
