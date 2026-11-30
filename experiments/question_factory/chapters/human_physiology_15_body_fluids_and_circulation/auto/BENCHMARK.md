# Benchmark against real exam questions

92 generated questions judged side by side with real ones of the same kind (Gemini).

- realism (1-5): average 3.66; 3: 53, 4: 17, 5: 22
- difficulty against the real ones: similar 49, harder 25, easier 18
- exam fit: NEET 90, school only 2

## Blind test (real and generated mixed, unlabelled)

- generated questions spotted as generated: 87% of 60
- real questions wrongly called generated: 43% of 60
- (a perfect disguise gives about the same rate for both)

## Most common tells

- states many assumptions real papers leave implicit (2)
- options not in exam style (2)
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

## Lowest realism

- B2.1 (3, similar, NEET): The question tests standard universal donor recall but introduces textbook qualifications ('Ignoring Rh', 'red cells') that real NEET questions leave implicit.
- B2.2 (3, similar, NEET): An accurate Assertion-Reason item on universal recipients that is slightly weighed down by cautious textbook scoping ('Within ABO red-cell compatibility').
- B2.3 (3, harder, NEET): A sound conceptual question testing the immunology of agglutination, but framed as an analytical mechanism drill unlike typical NEET recall questions.
- B3.1 (3, harder, NEET): Tests the NCERT concept that anti-Rh antibodies are induced rather than innate, but uses an abrupt stem structure and artificial ABO distractors.
- A2.3 (3, harder, NEET): While all the numerical values are accurate NCERT facts, compiling them into a composite 'profile' question feels like a coaching summary worksheet rather than an authentic NEET exam question.
- A3.2 (3, similar, NEET): Framing the question as a two-sentence riddle ending with 'Which cell is it?' and calling basophils 'rare' reflects informal study worksheet phrasing rather than NEET paper style.
- A4.1 (3, harder, NEET): The question turns a straightforward NCERT recall point into a two-step deduction by masking platelets as 'megakaryocyte-derived fragments', which is characteristic of coaching prep rather than actual NEET papers.
- C1.2 (3, similar, NEET): The question relies on arrow-flow notation and an over-explanatory clause typical of textbook study guides rather than the standard terminology of NEET.
- C1.3 (3, harder, NEET): Real NEET questions test these vertebrate heart facts directly without explicitly citing NCERT in the stem.
- A4.2 (3, similar, NEET): Tests NCERT lymphatic drainage into major veins, but the arrow-format options inconsistently mix tissue spaces and lymphatic vessels as starting points.
- B1.2 (3, similar, NEET): Tests standard NCERT antigen-antibody table knowledge for blood group O, but relies on clinical textbook phrasing like 'ABO profile' instead of Indian exam conventions.
- B3.3 (3, easier, NEET): The question tests the correct immunological purpose of Rhogam from NCERT, but the distractors are implausible and characteristic of a textbook worksheet rather than NEET.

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
