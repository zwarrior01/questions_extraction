# Authoring notes

Scope: set 1 for `chemistry_1_classification_of_elements_and_periodicity_in_pr`, factory steps 1–6 only. No git, blind pack, render, export, promotion, or loading is authorized in this run. Decisions are made unattended.

## Decisions and sources

- Read CODEX_FACTORY.md and FIGKIT.md completely. Started the chapter through qf.sh; used the imported owner's references and PROFILE.md first.
- The imported digest has 20 syllabus subtopics and textbook chunks. The level prompts contain actual textbook passages; authoring uses those, the references and standard NCERT Class XI chemistry. The no-passages fallback is unnecessary.
- Preserve owner taxonomy Models A–E in the map. Added Model F for syllabus-required classification history and purpose. No structured owner grouping was supplied (`owner_grouping: null`).
- Map has 51 variants across 18 levels, covering all 20 subtopics. All 317 numbered supplied entries have one reference-map placement. Model-guide rows are taxonomy, not numbered questions. Four short historical reference inventories were added from NCERT Exemplar as reproduced by IIT Kanpur SATHEE, the sole gap-only web supplement (321 total mapped references).
- Official NCERT PDF retrieval timed out in the web tool and failed with a connection reset using curl. The SATHEE full page returned 403, but its search-index text exposed the historical items used. `refs/ncert_history.txt` clearly identifies the access limitation and contains a paraphrased inventory, not copied options.
- Of the 317 supplied numbered records, 167 are repeated, non-solvable benchmark placeholders: Advanced 4–35 (32), Main 6–95 (90), NEET 11–55 (45). They receive explicitly provisional thematic placements; their arbitrary numeric options do not establish a genuine numerical question type or difficulty. Do not interpret those placements as validation of the claimed exam attribution.
- Some other references have OCR errors, missing/invalid options or incorrect science. Examples: curated anchor 43 has four `#ERROR!` options; anchor 13 wrongly calls differing-f-occupancy lanthanoid ions isoelectronic; Aakash 30 has no correct option as extracted; Aakash 39, 40, 46, 51 and 68 are suspect. Reference_map notes identify affected intended skills. New questions do not reuse their data, keys or mistakes as facts.
- Keep the supplied predominantly conceptual exam profile, including short stems, few numerical items, rare statement/match items and one negative question. A single assertion–reason variant preserves the explicit Aakash form despite PROFILE.md rounding that form to zero. No integer-answer format: this factory requires four-option single-correct MCQs.
- Use difficulty 1–4. The genuine usable references support combined configuration/exception questions at 4; the placeholder Advanced records provide no defensible evidence for difficulty 5.
- Do not treat radius as exactly proportional to inverse nuclear charge, use universal ordering between all radius conventions, assign every f-block element an uncontested group number, or use a fixed universal conversion between electronegativity scales. Give affinity sign conventions explicitly. Temporary systematic naming is distinguished from approved permanent names.
- Figures are attached only where needed to pose a question. Most supplied questions use verbal configurations, equations or orderings; no decorative or answer-revealing size diagrams will be added.

## Progress and verification

- Initial map check: 0 problems, 20/20 subtopics, 321 references.
- Completed 51 original four-option single-correct questions, one per variant, in 18 draft files. Each has a worked solution, a question-specific ask/plan, a takeaway, a common mistake and reasons for all three distractors.
- Form mix: 44 concept, 3 numerical (5.9%), 2 statements, 1 assertion–reason and 1 match; one question is asked in the negative. Difficulty distribution: six at 1, twenty at 2, twenty at 3 and five at 4.
- Reconciled the short-stem style with actual usable references: after removing the 167 placeholders, the 150 remaining supplied stems have a median of 13 whitespace-delimited words. The authored median is 16, rather than padding to the reported overall PROFILE median of 27, which is affected by repetitive placeholder prose. Form and difficulty decisions follow the usable question content.
- Exact arithmetic was performed by code for all numerical keys, followed by the factory wordless-solver plans: covalent radius 90 pm; total double-ionization energy 27 kJ; reverse ionization enthalpy −6.20 eV per ion. All three plans pass, including units, given quotations and option separation.
- Checked reference integrity separately: all 321 IDs occur exactly once in reference_map and once in their assigned variants; no missing, repeated or spurious IDs.
- All 18 levels pass `./qf.sh check level chemistry_1_classification_of_elements_and_periodicity_in_pr all` after the final solution wording changes: 51/51 items.
- `./qf.sh figures chemistry_1_classification_of_elements_and_periodicity_in_pr`: **0 questions wait for a drawing**. All questions are complete as text, equations, configurations or lists. None requires a graph or drawing to be posed, and no figure tool was created.
- `./qf.sh finalize chemistry_1_classification_of_elements_and_periodicity_in_pr`: **51 items; 0 fail after shuffling**. The bank is ready for the program’s subsequent blind session.
- Stopped at step 6 as requested. Did not run git, blind pack, render, export or load. No requested authoring work remains.

## Uncertainties and factory issues

- Supplied exam-year labels are treated as owner provenance, not independently authenticated past-paper citations.
- PROFILE.md describes all 317 records as real questions despite the 167 benchmark placeholders. Its broad style targets are useful, but its quantitative provenance needs owner review.
- Generic writing instructions refer repeatedly to “physics” and include physics examples even for Chemistry. Applied the intended subject-specific requirements to the supplied chemistry textbook passages.

- The first level-check run reported B1.1 as containing duplicate options because its bonded and non-bonded distances differed only by lowercase `d` and uppercase `D`. Replaced them with distinct symbols `b` and `n` in the stem, options and solutions; the checker then passed. No checker was changed or bypassed.
- The supplied book extracts retain legacy statements about the seventh period being incomplete, the number of known elements, and element 117 being undiscovered. The questions avoid these outdated claims and use hypothetical Z = 123 and Z = 126 for temporary naming; no claim about their discovery status is made.
- No unresolved scientific ambiguity is known in the authored items. The factory’s rule checks and this writing-session review do not replace the independent blind solve, which is intentionally left to the program’s later workflow.

- Blind-solve review: retained D2.2 and recorded a dispute; F is more electronegative and has a greater (less negative) signed electron gain enthalpy than Cl. D2 passed 3/3 and finalization passed 51/51.


## Exam-gap extension — 2026-11-14

Completed the unattended extension requested from the 187 `fit: none` records in `auto/coverage_refs.json`. Read CODEX_FACTORY.md, the map and level instructions, refs/PROFILE.md, the Aakash/owner reference texts, and the relevant supplied textbook passages. The 187 records comprise 167 non-solvable benchmark placeholders, 19 substantive periodicity forms, and one nitrogen-oxide anhydride item. Added 19 exam variants and 19 original set-1 questions; the chapter now has 70 variants/questions across 19 levels in the same six models.

### New variants and why

| Variant | Exam skill added | Motivating reference in refs/ |
| --- | --- | --- |
| A1.4 | Detect a mismatched period/block assignment from atomic numbers; use configurations rather than recognise one supplied position. | aakash:3 |
| A2.5 | Assertion–reason on coinage metals in the d block and their filled neutral d subshells. | aakash:87 |
| A2.6 | Recognise transition elements from variable oxidation states and coloured ions. | aakash:6 |
| A2.7 | Recognise the general d-block outer configuration, including exceptional s occupancy. | aakash:1 |
| A2.8 | Select a particular d-block configuration among s-, p- and f-block alternatives. | aakash:31 |
| A4.3 | Identify the common shell structure of all third-period atoms, distinguishing occupied from complete shells. | aakash:30 |
| B1.4 | Explain increasing size down a group by additional shells and shielding. | aakash:38 |
| B2.4 | Evaluate the electron-count definition and charge characteristics of isoelectronic ions. | aakash:9 |
| B2.5 | Select the ordered ion pair with a larger second member. | aakash:39 |
| B2.6 | Identify an isoelectronic partner by electron counting without an additional radius-order task. | aakash:26 |
| B2.7 | Express the direction of the charge–radius dependence through a justified symbolic inequality for isoelectronic cations. | aakash:16; readable parallel aakash:71 |
| C1.4 | Assertion–reason on the down-group first-ionization trend and its shielding explanation. | aakash:82 |
| C1.5 | Distinguish endothermic gaseous ionization from exothermic first electron addition. | aakash:45 |
| C5.1 | Audit independently labelled property sequences, including an ionization exception and signed electron gain enthalpy. | aakash:51 |
| C5.2 | Evaluate independent trend/anomaly statements across ionization, electron gain and electronegativity. | aakash:37 |
| D1.4 | Identify a positive first electron gain enthalpy caused by a closed noble-gas shell. | pyq_curated_anchors:30 |
| D2.4 | Select the least electronegative element from same-period valence configurations. | aakash:46 |
| E1.4 | Assertion–reason connecting electropositivity and normal-oxide basicity across a period. | aakash:85 |
| E2.4 | Infer an element's oxide chemistry from its supplied configuration. | aakash:27 |

C5 is the next free level in Model C, with C5.1 as its single anchor. It contains combined checks in which an ionization anomaly must be distinguished from independent radius, electron-addition and electronegativity trends. Every other addition uses the next free code in the fitting existing level. All 19 variants carry `"extension": "exam"`. A2.5 explicitly says **“beyond the textbook passages”** for the coinage identities and neutral configurations; the remaining skills follow the supplied passages and their standard configuration/trend reasoning. The new descriptions identify the source forms; existing variant refs and the legacy reference_map remain untouched so that no existing variant is modified.

### Unattended scope and repair decisions

- Skipped all 167 artificial/synthetic/generic/mock benchmark records (Advanced 4–35, Main 6–95, NEET 11–55). Their unspecified calculations, arbitrary numerical options, relativistic/nuclear-potential prose and absent data do not define solvable chapter questions. Did not create spurious numerical variants or infer advanced difficulty from these records.
- Skipped pyq_curated_anchors:45 (N₂O₅ as nitric-acid anhydride): this is a specific nitrogen-compound fact for p-block chemistry, rather than periodic classification/trend reasoning. No new variant was made for it.
- aakash:16 has broken fraction layout, and aakash:71 repeats an unrestricted inverse-proportionality claim. The scientifically valid core is retained in B2.7 as a qualitative inequality with fixed electron count. No universal exact r ∝ 1/Zeff or inverse-square law is asserted for many-electron ions; the reference's quantitative claim is intentionally excluded.
- aakash:30 does not reliably offer a correct common feature. A4.3 repairs the form with the filled second shell and occupied third shell; it does not assert three complete shells or a constant valence count.
- aakash:39 has no reliable increasing pair as extracted and mixes radius conventions. B2.5 uses four unambiguous ion pairs with exactly one larger second ion.
- aakash:46 offers a noble-gas configuration without a clear period or usable conventional Pauling comparison. D2.4 fixes period 3 and compares only elements with conventional electronegativities.
- aakash:51 mixes an ambiguous electron-gain convention with an ionization exception. C5.1 labels the electron gain enthalpy as signed and has exactly one incorrect order.
- Preserved the short conceptual reference style; assertion–reason and statement forms are included where these newly uncovered forms explicitly require them. Used fresh configurations, elements, combinations and distractors rather than copying the source questions. All new options are chemical statements/configurations or symbolic relations, so no new numerical solver plan is needed.
- No figure is needed to pose these configuration, process, statement and ordering questions. All have complete verbal stems, worked solutions and an individual explanation for each wrong choice.

### Verification and stopping point

- Preservation audit against a pre-edit snapshot: all six original model metadata records, all 18 original level metadata records, all 51 original variant objects, all 51 original draft items (in their original order), all 321 legacy reference placements and uncovered_subtopics are unchanged.
- `./qf.sh check map chemistry_1_classification_of_elements_and_periodicity_in_pr`: **0 problems**, 20/20 subtopics, 70 variants.
- `./qf.sh check level chemistry_1_classification_of_elements_and_periodicity_in_pr all`: **70/70 pass** across all 19 levels, including all 11 levels with additions.
- Reviewed every new key, the assertion/reason explanation links, ionic electron counts, the signs of electron-gain comparisons, and uniqueness of the incorrect sequences. The Sc³⁺/Ar electron-count comparison was also checked by code.
- `./qf.sh figures chemistry_1_classification_of_elements_and_periodicity_in_pr`: **0 questions wait for a drawing**.
- `./qf.sh finalize chemistry_1_classification_of_elements_and_periodicity_in_pr`: **70 items; 0 fail after shuffling**.
- No git, blind pack, render, export or loading commands were run. Existing blind/export/auto coverage artifacts were not regenerated; they describe the earlier bank, while bank.json and the checked items contain this extension. No requested work remains and no factory issue was encountered in this extension. Independent blind solving remains a later program-controlled step.

### D2.4 review fix

- Made the configuration-to-element mapping explicit in the explanation and worked solution so it remains correct after option shuffling.
- `./qf.sh check level chemistry_1_classification_of_elements_and_periodicity_in_pr D2`: 4/4 pass; `./qf.sh finalize chemistry_1_classification_of_elements_and_periodicity_in_pr`: 70 items, 0 fail after shuffling. No factory issues.

### Exam-style review fixes — 2026-11-14

- Rewrote A2.4, C3.2, D1.1, B1.2, F1.2 and B3.1 using the supplied exam profile and references. Removed configuration giveaways; used compact ionization/shielding orders, F/Cl/Br/I in an explicitly directed electron-gain sequence, and a historical matching table. B1.2 now distinguishes bonded and nonbonded radii before calculating their difference, with an updated numerical solver plan. Updated all affected solutions and distractor explanations.
- Preserved variant IDs, skills, difficulties, question natures and chunk IDs; verified that every other draft item in these files is unchanged. The first F1.2 check requested a shorter stem; the matching table was condensed and rechecked successfully.
- Required level checks pass: A2 8/8, C3 3/3, D1 4/4, B1 4/4, F1 3/3 and B3 3/3. Finalization: **70 items; 0 fail after shuffling**. No outstanding fixes, disputes or factory issues. No git, blind pack, render or export commands were run.

## Set 2

Drafted one item for each of the 70 variants, using concise exam-style wording, standard IUPAC terminology, plausible distractors, and the supplied benchmark feedback. Kept the map and set 1 unchanged. For tightly constrained forms (including the exceptional empty-s configuration and symbol decoding), preserved the mapped form even where this limits how far the situation can change. Numerical plans use the relevant chemical electron counts and shell capacities where needed.

All 19 levels were checked: 69 of 70 set 2 items pass. E1.2 remains in the draft but is rejected by the earlier-set number check: the required match format uses labels 1, 2, 3, 4 in both sets, and the checker treats those labels as repeated question numbers despite different oxides and pairings. Did not add artificial numbers or alter the required match format to bypass the check. This is a factory issue needing a checker fix or an authorized change to the matching format; recheck E1 and finalize after resolution. Figures reported 0 waiting. Finalize reported 0 failures for the 139 accepted items; this excludes the rejected set 2 item. No blind pack, render, or export was run.

- Corrected B2.3 set 2 electron counts and shell comparison in the explanation, solution, and Rb⁺ distractor. B2 set 2 check passed (7/7); finalization passed (139 items, 0 failures). No outstanding issues from this fix.

### Set 2 exam-style review fixes — 2026-11-14

- Rewrote B1.2-s2, A2.4-s2, C2.1-s2, E2.3-s2 and F1.2-s2 against the supplied profile and reference forms. B1.2 now infers a covalent radius from homonuclear and heteronuclear bond lengths, with a matching solver plan; A2.4 requires recalling actual configurations; C2.1 tests penetration and shielding with plausible misconceptions; E2.3 distinguishes covalency from oxidation state in [AlF₆]³⁻; F1.2 matches four concrete historical observations.
- Updated explanations, solutions and distractors. Preserved variant IDs, skills, difficulties, natures and chunk IDs; snapshot comparison confirms every other item in the five draft files is unchanged. No figures or disputes were needed.
- Initial checks rejected A2.4's similarity to set 1 and counted F1.2's matching labels as repeated numerical data. Recast A2.4 around singly occupied 4d/5s orbitals and F1.2 around concrete examples, including the seven-position Li–Na separation in Newlands' arrangement. No checker was changed.
- Required set-2 checks pass: B1 4/4, A2 8/8, C2 3/3, E2 4/4 and F1 3/3. Finalization: **139 items; 0 fail after shuffling**. The previously documented, unrelated E1.2-s2 rejection remains outside this fix's scope. No requested fixes remain; no git, blind pack, render or export commands were run.

### Set 2 completion

- Continued from the prior session's checks: retained the four-class oxide matching skill in E1.2, but used an ordered set of oxides matched to named classes, with the same distinct oxides and plausible swapped assignments. This removes the repeated numbered matching labels that the earlier-set check interpreted as repeated data. Corrected E1.4's stale solution prompt to match its assertion.
- All 19 set-2 levels pass (70/70 questions). Figures: 0 questions wait. Finalize: 140 items, 0 fail after shuffling. No new figure tools were needed. The prior E1.2 check issue is resolved for this draft; the checker was not changed. No git, blind pack, render or export was run.
