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

# Exam-gap extension — 30 November 2026

Added **32 exam variants and 32 original set 1 questions**, covering **34 of the 41 uncovered kinds**. Seven kinds were excluded as belonging principally to other chapters, with reasons below. All supplied kinds were readable. The chapter now has five models, 22 levels and 92 variants/questions. Every addition has `"extension": "exam"`; descriptions explicitly say **"beyond the textbook passages"** wherever the supplied passages do not establish the added fact.

## New variants and placement decisions

| Code | New exam kind and reason for placement |
| --- | --- |
| A1.4 | Recall plasma and formed-element percentages: composition recall differs from the existing calculation with a supplied plasma fraction. |
| A2.4 | Identify haemoglobin's four-chain/four-haem arrangement: a molecular erythrocyte property absent from the previous count/lifespan questions. |
| A2.5 | Predict hypotonic erythrocyte swelling and haemolysis: retained as a blood-cell behaviour application, not a general plant-cell osmosis exercise. |
| A2.6 | Identify erythrocytes as the cells undergoing characteristic G6PD-associated haemolysis: tests the blood-cell consequence, not inheritance or enzyme kinetics. |
| A2.7 | Identify methaemoglobin in nitrate-associated infant cyanosis: tests the abnormal blood pigment, not environmental pollutant limits or treatment. |
| A3.4 | Identify leucocytes capable of diapedesis: a distinct circulating defence-cell property, including agranulocytes. |
| A3.5 | Identify red marrow as the adult granulocyte production site: distinct from erythropoiesis and platelet origin. |
| A4.4 | Distinguish early restoration of plasma volume from slower replacement of erythrocyte mass: connects fluid return with blood-volume recovery. |
| B4.4 | Classify prothrombin as a protein: chemical identity differs from ordering clotting conversions. |
| B4.5 | Identify the endogenous anticoagulant heparin: differs from calcium removal and from identifying basophils by their secretions. |
| C1.4 | Identify cephalopods as the closed-circulation exception among molluscs: preserves the actual reference's exceptional group rather than replacing it with the already-taught annelid example. |
| C2.4 | Identify the external coronary/atrioventricular sulcus: distinct from internal septa. |
| C2.5 | Assertion–reason on the chamber/valve endocardial lining and its continuity with vascular endothelium: extends heart-wall anatomy. |
| C3.4 | Pair the ventricular location of chordae with direct attachment to AV cusps: **combines two uncovered kinds** in one location-and-attachment question. |
| C3.5 | Predict cusp prolapse after mitral chordal rupture: tests the systolic supporting function rather than merely naming an incompetent valve. |
| C3.6 | Recall the tricuspid cusp number together with its right AV location: distinct anatomical detail. |
| C3.7 | Recognise valveless pulmonary venous ostia and adjacent atrial myocardial sleeves: treats local anatomy and functional narrowing without claiming a perfect seal. |
| C4.4 | Name the normal pacesetter node: identity recall differs from the existing SAN-location question and myogenic-heart assertion–reason. |
| C4.5 | Assertion–reason on marked extracellular sodium reduction and sodium-dependent pacemaker depolarisation: addresses ionic nodal excitability without a universal sodium–rate rule. |
| D1.4 | Order the three major mechanical phases from a specified starting phase: avoids ambiguous cyclic ordering. |
| D1.5 | Associate peak aortic pressure with left ventricular ejection: distinct from sound/valve closure identification. |
| D1.6 | Recall NCERT's approximate 30% atrial-systolic increase in ventricular inflow: preserves the book's wording rather than redefining its denominator. |
| D5.1 | Calculate semilunar-closure-to-next-AV-closure time in an explicit simplified timing model: new D5 groups temporal-interval skills. |
| D5.2 | Calculate standard ventricular diastole from a supplied cycle and systolic duration: distinguishes whole ventricular diastole from joint diastole. |
| E1.4 | Identify the left atrium/ventricle as the systemic heart and the aorta as ventricular outlet: **combines two uncovered kinds** into one pump-and-outlet pairing. |
| E1.5 | Identify foramen ovale and ductus arteriosus as prenatal pulmonary bypasses: extends the special-route level. |
| E1.6 | Identify the spleen's systemic arterial inflow, distinguishing organs with an additional portal or pulmonary arterial inflow: a special-supply comparison. |
| E2.4 | Compare aortic, pulmonary arterial and pulmonary venous pressures: extends pressure-driven circuit flow. |
| E2.5 | Identify intravenous administration as direct entry into circulating blood: tests the route and absorption distinction. |
| E3.4 | Predict reduced cardiac contractile force when extracellular calcium is markedly lowered at fixed stimulation rate: extends cardiac regulation to ionic availability. |
| E4.4 | Identify streptokinase as a textbook clot-buster in selected coronary-thrombus infarctions: tests drug function in a circulatory disorder. |
| E5.1 | Evaluate an integrated set covering vessel histology, angina, ABO compatibility and coagulation: new E5 keeps a multi-topic exam form separate from each single-topic skill. |

All existing model and level metadata, all 60 existing variant objects, all 60 existing draft items, and their order were preserved. The two new levels use the next free codes D5 and E5; additions to existing levels use their next free variant codes. The immutable legacy reference placements remain intact. Each new variant instead records its exact source kind and source identifiers in `exam_evidence`, including the coverage audit's original reference ID. `exam_extension_manifest.json` provides a complete, disjoint audit of all 41 kinds: 34 covered, seven excluded.

## Exclusions decided unattended

- **Foetal versus adult haemoglobin oxygen affinity:** Breathing and Exchange of Gases, specifically oxygen affinity/dissociation physiology. The retained haemoglobin question concerns its structural haem groups.
- **Respiratory gas transport percentages:** Breathing and Exchange of Gases, specifically oxygen and carbon-dioxide transport fractions.
- **Animal size versus metabolic rate/uphill running:** Organisms and Populations / energetics; also requires care to distinguish absolute from mass-specific metabolic rate.
- **Parental ABO phenotype to offspring blood groups:** Principles of Inheritance and Variation; requires genotype inference and segregation rather than this chapter's antigen–antibody compatibility.
- **T-lymphocyte maturation organ:** Human Health and Disease; tests primary lymphoid organs and maturation, while the retained granulocyte question tests formation of blood elements.
- **Highest-urea blood vessel:** Excretory Products and their Elimination; the decisive fact is hepatic urea production and nitrogenous-waste gradients.
- **Mixed medical imaging/biomedical technology statements:** General biomedical technologies outside this chapter. A single coronary-angiography statement does not justify importing the whole CT/X-ray/surgery set.

## Factual and style decisions

The additions keep short four-option exam stems: the median for these 32 is 14 words; only the assertion–reason and integrated statement formats require longer presentation. They add two assertion–reason items and one integrated statement item. Every question has a worked solution and an explanation of each wrong alternative. None requires a new drawing.

Several source formulations were made precise instead of copied. Sodium availability affects pacemaker currents, but the reference's blanket claim that elevated sodium increases both rate and contractile force was not adopted. The pulmonary-vein question tests valveless ostia and adjacent myocardial sleeves; it does not assert that ostial obliquity is a complete physiological explanation or that atrial-systolic reflux is impossible. The intravenous question does not repeat “no risk of any kind.” Early blood-volume recovery is qualitative and distinguishes plasma volume from erythrocyte mass; no guaranteed next-day volume after a one-litre withdrawal is asserted. Streptokinase is identified by textbook function without prescribing immediate treatment for every infarction. Nitrate exposure specifies the methaemoglobin context, since “blue baby” alone can also refer to congenital cardiac causes.

D5.1 states the simplified closure-boundary convention explicitly. D5.2 supplies the standard durations rather than equating NCERT's rounded 0.8-second cycle with an exact rate of 72 beats per minute. Both interval keys were obtained from wordless-solver subtraction plans. A1.4 carries a solver plan for the ordered plasma-to-formed-element ratio, with the formed fraction derived as the complement; D1.6 carries a fact-recall percentage plan. Percentage plans use the supported `as_given` mode consistently. Composite haemoglobin and tricuspid options describe structures rather than an isolated numeric answer.

Additional verification sources for the less direct extensions were consulted, without copying their question text:

- [Pulmonary venous evaluation using ECG-gated CT](https://pmc.ncbi.nlm.nih.gov/articles/PMC3474072/): ostial dynamics and myocardial sleeves; the functional-narrowing account is qualified rather than asserted as a perfect valve.
- [Primary study of extracellular sodium and sinoatrial pacemaking](https://pmc.ncbi.nlm.nih.gov/articles/PMC1805802/): marked sodium reduction can suppress spontaneous activity.
- [Experimental extracellular-calcium effects on cardiac myocytes](https://stacks.cdc.gov/view/cdc/198026/cdc_198026_DS1.pdf): extracellular calcium availability changes systolic intracellular calcium and contractile behaviour.
- [G6PD activity and RBC fragility under oxidative stress](https://pubmed.ncbi.nlm.nih.gov/19941843/): erythrocyte haemolysis with oxidative challenge.
- [CDC/ATSDR nitrate and nitrite assessment](https://archive.cdc.gov/www_atsdr_cdc_gov/csem/nitrate-nitrite/clinical_assessment.html): nitrate/nitrite-associated infant methaemoglobinaemia.
- [American Red Cross donation FAQ](https://www.redcrossblood.org/faq.html): plasma replacement occurs more rapidly than red-cell replacement.

## Verification and remaining work

- Map check: **0 problems**, five models, 22 levels, 92 variants, all 16 subtopics covered.
- Level checks: **92/92 pass**, including every level with additions.
- Figures: **0 questions wait for a drawing**.
- Finalization: **92 items; 0 fail after shuffling**.
- Independent preservation and coverage audit: all 60 original variants and draft items unchanged; one set 1 item per variant; all 41 requested kinds accounted for exactly once as covered or excluded.

No new factory issue remains unresolved. The previous note about the existing ECG phone-label sizing still applies. The numerical plans, figure queue and finalized bank are clean. Independent blind solving and the owner's later review remain later pipeline work. No git command, blind pack, render or export was run; existing export and blind artifacts were left for the launching program's later stages.

# Review correction — 30 November 2026

- Corrected C4.4 terminology from “pacesetter” to “pacemaker” in the stem and aligned solution wording with the NCERT designation of the SA node. C4 check and chapter finalization passed; no blind pack, render or export was run.

# Exam-realism corrections — 30 November 2026

- Rewrote C2.2, B1.3, C3.3, A1.3, E2.3, D2.1, E4.1, A4.4, C3.7, E3.4 and D5.1 using the supplied exam profile and references. Removed leading contrasts, explanatory options, artificial clinical framing and implausible distractors; refreshed keys, explanations and worked solutions.
- Preserved variant IDs, nature, difficulty and chunk metadata, and left all other draft items unchanged. C3.7 now identifies the valveless pulmonary venous entry without myocardial-sleeve physiology. E3.4 retains the calcium–contractile-force relationship with parallel options and no laboratory setup.
- A1.3 retains its plasma-volume skill but requires recall of the normal plasma fraction. D5.1 uses standard cycle durations and the interval from dub to the next lub. Updated both numerical plans; the wordless solver verified 2.75 L and 0.5 s, respectively.
- All ten affected level checks pass (41/41 items). Chapter finalization passes: **92 items, 0 fail after shuffling**. No disputes or unresolved factory issues from this correction round. No git command, blind pack, render or export was run.

# Set 2 — 30 November 2026

- Added one new question for each of the 92 variants across all 22 levels. Kept the map and set 1 unchanged. Set 2 varies contexts and, for numerical items, values; revised wording and answer rationales to avoid the prior benchmark's flagged worksheet phrasing and unnecessary qualifications.
- For A3.3, the second matching list uses a–d labels rather than repeating set 1's 1–4 labels; the matching format and leucocyte-function skill are unchanged. D5.2 uses a different cycle duration and systolic duration from set 1.
- All 22 set 2 level checks pass. `figures` reports 0 questions waiting. `finalize` reports 184 items and 0 failures after shuffling. No new figure tool was needed. No blind pack, render, export or git command was run.

# Set 2 blind-solve correction — 30 November 2026

- Reworded D4.2-s2 to ask directly for the lower-limb attachment site in NCERT's simplified ECG setup, removing the potentially ambiguous ordinal ‘third electrode’. The key remains left ankle.

# Set 2 reviewer corrections — 30 November 2026

- Corrected all 14 flagged variants across A1, A3, B2, B3, C1, C3, D1, D3, D4, E1, E4 and E5. Aligned stems with options, corrected distractor rationales against the actual draft option order, clarified Rh wording, and corrected the pressure value in both explanation and worked solution. A1.3 now describes total blood volume; its numerical plan and solution agree with the 4 L given volume.
- All 12 affected set 2 level checks pass. Finalization: **184 items; 0 fail after shuffling**. No disputes, remaining corrections or factory issues. No git command, blind pack, render or export was run.

# Set 2 exam-realism repairs — 30 November 2026

- Rewrote all 16 flagged variants: A1.3, A2.5, A3.4, A4.2, B1.3, B4.3, C1.1, C2.2, C3.6, D1.2, D1.4, D4.3, D5.2, E1.6, E2.5 and E4.2. Used PROFILE.md and the supplied PYQ/Aakash references to remove answer cues, redundant wording, category errors and implausible distractors; aligned keys, distractor reasons and worked solutions. Preserved variant IDs, skills, nature, difficulty and chunk metadata; other draft items and set 1 remain unchanged.
- A1.3 now requires recall of the plasma fraction for a conventional 100 mL blood sample. D5.2 derives cycle duration from a normal 75 beats per minute before finding ventricular diastole. Updated numerical plans; the wordless solver verified 55 mL and 0.5 s with no errors or warnings.
- All 15 affected set 2 level checks pass. Finalization passes: **184 items; 0 fail after shuffling**. No disputes or unresolved factory issues. No git command, blind pack, render or export was run.
