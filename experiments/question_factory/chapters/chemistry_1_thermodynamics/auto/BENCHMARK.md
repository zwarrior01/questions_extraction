# Benchmark against real exam questions

58 generated questions judged side by side with real ones of the same kind (Gemini).

- realism (1-5): average 3.29; 1: 1, 2: 4, 3: 38, 4: 7, 5: 8
- difficulty against the real ones: harder 23, similar 20, easier 15
- exam fit: JEE Main 22, NEET 21, JEE Advanced 7, school only 6, none 2

## Blind test (real and generated mixed, unlabelled)

- generated questions spotted as generated: 38% of 58
- real questions wrongly called generated: 53% of 58
- (a perfect disguise gives about the same rate for both)

## Most common tells

- uses 'quasistatic' instead of standard indian exam terminology like 'reversible' (1)
- leaves sign convention for work and heat implicit in a chemistry context (1)
- reads like a general physics indicator-diagram problem rather than a chemistry exam question (1)
- explicitly directs students to neglect condensed-phase volume changes when all options are exclusively gaseous (1)
- uses formal iupac subscripts δrh and δru instead of standard δh and δu or δe (1)
- overly verbose stem compared to concise indian exam style (1)
- uses unnatural phrasing 'molar combustion internal energy' instead of 'heat of combustion at constant volume' or 'δu of combustion' (1)
- adheres to rigid three-significant-figure precision (0.0200 mol, 8.00 kj k⁻¹, 1.50 k) characteristic of us textbooks (1)
- options append 'because' explanations to conclusions rather than testing direct outcomes or using an assertion-reason format (1)
- uses formal university notation cₚ,ₘ and cᵥ,ₘ instead of standard cₚ and cᵥ (1)
- reads like a conceptual diagnostic physics question rather than an indian chemistry question (1)
- includes the redundant mathematical qualification 'where r > 1' when expansion already implies an increase in volume (1)
- options include explanatory clauses ('since...') rather than just naming the system type (1)
- stem explicitly defines the system boundary (1)
- uses the textbook thought experiment of halving a sample rather than asking for intensive properties directly (1)

## Lowest realism

- B5.3 (1, harder, none): Coupling enthalpy of dilution with Kirchhoff's temperature dependence in an abstract algebraic form is far outside the NEET/JEE syllabus and belongs in a university physical chemistry course.
- A2.4 (2, easier, school only): Tests the fundamental definition of enthalpy change for a non-ideal gas, but uses non-standard lowercase notation and remains purely algebraic where competitive exams set numerical problems.
- D1.3 (2, easier, school only): An overly simplified symbolic drill that spoon-feeds Δn_g and renames standard thermodynamic variables, fitting an introductory school worksheet rather than a competitive exam.
- E2.1 (2, similar, NEET): The question suffers from a major design flaw because two of the answer options are mathematically identical equations, and it lists thermodynamic identities rather than directly expressing the delivered work.
- C2.4 (2, similar, none): While applying Trouton's rule as a proportionality is straightforward, the topic is completely out of modern exam syllabi and suffers from awkward phrasing.
- A3.3 (3, similar, JEE Main): The term 'quasistatic' and the unstated sign convention for work reflect university physics textbooks rather than Indian chemistry exam style, which typically specifies reversible processes.
- A4.1 (3, similar, NEET): The stem includes an unnecessary disclaimer to neglect condensed phases even though all options are purely gaseous, and uses formal IUPAC subscripts rather than standard exam notation.
- A4.2 (3, similar, JEE Main): Indian competitive exams refer to 'heat of combustion at constant volume' or 'ΔU of combustion' rather than 'molar combustion internal energy', and rarely enforce rigid significant-figure formatting.
- A4.3 (3, similar, NEET): Real Indian papers present direct outcome choices or use the Assertion-Reason format rather than embedding explanatory 'because' clauses and university-level Cₚ,ₘ notation into each option.
- A1.1 (3, harder, school only): The question tests standard system classification, but the options provide explanatory justifications ('since...') and the stem explicitly defines the boundary, typical of a textbook exercise rather than a NEET/JEE question.
- A1.3 (3, similar, JEE Main): The question tests intensive properties through their operational definition of dividing a sample in half, which reads more like a textbook explanation than a typical direct NEET/JEE question.
- A2.2 (3, similar, NEET): The question correctly tests first-law sign conventions for paddle work, but frames the setup with formal textbook phrasing rather than standard exam phrasing.

## Why generated questions were spotted (blind test)

- A1.2: AI-style path vs state function formulation contrasting sign conventions.
- A1.4: AI-style multi-statement format with textbook truisms and simplistic distractors.
- A1.1: Options include explanatory clauses ('since...'), typical of AI generation.
- A1.3: AI-crafted hypothetical scenario testing intensive properties.
- A2.1: Synthetic numerical problem with options covering all four sign permutations.
- A3.3: AI generated referring to a missing/hallucinated p-V diagram; uses formal physics terminology (quasistatic).
- A4.4: Formal mathematical phrasing (r > 1) characteristic of synthetic textbook questions.
- A4.3: AI-style options containing self-contained justifications and formal molar subscripts.
- A4.1: Synthetic question with redundant condensed-phase disclaimer for purely gaseous reactions.
- A4.2: Synthetic question with neat round numbers and textbook phrasing (molar combustion internal energy).
- B2.3: Redundant premise ('identical combustion products' for isomers), parametric variables (-a, -b), and typical LLM phrasing ('Which statement follows?').
- B2.4: Purely parametric/symbolic reformulation of a standard gas mixture problem, characteristic of AI-generated variants.
- B3.2: Unnatural syntax ('write p=...'), formal IUPAC bond dissociation notation D(X-Y), and textbook 'estimate' phrasing.
- B3.1: Synthetic question with variable A testing NCERT concepts using characteristic LLM phrasing ('What can be concluded...').
- D1.3: AI-generated with artificial variable substitutions and an unnatural explicit stoichiometry hint
