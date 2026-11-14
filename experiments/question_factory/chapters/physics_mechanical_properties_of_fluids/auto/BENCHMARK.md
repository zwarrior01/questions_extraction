# Benchmark against real exam questions

161 generated questions judged side by side with real ones of the same kind (Gemini).

- realism (1-5): average 3.35; 2: 2, 3: 109, 4: 41, 5: 9
- difficulty against the real ones: similar 90, easier 42, harder 29
- exam fit: NEET 104, JEE Main 33, school only 15, JEE Advanced 8, none 1

## Blind test (real and generated mixed, unlabelled)

- generated questions spotted as generated: 100% of 98
- real questions wrongly called generated: 1% of 98
- (a perfect disguise gives about the same rate for both)

## Most common tells

- states many assumptions real papers leave implicit (25)
- options not in exam style (7)
- unusually long stem (6)
- imperative phrasing ('find the...') typical of textbook exercises (2)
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

## Lowest realism

- F3.3 (2, harder, JEE Advanced): An over-engineered and physically implausible problem coupling capillary action with Boyle's law, leading to an awkward surd answer characteristic of coaching puzzles.
- A1.3-s2 (2, easier, school only): A trivial calculation of pressure under stool legs that tests elementary solid mechanics rather than fluid mechanics and belongs strictly in a school exam.
- B2.3 (3, harder, NEET): Tests standard continuity and Bernoulli concepts, but uses foreign textbook phrasing such as 'simple Bernoulli equation' and 'with no leaks'.
- B3.2 (3, easier, school only): Reads like a textbook explanatory note rather than a genuine competitive exam question, as the reason is merely an algebraic truism.
- C1.1 (3, easier, NEET): A basic Torricelli plug-in problem whose stem needlessly enumerates engineering fluid mechanics assumptions that Indian exam papers always leave implicit.
- A1.1 (3, harder, school only): Reads like an introductory school textbook or worksheet question with an unnecessarily narrative setup for a basic fluid property.
- B1.1 (3, similar, NEET): A standard Pascal's law calculation suitable for NEET, though it explicitly states assumptions about friction, piston weights, and equal heights that real exams leave implicit.
- B1.3 (3, harder, JEE Main): A solid JEE Main multi-step problem coupling Pascal's principle with hydrostatic head, though real exams would not explicitly state that atmospheric pressure is identical on both pistons.
- A2.3 (3, easier, school only): A basic two-layer hydrostatic pressure calculation that reads like a Class 11 school worksheet problem rather than a competitive entrance exam question.
- A3.1 (3, similar, NEET): The underlying barometer comparison is standard NEET syllabus material, but explicitly specifying negligible vapour pressure and constant gravity is a textbook tell.
- A3.2 (3, easier, NEET): The question uses laboratory worksheet phrasing like 'test liquid' and artificially levels the mercury interfaces, which trivializes an otherwise standard U-tube manometer problem.
- A3.3 (3, harder, JEE Main): The two-stage liquid addition, explicit statement of standard assumptions, and expressing mercury separation in fractional meters make it read like an extended textbook problem.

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
