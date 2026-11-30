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

## Exam-pattern extension (2026-11-30)

- Reviewed CODEX_FACTORY.md, the existing map and level-writing instructions, PROFILE.md, and the substantive unmatched reference questions. Worked unattended, with no clarification requests or git commands.
- Appended five variants in existing levels, each with `"extension": "exam"`, and one original set-1 question per variant:
  - A1.5, **Kinetic energy at three-phase equilibrium** (Aakash 58): distinguishes common equilibrium temperature and classical mean molecular translational kinetic energy from phase-dependent entropy and potential energy. Uses CO₂ rather than the reference's water, with the classical model explicit.
  - A4.5, **Heat-capacity ratio of a monatomic gas mixture** (Aakash 106): adds component heat capacities before taking their ratio. Uses unequal helium/neon amounts instead of equal gas volumes. Both gases have the same monatomic heat-capacity model; they need not be the same chemical species. The numerical key is computed by a symbolic program and independently validated through the factory's wordless solver plan.
  - B2.5, **Thermodynamic basis of Hess’s law** (curated anchor 15): tests why reaction-route enthalpy totals follow from the first law and the state-function character of enthalpy, rather than another reaction-combination calculation.
  - B3.4, **Energy lowering on bond formation** (Aakash 64): compares a bound BrCl molecule with separated ground-state gaseous atoms and connects the lower molecular potential energy to energy release.
  - C1.4, **Entropy and molar-entropy units** (Aakash 145): asks for both units explicitly, correcting the reference's ambiguity between total entropy (J K⁻¹) and molar entropy (J mol⁻¹ K⁻¹).
- A1.5 and A4.5 carry the description note **"beyond the textbook passages"** for their classical equipartition and gas-mixture content. B3.4 carries the same note for its explicit microscopic potential-energy comparison. Their models are standard NCERT/exam physics and chemistry; the remaining new material follows the supplied Hess-law and entropy passages.
- Skipped all unspecified, generic, synthetic and placeholder benchmark kinds: they do not define solvable physical systems, processes, reactions or data, and cannot justify invented non-ideal thermodynamics variants. Skipped Aakash 112's matching kind because both lists are absent; its answer mappings cannot reconstruct the question. Skipped Aakash 49 (hydrocarbon identity from combustion-volume stoichiometry) and 65 (molecular mass from vapour density) because these standalone mole-concept/gaseous-state calculations do not test chapter thermodynamics. These exclusions override no existing entries: earlier provisional placements remain intact.
- Preserved every existing model and level's metadata, all 58 existing variants, every previous draft item, and the complete existing `reference_map`, verified against a pre-edit snapshot. The new descriptions identify their reference provenance; their `refs` arrays are empty so existing variants' reference lists and existing one-to-one placements remain unchanged. No existing codes were changed, renumbered or removed.
- Validation: map reports five models, 18 levels, **63 variants and 0 problems**. A1 (5/5), A4 (5/5), B2 (5/5), B3 (4/4) and C1 (4/4) all pass their level checks. `figures` reports **0 questions wait for a drawing**. `finalize` reports **63 items; 0 fail after shuffling**.
- No blind pack, chapter render or export was run. No unresolved factory issues or requested work remain for this extension; independent blind review remains a later session's responsibility.

## Exam-style fixes (2026-11-30)

- Rewrote A2.4, B5.3, D1.3, E2.1, C2.4 and B3.4 only, preserving their variant codes, skills and difficulties. Updated options, distractors and worked solutions together.
- A2.4 now uses numerical non-ideal endpoint data. B5.3 uses chemical dilution data and measured heating enthalpies in a Hess cycle, retaining the temperature comparison without requiring recall of Kirchhoff's law. C2.4 gives the equal-vaporisation-entropy assumption and actual liquid boiling data instead of requiring Trouton's rule. All three have validated numerical solver plans.
- D1.3 requires counting gaseous stoichiometric coefficients while excluding liquid water. E2.1 has four distinct work expressions. B3.4 directly asks about the changes accompanying Br–Cl bond formation.
- Checks: A2 (4/4), B5 (3/3), D1 (3/3), E2 (2/2), C2 (4/4) and B3 (4/4) pass. Finalization: 63 items, 0 fail after shuffling. No unresolved issues or disputes; no git, blind pack, render or export commands were run.

## Set 2 (2026-11-30)

- Worked unattended as requested; chose new chemical contexts, process conditions and numerical data for all 58 variants, preserving each mapped form, difficulty and role. Kept the pattern map and set 1 unchanged.
- Applied the benchmark notes while writing: used standard chemistry notation and concise stems, stated only needed conditions, removed explanatory clauses from options, and used fresh numerical values. Reused the chapter's existing graph tool where a figure was needed.
- All 18 set 2 level checks pass, including earlier-set similarity and numerical-plan checks. `figures` reports 0 questions waiting; `finalize` reports 126 items and 0 fail. No blind pack, render, export or git command was run.

## Blind disagreement fixes (2026-11-30, set 2)

- B5.1-s2: clarified stoichiometric mixing, fixed volumes and the dilute-solution heat-capacity approximation; key remains the doubled temperature rise.
- D2.2-s2: corrected the sign analysis and key. K<1 gives ΔrG°>0; Q<K gives ΔrG<0.
- E3.1-s2: specified a Carnot engine and absolute temperatures; common positive shifts lower its efficiency.
- Checks: B5, D2 and E3 set 2 pass. Finalization reports 126 items and 0 failures. No blind pack, render, export or git command was run.

## Reviewer fixes (2026-11-30, set 2)

- Corrected all 30 flagged variants across 15 draft files: clarified stems and symbols, aligned distractor explanations with actual option positions, repaired numerical options and their solver plans, and replaced copied or placeholder scientific explanations in both explanation and solution fields.
- B2.1 now has downward arrowheads on all three transitions and a question mark on the unknown step. Replaced B5.3 with a new symbolic dilution/Kirchhoff question that explicitly includes added water among the reactants. B4.2 specifies formation from gaseous Br₂ rather than assigning a standard formation enthalpy to that nonstandard reference state.
- E1.1 consistently uses 300 K in the stem, options and solution: changing everything to 298 K duplicated set 1's numbers and failed the required similarity check. The final 300 K version passes and resolves the temperature mismatch.
- All 15 changed set 2 levels pass; finalization reports 126 items and 0 failures after shuffling. No outstanding issues or disputes. No git, blind pack, render or export commands were run.

## Set 2 exam-style repairs (2026-11-30)

- Rewrote B1.2-s2, B3.4-s2, B4.3-s2, B5.3-s2, C1.3-s2, C3.3-s2 and D3.1-s2 after reviewing CODEX_FACTORY.md, PROFILE.md and local exam references; retained their variants, skills, conceptual nature and difficulty.
- Standardised thermodynamic symbols and units; replaced gaseous NaCl with covalent HCl; stated the dissolution entropy assumption; made options parallel; replaced the circular slow-reaction answer with activation-energy reasoning; expressed coupling through stoichiometric moles of ATP. Updated explanations, worked solutions and distractors throughout.
- All seven specified level checks with --set 2 passed. Finalization: 126 items, 0 fail after shuffling. No disputes or unresolved factory issues. No git, blind pack, render or export commands run.
