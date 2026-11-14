# Benchmark against real exam questions

60 generated questions judged side by side with real ones of the same kind (Gemini).

- realism (1-5): average 3.40; 1: 2, 2: 4, 3: 32, 4: 12, 5: 10
- difficulty against the real ones: similar 33, easier 24, harder 3
- exam fit: NEET 50, school only 9, none 1

## Blind test (real and generated mixed, unlabelled)

- generated questions spotted as generated: 83% of 60
- real questions wrongly called generated: 32% of 60
- (a perfect disguise gives about the same rate for both)

## Most common tells

- options not in exam style (2)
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
- A2.3 (2, easier, school only): Explicitly citing NCERT in the stem and using basic eukaryotic features as distractors makes this suitable only for a school-level quiz rather than a competitive exam.
- C5.3 (2, easier, school only): The question gives away its own answer in the stem and includes an absurd distractor ('Monera') for a fungal class, making it suitable only for school-level tests.
- E4.1 (2, easier, NEET): Repeating Venus flytrap with contradictory attributes creates an obvious giveaway that makes the question far too easy and technically flawed for a competitive exam.
- E4.2 (2, easier, school only): An elementary textbook fill-in-the-blank question testing basic ploidy definitions that belongs in a school test rather than NEET.
- A5.1 (3, similar, NEET): While testing essential NCERT facts about Mycoplasma, the clinical phrasing 'compatible with' and semicolon-separated options make it read like a study worksheet rather than an authentic NEET question.
- A5.2 (3, similar, NEET): The question sets up a pharmacological premise but awkwardly asks which organism lacks the target structure rather than testing drug susceptibility, reading like a textbook comprehension drill.
- B1.1 (3, similar, NEET): The question correctly tests Whittaker's kingdom Protista, but its riddle-like formulation and omission of NCERT's 'well-defined nucleus' reflect a school worksheet style.
- B1.3 (3, easier, NEET): The item combines two NCERT clues in a synthetic question format using paraphrased language, making it substantially easier than the rigorous comparison questions.
- B5.3 (3, easier, school only): Directly assesses an NCERT line on Paramecium feeding, but includes an absurd distractor ('Contraction of a fungal mycelium') that would never appear in a competitive exam.
- C1.1 (3, easier, school only): Uses college textbook phrasing ('true fungi') and features an overly simplistic incorrect option rather than testing nuanced cell wall biochemistry like real NEET questions.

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
