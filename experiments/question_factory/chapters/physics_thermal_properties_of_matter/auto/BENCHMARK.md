# Benchmark against real exam questions

92 generated questions judged side by side with real ones of the same kind (Gemini).

- realism (1-5): average 3.39; 1: 1, 2: 2, 3: 60, 4: 18, 5: 11
- difficulty against the real ones: similar 54, easier 26, harder 12
- exam fit: NEET 59, JEE Main 21, school only 10, JEE Advanced 2

## Blind test (real and generated mixed, unlabelled)

- generated questions spotted as generated: 100% of 80
- real questions wrongly called generated: 5% of 80
- (a perfect disguise gives about the same rate for both)

## Most common tells

- states many assumptions real papers leave implicit (3)
- options not in exam style (2)
- uses 'steady heat current' instead of 'rate of heat flow' (2)
- options include repetitive variable assignment ('k_eq = ') (2)
- uses academic phrasing like 'first-order time loss' (1)
- specifies an artificial time duration (8.0 × 10⁴ s) instead of standard periods like one day or one week (1)
- vague phrasing 'correct at one temperature' rather than stating a reference temperature (1)
- explicitly specifies 'rigid object' to artificially ignore object expansion instead of using standard objects like wood (1)
- gives away the direction of error in the prompt by asking for 'overestimate' (1)
- inconsistent option formats mixing standard decimal and scientific notation (1)
- uses abstract phrasing 'held at fixed length' instead of physical boundary conditions like 'clamped between rigid walls' (1)
- states assumptions real papers leave implicit ('with y and α unchanged and buckling prevented') (1)
- options are full complete sentences ('it becomes four times as large') rather than concise phrases ('four times' or 'quadruples') (1)
- phrasing 'which claim about the rod is incorrect?' instead of standard 'which of the following statements is incorrect?' (1)
- formal mechanics phrasing such as 'axial constraint force' (1)

## Lowest realism

- A1.4-s2 (1, easier, school only): Testing that heat flows from hot to cold is middle-school science and far too elementary for a NEET or JEE paper.
- D1.1-s2 (2, easier, school only): Tests basic surface emissivity qualitatively, but the absurd 'Neither radiates' distractor and elementary tone make it fit only junior school worksheets.
- A1.2-s2 (2, easier, school only): Comparing a temperature interval using an additive offset alongside multiplicative ratios is physically inconsistent and typical of a flawed worksheet.
- A3.3 (3, easier, NEET): The concept is standard for NEET, but the artificial time duration and explicit mention of 'first-order' time loss give away that it is a synthetic worksheet problem.
- A3.4 (3, similar, NEET): While the tape measurement concept is classic NEET material, asking directly for the 'overestimate' removes the sign-trap, and specifying a 'rigid object' feels contrived.
- A4.3 (3, easier, NEET): A basic scaling problem that fits NEET, but it over-hedges with explicit caveats and uses overly verbose option choices.
- A4.4 (3, easier, NEET): A straightforward conceptual check on free thermal expansion lacking the deceptive numerical distractor trap typical of NEET/JEE questions on this topic.
- A5.1 (3, similar, NEET): A standard liquid overflow numerical whose explicit 'first-order' qualifier and SI scientific notation mark it as textbook-derived rather than exam-authentic.
- B2.2 (3, harder, JEE Main): While the two-stage calculation involving sensible heating followed by latent melting is authentic to JEE Main, the telegraphic phrasing and mass specification in kilograms make it read like a worksheet problem.
- B2.4 (3, similar, JEE Main): The underlying physics combining completely inelastic collision momentum conservation with ice melting is authentic to JEE Main, but the phrasing and unit presentation are distinctly textbook-like.
- B1.2 (3, similar, NEET): Tests the standard relation between heating curve slope and specific heat, but uses foreign worksheet phrasing rather than typical Indian exam language.
- B1.3 (3, similar, JEE Advanced): Captures a classic JEE Advanced conceptual problem on temperature-dependent heat capacity, but is framed with awkward phrasing and an overly academic distractor.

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
