# Review of the rework (branch codex/rework-chem11-ch3, d08e532; report hash 102a961), 2026-10-31, by Claude

Method: read-only checkout, re-dumped sources, reran `check_chapter.py` (no `--fix`), parsed all 7 notes, compared the diff
against origin/main, compared every solved example's numbers and answers with the source text.

- **Scope clean:** only codex_log, builders, the chapter data folder, and FIGURE_REQUESTS.md (new maths requests).
- **Checker reproduced:** `7 notes, 1 problem`: "the book prints 'alence' as a keyword" in 3.7. A truncated source table header
  (valence); the note already teaches valence. Accepted as a source artifact, not a note defect.
- **Examples:** 13 kept; 6 calculating ones rebuilt (12 pictures); 7 non-calculating ones unchanged, which is right
  (naming, configuration and qualitative comparison). All problem numbers appear in the source; answers match
  (Li/Na/K mean 23, 18 elements in period 5, 99 pm, 128 pm, SiBr4/Al2S3, +3 and covalency 6).
- **Round-3 wording rules met from the start:** 0 "Using" lines, 0 ellipses.
- Links: 475 (+60 over the baseline); 3.1, 3.4, 3.5 have none, each with a stated reason.
- Not checked by me: the 166-term keyword table against the pdf; the rendering of the 12 pictures.

Verdict: pass. Published to Supabase as version 2 for 3.2, 3.5, 3.6, 3.7 (3.1, 3.3, 3.4 had no content change and stay as
version 1); old rows for the chapter deleted at the owner's request. Branch merged to main.
