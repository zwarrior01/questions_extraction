# Codex task: rework two chemistry chapters (paste this whole file as the prompt)

Read `experiments/notes_gen/CODEX_NOTES_HANDOFF.md` first (on `origin/main`), including hard rules 1-7. Everything in it
still applies. This task fixes notes you already wrote for:

- Class 12 Solutions, `74482fa9-7501-42fb-b013-6ca5ea25bb09` (branch `codex/notes-chem12-solutions`)
- Class 11 Classification of Elements, `eb003ad4-1a17-4bdf-a66a-661c02ed2417` (already in the database as drafts/published; do not write to the database again)

Branch from `origin/main` (it has the maths tools, `solved_example.py` and rule 7), then bring your earlier notes in.
Work on ONE chapter at a time. Start with Solutions. After each chapter, stop and write the report below.

## What was wrong (from the owner's review)

1. **Keywords are not mapped to figure parts.** Every bold/italic keyword that names a labelled part of a figure must be
   linked `{{fig_id.part|words}}` at its first mention near the figure and again where it is explained. Topics with no
   links at all (Solutions 1.1, 1.2, 1.7; Classification 3.1, 3.4, 3.5) must be re-read: if a figure or a tool fits the
   idea, place or link it; if none does, say so in the report.
2. **The keyword check never ran.** `check_chapter.py` printed `keyword check skipped: 'NoneType' object has no
   attribute 'group'` for every topic. Find out why (the PDF url format) WITHOUT editing shared code: tell the owner
   the cause and the one-line fix you would make. Meanwhile do the check by hand: list every bold/italic term in the
   source text and say where in the note it is taught and, if it belongs to a figure, where it is linked.
3. **Worked examples are typed arithmetic.** Rule 7: every example with a calculation (rearranging a formula,
   multiplying, dividing, cancelling, fraction to decimal, long division) is built with `solved_example` and moving
   maths pictures with `in`/`out`, as in `claude_notes/solved_example.py` and `math10_ch1/examples.py`. Rebuild all of
   them: Solutions has 15 (molarity, molality, mole fraction, ppm, Raoult, dTb, dTf, pi, van't Hoff i); Classification
   has the Z-number, nomenclature, effective-charge and radius/energy examples. Powers of 10, logs and roots have no
   tool: keep plain lines and add a `FIGURE_REQUESTS.md` entry.
4. **Figure 1.4 has no part ids**, Figures 1.5 and 1.6 show the wrong view. Do NOT invent parts; leave those entries in
   `FIGURE_REQUESTS.md` (Claude fixes them). Re-run after Claude ticks them.
5. **Commit your builders.** `build.py`, topic modules and `run.py` go in `experiments/notes_gen/claude_notes/<slug>/`
   (`chem12_ch1`, `chem11_ch3`) so the notes can be rebuilt. Never hand-edit `.note.json`.
6. Quote the textbook, do not paraphrase numbers: Example 1.11 gave 61039 vs the book's 61022 g/mol; say which
   you used and why. If the source chunk looks truncated or condensed, list the section instead of filling it from memory.

## Do not

Call any model API, write the database, edit figure code / banks / shared code / specs, invent a figure, tool or part
id, deploy, or start another chapter.

## Report (this is what the supervisor reads, keep it exact)

Write `experiments/notes_gen/claude_notes/<slug>/REPORT.md` with, per topic: subtopics, blocks, figures placed
(fig_id), number of `{{...}}` links, number of `solved_example` blocks, plain-text calculations left (and why), and the
output of `check_chapter.py <chapter_id> --fix` pasted verbatim. Then a section "keyword table": every bold/italic
source term -> topic.subtopic where taught -> figure part linked (or "none: reason"). Then "unsure about".
Commit, push the branch, and print the commit hash. Do not claim "0 problems" unless the pasted output says so.

## Where things go (the Claude-Codex log)

Work and report in `experiments/notes_gen/codex_log/<slug>/`. Name your report `NN_report.md` (the next number after the
task file, e.g. `02_report.md`) instead of `claude_notes/<slug>/REPORT.md`, and put the commit hash in its first line.
Claude's review lands next to it as `NN_review.md`. Read `codex_log/LESSONS.md` before starting: each line is a mistake
already made once, with the rule that prevents it. Figures 1.4-1.6 of Solutions were fixed in `df282e7` (Fig 1.4 parts
`solvent`, `solute`, `escaped`; Fig 1.5 view `solvent` with an `x1` slider and `marker`; Fig 1.6 has a tap between
positive and negative): re-dump the sources and use them.
