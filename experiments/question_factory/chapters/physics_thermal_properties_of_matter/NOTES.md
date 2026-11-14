# Thermal Properties of Matter — authoring notes

## Completed work and decisions

- Read CODEX_FACTORY.md completely, then FIGKIT.md (and its review checklist). Started the chapter from its initial unstarted state and completed factory steps 1–6. No git command, blind pack, render or export was run.
- Used all six owner-provided reference sources and PROFILE.md. This chapter has NCERT textbook passages, tables and exercises; those passages, the supplied references and standard Class XI physics underpin the questions. No outside web collection was needed because the supplied references already cover the examined kinds.
- Final map: five models, 20 levels, 80 variants, one authored MCQ per variant. The larger-than-typical map preserves separate practice for the breadth of the 322 reference questions: tape corrections, anisotropy, constrained composites, gas heat capacities, recoil energy, phase endpoints, series/parallel conduction, radial transport, shields and cooling approximations.
- Every one of the 322 numbered questions is assigned exactly once in reference_map and the corresponding variant refs list. The five unnumbered model-guide summaries have separate model-overview assignments, giving 327 reference-map entries. The owner grouping input is null; the guide's five model headings supply the organization.
- All 13 substantive subtopics are covered. The introductory motivation is explicitly excused, with its actual heat/temperature/transport concepts covered in the substantive subtopics.
- Authored 80 four-option single-correct MCQs, including source forms originally supplied as integer answers. There are 36 numerical plans, five graph items, one assertion–reason and two statement items. Median stem length is 32 words, versus the source profile's 31. Difficulty spans 1–5, including composite constraints, inelastic collision energy, variable conduction, ice growth, radiation shields and exact radiative cooling.
- All numerical keys and rounded numerical options are checked by the factory's equation solver. Original numerical data and wording were used. Every item has a worked solution and explanations for all three distractors.
- Five figures reuse the existing graph tool: scale calibration, heating slopes, phase-change heating, blackbody spectra and logarithmic cooling. No lab figure tool or promotion is needed. The graph figures contain the supplied situation/data, without computed answers. No separate figure rendering was run, as instructed.
- Retained write_drafts.py and additional_items.py as chapter-local authoring helpers. The JSON drafts and pattern tree are the factory inputs. The helpers evaluate declared equations with SymPy to format original options; qf independently validates the submitted plans.

## Source uncertainties and corrections

- Reference extracts are coverage evidence rather than reliable answer keys. Several contain date substitutions for fractions, missing graphs and truncated stems. JEE Main 31 is nearly unreadable and provisionally assigned to staged heating by its position and surviving fragments. JEE Main 32 is placed with gas path heat capacities because its surviving options concern adiabatic heat capacity. The original sheets would be needed to establish their exact intended forms.
- The guide's single bimetal radius formula omits essential layer-thickness and elastic assumptions. The authored question tests the robust bending direction, rather than treating that formula as universal.
- The supplied concentric-black-shell answer neglects radiation returned to the maintained inner shell. D3.4 explicitly balances that return and the outer surface's radiation: θ⁴ = a²T⁴/(a² + b²). The simplified θ = T√(a/b) is not used as an exact result.
- The phase-diagram passage prints an erroneous water triple-point pressure (6.11 × 10⁻³ Pa). No item uses that value. The questions use the coexistence properties, not this transcription error.
- Entropy and gas path heat capacity occur in the supplied NEET/Aakash/Main references but overlap adjacent thermodynamics content. The entropy item supplies ΔS = Q_rev/T explicitly; its remaining calculation is latent heat. The gas item distinguishes molar, mass-specific and path heat capacities using standard Class XI relations.
- Exact logarithmic cooling and the mean-temperature approximation are separate variants. E2.4 explicitly requests the approximation, avoiding ambiguous competing interpretations of reference cooling-time answers.
- Initial temperatures of an ice–pellet collision specify phase readiness rather than entering the numerical latent-energy calculation; an UNUSED_GIVEN warning on that temperature is expected and physically harmless.

## Factory issues

- With unit_mode as_given, products/ratios involving Celsius quantities can crash the checker with Pint OffsetUnitCalculusError. Normal SI mode handles Celsius inputs correctly, but a Celsius-valued find then crashes during answer conversion: factor_badge receives None (TypeError in experiments/wordless/wsp/solve.py). No solver or factory files were changed. The authored thermometry/mixing questions request absolute kelvin temperatures, and the successive-interval cooling question requests temperature excess in kelvin. Their ordinary physical equations and SI plans pass the existing checks.
- The existing blackbody figure tool prints T₂ > T₁ even with values:false. It would disclose a temperature-ordering answer. The spectral item instead uses the documented general graph tool with blackbody-shaped Planck curves and P/Q labels, with no temperature-order annotation.
- The thermal laws are mostly absent from the wordless solver's laws/physics.json catalogue, producing informational LAW_NEW warnings. The equations still receive unit, solve, back-substitution and answer-option checks. The catalogue was left untouched as required.
- This environment provides python3, not an unqualified python executable.

## Final verification

Completed on 2026-11-13:

- `./qf.sh check map physics_thermal_properties_of_matter`: 0 problems; 80 variants, 327 reference entries.
- `./qf.sh check level physics_thermal_properties_of_matter all`: all 20 levels pass, 4/4 items per level (80/80 total).
- `./qf.sh figures physics_thermal_properties_of_matter`: 0 questions wait for a drawing.
- `./qf.sh finalize physics_thermal_properties_of_matter`: 80 items; 0 fail after shuffling. Final key distribution: 22, 23, 16, 19 across positions 1–4.
- Additional chapter audit confirmed reference-map/variant-ref agreement, unique assignment of every reference, matching map/item nature and difficulty, and exactly one anchor per level.

No authoring or validation step remains within the requested scope. Blind solving, rendering and export are left for the starting program.

## Exam-style revisions — 2026-11-13

Rewrote A4.2, B2.3, B3.1–B3.4, B5.3 and E3.4 against the reference profile. Replaced tuple-style rod data, undefined option symbols, fragmented calorimetry wording, qualitative mixing intervals, the supplied entropy formula, implausible calorimeter distractors and perturbation terminology. B3.2 now requires a two-stage numerical heat balance; B3.3 quantifies the heat-loss bias. Updated options, distractors, solutions and numerical plans where needed, preserving variant skills and difficulty ratings. All five affected level checks pass (4/4 each); finalization reports 80 items and 0 fail after shuffling. No disputes or new factory issues. No remaining work in this repair scope; no git, blind pack, render or export commands were run.


## Resumed authoring verification — 2026-11-14

- Read CODEX_FACTORY.md completely, then FIGKIT.md, and resumed from `./qf.sh status physics_thermal_properties_of_matter`. The saved state already contained the completed map, 20 levels, 80 questions, and downstream artifacts from previous work. Decision: preserve completed authoring and validate it rather than restart the chapter or regenerate downstream artifacts.
- Re-read the supplied PROFILE.md and source manifest. Retained the owner-reference map and existing source/style decisions documented above; no missing question kind requiring web collection was identified during this continuation.
- The current all-level check rejected A4.2 and B3.1 because each stem had 57 words against the 50-word limit. Shortened them to 48 and 46 words, respectively, preserving every numerical given, the series constraint and equal areas, and the calorimeter's initial temperature and insulation. A4.2 now also explicitly prevents buckling. Updated their solver-plan stems and find-quantity quotations. Keys, options, equations, and worked solutions remain valid and passed the solver checks.
- The JSON drafts are authoritative; the retained authoring helper scripts predate the editorial revisions and were not rerun.
- Final verification: map check reports 0 problems (80 variants, 327 reference entries); `./qf.sh check level physics_thermal_properties_of_matter all` passes all 20 levels, 80/80 questions; `./qf.sh figures physics_thermal_properties_of_matter` reports 0 questions waiting; `./qf.sh finalize physics_thermal_properties_of_matter` reports 80 items and 0 fail after shuffling. Key positions: 24, 21, 17, 18 across positions 1–4.
- No new source uncertainties or factory issues were found. Earlier source and solver limitations remain documented above. No git, blind pack, render or export commands were run in this continuation; existing downstream artifacts were left for the starting program to refresh.
- All requested authoring and validation work is complete.

## Set 2 (partial)

Prepared and checked A1, A2 and D1 (four questions each). Chose short exam-style stems and options, physical contexts, and distinct situations and mistakes in response to the benchmark. Prompts were generated for all 20 levels. The other 17 levels (A3–A5, B1–B5, C1–C4, D2–D3 and E1–E3) still need drafts and level checks; set 2 is incomplete. Figures reported 0 waiting, and finalize reported 92 items with 0 failures; these results cover only the drafts present, not the missing levels. No blind pack, render or export was run. Factory issues: none established.

- Clarified A2.2-s2 with a common temperature rise, fixed masses and constant expansion coefficients; expanded the density-ratio explanation. A2 set 2 check passed, and finalization reported 0 failures. No factory issues.

## Set 2 exam-style repairs — 2026-11-14

Rewrote A1.2-s2 with a labelled calibration graph and consistent symbolic temperature-interval options, A1.4-s2 to distinguish heat absorption from temperature change during melting, and D1.1-s2 as an application of Kirchhoff’s law. Updated figures, keys, distractors and worked solutions as needed; preserved each variant, skill, form and difficulty. A1 and D1 set 2 checks both pass (4/4); finalization reports 92 items and 0 fail after shuffling. No disputes, new factory issues or remaining work within this repair scope. No git, blind pack, render or export commands were run.

## Blind disagreement review — 2026-11-14

A1.2-s2 already keys option 4, matching the reported blind answer. Its calibration gives 2 K per division, so the question was left unchanged and the discrepancy recorded in auto/disputes.json. The A1 set 2 check passed (4/4), and finalization reported 92 items and 0 failures. No new factory issues.

## Set 2 completed — 2026-11-14

Preserved the map, set 1 and the 12 completed set 2 questions in A1, A2 and D1; added the missing 68 questions. Read every regenerated level prompt and the benchmark. Chose new situations and unknowns, concise exam wording, standard time periods, meaningful distractors and consistent option notation (median stem: 33 words). Numerical answers were evaluated from equations and checked independently by qf. Reused existing tools for all nine set 2 figures and inspected phone/laptop previews. All 20 set 2 level checks pass, covering 80/80 variants; figures reports 0 waiting; finalize reports 160 items and 0 fail. The chapter-local `write_set2.py` reproduces only the 17 newly completed levels. Nothing remains in this authoring scope; no new factory issues. No git, blind pack, qf render or export commands were run.

## Blind disagreement review — 2026-11-14

Corrected A5.2-s2's overlapping option and specified positive expansion coefficients. Left C4.1-s2, C4.4-s2 and E2.3-s2 unchanged; their keys follow from the conduction integrals and cooling-graph slopes, as recorded in auto/disputes.json. A5, C4 and E2 set 2 checks each passed 4/4; finalization reported 160 items and 0 failures. No new factory issues or remaining work in this repair scope.

## Figure repair — 2026-11-14

Removed the misleading A4.2-s2 figure: the shared rods tool hardcodes “expansion prevented” and has no label parameter, while the cooling question describes its setup fully. A replacement figure with a neutral label remains desirable. The A4 set 2 check passed (4/4); finalization reported 160 items and 0 failures. No git, blind pack, render or export was run.
