# Benchmark against real exam questions

120 generated questions judged side by side with real ones of the same kind (Gemini).

- realism (1-5): average 3.71; 1: 1, 2: 2, 3: 55, 4: 35, 5: 27
- difficulty against the real ones: similar 63, easier 43, harder 14
- exam fit: NEET 105, school only 14, none 1

## Blind test (real and generated mixed, unlabelled)

- generated questions spotted as generated: 82% of 60
- real questions wrongly called generated: 35% of 60
- (a perfect disguise gives about the same rate for both)

## Most common tells

- omits standard 'which of the following' stem opener (2)
- options not in exam style (2)
- unconventional stem phrasing ('symmetry sequence applies') (1)
- arrow notation in options instead of standard 'respectively' format (1)
- paraphrases pseudocoelom rather than naming the anatomical condition directly (1)
- stem ends with a trailing article 'a' (1)
- implausible distractor 'spongocoel' for a triploblastic transverse body section (1)
- uses 'shown' rather than standard 'given below' or 'given diagram' (1)
- unusual stem phrasing ('establishes metamerism') (1)
- transparent distractors describing unrelated anatomical traits rather than competing segmentation concepts (1)
- inclusion of the key term 'segmentation' in only the correct option (1)
- uses informal colloquial term 'gut' instead of standard ncert terminology 'digestive system' or 'alimentary canal' (1)
- phrasing 'no separate anus' deviates from standard ncert definition ('single opening that serves as both mouth and anus') (1)
- category error in distractors: 'intracellular' refers to the mode of digestion rather than anatomical completeness of the digestive tract (1)
- sentence-completion format reads like an elementary worksheet fill-in-the-blank item rather than a competitive entrance question (1)

## Lowest realism

- B1.2-s2 (1, harder, none): Unsuitable for NEET due to non-NCERT cell types and a flawed distractor that mistakenly categorizes a cnidarian cnidocyte as a sponge cell.
- C3.3-s2 (2, easier, school only): The question is far too simplistic for a competitive entrance exam because it pairs specific mollusc genera with obvious diagnostic traits of entirely different phyla.
- E3.1-s2 (2, easier, school only): The distractors belong to entirely different vertebrate classes (fishes and mammals), rendering the question trivial and suited only for middle school science.
- A3.2 (3, similar, NEET): Directly tests NCERT diagrammatic body plans, but the trailing article 'a' in the stem and the biologically mismatched distractor 'spongocoel' give it a worksheet feel.
- A4.1 (3, easier, school only): Reads like a school worksheet question where obvious, non-competing distractors make identifying the textbook definition of metamerism trivial.
- A1.2 (3, easier, school only): The question uses informal terminology ('gut') and an irrelevant distractor category ('intracellular'), reading like an elementary school worksheet rather than a NEET question.
- A2.1 (3, similar, NEET): The options smartly employ NCERT's three classic radial symmetry representatives, but the stem relies on awkward and unscientific phrasing ('permits identical halves').
- A2.2 (3, easier, school only): The question uses developmentally inaccurate phrasing ('change distinguishes') and transparently absurd distractors, making it fit only a basic school worksheet.
- B2.1 (3, similar, NEET): While testing relevant NCERT cytology, the invented 'cell–capsule pair' phrasing and forced reference to Adamsia give it an artificial worksheet feel.
- B2.2 (3, similar, NEET): Tests a core NCERT fact on Obelia metagenesis, but the conversational phrasing 'by what mode?' and uncapitalized options give it a worksheet tone.
- B2.3 (3, similar, NEET): Tests high-yield NCERT examples for polyp and medusa body forms, but uses atypical phrasing ('Which association combines...') rather than the standard NEET match format.
- B3.1 (3, easier, NEET): Identifies Ctenophora using two prominent diagnostic traits, but substitutes exact NCERT terminology with informal paraphrasing and ends abruptly.

## Why generated questions were spotted (blind test)

- A1.2: Unnatural phrasing ('A gut has...') and category-mixing distractors
- A1.3: Algorithmic 2x2 combination derived directly from NCERT circulatory text
- A2.1: Robotic phrasing ('permits identical halves') for bilateral symmetry
- A2.2: Biological misconception phrasing ('Which change distinguishes...') typical of LLMs
- A1.1: Permutation-based distractor generation covering NCERT levels of organization
- A2.3: Unnatural phrasing ('Which symmetry sequence applies') characteristic of AI generation.
- A4.1: Artificial prompt phrasing ('Which feature establishes metamerism') testing NCERT definitions.
- A5.2: AI rephrasing of NCERT with odd distractors like regenerative
- A4.2: Formulaic semicolon-separated 2x2 grid typical of AI generation
- B1.2: Biologically inaccurate cell-skeletal pairings typical of LLM hallucination
- A5.1: Unnatural phrasing ('despite different common names') characteristic of LLM prompts
- B2.2: Synthetic 'by what mode' phrasing with 2x2 semicolon options
- B2.1: Unnatural 'cell–capsule pair' framing and en-dash styling
- B3.1: Condensed riddle-style phrasing combining NCERT Ctenophora traits
- B1.3: Generic multi-statement textbook factoid format
