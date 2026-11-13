# Benchmark against real exam questions

80 generated questions judged side by side with real ones of the same kind (Gemini).

- realism (1-5): average 3.21; 2: 8, 3: 52, 4: 15, 5: 5
- difficulty against the real ones: similar 49, easier 20, harder 11
- exam fit: NEET 49, JEE Main 19, school only 9, JEE Advanced 3

## Blind test (real and generated mixed, unlabelled)

- generated questions spotted as generated: 100% of 80
- real questions wrongly called generated: 5% of 80
- (a perfect disguise gives about the same rate for both)

## Most common tells

- states many assumptions real papers leave implicit (2)
- uses 'steady heat current' instead of 'rate of heat flow' (2)
- options include repetitive variable assignment ('k_eq = ') (2)
- uses non-standard phrasing 'temperature-fall rates' instead of 'rate of cooling' (2)
- uses academic phrasing like 'first-order time loss' (1)
- specifies an artificial time duration (8.0 × 10⁴ s) instead of standard periods like one day or one week (1)
- vague phrasing 'correct at one temperature' rather than stating a reference temperature (1)
- explicitly specifies 'rigid object' to artificially ignore object expansion instead of using standard objects like wood (1)
- gives away the direction of error in the prompt by asking for 'overestimate' (1)
- inconsistent option formats mixing standard decimal and scientific notation (1)
- uses abstract phrasing 'held at fixed length' instead of physical boundary conditions like 'clamped between rigid walls' (1)
- uses coordinate/tuple notation '(y, α) values are (...)' which is never used in indian competitive exams (1)
- explicitly states 'buckling is prevented', an assumption real papers leave implicit (1)
- clunky phrasing 'equal-area rods' instead of mentioning equal cross-sectional area (1)
- states assumptions real papers leave implicit ('with y and α unchanged and buckling prevented') (1)

## Lowest realism

- A4.2 (2, similar, JEE Main): The underlying physics is classic JEE Main material, but computer-style tuple notation and explicit buckling disclaimers make it uncharacteristic of a real exam.
- B2.3 (2, similar, NEET): The question tests standard steady-state heat balance but introduces undefined variables in the options and explicitly states assumptions that real exams leave implicit.
- B3.1 (2, similar, NEET): This is a standard method-of-mixtures calorimetry problem marred by unnatural phrasing, sentence fragments, and ambiguous syntax that would not pass peer review for a real exam.
- B3.2 (2, easier, school only): Offering qualitative interval options turns a standard quantitative mixture problem into an overly simple conceptual exercise uncharacteristic of NEET or JEE.
- B5.3 (2, easier, school only): Handing the formula directly to the student reduces the question to basic division, making it unsuitable for competitive exams.
- B3.3 (2, easier, school only): While testing a valid calorimetry error concept, the informal phrasing and absurd fourth option make it read like an introductory school worksheet rather than a competitive exam question.
- B3.4 (2, harder, school only): The question addresses practical calorimeter construction principles, but the verbose functional stem and bizarre distractor of a clamped heat sink do not match any Indian exam style.
- E3.4 (2, similar, JEE Advanced): The thin-shell cooling concept is a well-known JEE trick, but including 'to leading order in wall thickness' in an option introduces an academic perturbation style never found in JEE or NEET.
- A3.3 (3, easier, NEET): The concept is standard for NEET, but the artificial time duration and explicit mention of 'first-order' time loss give away that it is a synthetic worksheet problem.
- A3.4 (3, similar, NEET): While the tape measurement concept is classic NEET material, asking directly for the 'overestimate' removes the sign-trap, and specifying a 'rigid object' feels contrived.
- A4.3 (3, easier, NEET): A basic scaling problem that fits NEET, but it over-hedges with explicit caveats and uses overly verbose option choices.
- A4.4 (3, easier, NEET): A straightforward conceptual check on free thermal expansion lacking the deceptive numerical distractor trap typical of NEET/JEE questions on this topic.

## Why generated questions were spotted (blind test)

- A1.2: References a nonexistent graph; classic AI hallucination artifact.
- A2.1: Synthetic phrasing ('isotropic metal plate') and formulaic distractors.
- A1.1: Engineered numbers without scale units; typical LLM distractor pattern.
- A1.4: Classic AI phrasing ('regardless of their masses and materials').
- A1.3: Synthetic conceptual gas question with verbose AI distractors.
- A3.1: AI-generated question with clean Unicode exponents and synthetic textbook phrasing
- A2.3: AI-generated anisotropic crystal expansion problem with formal mathematical phrasing
- A2.4: AI-generated question with stereotypical LLM wording ('To first order...') and Unicode formatting
- A3.2: AI-generated conceptual question with characteristic LLM explanatory option distractors
- A2.2: AI-generated buoyancy and thermal expansion scenario with typical synthetic phrasing
- A4.2: Synthetic phrasing ('buckling is prevented', tuple notation) and systematic distractor ratios
- A4.3: AI pedantic phrasing ('buckling is prevented', 'with Y and α unchanged')
- A3.3: Artificial phrasing ('first-order time loss') and synthetic 8.0 × 10⁴ s duration
- A3.4: Synthetic caveat ('for a rigid object') and systematic distractor scaling
- A4.1: Synthetic thermal stress template with neat multiples (0.5x, 1x, 2x, 3x)
