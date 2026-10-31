# Task for Codex: rework Class 11 Classification of Elements (chapter eb003ad4-1a17-4bdf-a66a-661c02ed2417)

Read `experiments/notes_gen/CODEX_REWORK_PROMPT.md`, `codex_log/LESSONS.md` (all 14) and `codex_log/chem12_ch1/02_report.md`,
`04_review.md`, `07_review.md` (how the Solutions rework went and what the reviewer checks). Same rules as that round.

**Start point.** These 7 notes are only in Supabase (Codex wrote them on 2026-10-30, never committed). Claude dumped them to
`frontend/notes/data/chapters/eb003ad4-1a17-4bdf-a66a-661c02ed2417/3.1.note.json ... 3.7.note.json` on `origin/main` as the
baseline. Branch from `origin/main` as `codex/rework-chem11-ch3`. Re-dump the sources (`dump_sources.py`, read-only). Write
builders under `experiments/notes_gen/claude_notes/chem11_ch3/` that reproduce the baseline notes' text, then make the
changes; never hand-edit `.note.json`. Keep every existing explanation, MCQ and figure placement unless a change below needs it.

**Changes**
1. Keyword mapping. Every bold/italic textbook term that names a part of a figure is linked `{{fig_id.part|words}}`; fill
   the topics with no links (3.1, 3.4, 3.5) or say per topic why no figure/tool fits. The keyword scan crashes on this
   chapter's pdf url too: do the manual table (`NN_keywords.tsv`) as you did for Solutions.
2. Worked examples (3.2 x1, 3.4 x1, 3.5 x1, 3.6 x2, 3.7 x8): every example with a calculation becomes `solved_example`
   with maths pictures and `in`/`out` links. Powers of ten, roots, logs and unit-only steps stay plain with a
   `FIGURE_REQUESTS.md` entry. Examples with no calculation (naming, configurations) stay as they are.
3. Apply the round-3 wording rules from the start: one line per calculation in the book's words, book's rounded values, no
   generated "Using $n$," narration, state the scaling when a picture divides scaled numbers, compute before stating the answer.
4. Do not change figures, banks, shared code, specs or the database. Do not touch other chapters.

**Report** `codex_log/chem11_ch3/06_report.md`: commit hash on line 1, per-topic counts (blocks, figures, links,
solved_example, pictures), checker output verbatim (`check_chapter.py <id> --fix`), the keyword table, plain calculations left
and why, anything unsure. Push the branch and stop.
