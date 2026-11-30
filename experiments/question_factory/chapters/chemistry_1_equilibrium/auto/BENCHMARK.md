# Benchmark against real exam questions

76 generated questions judged side by side with real ones of the same kind (Gemini).

- realism (1-5): average 3.33; 1: 1, 2: 3, 3: 48, 4: 18, 5: 6
- difficulty against the real ones: similar 38, harder 20, easier 18
- exam fit: NEET 49, JEE Main 15, school only 8, JEE Advanced 3, none 1

## Blind test (real and generated mixed, unlabelled)

- generated questions spotted as generated: 35% of 60
- real questions wrongly called generated: 52% of 60
- (a perfect disguise gives about the same rate for both)

## Most common tells

- states many assumptions real papers leave implicit (4)
- options not in exam style (4)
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

- C4.2 (1, harder, none): Tests systematic equilibrium treatment and fractional compositions from university analytical chemistry, completely outside the scope of NEET and JEE.
- A1.3 (2, easier, school only): The question reads like a high-school worksheet because it explicitly states that helium is inert and embeds qualitative explanations directly inside the answer options.
- D3.1 (2, easier, school only): Spoon-feeds the answer by explicitly stating 'Methylamine is a weak base' and explaining the mechanism inside the stem, making it read like a school worksheet question.
- C2.5 (2, easier, school only): Dilutes a clever competitive exam question on normality into a wordy qualitative worksheet item while inappropriately introducing the concept of activity.
- B1.1 (3, similar, NEET): Real exam questions use concrete colored systems like Fe³⁺/SCN⁻ rather than generic ions, and test shift and K-invariance separately rather than bundled together.
- B1.2 (3, easier, NEET): Real papers use actual metal carbonates like CaCO₃ and leave the survival of both solid phases implicit rather than stating it as an explicit condition.
- B2.2 (3, harder, JEE Main): Real Indian exam questions ask whether the equilibrium shifts rather than querying paired thermodynamic properties with unnatural phrasing like 'reacting-gas partial pressures'.
- B2.3 (3, similar, NEET): Real exams use actual reactions such as PCl₅ or N₂O₄ and provide simple one-word options rather than appending explanatory 'because' clauses.
- A1.1 (3, easier, NEET): The question tests the dynamic nature of equilibrium, but the stem is unnecessarily wordy and asks about molecular behavior while the correct option describes macroscopic reaction rates.
- A1.2 (3, harder, JEE Main): The concept of volume-independent vapour pressure in condensed-phase equilibria is solid JEE material, but the term 'headspaces' is foreign to Indian competitive exam papers.
- A2.1 (3, similar, NEET): A standard heterogeneous equilibrium problem that over-specifies that solids are pure and spells out 'concentration equilibrium constant' instead of using Kc.
- A3.4 (3, similar, NEET): The underlying concept of mole conservation for a Delta n = 0 reaction is standard for NEET, but the phrasing reads like a textbook translation rather than an authentic exam question.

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
