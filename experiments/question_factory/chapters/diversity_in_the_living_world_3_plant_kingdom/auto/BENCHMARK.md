# Benchmark against real exam questions

114 generated questions judged side by side with real ones of the same kind (Gemini).

- realism (1-5): average 3.89; 2: 3, 3: 46, 4: 26, 5: 39
- difficulty against the real ones: similar 60, easier 42, harder 12
- exam fit: NEET 94, school only 20

## Blind test (real and generated mixed, unlabelled)

- generated questions spotted as generated: 74% of 57
- real questions wrongly called generated: 30% of 57
- (a perfect disguise gives about the same rate for both)

## Most common tells

- options not in exam style (9)
- states many assumptions real papers leave implicit (3)
- phrases generation equivalence rather than direct ploidy or gametophyte/sporophyte naming (1)
- grammatically awkward stem ('p and q identify, respectively' instead of 'represent') (1)
- uses 'thalloid plant shown' instead of standard 'given figure' (1)
- distractors contain implausible features like 'true roots' that make elimination trivial (1)
- stem phrasing ('which association correctly distinguishes...') is unnatural for neet (1)
- options pair non-dispersal structures (rhizoids, gemma cups) with spore dispersal (1)
- asymmetric paired options rather than a standard match-the-column format (1)
- convoluted stem phrasing ('the stage immediately preceding an erect leafy moss shoot developing from a lateral bud is:') (1)
- reads like a textbook reading-comprehension exercise rather than an exam item (1)
- stem uses 'bryophyte–use association' instead of standard neet 'select the incorrect match' (1)
- contradictory options on peat (marchantia vs sphagnum) provide an immediate giveaway (1)
- awkward phrasing in stem ('reproductive combination') (1)
- unnatural grouping of asexual spore motility with sexual syngamy mode in options (1)

## Lowest realism

- D3.2-s2 (2, easier, NEET): The distractor 'archegonial neck exposed to rainwater' is overly descriptive and biologically inapplicable to Pinus, making 'pollen tube' stand out immediately.
- D3.3-s2 (2, easier, school only): The question uses a naive 2x2 grid containing biologically impossible choices like 'haploid zygotes', reducing it to an elementary school vocabulary drill.
- E1.3-s2 (2, easier, school only): The stem redundantly specifies a seed-bearing plant and is contradicted by distractors that include adult floral organs instead of embryonic structures.
- B2.2 (3, easier, NEET): A standard Marchantia diagram-labeling question marred by clumsy stem phrasing and easily eliminated distractors.
- B2.3 (3, similar, NEET): Targets a valid NCERT comparative concept but uses artificial paired options with non-dispersal structures as distractors.
- B3.1 (3, harder, NEET): Accurately tests the sequence of moss gametophyte development but relies on a clunky, reading-comprehension style stem.
- A3.2 (3, similar, NEET): Accurately tests NCERT reproductive traits of red algae, but frames them with unnatural coaching-worksheet phrasing rather than standard exam language.
- A3.3 (3, easier, school only): The absence of specific pigment names and the simplistic claim that chlorophyll is unnecessary make this read like an elementary school worksheet rather than a NEET question.
- A4.1 (3, harder, NEET): While the core concept of algal hydrocolloids is a NEET staple, the opening clause adds artificial narrative framing that real exam papers omit.
- A1.1 (3, easier, NEET): The question tests relevant NCERT content, but revealing the proteinaceous core in the stem simplifies it compared to standard pyrenoid questions.
- A2.1 (3, easier, NEET): Providing both fucoxanthin and mannitol in the stem overdetermines the class and reduces the question to a simple textbook recall item.
- D1.2 (3, easier, NEET): The phrase 'conifer leaf combination' reads like an informal worksheet prompt, and using diametrically opposite features makes eliminating incorrect options trivial.

## Why generated questions were spotted (blind test)

- A2.1: Synthetic multi-attribute prompt phrasing
- A2.2: Formulaic respectively-paired textbook question
- A1.2: Unnatural phrasing combining separate algal forms
- A1.3: Inverted NCERT definition with incongruous distractor
- A1.1: Synthetic academic phrasing on pyrenoid structure
- A2.3: Synthetic phrasing ('typical green algal') and attribute-permuted distractors.
- A4.1: Contrived scenario preamble ('required for two separate preparations') added to simple recall.
- A3.1: AI phrasing ('occurs characteristically in') and redundant distractor pairs from the same class.
- A3.3: AI Assertion-Reason question with an oversimplified, biologically naive false reason.
- A3.2: Synthetic question phrasing ('reproductive combination') with combinatorial distractor grid.
- A4.2: Synthetic multi-constraint stem, spaced em-dash formatting, and AI-style distractor design.
- B1.2: 'A dry interval' and 'most directly prevents:' are hallmark LLM/AP-style phrasing.
- A4.3: Biologically unnatural phrase 'algal association' and spaced em-dash formatting.
- B3.2: Unnatural 'bryophyte–use association' phrasing, em-dashes, and NCERT bullet-point synthesis typical of LLM generation.
- B3.1: Wordy prompt-style rephrasing of an NCERT sentence ending with a colon.
