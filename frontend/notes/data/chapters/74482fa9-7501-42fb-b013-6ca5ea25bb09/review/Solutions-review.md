# Solutions — review report

Only Class 12 Solutions (`74482fa9-7501-42fb-b013-6ca5ea25bb09`) was authored. Work stops here for review.

[Read the notes](Solutions-notes.md) · [JSON notes](../) · [Phone screenshots](screenshots/)

7 topics, 15 subtopics, 155 blocks, 11 figures, 15 worked examples, 30 MCQs and 15 explain prompts. All notes use `class12-neet`. Every subtopic has exactly one final check containing two MCQs and a four-point explain key, at least one list/table, and two to four concepts. Figure tools and parameters match the read-only source dump exactly; every available part ID is explained and linked.

| Topic | Subtopics | Blocks | Figures | MCQs | Remaining automated problems |
| --- | --- | ---: | ---: | ---: | ---: |
| 1.1 Types of Solutions | Types of Solutions | 7 | 0 | 2 | 0 |
| 1.2 Expressing Concentration of Solutions | Expressing Concentration of Solutions | 22 | 0 | 2 | 0 |
| 1.3 Solubility | Solubility of a Solid in a Liquid; Solubility of a Gas in a Liquid | 22 | 2 | 4 | 0 |
| 1.4 Vapour Pressure of Liquid Solutions | Vapour Pressure of Liquid- Liquid Solutions; Raoult’s Law as a special case of Henry’s Law; Vapour Pressure of Solutions of Solids in Liquids | 24 | 3 | 6 | 1 |
| 1.5 Ideal and Non- ideal Solutions | Ideal Solutions; Non-ideal Solutions | 17 | 1 | 4 | 0 |
| 1.6 Colligative Properties and Determination of Molar Mass | Relative Lowering of Vapour Pressure; Elevation of Boiling Point; Depression of Freezing Point; Osmosis and Osmotic Pressure; Reverse Osmosis and Water Purification | 50 | 5 | 10 | 0 |
| 1.7 Abnormal Molar Masses | Abnormal Molar Masses | 13 | 0 | 2 | 0 |

## Validation and figure requests

The unmodified handoff checker was run from a separate branch based on `origin/main`, using `check_chapter.py <chapter_id> --fix`. It reports **7 notes, 1 problem**. Structure, supplied figure parameters, maths markup, source/subtopic alignment, available figure-part links, explain prompts and required figure placement pass. [Raw validation output](validation.txt) and [browser checks](browser-checks.json) are included.

The one remaining automated problem is Figure 1.4: its surface animation has `parts: []`. The checker requires a figure-part link, but there is no permitted part ID. The note places and explains the figure without inventing one. The shared checker and figure code were left unchanged.

Three entries were added to `experiments/notes_gen/FIGURE_REQUESTS.md`:

- **Figure 1.4:** expose valid solvent and solute part IDs so the explanatory text can link to the animation.
- **Figure 1.5:** provide the intended single-solvent pressure plot. The source dump selects the two-volatile-component `ideal` view; the note explicitly explains that companion and the nonvolatile-solute limit.
- **Figure 1.6:** expose both positive and negative deviations. The supplied live override opens only the positive view. Both signs are taught in the text, and the caption accurately identifies the displayed view.

All seven pages were opened at **390 × 844 px** in Chromium with the existing viewer. Every page remained 390 px wide, with no KaTeX errors or JavaScript page errors. All 11 live figures rendered. Each available slider changed its drawing; all four Play animations advanced and changed their drawings; benzene/cyclohexane selectors changed the boiling/freezing plots. Tapping the already-selected water option appropriately made no change. Full-page and top-of-page screenshots are included per topic. External font and maths resources were loaded through the environment proxy for browser inspection; no viewer code was changed.

## Source limits and decisions

- The actual read-only `dump_sources.py` utility was run with `--chunks`, as expected for Class 12. IDs, keys, names, teaching order, tools and figure parameters were checked against that dump. No database rows were changed.
- The stored chunks are **condensed teaching prose**, with editorial source-quality notes, rather than a verbatim transcription preserving all original bold/italic typography. They were the only teaching-content source. These notes cover that available teaching content; a claim of independently verified coverage of every sentence of the original printed chapter would be unwarranted.
- The checker's bold/italic keyword scan is **unverified**. Its PDF helper expects a Drive-style URL and fails on the chapter's current URL (`NoneType ... group`). This warning occurs for each topic; it is not counted in the single figure-link problem. The shared helper was not changed.
- The source dump reports Class 11 in chapter metadata because its metadata helper falls back to that class. The user request and figure-bank chapter identity explicitly identify Class 12. Authored note metadata correctly uses **Class 12** and `class12-neet`; no database metadata or shared code was edited.
- Four untagged chunks contain summary, end-of-chapter exercises and an answer key. They were left out. Summary ideas are already covered in their teaching topics; no distinct untagged teaching section needed relocation. Tagged intext exercise-only chunks were also omitted, as the handoff instructs. Worked Examples 1.1–1.13 were retained with calculations; the oxygen-ppm calculation and complete-dissociation illustration add two worked blocks from the supplied teaching text.
- Old equation references 2.8, 2.16, 2.19, 2.28, 2.33 and 2.42 were not repeated. The notes state the corresponding local equations directly.
- Example 1.9 retains the source's rounded 2.2 K depression and 270.95 K result, with the rounding made explicit. In Example 1.11, the supplied numbers give approximately 61039 g/mol, while the source states about 61022 g/mol. The note shows the arithmetic and explains that both are approximately 6.10 × 10⁴ g/mol at the stated precision. Example 1.12 uses its specifically supplied benzene constant 4.9, while the general solvent table retains 5.12.
- No visibly unfinished sentence required reconstruction. No facts were fetched from other chapters or outside teaching sources.

## Files and scope

The Git branch contains seven `.note.json` files, their chapter `manifest.json`, review documents/screenshots under the chapter data directory, and the three figure-request entries. Application code, shared checkers, specifications, figure code and banks are unchanged. No paid/model APIs, database writes, production push, deployment or messages to others were used.

To respect the user's request for no code changes, the handwritten Python authoring modules and their rebuild archive are retained in the separate working folder, outside the Git branch. This is the deliberate departure from the handoff's builder-file commit instructions. The notes JSON files are the review deliverables. The environment lacked the handoff's machine-specific virtualenv path; its available Python and an isolated Supabase dependency installation were used instead.

No other chapter was started. The owner can review the phone screenshots or load the branch with the existing viewer at `index.html?chapter=74482fa9-7501-42fb-b013-6ca5ea25bb09&topic=1.1`.
