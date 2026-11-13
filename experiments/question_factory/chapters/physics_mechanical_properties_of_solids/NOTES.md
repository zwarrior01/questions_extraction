# Mechanical Properties of Solids — writing session

Completed factory steps 1–6 on 2026-11-13 for `physics_mechanical_properties_of_solids`.

## Work completed

- Started the chapter and read the complete factory and figkit handbooks.
- Searched the web for real chapter questions. Collected 34 selected reference questions from five sources: the supplied NCERT exercise text, a mirror of the NCERT Exemplar publication, a chapter-wise JEE Main compilation, dated NEET questions, and the official JEE Advanced 2014 Paper 1. Private excerpts/transcriptions and source URLs are in `refs/`; these are coverage references, not templates for copying. Original source numbering is retained, including the older Exemplar chapter number 9.
- Wrote a six-model, 23-level, 49-variant map covering all 24 syllabus subtopics, with no exclusions. Every selected reference has exactly one mapping. No owner grouping was supplied.
- Wrote all 49 original MCQs, their structured worked solutions and explanations for every wrong option. The 35 numerical questions carry wordless solver plans; the solver calculated their answers and the values of distractors based on mistaken equations. Numerical options use at most three significant figures.
- Included direct questions and harder combinations: separate load tests, uncertainty from two gauge readings, series-wire tensions, three-wire compatibility, constrained thermal expansion, vertical-circle tension, self-weight extension, Poisson contraction, stored energy, and a falling mass caught by an elastic string.
- Attached 12 existing figure tools. No new tool or promotion is required. Inspected all actual question figures through the figkit harness at 360 px and 720 px, including the revised figures after their last changes. Inspection evidence is in `auto/figure_review/`.
- Checked all 49 solution specifications with the solution page's own schema/tool checks: zero problems (`auto/solution_page_checks.json`).

## Decisions and corrections

This was an unattended run; no clarification was requested. Standard Class 11 mechanics and thermal expansion were used where the exam references combine them with the chapter's elastic laws. Small-strain approximations, fixed supports, negligible masses, loss-free energy transfer, and safety-factor conventions are stated where needed.

The self-weight question uses a sufficiently small bottom mass for its self-weight distractors to remain distinguishable. The two constrained rods have unequal free thermal stresses, so the joint is allowed to move even though total length is fixed. The uncertainty question includes the uncertainty of both gauge readings, rather than supplying the extension uncertainty directly.

The wire-test figure rounds long measured lengths too coarsely for this experiment. B1.2 therefore uses symbols on the drawing, with precise lengths and matching symbols in the stem. C1.1 uses sparse ticks and short axis labels; C1.2's curves were spaced so the material label does not sit on the other curve. A density distractor was revised because its rounded value was within 2% of the correct answer.

## Factory and source issues

- Direct NCERT downloads failed through the browser and direct HTTPS attempts; SathEE and ExamSIDE returned access errors. Used the supplied NCERT exercise text, an accessible NCERT Exemplar mirror, and the source URLs listed in `refs/sources.json`. The JEE Advanced reference was read from the official archive. Third-party exam attributions are coverage evidence and were not independently verified against every original paper.
- The supplied NCERT exercise 8.12 gives a volume increase during an increase in pressure. This appears to be a source/transcription error. Authored compression questions consistently use a volume decrease.
- The numerical figure-leak check can mistake a graph tick for an answer's mantissa while ignoring its exponent: a strain tick `1.5` was flagged against `1.5 × 10¹¹ Pa`. The graph now has fewer ticks, which also improves readability. The checker was not changed.
- Existing `shear_slab` has an 8.1 px explanatory footer at phone width. Existing `beam_bending` has some 7.4–8.9 px captions/inset labels at phone width. The figures show the correct mechanisms and were retained; every required quantity is also specified in the stems. These are existing-library typography limitations, not new-tool approvals. The harness also flags the point label A touching the circle in `vertical_circle`; it remains legible. The protected figure library was not edited.
- The finalizer preserves the keyed position for assertion–reason items but can shuffle the other three standard options. A3.2's draft has the prescribed standard order; finalized option texts and key remain correct, but their standard order is not fully preserved. This requires a factory change outside the permitted scope.

## Completion and remaining stages

`check map` reports 0 problems. All 49 items across all 23 levels pass `check level ... all`. `figures` reports 0 questions waiting. `finalize` produces 49 items with 0 failures after shuffling.

No unresolved numerical or conceptual ambiguity is known from this writing review. Independent blind solving remains for the launcher's next stage. No git command, blind pack, factory render, or export was run.

## Set 2 — 2026-11-13

Added 49 questions across all 23 levels, one per existing variant, preserving each form, difficulty and role. Generated and read every set-2 prompt. All 35 numerical keys were calculated and checked through wordless plans; every question has a structured solution and three distractor explanations.

Unattended decisions: used new applications, materials, measurements and error paths; compared equal-volume wires using lengths rather than areas; used unequal hanger segments and unequal constrained rods; tested axial compression in the Poisson-volume question; supplied initial tension rather than extension in the slider launch. Kept all necessary linearity, boundary, mass-conservation and energy assumptions explicit. Reused existing references and figure tools; no web search or new tool was needed.

All 23 `check level ... --set 2` commands pass. All 49 solution-page specifications pass. Inspected the 12 figures at 360/720 px and fixed a graph tick/caption overlap. Existing small captions in `shear_slab`/`beam_bending` and the `vertical_circle` point-label contact remain documented in `auto/set2_figure_review/REVIEW.md`. The repetition check initially counted matching-list labels as identical numerical data; the revised matching scenario includes an actual measured pillar compression.

`figures` reports **0 questions waiting**; `finalize` reports **98 items, 0 fail after shuffling**. Hash comparisons confirm the map, all set-1 drafts/items and every set-1 bank question are unchanged (`auto/set2_preservation.json`). No unresolved content issue is known; independent blind solving remains. No git, blind pack, factory render or export was run.

## Reviewer fix — B3.2-s2 — 2026-11-13

Replaced B3.2's figure with an existing `lab_setup` schematic showing distinct masses (tray m₁ = 1.5 kg, object m₂ = 2.5 kg), distinct lengths (L₁ = 1.10 m, L₂ = 0.70 m), and the given areas. Removed the stray diameter note. Statement, options, key, solution and numerical plan are unchanged. Inspected the final drawing at 360/720 px; the unmodified figkit harness reports zero problems with its bundled fonts explicitly loaded. Evidence: `auto/B3.2-s2-fix/`.

`check level physics_mechanical_properties_of_solids B3 --set 2`: 3/3 pass. `finalize physics_mechanical_properties_of_solids`: 98 items, 0 fail after shuffling. Nothing remains for this fix; no new factory issue. No git, blind pack, factory render or export was run.
