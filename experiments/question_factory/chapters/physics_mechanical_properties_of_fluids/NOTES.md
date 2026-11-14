# Mechanical Properties of Fluids — writer handoff

Completed CODEX_TASK_CHAPTER.md steps 1–7 on 2026-11-13, from `claude/question-factory` at `0927e275ba7f7b6ab6fcd35b99ba5e044ea88057`.

Branch: `codex/qf-physics_mechanical_properties_of_fluids-2026-11-13`.

## Completed

- Six models, 18 levels and 49 original question variants; all 17 chapter subtopics covered, none excused. The map check reports zero problems and 36 mapped reference questions/subparts.
- One item for every variant, with matching nature, difficulty and chunk provenance. Each item has four choices, three distractor explanations and a structured three-step solution. Each passing level was committed separately.
- All 49 level checks pass. The 33 numerical plans compute the keys through the wordless solver; their options, units and given-value quotes were checked. Numerical solutions include computed intermediate results where applicable. Options use Unicode exponents.
- Two figures: the existing `graph` for B3.3 and the new `spin_in_flow` for C3.2. The pressure graph was rendered and inspected at 360/720 px with no browser findings. The new tool passes figkit with zero errors and warnings; all four direction combinations were visually reviewed at both widths. See `experiments/figkit/reviews/spin_in_flow.md` for the complete REVIEW.md answers.
- `figures`: zero outstanding drawing requests. `finalize`: 49 items, zero failures after shuffling. `blind pack`: 49 questions written to `blind/BLIND.md` and `blind/pack.json`.
- Factory, solver, kit and book packs were not changed. The new figure remains in `frontend/notes/figures-lab.js` for reviewer promotion; questions using it are held back by the loader until promotion.

## References and scope

Private, ignored `refs/` holds provenance and selected NCERT exercise text plus relevant official JEE Advanced 2023 Paper 2 and 2024 Paper 2 items. See REFERENCE_NOTES.md for URLs and access details. Direct NCERT PDF requests returned HTTP 503, so the repository's NCERT chapter text supplied the exercises; SathEE returned HTTP 403. The accessible official papers provided the other two sources. Reference wording and numbers were not copied into the new questions; references identify examined skills.

The supplied Poiseuille law and Reynolds-number criterion are stated in their stems. Capillary/gas combinations state isothermal behaviour, negligible meniscus volume and the relevant reservoir assumptions. D2.3 keeps the sphere fully submerged throughout the rise, avoiding the partially emerging sphere ambiguity in the reference.

## Factory issues encountered

1. The level prompt requires assertion–reason options beginning “Both A and R …”, but `tools/generate.py`'s BANNED regex rejects that same wording as a prohibited combined option. The three assertion–reason items retain the standard logical choices and order with equivalent wording beginning “A and R are true; …”. No checker was modified.
2. A wordless plan with `theta = acos((Tsa-Tsl)/Tla)` and requested output unit `°` returned the radian number `1.0471975511965979` labelled as degrees, rather than converting to degrees. E3.2 explicitly asks for radians and uses `rad`, giving a correctly checked angle. No manual conversion was inserted into a plan and no solver code was changed. The given 60° angle in F3.1 is correctly converted on input.

## Review fixes — 2026-11-13

Pulled `codex/qf-physics_mechanical_properties_of_fluids-2026-11-13`, then merged
`origin/claude/question-factory` (`dad4e3b`) cleanly in merge commit `f127a50` before editing questions.
The merge supplies the new numerical-option style check; no factory or solver code was edited during this fix round.

- Fixed all 14 reviewer-marked variants: A1.3, A3.3, C1.2, C3.1, D2.1, D2.2, D2.3, D3.2, E3.2, F2.1, F2.2, F3.1, F3.2, F3.3.
- Fixed 11 additional variants flagged by the new option check: A3.1, A3.2, B1.1, B1.3, B2.2, B3.3, C1.1, C2.1, E2.2, F1.1, F1.3.
- Rounded numerical choices to at most three significant figures, used Unicode scientific notation for very small/large values, and updated matching plan values and worked conclusions. Wrong options remain distinct and more than 2% from the computed key. The equations and given quantities are unchanged.
- C3.1 now explicitly assumes the upper and lower flows share a common Bernoulli constant (equal upstream total pressure); its explanation states why this permits the pressure comparison.
- `./qf.sh check level physics_mechanical_properties_of_fluids all`: all 49 questions pass across all 18 levels, including every changed level (A1, A3, B1, B2, B3, C1, C2, C3, D2, D3, E2, E3, F1, F2, F3). The checked fixes were committed as `22b4834`.
- `finalize`: 49 items, zero failures after shuffling. `blind pack`: exactly the 25 changed questions. All 24 unchanged bank records, option orders and agreeing blind solves are preserved exactly.
- `export/questions.verified.csv` is byte-for-byte unchanged. No render, export or blind answer changes were made. No new factory issues or unresolved question-writing concerns arose.

## Next session

Start a **new session** with `experiments/question_factory/CODEX_TASK_BLIND.md` for this chapter.
Independently solve the **25 changed questions** in `blind/pack.json`, then run the blind check.
The old `blind/answers.json` is retained as prior-session history and does not answer the revised pack.
After agreement, render/export; the export preserves the reviewer's earlier “ok” on unchanged rows,
so only changed questions need another owner review. The revised blind solve and review remain outstanding.

## Set 2 — 2026-11-13

- Added 49 original questions across all 18 levels, one per existing variant, retaining each form, difficulty, role and chunk provenance. All 33 numerical keys were computed with the wordless solver; every item has a worked solution and three distractor explanations.
- Decisions: vary the tested mistakes as well as context and values. New cases include below-atmospheric gas pressure opposing efflux, incompatible gauge-pressure references, cooling rather than heating, reversed incident flow in the Magnus diagram, and an obtuse equilibrium contact angle. Contact-angle answers remain in radians; the new numerical angle is not a special multiple of π. Gas/capillary combinations explicitly state isothermal behaviour and the relevant volume and level assumptions.
- Reused `graph` for B3.3-s2 and `spin_in_flow` for C3.2-s2; no new figure tool was needed. The existing lab-tool promotion caveat for `spin_in_flow` still applies.
- Validation: all 49 set-2 items pass the 18 level checks, including comparison with earlier questions. `figures` reports **0 questions wait for a drawing**. `finalize` reports **98 items; 0 fail after shuffling**.
- Verified the map, earlier drafts/items/prompts, exports and blind materials are byte-for-byte unchanged. All 49 earlier bank records, including option orders and stored blind results, are unchanged.
- No git, blind pack, render or export was run. Set 2's independent blind solve and subsequent review remain for the later workflow. No unresolved writing concerns or new factory issues.

## Set 2 review fix — 2026-11-13

- Corrected C2.1-s2's 4.8 m distractor explanation: it uses the 2.4 m driving depth as both efflux head and fall height. Swapping the actual two distances leaves the range unchanged.
- Validation: `./qf.sh check level physics_mechanical_properties_of_fluids C2 --set 2` passes 3 of 3; `./qf.sh finalize physics_mechanical_properties_of_fluids` reports 98 items, 0 fail after shuffling.
- No unresolved issues for this correction. No git, blind pack, render or export was run.

## Exam-map extension — 2026-11-14

Added 63 exam variants and 63 original set-1 questions. The map now has 6 unchanged models, 26 levels and 112 variants. New levels A4–A11 collect skills that had no suitable existing level; existing levels receive only the next free variant codes. Every addition has `extension: "exam"`; descriptions explicitly say "beyond the textbook passages" when the supplied passages do not teach the extension.

Decisions were made unattended as requested. The chapter-local references were absent initially; the owner’s source mirror was found at `/home/san/projects/qf_refs/physics/physics_mechanical_properties_of_fluids/`. Its CSV extracts and PROFILE.md were brought into the ignored refs directory and read. Original source wording and numerical data were not copied. New ordinary stems are at most 49 words, consistent with the profile.

### New variants and grouping decisions

Near-duplicate labels in the supplied list share a variant when they use the same equation and reasoning. Forward and inverse uses of Archimedes’ principle, iceberg/ice/block exposed fractions, repeated acceleration questions, and repeated connected-vessel energy questions are grouped accordingly. Distinct measurement methods, physical mechanisms and boundary conditions retain separate variants.

| Level | Added variants and examined skills |
|---|---|
| A1 | `A1.4` Scalars and vectors; `A1.5` Dimensions of fluid quantities; `A1.6` Pressure-time and viscosity dimensions |
| A2 | `A2.4` Hydrostatic paradox; `A2.5` Mercury column bottom force |
| A3 | `A3.5` Isothermal rising bubble |
| A4 | `A4.1` Equal-mass liquid mixture; `A4.2` Mixture composition |
| A5 | `A5.1` Apparent weight and partial immersion; `A5.2` Solid relative density from weight loss; `A5.3` Liquid density from weight losses; `A5.4` Equal apparent weights; `A5.5` Internal cavity volume; `A5.6` Wax density with a sinker; `A5.7` Wire extension and buoyancy; `A5.8` Beaker scale reaction; `A5.9` Net force and sinking |
| A6 | `A6.1` Exposed fraction and body density; `A6.2` Density from two immersion fractions; `A6.3` Additional load for complete immersion; `A6.4` Block edge from added immersion; `A6.5` Hydrometer immersion depths; `A6.6` Flotation in an accelerating lift; `A6.7` Direction of buoyancy; `A6.8` Floating apparent weight; `A6.9` Heating water beneath floating wood; `A6.10` Orientation and displaced volume; `A6.11` Balloon mass release |
| A7 | `A7.1` Block straddling two liquids; `A7.2` Sphere equally divided by an interface; `A7.3` Interface cylinder mass |
| A8 | `A8.1` Melting ice in different liquids; `A8.2` Ice containing an air cavity; `A8.3` Ice with a dense inclusion; `A8.4` Stones unloaded from a boat; `A8.5` Coin falls off a floating block |
| A9 | `A9.1` Horizontally accelerated free surface; `A9.2` Rotating liquid surface; `A9.3` Rotating U-tube level difference; `A9.4` Self-gravitating fluid sphere |
| A10 | `A10.1` Energy released in level equalization |
| A11 | `A11.1` Floating-cylinder oscillations |
| B1 | `B1.4` Hydraulic lift principle |
| B2 | `B2.4` Ideal-fluid characteristics |
| B3 | `B3.4` Venturi-meter principle; `B3.5` Atomizer and energy conservation; `B3.6` Siphon cavitation limit; `B3.7` Hydroelectric output power |
| C1 | `C1.3` Cylindrical tank emptying time; `C1.4` Energy available during efflux |
| C2 | `C2.4` Jet impact on a mesh |
| D1 | `D1.4` Balloon deflation dimensions |
| D2 | `D2.4` Depth from terminal sinking time |
| D3 | `D3.4` Reynolds criterion and laminar conditions |
| E1 | `E1.3` Impurities and surface tension; `E1.4` Insects and surface support; `E1.5` Phase viscosity and impurity statements; `E1.6` Oleic-acid monolayer thickness |
| E2 | `E2.3` Dense object supported by surface tension; `E2.4` Partly immersed drop supported by tension |
| F1 | `F1.4` Soap bubbles coalescing in vacuum |
| F3 | `F3.4` Wicks and ploughed soil; `F3.5` Meniscus differential equation |

### Reference decisions and exclusions

`extension_coverage.json` records every decision against the original audit, with source question IDs and the resulting variant. It covers 102 formerly unplaced reference questions. Their mappings were appended to `reference_map` (138 mappings total) and to the new variants’ `refs`. The historical auto/coverage_refs.json was retained as the original audit.

The audit contains 114 unplaced rows: the supplied 111 kinds plus three additional already-corrupted rows. Twelve audit rows are excluded (nine from the supplied list):

- Five bulk-modulus/volume-strain questions: ANC_CH09_005 and JM_CH09_003, 005, 011, 018. Their principal skill belongs to Mechanical Properties of Solids.
- JM_CH09_019: latent-heat calorimetry belongs to Thermal Properties of Matter.
- JM_CH09_077 and 089: the required statements are missing.
- AAK_PHY_P03_CH10_SECA_Q005: the confined-gas comparison has no confinement geometry, volume or temperature; the printed pressure comparison cannot be inferred from the available text. No physical setup was invented to repair it.
- JM_CH09_004, 064 and 070: unreadable answer-key fragments/corrupted text already outside the supplied list.

The balloon question keeps constant volume explicit so buoyancy is unchanged. Vertical-acceleration flotation uses the same effective gravity in both weight and pressure. Siphon height includes both kinetic head and vapour pressure. Isothermal bubble coalescence conserves gas amount through pV, rather than bubble volume. The deflation-dimensional question supplies an independent inverse-area dependence because dimensional analysis alone cannot fix four exponents from three dimensions. Meniscus curvature is explicitly restricted to small slopes. These are standard exam extensions, marked where they exceed the textbook passages.

### Validation and preservation

Final validation: `./qf.sh check map physics_mechanical_properties_of_fluids` reports **0 problems**, with all 17 subtopics covered and 138 reference mappings. All **23 affected set-1 level checks pass**, including the final editorial revisions. `./qf.sh figures physics_mechanical_properties_of_fluids` reports **0 questions wait for a drawing**. `./qf.sh finalize physics_mechanical_properties_of_fluids` reports **161 items; 0 fail after shuffling**. There are 35 new numerical questions, 17 conceptual questions, 7 assertion–reason questions, 3 statement questions and 1 matching question. Numerical keys were computed with the repository wordless solver, including exact-radical/π choices represented numerically in plans. Each question has a worked solution and three distractor explanations. The existing assertion–reason wording convention (“A and R are true; …”) is retained because the previously documented factory ban rejects “Both … and …” in options.

All original model, level and variant records and every earlier draft item were compared with an initial snapshot and are unchanged. All **98 earlier bank records**, including option orders, checks and any stored blind results, are identical to the initial snapshot. Existing set-2 drafts, exports and blind materials are unchanged. No new question requires an unavailable drawing: all are complete in words and use no diagram-dependent data. No git, blind pack, render or export was run. Independent blind solving and subsequent review remain for the program’s later workflow.

No unresolved writing concerns or new factory issues remain for this extension. Only the requested new variants receive set-1 questions; the earlier set-2 drafts are preserved rather than expanded.

### Blind-solve follow-up

A8.2 is unchanged: the air cavity has negligible mass, so the displaced water equals the meltwater volume; the disagreement is recorded in `auto/disputes.json`. A11.1 now states the idealizations used for its floating-cylinder period. Level checks A8 and A11 pass, and finalization reports 161 items and 0 failures. No factory issues were found; subsequent blind review remains.

## Exam-realism fixes — 2026-11-14

Rewrote all 25 requested questions in 22 draft files, preserving variant codes, forms, difficulties and chunk provenance. Replaced engineering settings and weak distractors with standard exam contexts, circular-area cancellations, quantitative jet reactions, pipe critical-speed comparisons and capillary-flow combinations. Contact angles now use exact degree options; bubble and compressed-gas questions retain significant surface-tension contributions. Updated numerical plans, keys, worked solutions and distractor explanations. All 25 revised items pass their content and numerical checks. Finalization reports **161 items; 0 fail after shuffling**. All 136 unrequested bank entries are identical to their prior records, including option order, checks and blind results. Earlier disputes are retained.

**Factory issue:** ran every requested level command: 13 pass completely; nine set-2 commands report only 15 pre-existing missing extension variants: A1.4–A1.6, A3.5, B2.4, B3.4–B3.7, C2.4, D1.4, D3.4, F1.4 and F3.4–F3.5 (all set 2). The exam-map extension above intentionally added these variants only to set 1, but the current checker requires every map variant in any checked set. No missing rows were suppressed, checker changed, or unrelated questions added. Resolving that set-coverage policy remains outstanding; no revised question has an unresolved check failure. No git, blind pack, render or export was run.

## Blind-solve follow-up — A3.4

A3.4 is unchanged: its existing key is option 2, the answer reported by the blind solver. The ground-density approximation overestimates the pressure loss. Recorded the agreement in `auto/disputes.json`. Level A3 passes 5 of 5.

## Set 2 completion — 2026-11-14

- Resumed from the checks: filled the 63 variants added by the exam-map extension. Set 2 now has **112 questions across all 26 levels**, one per current variant, with its prescribed form, difficulty, role and provenance.
- Unattended decisions: complete the expanded map rather than retain partial set coverage; improve the existing set-2 wording where the benchmark identified tells. Ordinary stems now have a 31-word median and a 48-word maximum. Removed assumption lists, engineering contexts and remaining “Find…” stems. Replaced stool pressure with pressure on oil through equal circular pistons; used pressure work for the gauge-pressure reason. The pressure graph uses scaled axes rather than stem coordinates. The finite-gas capillary question now has a clean **10 cm** physical root.
- Reused `vector_diagram` for eleven added schematics and retained `graph` and `spin_in_flow`; no new tool was needed. The eleven schematics and revised graph were inspected at 360/720 px, with no remaining browser findings. The existing `spin_in_flow` promotion caveat remains.
- Validation: all **26 set-2 level checks pass**, including earlier-set similarity checks and **68 numerical plans**. `figures`: **0 questions wait for a drawing**. `finalize`: **224 items; 0 fail after shuffling**.
- The map, all set-1 drafts/items/prompts, exports and blind materials remain byte-for-byte unchanged. All **112 set-1 bank records**, including option orders and stored blind results, are unchanged. No git, blind pack, factory render or export command was run. Independent blind solving and review remain for the later workflow; no unresolved factory issues.

- Blind-disagreement review: clarified pure-ice melting assumptions in A8.1-s2 and ideal efflux in C1.3-s2. Recorded C3.2-s2 as a dispute because the reported option 4 already matches its key and the Magnus-effect direction. A8, C1 and C3 set 2 checks passed; finalization passed with 224 items and 0 failures. No factory issues identified.

- Clarified A1.6-s2 as impulse per unit area and F3.2-s2 as the total equilibrium height above the reservoir, with water density stated and its solver plan updated. Both level checks passed; finalize passed (224 items, 0 fail). No outstanding issues from these fixes.
