Commit: 782af527796bcb8e3197670a7fe2e7720651cd47

# Solutions rework — Class 12, chapter 74482fa9-7501-42fb-b013-6ca5ea25bb09

Only Solutions was changed. The branch starts at `origin/main` commit `542fd6c`; the earlier notes were brought from `origin/codex/notes-chem12-solutions` (`e284c69`). Sources were re-dumped before authoring, using the updated bank containing the `df282e7` fixes. No database writes, model calls, shared/figure/spec changes or deployment. Class 11 Classification of Elements was not read or changed.

The first-line hash identifies the complete reviewed implementation and evidence. A subsequent report-only commit records that hash; a commit cannot contain its own hash.

## Result and preservation

7 topics; 15 subtopics; 155 top-level blocks; all 11 textbook figures; all 34 bank parts linked; 93 inline part links; 15 `solved_example` blocks with 66 linked maths pictures; 30 MCQs. Every original example question and every original written working line is retained (checked against the earlier branch).

Existing explanations are retained, with additional contextual links. The old Figure 1.5 companion-view explanation was corrected to match the repaired solvent-only view; its obsolete `.p1`, `.p2`, `.total` links are replaced by `.solvent` and `.marker`. The lexical terms *bends*, *anoxia* and *nearly saturated solution* are explicitly named where their existing ideas are taught. No source section was filled from memory.

Builders are committed at `experiments/notes_gen/claude_notes/chem12_ch1/`: `build.py`, `author.py`, `links.py`, `examples.py`, six topic modules, `run.py`, and rebuilding instructions. Generated notes were changed through those builders.

## Per topic

Counts below refer to note blocks; each solved example carries its own checked solution steps. Figure counts exclude the embedded maths pictures. Link counts count literal `{{fig.part|...}}` occurrences.

| Topic | Subtopics | Blocks | Figures (`fig_id`) | Links | solved_example | Maths pictures |
|---|---|---:|---|---:|---:|---:|
| 1.1 | `types-of-solutions` | 7 | none | 0 | 0 | 0 |
| 1.2 | `expressing-concentration-of-solutions` | 22 | none | 0 | 4 | 11 |
| 1.3 | `solubility-of-a-solid-in-a-liquid`; `solubility-of-a-gas-in-a-liquid` | 22 | `chem12-01-fig-1-1`, `chem12-01-fig-1-2` | 19 | 1 | 3 |
| 1.4 | `vapour-pressure-of-liquid-liquid-solutio`; `raoult-s-law-as-a-special-case-of-henry-`; `vapour-pressure-of-solutions-of-solids-i` | 24 | `chem12-01-fig-1-3`, `chem12-01-fig-1-4`, `chem12-01-fig-1-5` | 22 | 1 | 8 |
| 1.5 | `ideal-solutions`; `non-ideal-solutions` | 17 | `chem12-01-fig-1-6` | 9 | 0 | 0 |
| 1.6 | `relative-lowering-of-vapour-pressure`; `elevation-of-boiling-point`; `depression-of-freezing-point`; `osmosis-and-osmotic-pressure`; `reverse-osmosis-and-water-purification` | 50 | `chem12-01-fig-1-7`, `chem12-01-fig-1-8`, `chem12-01-fig-1-9`, `chem12-01-fig-1-10`, `chem12-01-fig-1-11` | 43 | 6 | 27 |
| 1.7 | `abnormal-molar-masses` | 13 | none | 0 | 3 | 17 |

### Plain-text calculations left and figure choices

- **1.1:** None. No calculation or supplied figure belongs to state classification; the nine-combination table is the appropriate representation.
- **1.2:** Oxygen scientific-notation/ppm scaling, addition of rounded mole amounts, and the complementary mole fraction 1 − 0.068. Powers of ten, decimal addition/subtraction and rounding lack tools. The 11 linked pictures handle mole/volume/mass quotients and ppm division.
- **1.3:** Scientific-notation scaling and the final mol → mmol unit label in Example 1.4. The mantissa product and Henry-law rearrangement/division move. Temperature effects and solid dissolution equilibrium are explained in words; neither supplied gas-pressure figure shows those processes.
- **1.4:** Decimal subtraction 415 − 200, adding the pressure increment to 200, addition of rounded mole amounts, complementary liquid fraction and rounding. The eight linked pictures calculate both mole amounts, liquid/vapour fractions and the pressure products. The original general derivation of total pressure is retained as theory.
- **1.5:** None in a worked example. Ideal mixing conditions and deviation/azeotrope comparisons are theoretical statements. Fig 1.6 now supports both pressure-deviation signs; it has no separate azeotrope or ideal-mixing part.
- **1.6:** Pressure subtraction in 1.6; adding 0.052 K in 1.7; temperature subtraction in 1.8 and 1.9; scientific-notation restoration, units and rounding in 1.11. The original analytical derivations and solvent-constant formulas remain intact outside the six numerical examples. Their chemical subscripts, powers and thermodynamic identities are not replaced by invented tools. All numerical products, quotients, volume/solvent-mass conversions and molar-mass rearrangements in these examples have linked pictures.
- **1.7:** Particle-balance explanation; decimal differences 1 − 0.504, 1.041 − 1, 1 − 0.041; powers-of-ten restoration and rounding in 1.13. The relation for alpha is animated with a clearly defined single-letter a, and both products forming its squared numerator move. No bank figure depicts association/dissociation, so those chemical processes remain explained in the existing text.

Topics 1.1, 1.2 and 1.7 were re-read specifically. There is no supplied chemistry figure for any of them. In 1.1 there is no calculation and no matching existing tool for all nine material-state combinations; a table fits. In 1.2 and 1.7, numerical examples now contain 11 and 17 linked maths pictures respectively. Maths pictures do not require chemical part links. No figure id, tool or part id was invented.

### Fixed textbook figures

- **Figure 1.4:** the surface explanation names, explains and links `solvent`, `solute`, `escaped`; the linked sequence is repeated in the explanation and process list. Pressing Play changes the escape animation.
- **Figure 1.5:** copied source params `{view: "solvent", x1: 0.6}`; the pressure line is linked as `solvent`, the selected composition–pressure pair as `marker`. Moving `x1` changes the line marker.
- **Figure 1.6:** copied source params unchanged; both positive and negative paragraphs link `p1`, `p2`, `total`. The caption instructs the student to tap between signs; both tap-selected drawings were checked.

## Checker output (verbatim)

Command: `python experiments/notes_gen/claude_notes/check_chapter.py 74482fa9-7501-42fb-b013-6ca5ea25bb09 --fix`

```text
   keyword check skipped: 'NoneType' object has no attribute 'group'
1.1 Types of Solutions: 1 subtopics, 7 blocks, 0 figures, 2 MCQs, problems: none
   keyword check skipped: 'NoneType' object has no attribute 'group'
1.2 Expressing Concentration of Solutions: 1 subtopics, 22 blocks, 0 figures, 2 MCQs, problems: none
   keyword check skipped: 'NoneType' object has no attribute 'group'
1.3 Solubility: 2 subtopics, 22 blocks, 2 figures, 4 MCQs, problems: none
   keyword check skipped: 'NoneType' object has no attribute 'group'
1.4 Vapour Pressure of Liquid Solutions: 3 subtopics, 24 blocks, 3 figures, 6 MCQs, problems: none
   keyword check skipped: 'NoneType' object has no attribute 'group'
1.5 Ideal and Non- ideal Solutions: 2 subtopics, 17 blocks, 1 figures, 4 MCQs, problems: none
   keyword check skipped: 'NoneType' object has no attribute 'group'
1.6 Colligative Properties and Determination of Molar Mass: 5 subtopics, 50 blocks, 5 figures, 10 MCQs, problems: none
   keyword check skipped: 'NoneType' object has no attribute 'group'
1.7 Abnormal Molar Masses: 1 subtopics, 13 blocks, 0 figures, 2 MCQs, problems: none
7 notes, 0 problems
```

The checker explicitly reports **7 notes, 0 problems**, but the automated PDF keyword check is **skipped seven times**. It is not counted as a passed check. The manual keyword table below replaces that skipped check for this review.

## Why the keyword checker skipped, and the proposed one-line fix

`keyword_check.chapter_pdf()` reads `chapters.textbook_url`, which is `https://ncert.nic.in/textbook/pdf/lech101.pdf`. It searches only for Google Drive `/d/<id>` or `id=<id>` URLs. The regex returns `None`, then `m.group(...)` raises the reported error. Neither the tagged text nor the note caused the crash. No shared code was edited.

Replace its return line with this URL-format fallback (proposal only):

```python
return os.path.join(ROOT, "backend", "data", f"{m.group(1) or m.group(2)}.pdf" if m else os.path.basename(url.split("?")[0]))
```

This assumes the direct PDF is cached as `backend/data/lech101.pdf`; the current function does not download PDFs. A missing cached PDF still needs to be fetched by the owner/cache loader.

NCERT and ePathshala downloads returned HTTP 503 (the alternate `.gov.in` host returned 403). For the manual font check I used the same NCERT Unit 1 Solutions PDF, Reprint 2025–26, mirrored at [this immutable GitHub path](https://raw.githubusercontent.com/Lalit-Dhembre/StellAR_Project/7d00df8514972c276783fb0292f1c1e31db680fd/StellAR-Server/samples/lech101.pdf). The file title, figures and example numbers were verified. PDF SHA-256: `d82cc4aff04b8f596025aaf692ea92c76e3d519f82e271f5150802e358d5102d`. The textbook PDF itself and source dumps are not committed.

`02_pdf_font_runs.json` records every bold/italic extraction run (page, text, style). I reviewed the actual terms and merged split phrases in the following table, including the italic figure-caption ideas and summary repetitions. Font fragments such as `p p x`, `R M T` and `CHCOO` are equation typography, not new vocabulary; their full quantities/formulas are mapped explicitly. Running headings, `Fig. 1.n`, the label `Note`, the unit-opening motto and the page-30 answer-key heading are scaffolding rather than missing chemical terms.

A supplementary local-PDF run of the unchanged keyword helpers flagged the generic label `Note`, split heading `Purification`, `Boiling Point` in the KCl example, and `ideal solutions` in 1.6. These are heuristic false alarms: purification is taught in `purification`, KCl boiling elevation is worked in `kcl-dissociation`, and the dilute ideal-solution condition occurs in `freezing-law.quick`. No shared check was changed to suppress them.

## keyword table

Topic.subtopic uses the exact source keys, including the truncated keys in topic 1.4. A part is linked only when it shows that object or quantity. A chemical law, applicability condition or cell phenomenon is not linked to an unrelated apparatus part.

| PDF page | Bold/italic term or proposition | Where taught | Figure part linked, or none with reason |
|---|---|---|---|
| 1 | homogeneous | 1.1.types-of-solutions / solution | none: uniform composition is a definition; no supplied drawing |
| 1 | solvent; solutes | 1.1.types-of-solutions / solvent, states | none: nine solvent states cannot be represented by the supplied liquid-only diagrams |
| 1 | binary solutions | 1.1.types-of-solutions / binary | none: component count is defined in words |
| 2 | Gaseous Solutions; Liquid Solutions; Solid Solutions | 1.1.types-of-solutions / states | none: state-classification table; no figure bank for this section |
| 2 | Mass percentage (w/w) | 1.2.expressing-concentration-of-solutions / mass-percent, mass-examples | none: no labelled chemical figure; examples use maths pictures |
| 2 | Volume percentage (V/V) | 1.2.expressing-concentration-of-solutions / volume-percent, volume-examples | none: final-volume definition; no supplied drawing |
| 3 | Mass by volume percentage (w/V) | 1.2.expressing-concentration-of-solutions / volume-examples | none: equivalent wording mass/volume percentage; no supplied drawing |
| 3 | trace; Parts per million; parts per million (ppm) | 1.2.expressing-concentration-of-solutions / ppm, oxygen-ppm, trace-units | none: linked long division inside oxygen-ppm, not a labelled figure part |
| 3 | Mole fraction | 1.2.expressing-concentration-of-solutions / mole-fraction, binary-fractions, example-1-1 | none: linked long division in the worked example |
| 4 | Molarity | 1.2.expressing-concentration-of-solutions / molarity, molarity-meaning, example-1-2 | none: linked long division in the worked example |
| 5 | Molality | 1.2.expressing-concentration-of-solutions / molality, molal-meaning, example-1-3 | none: linked long division in the worked example |
| 6 | like dissolves like | 1.3.solubility-of-a-solid-in-a-liquid / like-dissolves | none: intermolecular compatibility; both supplied figures illustrate gases |
| 6 | saturated solution | 1.3.solubility-of-a-solid-in-a-liquid / saturation, dynamic-equilibrium | none: no solid dissolution-equilibrium figure in this bank |
| 6 | unsaturated solution; nearly saturated solution | 1.3.solubility-of-a-solid-in-a-liquid / saturation | none: defined by relation to the saturation limit; no matching bank figure |
| 6, 9 | Le Chatelier’s Principle | 1.3.solubility-of-a-solid-in-a-liquid / solid-conditions; 1.3.solubility-of-a-gas-in-a-liquid / gas-heat | none: the gas-pressure figures do not animate temperature or endothermic/exothermic changes |
| 7 | Henry’s law | 1.3.solubility-of-a-gas-in-a-liquid / henry-law, henry-graph | chem12-01-fig-1-2.point and line; chem12-01-fig-1-1.gas and dissolved |
| 7 | the solubility of a gas in a liquid is directly proportional to the partial pressure of the gas present above the surface of liquid or solution | 1.3.solubility-of-a-gas-in-a-liquid / pressure-equilibrium, henry-law | chem12-01-fig-1-1.piston, gas, dissolved; chem12-01-fig-1-2.point |
| 7 | mole fraction of gas in the solution is proportional to the partial pressure of the gas over the solution | 1.3.solubility-of-a-gas-in-a-liquid / henry-law, henry-graph | chem12-01-fig-1-2.line and point |
| 7 | the partial pressure of the gas in vapour phase (p) is proportional to the mole fraction of the gas (x) in the solution | 1.3.solubility-of-a-gas-in-a-liquid / henry-law, henry-graph | chem12-01-fig-1-2.line and point |
| 8 | bends | 1.3.solubility-of-a-gas-in-a-liquid / gas-applications | none: decompression bubbles are not a labelled part in the pressure-equilibrium drawing |
| 9 | anoxia | 1.3.solubility-of-a-gas-in-a-liquid / gas-applications | none: low-oxygen physiological consequence, not a pictured part |
| 9–10 | Raoult’s law; for a solution of volatile liquids the partial vapour pressure of each component of the solution is directly proportional to its mole fraction present in solution | 1.4.vapour-pressure-of-liquid-liquid-solutio / raoult-law, partial-total | chem12-01-fig-1-3.p1, p2 and total |
| 10 | Dalton’s law of partial pressures | 1.4.vapour-pressure-of-liquid-liquid-solutio / partial-total, vapour-fractions | chem12-01-fig-1-3.total (sum explained in partial-total) |
| 11 | at equilibrium, vapour phase will be always rich in the component which is more volatile | 1.4.vapour-pressure-of-liquid-liquid-solutio / volatility, example-1-5, liquid-vapour | none: the graph’s pressure curves do not label a vapour-composition part; pressures linked in partial-total and volatility |
| 12 | for any solution the partial vapour pressure of each volatile component in the solution is directly proportional to its mole fraction | 1.4.vapour-pressure-of-solutions-of-solids-i / solvent-law, solvent-line | chem12-01-fig-1-5.solvent and marker; general volatile-component law also taught in 1.4.1 |
| 13 | ideal solutions | 1.5.ideal-solutions / ideal-definition, ideal-interactions | none: Fig 1.6 is a nonideal-deviation drawing; ideal criteria are taught in formula/list form |
| 13 | non-ideal solution | 1.5.non-ideal-solutions / nonideal-definition, deviation-comparison | chem12-01-fig-1-6.total |
| 13 | positive deviation | 1.5.non-ideal-solutions / nonideal-definition, positive-interactions, positive-examples | chem12-01-fig-1-6.p1, p2 and total |
| 13 | negative deviation | 1.5.non-ideal-solutions / nonideal-definition, negative-interactions | chem12-01-fig-1-6.p1, p2 and total; tap negative deviation |
| 14 | azeotropes | 1.5.non-ideal-solutions / azeotrope, azeotrope-separation | none: constant-boiling/equal-composition condition has no labelled part in Fig 1.6 |
| 14 | minimum boiling azeotrope; maximum boiling azeotrope | 1.5.non-ideal-solutions / azeotrope-separation, azeotrope-examples, deviation-comparison | none: pressure deviation is pictured, but the bank has no boiling/composition azeotrope plot |
| 15 | All these properties depend on the number of solute particles irrespective of their nature relative to the total number of particles present in the solution. Such properties are called colligative properties | 1.6.relative-lowering-of-vapour-pressure / colligative, four-properties, multiple-solutes | none: particle-number definition precedes the particular boiling/freezing/osmosis drawings |
| 16 | relative lowering of vapour pressure and is equal to the mole fraction of the solute | 1.6.relative-lowering-of-vapour-pressure / relative-start, relative-derivation, relative-mass, example-1-6 | none: Fig 1.5 is on topic 1.4; no duplicate cross-topic figure is placed; example-1-6 has linked maths |
| 17 | elevation of boiling point | 1.6.elevation-of-boiling-point / boiling-definition, boiling-reason | chem12-01-fig-1-7.delta, solution and solvent |
| 17 | dilute solutions | 1.6.elevation-of-boiling-point / boiling-law, boiling-molar-mass | none: applicability condition, not a labelled part |
| 17 | Boiling Point Elevation Constant or Molal Elevation Constant (Ebullioscopic Constant) | 1.6.elevation-of-boiling-point / boiling-law, solvent-values | none: Kb is defined in the formula; Fig 1.7 labels curves and delta, not a Kb part |
| 18 | dilute solution | 1.6.depression-of-freezing-point / freezing-law | none: applicability condition, not a labelled part |
| 18–19 | Freezing Point Depression Constant or Molal Depression Constant or Cryoscopic Constant | 1.6.depression-of-freezing-point / freezing-law, solvent-constants, solvent-values | none: Kf is defined in the formula; Fig 1.8 has no Kf part |
| 21 | semipermeable membranes | 1.6.osmosis-and-osmotic-pressure / osmosis-definition, thistle-experiment, counterpressure | chem12-01-fig-1-9.membrane; chem12-01-fig-1-10.membrane |
| 21 | This process of flow of the solvent is called osmosis | 1.6.osmosis-and-osmotic-pressure / osmosis-definition, thistle-experiment | chem12-01-fig-1-9.flow, membrane, solution and column |
| 21 | This pressure that just stops the flow of solvent is called osmotic pressure of the solution | 1.6.osmosis-and-osmotic-pressure / osmotic-pressure, counterpressure | chem12-01-fig-1-10.solution, membrane and flow |
| 21 | osmotic pressure is proportional to the molarity, C of the solution at a given temperature | 1.6.osmosis-and-osmotic-pressure / osmotic-law, osmotic-mass | none: Pi=CRT is a formula; concentration is not a labelled part in the supplied piston drawing |
| 22 | Two solutions having same osmotic pressure at a given temperature are called isotonic solutions | 1.6.osmosis-and-osmotic-pressure / isotonic, tonicity | none: no paired isotonic-cell drawing in the bank |
| 22 | hypertonic; hypotonic | 1.6.osmosis-and-osmotic-pressure / tonicity, osmotic-pressure-trap | none: cells are not labelled parts in the supplied osmosis apparatus |
| 23 | edema | 1.6.osmosis-and-osmotic-pressure / osmosis-applications | none: tissue water retention, not an apparatus part |
| 23 | reverse osmosis | 1.6.reverse-osmosis-and-water-purification / reverse-definition, reverse-mechanism, purification | chem12-01-fig-1-11.piston, membrane, solution and flow |
| 24 | abnormal molar mass | 1.7.abnormal-molar-masses / abnormal-definition, factor-comparison | none: no chemical figure in the bank; kcl-dissociation and Examples 1.12–1.13 have linked maths |
| 24 | colligative properties | 1.7.abnormal-molar-masses / particle-change, association, vant-hoff, modified-properties | none: molecular association is not shown by any supplied figure; particle-number arithmetic is animated |
| 25 | values for incomplete dissociation (italic table footnote) | 1.7.abnormal-molar-masses / measured-factors, dilution | none: table and explanatory paragraph compare finite-concentration factors with limiting values |
| 27 | Henry’s law; solubility proportional to partial pressure (summary repeats) | 1.3.solubility-of-a-gas-in-a-liquid / henry-law | chem12-01-fig-1-1.gas, dissolved; chem12-01-fig-1-2.point |
| 27 | relative lowering equals mole fraction of a non-volatile solute (summary repeats) | 1.6.relative-lowering-of-vapour-pressure / relative-derivation | none: theoretical identity; linked numerical calculation in example-1-6 |
| 27 | Solutions which obey Raoult’s law over the entire range of concentration are called ideal solutions (summary repeats) | 1.5.ideal-solutions / ideal-definition | none: ideal-solution definition; no separate labelled ideal figure for topic 1.5 |
| 6, 9 | Effect of temperature; Effect of Temperature (section labels) | 1.3.solubility-of-a-solid-in-a-liquid / solid-conditions; 1.3.solubility-of-a-gas-in-a-liquid / gas-heat | none: temperature responses are explained; supplied pressure sliders do not show temperature |
| 6 | Effect of pressure (section label) | 1.3.solubility-of-a-solid-in-a-liquid / solid-conditions; 1.3.solubility-of-a-gas-in-a-liquid / pressure-equilibrium | chem12-01-fig-1-1.piston, gas and dissolved for gases; solid/liquid incompressibility is textual |
| 12 | Raoult’s Law as a special case of Henry’s Law (split heading) | 1.4.raoult-s-law-as-a-special-case-of-henry- / law-comparison, law-table, special-case | none: equality of the proportionality constants is algebraic; neither graph labels a separate special-case part |
| 16 | p, n (italic equation runs) | 1.6.relative-lowering-of-vapour-pressure / relative-derivation, relative-mass | none: symbols are defined in the retained equations, not labelled parts |
| 17 | Boiling Point; Elevation Constant; Constant (split headings) | 1.6.elevation-of-boiling-point / boiling-definition, boiling-law; 1.7.abnormal-molar-masses / kcl-dissociation | chem12-01-fig-1-7.delta for the elevation; no constant part exists; the KCl calculation uses maths |
| 18 | of Freezing; Point (split heading) | 1.6.depression-of-freezing-point / freezing-definition | chem12-01-fig-1-8.delta |
| 19 | R, M, T (italic equation runs) | 1.6.depression-of-freezing-point / solvent-constants | none: the formula’s where list defines these symbols |
| 20 | and Osmotic; Pressure (split heading) | 1.6.osmosis-and-osmotic-pressure / osmotic-pressure, counterpressure | chem12-01-fig-1-10.solution, membrane and flow |
| 21 | n, V, R, T (italic equation runs) | 1.6.osmosis-and-osmotic-pressure / osmotic-law, osmotic-mass | none: the formula’s where list defines the quantities |
| 23 | Osmosis and; Water; Purification (split heading) | 1.6.reverse-osmosis-and-water-purification / reverse-definition, purification | chem12-01-fig-1-11.flow and membrane |
| 26 | n, nx, x (italic association/dissociation equation fragments) | 1.7.abnormal-molar-masses / example-1-12, example-1-13 | none: particle balance is explained in the retained lines; the solved examples animate the resulting relations using a for alpha |
| 26 | CHCOO; CHCOOH (font-extraction fragments of chemical formulas) | 1.7.abnormal-molar-masses / example-1-13 | none: complete CH3COOH and CH3COO− formulas occur in the dissociation equation; no chemical-particle figure is supplied |
| 7 | Figure 1.1 italic caption: pressure increases dissolved gas concentration | 1.3.solubility-of-a-gas-in-a-liquid / pressure-equilibrium | chem12-01-fig-1-1.piston, gas and dissolved |
| 7 | Figure 1.2 italic caption: hydrogen chloride in cyclohexane at 293 K; slope is Henry’s constant | 1.3.solubility-of-a-gas-in-a-liquid / henry-graph | chem12-01-fig-1-2.line and point |
| 10 | Figure 1.3 italic caption: partial pressures and total pressure vary linearly with mole fraction | 1.4.vapour-pressure-of-liquid-liquid-solutio / partial-total, total-derivation | chem12-01-fig-1-3.p1, p2 and total |
| 12 | Figure 1.4 italic caption: solvent evaporation and solute occupying surface positions | 1.4.vapour-pressure-of-solutions-of-solids-i / surface-explanation | chem12-01-fig-1-4.solvent, solute and escaped |
| 13 | Figure 1.5 italic caption: solvent pressure varies linearly from zero to pure-solvent pressure | 1.4.vapour-pressure-of-solutions-of-solids-i / solvent-line | chem12-01-fig-1-5.solvent and marker |
| 14 | Figure 1.6 italic caption: positive and negative deviations from Raoult’s law | 1.5.non-ideal-solutions / positive-interactions, negative-interactions | chem12-01-fig-1-6.p1, p2 and total in both tap-selected modes |
| 17 | Figure 1.7 italic caption: lower solution-pressure curve and boiling elevation | 1.6.elevation-of-boiling-point / boiling-definition, boiling-reason | chem12-01-fig-1-7.solvent, solution and delta |
| 18 | Figure 1.8 italic caption: freezing-point depression | 1.6.depression-of-freezing-point / freezing-definition, freezing-reason | chem12-01-fig-1-8.solvent, solution and delta |
| 20 | Figure 1.9 italic caption: osmosis raises the thistle-funnel level | 1.6.osmosis-and-osmotic-pressure / thistle-experiment | chem12-01-fig-1-9.membrane, flow, solution and column |
| 21 | Figure 1.10 italic caption: solution-side pressure prevents osmosis | 1.6.osmosis-and-osmotic-pressure / osmotic-pressure, counterpressure | chem12-01-fig-1-10.solution, solvent, membrane and flow |
| 23 | Figure 1.11 italic caption: pressure larger than osmotic pressure reverses flow | 1.6.reverse-osmosis-and-water-purification / reverse-definition, reverse-mechanism | chem12-01-fig-1-11.solution, piston, membrane and flow |

## Browser and build validation

- All 15 solutions passed `solved_example`/`blocks.run_checks`, including schema, maths-frame rendering and exact `in`/`out` placement. Each has at most eight steps and four blocks per step.
- At 390 × 844, all seven pages stayed at 390 px width; all 15 solutions mounted; all 66 maths pictures changed between start/middle/end; no `NaN`, JavaScript, KaTeX or motion-rendering errors appeared.
- All bank sliders and distinct tap modes changed the intended drawing. Clicking an already-selected mode need not change its drawing. All four bank Play controls advanced and changed drawings.
- Inspected the finished Example 1.7 working and the repaired Figure 1.5 at phone width. Screenshots and browser results are next to this report (`02_screenshots/`, `02_browser.json`).
- `02_audit.py` verifies all original example lines, exact copied bank params, every bank part linked and every maths picture carrying `in`/`out`; its output is `02_audit.json`.

## unsure about

1. **Example 1.11 arithmetic versus printed answer:** retained the source’s stated **61022 g/mol** and also the arithmetic result **61039 g/mol**. With the printed inputs, `(1.26 × 0.083 × 300) / (0.00257 × 0.200) = 61038.9105… g/mol`. The moving calculation uses those printed constants, so it returns the arithmetic value; the final line preserves the printed answer and notes that both are approximately `6.10 × 10^4 g/mol` at the given precision. No unprinted constant was substituted to force 61022.
2. **Source rounding:** Example 1.1 retains `20/62 → 0.322` and `80/18 → 4.444`, even though these are truncations rather than nearest-three-decimal rounding. Example 1.5 likewise retains its stated intermediate values; the moving division exposes the actual additional digits. Example 1.9 retains the source’s `0.73`, `1.2`, `2.2 K` and `270.95 K` sequence. Example 1.13 retains the source-rounded factor/fraction before the dissociation constant.
3. **Condensed chunks:** all seven dumped sections (1.1–1.7) are condensed prose, not a verbatim font-preserving extraction. In particular, 1.6’s “Molar mass from vapour-pressure lowering; Example 1.6” chunk gives the relation but omits the numerical example; the earlier Example 1.6 was retained, and its 0.5 g/39 g/0.850/0.845 data were confirmed in the PDF. “Examples 1.1–1.2”, the Henry-law example, “Vapour composition and Example 1.5”, “Examples 1.7–1.10”, and the 1.12–1.13 association/dissociation chunks are also condensed. Their existing material was retained rather than expanded from memory. Untagged summary/exercise chunks were not turned into new sections; no exercise solutions were added.
4. **Dump metadata:** `dump_sources.py` reports this Chemistry 1 chapter as Class 11. The chapter is Class 12 as requested and as the PDF confirms; the builders explicitly write Chemistry/Class 12 and `class12-neet`, without changing the shared helper or database.
5. **Tool limits:** direct decimal numeric equations are unreliable because `eqmotion.js` removes multiplication signs before parsing. This pass uses actual long division on scaled integers and exact products through `double_line`, with clearly written scaling. Decimal addition/subtraction, scientific-notation restoration, units and rounding remain written; the open chapter-specific requests document them. General chemical derivations remain as existing theory blocks. No logs or root calculations occur in these 15 examples, so no unused request was filed for them.

Stopped after Solutions. No other chapter, database record or deployment was changed.
