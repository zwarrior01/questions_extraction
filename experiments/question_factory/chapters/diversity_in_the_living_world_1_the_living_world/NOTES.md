# The Living World — factory writing notes

Completed steps 1–6 on 14 November 2026 for `diversity_in_the_living_world_1_the_living_world`.

## Work completed

- Read CODEX_FACTORY.md and FIGKIT.md completely, started the chapter, and read the supplied chapter/digest, all six owner reference sources, PROFILE.md, SOURCES.md, and each generated level prompt. QF_SOURCES was unset.
- Built five models following the owner's A–E model guide: characteristics of life; nomenclature/systematics; hierarchy/species; NCERT organism profiles; taxonomic aids. The digest's separate owner grouping is null; the reference model guide supplies the practical grouping.
- The map has 18 levels and 55 variants, one anchor per level, and covers all nine syllabus subtopics. Every one of the 252 numbered reference questions occurs exactly once in reference_map and in the corresponding variant's refs. Repeated items in the supplied AIPMT extraction remain separately mapped, rather than being silently discarded. The unnumbered model guide informs the five models; it is not counted as five additional questions.
- Wrote one original four-option MCQ per variant, with a worked explanation, structured solution, and a specific explanation for each wrong option. Read through every key, option set, explanation and misconception. Reworked an initially repetitive sterility question and a sequence question whose wording gave away the sequence endpoints.
- Numerical keys are selected by the wordless solver from explicit counting equations, not mental arithmetic. C1.2 uses the seven principal ranks and excludes the two endpoints; D3.1 counts the listed binomials after removing repeated generic-name occurrences. The biological counting inputs were checked against the hierarchy and the names in the stem. Both plans are retained in the drafts and survive factory shuffling.
- Style: median stem length 14 words; 46 concept questions, four assertion–reason questions (7.3%), two statement questions (3.6%), one matching question (1.8%), and two numerical counting questions (3.6%). Five explicit negative questions (9.1%). Difficulty mix: six at 1, 39 at 2, ten at 3. The supplied biology references do not justify artificial JEE Advanced difficulty 4–5 variants. All questions have four options as the factory requires, including the source's answer-only/counting forms adapted to MCQs.
- All items are posed fully in text. These are biological facts, comparisons, short rank sequences and identification choices; none requires a spatial, anatomical or graphical drawing. No tool request was created, and no figure-library changes were needed.

## Scope decisions and reference cautions

The chapter DOES contain textbook passages, including the 2026–27 taxonomy table. Those passages are the main factual basis. The supplied passages omit much of the older NCERT discussion of defining life processes and taxonomic aids, although these dominate parts of the owner's references. Those variants use the supplied reference/model guide and standard Class 11 NCERT/Exemplar material. Chunk links for these topics indicate the nearest available introductory/taxonomic context, not a claim that the missing detailed passage is present. A3.3 (Monera nutritional diversity) is an explicitly marked adjacent-chapter carryover, retained solely because aakash:74 must be represented.

The owner references already contain all required question kinds. No additional web question collection was needed. Limited web lookups checked existing specialist facts and identified misleading reference claims; they did not supply copied question text.

- Retained the textbook's traditional ICBN abbreviation, Polymoniales, Primata and class/division names. Questions about these classifications explicitly invoke NCERT or the textbook. They do not assert that these are the universal current classifications.
- The 1.7–1.8 million figure is explicitly the chapter's quoted known-species estimate, not a current worldwide census.
- Some owner reference year labels and reconstructed wordings are not independently authenticated exam provenance; they are coverage/style evidence, not authoritative keys. In particular, the repeated AIPMT blocks and curated anchors are not presented as freshly verified official papers.
- Coma is not equated with brain death. The coma-related references map to the awareness distinction; A4.2 tests self-awareness versus stimulus response without making a diagnosis or universal claims about non-human self-awareness.
- An isolated enzyme reaction is distinguished from a complete living organism, avoiding the reference's philosophically confusing “neither living nor non-living” wording.
- E1.1 asks about the fields explicitly listed by NCERT. Its solution explains that whole-plant height can still be recorded in actual herbarium field notes. Kew's collection guidance explicitly permits recording height: [Kew seed collecting manual, Annex 8](https://www.kew.org/sites/default/files/UK%20national%20tree%20seed%20project.pdf).
- E1.2 uses an approximate Exemplar sheet size; actual institutions need not all use identical sheets. The Exemplar size is supported by the [IIT Kanpur SATHEE NCERT Exemplar extract](https://sathee.iitk.ac.in/bn/sathee-neet/ncert-books/neet-ncert-exemplar/ncert_b11_exemplar/the_living_world/). The English URL returned 403, while the indexed translated extract exposed the relevant Exemplar text.
- E1.4 treats mercuric chloride as historical pest protection, not a drying agent or a current laboratory instruction. See [Society for the Preservation of Natural History Collections: biocides](https://spnhc.org/biocides/) and [Western Australian Herbarium collection guide](https://herbarium.dbca.wa.gov.au/PERTH%20Research%20Collection%20User%20Guide.pdf).
- Tautonym restrictions and suffixes were checked against the botanical code: [Article 23](https://www.iapt-taxon.org/melbourne/main.php?page=art23), [rank suffixes](https://www.iapt-taxon.org/nomen/pages/main/art_37.html). Priority is scoped to the ordinary legitimate-name case and acknowledges exceptions: [Article 14](https://www.iapt-taxon.org/melbourne/main.php?page=art14).
- Species resemblance alone does not prove unrestricted interbreeding. The species questions distinguish morphology, reproductive isolation, sibling species and the limitations of sexual-interbreeding tests for asexual organisms.

## Final validation

- `./qf.sh check map diversity_in_the_living_world_1_the_living_world`: **0 problems**; 9/9 subtopics, 252 references mapped.
- `./qf.sh check level diversity_in_the_living_world_1_the_living_world all`: **55/55 pass across 18/18 levels**.
- `./qf.sh figures diversity_in_the_living_world_1_the_living_world`: **0 questions wait for a drawing**.
- `./qf.sh finalize diversity_in_the_living_world_1_the_living_world`: **55 items; 0 fail after shuffling**. Final key positions: 1: 9, 2: 21, 3: 10, 4: 15. Factory shuffling was retained unchanged.
- Status confirms bank_n 55, levels_pass 18, figs_waiting 0, blind 0, export false. Checked that each finalized row retains four options and three distractor explanations.

No git commands, blind packing, rendering, exporting, promotion or loading were run. The launcher owns the later steps. There is no required writing work left before its blind-review step.

## Factory issues / remaining uncertainty

No unresolved factory failures and no factory, solver, figkit or book-pack changes. The system `python3` lacks sympy; the factory's existing `.venv/bin/python` contains it and successfully ran the two counting plans. Initial chunk-link mistakes were corrected using the digest's eligible chunks; this was an authoring correction, not a bypass of a check.

The principal review consideration is the scope difference between the current supplied textbook passages and the owner's older reference material, documented above. The content has been reviewed in this writing session; the launcher's independent blind solve remains pending by design.

## Realism fixes — 14 November 2026

Revised A1.3, A3.2, B2.3, C2.2 and C3.1 after reading the factory rules, exam profile, level prompts and relevant supplied references. Replaced the sand-dune cell-division claim with a valid accretion explanation; tested the NCERT living-reaction/organism distinction using isolated amylase; applied naming priority to publication dates with synonym-based options; used standard taxonomic distractors for sibling species; and simplified the hierarchy question to natural exam wording. Updated keys, explanations, distractor reasons and structured solutions as needed. Preserved each variant, nature, difficulty and chunk links; all other draft items are unchanged.

All five required level checks passed (3/3 each). Finalize passed: 55 items, 0 fail after shuffling. No disputes or unresolved factory issues. No git commands, blind pack, render or export were run.

## Set 2

Added one question per variant across all 18 levels, using concise exam-style stems, standard terminology and plausible distractors in response to the benchmark. For the fixed herbarium-sheet fact, tested its approximate proportions instead of repeating the earlier dimensions question; used Roman numerals in the new matching question to distinguish its list from set 1. All level checks pass; figures reports 0 waiting and finalization reports 110 items, 0 failures. Blind solving and subsequent review remain for a separate session. No factory issues identified.

- Revised D3.3-s2 to use a true reason about binomial naming that does not explain the families' placement, removing the assertion–reason ambiguity. D3 set 2 check passed (3/3); finalize passed (110 items, 0 failures). No outstanding issues identified.

- Fixed A3.1-s2's duplicate distractor and its rationale. A3 set 2 check passes (3/3); finalize passes (110 items, 0 failures). No outstanding issues from this fix.

## Set 2 realism repairs — 14 November 2026

Rewrote D3.2-s2, D3.3-s2, D2.3-s2, E1.1-s2, E1.2-s2, E1.3-s2, E2.1-s2 and E2.3-s2 using the exam profile, relevant level prompts and supplied references. Replaced genus–epithet distractors with genuine genera; linked both assertion–reason statements to order-level floral classification; compared mango and wheat through shared division and distinct classes; used a negative herbarium-label stem scoped to NCERT’s listed entries; restored precise sheet dimensions in inches; and used plausible preparation stages, living collections and conservation measures as distractors. Updated keys, explanations, distractor reasons and structured solutions while preserving variants, skills, natures, difficulties and chunk links.

E1.2 gives the approximate standard width and asks for the recalled standard length. Its solver plan encodes the conventional length as a known constant; this remains a dimension-recall question, with no invented calculation. The initial numeric-options plan requirement was resolved by supplying that plan.

Required set 2 checks passed: D3 3/3, D2 3/3, E1 4/4 and E2 4/4. Finalize passed: 110 items, 0 fail after shuffling. No disputes, outstanding fixes or unresolved factory issues. No git commands, blind pack, render or export were run.
