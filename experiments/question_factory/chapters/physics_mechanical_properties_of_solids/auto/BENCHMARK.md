# Benchmark against real exam questions

98 generated questions judged side by side with real ones of the same kind (Gemini).

- realism (1-5): average 2.96; 1: 2, 2: 13, 3: 70, 4: 13
- difficulty against the real ones: similar 54, harder 30, easier 14
- exam fit: NEET 54, JEE Main 27, school only 13, JEE Advanced 2, none 2

## Blind test (real and generated mixed, unlabelled)

- generated questions spotted as generated: 97% of 98
- real questions wrongly called generated: 0% of 98
- (a perfect disguise gives about the same rate for both)

## Most common tells

- states many assumptions real papers leave implicit (15)
- states assumptions real papers leave implicit (9)
- options not in exam style (5)
- unusually long stem (4)
- options to three decimal places (2)
- engineering context / textbook phrasing (2)
- odd numbers (2)
- states assumptions real papers leave implicit ('in the linear range') (2)
- uses textbook/engineering terminology ('opposite axial pulls') rather than standard exam phrasing (1)
- explicitly states 'is at rest' which exam questions typically leave implicit (1)
- reads like a lower-secondary worksheet scenario rather than a senior secondary competitive exam question (1)
- simplistic narrative stem ('which description follows from these observations?') (1)
- distractors include trivial or absurd choices (1)
- uses p, q, r, s and 1, 2, 3, 4 instead of standard nta 'list-i' (a-d) and 'list-ii' (i-iv) labels (1)
- non-standard stem phrasing ('match each loading situation to the corresponding response') (1)

## Lowest realism

- F2.2 (1, harder, none): Reads like a reading comprehension quiz for a structural engineering textbook rather than an exam problem, testing column buckling concepts outside the syllabus.
- F3.2-s2 (1, harder, none): This meta-question critiques textbook modeling assumptions using an inquiry-based student proposal format that would never appear in Indian competitive exams.
- A1.2 (2, easier, school only): An overly simplistic qualitative question testing basic elasticity versus plasticity at a middle-school worksheet level.
- D2.2 (2, easier, school only): Providing the governing formula and solution method in the stem turns this into a scaffolded school worksheet exercise rather than a genuine exam problem.
- B1.3 (2, harder, JEE Advanced): The multi-variable uncertainty propagation aligns with JEE Advanced experimental physics, but the formal metrology jargon ('first-order worst-case propagation', 'extension-gauge') never appears on Indian exam papers.
- E2.2 (2, harder, JEE Main): The fourth-power scaling concept fits JEE Main well, but expressing ratio options as rounded decimals (5.06, 0.198) is completely uncharacteristic of Indian competitive exams.
- A1.2-s2 (2, easier, school only): A descriptive question based on an everyday stamp-and-pad scenario that reads like a middle-school science worksheet rather than an exam problem.
- A3.2-s2 (2, similar, NEET): An Assertion-Reason problem on the classic steel-versus-rubber comparison that breaches standard exam conventions by including a fact-revealing preamble and an internal justification inside the Assertion.
- E3.2 (2, harder, school only): Reads like a British A-Level mechanics worksheet problem rather than a NEET/JEE question, requiring tedious quadratic equation solving for an elastic string.
- B1.2-s2 (2, similar, school only): Reads like a school practical worksheet with defensive lab-manual caveats rather than a competitive exam question.
- B1.3-s2 (2, harder, JEE Advanced): Addresses a valid experimental error topic for JEE Advanced but uses alien metrology jargon ('first-order worst-case propagation') and pre-packaged fractional errors.
- B5.2-s2 (2, harder, JEE Main): The concept of combined self-weight and end-load elongation is standard for JEE, but the contrived sensor context, legalistic strain caveats, and calculator-heavy four-decimal options are completely uncharacteristic of real exam papers.

## Why generated questions were spotted (blind test)

- A1.2: Synthetic conceptual phrasing and options typical of LLM generation
- A3.1: LLM-generated statement question with curly apostrophe and en-dash typography
- A1.1: AI-generated question using clean Unicode superscripts and math symbols
- A2.1: Synthetic matching question formatted inline by AI
- A2.2: Clean AI-generated calculation problem with Unicode notation
- B1.3: AI-generated with formal error propagation terminology never seen in NEET/JEE
- B1.1: AI-generated style with defensive physical caveats ('assume linear elasticity') and engineering terminology
- B1.2: AI-generated problem with redundant clean data and defensive constraint phrasing
- B2.1: AI-generated ratio problem featuring decimal approximations for fractions and defensive phrasing
- A3.2: AI-generated assertion-reason with unusual preamble and academic hedging ('respective linear regimes')
- B3.2: AI phrasing ('assume linear elasticity', 'light steel wires') with clean Unicode and textbook distractor design.
- B3.3: Synthetic variation of NCERT problem using AI algebraic notation (d_c/d_s) and shared constants.
- B2.2: AI-generated template question with paired labels (P and Q) and textbook qualification ('before loading').
- B2.3: Hallmark AI phrasing ('Both remain linearly elastic', 'axial tensile load') and algebraic ratio format.
- B3.1: AI generation hallmarks ('assume linear elasticity', 'Neglect wire weights') and shared material constants.
