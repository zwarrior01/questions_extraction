# Task: notes for Class 11 Physics, Systems of Particles and Rotational Motion (unattended)

chapter_id `947d3c10-b14d-41c0-a23c-59db601bf2be`, slug `phy11_ch6`. You run unattended: never stop to ask; decide,
and write the decision in your report. Do not run git (the program that started you commits).

1. Read `experiments/notes_gen/CODEX_NOTES_HANDOFF.md` and `experiments/notes_gen/note_spec_v2.md` in full. Every hard
   rule applies: no model APIs, no DB writes, no edits to the figure code or shared code.
2. The sources are already dumped: `experiments/notes_gen/claude_notes/sources/947d3c10-b14d-41c0-a23c-59db601bf2be/`
   (12 topics, 6.1-6.12, `_chapter.json` lists them). Teach all of each topic's `source_text`, in its order, nothing
   outside it. Use the subtopics' ids and keys exactly.
3. Copy the structure of `experiments/notes_gen/claude_notes/phy11_ch8/` (build.py helpers, one module per topic or
   per few topics, run.py) into `experiments/notes_gen/claude_notes/phy11_ch6/`. Also look at `phy11_ch5/` (Laws of
   Motion, the chapter before this one) for physics worked examples. `AUTHOR = {"kind": "llm", "model":
   "gpt-6.1-terra", "mode": "written in session", "spec": "v2 (professional)"}`.
4. Every textbook figure of a topic is placed once, after the first paragraph that explains it, with `fig_id`, `tool`,
   `params` copied exactly; every labelled part is named and linked `{{fig_id.part|words}}`; captions say what to do
   (Play, slide, tap) from the figure's `why`.
5. Every worked example with a calculation is a `solved_example` with its calculations as linked maths pictures
   (`in`/`out`), as the handoff describes (Science arithmetic: `sci_notation`, `decimal_column`, `square_root`,
   `equation_steps`). Vector products, angles, trigonometric values: plain written lines. Every subtopic ends with one
   `check` (2 MCQs + an explain prompt). Reader: Class 11, NEET/JEE (`reading_level` as in phy11_ch8).
6. Run `python experiments/notes_gen/claude_notes/check_chapter.py 947d3c10-b14d-41c0-a23c-59db601bf2be --fix` with
   `/home/san/projects/questions_extraction/.venv/bin/python`, and fix your builder modules (never the .note.json
   files) until it reports `0 problems` for all 12 topics.
7. A figure that is wrong or cannot show what the text needs: an entry in `experiments/notes_gen/FIGURE_REQUESTS.md`,
   then carry on.
8. Write your report to `experiments/notes_gen/codex_log/phy11_ch6_report.md`: per topic the subtopics, blocks,
   figures placed, solved examples, problems left, and anything unsure (untagged chunks, truncated text, requests).

Work through all 12 topics in this session. If you cannot finish, the report must say exactly which topics are done
and which remain; the next session continues from there.
