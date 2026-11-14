# Benchmark against real exam questions

55 generated questions judged side by side with real ones of the same kind (Gemini).

- realism (1-5): average 3.02; 1: 2, 2: 3, 3: 43, 4: 6, 5: 1
- difficulty against the real ones: easier 26, similar 21, harder 8
- exam fit: NEET 45, school only 8, none 2

## Blind test (real and generated mixed, unlabelled)

- generated questions spotted as generated: 91% of 55
- real questions wrongly called generated: 27% of 55
- (a perfect disguise gives about the same rate for both)

## Most common tells

- options not in exam style (6)
- states many assumptions real papers leave implicit (2)
- uses salt crystal enlargement rather than ncert examples like mountains or sand dunes (1)
- options describe mechanisms informally ('formed within') instead of using standard terminology like intrinsic growth (1)
- simplistic distractors with extreme qualifiers ('only in the seedling') make elimination trivial (1)
- question stem gives away the answer by stating that cell division increases individual number (1)
- stem ends in an informal worksheet-style prompt ('this links growth with:') (1)
- reason contains a scientifically absurd claim that a growing sand dune adds material through cell division (1)
- the false reason tests no plausible misconception, making the question trivially easy (1)
- defines fragmentation in the question stem ('broken pieces... develop into new'), giving away the answer (1)
- reads like a definition-matching worksheet prompt rather than a competitive entrance exam question (1)
- uses critical-thinking and philosophical terminology ('which claim is refuted by...') uncommon in neet (1)
- explicitly specifies 'metabolically active' in the stem to establish living status, which real exam questions leave implicit (1)
- options are phrased as general claims rather than standard ncert defining-feature statements (1)
- meta-reference to 'ncert usage' in stem (1)

## Lowest realism

- A1.3 (1, easier, none): The question is completely unviable because the Reason makes a biologically absurd statement about sand dunes undergoing cell division, which would never be set in any exam.
- A3.2 (1, easier, none): Fails to test the core NCERT distinction between living reactions and living organisms and includes absurd distractors that would never appear in an exam.
- B2.3 (2, easier, NEET): The question over-specifies legalistic nomenclature assumptions like conserved names while offering absurdly implausible distractors such as herbarium size.
- C2.2 (2, easier, NEET): While sibling species is a valid concept, the distractors are amateurish and scientifically implausible, making the question trivial.
- C3.1 (2, harder, NEET): The question tests a valid NCERT concept regarding hierarchy and classification difficulty, but suffers from awkward grammar and non-standard compound options.
- A1.1 (3, easier, school only): While it tests the concept of intrinsic versus extrinsic growth, framing it around a salt crystal and using informal options makes it read like a school worksheet rather than a NEET exam question.
- A1.2 (3, easier, NEET): The question addresses the link between growth and reproduction in unicellular organisms, but the stem gives away the answer by explicitly stating that cell division increases individual number.
- A2.1 (3, easier, NEET): While accurately testing moss protonema reproduction from NCERT, the question essentially defines fragmentation in the stem, turning it into a simple vocabulary-matching exercise.
- A2.2 (3, similar, NEET): The question effectively tests why reproduction is not an all-inclusive defining feature of living organisms, but it frames the problem in philosophical claim-refutation language rather than standard NEET style.
- A4.2 (3, easier, school only): Opening with an explicit reference to NCERT usage and defining self-consciousness almost tautologically makes this feel like a textbook comprehension drill rather than an exam question.
- B1.1 (3, easier, school only): The question tests the correct sequence of identification preceding nomenclature, but the distractors improperly mix typographic conventions with taxonomic steps.
- B1.2 (3, easier, school only): The convoluted phrasing asking what lies outside the genus-specific epithet combination turns a standard author citation concept into an awkward verbal deduction exercise.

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
