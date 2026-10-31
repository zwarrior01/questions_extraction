# Class 11 Chemistry, Chapter 3 — rework

Chapter `eb003ad4-1a17-4bdf-a66a-661c02ed2417` only. Baseline: the seven notes dumped from Supabase and committed on `origin/main` at `2ba029e`. Before making changes, these topic modules reproduced every baseline note as an equal JSON object.

Run from the repository root with the project's Python dependencies and read-only Supabase environment:

```sh
python experiments/notes_gen/claude_notes/dump_sources.py eb003ad4-1a17-4bdf-a66a-661c02ed2417
python experiments/notes_gen/claude_notes/chem11_ch3/run.py
python experiments/notes_gen/claude_notes/check_chapter.py eb003ad4-1a17-4bdf-a66a-661c02ed2417 --fix
python experiments/notes_gen/codex_log/chem11_ch3/06_audit.py
```

`build.py` contains block helpers; `author.py` assembles the source metadata and applies the safe balancing/linking rewrites. The topic modules retain the baseline explanations and checks. `links.py` adds contextual links using only source-bank part ids. `examples.py` rebuilds six calculation examples through `solved_example`: the triad mean, fifth-period capacity, chlorine/copper radii, valence matching and aluminium oxidation state/covalency. The seven non-calculation examples remain unchanged. The six solutions contain twelve linked pictures; all figure-tool pictures start at `at: 0`.

No model API or database write is made. Never hand-edit generated notes or commit the ignored source dumps. Preview the whole `frontend/` including `notes/`, `solution/` and `shared/` on localhost, with `src=files`.

The unmodified checker currently reports one source-keyword artifact: the bold table header `alence` in 3.7, a truncation of *valence*. Correct valence is already taught. This is reported without changing the source or shared checker, or inserting the misspelling into student notes. Fresh sources preserve bold/italic markup, so the keyword check uses those section terms rather than the PDF path; this run has no skipped-keyword message.

See `experiments/notes_gen/codex_log/chem11_ch3/06_report.md` and `06_keywords.tsv` for the manual term mapping and exact validation output. Its first-line hash identifies the implementation commit; the later report-only commit records that hash.
