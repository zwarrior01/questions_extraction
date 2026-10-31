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
