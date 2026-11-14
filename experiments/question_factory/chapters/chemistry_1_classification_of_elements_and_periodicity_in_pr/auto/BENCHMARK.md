# Benchmark against real exam questions

140 generated questions judged side by side with real ones of the same kind (Gemini).

- realism (1-5): average 3.77; 3: 68, 4: 36, 5: 36
- difficulty against the real ones: similar 73, easier 53, harder 14
- exam fit: NEET 104, school only 31, JEE Main 5

## Blind test (real and generated mixed, unlabelled)

- generated questions spotted as generated: 47% of 51
- real questions wrongly called generated: 53% of 51
- (a perfect disguise gives about the same rate for both)

## Most common tells

- options not in exam style (3)
- states qualifiers ('temporary', 'hypothetical') that real exam papers leave implicit (2)
- uses non-standard term 'category' instead of block or group (1)
- weak distractors allow trivial elimination using the principal quantum number alone (1)
- uses textbook heading language 'systematic temporary naming scheme' instead of 'iupac name' (1)
- asks for both name and symbol together rather than one or the other (1)
- uses 'temporary systematic symbol' instead of standard 'iupac symbol' (1)
- framed in reverse from symbol to atomic number and name unlike standard pyqs (1)
- uses textbook phrasing 'subshell set accounts for the length' (1)
- combines orbital list and element count into a single paired option (1)
- unconventional distractor terminology 'transition family' (1)
- artificial pairing of two elements to illustrate a conceptual exception (1)
- verbose comparative options characteristic of worksheets (1)
- unnatural stem phrasing 'which entry represents' (1)
- options pair z with valence configuration, trivializing the atomic number deduction (1)

## Lowest realism

- A2.3 (3, easier, NEET): Real competitive exams ask for block, group, or series rather than 'category', and would not pair period 4 with a 6s valence configuration.
- A3.1 (3, similar, NEET): Competitive papers consistently refer to this as IUPAC nomenclature rather than the 'systematic temporary naming scheme'.
- A3.2 (3, similar, NEET): Exam papers use standard IUPAC terminology rather than textbook phrasing, though working backwards from symbol to atomic number is a reasonable question style.
- A4.1 (3, harder, JEE Main): Real exam questions typically ask which orbitals are filled during a period directly rather than asking for a 'subshell set' accounting for period length.
- A1.2 (3, similar, NEET): While testing an authentic exception regarding palladium's period, artificially contrasting it with strontium makes the item read like a textbook worksheet.
- A1.3 (3, easier, school only): Bundling the valence configuration with the atomic number in the options gives away the answer through simple pattern matching without requiring atomic number calculation.
- C3.1 (3, similar, NEET): Tests valence determination from successive ionization energies well, but includes mathematical pedantry like 'where x > 0' and awkward phrasing like 'usual nitrate'.
- C1.1 (3, similar, NEET): Real exam questions leave the ground-state condition implicit and ask which equation represents the ionization enthalpy rather than framing it as a formal definition.
- C1.3 (3, harder, NEET): It reads like a coaching revision worksheet by assembling four disparate periodic trend rules into a composite checklist rather than testing a unified concept.
- C2.1 (3, easier, school only): The question spoon-feeds the configurations and the anomaly within the stem, reading like a guided school worksheet problem rather than an exam question.
- D1.2 (3, similar, NEET): The concept of oxygen having a less negative electron gain enthalpy than sulfur due to 2p interelectronic repulsion is standard, but presenting complete claim-plus-reason options reads like a textbook review problem.
- B1.1 (3, similar, school only): Tests textbook definitions of covalent and van der Waals radii through abstract variables and dot notation, giving it the feel of a worksheet exercise.

## Why generated questions were spotted (blind test)

- A1.1: Synthetic phrasing and artificial 'transition family' distractor.
- A2.2: Artificially framed test of IUPAC transition metal definition.
- A2.1: Synthetic triad variation modeled on an NCERT Exemplar problem.
- A1.2: Artificial comparison question constructed around Pd's 5s^0 anomaly.
- A1.3: Unnatural phrasing ('Which entry represents...') and unspaced valence formatting.
- A2.4: Stem spoon-feeds configurations with a formatting glitch (3d^54s^1 lacks space); NEET/JEE expects students to know these.
- A4.1: Synthetic MCQ reformulation of NCERT Exercise 3.2 using artificial phrasing ('subshell set accounts for the length...').
- A2.3: Synthetic item targeting element Z=68 (Erbium, tied to Benchmark 68) with non-standard phrasing ('category and period').
- A3.1: Uses formal encyclopedic phrasing ('systematic temporary naming scheme') characteristic of synthetic question generation.
- A3.2: Synthetic element-naming problem using formal LLM phrasing ('temporary systematic symbol' / 'agree with this symbol').
- B3.3: LLM-style explanatory options with chemically absurd distractors (e.g., identical electron counts for Nb and Ta).
- B3.1: Synthetic 2x2 grid distractor structure and textbook-style compound prompt typical of LLMs.
- B3.2: LLM-generated exposition with hallucinated distractors (e.g., calling neutral Al and Ga isoelectronic).
- D1.1: AI-generated question using unnatural 'signed' phrasing and non-syllabus radioactive element Astatine
- D1.2: AI-generated question with parallel full-sentence options and an erroneous distractor
