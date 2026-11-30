# Animal Kingdom — factory notes

## Exam-style corrections (2026-11-30)

- Rewrote B4.2 as an incorrectly matched flatworm–character question, distinguishing attachment from surface nutrition and retaining Planaria regeneration. Recast B1.2 with explicit, separate references to collar cells and sponge skeletal elements. Recast C1.1 using “respectively” and annelid distractors that distinguish parapodia, nephridia and ganglia.
- Updated explanations, distractor reasons and worked solutions; preserved variant IDs, skills and difficulties. B4, B1 and C1 checks all pass; finalization reports 60 items and 0 failures after shuffling.
- No outstanding issues from these fixes. No git commands, blind pack, render or export were run.

## Reviewer correction (2026-11-30)

- Reworded B1.2 to ask which sponge cell is paired with its skeletal support. B1 passed; finalized the chapter with 0 failures.

## Blind-solve correction (2026-11-30)

- Clarified B2.2 to ask directly which Obelia phase produces medusae and by what mode. The blind response described the medusa's sexual role, exposing ambiguity in “medusa-forming phase”; the keyed answer remains polyp; asexual.
- Rechecked B2 and finalized the chapter after the edit. No other work remains from this correction.

Completed through step 6 on 2026-11-30. No git commands, blind pack, chapter render or export were run.

## Starting point and work completed

- Read `CODEX_FACTORY.md`, `FIGKIT.md` and the figure review checklist completely. Initial status already had a map and all 23 levels passing, with one drawing outstanding and no finalized bank. Continued from that stage rather than replacing the existing chapter.
- Ran `start` to refresh the owner's seven reference sources and `PROFILE.md`. Retained the five owner-model families: classification basis, lower non-chordates, higher non-chordates, early chordates and jawed vertebrates. The separate owner-grouping input is empty; the model guide in `refs/` supplies the owner's conceptual grouping.
- Reviewed the map, reference questions, owner model guide, profile and the 60 drafted questions. Verified programmatically that all 494 bracketed reference-question IDs occur exactly once in `reference_map`, and that each variant's `refs` agrees with that map. All 17 syllabus subtopics are covered; none is excused.
- Textbook passages are available: `chapter.json` contains 33 NCERT chunks. Used these as the assessed factual scope. No fallback to a passage-free syllabus was necessary. The supplied references cover the required question families, so no extra web sources were sought.
- Fixed E2.1: moist, scaleless skin and a limbless body also describe an earthworm, so the stem now includes lungs. Updated the worked principle and distractor reasons accordingly.
- Clarified C2.3 to describe organs found among members of a phylum, rather than implying that statocysts and Malpighian tubules necessarily coexist in one animal.
- Replaced A3.2's missing-figure request with `body_cavity_section`, and shortened its stem so that students must interpret the drawing rather than read the cavity's defining arrangement entirely from the stem. Its caption names neither the cavity type nor the answer.
- Kept `build_drafts.py` in sync and regenerated the drafts. Every item has a worked solution and a reason for every distractor.

## Style and scope decisions

- Set 1 has 60 questions: 51 concept, 1 figure, 4 assertion–reason, 3 statements and 1 matching. Median stem length is 11 words versus the owner's 12-word median. There are no numerical-option questions, matching the owner's profile. Four negative stems give a slightly smaller share than the owner's approximately 10%; form percentages are approximate in a 60-item set.
- Difficulty counts are 15 at difficulty 1, 27 at 2, 16 at 3 and 2 at 4. Retained the reference-led recall/application mix and integrated comparison challenges; did not add artificial numerical or difficulty-5 biology questions.
- Detailed coaching extensions (specialist larval names, hosts, embryology, taxonomic orders and anatomy beyond the chapter) retain family-level reference placements. They are not claims that every extension is independently taught or tested by this first NCERT-focused set.
- Some extracted references omit diagrams or tables, contain repeated/synthetic-looking benchmark entries, or have questionable alternatives. Their exam/year labels have not been authenticated against original papers. Use them for question-family and style coverage, not as authoritative keys. Examples: `pyq_aipmt_pyq:1` has multiple plausibly poikilothermic pairs; `aakash_nonchordates:49` includes an excretion alternative inconsistent with the chapter's water-vascular function list. The owner model guide also includes Porifera under diploblasty; the authored questions follow NCERT's cellular-grade sponge treatment instead. Missing labels were not reconstructed or guessed.

## Figure work

- Inspected `anatomy`, `layered_section` and the tool list; none faithfully represents mesoderm on both boundaries of a body space. Created one reusable tool with `both`, `outer` and `filled` arrangements and a bounded schematic gut-radius parameter.
- New artifacts: `frontend/notes/figures-lab.js` tool block, `experiments/figkit/briefs/body_cavity_section.json`, and `experiments/figkit/reviews/body_cavity_section.md`.
- Ran and viewed comparison sheets for `kit_demo`, `hanging_wires` and `layered_section`. Ran the new tool's complete brief/check/view/review loop. Inspected all seven final examples at 360 and 720 px, including minimum/maximum radius and all arrangements. Final figkit result: **0 errors, 1 explained warning**.
- The warning says the gut-radius parameter lacks a physical unit; its documented unit is SVG drawing coordinates, so a physical length unit would be misleading. This qualitative diagram prints no numerical values and needs no `values` switch. Review answers and the warning explanation are in the tool review.
- The tool remains in the lab for independent reviewer promotion. Did not run `promote`. The later loader may hold back A3.2 until that review occurs, as specified by the handbook.

## Final verification

- `./qf.sh check map biology_4_animal_kingdom`: **0 problems** (5 models, 23 levels, 60 variants, 17/17 subtopics, 494 references mapped).
- `./qf.sh check level biology_4_animal_kingdom all`: **all 60 questions in all 23 levels pass**.
- `./qf.sh figures biology_4_animal_kingdom`: **0 questions wait for a drawing**.
- `./qf.sh finalize biology_4_animal_kingdom`: **60 items; 0 fail after shuffling**. Key positions: 19 at position 2, 17 at 3, 13 at 1, 11 at 4.
- Final status has `bank: true`, `bank_n: 60`, `levels_pass: 23`, and `figs_waiting: 0`.

## Factory issues and handoff

- No blocking question-factory issues; no checks were bypassed and no factory/solver/book code was changed.
- Figkit's physical-unit heuristic does not recognise SVG units. The inspected pre-existing `layered_section` reports 15 errors and 3 warnings (mainly clipping/tiny labels); it is not attached to this chapter and was not modified. `hanging_wires` has two pre-existing metadata warnings. These comparison-tool findings do not affect the new tool's check result.
- Biological correctness has been reviewed during authoring; an independent blind solve has not occurred. The launcher handles the blind pack, render and export. Independent review/promotion of the new figure remains the reviewer's task.

## Set 2 (2026-11-30)

- Added one new question for each of the 60 variants across all 23 levels. Kept each mapped form, nature and difficulty; used NCERT terminology, standard exam stems and plausible same-category distractors in response to the benchmark. Reused `body_cavity_section` for A3.2.
- All 23 set 2 level checks pass. `./qf.sh figures biology_4_animal_kingdom` reports 0 questions waiting; finalization reports 120 items and 0 failures after shuffling.
- No map or earlier-set draft was changed. No blind pack, render, export or git command was run. No outstanding factory issues noted.

## Reviewer fixes (2026-11-30)

- Fixed A5.1-s2's second same-phylum pair by changing it to Aurelia and Asterias and updating the rationale. Corrected the combination references in D1.1-s2 and E3.2-s2. Replaced E5.1-s2's four-chambered heart distractor with pulmonary respiration, a trait shared by all three animals.
- Set 2 checks for A5, D1, E3 and E5 pass. Finalization reports 120 items and 0 failures after shuffling. No outstanding issues; no git commands, blind pack, render or export were run.

## E5.1-s2 blind-solve correction (2026-11-30)

- Confirmed that four-chambered heart was a second correct answer alongside homeothermy. Replaced that distractor with internal fertilisation, which all three animals share; retained homeothermy as the unique answer. Updated the explanation, specific distractor reasons and worked solution.
- E5 set 2 check: 2 of 2 pass. Finalization: 120 items, 0 failures after shuffling. No outstanding issues from this correction; no git, blind pack, render or export commands were run.

## Set 2 exam-realism fixes (2026-11-30)

- Rewrote B1.2-s2 using NCERT sponge structure/function associations, C3.3-s2 using molluscan common names and anatomical distinctions, and E3.1-s2 using competing avian skeletal and respiratory associations. Updated keys, explanations, specific distractor reasons and worked solutions; retained variants, skills and difficulties. Other variants were preserved.
- B1, C3 and E3 set 2 checks each report 3 of 3 pass. Finalization reports 120 items and 0 failures after shuffling. No outstanding issues from these fixes; no git, blind pack, render or export commands were run.
