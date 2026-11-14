# Thermodynamics factory notes

## Completed work

- Read CODEX_FACTORY.md and FIGKIT.md completely, then ran steps 1–6 from a new chapter.
- Built seven models, 23 levels and 68 variants in `pattern_tree.json`. All 16 syllabus subtopics are covered. All 370 supplied reference questions are mapped exactly once; the five model-guide rows are taxonomy rather than additional questions. Their owner-model relationships are recorded on the levels.
- Wrote one original four-option question per variant, with a worked solution and an explanation for every distractor. Twenty-four questions have numerical equation plans, including the two whose options are simple fractions. Keys and units of these numerical items were checked by the wordless solver.
- Reused the existing `graph` tool for 11 figures. Inspected every figure at phone and laptop widths through the figkit preview harness. Fixed crowded labels and enlarged one graph; final measurements have zero errors and zero warnings. Evidence and the completed visual review are in `figure_review/`.
- Final map check: **0 problems**, 16/16 subtopics, 370 references.
- Final `./qf.sh check level physics_thermodynamics all`: **68/68 pass**, all 23 levels pass.
- Final `./qf.sh figures physics_thermodynamics`: **0 questions wait for a drawing**.
- Final `./qf.sh finalize physics_thermodynamics`: **68 items; 0 fail after shuffling**. Final key positions: 17 first, 20 second, 16 third, 15 fourth.
- Status confirms a 68-question bank, 23/23 passing levels, no blind pack and no export. No git commands, blind pack, factory render or export were run. Figure preview sheets are inspection artifacts, not the chapter render/export.

## Decisions and source basis

- Startup supplied the owner's PYQs, curated anchors, Aakash extraction, model guide and PROFILE.md. Used those six local sources for the map and style. No web search was needed: they cover the question kinds used in the chapter.
- The chapter has **no textbook passages** (`no_chunks: true`). Wrote from the supplied syllabus, references and standard Class 11 NCERT content, as authorised. No chunk IDs were fabricated.
- The map exceeds the usual 35–60-variant guideline because the references contain distinct entropy, molecular-theory, real-gas and dissociation questions as well as the core syllabus. Kept these as labelled reference extensions. Supplied nonstandard constitutive or entropy relations in those stems; dissociation explicitly neglects bond energy and asks only for the active-mode contribution.
- Preserved the owner's five broad models across our seven: owner A maps to A/B/C, B to D, C to E, D to F, and E to G.
- Approximate profile match: median stem length 25 words (source median 29); 24/68 numerical plans, about 35% (source numeric-options share 32%); two statement questions, one assertion–reason and one match question. Answer-only reference forms were adapted to the factory's required four-option format.
- Used positive heat into the system and positive work by the gas consistently. Distinguished reversible adiabatic paths from rapid irreversible/free expansions. Total heat input, not net heat, is the efficiency denominator.
- Draft JSON and the final bank are authoritative; removed temporary authoring scripts after verification so they cannot overwrite editorial fixes.

## Uncertainty and source limitations

- Several source entries are truncated or mix nearby questions; some fractions were converted into spreadsheet dates. Mapped damaged entries by surviving physical terms and flagged provisional placements in `reference_map`. Did not trust their extracted keys.
- Some curated references have inconsistent cycle descriptions or duplicate/equivalent alternatives. New questions were solved independently rather than following those keys.
- Entropy and real-gas extensions go beyond the chapter's listed subtopics but are explicitly represented in the owner's material. Their placement is intentional, with the nearest relevant syllabus subtopic and a supplied defining relation where needed.
- This is the writing session only. Blind solving and owner review remain for the launcher’s later workflow, as instructed.

## Factory issues

- **Percent output scaling in the wordless solver:** a dimensionless efficiency find declared with unit `%` was returned as value `0.3` with unit `%`, although the physical efficiency is 30%. The checker accepted the matching `0.3 %` option. The solver's answer-unit conversion in `experiments/wordless/wsp/solve.py` skips dimensionless scaled units. Fixed E3.1 by posing and answering the efficiency as the dimensionless fraction `0.3`, with a matching unitless equation plan and distractors. No solver or factory files were changed. Percentage *givens* in F3.1/F3.2 convert correctly.
- **Fraction-option detection gap:** the factory's numeric-options regex does not classify options such as `1/2` or `1/3` as numbers. Supplied equation plans anyway for A2.2 and F2.3, so their keys are checked rather than relying on that detection gap.
- Environment has `python3`, not `python`; factory commands use qf.sh and its supplied virtual environment.

## Blind-disagreement review

- Reviewed B2.2, E1.1, E1.2 and E2.1; their keyed answers are correct. Recorded the calculations and graph ordering in `auto/disputes.json`. No draft changes were needed.

## Exam-realism fixes — 2026-11-14

- Rewrote D1.3 in List-I/List-II format with A–D labels and First Law relations, including monatomic isobaric heat partition.
- Replaced G3.3's supplied Clausius inequality with an equal-work comparison of reversible and irreversible engines, retaining second-law inequality reasoning through the reversible efficiency bound.
- Replaced E3.3's Otto-formula recall with a Carnot-cycle derivation from the overall volume ratio and isothermal expansion factor. Updated all three keys, distractors and worked solutions; retained variant IDs, natures and difficulties.
- Required D1, G3 and E3 checks: each 3/3 pass. Finalize: 68 items, 0 fail after shuffling. No new disputes or factory issues; no git, blind pack, render or export commands run.

## Set 2 — partial work

- Generated set-2 prompts for all 23 levels. Wrote and checked A1, D3 and F1: each passes 3/3. The other 20 levels still need their set-2 drafts and checks; this set is incomplete.
- Used compact exam wording, avoided giving definitions in stems, and distinguished adiabatic from reversible processes. For the engine comparison, used equal heat input to ask about work output rather than repeating the earlier efficiency comparison.
- `./qf.sh figures physics_thermodynamics` reports 0 questions waiting for a drawing among the drafts present. This does not cover the missing set-2 questions. Finalize was not run on the incomplete set. No blind pack, render, export or git commands were run.
- Factory issues: none encountered in the completed level checks. The semantic similarity check accepted closely related questions, so future drafts still need editorial comparison with the earlier set.

## Set 2 — completed

- Added one question for each of the 68 mapped variants. All 23 individual set-2 level checks pass, including the checks against earlier questions. The map and earlier draft sets were left unchanged.
- Used the benchmark to choose concise exam wording, standard pressure–volume diagrams and real water/ice data for phase changes; omitted unnecessary assumptions and supplied definitions. Changed the situations and the quantities asked where the variant permitted, including compression paths, engine cascades and entropy balances. Kept conditions needed for a unique answer, including the binding-energy convention for dissociation.
- Reused the existing graph tool; `./qf.sh figures physics_thermodynamics` reports **0 questions wait for a drawing**. `./qf.sh finalize physics_thermodynamics` reports **136 items; 0 fail after shuffling**. Numerical plans include the fraction-valued graph and engine comparisons so their keys are checked despite the known fraction-detection gap.
- Factory issues: none newly encountered. No git, blind pack, render, export or web search was run. Blind solving and owner review remain for the later workflow.

## Blind disagreement — G2.3-s2

- Clarified that the reversible cycle is for a closed system and asks for net work over the complete cycle; corrected the explanation of the 15T₀S₀ distractor. The existing key remains correct.
- G2 set 2 check: 3/3 pass. Finalize: 136 items, 0 fail after shuffling. No factory issues encountered.
