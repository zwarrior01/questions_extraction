# Benchmark against real exam questions

184 generated questions judged side by side with real ones of the same kind (Gemini).

- realism (1-5): average 3.52; 1: 2, 2: 14, 3: 92, 4: 39, 5: 37
- difficulty against the real ones: similar 89, easier 52, harder 43
- exam fit: NEET 166, school only 15, none 3

## Blind test (real and generated mixed, unlabelled)

- generated questions spotted as generated: 87% of 60
- real questions wrongly called generated: 43% of 60
- (a perfect disguise gives about the same rate for both)

## Most common tells

- options not in exam style (7)
- states many assumptions real papers leave implicit (4)
- odd numbers (3)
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

## Lowest realism

- B1.3-s2 (1, easier, none): A severely flawed question with category errors in the distractors and a stem that leaks the correct answer.
- D5.2-s2 (1, easier, none): The stem explicitly defines relaxation as the remainder of the cycle and reduces to trivial subtraction with arbitrary numbers, testing no biological understanding.
- A2.5-s2 (2, easier, school only): The stem fatally gives away that the cells swell and burst, making all distractors logically incompatible with the question itself and reducing it to a trivial school exercise.
- A4.2-s2 (2, easier, NEET): The stem leaks the answer by specifying 'venous blood' while distractors end in arteries, and the pathway notation lacks consistent starting points.
- A1.3-s2 (2, easier, school only): States the 55% figure explicitly in the stem and uses an atypical blood volume, turning a biological fact into an elementary arithmetic exercise.
- A3.4-s2 (2, easier, school only): Avoids standard NCERT terminology (diapedesis) and exhibits category confusion regarding formed elements, making it suitable only for school-level assessments.
- B4.3-s2 (2, easier, school only): The correct option vaguely describes the process instead of naming thromboplastin or thrombokinase, making the answer obvious without requiring factual recall.
- C1.1-s2 (2, easier, school only): A trivial definition-level question where the stem gives away the answer and all three distractors are merely rewordings of an open circulatory system.
- C2.2-s2 (2, easier, school only): The question uses superficial clinical phrasing but is trivial because the stem literally defines 'interventricular' as the wall between the ventricles.
- C3.6-s2 (2, easier, school only): The stem is grammatically clumsy and asking for the cusp count of the tricuspid valve makes two of the options trivially discardable.
- D1.2-s2 (2, easier, NEET): The inclusion of an anatomically impossible distractor—semilunar valves opening into the atria—would never pass review for a real NEET exam.
- D1.4-s2 (2, easier, NEET): Specifying the starting phase in the stem instantly eliminates two options that begin with different phases, which real exam setters would never do.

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
