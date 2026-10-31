Commit: 102a961373ff9c1ec47e34ac25d72d2668ba48d4

# Class 11 Classification of Elements — rework

Chapter `eb003ad4-1a17-4bdf-a66a-661c02ed2417` only. Branch: `codex/rework-chem11-ch3`, created from `origin/main` at `2ba029e`. Read `05_task.md`, the rework prompt, all 14 lessons, and the specified Solutions reports/reviews before the changes. Sources were re-dumped read-only.

**Result:** all 13 examples remain; six calculation examples are rebuilt with `solved_example` and twelve linked maths pictures. Seven non-calculation examples are unchanged. All baseline explanations, MCQs and nine figure placements are preserved. The checker reports **7 notes, 1 problems**: the pre-existing source header `alence` is truncated. This is not a zero-problem checker result.

The first-line hash identifies the implementation and evidence commit. The subsequent report-only commit records that hash, following lesson 12. No database write, model API, figure/bank/shared/spec change, deployment, merge to main or work on another chapter occurred.

## Builders and preservation

Before changing examples or links, the committed topic modules reproduced all seven baseline notes as equal JSON objects. They are now stored under `experiments/notes_gen/claude_notes/chem11_ch3/`, with `build.py`, `author.py`, `links.py`, `examples.py`, `run.py` and README instructions. Rebuilding writes notes; no generated note was hand-edited.

`06_audit.py` compares the result with `2ba029e`: every non-calculation block is identical after removing part-link markup; all questions/MCQs, concepts and recaps are unchanged; every figure keeps its original id, tool, params, caption and block position. All new links use allowed source-bank ids. The audit also checks the calculation numbers and answers against the fresh source. Topics 3.1, 3.3 and 3.4 have no content changes; their original files were restored after the checker’s serialization-only rewrite.

## Per-topic counts

Figure counts below are top-level textbook figures. Maths pictures are inside the solved examples; the total remains 195 top-level blocks, 20 subtopics, nine textbook figures and 40 MCQs. There are 475 literal part-link occurrences, 60 more than the baseline.

| Topic | Subtopics | Blocks | Figures (`fig_id`) | Links | solved_example | Maths pictures |
|---|---|---:|---|---:|---:|---:|
| 3.1 | `why-do-we-need-to-classify-elements` | 6 | none | 0 | 0 | 0 |
| 3.2 | `genesis-of-periodic-classification` | 19 | `chem11-03-fig-3-1` | 129 | 1 | 2 |
| 3.3 | `modern-periodic-law-and-the-present-form` | 13 | `chem11-03-fig-3-2` | 85 | 0 | 0 |
| 3.4 | `nomenclature-of-elements-with-atomic-num` | 10 | none | 0 | 0 | 0 |
| 3.5 | `electronic-configurations-in-periods` | 14 | none | 0 | 1 | 3 |
| 3.6 | `s-block-elements`; `p-block-elements`; `d-block-elements`; `f-block-elements`; `metals-non-metals-and-metalloids` | 31 | `chem11-03-fig-3-3` | 182 | 0 | 0 |
| 3.7 | `trends-in-physical-properties`; `atomic-radius`; `ionic-radius`; `ionization-enthalpy`; `electron-gain-enthalpy`; `electronegativity`; `periodic-trends-in-chemical-properties`; `periodicity-of-valence-or-oxidation-stat`; `anomalous-properties-of-second-period-el`; `periodic-trends-and-chemical-reactivity` | 102 | `chem11-03-fig-3-4a`, `chem11-03-fig-3-4b`, `chem11-03-fig-3-5`, `chem11-03-fig-3-6a`, `chem11-03-fig-3-6b`, `chem11-03-fig-3-7` | 79 | 4 | 7 |

## Examples and source answers

| Example | Treatment | Source answer / reason |
|---|---|---|
| triad-average | solved_example, 2 pictures | Li 7, Na 23, K 39; outer mean 23 |
| Problem 3.1 | unchanged | Digit roots and temporary name/symbol; no calculation |
| Problem 3.2 | solved_example, 3 pictures | Nine orbitals, eighteen electrons/elements |
| Problem 3.3 | unchanged | Group/configuration assignment for Z = 117 and 120 |
| Problem 3.4 | unchanged | Increasing metallic-character order P < Si < Be < Mg < Na |
| chlorine-radius | solved_example, 1 picture | 198 pm ÷ 2 = 99 pm |
| copper-radius | solved_example, 1 picture | 256 pm ÷ 2 = 128 pm |
| Problem 3.5 | unchanged | Qualitative size comparison: largest Mg, smallest Al3+ |
| Problem 3.6 | unchanged | Shielding argument selects 575 kJ mol^-1; no arithmetic is performed |
| Problem 3.7 | unchanged | Qualitative electron-gain comparison: most negative Cl, least negative P |
| Problem 3.8 | solved_example, 3 pictures | SiBr4 and Al2S3; matching valence contributions 4 and 6 |
| Problem 3.9 | solved_example, 2 pictures | Oxidation state +3; covalency 6 |
| Problem 3.10 | unchanged | Given water reactions establish basic/acidic oxide behaviour |

All twelve pictures have `in`/`out` links. All eight figure-tool pictures have `at: 0`; the remaining three are long divisions and one is equation motion. Six `solved_example` builds passed the shared schema/frame/link checks. The products, sums and divisions use the example’s own numbers; none needs decimal rescaling. Calculating lines come before the resulting conclusion, with no duplicated generated narration. Written example steps contain zero “Using $n$, …” lines and zero ellipses.

## Plain calculations left and figure/tool choices

- **3.1:** No calculation. Classification’s purpose, discovery counts and research value are explained in text/table form; no supplied diagram or maths tool represents that motivation.
- **3.2:** No numerical calculation remains plain in the example: 7 + 39 = 46 is animated, followed by 46 ÷ 2 = 23. The historical laws, dates and empirical formulas remain statements and tables.
- **3.3:** Moseley’s square-root-of-frequency relation remains written; no root tool or frequency data is supplied. A chapter-specific figure request records this. The supplied modern periodic table remains in its original position.
- **3.4:** The temporary-name example is a naming exercise, not arithmetic. The digit-root table and Problem 3.1 are preserved exactly. number_names would produce an ordinary number name rather than IUPAC roots; no supplied diagram/tool fits. No fabricated part link was added.
- **3.5:** The actual fifth-period count now has three pictures: 1 + 5 = 6, 6 + 3 = 9, 2 × 9 = 18. Electronic configurations, subshell labels and the other capacity-table values remain as supplied. There is no chemistry figure in this topic; the embedded maths pictures need no fig.part links.
- **3.6:** Both examples remain non-calculational: Problem 3.3 assigns groups/configurations; Problem 3.4 orders metallic character. Their text is unchanged. Existing block, group and element regions now receive additional contextual links.
- **3.7:** The two radius divisions, valence-contribution products, oxidation-state equation and ligand count are animated. The 1.2 Å = 1.2 × 10^-10 m size statement and unit labels remain written, with a request for scientific-notation/unit support. Problems 3.5–3.7 are qualitative size/energy comparisons; Problem 3.10 states chemical reactions and acid/base behaviour, without a numerical calculation. These four examples remain unchanged. No logarithm calculation occurs.

For keywords naming existing regions/points, links occur in the initial definitions and again in their explanations or tables: examples include s/p/d/f blocks, transition/inner-transition elements, halogen/chalcogen families, B/Be and N/O ionization comparisons, and the electron-property trends. Ionic-radius terms, shielding, diagonal relationships and global metal/non-metal class names have no exact corresponding part id in the supplied drawings; their table entries explain the absence of a link. The first-ionization plot uses `labels: peaks`; labelled noble-gas maxima and alkali-metal minima are linked, while the bank’s other unlabelled selectable dots are not turned into new factual tables. No part id was invented.

## Checker output (verbatim)

Command: `python experiments/notes_gen/claude_notes/check_chapter.py eb003ad4-1a17-4bdf-a66a-661c02ed2417 --fix`

```text
3.1 Why Do We Need to Classify Elements?: 1 subtopics, 6 blocks, 0 figures, 2 MCQs, problems: none
3.2 Genesis of Periodic Classification: 1 subtopics, 19 blocks, 1 figures, 2 MCQs, problems: none
3.3 Modern Periodic Law and the Present Form of the Periodic Table: 1 subtopics, 13 blocks, 1 figures, 2 MCQs, problems: none
3.4 Nomenclature of Elements with Atomic Numbers > 100: 1 subtopics, 10 blocks, 0 figures, 2 MCQs, problems: none
3.5 Electronic Configurations of Elements and the Periodic Table: 1 subtopics, 14 blocks, 0 figures, 2 MCQs, problems: none
3.6 Electronic Configurations and Types of Elements: s-, p-, d-, f- Blocks: 5 subtopics, 31 blocks, 1 figures, 10 MCQs, problems: none
3.7 Periodic Trends in Properties of Elements: 10 subtopics, 102 blocks, 6 figures, 20 MCQs, problems: 1
   - coverage: the book prints 'alence' as a keyword in this section; use it and explain it
7 notes, 1 problems
```

Exit status: **1**. The only reported issue is the bold source table header `alence`, a truncation of *valence* in Table 3.9’s surrounding valence table. The note already defines and explains valence in `3.7.periodicity-of-valence-or-oxidation-stat / valence-definition` and `valence-group-values`. No misspelling was inserted into student-facing text to satisfy a false keyword match. Fixing the upstream source header would resolve this; neither the source/database nor the shared checker was changed.

## Keyword-check mechanism and manual table

This run prints **no skipped-keyword message**. Freshly dumped source text preserves bold/italic marks, so `notes_core.section_terms()` checks those terms directly and does not call the PDF keyword path. The current chapter URL is a Google Drive `/file/d/.../view` URL, which matches the helper’s Drive pattern. The anticipated direct-PDF URL crash is not the observed failure in this run. The manual table is based on the marked source text itself, the required content source.

`06_keywords.tsv` maps **166 distinct marked terms per topic**, including the long introductory quotation, split table headings, element symbols and problem/solution scaffolding. Repeated identical terms within a topic share one row. Each row gives a teaching block and a valid figure part, or a specific reason for none. The truncated `alence` term is retained in this audit table as a source defect, with its correct teaching location.

## keyword table

| Topic | Source emphasis | Source term | Where taught | Figure part or none: reason |
|---|---|---|---|---|
| 3.1 | bold | CLASSIFICATION OF ELEMENTS AND PERIODICITY IN PROPERTIES | 3.1.why-do-we-need-to-classify-elements / classification-need; 3.1.why-do-we-need-to-classify-elements / periodic-table-value | none: classification’s purpose and Seaborg’s overview have no matching diagram/calculation tool in this topic |
| 3.1 | italic | The Periodic Table is arguably the most important concept in chemistry, both in principle and in practice. It is the everyday support for students, it suggests new avenues of research to professionals, and it provides a succinct organization of the whole of chemistry. It is a remarkable demonstration of the fact that the chemical elements are not a random cluster of entities but instead display trends and lie together in families. An awareness of the Periodic Table is essential to anyone who wishes to disentangle the world and see how it is built up from the fundamental building blocks of the chemistry, the chemical elements. | 3.1.why-do-we-need-to-classify-elements / classification-need; 3.1.why-do-we-need-to-classify-elements / periodic-table-value | none: classification’s purpose and Seaborg’s overview have no matching diagram/calculation tool in this topic |
| 3.2 | bold | Triads | 3.2.genesis-of-periodic-classification / triads | none: the historical table does not mark triads; triad-average has linked maths |
| 3.2 | bold | Law of Triads | 3.2.genesis-of-periodic-classification / triads | none: a relation, not a labelled historical-table part; arithmetic is played in triad-average |
| 3.2 | bold | Law of Octaves | 3.2.genesis-of-periodic-classification / octaves | none: the supplied drawing is Mendeleev’s table, not Newlands’ arrangement |
| 3.2 | bold | Table 3.1 Dobereiner’s Triads | 3.2.genesis-of-periodic-classification / triad-values | none: source table title; the triad mean has linked maths |
| 3.2 | bold | Element | 3.2.genesis-of-periodic-classification / triad-values | none: column heading; individual element cells are linked |
| 3.2 | bold | Atomic weight | 3.2.genesis-of-periodic-classification / triad-values; 3.2.genesis-of-periodic-classification / triad-average | none: column quantity; the mean is shown by addition and division |
| 3.2 | bold | Li | 3.2.genesis-of-periodic-classification / triad-values; 3.2.genesis-of-periodic-classification / octave-values; 3.2.genesis-of-periodic-classification / historical-members | chem11-03-fig-3-1.el-li |
| 3.2 | bold | Ca | 3.2.genesis-of-periodic-classification / triad-values; 3.2.genesis-of-periodic-classification / octave-values; 3.2.genesis-of-periodic-classification / historical-members | chem11-03-fig-3-1.el-ca |
| 3.2 | bold | Cl | 3.2.genesis-of-periodic-classification / triad-values; 3.2.genesis-of-periodic-classification / octave-values; 3.2.genesis-of-periodic-classification / historical-members | chem11-03-fig-3-1.el-cl |
| 3.2 | bold | Na | 3.2.genesis-of-periodic-classification / triad-values; 3.2.genesis-of-periodic-classification / octave-values; 3.2.genesis-of-periodic-classification / historical-members | chem11-03-fig-3-1.el-na |
| 3.2 | bold | Sr | 3.2.genesis-of-periodic-classification / triad-values; 3.2.genesis-of-periodic-classification / octave-values; 3.2.genesis-of-periodic-classification / historical-members | chem11-03-fig-3-1.el-sr |
| 3.2 | bold | Br | 3.2.genesis-of-periodic-classification / triad-values; 3.2.genesis-of-periodic-classification / octave-values; 3.2.genesis-of-periodic-classification / historical-members | chem11-03-fig-3-1.el-br |
| 3.2 | bold | K | 3.2.genesis-of-periodic-classification / triad-values; 3.2.genesis-of-periodic-classification / octave-values; 3.2.genesis-of-periodic-classification / historical-members | chem11-03-fig-3-1.el-k |
| 3.2 | bold | Ba | 3.2.genesis-of-periodic-classification / triad-values; 3.2.genesis-of-periodic-classification / octave-values; 3.2.genesis-of-periodic-classification / historical-members | chem11-03-fig-3-1.el-ba |
| 3.2 | bold | I | 3.2.genesis-of-periodic-classification / triad-values; 3.2.genesis-of-periodic-classification / octave-values; 3.2.genesis-of-periodic-classification / historical-members | chem11-03-fig-3-1.el-i |
| 3.2 | bold | Table 3.2 Newlands’ Octaves | 3.2.genesis-of-periodic-classification / octave-values | none: source table title; member names link to the same elements in the historical table |
| 3.2 | bold | Be | 3.2.genesis-of-periodic-classification / triad-values; 3.2.genesis-of-periodic-classification / octave-values; 3.2.genesis-of-periodic-classification / historical-members | chem11-03-fig-3-1.el-be |
| 3.2 | bold | B | 3.2.genesis-of-periodic-classification / triad-values; 3.2.genesis-of-periodic-classification / octave-values; 3.2.genesis-of-periodic-classification / historical-members | chem11-03-fig-3-1.el-b |
| 3.2 | bold | C | 3.2.genesis-of-periodic-classification / triad-values; 3.2.genesis-of-periodic-classification / octave-values; 3.2.genesis-of-periodic-classification / historical-members | chem11-03-fig-3-1.el-c |
| 3.2 | bold | N | 3.2.genesis-of-periodic-classification / triad-values; 3.2.genesis-of-periodic-classification / octave-values; 3.2.genesis-of-periodic-classification / historical-members | chem11-03-fig-3-1.el-n |
| 3.2 | bold | O | 3.2.genesis-of-periodic-classification / triad-values; 3.2.genesis-of-periodic-classification / octave-values; 3.2.genesis-of-periodic-classification / historical-members | chem11-03-fig-3-1.el-o |
| 3.2 | bold | F | 3.2.genesis-of-periodic-classification / triad-values; 3.2.genesis-of-periodic-classification / octave-values; 3.2.genesis-of-periodic-classification / historical-members | chem11-03-fig-3-1.el-f |
| 3.2 | bold | Mg | 3.2.genesis-of-periodic-classification / triad-values; 3.2.genesis-of-periodic-classification / octave-values; 3.2.genesis-of-periodic-classification / historical-members | chem11-03-fig-3-1.el-mg |
| 3.2 | bold | Al | 3.2.genesis-of-periodic-classification / triad-values; 3.2.genesis-of-periodic-classification / octave-values; 3.2.genesis-of-periodic-classification / historical-members | chem11-03-fig-3-1.el-al |
| 3.2 | bold | Si | 3.2.genesis-of-periodic-classification / triad-values; 3.2.genesis-of-periodic-classification / octave-values; 3.2.genesis-of-periodic-classification / historical-members | chem11-03-fig-3-1.el-si |
| 3.2 | bold | P | 3.2.genesis-of-periodic-classification / triad-values; 3.2.genesis-of-periodic-classification / octave-values; 3.2.genesis-of-periodic-classification / historical-members | chem11-03-fig-3-1.el-p |
| 3.2 | bold | S | 3.2.genesis-of-periodic-classification / triad-values; 3.2.genesis-of-periodic-classification / octave-values; 3.2.genesis-of-periodic-classification / historical-members | chem11-03-fig-3-1.el-s |
| 3.2 | bold | Eka-Aluminium | 3.2.genesis-of-periodic-classification / mendeleev-gaps | chem11-03-fig-3-1.el-al; chem11-03-fig-3-1.eka_aluminium |
| 3.2 | bold | Eka-Silicon | 3.2.genesis-of-periodic-classification / mendeleev-gaps | chem11-03-fig-3-1.el-si; chem11-03-fig-3-1.eka_silicon |
| 3.2 | italic | The properties of the elements are a periodic function of their atomic weights. | 3.2.genesis-of-periodic-classification / mendeleev-law | none: law statement; figure parts are families/elements rather than a law |
| 3.3 | bold | Periodic Table | 3.3.modern-periodic-law-and-the-present-form / modern-table | none: the figure is divided into periods, groups and blocks, linked individually in modern-table |
| 3.3 | bold | Mendeleev’s Periodic Law | 3.3.modern-periodic-law-and-the-present-form / moseley | none: the historical law is taught in 3.2.mendeleev-law; this paragraph explains its replacement |
| 3.3 | bold | Modern Periodic Law | 3.3.modern-periodic-law-and-the-present-form / modern-law | none: law statement, not a labelled table part |
| 3.3 | bold | The physical and chemical properties of the elements are periodic functions of their atomic numbers. | 3.3.modern-periodic-law-and-the-present-form / modern-law | none: definition of the modern law |
| 3.3 | bold | Periodic Law | 3.3.modern-periodic-law-and-the-present-form / atomic-number | none: physical basis of the law, not a labelled part |
| 3.3 | bold | “long form” | 3.3.modern-periodic-law-and-the-present-form / modern-table | none: name of the arrangement; its individual regions are linked |
| 3.3 | bold | series | 3.3.modern-periodic-law-and-the-present-form / modern-table | chem11-03-fig-3-2.period-1-label |
| 3.3 | bold | periods | 3.3.modern-periodic-law-and-the-present-form / modern-table; 3.3.modern-periodic-law-and-the-present-form / period-lengths | chem11-03-fig-3-2.period-1-label; chem11-03-fig-3-2.period-2-label; chem11-03-fig-3-2.period-3-label; chem11-03-fig-3-2.period-4-label; chem11-03-fig-3-2.period-5-label; chem11-03-fig-3-2.period-6-label; chem11-03-fig-3-2.period-7-label |
| 3.3 | bold | groups | 3.3.modern-periodic-law-and-the-present-form / modern-table; 3.3.modern-periodic-law-and-the-present-form / modern-group-labels | chem11-03-fig-3-2.group-1-label; chem11-03-fig-3-2.group-2-label; chem11-03-fig-3-2.group-3-label; chem11-03-fig-3-2.group-4-label; chem11-03-fig-3-2.group-5-label; chem11-03-fig-3-2.group-6-label; chem11-03-fig-3-2.group-7-label; chem11-03-fig-3-2.group-8-label; chem11-03-fig-3-2.group-9-label; chem11-03-fig-3-2.group-10-label; chem11-03-fig-3-2.group-11-label; chem11-03-fig-3-2.group-12-label; chem11-03-fig-3-2.group-13-label; chem11-03-fig-3-2.group-14-label; chem11-03-fig-3-2.group-15-label; chem11-03-fig-3-2.group-16-label; chem11-03-fig-3-2.group-17-label; chem11-03-fig-3-2.group-18-label |
| 3.3 | bold | families | 3.3.modern-periodic-law-and-the-present-form / modern-table; 3.3.modern-periodic-law-and-the-present-form / modern-members | group labels and family member cells in chem11-03-fig-3-2 |
| 3.3 | italic | X-ray spectra | 3.3.modern-periodic-law-and-the-present-form / moseley | none: no X-ray spectrum or frequency-root diagram is supplied; root tool requested |
| 3.3 | italic | i.e. | 3.3.modern-periodic-law-and-the-present-form / modern-table | none: connective abbreviation, not a chemistry term |
| 3.4 | bold | Nobel Prize in chemistry | 3.4.nomenclature-of-elements-with-atomic-num / seaborg | none: historical award, not pictured |
| 3.4 | bold | Seaborgium (Sg) | 3.4.nomenclature-of-elements-with-atomic-num / seaborg; 3.4.nomenclature-of-elements-with-atomic-num / permanent-names | none: no figure is supplied for this naming topic |
| 3.4 | bold | Table 3.4 Notation for IUPAC Nomenclature of Elements | 3.4.nomenclature-of-elements-with-atomic-num / digit-roots | none: naming-table title; roots and symbols are taught in the table |
| 3.4 | bold | Digit | 3.4.nomenclature-of-elements-with-atomic-num / digit-roots | none: systematic-name roots are taught by a table; number_names would give an ordinary number name |
| 3.4 | bold | Name | 3.4.nomenclature-of-elements-with-atomic-num / digit-roots | none: root-name table column, not a figure part |
| 3.4 | bold | Abbreviation | 3.4.nomenclature-of-elements-with-atomic-num / digit-roots | none: root abbreviation table column |
| 3.4 | bold | Table 3.5 Nomenclature of Elements with Atomic Number Above 100 | 3.4.nomenclature-of-elements-with-atomic-num / heavy-names | none: naming-table title; roots and symbols are taught in the table |
| 3.4 | bold | Atomic Number | 3.4.nomenclature-of-elements-with-atomic-num / heavy-names | none: naming-table column |
| 3.4 | bold | Name according to IUPAC nomenclature | 3.4.nomenclature-of-elements-with-atomic-num / heavy-names | none: systematic names are shown in the existing table |
| 3.4 | bold | Symbol | 3.4.nomenclature-of-elements-with-atomic-num / digit-roots; 3.4.nomenclature-of-elements-with-atomic-num / heavy-names | none: root initials and temporary symbols are taught in tables and Problem 3.1 |
| 3.4 | bold | IUPAC Official Name | 3.4.nomenclature-of-elements-with-atomic-num / permanent-names | none: official-name table column |
| 3.4 | bold | IUPAC Symbol | 3.4.nomenclature-of-elements-with-atomic-num / permanent-names | none: official-symbol table column |
| 3.4 | bold | Problem 3.1 | 3.4.nomenclature-of-elements-with-atomic-num / problem-3-1 | none: problem heading, not a labelled chemistry part; calculation examples use linked maths |
| 3.4 | bold | Solution | 3.4.nomenclature-of-elements-with-atomic-num / problem-3-1 | none: repeated solution scaffold; each existing example remains on its topic |
| 3.5 | bold | shell | 3.5.electronic-configurations-in-periods / quantum-basis | none: no shell diagram is supplied for this topic |
| 3.5 | bold | orbitals | 3.5.electronic-configurations-in-periods / configuration-definition; 3.5.electronic-configurations-in-periods / period-filling; 3.5.electronic-configurations-in-periods / problem-3-2 | none: no chemistry part id; the fifth-period orbital count uses three linked maths pictures |
| 3.5 | bold | electronic configuration | 3.5.electronic-configurations-in-periods / configuration-definition | none: electron distributions are written configurations; no configuration tool fits |
| 3.5 | bold | transition series | 3.5.electronic-configurations-in-periods / third-fourth; 3.5.electronic-configurations-in-periods / fifth-period | none: no bank figure in 3.5; the written sequences are preserved |
| 3.5 | bold | inner transition series | 3.5.electronic-configurations-in-periods / sixth-seventh | none: no bank figure in 3.5; the corresponding regions are linked on the separate 3.6 page |
| 3.5 | bold | lanthanoid series | 3.5.electronic-configurations-in-periods / sixth-seventh | none: no bank figure in 3.5 |
| 3.5 | bold | 5f-inner transition series | 3.5.electronic-configurations-in-periods / actinoid-placement | none: no bank figure in 3.5 |
| 3.5 | bold | actinoid series | 3.5.electronic-configurations-in-periods / actinoid-placement | none: no bank figure in 3.5 |
| 3.5 | bold | 4f- | 3.5.electronic-configurations-in-periods / sixth-seventh | none: split source phrase for the 4f series, not a separate term |
| 3.5 | bold | Problem 3.2 | 3.5.electronic-configurations-in-periods / problem-3-2 | none: problem heading, not a labelled chemistry part; calculation examples use linked maths |
| 3.5 | bold | Solution | 3.5.electronic-configurations-in-periods / problem-3-2 | none: repeated solution scaffold; each existing example remains on its topic |
| 3.5 | bold | (b) Groupwise Electronic Configurations | 3.5.electronic-configurations-in-periods / group-configurations; 3.5.electronic-configurations-in-periods / alkali-configurations | none: heading for the recurring ns1 pattern |
| 3.5 | bold | (or) | 3.5.electronic-configurations-in-periods / alkali-configurations | none: connective between equivalent full and noble-gas-core configurations |
| 3.6 | bold | s-block, p-block, d-block and f-block | 3.6.s-block-elements / block-basis | chem11-03-fig-3-3.s_block; chem11-03-fig-3-3.p_block; chem11-03-fig-3-3.d_block; chem11-03-fig-3-3.f_block |
| 3.6 | bold | s-Block Elements | 3.6.s-block-elements / s-definition | chem11-03-fig-3-3.s_block; chem11-03-fig-3-3.group-1; chem11-03-fig-3-3.group-2 |
| 3.6 | bold | p-Block Elements | 3.6.p-block-elements / p-definition | chem11-03-fig-3-3.p_block |
| 3.6 | bold | Representative Elements or Main Group Elements | 3.6.p-block-elements / main-group | chem11-03-fig-3-3.s_block; chem11-03-fig-3-3.p_block; no single main_group part exists |
| 3.6 | bold | noble gases | 3.6.p-block-elements / main-group | chem11-03-fig-3-3.group-18 |
| 3.6 | bold | halogens | 3.6.p-block-elements / p-families; 3.6.p-block-elements / p-trends | chem11-03-fig-3-3.group-17 |
| 3.6 | bold | chalcogens | 3.6.p-block-elements / p-families; 3.6.p-block-elements / p-trends | chem11-03-fig-3-3.group-16 |
| 3.6 | bold | d-Block Elements | 3.6.d-block-elements / d-definition | chem11-03-fig-3-3.d_block |
| 3.6 | bold | Transition Elements | 3.6.d-block-elements / d-definition | chem11-03-fig-3-3.d_block |
| 3.6 | bold | Lanthanoids | 3.6.f-block-elements / f-definition; 3.6.f-block-elements / f-series | chem11-03-fig-3-3.lanthanoids |
| 3.6 | bold | Actinoids | 3.6.f-block-elements / f-definition; 3.6.f-block-elements / f-series; 3.6.f-block-elements / actinoid-chemistry | chem11-03-fig-3-3.actinoids |
| 3.6 | bold | Inner-Transition Elements (f-Block Elements) | 3.6.f-block-elements / f-definition | chem11-03-fig-3-3.f_block; chem11-03-fig-3-3.lanthanoids; chem11-03-fig-3-3.actinoids |
| 3.6 | bold | Transuranium Elements | 3.6.f-block-elements / actinoid-chemistry | none: elements beyond uranium are defined, but the figure has no transuranium-region part id |
| 3.6 | bold | Problem 3.3 | 3.6.f-block-elements / problem-3-3 | none: problem heading, not a labelled chemistry part; calculation examples use linked maths |
| 3.6 | bold | Solution | 3.6.f-block-elements / problem-3-3 | none: repeated solution scaffold; each existing example remains on its topic |
| 3.6 | bold | Metals | 3.6.metals-non-metals-and-metalloids / metal-classification; 3.6.metals-non-metals-and-metalloids / metal-position; 3.6.metals-non-metals-and-metalloids / metal-nonmetal | none: no global metals part id; the colour toggle is not a permitted part identifier |
| 3.6 | bold | Non-Metals | 3.6.metals-non-metals-and-metalloids / metal-classification; 3.6.metals-non-metals-and-metalloids / metal-position; 3.6.metals-non-metals-and-metalloids / metal-nonmetal | none: no global non-metals part id |
| 3.6 | bold | Periodic Table | 3.6.s-block-elements / block-basis | chem11-03-fig-3-3.s_block; chem11-03-fig-3-3.p_block; chem11-03-fig-3-3.d_block; chem11-03-fig-3-3.f_block; the table regions are linked individually |
| 3.6 | bold | Semi-metals | 3.6.metals-non-metals-and-metalloids / metal-classification; 3.6.metals-non-metals-and-metalloids / metalloid-border | chem11-03-fig-3-3.el-si; chem11-03-fig-3-3.el-ge; chem11-03-fig-3-3.el-as; chem11-03-fig-3-3.el-sb; chem11-03-fig-3-3.el-te; examples linked, no global metalloid part |
| 3.6 | bold | Metalloids | 3.6.metals-non-metals-and-metalloids / metal-classification; 3.6.metals-non-metals-and-metalloids / metalloid-border | chem11-03-fig-3-3.el-si; chem11-03-fig-3-3.el-ge; chem11-03-fig-3-3.el-as; chem11-03-fig-3-3.el-sb; chem11-03-fig-3-3.el-te |
| 3.6 | bold | Problem 3.4 | 3.6.metals-non-metals-and-metalloids / problem-3-4 | none: problem heading, not a labelled chemistry part; calculation examples use linked maths |
| 3.6 | italic | aufbau | 3.6.s-block-elements / block-basis | none: filling principle; the four regions it identifies are linked |
| 3.6 | italic | viz. | 3.6.s-block-elements / block-basis | none: connective meaning namely |
| 3.7 | bold | Atomic Radius | 3.7.atomic-radius / atomic-size-limit; 3.7.atomic-radius / radius-across; 3.7.atomic-radius / radius-down | chem11-03-fig-3-4a.axes; chem11-03-fig-3-4a.line-1; chem11-03-fig-3-4b.axes; chem11-03-fig-3-4b.line-1; chem11-03-fig-3-4b.line-2 |
| 3.7 | bold | Covalent Radius | 3.7.atomic-radius / covalent-radius; 3.7.atomic-radius / chlorine-radius | none: no bond-distance part exists; half of 198 pm is shown by linked division |
| 3.7 | bold | Metallic Radius | 3.7.atomic-radius / metallic-radius; 3.7.atomic-radius / copper-radius | none: no metallic-neighbour distance drawing is supplied; half of 256 pm is shown by linked division |
| 3.7 | bold | periodic table | 3.7.electronegativity / en-radius | chem11-03-fig-3-7.table |
| 3.7 | bold | Table 3.6(a) Atomic Radii/pm Across the Periods | 3.7.atomic-radius / radii-across | none: source table title; individual relevant terms/points have their own rows in this table |
| 3.7 | bold | Atom (Period II) | 3.7.atomic-radius / radii-across | chem11-03-fig-3-4a.axes; chem11-03-fig-3-4a.line-1; individual second-period atom cells are linked |
| 3.7 | bold | Li | 3.7.atomic-radius / radii-across | chem11-03-fig-3-4a.pt-li; chem11-03-fig-3-4b.pt-li |
| 3.7 | bold | Be | 3.7.atomic-radius / radii-across | chem11-03-fig-3-4a.pt-be |
| 3.7 | bold | B | 3.7.atomic-radius / radii-across | chem11-03-fig-3-4a.pt-b |
| 3.7 | bold | C | 3.7.atomic-radius / radii-across | chem11-03-fig-3-4a.pt-c |
| 3.7 | bold | N | 3.7.atomic-radius / radii-across | chem11-03-fig-3-4a.pt-n |
| 3.7 | bold | O | 3.7.atomic-radius / radii-across | chem11-03-fig-3-4a.pt-o |
| 3.7 | bold | F | 3.7.atomic-radius / radii-across | chem11-03-fig-3-4a.pt-f; chem11-03-fig-3-4b.pt-f |
| 3.7 | bold | Atomic radius | 3.7.atomic-radius / radii-across; 3.7.atomic-radius / radii-down | chem11-03-fig-3-4a.axes; chem11-03-fig-3-4b.axes |
| 3.7 | bold | Atom (Period III) | 3.7.atomic-radius / radii-across | none: no period-III radius curve is supplied; numerical values remain in the table |
| 3.7 | bold | Na | 3.7.atomic-radius / radii-down | chem11-03-fig-3-4b.pt-na |
| 3.7 | bold | Mg | 3.7.atomic-radius / radii-across | none: this table’s period-III values have no supplied radius-curve parts |
| 3.7 | bold | Al | 3.7.atomic-radius / radii-across | none: this table’s period-III values have no supplied radius-curve parts |
| 3.7 | bold | Si | 3.7.atomic-radius / radii-across | none: this table’s period-III values have no supplied radius-curve parts |
| 3.7 | bold | P | 3.7.atomic-radius / radii-across | none: this table’s period-III values have no supplied radius-curve parts |
| 3.7 | bold | S | 3.7.atomic-radius / radii-across | none: this table’s period-III values have no supplied radius-curve parts |
| 3.7 | bold | Cl | 3.7.atomic-radius / radii-down | chem11-03-fig-3-4b.pt-cl |
| 3.7 | bold | Table 3.6(b) Atomic Radii/pm Down a Family | 3.7.atomic-radius / radii-down | none: source table title; individual relevant terms/points have their own rows in this table |
| 3.7 | bold | Atom<br>(Group I) | 3.7.atomic-radius / radii-down | chem11-03-fig-3-4b.line-1 |
| 3.7 | bold | Atomic<br>Radius | 3.7.atomic-radius / radii-down | chem11-03-fig-3-4b.axes |
| 3.7 | bold | Atom<br>(Group 17) | 3.7.atomic-radius / radii-down | chem11-03-fig-3-4b.line-2 |
| 3.7 | bold | K | 3.7.atomic-radius / radii-down | chem11-03-fig-3-4b.pt-k |
| 3.7 | bold | Br | 3.7.atomic-radius / radii-down | chem11-03-fig-3-4b.pt-br |
| 3.7 | bold | Rb | 3.7.atomic-radius / radii-down | chem11-03-fig-3-4b.pt-rb |
| 3.7 | bold | I | 3.7.atomic-radius / radii-down | chem11-03-fig-3-4b.pt-i |
| 3.7 | bold | Cs | 3.7.atomic-radius / radii-down | chem11-03-fig-3-4b.pt-cs |
| 3.7 | bold | At | 3.7.atomic-radius / radii-down | none: the table includes At, but the supplied group-17 curve has no pt-at part |
| 3.7 | bold | cation | 3.7.ionic-radius / cation-anion | none: the supplied figures have no ion-size drawing or cation part |
| 3.7 | bold | anion | 3.7.ionic-radius / cation-anion | none: the supplied figures have no ion-size drawing or anion part |
| 3.7 | bold | isoelectronic species | 3.7.ionic-radius / isoelectronic; 3.7.ionic-radius / isoelectronic-order | none: electron-count comparisons are explained; no ionic comparison figure is supplied |
| 3.7 | bold | Problem 3.5 | 3.7.ionic-radius / problem-3-5 | none: problem heading, not a labelled chemistry part; calculation examples use linked maths |
| 3.7 | bold | Solution | 3.7.ionic-radius / problem-3-5 | none: repeated solution scaffold; each existing example remains on its topic |
| 3.7 | bold | Ionization Enthalpy | 3.7.ionization-enthalpy / ionization-definition; 3.7.ionization-enthalpy / ionization-periodicity | chem11-03-fig-3-5.line-1; chem11-03-fig-3-5.axes |
| 3.7 | bold | “shielding” | 3.7.ionization-enthalpy / shielding; 3.7.ionization-enthalpy / lithium-screening | none: core-electron shielding has no named part id; B/Be point explanations are linked separately |
| 3.7 | bold | “screening” | 3.7.ionization-enthalpy / shielding; 3.7.ionization-enthalpy / lithium-screening | none: synonym of shielding, with no exact core-electron part |
| 3.7 | bold | Problem 3.6 | 3.7.ionization-enthalpy / problem-3-6 | none: problem heading, not a labelled chemistry part; calculation examples use linked maths |
| 3.7 | bold | Electron Gain Enthalpy | 3.7.electron-gain-enthalpy / electron-gain-definition; 3.7.electron-gain-enthalpy / gain-signs; 3.7.electron-gain-enthalpy / gain-trends | chem11-03-fig-3-7.electron_gain_enthalpy |
| 3.7 | bold | Group 1 | 3.7.electron-gain-enthalpy / gain-table | none: gain-enthalpy table heading; no group-specific gain plot in the bank |
| 3.7 | bold | Group 16 | 3.7.electron-gain-enthalpy / gain-table | none: gain-enthalpy table heading |
| 3.7 | bold | Group 17 | 3.7.electron-gain-enthalpy / gain-table | none: gain-enthalpy table heading |
| 3.7 | bold | Group 0 | 3.7.electron-gain-enthalpy / gain-table | none: source noble-gas heading retained as Noble gas in the note table |
| 3.7 | bold | H | 3.7.electron-gain-enthalpy / gain-table | none: no element-specific electron-gain graph is supplied; do not link a gain value to an ionization point |
| 3.7 | bold | He | 3.7.electron-gain-enthalpy / gain-table; 3.7.ionization-enthalpy / ie-extremes | chem11-03-fig-3-5.pt-he in the ionization explanation; electron-gain values remain in gain-table |
| 3.7 | bold | Ne | 3.7.electron-gain-enthalpy / gain-table; 3.7.ionization-enthalpy / ie-extremes | chem11-03-fig-3-5.pt-ne in the ionization explanation; electron-gain values remain in gain-table |
| 3.7 | bold | Ar | 3.7.electron-gain-enthalpy / gain-table; 3.7.ionization-enthalpy / ie-extremes | chem11-03-fig-3-5.pt-ar in the ionization explanation; electron-gain values remain in gain-table |
| 3.7 | bold | Se | 3.7.electron-gain-enthalpy / gain-table | none: no element-specific electron-gain graph is supplied; do not link a gain value to an ionization point |
| 3.7 | bold | Kr | 3.7.electron-gain-enthalpy / gain-table; 3.7.ionization-enthalpy / ie-extremes | chem11-03-fig-3-5.pt-kr in the ionization explanation; electron-gain values remain in gain-table |
| 3.7 | bold | Te | 3.7.electron-gain-enthalpy / gain-table | none: no element-specific electron-gain graph is supplied; do not link a gain value to an ionization point |
| 3.7 | bold | Xe | 3.7.electron-gain-enthalpy / gain-table; 3.7.ionization-enthalpy / ie-extremes | chem11-03-fig-3-5.pt-xe in the ionization explanation; electron-gain values remain in gain-table |
| 3.7 | bold | Po | 3.7.electron-gain-enthalpy / gain-table | none: no element-specific electron-gain graph is supplied; do not link a gain value to an ionization point |
| 3.7 | bold | Rn | 3.7.electron-gain-enthalpy / gain-table | none: no element-specific electron-gain graph is supplied; do not link a gain value to an ionization point |
| 3.7 | bold | Problem 3.7 | 3.7.electron-gain-enthalpy / problem-3-7 | none: problem heading, not a labelled chemistry part; calculation examples use linked maths |
| 3.7 | bold | Electronegativity | 3.7.electronegativity / electronegativity-definition; 3.7.electronegativity / en-radius; 3.7.electronegativity / en-character | chem11-03-fig-3-7.electronegativity |
| 3.7 | bold | chemical compound | 3.7.electronegativity / electronegativity-definition | none: distinguishes bonded shared-electron attraction from gas-atom electron processes; not a figure part |
| 3.7 | bold | electronegativity | 3.7.electronegativity / electronegativity-definition; 3.7.electronegativity / en-character | chem11-03-fig-3-7.electronegativity |
| 3.7 | bold | Table 3.8(a) Electronegativity Values (on Pauling scale) Across the Periods | 3.7.electronegativity / en-periods | none: source table title; individual relevant terms/points have their own rows in this table |
| 3.7 | bold | Table 3.8(b) Electronegativity Values (on Pauling scale) Down a Family | 3.7.electronegativity / en-groups | none: source table title; individual relevant terms/points have their own rows in this table |
| 3.7 | bold | Electronegativity<br>Value | 3.7.electronegativity / en-periods; 3.7.electronegativity / en-groups | none: Pauling-value column; general trend linked in en-radius |
| 3.7 | bold | Problem 3.8 | 3.7.periodicity-of-valence-or-oxidation-stat / problem-3-8 | none: problem heading, not a labelled chemistry part; calculation examples use linked maths |
| 3.7 | bold | Group | 3.7.periodicity-of-valence-or-oxidation-stat / valence-group-values | none: valence-table heading; no valence part id in this topic’s bank |
| 3.7 | bold | Number of valence electron | 3.7.periodicity-of-valence-or-oxidation-stat / valence-definition; 3.7.periodicity-of-valence-or-oxidation-stat / valence-group-values | none: outer-electron counts, not a labelled part |
| 3.7 | bold | alence | 3.7.periodicity-of-valence-or-oxidation-stat / valence-definition; 3.7.periodicity-of-valence-or-oxidation-stat / valence-group-values | none: truncated source header for valence; correct term is taught, misspelling not inserted; checker artifact remains |
| 3.7 | bold | (b) Anomalous Properties of Second Period Elements | 3.7.anomalous-properties-of-second-period-el / first-members; 3.7.anomalous-properties-of-second-period-el / anomaly-causes | none: subsection heading for first-member comparisons |
| 3.7 | bold | diagonal relationship | 3.7.anomalous-properties-of-second-period-el / diagonal-relationship | none: no diagonal-pair part in the topic 3.7 bank |
| 3.7 | bold | s- and p-blocks | 3.7.anomalous-properties-of-second-period-el / first-members | none: this subsection has no s/p-region part; 3.6 shows the separately linked blocks |
| 3.7 | bold | Problem 3.9 | 3.7.anomalous-properties-of-second-period-el / problem-3-9 | none: problem heading, not a labelled chemistry part; calculation examples use linked maths |
| 3.7 | bold | Problem 3.10 | 3.7.periodic-trends-and-chemical-reactivity / problem-3-10 | none: problem heading, not a labelled chemistry part; calculation examples use linked maths |

## Phone/browser checks

All seven pages were checked in Chromium at 390 × 844. Each stayed at 390 px document width, with no JavaScript or KaTeX errors. All six played examples mounted; all twelve maths pictures changed through start/middle/end with no NaN or motion errors. All nine existing figures rendered and responded to representative controls/taps, including the two eka-element gaps, period/block tables, ionization exceptions and six property arrows. Selecting an already active option need not change the drawing.

Browser evidence and phone screenshots are alongside this report in `06_browser.json` and `06_screenshots/`. The actual radius and charge-count working was also inspected in the finished view.

## unsure about

1. **Known source/checker defect:** the `alence` artifact remains the one automated problem. This report does not claim “0 problems” or publish the chapter.
2. **Quantum-number line in Problem 3.2:** the source and baseline say that for n = 5 the permitted l values are 0, 1, 2, 3. The complete mathematical range also includes 4. The existing sentence is preserved under the task’s source/text-preservation rule; the answer here depends on the orbitals actually filled (5s, 4d, 5p), not that incomplete range. The source needs an upstream correction.
3. **Historical statements:** the baseline already distinguishes the older count of 114 known elements and an incomplete seventh period from the later table of official names through 118; it identifies legacy Uuo with the Og core and avoids calling 117 undiscovered. These explanations were preserved.
4. **Radius values:** the baseline retains Na+ = 95 pm in its ion-size discussion and Na+ = 102 pm in the later first-member comparison. It uses F = 64 pm from the supplied table/data rather than the old plot annotation of 72 pm. These source-context differences were not silently rewritten.
5. **Plain operations:** square-root notation for Moseley’s relation, scientific notation for atomic size and unit labels remain written, with two chapter-specific entries added to `FIGURE_REQUESTS.md`. There is no logarithm calculation in these examples; electronic-configuration superscripts denote occupancies rather than a power calculation.
6. **Source extraction:** this dump used the outline successfully; `_chapter.json` lists all seven topics and no skipped sections. Full source sections, not memory, guided the rework. The baseline had already incorporated its previously reviewed summary-only statements. No exercises were added.

Stopped after this chapter and `06_report.md`.
