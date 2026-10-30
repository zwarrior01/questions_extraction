# Class 10 Real Numbers: session-written notes

Chapter: `cfdcaeb3-6a9e-47f8-a52b-060540f3fa68`. Topics 1.1–1.3 only. This follows the maths section of `CODEX_NOTES_HANDOFF.md` from `origin/main` at `323064d` (merged into this branch for the expanded trees, three-number HCF–LCM and prime proof tools).

`build.py` is the adapted reference block-helper module; `author.py` reads the supplied topic/subtopic identities; `t11.py`, `t12.py`, and `t13.py` hold the handwritten notes. `run.py` writes the JSON without contacting a model, writing the database, or deploying.

From the repository root:

```bash
python experiments/notes_gen/claude_notes/dump_sources.py cfdcaeb3-6a9e-47f8-a52b-060540f3fa68
python experiments/notes_gen/claude_notes/math10_ch1/run.py
python experiments/notes_gen/claude_notes/check_chapter.py cfdcaeb3-6a9e-47f8-a52b-060540f3fa68 --fix
```

The source dump is required locally and is intentionally not committed. This environment used its available Python and the already isolated Supabase dependency directory because the handoff's machine-specific virtualenv path is absent. Only the source dump and the existing checker's PDF lookup read Supabase.

For local preview, serve the whole frontend, including `shared/`, bound to localhost:

```bash
python -m http.server 8000 --bind 127.0.0.1 --directory frontend
# http://127.0.0.1:8000/notes/index.html?chapter=cfdcaeb3-6a9e-47f8-a52b-060540f3fa68&topic=1.1&src=files
```

The review report, text edition, source-chunk audit, validation output and phone screenshots are under `frontend/notes/data/chapters/cfdcaeb3-6a9e-47f8-a52b-060540f3fa68/review/`. The notes remain drafts for the owner to review; nothing was published to the database.
