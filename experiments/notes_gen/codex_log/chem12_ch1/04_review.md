# Review of the rework (branch codex/rework-chem12-solutions, d1baa89; report hash 782af52), 2026-10-31, by Claude

Method: checked out the branch read-only, re-dumped sources (`dump_sources.py --chunks`, read-only), reran
`check_chapter.py` (no `--fix`), parsed all 7 `.note.json`, compared `git diff --name-only origin/main`.

## Verified
- **Scope clean.** Only `codex_log/`, `claude_notes/chem12_ch1/` and the chapter's data folder changed. No figure code, banks,
  shared code, specs or `data/figures` touched.
- **Checker reproduced:** `7 notes, 0 problems` (keyword scan still skipped; Codex did it by hand, see below).
- **Rule 7 met.** 15 of 15 examples carry a built solution (`qx-solution` 3.2) with `maths` pictures (longdiv, equation
  solve, tools); none left as typed arithmetic only. Numbers spot-checked: 255/1195 = 0.2134, 40/85 = 0.4706,
  980000/4050 = 241.98, 12200/24198 = 0.5042 - all correct.
- **Keyword table delivered** (76 rows, with a reason for every "none"), the cause of the keyword crash found (the url is a
  direct NCERT pdf, not Drive-style) with a proposed one-line fix, builders committed, hash on line 1, no DB writes.
- Figs 1.4-1.6 linked to the new parts (`solvent`, `solute`, `escaped`, `marker`; `p1/p2/total` for both signs).

## Problems (fix before publishing)
1. **"Using $n$," filler lines.** Each calculation adds a machine-sounding line after the original working, e.g.
   `Using $1030$, write the scaled mass ratio: 6/1030000 = 0.000005...` and `Using $20$, the exact glycol amount before
   source rounding`. They duplicate the book's line, are not how a teacher writes, and 12 of 15 examples have them.
2. **Truncated decimals shown with an ellipsis** where the book's value is exact or tiny: oxygen ppm shows `0.000005...`
   for 5.83 x 10^-6 (misleading; the picture cuts at 6 places). Also `0.322580...`, `0.213389...` shown in steps before the
   book rounds. Keep the picture's digits but write the book's rounded value in the line.
3. **Unexplained rescaling:** `33150/195`, `45540/792`, `12200/24198`, `745/20` multiply by powers of ten so the long
   division works, but the written line does not say so for a student ("after decimal scaling" only in some). Either say
   "multiply top and bottom by 100 so the divisor is a whole number" once, or divide the book's numbers directly.
4. **Order:** in oxygen-ppm the answer (5.8 ppm) is written before the line that computes it (5.825...).
5. Not checked by me: keyword table against the textbook pdf (I rely on Codex's font-run json), phone rendering of the 66
   pictures. Codex's browser json says 390 px passed.

## Verdict
Passes the structural, rule 7 and link requirements. Not yet publishable: wording of the rebuilt examples (1-4) needs one
more round. Smaller than the first rework: only `examples.py` wording, no new figures.
