# Plant Kingdom — authoring notes

## Scope and decisions

- Completed factory steps 1–6: started the chapter, read all six supplied reference sources plus PROFILE.md, built a six-model / 19-level / 57-variant map, and wrote one original MCQ per variant. All eight syllabus subtopics are covered. Each of the 375 supplied question IDs is assigned exactly once; repeated reference entries retain their own IDs.
- The chapter has no textbook passages (`chunks: []`, `no_chunks: true`). Questions therefore use the syllabus, supplied owner references, and standard Class 11 NCERT biology content. Empty chunk IDs are intentional; none were invented.
- The owner's five model-guide themes are preserved in A–E, with comparative life cycles moved into F alongside the classification questions present in Aakash. No owner variation codes were supplied.
- The owner sources already cover the chapter's examined kinds. No additional web question search was needed. Reference years and exam attributions are taken as supplied, not independently authenticated. Several sheets contain conspicuous repeating cycles of questions; these are coverage evidence, not separate evidence of exam frequency.
- Prefer short NCERT-style stems and plausible within-chapter confusions. No extra Advanced-style biology was invented to force a difficulty-5 item. The harder variants combine statements about generations, tissue origin, and seed-habit limitations.
- Numerical chromosome accounting uses a wordless plan with the maths subject for dimensionless bookkeeping (`N = 2*n`); its key was calculated programmatically and is checked by the factory solver.
- Do not universalise the supplied guide's claim of nonmotile sperm in gymnosperms: Cycas and Ginkgo retain motile sperm. Do not universalise complete seed formation in heterosporous pteridophytes, or claim that their fertilisation is independent of external water. Nutritive gymnosperm female gametophyte and angiosperm endosperm have different origins and ploidies.
- Several supplied claims are overspecific or questionable (e.g. obligatory Pinus germination failure without mycorrhiza, DNA sequence categorised as cytotaxonomy, all red-algal cells needing an evolutionary explanation for lack of flagella). They remain mapped by underlying skill; their wording and conclusions were not adopted.

## Figures and final validation

- `./qf.sh check map diversity_in_the_living_world_3_plant_kingdom`: **0 problems**, 375 reference IDs mapped exactly once, all eight subtopics covered.
- `./qf.sh check level diversity_in_the_living_world_3_plant_kingdom all`: **57/57 pass**, all 19 levels present with three items each. Every item has a structured worked solution and three distractor explanations.
- `./qf.sh figures diversity_in_the_living_world_3_plant_kingdom`: **0 questions wait for a drawing**.
- `./qf.sh finalize diversity_in_the_living_world_3_plant_kingdom`: **57 items; 0 fail after shuffling**. Final key positions: 13, 13, 14, 17 across positions 1–4.
- Final form mix: 45 concepts, four assertion–reason, three statements, three figures, one numerical and one matching question. Two questions are asked in the negative. Plain-stem median is 12 words against the reference median of 13. The single matching item preserves the rare matching form present in the supplied Aakash references.
- B2.2 and C1.2 use the new shared `plant_body` tool. F2.1 uses `alternating_generations`, with X labelling the missing division on an arrow. Both tools passed figkit with **0 errors and 0 warnings**. Final phone/laptop sheets were inspected after the last change, and every REVIEW.md answer is recorded in `experiments/figkit/reviews/plant_body.md` and `alternating_generations.md`.
- The original images are absent from the owner's text extraction. Reference figure forms were inferred from the available stems and options; the new diagrams are original schematic drawings, not reconstructions of copyrighted images.
- New tools remain in `frontend/notes/figures-lab.js` for reviewer promotion, with briefs and reviews supplied. The author did not run promote; the downstream loader's normal lab-tool hold remains until reviewer promotion.

## Factory / library issues observed

- No blocking factory issue remains. The shell supplies `python3`, not `python`; factory commands themselves choose a suitable interpreter.
- Generated level prompts retain generic physics examples and wording even for this biology chapter. Applied the actual Biology syllabus/profile, with no invented physics content; the dimensionless chromosome-count plan uses the solver's maths mode.
- The existing `cycle` tool reported text overlaps at the attempted F2.1 parameters plus existing short-title/dynamic-parts issues. It was not edited or used in the final question; the new process diagram fixes this chapter's actual drawing need.
- Visual review caught an unset neutral CSS token rendering the new cycle nodes black despite an automated pass. Added the allowed neutral fallback, reran figkit, and inspected the final readable sheet. This illustrates a contrast issue the automated checks do not currently catch.
- As a reference-tool inspection, `figkit check anatomy` reported unrelated existing failures: NaN/undefined in ribosome/chromosome_types edge cases, missing Caveat detection, phone labels below 10 px, and its dynamic-parts warning. No existing library tool or checker was changed. `kit_demo` passed with 0 errors and 0 warnings.

## Handoff

No git, blind pack, chapter render, or export commands have been run. The launching program owns these later steps. No authoring work remains within steps 1–6. Blind solving, rendering/export and reviewer promotion are the subsequent handoff steps.

## Realism fixes — 2026-11-14

- Rewrote A1.3, C2.1, D4.3 and F1.3 using the supplied exam profile and reference questions, preserving their variants, skills, nature and difficulty. Replaced weak distractors with gamete-trait comparisons, prothallus generation/independence alternatives, vessel/ovule combinations and an ancestry-versus-resemblance grouping. Updated keys, explanations, distractor reasons and worked solutions consistently.
- Required level checks passed: A1, C2, D4 and F1 each **3 of 3 pass**. Finalize: **57 items; 0 fail after shuffling**.
- No disputes, unresolved issues or further authoring work for these fixes. No git, blind pack, render or export commands were run.

## Set 2 — 2026-11-14

- Added one question for each of the 57 variants across all 19 levels. Kept the existing map and set 1 drafts unchanged. Used direct exam-style wording and specific biological terms in response to the benchmark; selected different facts or asked-for structures within the mapped forms where possible.
- Reused the existing `plant_body` and `alternating_generations` tools, changing the missing cycle event to fertilisation. Used the solver's dimensionless maths plan for the moss chromosome count. The initially rejected moss question was revised to use an antherozoid and sporophyte foot.
- All set 2 level checks passed; figures reported **0 questions waiting** and finalize reported **114 items, 0 fail after shuffling**. No new factory issue was observed. Blind pack, render, export and git were not run; blind review and the existing lab-tool promotion remain for the later handoff.

## Set 2 realism fixes — 2026-11-14

- Rewrote D3.2-s2, D3.3-s2 and E1.3-s2 using PROFILE.md and the supplied exam references, preserving their variants, concept skills and difficulties. Replaced the weak alternatives with pollen transport versus gamete delivery, competing origins of archegonium-bearing tissue, and closely related embryonic structures. Updated keys, explanations, distractor reasons and worked solutions.
- Required checks passed: D3 and E1 with `--set 2` each **3 of 3 pass**. Finalize: **114 items; 0 fail after shuffling**.
- No disputes, unresolved issues or factory issues for these fixes. No git, blind pack, render or export commands were run.
