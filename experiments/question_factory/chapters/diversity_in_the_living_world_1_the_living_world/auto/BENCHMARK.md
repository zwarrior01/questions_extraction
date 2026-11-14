# Benchmark against real exam questions

110 generated questions judged side by side with real ones of the same kind (Gemini).

- realism (1-5): average 3.42; 2: 8, 3: 65, 4: 20, 5: 17
- difficulty against the real ones: easier 51, similar 48, harder 11
- exam fit: NEET 87, school only 23

## Blind test (real and generated mixed, unlabelled)

- generated questions spotted as generated: 91% of 55
- real questions wrongly called generated: 27% of 55
- (a perfect disguise gives about the same rate for both)

## Most common tells

- options not in exam style (11)
- implausible distractors (3)
- uses salt crystal enlargement rather than ncert examples like mountains or sand dunes (1)
- options describe mechanisms informally ('formed within') instead of using standard terminology like intrinsic growth (1)
- simplistic distractors with extreme qualifiers ('only in the seedling') make elimination trivial (1)
- question stem gives away the answer by stating that cell division increases individual number (1)
- stem ends in an informal worksheet-style prompt ('this links growth with:') (1)
- defines fragmentation in the question stem ('broken pieces... develop into new'), giving away the answer (1)
- reads like a definition-matching worksheet prompt rather than a competitive entrance exam question (1)
- uses critical-thinking and philosophical terminology ('which claim is refuted by...') uncommon in neet (1)
- explicitly specifies 'metabolically active' in the stem to establish living status, which real exam questions leave implicit (1)
- options are phrased as general claims rather than standard ncert defining-feature statements (1)
- meta-reference to 'ncert usage' in stem (1)
- tautological correct option ('self-consciousness' -> 'awareness of oneself') (1)
- options not in exam style (distractors list specific stimuli rather than properties) (1)

## Lowest realism

- D3.2-s2 (2, easier, school only): Three of the four options pair a genus with its specific epithet rather than two distinct genera, allowing students to eliminate them on grammatical form alone without knowing family taxonomy.
- D3.3-s2 (2, easier, school only): Assertion and Reason are drawn from completely unrelated sections of the chapter, removing any nuance in evaluating whether R explains A.
- E1.1-s2 (2, easier, school only): The distractors are cartoonishly implausible (mentioning DNA sequences and living plants), allowing effortless elimination without knowing herbarium label specifications.
- E1.2-s2 (2, easier, school only): Real entrance exams test exact numerical dimensions (41.5 × 29 cm or 16.5 × 11.5 inches) rather than coarse verbal approximations of aspect ratio.
- D2.3-s2 (2, easier, school only): The question is overly simplistic and unsuited for NEET due to awkward stem wording and implausible distractors that repeat the same taxonomic class twice.
- E1.3-s2 (2, easier, school only): The question tests basic herbarium preparation but includes absurd distractors like cultivating or rehydrating a dried plant, fitting only an elementary worksheet.
- E2.1-s2 (2, easier, school only): A basic definition-level question with an irrelevant distractor ('Aquarium') that belongs in a lower-school test rather than a competitive entrance exam.
- E2.3-s2 (2, easier, school only): Tests the concept of ex-situ conservation but features absurd distractors like preserving threatened live animals on sheets or in jars.
- A1.1 (3, easier, school only): While it tests the concept of intrinsic versus extrinsic growth, framing it around a salt crystal and using informal options makes it read like a school worksheet rather than a NEET exam question.
- A1.2 (3, easier, NEET): The question addresses the link between growth and reproduction in unicellular organisms, but the stem gives away the answer by explicitly stating that cell division increases individual number.
- A2.1 (3, easier, NEET): While accurately testing moss protonema reproduction from NCERT, the question essentially defines fragmentation in the stem, turning it into a simple vocabulary-matching exercise.
- A2.2 (3, similar, NEET): The question effectively tests why reproduction is not an all-inclusive defining feature of living organisms, but it frames the problem in philosophical claim-refutation language rather than standard NEET style.

## Why generated questions were spotted (blind test)

- A1.2: AI phrasing and synthetic distractor framing unicellular growth-reproduction equivalence.
- A1.3: AI-fabricated absurd false reason claiming sand dunes divide by cell division.
- A2.1: Synthetic definitional premise describing fragmentation of moss protonema.
- A2.2: Distinctive AI phrasing ('Which claim is refuted by...') on sterile mules.
- A1.1: Synthetic inquiry-style stem contrasting biological and crystal growth.
- A3.3: Stem includes giveaway 'prokaryotes' alongside nutrition modes; unnatural phrasing ('scheme').
- A3.2: Absurd distractor ('test tube has become a living organism') typical of synthetic LLM generation.
- A4.1: Bizarre, pseudo-philosophical AI distractors ('Self-conscious awareness of personal identity').
- A3.1: Clumsy qualifying clause in stem and irrelevant distractor concepts ('locomotion').
- B1.2: Unnatural phrasing ('genus–specific epithet combination') typical of synthetic question generation.
- A4.2: Prompt-leakage style ('In NCERT usage...') and artificial parallel distractors.
- B1.3: Artificial framing ('copying... into a handwritten record') and synthetic distractors.
- B2.1: Stilted, over-specified phrasing ('contrasting letters B and Z refer respectively to').
- B1.1: AI paraphrase of NCERT text using non-standard distractors ('Italicisation', 'Author abbreviation').
- B3.1: Formulaic 'Only...' distractor pattern
