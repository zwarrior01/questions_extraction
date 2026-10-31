# Review of the first pass (e284c69), 2026-10-31, by Claude

Method: read-only, from Git, plus `.note.json` parsing; no model API, no database write.

- 7 notes, 15 subtopics, 11 figures placed (all bank figures), 30 MCQs. Structure and figure params copied correctly.
- Block types per topic show 0 `figure` blocks in 1.1, 1.2, 1.7 and no `{{fig.part|}}` links there; links: 1.3 = 17, 1.4 = 8, 1.5 = 4, 1.6 = 32.
- Fig 1.4 has no link anywhere (bank had `parts: []`).
- All 15 `example` blocks are `problem` + `steps` of typed lines (e.g. oxygen ppm `6x10^-3/1030 = 5.83x10^-6`), no maths pictures.
- Keyword check skipped in all 7 topics (crash). Not verified.
- Builders not in Git; source chunks are condensed prose.

Verdict: rework. Fixes: LESSONS 1-4, 6, 7. Figures fixed by Claude in df282e7.
