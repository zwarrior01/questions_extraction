# Benchmark against real exam questions

60 generated questions judged side by side with real ones of the same kind (Gemini).

- realism (1-5): average 3.77; 3: 31, 4: 12, 5: 17
- difficulty against the real ones: similar 35, easier 13, harder 12
- exam fit: NEET 57, school only 3

## Blind test (real and generated mixed, unlabelled)

- generated questions spotted as generated: 73% of 60
- real questions wrongly called generated: 38% of 60
- (a perfect disguise gives about the same rate for both)

## Most common tells

- odd numbers (3)
- uses 'quiet expiration' instead of ncert's standard term 'normal expiration' (2)
- two-sentence stem with textbook phrasing ('quiet breathing') (1)
- compound semicolon-separated options (1)
- academic phrasing ('chiefly recruits', 'compared with quiet expiration') (1)
- atypical distractors not found in ncert (vocal-cord muscles, pharyngeal muscles) (1)
- odd numbers engineered for calculation (1)
- options not in exam style with negative index units (min⁻¹) (1)
- non-ncert terminology ('minute ventilation', 'breathing frequency') (1)
- uses formal phrasing ('deliberate breathing') instead of standard neet wording ('conscious effort') (1)
- stem gives away the key physiological concept ('interrupted inspiratory movement') that was the answer in the real question (1)
- phrased like a textbook fill-in-the-blank definition rather than an exam question (1)
- artificial qualifier 'alone' in distractor ('internal intercostals alone') (1)
- topic (hiccups) is outside the modern ncert neet syllabus (1)
- omits explicit mention that the extra air expelled requires a forceful expiration (1)

## Lowest realism

- A4.2 (3, harder, NEET): The physiological concept is correct, but the two-sentence stem and semicolon-linked options read like a textbook review exercise.
- A5.1 (3, similar, NEET): While testing the correct muscles of forced expiration, the phrasing ('chiefly recruits') and distractors sound like a medical physiology textbook.
- A5.2 (3, harder, NEET): A quantitative problem using artificial numbers and SI notation (min⁻¹) that reads like a physiology worksheet rather than a NEET biology question.
- A5.4 (3, easier, NEET): By defining a hiccup as an 'interrupted inspiratory movement' in the stem, the question gives away the core concept of the original question and reduces it to simple recall of the diaphragm.
- B1.1 (3, similar, NEET): A straightforward volume-definition question that reads like a textbook exercise because it uses 'quiet expiration' and leaves forceful effort implicit.
- B1.3 (3, similar, NEET): Tests the standard components of functional residual capacity, but framed in conversational worksheet language using 'quiet expiration' rather than official NCERT phrasing.
- A3.3 (3, easier, school only): Poor distractor construction allows the question to be answered purely by basic biological fact-checking without ever consulting the diagram.
- B3.3 (3, similar, NEET): Converts a conceptual respiratory capacity question into a worksheet-style arithmetic problem using an arbitrary non-NCERT tidal volume value.
- C2.3 (3, easier, school only): Reads like an introductory school worksheet question due to an explicit qualifier clause and explanatory options featuring an absurd distractor.
- D1.1 (3, easier, NEET): Reads like a worksheet item where CO₂ transport options were borrowed as distractors, trivially giving away the answer via the word 'oxygen'.
- A1.1 (3, similar, NEET): Tests the final step of respiration from NCERT accurately, but the guided narrative stem and phrasing read like a textbook study question rather than a NEET exam item.
- A1.3 (3, similar, NEET): Tests the essential physical requirements of a respiratory surface well, but the 'least suitable' formulation and descriptive options read more like a school worksheet than an authentic NEET question.

## Why generated questions were spotted (blind test)

- A1.2: Synthetic phrasing ("principal organs for exchange")
- A1.1: Synthetic phrasing based on NCERT step list
- A1.3: AI-style negative conceptual textbook question
- A2.1: Synthetic phrasing and arrow format
- A2.4: Hedged phrasing and out-of-syllabus trivia typical of AI-generated questions
- A3.1: Synthetic hypothetical clinical scenario testing NCERT conducting zone function
- A2.3: Unnatural reverse-failure framing characteristic of LLM question generation
- A3.3: Hallucinated diagram reference with text-only mismatched options
- A5.2: Uses SI notation (min^-1) and synthetic numerical values absent from NCERT.
- A5.1: Academic LLM prose style ('chiefly recruits') and USMLE-style distractor options.
- A4.2: Semicolon-separated parallel options and synthetic question phrasing ('normally follow').
- A5.4: Non-NCERT topic (hiccup physiology) with typical LLM definition phrasing
- B1.1: Uses US medical/LLM phrasing 'quiet expiration' rather than NCERT terminology
- A5.3: Synthetic LLM phrasing ('deliberate breathing in a healthy person')
- B1.3: AI-generated item using 'quiet expiration' to test functional residual capacity
