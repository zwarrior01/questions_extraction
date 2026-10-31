# Class 12 Chemistry — Solutions rework

Hand-authored notes for chapter `74482fa9-7501-42fb-b013-6ca5ea25bb09` only. Based on `origin/main` at `542fd6c`, with the earlier text brought from `origin/codex/notes-chem12-solutions` (`e284c69`). No model calls or database writes.

Run from the repository root, with the project's Python dependencies and read-only Supabase environment available:

```sh
python experiments/notes_gen/claude_notes/dump_sources.py 74482fa9-7501-42fb-b013-6ca5ea25bb09
python experiments/notes_gen/claude_notes/chem12_ch1/run.py
python experiments/notes_gen/claude_notes/check_chapter.py 74482fa9-7501-42fb-b013-6ca5ea25bb09 --fix
```

`build.py` contains the block helpers. `author.py` assembles topic metadata from the freshly dumped sources, uses the correct Class 12 metadata, and applies the safe answer-balancing and part-link rewrites. `t*.py` retain the earlier explanations and written working. `links.py` adds explicit contextual links. `examples.py` rebuilds all 15 examples with `solved_example`, linked long division, proportional multiplication, and symbolic equation motion. Each figure-tool picture starts with `at: 0`.

The equation player currently joins adjacent numeric factors when removing multiplication signs. Scaled integer long division and the `double_line` tool avoid that bug. All scalar products use operands whose displayed product is exact at the tool's three-decimal precision. Powers of ten, decimal addition/subtraction, units and rounding remain written, with entries in `FIGURE_REQUESTS.md`.

Sources are ignored and must be dumped locally; do not commit them. Never edit the generated `.note.json` directly. The review report is `experiments/notes_gen/codex_log/chem12_ch1/02_report.md`; its first-line hash identifies the reviewed implementation commit. A following report-only commit adds that hash without creating a circular self-reference.

Preview the whole `frontend/` (including `shared/` and `solution/`) with a localhost server, then open:

`/notes/index.html?chapter=74482fa9-7501-42fb-b013-6ca5ea25bb09&topic=1.4&src=files`
