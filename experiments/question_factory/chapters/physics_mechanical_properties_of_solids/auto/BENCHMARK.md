# Benchmark against real exam questions

135 generated questions judged side by side with real ones of the same kind (Gemini).

- realism (1-5): average 3.41; 3: 92, 4: 31, 5: 12
- difficulty against the real ones: similar 82, harder 35, easier 18
- exam fit: NEET 84, JEE Main 39, school only 8, JEE Advanced 4

## Blind test (real and generated mixed, unlabelled)

- generated questions spotted as generated: 97% of 98
- real questions wrongly called generated: 0% of 98
- (a perfect disguise gives about the same rate for both)

## Most common tells

- states many assumptions real papers leave implicit (17)
- states assumptions real papers leave implicit (9)
- unusually long stem (5)
- options not in exam style (3)
- options to three decimal places (2)
- states assumptions real papers leave implicit ('in the linear range') (2)
- uses textbook/engineering terminology ('opposite axial pulls') rather than standard exam phrasing (1)
- explicitly states 'is at rest' which exam questions typically leave implicit (1)
- uses p, q, r, s and 1, 2, 3, 4 instead of standard nta 'list-i' (a-d) and 'list-ii' (i-iv) labels (1)
- non-standard stem phrasing ('match each loading situation to the corresponding response') (1)
- elementary single-step division (δl/l) with no competitive exam depth (1)
- gratuitous qualifier ('under a small tensile load') where load is neither given nor used (1)
- reads like an introductory textbook worked example rather than an exam item (1)
- preamble over-specifies physical conditions ('for small deformations of a uniform material at fixed temperature') that exam papers take as given (1)
- uses roman numerals (i, ii, iii) instead of standard neet/jee statement labels (a, b, c or statement i/ii) (1)

## Lowest realism

- A2.2 (3, easier, school only): A trivial single-step division of extension by length that belongs in a Class 11 introductory textbook exercise rather than NEET or JEE.
- C1.2 (3, similar, NEET): The concept directly mirrors standard NCERT stress–strain comparison questions, but the stem relies on engineering textbook terminology and spells out curve conventions that real exam papers leave implicit.
- C2.1 (3, easier, school only): This is a basic school-level diagram labeling drill with unnatural phrasing like 'lettered landmarks' and arrow-chained options that would never appear in NEET or JEE.
- C3.1 (3, similar, NEET): Tests the standard NCERT definition of ductile versus brittle materials, but dresses it in wordy laboratory-test phrasing with an uncharacteristic prompt style ('Which inference is justified?').
- C3.2 (3, harder, JEE Main): A strong conceptual question probing the difference between elasticity and linearity in elastomers, though phrased like a physics education concept inventory with informal wording like 'stretched substantially'.
- D1.1 (3, similar, JEE Main): A standard shear modulus problem on a rectangular slab whose stem is overly pedantic about force distribution and elastic assumptions.
- D2.1 (3, similar, NEET): A straightforward bulk modulus calculation that reads like a textbook drill due to generic phrasing and an explicit small-compression disclaimer.
- B4.1 (3, similar, NEET): A standard thermal stress calculation burdened with textbook disclaimers about buckling, rigid supports, and linear elasticity that real exams leave implicit.
- B4.2 (3, harder, JEE Main): A classic composite-rod thermal stress problem suitable for JEE Main, but weighed down by defensive disclaimers about buckling and joint movement.
- B5.1 (3, harder, JEE Main): A solid inter-topical question linking circular motion to wire extension, but with academic phrasing ('to first order') alien to Indian competitive exams.
- B5.2 (3, harder, JEE Main): A realistic JEE Main numerical combining load and self-weight elongation, though cluttered with explicit disclaimers about lateral strain.
- C1.1 (3, easier, NEET): A basic Young's modulus calculation that fits NEET, though it redundantly spells out the graph coordinates in the stem.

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
