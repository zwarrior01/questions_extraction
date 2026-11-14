# Benchmark against real exam questions

122 generated questions judged side by side with real ones of the same kind (Gemini).

- realism (1-5): average 3.42; 1: 3, 2: 14, 3: 56, 4: 27, 5: 22
- difficulty against the real ones: similar 60, easier 53, harder 9
- exam fit: NEET 109, school only 11, none 2

## Blind test (real and generated mixed, unlabelled)

- generated questions spotted as generated: 83% of 60
- real questions wrongly called generated: 32% of 60
- (a perfect disguise gives about the same rate for both)

## Most common tells

- options not in exam style (5)
- unusual phrasing 'compatible with' instead of standard exam phrasing such as 'correct for' or 'characteristic of' (1)
- options formatted as semicolon-separated feature pairs characteristic of review worksheets (1)
- abstract phrasing ('lacks the target structure') instead of asking which organism is resistant or unaffected (1)
- avoids naming penicillin, which is the standard ncert context for bacterial cell-wall synthesis inhibition (1)
- phrased as a descriptive riddle ('a single-celled aquatic organism has...') typical of worksheets (1)
- uses 'defined nucleus' rather than standard ncert terminology 'well-defined nucleus' (1)
- incomplete sentence ending without terminal punctuation (1)
- paraphrases ncert terminology ('major oceanic primary production' instead of 'chief producers in the oceans') (1)
- uses an artificial synthetic prompt structure ('which ... group combines x with y?') typical of review flashcards (1)
- uses non-ncert terminology ('stress induces') rather than standard ncert phrasing ('unfavourable conditions') (1)
- tests elementary-school level knowledge (1)
- options include absurd distractors from completely unrelated taxa (fungi, bacteria, viruses) (1)
- stem provides an unnecessary negative clue ('without cilia or flagella') that does not correspond to the options (1)
- recycles only two diseases in a 2x2 permutation instead of presenting four distinct disease-group pairs (1)

## Lowest realism

- B5.1 (1, easier, school only): This is a trivial lower-grade question with absurd distractors drawn from completely unrelated biological kingdoms.
- D2.3 (1, easier, none): A fundamentally flawed diagram question that describes the structures in the stem using non-NCERT terms, effectively giving away the answers.
- C6.5 (1, easier, none): Testing fungal host penetration with distractors like photosynthesis and nitrogen fixation renders the question unusable for any real exam.
- A2.3 (2, easier, school only): Explicitly citing NCERT in the stem and using basic eukaryotic features as distractors makes this suitable only for a school-level quiz rather than a competitive exam.
- C5.3 (2, easier, school only): The question gives away its own answer in the stem and includes an absurd distractor ('Monera') for a fungal class, making it suitable only for school-level tests.
- E4.1 (2, easier, NEET): Repeating Venus flytrap with contradictory attributes creates an obvious giveaway that makes the question far too easy and technically flawed for a competitive exam.
- E4.2 (2, easier, school only): An elementary textbook fill-in-the-blank question testing basic ploidy definitions that belongs in a school test rather than NEET.
- A2.5 (2, easier, NEET): Mentions histones directly in the stem and pairs them with obvious non-sequitur distractors, trivializing an otherwise advanced AIPMT topic.
- A3.4 (2, easier, NEET): The stem relies on awkward textbook phrasing, and the options suffer from a glaring category error by listing a metabolic process alongside oxygen-tolerance categories.
- A6.5 (2, harder, NEET): The question tests valid NCERT concepts regarding reproduction in algae and cyanobacteria, but employs convoluted and unidiomatic phrasing that would not appear in an official NEET paper.
- A6.7 (2, easier, school only): While enzyme stability in thermophiles is a relevant topic, attributing eukaryotic organelles to prokaryotes makes the distractors biologically absurd and trivializes the question.
- A3.10 (2, easier, NEET): While testing the high-yield topic of Agrobacterium-mediated gene transfer, the incomplete stem and implausible distractors make the question far too easy and worksheet-like.

## Why generated questions were spotted (blind test)

- A2.2: AI-generated Assertion-Reason format with synthetic phrasing ('contribute to biogas production').
- A2.1: AI pairing template with fabricated distractor ('oxygen-rich leaf surfaces').
- A1.2: AI dual-variable template with semicolons and synthetic distractors.
- A1.1: Synthetic AI feature-pair grid comparing prokaryotes and protists.
- A2.3: AI question with explicit prompt leakage ('NCERT relates this chiefly to...').
- A3.3: Unnatural NCERT synthesis with awkward phrasing
- A3.1: Biologically absurd distractors like chloroplast for prokaryote
- A4.1: Synthetic phrasing and artificial parallel gerund options
- B1.1: Synthetic clue-based vignette typical of LLM generation
- A5.2: AI-generated application vignette abstracting Mycoplasma cell wall absence
- B1.3: Unnatural AI phrasing synthesizing disparate textbook facts
- A5.1: Artificial question stem with templated semicolon-separated options
- B1.2: AI paraphrasing of NCERT text ('resist destruction', 'persist to form')
- B3.1: Distractors mechanically combine cell covering terms across different NCERT groups
- B3.2: Synthetic stem with unrelated NCERT concepts chosen as distractors
