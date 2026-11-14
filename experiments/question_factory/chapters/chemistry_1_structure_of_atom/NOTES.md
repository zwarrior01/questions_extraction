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

## Exam coverage extension — 2026-11-14

- Unattended decisions: followed the current request to extend standard exam coverage beyond the supplied passages where necessary. This supersedes the earlier decision to exclude lifetime estimates and mean-radius calculations. Every new variant has `extension: "exam"`; descriptions explicitly say “beyond the textbook passages” for the four extensions needing that qualification: photodissociation energy sharing, Sommerfeld history, lifetime–energy estimates and quantum mean radius.
- Added 19 variants with one original set-1 MCQ each, bringing the chapter to 6 models, 19 levels and 76 questions. Preserved all original model and level metadata, all 57 original variant objects, and all 57 original draft items and their order. Existing levels accept the extra forms without renumbering. Added only D3, because lifetime–energy estimates are a distinct skill from position–momentum bounds; D3.1 is its sole anchor.

| New variants | Question forms added and reason |
| --- | --- |
| A1.4, A1.5 | Single-photon energy from wavelength, and frequency-to-wavelength conversion. Existing comparison, wavenumber and photon-rate variants did not directly test these operations. |
| A2.5 | Symbolic photoelectric kinetic energy from photon energy and work function; distinct from threshold and intensity questions. |
| A3.3 | Subtract molecular dissociation energy from absorbed photon energy, then share the remainder between identical atoms. The molecule starts at rest and photon momentum is explicitly neglected, making equal sharing valid. This is a radiation-energy application; no bond-energy trend or molecular-structure question is introduced. |
| B1.5 | Invert the hydrogenic orbital energy to identify the principal shell, rather than calculate ionisation energy from a supplied shell. |
| B3.4, B3.5 | Compare absorption energy gaps and order adjacent Bohr shell spacings. These are different comparisons from matching equal transition energies or comparing spectral series limits. |
| B4.3, B4.4 | Recognise absorption during upward excitation, and identify the ground state as having no lower state for emission. These distinguish transitions from the existing stationary-state question. |
| B4.5 | Sommerfeld’s historical introduction of elliptical orbits, without importing relativistic orbit calculations. |
| D3.1 | Lifetime–energy uncertainty estimate. The stem explicitly specifies ΔEτ ≥ ℏ/2, avoiding an unstated prefactor convention and confusion with a full natural linewidth on the scale ℏ/τ. |
| E1.5, E1.6, E1.7 | Physical meanings of the four quantum numbers; reading n and l from an f label; finding the first shell that admits g. These were previously only adjacent to allowed-set questions. |
| E1.8, E1.9 | Count spatial orientations from l, and electrons in the fourth principal shell. Distinguish 2l + 1 orbitals and n² orbitals from capacities with two spin states. |
| E2.5 | Typical four-lobed real d orbitals and the dz² exception, rather than only orbital orientation or node counting. |
| E2.6 | Quantum mean radial distance of a specified hydrogenic orbital. Supply the extra expectation-value relation in the stem; do not require memorised undergraduate integration or substitute a Bohr radius for an expectation value. |
| F2.5 | Electron, proton and neutron counts in a divalent cation, rather than identifying an isoelectronic partner or nuclide relationship. |

- Grouped the many differently worded generic benchmark/test/synthetic/dummy categories together as unusable placeholders. The Advanced “derive eigenfunction properties, transition probability, or relativistic correction” rows provide neither a defined observable nor the data or Hamiltonian needed to solve anything. Their repeated numerical options do not make them concrete questions. Skipped those categories instead of inventing relativistic corrections, matrix elements or transition rates. The specific, solvable mean-radius reference is treated separately by E2.6.
- Skipped “lowest ionization enthalpy from configurations”: this is a periodic-properties comparison, and the supplied Aakash row also contains a suspect excited/incorrect configuration. Skipped “most oxidation states from outer configuration”: that belongs to transition-element/redox chemistry. Neither is used to enlarge this chapter’s question bank. The historical Sommerfeld item remains in scope as atomic-model history.
- New variants cite their actual usable source-form identifiers. Updated the corresponding `reference_map` placements to the precise new forms, preserving one placement per reference and all 451 identifiers. Original variants’ `refs` lists remain untouched as required by the preservation instruction; their old administrative references should not be read as the updated authoritative placement. No source wording or numerical question was copied, and no supplied exam-year label was authenticated by this work.
- Checked the extra hydrogenic mean-radius relation against MIT’s teaching notes: https://www.ocw.mit.edu/courses/5-61-physical-chemistry-fall-2017/b60ff731b52c100d86dbf7647ce99985_MIT5_61F17_lec20.pdf . For the lifetime/linewidth distinction, consulted the University of Texas treatment: https://farside.ph.utexas.edu/teaching/qmech/lectures/node122.html . The supplied textbook passages do not teach either extension, so both stems state the additional relation explicitly.
- `extend_exam.py` records the appended forms and questions. All nine new scalar numerical items are calculated and keyed by the wordless solver; `extension_numerical_checks.json` retains its reports. Concept questions use short direct MCQs, with one negative stem and no assertion-reason or matching additions, following refs/PROFILE.md. No new question requires a drawing.
- Validation: `./qf.sh check map chemistry_1_structure_of_atom` reports 0 problems and all 30 subtopics covered; `./qf.sh check level chemistry_1_structure_of_atom all` passes all 76 questions in all 19 levels; `./qf.sh figures chemistry_1_structure_of_atom` reports 0 questions waiting; `./qf.sh finalize chemistry_1_structure_of_atom` reports 76 items and 0 fail after shuffling. Key positions are 24, 15, 23 and 14 respectively. Preservation checks and current totals are recorded in `extension_audit.json`.
- No git commands, blind pack, chapter render, export, database load or publication were run. Existing reference provenance problems remain as documented above. No new factory issue or authoring blocker was found; later blind review remains the caller’s separate stage.

## Reviewer fix — A1.5 (2026-11-14)

- Replaced the programming-style wavelength option `4e+03 nm` with textbook notation `4 × 10³ nm`. Confirmed the draft explanation and worked solution already use lowercase λ throughout; preserved the numerical values, solver plan and key.
- `./qf.sh check level chemistry_1_structure_of_atom A1`: 5 of 5 pass. `./qf.sh finalize chemistry_1_structure_of_atom`: 76 items, 0 fail after shuffling. No remaining issue for this fix; no git, blind pack, render or export run.

## Reviewer realism fixes — 2026-11-14

- Rewrote A1.2, B1.3, B1.4, D2.2, B4.1, E4.4, E5.2, F1.2 and F2.4 in the eight named drafts, preserving their variants, skills, natures and difficulties. Used the supplied exam profile and reference forms; shortened wording, replaced reduced-Planck-constant notation, improved distractors and displayed integer counts as integers. Updated explanations and worked solutions throughout.
- B1.4 now requires identifying the Bohr orbit from a radius ratio before applying angular-momentum quantisation. F1.2 derives charge from an experimental charge change and asks for the mass inferred from the supplied measurements; recalling the accepted electron mass does not answer it. Its numerical data, options and solver plan were updated. E4.4 and E5.2 plans match their revised stems; the argon electron count is implicit knowledge.
- Required checks pass for A1 (5/5), B1 (5/5), D2 (2/2), B4 (5/5), E4 (4/4), E5 (3/3), F1 (3/3) and F2 (5/5). Finalize: 76 items, 0 fail after shuffling. No disputes or new factory issues; no remaining work for these fixes. No git, blind pack, render or export run.

## Set 2 — 2026-11-14

- Added one question per variant across all 19 levels (76 new questions), with new situations, data and distractors where the fixed form permits. Used concise exam-style stems, integer counts, bare orbital labels, SI constants for conversion questions and plausible calculation traps in response to the benchmark. For the fixed recall forms such as the first shell admitting g and the capacity of n = 4, the answer is necessarily unchanged; the framing and distractors differ.
- Each set 2 level check passes. The existing graph and table tools cover the new figures; `./qf.sh figures chemistry_1_structure_of_atom` reports 0 questions waiting. `./qf.sh finalize chemistry_1_structure_of_atom` reports 152 items and 0 fail after shuffling.
- No new factory issue identified. Independent blind solving remains a separate later stage. No git, blind pack, render or export was run.

- Reviewed blind disagreements B2.1-s2 and E3.1-s2; both keys follow the stated series and energy-order rules, so recorded disputes. No question edits were needed.

## Reviewer fix — E5.1-s2 (2026-11-14)

- Clarified the ion-by-ion d-electron counts in the explanation and worked solution; Mn²⁺ remains the ion with the most unpaired electrons.
- The E5 set 2 check passes (3/3), and finalization reports 152 items with 0 failures. No remaining issue or new factory issue.

## Set 2 realism fixes — 2026-11-14

- Rewrote B4.1-s2, E5.3-s2, F1.2-s2, D3.1-s2 and F2.2-s2 using the supplied exam profile and reference forms, preserving each variant, skill, nature and difficulty. Updated their distractors, explanations and worked solutions.
- B4.1 now combines centripetal acceleration with stationary-state energy; E5.3 uses Aufbau terminology and competing subshell-stability explanations; F2.2 compares familiar ions using “isoelectronic”. F1.2 requires the mass inferred from measured charge data, with the accepted mass as a distractor. D3.1 leaves the uncertainty relation implicit as requested, uses standard h and gives units on every option. Both numerical plans were updated and solved by the wordless solver.
- Required set-2 checks pass: B4 5/5, E5 3/3, F1 3/3, D3 1/1, F2 5/5. Finalization: 152 items, 0 fail after shuffling. No disputes, new factory issues or remaining work for these fixes. No git, blind pack, render or export run.
