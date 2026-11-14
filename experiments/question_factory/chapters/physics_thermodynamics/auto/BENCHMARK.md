# Benchmark against real exam questions

68 generated questions judged side by side with real ones of the same kind (Gemini).

- realism (1-5): average 3.34; 2: 3, 3: 43, 4: 18, 5: 4
- difficulty against the real ones: similar 33, easier 28, harder 7
- exam fit: NEET 37, JEE Main 22, school only 5, JEE Advanced 2, none 2

## Blind test (real and generated mixed, unlabelled)

- generated questions spotted as generated: 99% of 68
- real questions wrongly called generated: 15% of 68
- (a perfect disguise gives about the same rate for both)

## Most common tells

- states 'quasi-statically', an assumption real exam papers leave implicit (2)
- provides the formula ds=δq_rev/t in the stem (2)
- phrasing 'with q denoting...' rather than standard exam phrasing 'if q and w denote...' (1)
- pairs work and heat rather than internal energy and heat (1)
- directly gives the product pv instead of separate p and v coordinates or a p-v diagram (1)
- uses hyphenated 'rigid-diatomic' rather than 'diatomic gas' (1)
- uses a generic unnamed liquid with rounded numbers instead of water with physical constants (1)
- supplies heat absorbed and volume expansion directly rather than requiring latent heat and density calculations (1)
- states assumptions real papers leave implicit like 'neglecting interaction energy' (1)
- awkward phrasing 'equal mole numbers' instead of 'equal moles' (1)
- uses hyphenated 'rigid-diatomic' (1)
- uses textbook term 'mass-specific heat capacities' instead of indian exam phrasing 'specific heats per unit mass' (1)
- uses lowercase c_p and c_v notation instead of capitalized c_p and c_v (1)
- uses textbook phrasing like 'at fixed number density' rather than specifying a rigid container (1)
- artificially doubles molecular mass while holding molecular diameter constant (1)

## Lowest realism

- D1.3 (2, easier, school only): This question tests rudimentary textbook definitions rather than First Law relationships and completely departs from standard NTA matching formats.
- G3.3 (2, easier, none): The topic is outside the NEET/JEE syllabus and the stem spoon-feeds the inequality itself, leaving only a trivial matching of equality versus strict inequality.
- E3.3 (2, similar, none): A textbook formula recall question on the Otto cycle that falls outside the NEET/JEE Main syllabus and does not fit the problem-solving style of JEE Advanced.
- B3.1 (3, easier, NEET): Real exam questions provide coordinates on a P-V diagram or separate pressure and volume values rather than spoon-feeding pre-calculated PV values.
- B3.2 (3, easier, NEET): Real exam problems on phase change are grounded in real substances like boiling water with latent heat, rather than directly supplying heat and volume change for an anonymous liquid.
- B3.3 (3, similar, NEET): Explicitly states an assumption that real exam papers leave implicit for ideal gases, alongside non-standard phrasing like 'equal mole numbers'.
- A3.1 (3, harder, JEE Main): It combines kinetic pressure and mean free path dependencies into one problem, but reads like a textbook drill due to artificial parameter constraints.
- A3.2 (3, easier, JEE Main): By explicitly providing the internal energy formula, it trivializes what would otherwise be a good conceptual question about real gases.
- A3.3 (3, easier, JEE Main): The question unnecessarily defines the bulk modulus formula, which competitive exam questions expect students to know from memory.
- A3.4 (3, easier, school only): An elementary school-level question identifying a heating curve plateau, lacking the analytical depth seen in NEET or JEE.
- B1.2 (3, easier, school only): The informal use of 'route' instead of 'path' and the omission of an indicator diagram give this the feel of an introductory school worksheet rather than a competitive exam question.
- B2.1 (3, similar, NEET): The trapezoidal area calculation is standard for NEET, but explicitly stating 'quasi-statically' and phrasing the question as 'Its work is:' are clear textbook tells.

## Why generated questions were spotted (blind test)

- A2.2: Synthetic problem with awkward LLM labeling of isobars as 'p' and 'q' for 'P_p/P_q'.
- A1.1: Pedagogical AI formulation testing Zeroth Law using abstract objects X, Y, and Z.
- A1.3: Unnatural pedantic LLM phrasing ('without changing its state locally') testing intensive properties.
- A1.2: Standard LLM multi-statement conceptual problem on state versus path functions.
- A2.1: Formulaic AI-generated numerical with round numbers testing Gay-Lussac's law.
- A3.1: Synthetic multi-concept question with classic 2x2 AI options
- A2.3: Clean synthetic problem with symmetric integer coordinates
- A3.4: AI generated question hallucinating an unprovided graph
- A3.3: AI hallucination calling PV^3=A isothermal and defining B
- A3.2: AI generated textbook style with combinatorial options
- B2.2: Formulaic phrasing ('quasi-statically', 'b is positive') and typical AI distractor generation.
- B1.3: Synthetic combination of power rates (W) and First Law with evenly spaced distractors.
- B2.1: AI-style text coordinates replacing a diagram, plus 'quasi-statically' and terse phrasing.
- B1.2: Uses 'route' instead of standard Indian 'path', with systematic sign-error distractors.
- B1.1: Hallmark AI sign-permutation distractors (±70 ±25) and 'closed system' phrasing.
