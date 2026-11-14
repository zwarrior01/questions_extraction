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

## Exam extension — 2026-11-14

Added 62 variants and their set 1 questions: the chapter now has 122 variants/questions across 27 levels. Every addition has `extension: "exam"`; descriptions explicitly say "beyond the textbook passages" when any tested detail is outside the supplied passages. Existing model/level metadata, all 60 original variants, all 60 original set 1 items, and the 410-entry `reference_map` were preserved. Existing reference assignments remain historical; new variants carry supplemental `refs` links without rewriting those assignments.

### Grouping and scope decisions

- Accepted 66 of the 70 supplied kinds, grouped into 62 concrete exam forms. Combined the two Protista-membership kinds, the two VAM/Glomus kinds, the two Physarum kinds, and the two Whittaker-author/year kinds. Each pair tests one coherent identification skill.
- Added the next free levels A6 (cyanobacterial features), C6 (specialised fungal structures and plant-pathogen cycles), and D5 (viral infection cycles). Other additions use the next free variant codes in their existing levels. The 35–60-variant guideline is exceeded because this is an explicitly requested extension of an already-used 60-variant map; removing or renumbering is forbidden.
- Excluded interferon, the starting level of biological organisation, and detailed algal-wall chemistry because their tested skills belong to other chapters. Excluded the specific eye-spot pigment item because its supplied astaxanthin identification is scientifically unreliable; adding a new research-level zeaxanthin question would not be standard NCERT/exam biology. No missing diagram was guessed.
- Kept NCERT’s historical Phycomycetes/Deuteromycetes framework where the question requests that scheme. Phytophthora is explicitly called an oomycete in the famine solution. Ordinary fungal pathogens and mycorrhizal identification remain here as chapter-reference extensions; detailed host immune response does not.
- Wrote new questions and alternatives rather than copying reference rows. The fungal common-name matching uses a different selection of structures/products; the cyanobacterial sexual-reproduction item uses a contrast pair rather than reproducing the source list. All new stems are complete in words and require no new drawings.
- Extension style: {'concept': 54, 'numerical': 1, 'assertion_reason': 2, 'statements': 4, 'match': 1}; median stem length 12 words. Direct factual identifications follow the supplied NEET/Aakash profile; longer stems are reserved for statements, assertion–reason and matching.
- E5.3 is a biological classification/counting item. Its wordless maths plan sums the three independently identified autotrophs; the program checks the resulting numerical option. TMV dimensions are a recalled two-dimension fact, not a calculated numerical answer.

### Accuracy decisions and verification sources

- D1.4 tests absence of autonomous energy metabolism, not the false blanket assertion that every virus lacks every enzyme. D5.2 distinguishes an RNA virion genome from a DNA replication intermediate.
- A3.7 does not repeat the disputed “usual root-hair infection” blanket claim about Frankia. It tests prokaryotic filaments, some free-living nitrogen fixation, compatible non-legume symbioses and oxygen-sensitive nitrogenase; vesicle protection is explained. Primary evidence: [Frankia vesicle oxygen protection](https://academic.oup.com/plphys/article-pdf/83/4/728/35625238/plphys_v83_4_728.pdf), [hopanoid vesicle envelopes](https://pmc.ncbi.nlm.nih.gov/articles/PMC46873/).
- A3.12 uses stomatal/wound entry for citrus canker and does not confuse it with root-hair infection: [UF/IFAS citrus disease identification](https://ask.ifas.ufl.edu/publication/CH159).
- A6.7 uses heat-stable protein structure rather than asserting that one undefined bond category alone explains all cyanobacterial thermotolerance: [primary protein-thermostability study](https://pubmed.ncbi.nlm.nih.gov/8917618/).
- B3.3 asks the observable unequal-flagella/hairy-emergent-flagellum combination. Its solution labels heterokont/stichonematic as classical descriptive usage, not modern stramenopile taxonomy or an exclusive evolutionary group. Primary ultrastructural evidence for mastigonemes: [Euglena flagellar membrane study](https://pmc.ncbi.nlm.nih.gov/articles/PMC2111491/). B3.4 photoreception is supported by [paraflagellar blue-light receptor experiments](https://pubmed.ncbi.nlm.nih.gov/11875575/).
- The excluded eye-spot pigment source conflates astaxanthin with a species-independent Euglena eye-spot identity. Primary experiments show a more complicated carotenoid system: [eyespot carotenoids](https://pmc.ncbi.nlm.nih.gov/articles/PMC7155050/), [zeaxanthin and eyespot function](https://pmc.ncbi.nlm.nih.gov/articles/PMC10069888/).
- C4.4 specifies aflatoxin in groundnuts, because multiple fungal genera can produce storage mycotoxins. C5.4 uses Amanita muscaria and its named psychoactive metabolites, supported by [primary analytical measurements](https://pubmed.ncbi.nlm.nih.gov/24981810/).
- C6.1 tests the historical disease association, not a disputed anecdote about accidental discovery: [Millardet’s original articles in translation](https://apsjournals.apsnet.org/doi/book/10.1094/9780890545188). C6.7 says pycnia are *usually* on the upper barberry surface: [USDA stem-rust life cycle](https://www.ars.usda.gov/midwest-area/stpaul/cereal-disease-lab/docs/barberry/black-stem-rust-biology-and-threat-to-wheat-growers/).
- D3.4 helper dependence is supported by [primary plant satellite-RNA replication experiments](https://pubmed.ncbi.nlm.nih.gov/7505072/).
- A6.6 groups the source’s auxospore/hormocyst association with the broader resting/reproductive-structure skill. Its new sample uses the clearer diatom auxospore/cyanobacterial akinete pairing. B1.6 separately tests diploidy during the usual sexual size-restoration cycle. Physarum has unflagellated myxamoebae but can also have flagellated swarm cells; B4.3 does not claim that every stage lacks flagella.

### Disposition of the 70 supplied kinds

Numbers follow the order in the user’s list. This table is the extension-coverage record; it does not change the existing reference map.

| No. | New variant / decision | Kind covered or exclusion reason |
| --- | --- | --- |
| 1 | D1.4 | Virions and absence of autonomous metabolic enzyme systems |
| 2 | B5.4 | Assertion–reason: marine amoeboid mineral covering and protection |
| 3 | A3.12 | Assertion–reason: citrus canker tissue injury and bacterial entry route |
| 4 | A2.4 | General biological and evolutionary identity of archaea |
| 5 | B1.4 | Kingdom assignment of protistan subgroups |
| 6 | C1.4 | Vesicular-arbuscular mycorrhiza as endomycorrhiza |
| 7 | A3.4 | Oxygen relationship of Clostridium botulinum |
| 8 | A3.5 | Energy and hydrogen-donor sources of photolithotrophs |
| 9 | A2.6 | Deep-sea high-pressure habitat of barophilic prokaryotes |
| 10 | D2.4 | Non-motile bacteriophages |
| 11 | E5.3 | Count autotrophs across kingdoms |
| 12 | D5.1 | Lytic phage infection versus other cycles |
| 13 | A3.6 | Independent statements across multiple prokaryotic groups |
| 14 | A3.7 | Frankia biological and physiological statements |
| 15 | B1.5 | Cellular features across protistan groups |
| 16 | D2.5 | Viral characteristics and structural symmetry |
| 17 | D5.2 | Retroviral life cycle and reverse transcription |
| 18 | C2.4 | Fungal genus, class and reproductive-feature pairings |
| 19 | D4.3 | Lichen growth, ecological utility and symbiosis |
| 20 | A6.7 | Cyanobacterial heat tolerance and protein stability |
| 21 | A4.3 | Absence of bacterial syngamy–meiosis alternation |
| 22 | C6.1 | Bordeaux mixture and grapevine downy mildew |
| 23 | C1.4 | Glomus as an endomycorrhizal example |
| 24 | C3.4 | Rhizopus sporangial columella |
| 25 | C4.4 | Storage mycotoxins; made unambiguous using aflatoxin |
| 26 | Skipped | Host antiviral interferon: Human Health and Disease, immune response |
| 27 | A1.4 | Eubacterial peptidoglycan chemistry |
| 28 | C6.2 | Ustilago maydis and maize smut |
| 29 | B1.4 | Exclude fungal Phycomycetes from Protista |
| 30 | C5.4 | Psychoactive fungal species, Amanita muscaria |
| 31 | A3.9 | Anoxygenic photosynthetic bacterial genus |
| 32 | A3.10 | Agrobacterium crown-gall bacterial–plant model |
| 33 | A3.8 | Symbiotic nitrogen-fixer identification |
| 34 | A6.5 | Absence of sexual reproduction in Nostoc versus green algae |
| 35 | A6.3 | Internal cyanobacterial photosynthetic pigment membranes |
| 36 | A2.5 | Histone homologues in named archaeal genera |
| 37 | A6.4 | Absence of flagella despite cyanobacterial motility |
| 38 | B1.6 | Diatom size-restoring auxospore and ploidy |
| 39 | A6.1 | Blue-green algae as the alternate cyanobacterial name |
| 40 | B3.3 | Euglenoid flagellar arrangement and classical type |
| 41 | E1.5 | Copeland and the four-kingdom separation of Monera |
| 42 | A3.11 | Xanthomonas and rice bacterial leaf blight |
| 43 | B2.3 | Noctiluca and marine bioluminescence |
| 44 | B5.5 | Paramoecium nuclear dimorphism |
| 45 | Skipped | Origin/first level of biological organisation: The Living World / cell organisation; source wording is also ambiguous |
| 46 | E1.4 | Aristotle’s earliest scientific classification attempt |
| 47 | C6.3 | Irish potato famine and late blight |
| 48 | E4.3 | Gymnosperms and angiosperms in Plantae |
| 49 | E2.3 | Cyanobacteria, nitrogen-fixing bacteria and archaea in Monera |
| 50 | D4.4 | Predominant green-algal and ascomycete lichen partners |
| 51 | B4.3 | Physarum life cycle with unflagellated myxamoeboid cells |
| 52 | B3.4 | Paraflagellar-body photoreception |
| 53 | A6.2 | Chlorophyll a shared by cyanobacteria and higher plants |
| 54 | B1.7 | Diatom leucosin/chrysolaminarin reserves |
| 55 | E1.3 | Five-kingdom proposer |
| 56 | B4.3 | Physarum capillitium-bearing sporangia |
| 57 | Skipped | Detailed algal wall constituents: Plant Kingdom / Cell: The Unit of Life |
| 58 | Skipped | Specific Euglena eye-spot carotenoid: supplied astaxanthin claim cannot be retained as a reliable single-answer fact |
| 59 | A6.6 | Diatom and cyanobacterial resting/reproductive structure pairings |
| 60 | C6.4 | Fungal common names matched to structures/products |
| 61 | C6.5 | Appressorial penetration by force and enzymes |
| 62 | C6.6 | Loose-smut floral infection and internal seed transmission |
| 63 | A1.3 | NCERT bacterial simplicity, behaviour and metabolic diversity |
| 64 | D3.4 | Satellite RNA associated with plant viruses |
| 65 | D2.6 | TMV dimensions and rod structure |
| 66 | E1.3 | Five-kingdom author and year |
| 67 | A1.5 | Leeuwenhoek’s first observations of living bacteria |
| 68 | E5.4 | Incorrect microbial/fungal alternate name |
| 69 | C6.7 | Puccinia dikaryotisation on barberry |
| 70 | C6.8 | Puccinia spore stages and host-leaf associations |

### Validation and remaining work

- `./qf.sh check map diversity_in_the_living_world_2_biological_classification`: 0 problems; 5 models, 27 levels, 122 variants; 21/21 subtopics covered; 410 existing reference assignments preserved.
- `./qf.sh check level diversity_in_the_living_world_2_biological_classification all`: all 122 questions across all 27 levels pass after the final refinements.
- `./qf.sh figures diversity_in_the_living_world_2_biological_classification`: 0 questions wait for a drawing.
- `./qf.sh finalize diversity_in_the_living_world_2_biological_classification`: 122 items; 0 fail after shuffling.
- Preservation audit: every original model/level field, all 60 original variant objects, all 60 original draft item objects and the original reference_map remain unchanged. Each of the 62 appended variants has exactly one set 1 item and `extension: "exam"`.
- E5.3’s solver returned 3 with the keyed choice and no warnings. The pre-existing non-blocking A4.2 `LAW_NEW` catalogue warning remains; no new factory issue was found and no factory or solver code was changed.
- No git, blind pack, chapter render or export command was run. Existing blind/export artifacts were not regenerated; those later stages remain with the calling program.

### Reviewer fix — 2026-11-14

- A6.5: added “respectively” to the stem to require the green alga first and the cyanobacterium second, resolving ambiguity from reversed pairs. Options, key and solution remain valid.
- Validation: A6 check passes (7/7); finalize reports 122 items, 0 fail after shuffling.
- Nothing remains for this fix; no uncertainties or new factory issues. No git, blind pack, render or export commands were run.

### Exam-realism fixes — 2026-11-14

- Rewrote all 17 flagged variants in B5, A2, D2, C5, E4, A3, A6, C6, D3 and B4, preserving their IDs, skills, natures and difficulties. Replaced unrelated distractors with relevant alternatives, removed stem answer cues and textbook attribution, and updated keys, distractor reasons and worked solutions. A6.5 now requires evaluating both members of each pair; E4.2 applies generation/ploidy distinctions to a fern. D2.3 retains the existing P–S phage diagram and asks for labels without describing the answers.
- Used PROFILE.md and supplied exam references for style. Checked the specialised Physarum capillitium detail against [primary microscopy observations](https://pmc.ncbi.nlm.nih.gov/articles/PMC2100162/); alternatives distinguish true plasmodial, aggregative and parasitic forms. No disputes were needed.
- Validation: all 10 changed levels pass; rechecked A6 and D2 after final wording edits. Finalize: 122 items, 0 fail after shuffling. Nothing remains for these fixes; no new factory issues or unresolved uncertainties. No git, blind pack, render or export commands were run.

## Set 2 (partial)

Generated prompts for all 27 levels. Drafted and passed checks for A1, A2, A5, B2 and D5 (18 variants). Chose concise exam-style wording and NCERT terminology, including penicillin for Mycoplasma, and parallel plausible distractors. The narrow historical and identification variants A1.5, A2.5, B2.1 and B2.3 have limited room for a genuinely different situation and need editorial review for similarity despite passing the automated check.

The remaining 22 levels (104 variants) still need set 2 drafts and passing checks. The figures command reported 0 waiting; finalize reported 140 items and 0 failures, but this covers only the existing set 1 and the 18 drafted set 2 items, not a complete set 2. No blind pack, render or export was run. Factory issues: none established.

### A2.5-s2 realism fix — 2026-11-14

- Rewrote A2.5-s2 using PROFILE.md and the supplied histone PYQ as style references. All four options now pair archaebacteria, and the stem requires core-histone homologues in both members. Updated the key, distractor reasons and solution; preserved variant, concept skill and difficulty 2.
- Checked the Sulfolobus and Thermoplasma distractors against primary research: [archaeal chromatin protein distribution](https://www.nature.com/articles/s41564-022-01245-2) and [Thermoplasma HTa as a HU-family histone analog](https://pubmed.ncbi.nlm.nih.gov/31710291/). No dispute needed.
- Validation: `./qf.sh check level diversity_in_the_living_world_2_biological_classification A2 --set 2` passes 6/6; finalize reports 140 items, 0 fail after shuffling. Nothing remains for this fix; no new factory issues or uncertainties. No git, blind pack, render or export commands were run.

### Set 2 continuation — 2026-11-14

- Read the benchmark and used concise examination phrasing, standard terminology and plausible alternatives. E3 and E4 pass in full; E2 has two passing items and one blocked match item. The map and set 1 drafts were not edited.
- Decision: retain the required numbered matching lists in E2.2 rather than altering the question to evade the similarity check. The check reports “uses the same numbers as an earlier set's question” for the list labels 1–4, even though these are labels rather than numerical data. This is a blocking factory issue for that item.
- Set 2 remains incomplete: 7 of 27 levels pass; E2 needs its match check resolved and the other 19 levels still need drafts and checks. Figures reports 0 waiting. Finalize reports 147 items and 0 fail after shuffling, covering only accepted drafts, not the complete requested set. No git, blind pack, render or export was run.

### Set 2 continuation — partial

- Rechecked the eight existing set 2 levels. Seven pass; E2.2 remains blocked by the matching-list label false positive described above. Retained the required numeric labels rather than bypassing the check.
- Drafted B4.2 with new statements about nutrition, fruiting bodies and spore dispersal. Removed candidate B4.1 and B4.3 items because they were too close to set 1 despite passing the automated check; those two variants still need genuinely different questions. B4 therefore has 1 of 3 items passing.
- Set 2 remains incomplete: seven levels pass, E2 and B4 are partial, and 18 levels need drafts and checks. The figure check reports 0 waiting; finalize reports 148 items and 0 failures, which does not mean set 2 is complete. No git, blind pack, render or export was run.

## Set 2 continuation

Generated prompts for all 27 levels and checked the existing set 2 drafts. Completed B4, D1 and D4; those levels pass. E2.2 was rewritten using different kingdoms and traits, but the checker still reports the same numbers as the earlier matching question: both necessarily use the prescribed 1–4 list labels. This remains a factory issue rather than a reason to alter the prescribed match format. Figures reports 0 waiting; finalize reports 158 items and 0 failures after shuffling, but this does not establish set 2 completeness. Sixteen levels still need drafts (A3, A4, A6, B1, B3, B5, C1–C6, D2, D3, E1 and E5), and E2 still needs a passing check. Continue from these checks; no blind pack, render or export was run.

## Set 2 continuation

Completed and checked B3, B5, C1, C2, C4, D3 and E1; each passes. Reworked E4.3 to remove the circular and nonstandard options identified by the benchmark; E4 passes. Used standard terminology and more relevant distractors, and varied the aspect asked in narrow identification variants. Some narrowly specified recall variants, especially E1.3–E1.5 and C4.4, still merit editorial review for sufficient distinction from set 1 even though the checker passes them.

Set 2 is incomplete: A3, A4, A6, B1, C3, C5, C6, D2 and E5 still need drafts and checks. E2.2 remains blocked by the previously documented matching-list number false positive. The figure scan reports 0 waiting and finalize reports 188 items, 0 fail after shuffling; these counts cover accepted drafts only and do not establish set 2 completeness. No git, blind pack, render or export was run.

### E1.4-s2 blind-solve fix

Revised the item to ask only for the character Aristotle used to divide animals, avoiding the disputed combined attribution. Updated the options, key and solution. E1 set 2 passes 5/5; finalize reports 188 items and 0 failures. No new factory issues or unresolved uncertainty for this fix.

### E4.3-s2 explanation fix

Updated the explanation and worked solution to classify the groups in the options directly. E4 set 2 passes 3/3; finalize reports 188 items and 0 failures. No new factory issues or uncertainty for this fix.

### Set 2 continuation

- Completed A4, C5 and E5, adding 11 questions; each level passes its set 2 check. Used standard exam terminology and relevant distractors. A4.2 changes the initial fraction and doubling interval; its numerical plan is checked by the solver. C5.4 asks for the compounds in the named mushroom, changing the direction of the narrow identification skill. That variant and E5.4 remain close in underlying factual content to set 1 and merit editorial review.
- E2.2 still fails the similarity check on the prescribed matching-list numbers. Retained the required format rather than bypassing the check. Six levels still require drafts and checks: A3, A6, B1, C3, C6 and D2. Set 2 is incomplete.
- Figures reports 0 questions waiting. Finalize reports 199 items and 0 failures after shuffling; this covers the drafts present, not the complete requested set. The pre-existing A4 numerical law-catalogue warning remains non-blocking. No git, blind pack, render or export was run.

### Set 2 continuation — 2026-11-14

Drafted A3, A6, B1, C3, C6 and D2 and checked every level. Revised the benchmark-flagged C5.4, D1.3, C1.3, D3.4, B5.5 and B5.1 for syllabus fit and more relevant choices. E4.3 had already been revised. Decision: keep the prescribed numbered matching lists in E2.2 and C6.4; both fail because the similarity check treats their list labels 1–4 as reused numerical data. This is a factory issue, and those two items remain unaccepted; 25 of 27 levels pass. Narrow fixed-fact variants, including C3.4 and C5.4, merit editorial review for distinctness despite passing.

Figures reports 0 questions waiting. Finalize reports 242 items and 0 failures after shuffling, covering accepted items only; it does not establish set 2 completeness. No git, blind pack, render or export was run.

- Clarified C6.7-s2 to ask for the pycnial fusion site, distinguishing it from the later aecial location. Finalization passed (242 items, 0 fail). The C6 set 2 level check reports an existing C6.4-s2 duplicate-number issue (7 of 8 pass); that unassigned variant remains unchanged and needs review.

### C6.7-s2 stem fix — 2026-11-14

Replaced the leaf-surface wording with the reviewer's requested “where” stem so all four location options fit the question. Options, key and solution remain valid. C6 set 2 check: 7 of 8 pass, with only the existing C6.4-s2 matching-label duplicate-number factory issue; that unassigned item remains unchanged. Finalize: 242 items, 0 fail after shuffling. Nothing remains for C6.7-s2; no git, blind pack, render or export was run.

## Set 2 completion

Continued the existing set 2 drafts and checked all 27 levels. Replaced the repeated C6.4 matching associations with fungal structures and reproduction, and E2.2 with a different four-kingdom comparison; kept the mapped match forms and used distinct distractors. Chose standard textbook terminology and exam-style options in these revisions in light of the benchmark. All levels pass, figures reports 0 waiting, and finalize reports 244 items with 0 failures. No blind pack, render or export was run in this session. Factory issues: none observed. Remaining: independent blind review and subsequent owner workflow.
