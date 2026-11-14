# Benchmark against real exam questions

70 generated questions judged side by side with real ones of the same kind (Gemini).

- realism (1-5): average 3.51; 1: 1, 2: 5, 3: 33, 4: 19, 5: 12
- difficulty against the real ones: similar 38, easier 22, harder 10
- exam fit: NEET 50, school only 16, JEE Main 4

## Blind test (real and generated mixed, unlabelled)

- generated questions spotted as generated: 47% of 51
- real questions wrongly called generated: 53% of 51
- (a perfect disguise gives about the same rate for both)

## Most common tells

- uses non-standard term 'category' instead of block or group (1)
- weak distractors allow trivial elimination using the principal quantum number alone (1)
- provides ground-state electronic configurations in the stem, giving away the anomalous configuration being tested (1)
- reduces a conceptual chemistry question to simple arithmetic counting (1)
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

- B1.2 (1, easier, school only): Far too simplistic for NEET or JEE, reducing the concept of covalent radius to an elementary arithmetic division by two.
- A2.4 (2, easier, school only): Competitive exams expect students to recall 3d configurations and anomalies by heart, so providing them in the stem turns an exam problem into a basic counting worksheet.
- C3.2 (2, easier, school only): By giving away the cation configurations in the stem and using verbose explanatory options, this reads like a school worksheet exercise rather than a competitive entrance exam question.
- D1.1 (2, similar, NEET): The question tests the halogen electron gain anomaly awkwardly by introducing radioactive Astatine, using unfamiliar terminology like 'signed', and creating confusion with inequality signs.
- F1.2 (2, easier, school only): The question uses an awkward and repetitive option layout rather than the standard match-the-column format expected for early historical classification schemes.
- B3.1 (2, harder, school only): The question artificially stitches together an orbital shielding inequality and a descriptive screening explanation into semicolon-separated options, which is typical of school worksheets rather than NEET/JEE papers.
- A2.3 (3, easier, NEET): Real competitive exams ask for block, group, or series rather than 'category', and would not pair period 4 with a 6s valence configuration.
- A3.1 (3, similar, NEET): Competitive papers consistently refer to this as IUPAC nomenclature rather than the 'systematic temporary naming scheme'.
- A3.2 (3, similar, NEET): Exam papers use standard IUPAC terminology rather than textbook phrasing, though working backwards from symbol to atomic number is a reasonable question style.
- A4.1 (3, harder, JEE Main): Real exam questions typically ask which orbitals are filled during a period directly rather than asking for a 'subshell set' accounting for period length.
- A1.2 (3, similar, NEET): While testing an authentic exception regarding palladium's period, artificially contrasting it with strontium makes the item read like a textbook worksheet.
- A1.3 (3, easier, school only): Bundling the valence configuration with the atomic number in the options gives away the answer through simple pattern matching without requiring atomic number calculation.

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
