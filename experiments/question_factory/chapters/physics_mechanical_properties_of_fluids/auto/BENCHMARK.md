# Benchmark against real exam questions

98 generated questions judged side by side with real ones of the same kind (Gemini).

- realism (1-5): average 2.85; 1: 6, 2: 16, 3: 63, 4: 13
- difficulty against the real ones: similar 46, easier 29, harder 23
- exam fit: NEET 52, school only 17, JEE Main 17, none 7, JEE Advanced 5

## Blind test (real and generated mixed, unlabelled)

- generated questions spotted as generated: 100% of 98
- real questions wrongly called generated: 1% of 98
- (a perfect disguise gives about the same rate for both)

## Most common tells

- states many assumptions real papers leave implicit (24)
- unusually long stem (8)
- options not in exam style (4)
- unusual terminology ('simple bernoulli equation') (1)
- states pedantic conditions real papers leave implicit ('with no leaks') (1)
- reads like a textbook conceptual check (1)
- unusual phrasing ('without appreciable viscosity') where real papers use 'ideal fluid' or omit viscosity (1)
- purely verbal description of geometry where real papers typically provide a diagram (1)
- tests a textbook problem-solving tip rather than a physical principle (1)
- reason is a trivial algebraic identity rather than a physical law (1)
- untypical phrasing ('referred to the same atmosphere') (1)
- uses engineering terminology ('static pressure') rather than ncert's standard 'pressure' (1)
- coordinates are stated explicitly in the stem instead of being read from the graph (1)
- states many assumptions real papers leave implicit ('neglect viscosity, contraction and motion of the free surface') (1)
- uses fluid engineering terminology ('sharp-edged outlet', 'contraction') absent from neet/jee (1)

## Lowest realism

- A3.4 (1, easier, none): With comical distractors like gravity pulling upward and changing SI units, this would never appear on any competitive or school physics exam.
- D3.3 (1, easier, none): Wind tunnel dynamic similitude is an undergraduate engineering topic that lies entirely outside NEET, JEE, and school syllabi.
- C2.3 (1, easier, school only): A trivial qualitative question on Newton's third law that belongs on an introductory middle or high school worksheet rather than a competitive entrance exam.
- A3.4-s2 (1, easier, none): A qualitative conceptual question critiquing a student's reasoning in the style of AP Physics, completely alien to NEET and JEE.
- B3.2-s2 (1, easier, none): The assertion is a contrived sanity check on gauge pressure references that would never be set as an Assertion-Reason question in a competitive exam.
- E3.2-s2 (1, harder, none): Requiring an inverse cosine calculation evaluated in decimal radians without a calculator makes this completely unsuitable for any Indian exam.
- A1.3 (2, easier, school only): Uses vocational engineering terminology ('testing jig') and non-cancelling arithmetic for a formula (P = F/A) that is far too basic for NEET or JEE.
- B1.2 (2, harder, school only): A textbook-style trick question testing work conservation in simple machines with an awkward, contradictory disclaimer about piston heights.
- B2.1 (2, easier, school only): A qualitative textbook definition question suitable for school board exams rather than a competitive exam MCQ.
- D3.2 (2, similar, school only): Providing Poiseuille's formula directly in the stem and citing 'entrance effects' makes this read like a school worksheet rather than a competitive entrance exam.
- A1.3-s2 (2, easier, school only): A rudimentary middle-school P = F/A exercise with tedious arithmetic that would not appear in competitive entrance exams.
- F3.3 (2, harder, JEE Advanced): An artificial coupled pneumatic-capillary problem that compromises its exam viability by spoon-feeding the geometric relation and relying on a contrived restraint mechanism.

## Why generated questions were spotted (blind test)

- A2.2: Synthetic phrasing with clean unicode exponents, typical of AI generation.
- A1.1: Generic conceptual question with textbook/LLM phrasing unlike Indian exams.
- A1.3: Uses engineering terminology ('testing jig') never found in NEET/JEE papers.
- A2.1: AI-generated hydrostatic problem with clean unicode units and synthetic distractors.
- A1.2: AI-generated assertion-reason question with non-standard option phrasing.
- A2.3: Synthetic phrasing and unicode unit notation (kg m⁻³, m s⁻²)
- A3.4: AI narrative phrasing with nonsensical distractor options
- A3.2: Synthetic template problem with unicode units (kg m⁻³)
- A3.1: Synthetic phrasing, unicode units, and explicit qualification clauses
- A3.3: Elaborate synthetic scenario with unicode units and boundary clauses
- B2.2: AI-generated variation with pedantic flow assumptions and unicode typesetting.
- B1.2: AI-generated work-conservation test with characteristic LLM disclaimers.
- B2.1: AI conceptual question featuring pedantic stagnation-point qualification.
- B1.1: Synthetic textbook-style hydraulic lift question with AI boilerplate disclaimers.
- B1.3: AI-crafted composite hydraulic problem with uniform unicode notation.
