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
