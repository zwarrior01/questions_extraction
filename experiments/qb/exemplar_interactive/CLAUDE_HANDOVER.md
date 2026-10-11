# Claude: check pipeline setup functionality only

Pull `pilot/qb-database-practice` with `git pull --ff-only`. This is a setup
milestone for the **third** Exemplar pipeline, one chapter: Class 11 Physics,
Units and Measurement (`22a92853-a286-4b55-bbe4-5af14603ecc7`).

Read `experiments/qb/exemplar_interactive/README.md`, then:

- Run the 14 offline Python checks and the unit-adapter Node checks.
- Run the `smoke` command with a new private output directory.
- Open `/notes/exemplar-interactive.html` and check one guided numerical flow,
  worked reveal, final coloured solution, one conceptual retry, On your own,
  phone/dark theme, and reopening a local attempt.
- Check that the stage has three original fixtures, explicit source provenance,
  in_review/pending, zero paid calls and zero database writes.
- Report concrete functionality defects and the smallest next extraction step.
  Do not re-verify all old blueprints or re-review the entire chapter bank.

No paid calls, PDF downloads, extraction, DB writes/migrations, deploy, merge or
question-bank deletion during this check. These are **synthetic smoke examples**,
not actual NCERT questions or a claim of full chapter coverage.

Both PDF links were empty in read-only chapter metadata on 2026-10-11. Next phase
needs the question and answer PDFs. The author adapter is wired to Muse but has
not been called; PDF extraction is deliberately a separate next phase. Source
bundles with diagrams are deferred until figure mapping is implemented. Physics
checking of real generated solutions remains separate from setup functionality.

Legacy answer/parser files and banks remain unchanged. The shared Guided Solve
renderer only gains an optional chapter title (old default unchanged). Additional
mass/volume/density entry units are a new preview-only adapter.

Return the exact VPS server command and PowerShell SSH tunnel from the README.
