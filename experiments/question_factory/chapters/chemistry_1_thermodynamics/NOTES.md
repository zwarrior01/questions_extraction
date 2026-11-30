# Thermodynamics authoring notes

## Decisions and source quality

- Work is unattended as requested. No git commands, blind pack, chapter render or export are authorised for this session.
- Read CODEX_FACTORY.md, FIGKIT.md and figkit REVIEW.md. Started the chapter and imported all six owner reference sources and PROFILE.md.
- Textbook passages ARE available: the supplied NCERT Chemistry Thermodynamics chunks are the main content basis. Synthetic named syllabus subdivisions with empty chunk lists are linked to their genuine parent-section passages. Heading-only material is explicitly excused where appropriate.
- Preserve the five models of the owner's model-guide taxonomy. The separate owner_grouping input is null, so no fabricated owner variation identifiers are used.
- Final bank: 58 original four-option questions, nine numerical (15.5%, versus the supplied profile's 16%). There are 46 concept, two graph and one statement question; no assertion–reason or match questions. One negative question and one four-statement question approximate the profile's small proportions. Median stem length is 24 words (reference median 28). Difficulty counts are 1: 1, 2: 14, 3: 27, 4: 16. No difficulty-5 item was forced from unreliable benchmark labels.
- All 496 numbered owner reference records are placed exactly once. The five unnumbered taxonomy paragraphs are mapped separately at model level.
- The PYQ-labelled inputs contain numerous repeated, underspecified “Benchmark” placeholders with year labels. These are not usable examination questions or verified historical papers. Their reference-map notes explicitly mark provisional placement in a named branch. They are not copied, assigned invented answers, or used as reliable difficulty evidence.
- Aakash 25 is unreadable; 68, 93, 110 and 112 lack diagrams, lists or data. Retain each with a provisional topic placement and explicit caveat. Aakash 49 and 65 are off-chapter stoichiometry prerequisites; retain under reaction-extent applications rather than invent extra thermodynamics patterns.
- Some source formulations are ambiguous or incorrect (notably work “by” versus chemistry work “on”, vague entropy conditions, missing physical states). New questions will state the necessary convention/conditions and use independent numbers and situations.
- Residual entropy, entropy integration, reversible adiabatic gas scaling, Trouton’s rule, Kirchhoff/van ’t Hoff relations, cell work/EMF derivatives and Carnot cycles occur in the owner's taxonomy/references. Preserve them as standard Class 11–12 extensions, using core energy/entropy principles, rather than pretending all are derived in the supplied chemistry passages.
- No web source was needed: the supplied substantive references and syllabus cover all planned question kinds. No PYQ date or authenticity claims are made in the questions.

## Work and validation

- Resumed from the existing started chapter and passing map. The first fresh all-level check found A1.4 missing despite the cached status reporting all 18 levels passed. Added that four-statement item; retained all 57 existing variants/questions.
- Reviewed every drafted stem, set of alternatives, key and worked explanation. Clarified a common initial temperature in A4.3, the direction of dilution in B5.3, and molar atomisation in B3.1. Replaced copied/truncated stem fragments in solution `ask` fields with concise, complete descriptions of the requested result.
- All numerical keys are obtained from the wordless solver through explicit chemistry plans, with options and their metadata rotated together. The chapter-local authoring script uses the factory virtual environment, whose SymPy dependency is not present in system Python.
- Reused the existing `graph` tool for A3.3 (two p–V paths) and B2.1 (Hess enthalpy levels). Inspected the saved phone/laptop contact sheet at `figure_review/sheet.png`: endpoint and route labels are readable, lines and labels are separate, no numerical answers or worked results appear. Direction is specified by the stems/captions; graph axes have no numbered scale. All four stored size checks report no problems. No new figure tool or promotion was needed.
- Chapter-local `build_chapter.py`, `write_drafts.py` and `review_figures.py` preserve the authoring sources and diagram-inspection procedure. Regeneration is deliberate; do not run them casually over later reviewed edits.

## Final validation (2026-11-30)

- `./qf.sh check map chemistry_1_thermodynamics`: 0 problems; five models, 18 levels, 58 variants, all 496 numbered references mapped exactly once; 30 syllabus subtopics covered and two heading-only entries explicitly excused.
- `./qf.sh check level chemistry_1_thermodynamics all`: every level passes, 58/58 items.
- `./qf.sh figures chemistry_1_thermodynamics`: 0 questions wait for a drawing.
- `./qf.sh finalize chemistry_1_thermodynamics`: 58 items, 0 fail after shuffling. Reported key positions: 1: 19, 2: 7, 3: 17, 4: 15.
- Completed through step 6. No git command, blind pack, chapter render or export was run. Subsequent independent blind solving and publishing steps belong to the launcher/reviewer.

## Uncertainty and factory issues

- Reference authenticity and extraction quality remain the main limitation: benchmark placeholders cannot support historical-paper claims or reliable difficulty estimates. PROFILE.md calls all 496 records real questions, but many plainly lack sufficient data. Its style proportions were followed approximately; its authenticity claim was not adopted.
- `status` reports cached level results and can appear fully passing after the map acquires an additional variant. The fresh all-level check caught this discrepancy and the missing item was fixed; no factory code was changed or check bypassed.
- The generic writing prompt uses physics-specific examples even for this chemistry chapter. Decisions were based on the actual chemistry passages, owner references and explicitly recorded Class 11–12 extensions.
- No unresolved validation failures or figure requests remain. Independent blind verification has intentionally not been performed in this authoring session.

## Blind disagreement fixes (2026-11-30)

- D1.3: stated the forward gas-mole change (Δn_g = +1) and made the enthalpy correction explicit in the solution; key remains the option with `u + RT − Ts`.
- E3.1: specified a Carnot engine and absolute temperatures in kelvins; common additive shifts lower its efficiency. Key remains unchanged.
- Checks: D1 and E3 both pass; finalization reports 58 items and 0 failures. No blind pack, render, export, or git command was run.
