# Benchmark against real exam questions

137 generated questions judged side by side with real ones of the same kind (Gemini).

- realism (1-5): average 3.35; 1: 2, 2: 11, 3: 76, 4: 33, 5: 15
- difficulty against the real ones: similar 68, easier 45, harder 24
- exam fit: NEET 88, school only 22, JEE Main 19, JEE Advanced 5, none 3

## Blind test (real and generated mixed, unlabelled)

- generated questions spotted as generated: 35% of 60
- real questions wrongly called generated: 52% of 60
- (a perfect disguise gives about the same rate for both)

## Most common tells

- options not in exam style (4)
- states many assumptions real papers leave implicit (3)
- uses a generic hypothetical reaction instead of a real chemical system like fe³⁺/scn⁻ (1)
- states artificial conditions like 'without dilution' that real papers leave implicit (1)
- options bundle equilibrium shift with equilibrium constant invariance in worksheet style (1)
- states assumptions real papers leave implicit (such as both pure solids remaining after re-equilibration) (1)
- uses a generic formula mco₃ instead of actual substances like caco₃ or srco₃ (1)
- awkward option phrasing ('permanently') (1)
- unnatural terminology ('reacting-gas partial pressures') (1)
- options not in exam style (paired property combinations) (1)
- reads like a foreign textbook or ap chemistry question rather than an indian exam problem (1)
- options not in exam style (appends 'because' explanatory clauses instead of concise outcomes) (1)
- unidiomatic phrasing ('undergoing [reaction]') (1)
- uses hypothetical formula x₂y₄ instead of a real chemical reaction like n₂o₄ or pcl₅ (1)
- unusually wordy stem (1)

## Lowest realism

- C4.2-s2 (1, easier, none): Formal charge balance equations belong to college-level analytical chemistry and would never appear as a standalone MCQ in NEET or JEE.
- E3.3-s2 (1, easier, none): The question relies on analytical chemistry conventions ('pF = −log([F⁻]/1 M)', 'residual free calcium') that are completely outside the scope of Indian entrance exams.
- C2.5 (2, easier, school only): The absurd distractor and trivial options completely spoil a classic exam question, reducing it to elementary school level.
- B3.2-s2 (2, easier, school only): The question trivializes the concept by stating the trend directly without numbers, and the options contain absurd, self-contradictory distractors.
- A4.1-s2 (2, easier, school only): A basic qualitative check that directly compares given values of Qc and Kc, reading like an American college textbook question rather than a NEET/JEE problem.
- A4.2-s2 (2, similar, school only): The qualifying phrase 'under the stated concentration convention' is pedantic textbook jargon that would never appear in an Indian exam, despite testing the standard NCERT concept of reaction extent.
- A4.3-s2 (2, easier, school only): Giving ΔG° pre-factored as −RT ln 25 trivializes the problem into direct inspection without calculation, and the phrasing 'dimensionless equilibrium constant' is overly academic.
- C1.2-s2 (2, easier, school only): Far too basic for competitive exams, testing an introductory definition and throwing in an arbitrary distractor not even present in the equation.
- C1.4-s2 (2, easier, none): Fails as an exam question because it offers an incomplete explanation for the leveling effect and includes an absurd distractor claiming protonless anions donate protons.
- C4.4-s2 (2, harder, JEE Main): While diprotic acid equilibrium with a strong acid common ion is classic JEE Main material, calling the solution an 'acid bath' and spoon-feeding the approximations makes it read like a guided textbook problem.
- D3.3-s2 (2, similar, JEE Main): While testing the standard [OH⁻] expression for a weak acid–strong base salt, the phrase 'leading hydrolysis result' is completely foreign to Indian entrance examinations.
- D5.1-s2 (2, easier, school only): A trivial qualitative check with a nonsensical distractor ('Neither form is present') that belongs on a school worksheet rather than an entrance exam.

## Why generated questions were spotted (blind test)

- A1.3: Synthetic question style with telltale AI distractor reasoning
- A1.2: Uses AI-typical phrasing like 'headspaces' and condensed phases
- A1.1: Synthetic textbook-style prompt with slight stem-option category mismatch
- A1.4: Cleanly constructed synthetic conceptual puzzle with modern textbook phrasing
- A3.4: Unidiomatic syntax ('mixed for') and IUPAC 'total gas amount' phrasing are characteristic of AI generation.
- A4.3: Artificial problem design with pedantic 'dimensionless' phrasing and redundant temperature (350 K).
- A4.2: Unconventional 'U ⇌ V' placeholder symbols and formal phrasing ('much smaller than unity') typical of LLM generation.
- A4.1: Overly formal academic phrasing ('instantaneous reaction quotient', 'spontaneous net change') typical of AI.
- E1.1: Synthetic pedantic phrasing ('without hydrolysis', 'concentration solubility product').
- D5.1: Synthetic prompt style defining formal variable 'let r = ...' for indicator ratio.
- D3.3: AI-generated formal phrasing; uses (14 + pKa + log c)/2 instead of standard NCERT 7 + 0.5(pKa + log c).
- D4.2: AI style specifying rigorous formal approximation bounds (K1 >> K2, cK2 >> Kw).
- D4.1: Synthetic question template using formal notation 'BH^+A^-' and 'usual approximation' qualifiers.
- E2.3: Synthetic conceptual question with modern AI phrasing like thermodynamic Ksp.
- E1.2: AI-generated phrasing with pedantic 'non-hydrolysing' and 'concentration solubility product'.
