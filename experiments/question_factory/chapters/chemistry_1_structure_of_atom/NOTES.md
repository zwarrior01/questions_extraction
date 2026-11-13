# Structure of Atom — factory notes

## Decisions and sources

- Unattended authoring; no git commands, blind pack, chapter render, export, load or publication are authorised in this session.
- Read CODEX_FACTORY.md, FIGKIT.md and figkit REVIEW.md. Start imported six owner sources and the exam profile. Real NCERT textbook passages ARE present; use them, the syllabus and the usable reference forms.
- Preserve owner Models A–E from the taxonomy; add Model F for subatomic particles and early models. The separate owner_grouping input is null, so taxonomy links are recorded as descriptive owner_code values.
- Map: 6 models, 18 levels, 57 variants, all 30 subtopics covered. Each of the 450 imported reference identifiers has exactly one placement, plus one supplementary Exemplar gap reference.
- The reference collection needs owner attention: Main entries 6–130, NEET entries 6–65 and Advanced entries 4–65 are generic generated benchmark placeholders, not identifiable PYQs (247 rows total). They contain no unique solvable question. Their map placements are explicitly administrative and must not be interpreted as verified exam coverage. Some actual-looking rows have spreadsheet-date-corrupted options. See reference_audit.json and reference_map notes. Source year/shift labels have not been authenticated.
- Map placeholders to the nearest in-scope skill with explicit notes; do not invent relativistic corrections, eigenfunction integration or transition probabilities to make the placeholders appear valid.
- Keep uncertainty work to position/momentum and velocity bounds. Do not reproduce the dimensionally invalid equality of position and momentum uncertainties, an undefined kinetic-energy uncertainty, or unsupported lifetime-energy questions. Retain their closest valid skill with scope notes in the map.
- Thermal matter-wave and magnetic photoelectron extensions are retained from usable curated references; state the needed standard Class 11–12 auxiliary relation in the question. No relativistic treatment.
- Web search was limited to missing experimental discharge-ray question forms. The NCERT PDF timed out/reset and the IIT Kanpur SATHEE full page returned 403. A search result exposed NCERT Exemplar Q4's discharge-ray form; refs/exemplar_gap.txt stores a short question-type note, not a copied question. Source: https://sathee.iitk.ac.in/ncert-books/neet-ncert-exemplar/ncert_c11_exemplar/structure_of_atom/ . No extra question types inferred from inaccessible pages.
- Target the supplied profile's short stems and direct four-option MCQs, with occasional negative questions and no assertion-reason/matching quota. Numerical keys are calculated by the wordless solver; options and answers are then checked again by qf.

## Completed work

- Completed factory steps 1–6 for set 1: pattern_tree.json, all 18 draft files, checked items and the final 57-item bank.json.
- Each variant has one original four-option MCQ, a worked solution with 2–3 steps, a specific explanation for each distractor and textbook chunk links. All 16 scalar numerical questions have wordless plans, program-computed keys and explicit substitutions in their worked solutions. The solver also checks units, rounding and uniqueness of the numerical answers.
- Final mix: 16 numerical (28.1%), 38 concept, 2 graph and 1 figure questions; 2 negative stems (3.5%). Median stem length 23 words, maximum 31, compared with the supplied reference median 27. Difficulty counts: 3 at level 1, 21 at level 2, 22 at level 3, 10 at level 4 and 1 at level 5.
- Profile decision: use the supplied PROFILE.md as the target. It reports no assertion-reason items even though the Aakash D block contains that form; those underlying facts are mapped to direct concept questions. The profile's few answer-only questions are represented as MCQs, as the factory requires four options. Given the 247 placeholders, neither the profile nor the supplied exam-year labels should be treated as independently verified exam statistics.
- Three question figures use existing tools: a stopping-potential graph, a full probability-density curve plus a labelled 30-fold vertical enlargement, and a three-orbital occupancy table. The enlarged density view keeps the small outer maximum legible; the occupancy table avoids the interactive puzzle's extra empty shells. No new tool or library edits were needed.
- Inspected all three figures at 360 px and 720 px. All six final measurements have zero errors and zero warnings. Contact sheets and the completed REVIEW.md checklist are in figure_review/. This was individual figure inspection only, not the chapter render/export stage.
- authoring_audit.json records reference uniqueness, exact map-to-draft coverage, numerical-plan results, difficulty/form counts and figure measurements. reference_audit.json flags each imported reference. Local authoring scripts preserve the decisions and make the drafts reproducible.

## Final validation

- `./qf.sh check map chemistry_1_structure_of_atom`: 0 problems, all 30 subtopics covered, 451 reference identifiers placed exactly once (450 imported plus the Exemplar gap note).
- `./qf.sh check level chemistry_1_structure_of_atom all`: all 57 questions pass in all 18 levels.
- `./qf.sh figures chemistry_1_structure_of_atom`: 0 questions wait for a drawing.
- `./qf.sh finalize chemistry_1_structure_of_atom`: 57 items; 0 fail after shuffling. Key positions: 22 at position 1, 11 at position 2, 15 at position 3 and 9 at position 4; these are the factory's deterministic shuffles.
- Final status confirms 18/18 levels pass, bank_n = 57 and figs_waiting = 0.
- No git commands, blind pack, chapter render, export or database load were run. The calling program owns the later stages.

## Remaining uncertainty

No authoring blocker remains. Independent blind solving is still required in its separate session. The principal unresolved issue is reference quality/provenance: 247 placeholder rows and some corrupted options, with unauthenticated year labels. The explicitly scope-limited mappings do not claim to recreate missing or invalid PYQs. The authored questions use valid NCERT/standard school-level relations rather than the defective reference constraints.

## Factory issues

- No factory, figkit, solver or textbook-pack code changed.
- The source data issues above are intake/reference issues. All source rows were retained and flagged; no checker was disabled or modified.
- The generic numerical-option heuristic initially interpreted an orbital sequence beginning with “4p” as scalar numerical answers. The final orbital-order options use explicit energy expressions E(4p), E(5s), etc., making the quantities being compared clear. Every final scalar numerical item carries a plan.
- The stock figkit browser harness omits elements.json initialisation and figures.css. This produced a browser-only chemistry-data error and missing graph strokes during initial inspection, although the Node factory figure validator passed. The chapter-local inspect_figures.py loads the existing stylesheet and initialises the existing element data before applying unchanged figkit measurements. See figure_review/REVIEW.md for the evidence and the final clean results.

## Reviewer fix — A2.4 (2026-11-14)

- Added explicit ink horizontal and vertical axis lines to A2.4's graph items, extending to the existing arrowheads. The metal line meets the horizontal axis at νₓ; question, options, key and solution remain unchanged.
- Inspected the individual figure at 360 px and 720 px with CSS axis strokes deliberately disabled: continuous axes, connected arrowheads and clear intercept; zero measurement problems at both widths.
- `./qf.sh check level chemistry_1_structure_of_atom A2`: 4 of 4 pass. `./qf.sh finalize chemistry_1_structure_of_atom`: 57 items, 0 fail after shuffling. No remaining issue for this fix; no git, blind pack, chapter render or export run.
