# Equilibrium — authoring notes

## Scope and decisions

- Worked unattended through factory steps 1–6 for `chemistry_1_equilibrium`. No git commands, blind pack, render, export, promotion, or database operations were run.
- Read `CODEX_FACTORY.md`, `FIGKIT.md` and `REVIEW.md`; started the chapter, used the imported owner references and `PROFILE.md`, and retained the five models A–E from the owner's model guide. The structured owner grouping is null, so the guide provides the grouping instead.
- The chapter **does have textbook passages**: 162 imported chunks. The bank uses the syllabus, those passages, the supplied reference skills and standard Class 11 NCERT chemistry. The empty chunk list under section 6.11.5 is supplemented by the standard conjugate relation KaKb = Kw and adjacent ionization passages. No external search was needed: the specified owner questions already contain the kinds selected for the map.
- Completed 60 variants in 21 levels, covering all 34 syllabus subtopics with no exclusions. Wrote one original four-option MCQ per variant, with a worked solution, a plan of attack, a common mistake, a takeaway and a reason for each wrong option.
- Eleven questions have numerical options (18.3%, close to the profile's 18%). One is a four-statement item; two are asked negatively. No assertion–reason or match items were added, following the profile. The Aakash assertion–reason entries are mapped by their underlying chemical skill, rather than reproduced as that presentation form. Formula and mixture-selection questions keep their exam-style forms.
- Difficulty ranges from 1 to 5. Harder material includes post-dose buffers, amphiprotic and protonated-salt balances, unlike-stoichiometry precipitation thresholds, and two saturated salts coupled to complex formation. All needed extra species and constants in the integrated challenge are specified in the stem.
- All selected items are complete as text and chemical formulas. None needs a diagram to define its situation; there are no pending figure-tool requests.
- Numerical answers are computed from explicit wordless solver plans, never selected by mental arithmetic. Concentration-based Ka, Kb, Kc, Kp and Ksp use the usual NCERT concentration/pressure convention where applicable; Gibbs-energy questions explicitly use dimensionless thermodynamic K. Hypothetical salts and ions are used when assigning original numerical data.

## Reference quality and limits

- Every one of the 548 numbered supplied entries appears exactly once in `reference_map`; `reference_audit.json` records its placement and whether it specifies an actual question. There are **259 specified entries and 289 repeated unsolvable placeholders**: Main 4–150, Advanced 4–75 and NEET 6–75. Earlier progress estimates were corrected by this complete enumeration.
- A placeholder supplies no defined chemical system or usable data. Its map note explicitly labels its placement administrative, with **no coverage or difficulty claim**. It is not treated as an authentic PYQ, copied into a draft, or used to inflate the difficulty mix. The supplied exam/year labels have not been independently authenticated.
- Some specified entries are also defective. Examples: Aakash 91 lacks the actual mixture table; curated anchor 9 has potentially overlapping thermodynamic statements; anchor 14 describes carbonate formation as gas condensation; anchor 26 applies a questionable pH approximation to glycine hydrochloride. The original protonated-amino-acid item instead gives charge states and asks for the exact balance including chloride and water.
- The imported basic-buffer passage associated with chunk `7828350d-e2a6-58e0-801c-58e5304dec0f` reverses the base/conjugate-acid ratio after converting pOH to pH. The draft derives the correct expression from Kb: pH = pKw − pKb + log([B]/[BH⁺]). No source or factory file was changed.
- The profile's 0% assertion–reason count does not describe the visibly present Aakash assertion–reason section. Followed the explicit profile mix while preserving those entries' underlying skills in the reference map.

## Validation and factory issues

- Map check: 0 problems, 34/34 subtopics, 548 entries accounted for.
- Final level check: **60/60 questions pass in all 21 levels**.
- Figure check: **0 questions wait for a drawing**. No figure tool was needed or created.
- Finalize: **60 items; 0 fail after shuffling**. Final key distribution is 18, 14, 16, 12 across positions 1–4.
- The chapter-local scientific audit passes **15 additional symbolic/numerical checks**, including exact amino-acid charge balance, dilute-acid water contribution, buffer neutralization, precipitation thresholds and the coupled salt/complex cubic. Results are in `scientific_review.json`. This is an author review with visible keys, not an independent blind solve.
- Actual stem median is 25.5 words, with non-statement stems at most 36 words, within the supplied reference style. Difficulty counts are 3 at difficulty 1, 19 at 2, 32 at 3, 5 at 4 and 1 at 5. Each authored key position occurs 15 times before final shuffling.
- The first level check classified a set of mixture-selection options starting with a volume as numerical answer options. Rewrote those options in their natural chemical-mixture form, with species names first. The solutions still explicitly calculate the neutralization amounts; the question asks for a mixture, not a scalar answer. The factory itself was not modified.
- No other factory defect has been identified so far.

## Handoff

The runner owns subsequent blind packing, independent solving, rendering, exporting and commits. Authoring helpers in `auto/` contain map and question definitions without any API/model calls; they are not factory modifications. The reviewed `drafts/` and finalized `bank.json` are the handoff artifacts.

## Completion review, 2026-11-30

- Resumed from the existing started chapter, map and drafts. The initial bank still contained 56 questions and only 20 of the 21 current levels had been checked into items. Continued from that stage; did not restart or overwrite the imported references.
- Reviewed all 60 stems, options, keys, worked solutions and distractor explanations. Corrected A1.4: a one-to-one interconversion cannot support arbitrarily different molar masses, so two original options could coincide under mass conservation. It now explicitly uses isomers with a shared molar mass and four distinct expressions. Updated its map form and authoring helper accordingly.
- Corrected the D3.3 distractor explanation: the expression (14 − pKa − log c)/2 is pOH for the basic salt, not an acidic-salt pH expression.
- Updated stale scientific-audit equations to the actual current A3.2 dimer dissociation and A3.4 conserved-total gas reaction, and synchronized the corresponding authoring definitions with the reviewed drafts.
- Retained the supplied reference coverage instead of searching for additional question kinds: the specified owner/Aakash entries already cover the chosen syllabus and exam forms. Reference authenticity and the repeated placeholders remain the source limitations described above; no new external authenticity claim is made.
- Corrected the old notes' counts of 56 questions, 20 levels and 10 numerical questions. Current final counts are 60, 21 and 11 respectively.
- Factory issues: no unresolved checker failure. The supplied profile and reference-quality limitations are input issues, not changes made to the factory. All edits remain within the permitted chapter directory.
- Nothing remains for factory steps 1–6. Independent blind solving and subsequent production steps remain with the runner, as requested. No blind pack, render, export or git operation was run.

## Blind disagreement review, 2026-11-30

- Reviewed blind disagreements A1.2 and A2.4. Both existing keys are correct from the stated equilibrium conditions, so the questions remain unchanged; explanations are recorded in `auto/disputes.json`.
- Ran the requested A1 and A2 level checks and finalized the chapter. No blind pack, render, export or git operation was run.

## Reviewer fix, 2026-11-30

- Changed C3.2's “monobasic base” to “monoprotic base” to avoid the acid basicity/base acidity terminology error; retained the correct equilibrium relation and key.
- Ran the C3 level check and finalized the chapter. No blind pack, render, export or git operation was run.

## Missing exam forms extension, 2026-11-30

- Read `CODEX_FACTORY.md`, the map and affected level prompts, the supplied textbook chunks, and the concrete owner/Aakash references with `refs/PROFILE.md`. Worked unattended and made the decisions below without asking for clarification. No external source was needed for these standard equilibrium forms.
- The reported 307 unmatched entries comprise 18 concrete question kinds and 289 unusable synthetic/benchmark placeholders. Added **16 exam variants**, merging the mass-concentration and molar-concentration strong-base calculations into one form, and the two-acid and three-acid mixtures into one ion-amount balance form. Skipped all placeholder kinds: they supply no chemical system or data and cannot justify exam variants. Their pre-existing administrative reference placements remain historical placeholders, with no new coverage claim.
- Kept the gas-comparison kind in this chapter because it specifically tests gaseous **active mass**, using moles per common volume in the equilibrium law. It is not a standalone gas-law extension. No other concrete listed kind required exclusion as belonging to another chapter.

New variants, all with `"extension": "exam"`, use the next available codes in their existing levels:

| Variant | New exam form and reason |
| --- | --- |
| A1.5 | Compare gaseous active masses from mass and molar mass in a common vessel; distinct from reversible-rate ratios. |
| A2.5 | Distinguish concentration-dependent Qc from concentration-independent Kc at fixed temperature. |
| B1.3 | Predict the reverse shift after product addition, with K unchanged. |
| B1.4 | Recognize that adding an existing pure solid does not change its activity or disturb phase equilibrium. |
| C1.4 | Explain solvent leveling of strong acids through their common aqueous acid H₃O⁺. |
| C2.4 | Calculate strong-monoprotic-acid pH directly from molarity; includes the ideal 1 M case as a member of the form. |
| C2.5 | Classify zero-pH solutions without confusing a zero logarithm with zero acidity. |
| C2.6 | Calculate strong-base pH from molarity or mass per volume; set 1 uses the mass conversion. |
| C2.7 | Obtain pOH, rather than pH, from hydronium concentration. |
| C2.8 | Convert high pH and sample volume into a hydronium ion count. |
| C2.9 | Dilute a strong acid into a nonhydrolysing neutral salt solution without inventing neutralization. |
| C2.10 | Add hydronium amounts when mixing two or three strong acids; set 1 uses three equal-volume solutions. |
| C2.11 | Order pH across strong acid, weak acid, neutral salt and strong base solutions. |
| C2.12 | Convert a pH difference to a hydronium concentration ratio; no claim about intrinsic acid strength follows. |
| C2.13 | Assess combined statements on pH, hydrolysis of neutralization products and temperature-dependent neutrality. |
| D2.5 | Identify the physiological carbonic acid–bicarbonate pair and its proton-consuming member. |

- Added the exact phrase **“beyond the textbook passages”** to the descriptions of C1.4 and D2.5: the passages support proton transfer, strong-acid ionization and buffers, but do not explicitly teach solvent-leveling terminology or identify the blood bicarbonate pair. Their questions use standard NCERT/exam chemistry. The other forms follow the supplied passages and their direct applications.
- Corrected the *interpretation* of the defective all-solid reference, without changing its text: Le Chatelier's principle is not universally inapplicable to solids. The new B1.4 tests the legitimate absence of a disturbance when an existing pure-solid amount changes at fixed temperature and pressure with both phases present. A sulfur phase-transition equilibrium provides an unambiguous all-solid example.
- Preserved every existing model and level, all **60 original variants**, and all **60 original draft items** exactly as JSON values. Appended one original set 1 item per new variant to A1, A2, B1, C1, C2 and D2. Existing per-variant reference lists were retained; relevant central `reference_map` placements and `reference_audit.json` were synchronized with the new forms. All 548 central reference IDs remain unique and accounted for.
- Followed the supplied exam presentation: concise four-option questions, seven new numerical items with explicit solver plans, one combined-statement item, and no assertion–reason or matching additions. The new gaps are disproportionately numerical, so the full bank now has **18 numerical questions out of 76**; no existing questions were rewritten to force the earlier profile percentage. None of the added questions needs a drawing.
- Validation: map **0 problems**, **76 variants**, **21 levels**, **34/34 subtopics**. Affected levels pass: A1 **5/5**, A2 **5/5**, B1 **4/4**, C1 **4/4**, C2 **13/13**, D2 **5/5**. Figures: **0 questions wait**. Finalize: **76 items, 0 fail after shuffling**. `exam_extension_review.json` records set 1 coverage, solver results and preservation checks; the older `scientific_review.json` remains the prior 60-item review.
- One initial C2 plan label exceeded the solver schema's length limit; shortened the label and reran the check successfully. Corrected a displayed halfway rounding result for the hydronium count to agree with its keyed three-significant-figure value. Solver `LAW_NEW` notices for uncatalogued chemistry law labels are informational; no factory/catalogue files were changed. **Factory issues: no unresolved check failure.**
- Completed the requested extension and checks. No git, blind pack, render or export commands were run. Subsequent independent review and commits remain with the runner.

## Blind disagreement review, 2026-11-30 (C2)

- Reviewed C2.11. Its key is correct: at equal concentration HClO₄ is the lowest-pH solution, weak propanoic acid remains below neutral KBr, and NaOH is basic. The blind choice reverses the clear acid/base ordering. Left the item unchanged and recorded the reasoning in `auto/disputes.json`.
- Ran the C2 level check and finalized the chapter. No blind pack, render, export or git command was run.

## Exam realism fixes, 2026-11-30

- Rewrote A1.3, C4.2, D3.1 and C2.5 in their named drafts, retaining their variant IDs, conceptual nature and difficulty. Shortened gas-solubility and salt-classification stems, removed answer cues and explanatory options, and classified zero pH without activity terminology.
- Replaced C4.2's coupled charge-balance polynomial with a first-ionization equilibrium for the protonated amino-acid salt. Supplied constants require retaining acid depletion and distinguish this preparation from the amphiprotic form; revised its solution and distractors accordingly.
- Validation: A1 5/5, C4 4/4, D3 3/3 and C2 13/13 pass. Finalize: 76 items, 0 fail after shuffling. Nothing remains for these fixes; no unresolved factory issues. No git, blind pack, render or export commands were run.

## Set 2 authoring, 2026-11-30

- Read the factory instructions, all 21 set 2 prompts, the map and the benchmark. Left the pattern map and every earlier set unchanged. Chose concise Indian-exam-style stems and real chemical systems where practical, following the benchmark's warnings about generic reactions, over-specified assumptions and worksheet-style options.
- Wrote one draft item for each of the 76 variants in `drafts/*-s2.json`. No item needs a figure. `./qf.sh figures chemistry_1_equilibrium` reports 0 questions waiting; `./qf.sh finalize chemistry_1_equilibrium` reports 129 items and 0 fail after shuffling.
- **Set 2 is not fully validated.** Several level checks still reject items for similarity to set 1 or numerical-plan/distractor issues. The 129-item finalize count includes only drafts accepted by successful level checks; it does not validate all 76 set 2 drafts. Continue fixing the rejected items and rerun their level checks before treating set 2 as complete. No blind pack, render, export or git command was run.

## Blind disagreement review, 2026-11-30 (A2, A4, B1, B3, E2)

- Corrected keys in set 2 for A2.5 (removing product lowers Qc while Kc is fixed), A4.1 (Qc < Kc drives the forward direction), and B3.3 (pressure favours melting and lowers ice's melting point).
- Rewrote B1.4's choices to include the unchanged phase equilibrium explicitly and keyed that response.
- Left E2.2 unchanged: equal Ksp alone does not establish a universal solubility ordering for salts with unlike stoichiometries. Recorded the rationale in `auto/disputes.json`.
- Ran the requested set 2 checks and finalized the chapter. No blind pack, render, export or git command was run.

- Set 2 reviewer fixes: corrected ambiguity, option rationales, and stems/options across A1–E3. Requested level checks were run; affected variants pass, while other variants in C2, C4, D2, and E3 report duplicate-question or quote errors. Finalization completed with 0 fail; no blind pack, render, or export run.
## Set 2 rationale alignment fixes, 2026-11-30

- Corrected feedback for A2.3, B3.1, C1.1, C1.2, C1.4, C4.1, C4.2, D2.1 and E3.1 against the actual draft option order; removed feedback attached to keyed answers. Changed B3.1's catalyst distractor to increasing temperature to eliminate a second correct answer.
- Required file checks exposed existing earlier-set similarity failures in C4.4, D2.2 and E3.3. Replaced those set 2 items with a diprotic acid in added HCl, a buffer prepared from solution volumes followed by alkali dosing, and residual calcium from measured pF. Updated their numerical plans, options and worked solutions; the solver caught a C4.4 exponent error and an E3.3 missing concentration unit, both corrected before acceptance.
- Validation: A2 5/5, B3 3/3, C1 4/4, C4 4/4, D2 5/5 and E3 3/3 pass with --set 2. Finalization: 137 items, 0 fail after shuffling. No unresolved factory issues for these changes. No git, blind pack, render or export commands were run.

## Set 2 exam realism rewrites, 2026-11-30

- Rewrote all 12 flagged items: B3.2, A4.1–A4.3, C1.2, C1.4, C4.2, C4.4, D3.3, D5.1, E2.3 and E3.3. Preserved variant IDs, natures and difficulties; replaced weak distractors and textbook jargon with chemical data, proton-transfer reasoning and standard exam phrasing. C4.2 now uses partial neutralisation of a protonated amino-acid salt and its first-ionization equilibrium rather than standalone charge-balance recognition. Updated keys, option feedback, worked solutions and numerical plans as needed.
- The required D3 check also exposed an existing earlier-set similarity failure in D3.2. Replaced it with an equivalent ammonium-salt pH calculation after mixing ammonia and HCl, retaining its variant and difficulty and updating its numerical plan.
- Validation: all 24 items in B3, A4, C1, C4, D3, D5, E2 and E3 pass their set 2 level checks. Finalization: 138 items, 0 fail after shuffling. No unresolved factory issues or remaining work for these fixes. No git, blind pack, render or export commands were run.

## Set 2 completion, 2026-11-30

- Resumed the incomplete set 2, regenerated and reviewed the prescribed prompt for each of the 21 levels, and completed one item per variant without changing the map or earlier sets. Reworked duplicate items in A3, C2, C3 and E1; numerical plans and option keys now agree with the questions.
- Applied the benchmark guidance by using concise Indian exam phrasing, concrete systems such as NH₃, PbSO₄, CaF₂/Ag₂CrO₄, and Feasible distractor mistakes; removed redundant assumptions and worksheet-style explanations. Where a standard form necessarily repeats, changed the chemical system, stoichiometry, values and/or what is asked.
- Validation: all **76/76 set 2 questions pass across 21/21 levels**. Figures: **0 questions wait**. Finalize: **152 items, 0 fail after shuffling**. No blind pack, render, export or git command was run. No unresolved factory issue.

## Blind disagreement fix, 2026-11-30 (C2.2-s2)

- Corrected C2.2-s2's key to basic (option 3): the given Kw makes neutral pH 6.70, below the solution pH of 6.8. Aligned distractor feedback and expanded the worked solution into two steps; retained the unambiguous stem and options.
- Validation: C2 --set 2 passes 13/13; finalize reports 152 items, 0 fail after shuffling. No unresolved factory issues. No git, blind pack, render or export commands were run.

## Reviewer fix, 2026-11-30 (C2.3-s2)

- Retained the 1.0 × 10⁻¹⁰ M HCl concentration and corrected the keyed pH range to between 6.99 and 7.00. Clarified the stem, corrected the low-pH distractor feedback, and expanded the solution using charge balance and water ionisation.
- Validation: C2 --set 2 passes 13/13; finalize reports 152 items, 0 fail after shuffling. No remaining work or factory issues for this fix. No git, blind pack, render or export commands were run.
