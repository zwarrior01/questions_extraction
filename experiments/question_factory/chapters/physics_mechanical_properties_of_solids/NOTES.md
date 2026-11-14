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

## Exam-map extension — 2026-11-14

Added **32 exam-extension variants and 32 original set-1 questions**, covering 41 of the 42 supplied uncovered-kind descriptions after grouping repetitions. Kept all existing model/level metadata, all 49 existing variant objects, reference mappings and all 98 earlier draft items unchanged. New levels are A4, C5, D6, D7 and D8; every addition uses the next free code. All new variants have `extension: "exam"`; descriptions explicitly say **"beyond the textbook passages"** where the supplied passages do not teach the extension. The larger map (81 variants, 28 levels, six existing models) is necessary to preserve all established variants while covering these exam forms.

| New variants | Coverage and reason for adding |
|---|---|
| A1.3 | Normal stress on an inclined section; requires resolving force and enlarging the section area. |
| A3.3 | Characteristic numerical metallic modulus, including typical mild-steel Young’s modulus; distinct from calculating modulus. |
| A4.1–A4.3 | Factors affecting elastic response, composition-dependent impurity effects, and the ordinary temperature trend explained by interatomic potential stiffness. |
| B5.3 | Symmetric midpoint sag and cord tension; groups the two central-load descriptions. |
| C3.3 | Plastic shape recovery versus bulk compressibility; avoids the unsupported claim that plasticity alone implies zero bulk modulus. |
| C5.1–C5.2 | Bridge fatigue and spring-balance calibration after cyclic weakening; distinguishes structural weakening from an instrument scale-factor error. |
| D1.3 | Definition of shear modulus using matching stress and strain. |
| D3.3–D3.4 | Definition of compressibility, and the infinite-modulus/zero-compressibility incompressible limit. |
| D4.3–D4.4 | Definition and sign convention of Poisson ratio, and permissible bounds/excluded values; groups all three bounds descriptions. |
| D6.1–D6.6 | The four requested elastic-constant identity forms, numerical Poisson ratio from Y/G, and the general Y/G comparison. Equivalent identity-recognition and numerical-ratio descriptions share variants. |
| D7.1–D7.4 | Polytropic bulk modulus; isothermal/adiabatic formulas and comparison; diatomic ratio; exact finite isothermal volume decrease (including pressure doubling). |
| D8.1–D8.5 | Couple per unit twist and radius/length scaling; equal-couple twist ratio; surface shear strain; hollow/solid torque strength; junction rotation between rods with fixed remote ends. |
| E1.3 | Stored elastic energy in a twisted cylindrical wire. |
| E3.3 | Final heating from a snapped wire’s released elastic energy. |
| F2.3 | Steel in bridges in assertion–reason form, linked to strain at a specified stress. |

Unattended scope decisions:

- Excluded **work required to stop a rolling solid circular disc**: this tests rolling translational/rotational kinetic energy and belongs to rotational motion. None of the other supplied descriptions was unreadable. The exact 42-description mapping and exclusion are saved in `auto/exam_extension_manifest.json`; no reference IDs were invented.
- The actual `refs/` contains the earlier five selected NCERT/Exemplar/JEE/NEET sources, but **no PROFILE.md and no owner-PYQ/Aakash question files**. Used the supplied uncovered-kind descriptions as the extension evidence and followed the existing concise single-correct-option exam style, including statements, an assertion–reason item and a negative question. Did not copy source wording or numerical data.
- Bulk modulus cannot be inferred from permanent shear/shape deformation alone. C3.3 therefore tests the valid distinction rather than assigning zero bulk modulus to every ideal plastic material.
- Impurities do not have a universal direction of effect on modulus. A4.2 asks for the justified composition-dependent conclusion; A4.3 states the ordinary-metal temperature trend rather than a universal law.
- Poisson bounds use positive **finite** bulk and shear moduli: −1 < ν < 1/2, with endpoints understood as limiting cases. Negative values are allowed. Accordingly the general stable isotropic comparison is 0 < Y/G < 3; the usual Y > G statement is not universal for materials with sufficiently negative Poisson ratio.
- Hollow/solid torsional strength requires equal **length** as well as mass and material, and the same limiting shear stress. D8.4 states these conditions. D8.1 defines the requested couple-per-unit-twist explicitly as GJ/L and distinguishes it from the alternative terminology "torsional rigidity" meaning GJ.
- Junction-twist questions need boundary conditions; D8.5 fixes both remote ends and applies the couple at the junction, so the two restoring couples add. The exact rotation is expressed through its coefficient x in x/π rad.
- The snapping-wire prompt specifies the **final** state after all stored elastic energy has become heat within the wire. It does not conflate immediate elastic recoil or reversible thermoelastic cooling with eventual internal dissipation.
- The percentage question asks for the numerical coefficient x in x%, with dimensionless x and the equation x = 100(1 − p₁/p₂). This is a percentage calculation with an exact finite pressure ratio, not the small-change bulk-modulus approximation. A preliminary plan exposed a solver limitation: a dimensionless fractional answer declared in unit `%` is not rescaled to percent in its final output. The factory/solver was left unchanged; the final question and its dimensionless coefficient plan agree directly. Likewise the exact coefficient form in D8.5 avoids unsupported π-valued option syntax.

All numerical keys were calculated by the factory’s wordless solver; the steel recall plan records the standard table value as a material constant. Every new item has a structured worked solution and explanations for each wrong option. Reused `oblique_section`, `vector_diagram`, `torsion_shaft` and `lab_setup`; no new drawing tool or promotion is required. Five new figures were inspected at 360/720 px with the existing figkit harness (local screenshots only; no factory render or export). Evidence is in `auto/exam_extension_figures/`.

Validation and completion:

- `./qf.sh check map physics_mechanical_properties_of_solids`: **0 problems** (81 variants, 28 levels, six models, all 24 subtopics covered).
- All **15 affected levels** pass their set-1 level checks after the final solution changes; D8 was checked again after the final point-outline correction. The ten new numerical plans all solve to their keys. Per-level results: `auto/exam_extension_level_checks.json`.
- `./qf.sh figures physics_mechanical_properties_of_solids`: **0 questions wait for a drawing**.
- `./qf.sh finalize physics_mechanical_properties_of_solids`: **130 items; 0 fail after shuffling** (81 set-1 items and the 49 unchanged set-2 items).
- Final preservation audit confirms **all 49 earlier variants, all 23 earlier levels, the existing metadata of all six models, all 98 earlier draft items and all 98 earlier finalized question items remain unchanged**. Existing reference mappings are unchanged. Evidence: `auto/exam_extension_preservation.json`.
- The five new figures pass the unmodified figkit harness at both 360/720 px with **zero errors and zero warnings**. Review: `auto/exam_extension_figures/REVIEW.md`.

No requested writing or validation remains. Independent blind solving is outside this task. No git command, blind pack, factory render or export was run. The percentage-unit conversion and π-option parser limitations encountered above are the factory issues noted for this extension; no factory or solver files were modified.

## 2026-11-14 — exam-realism repairs

Rewrote all 17 flagged items in the 16 named draft files, preserving their variants, natures and difficulties. Removed worksheet framing and formula scaffolding; used raw Searle measurements, exact ratio options, simple impact/self-weight data, standard assertion–reason wording and concise conceptual choices. Updated keys, numerical plans, solutions, distractors and affected figures. D6.6 retains the assigned general modulus-bound skill in a direct negative question; F2.2 retains the NCERT beam/pillar comparison without a buckling calculation. No disputes were needed.

All 16 required file checks pass. The current expanded map also required five previously absent set-2 items in affected files: A1.3, A3.3, B5.3, D3.3 and D3.4; these were added and checked. Finalization reports **135 items; 0 fail after shuffling**. Check evidence: `auto/realism_fix_level_checks.json`; the three new/changed figures passed phone/desktop inspection with no reported problems (`auto/realism_fix_figures/`).

Factory/source issues: `refs/PROFILE.md` is absent; used the local exam references and writing rules. The existing percentage-output limitation was encountered again; the error questions now ask for maximum fractional error directly. No factory or solver changes. No git, blind pack, factory render or export was run. Nothing remains for this repair task.

2026-11-14: Corrected A1.3-s2 with a new inclined-section figure showing the given plane–axis angle and no force-component caption. Figkit check: 0 errors, 0 warnings; A1 set 2: 3/3 pass; finalize: 135 items, 0 fail. The new figure tool remains in the lab pending reviewer promotion. Factory issues: none.

## Set 2 completion on the expanded map — 2026-11-14

Resumed from the checks: added the 27 missing questions to the existing 54, completing **81 variants across all 28 levels**. Read every regenerated set-2 prompt and the benchmark. Revised set-2 wording to remove unnecessary assumptions and laboratory stories; used standard List-I/List-II labels, exact simple ratios, a measured length difference with mixed units, and a negative stress–strain interpretation question. All 45 numerical plans are solved by the unchanged factory solver.

Unattended decisions: retained the map’s existing exam extensions and their assigned forms/difficulties; varied the supplied quantities and reasoning where possible (including unequal torsion radii, signed compression strains and stress-to-heat conversion). Graph readings are supplied by the figure and identified as such in the plan, without repeating coordinates in the stem. Reused existing figure tools; no new search, tool, or promotion was needed.

All **28 set-2 levels pass**, all **81 solution-page specifications pass** with lab tools enabled, `figures` reports **0 waiting**, and `finalize` reports **162 items, 0 fail after shuffling**. Preservation audit confirms the map, all set-1 drafts/items (57 protected files total) and all 81 finalized set-1 questions are unchanged: `auto/set2_resume_preservation.json`. Inspected all 17 figures at 360/720 px; final graph corrections are in `auto/set2_figure_review/updated_graphs.png`.

Factory/library issues: the answer-leak check mistook the exponent base “10” for a disclosed answer in the graph’s axis scale; a percentage-strain axis now provides a cleaner, more instructive calibration. Existing small captions in `shear_slab`/`beam_bending`, the `vertical_circle` point-label contact, and the inherited pending promotion of `inclined_plane_axis` remain documented in the figure review. No factory or library code was changed. No writing or required validation remains; no git, blind pack, factory render or export was run.

- Reviewed blind disagreements B2.2-s2, C5.2-s2, D6.4-s2, D7.1-s2 and D7.3-s2; retained the correct keys and recorded the reasoning in auto/disputes.json. All four set 2 level checks pass; finalize: 162 items, 0 fail. No factory issues found.
