# Biological Classification — factory notes

Completed CODEX_FACTORY.md steps 1–6 for `diversity_in_the_living_world_2_biological_classification`.

## Work and decisions

- Read CODEX_FACTORY.md and FIGKIT.md completely, checked initial status, and started the chapter. The start command supplied 36 textbook chunks, the syllabus, six reference sources, and PROFILE.md. Textbook passages were available and were used throughout.
- Used the owner's model guide as the five main groups: A Monera, B Protista, C Fungi, D infectious agents and lichens, E classification systems. Included the chapter's Plantae and Animalia overview within E. The separate owner-grouping input was null; the model guide supplied the useful grouping.
- Built 24 levels and 60 variants covering all 21 syllabus subtopics, with no uncovered subtopics. Independently audited all 410 numbered reference rows: every source ID occurs exactly once in reference_map and is also attached to its assigned variant. Repeated reference rows retain separate IDs.
- Used the supplied PYQ sheets, curated anchors, model guide and Aakash extraction for coverage and style. No missing question family required web supplementation, so no web search was performed. New stems and combinations were authored rather than importing source questions.
- Wrote set 1, one four-option question per variant, with a worked solution and a reason for every distractor. The mix is 47 concept, six statements, three assertion–reason, two figure, one match and one numerical question. Four questions use negative phrasing. Median stem length is 13 words against the profile's 14. All questions have four options, including reference families that originally used answer-only forms, as required by the factory.
- Difficulty distribution: four at 1, 33 at 2, 19 at 3, four at 4. The difficult items combine several NCERT distinctions; there is no artificial difficulty-5 material in this NEET-focused chapter.
- Reused existing figure tools: `panels` with unlabelled `anatomy` fungal bases for C3.3, and `anatomy` with P/Q/R/S renaming for the bacteriophage in D2.3. Read both tools' parameter contracts. Genus names and anatomical answer labels are omitted from the visible drawing labels. No new figure tool or library edit was needed.
- A4.2 uses new doubling data, an explicit assumption connecting occupied volume to population, and a machine-solved wordless plan. The solver verifies 12 min and exactly one matching option. Its plan uses the supported `maths` subject and `as_given` units for the exponential calculation; the chapter remains Biology.
- Reviewed wording after the first successful checks: made solution asks and plans specific and grammatical, resolved a potentially ambiguous unicellular aquatic-organism stem by including chloroplasts, clarified the numerical assumption, and improved distractors. Rechecked every level after those changes.
- Did not run git, blind pack, the chapter render command, or export. Those stages belong to the calling program. Temporary authoring scripts were removed; drafts and pattern_tree.json are the editable source artifacts.

## Reference cautions and uncertainties

- Supplied source provenance/year labels were not independently authenticated. Several PYQ sheets repeat essentially the same question under multiple years. They were treated as owner-supplied practice evidence, without claiming fresh verification as official exam questions.
- Some supplied questions are ambiguous, inaccurate or extend beyond this chapter's NCERT detail. For example, the AIPMT kingdom-count family overlooks unicellular yeast; an Aakash Whittaker-criteria question supplies no clear excluded criterion; another calls a viral capsid an envelope. These defects were not carried into the new questions. E5.2 explicitly includes yeast, E1.2 uses the textbook's actual main criteria, and D2.2 distinguishes capsid, capsomeres and nucleic acid.
- Extension facts in older reference rows were assigned to their closest structural, nutritional, reproductive or classification skill family. The new sample question for each variant stays within the supplied textbook and standard class content; it does not reproduce every historical species-level detail. Classification names such as Phycomycetes and Deuteromycetes intentionally follow the chapter's NCERT scheme.
- Viral genome patterns retain “generally” and “usually”; lichens are described as cellular symbiotic associations, not as acellular agents. The dikaryon is kept distinct from a diploid nucleus.
- Independent blind solving and the program's rendered/exported review remain later stages and were not performed in this session.

## Factory issues

- Non-blocking solver warning for A4.2: `LAW_NEW` says the named `binary-fission doubling` relation is not in `laws/maths.json` and requires human catalogue review. The solver nonetheless returns the correct numerical result, with no check failure. The supplied law directory has no maths.json. No factory, solver or law-catalogue files were changed and the warning was retained.
- The common level-writing instructions contain physics examples even for a Biology chapter. Applied their formatting/checking requirements to the supplied biology passages and reference profile.
- No blocking factory issue was encountered.

## Required validation

- `./qf.sh check map diversity_in_the_living_world_2_biological_classification`: 0 problems; 21/21 subtopics; 410 references mapped.
- `./qf.sh check level diversity_in_the_living_world_2_biological_classification all`: all 60 questions in all 24 levels pass after final wording changes.
- `./qf.sh figures diversity_in_the_living_world_2_biological_classification`: 0 questions wait for a drawing.
- `./qf.sh finalize diversity_in_the_living_world_2_biological_classification`: 60 items; 0 fail after shuffling.
