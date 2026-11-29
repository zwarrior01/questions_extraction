# Chapter work — 29 November 2026

## Blind-solve correction

- Clarified D4.2 as the simplified NCERT limb-electrode arrangement to distinguish it from technical ECG lead terminology; the left-ankle key remains correct. D4 check passed (3/3), and finalization passed (60 items, 0 fail). No blind pack, render or export was run.

Completed factory steps 1–6 for `human_physiology_15_body_fluids_and_circulation`.

- Read CODEX_FACTORY.md, FIGKIT.md and REVIEW.md; started the chapter and read the supplied profile, taxonomy, PYQ/Aakash extracts, syllabus and textbook passages.
- Created a five-model, 20-level, 60-variant map preserving the supplied taxonomy’s A–E subject divisions. All 16 syllabus subtopics are covered. Independently checked that every one of the 311 numbered reference IDs appears exactly once in reference_map and agrees with its variant’s refs list.
- Wrote 60 original four-option questions, each with a worked solution, takeaway, common mistake and a separate explanation for every distractor. Read all level prompts; refreshed the three prompts whose forms changed during review.
- Used the wordless solver to obtain all four numerical keys and solution values from declared quantities and equations. Finalization rechecked them after option shuffling, with no numerical warnings.
- Used the existing `ecg` tool for D3.1 with letters only, no wave meanings, no systole bracket and no computed readouts in the figure. No new figure tool was needed. Inspected its phone/laptop contact sheet in editorial/ecg_sheet.png.

## Decisions made unattended

The chapter has actual NCERT textbook passages in chapter.json; this is not a syllabus-only reconstruction. Rh grouping, coagulation and vessel structure have empty dedicated chunk lists in the digest, but their full passages occur under neighbouring extracted subtopics. The map cites those actual paragraph IDs and still covers the intended subtopic IDs.

The supplied references cover the chapter’s question forms, so no web supplementation was necessary. Their exam-year/source attributions have not been independently authenticated; they were used as owner-supplied style and coverage evidence rather than copied as questions. Several numbered references repeat the same pattern, but each retains its own mapping entry.

Aakash includes extensions and some questionable formulations: embryonic shunts, detailed ECG pathology, drugs, oxygen affinity, RBC enzyme deficiency, blood-volume replacement, allometry and other cross-chapter material. Their reference-map notes flag extensions and connect them to the closest chapter principle. New questions stay within this chapter’s NCERT content and standard school-level consequences; clinical management and unsupported quantitative claims were not reproduced.

The first set uses 12 questions per owner model to give vessels, regulation and disorders enough distinct coverage. This shifts five percentage points from the taxonomy’s approximate D weight to E. The mix otherwise closely follows PROFILE.md: four numericals (6.7%), five assertion–reason questions (8.3%), two statement sets (3.3%), one matching item (1.7%), and one negative question (1.7%). Median stem length is 15 words. The factory requires four-option MCQs, so the profile’s small integer-answer component is represented by MCQ numericals. Difficulty is 7 at level 1, 32 at level 2 and 21 at level 3; the references do not justify inventing Advanced-style level 4–5 biology questions.

ABO donor questions explicitly concern red cells and ignore Rh where needed. Rh pregnancy questions state prior sensitisation or an unsensitised mother instead of claiming that every first pregnancy is necessarily safe. The blood-pressure question is explicitly an NCERT interpretation, not a contemporary clinical diagnostic recommendation. Fixed assertion–reason answers occupy multiple positions in the standard option order.

## Verification

- `./qf.sh check map human_physiology_15_body_fluids_and_circulation`: 0 problems.
- `./qf.sh check level human_physiology_15_body_fluids_and_circulation all`: all 20 levels pass, 60/60 items.
- `./qf.sh figures human_physiology_15_body_fluids_and_circulation`: 0 questions wait for a drawing.
- `./qf.sh finalize human_physiology_15_body_fluids_and_circulation`: 60 items; 0 fail after shuffling. Final key counts: position 1 = 16, position 2 = 15, position 3 = 12, position 4 = 17.
- Independently verified that the finalized bank contains exactly the map’s 60 variants and every bank check is clean.

## Factory / figure-library issues and uncertainties

The optional figkit browser preview initially reported that Caveat had not loaded. Explicitly loading the bundled Caveat and Kalam fonts before measurement resolved that error; both font checks then returned true. The preview helper in editorial/preview_ecg.py records the reproducible check without editing the harness or library.

The existing ECG tool’s five letter labels measure 9.3 px at the harness’s phone width, generating small-text warnings; the laptop check has no warnings. The final sheet was visually inspected with the correct fonts: P/Q/R/S/T are distinct, uncrowded and unclipped, and no answer is disclosed. This is an existing library sizing limitation, retained and documented rather than changing shared tool code outside this chapter’s remit. The final preview report is editorial/ecg_preview_checks.json. No figure-validation or finalization check failed.

The reference extensions noted above and the existing ECG phone-label size are the remaining review considerations. No known ambiguity or incorrect key remains in the authored questions; independent blind solving is still a later pipeline step.

No git command, blind pack, chapter render or export was run. The launching program owns those subsequent steps. Authoring helpers build_map.py and write_drafts.py are confined to this chapter and do not modify the factory or solver.
