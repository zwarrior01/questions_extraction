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
