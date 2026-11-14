# Benchmark against real exam questions

158 generated questions judged side by side with real ones of the same kind (Gemini).

- realism (1-5): average 3.69; 2: 3, 3: 82, 4: 34, 5: 39
- difficulty against the real ones: similar 85, easier 56, harder 17
- exam fit: NEET 147, school only 11

## Blind test (real and generated mixed, unlabelled)

- generated questions spotted as generated: 83% of 60
- real questions wrongly called generated: 32% of 60
- (a perfect disguise gives about the same rate for both)

## Most common tells

- options not in exam style (11)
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
- recycles only two diseases in a 2x2 permutation instead of presenting four distinct disease-group pairs (1)
- stem phrasing 'disease–protozoan group combination' is slightly non-standard compared to typical neet 'correctly matched' phrasing (1)
- includes an implausible, nonsensical distractor ('contraction of a fungal mycelium') from kingdom fungi (1)
- distractors represent entire taxonomic categories rather than plausible alternative feeding mechanisms (1)

## Lowest realism

- B5.1 (2, easier, school only): This is an elementary middle-school science question testing pseudopodia and phagocytosis that is far too basic for NEET.
- E4.3-s2 (2, similar, NEET): While the question targets Whittaker's five-kingdom classification, the options are severely compromised by non-standard causal clauses, circular reasoning in the correct choice, and an inaccurate distractor.
- D1.3-s2 (2, easier, school only): While testing a valid NCERT symptom, the distractors are absurdly irrelevant biological phenomena, making it suitable only for school-level tests.
- A5.1 (3, similar, NEET): While testing essential NCERT facts about Mycoplasma, the clinical phrasing 'compatible with' and semicolon-separated options make it read like a study worksheet rather than an authentic NEET question.
- A5.2 (3, similar, NEET): The question sets up a pharmacological premise but awkwardly asks which organism lacks the target structure rather than testing drug susceptibility, reading like a textbook comprehension drill.
- B1.1 (3, similar, NEET): The question correctly tests Whittaker's kingdom Protista, but its riddle-like formulation and omission of NCERT's 'well-defined nucleus' reflect a school worksheet style.
- B1.3 (3, easier, NEET): The item combines two NCERT clues in a synthetic question format using paraphrased language, making it substantially easier than the rigorous comparison questions.
- B5.3 (3, easier, school only): Directly assesses an NCERT line on Paramecium feeding, but includes an absurd distractor ('Contraction of a fungal mycelium') that would never appear in a competitive exam.
- C1.1 (3, easier, school only): Uses college textbook phrasing ('true fungi') and features an overly simplistic incorrect option rather than testing nuanced cell wall biochemistry like real NEET questions.
- A1.1 (3, similar, NEET): Tests standard distinctions between Monera and Protista, but the 'feature pair' phrasing and semicolon-separated options reflect a textbook worksheet style.
- A1.2 (3, similar, NEET): Targets standard NCERT facts on bacterial shape and flagellar motility, but the stilted stem and paired semicolon options read like a classroom drill.
- A2.1 (3, similar, NEET): Tests standard NCERT archaebacterial habitats, but uses textbook review phrasing rather than standard NEET matching conventions.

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
