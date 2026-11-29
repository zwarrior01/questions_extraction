# Benchmark against real exam questions

60 generated questions judged side by side with real ones of the same kind (Gemini).

- realism (1-5): average 3.40; 1: 1, 2: 6, 3: 31, 4: 12, 5: 10
- difficulty against the real ones: similar 31, easier 15, harder 14
- exam fit: NEET 54, school only 5, none 1

## Blind test (real and generated mixed, unlabelled)

- generated questions spotted as generated: 87% of 60
- real questions wrongly called generated: 43% of 60
- (a perfect disguise gives about the same rate for both)

## Most common tells

- states assumptions real papers leave implicit ('ignoring rh') (1)
- clinical specification ('donate red cells' rather than 'donate blood') (1)
- states explicit scope qualification ('within abo red-cell compatibility') where real exams speak generally of blood transfusion (1)
- specifies 'red cells' rather than 'blood' (1)
- tests donor-antigen versus recipient-antibody pair matching which is rarely tested in this format in neet (1)
- reads like a physiology worksheet or medical school drill (1)
- unusual stem structure ('human erythrocytes lack rh antigen.') rather than defining the individual or condition (1)
- options introduce artificial cross-system distractors linking rh to abo (1)
- uncharacteristic phrasing ('which profile correctly combines...') unsuited to standard neet question stems (1)
- aggregates three separate numerical parameters into composite options instead of testing them individually or via match-the-column (1)
- redundant structural constraint ('one granulocyte and one agranulocyte') since only one listed option contains phagocytic cells anyway (1)
- didactic phrasing that guides the student more than authentic neet questions (1)
- riddle-like two-sentence phrasing ending with 'which cell is it?' (1)
- uses non-ncert colloquial wording ('rare granulocyte') instead of standard textbook phrasing ('least abundant' or '0.5–1%') (1)
- uses p, q, r, s and 1, 2, 3, 4 labels instead of standard nta neet list-i (a, b, c, d) and list-ii (i, ii, iii, iv) conventions (1)

## Lowest realism

- A1.3 (1, easier, none): This is a trivial middle-school percentage calculation that requires no biological understanding and would never be set in any biology examination.
- C2.2 (2, easier, school only): The leading contrast and self-answering terminology make this question far too simple for NEET, making it suitable only for school-level exams.
- B1.3 (2, easier, school only): An elementary definitional question with bizarrely paired distractors that has no counterpart in competitive entrance exams and belongs only in a school worksheet.
- C3.3 (2, harder, NEET): The underlying physiological mechanism is correct, but the negative counterfactual phrasing and post-ejection terminology make it far too convoluted for a NEET paper.
- E2.3 (2, easier, school only): Reads like a lower-grade school worksheet question with conversational phrasing and transparently implausible distractors.
- D2.1 (2, easier, NEET): Defines stroke volume correctly for NEET, but spoon-feeds the concept by explicitly ruling out cardiac output in the question stem.
- E4.1 (2, easier, school only): Artificially combines a clinical reading with the trivial convention of systolic-diastolic order while citing NCERT, making it read like a school worksheet question.
- B2.1 (3, similar, NEET): The question tests standard universal donor recall but introduces textbook qualifications ('Ignoring Rh', 'red cells') that real NEET questions leave implicit.
- B2.2 (3, similar, NEET): An accurate Assertion-Reason item on universal recipients that is slightly weighed down by cautious textbook scoping ('Within ABO red-cell compatibility').
- B2.3 (3, harder, NEET): A sound conceptual question testing the immunology of agglutination, but framed as an analytical mechanism drill unlike typical NEET recall questions.
- B3.1 (3, harder, NEET): Tests the NCERT concept that anti-Rh antibodies are induced rather than innate, but uses an abrupt stem structure and artificial ABO distractors.
- A2.3 (3, harder, NEET): While all the numerical values are accurate NCERT facts, compiling them into a composite 'profile' question feels like a coaching summary worksheet rather than an authentic NEET exam question.

## Why generated questions were spotted (blind test)

- A1.2: Verbose synthetic rephrasing of standard serum definition
- A1.1: Artificial scenario-based wrapper around basic NCERT fact
- A1.3: Trivial synthetic math problem atypical of NEET biology
- A2.1: AI prompt phrasing style rather than standard 'respectively' format
- A3.1: Synthetic multi-condition constraint combining granulocyte classification with phagocytic function
- A3.2: Conversational riddle-style LLM phrasing ('Which cell is it?')
- A2.3: Synthetic multi-parameter 'profile' combination question typical of AI generators
- A4.1: Unnaturally convoluted AI phrasing ('megakaryocyte-derived fragments')
- A3.3: Non-standard match format lacking column headers with correct match as first option
- B1.3: Unnatural phrasing ('ABO classification directly identifies...'); typical AI-generated wording.
- B1.1: Template-style synthetic question identifying ABO blood group.
- B1.2: Uncharacteristic terminology ('ABO profile') characteristic of LLM generators.
- A4.2: Generic pathway question phrasing typical of AI biology generators.
- B2.2: Pedantic LLM phrasing ('Within ABO red-cell compatibility')
- B3.1: AI-generated question style on NCERT Rh antigen concepts
