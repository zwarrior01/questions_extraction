# Benchmark against real exam questions

60 generated questions judged side by side with real ones of the same kind (Gemini).

- realism (1-5): average 3.45; 1: 2, 2: 6, 3: 28, 4: 11, 5: 13
- difficulty against the real ones: similar 31, easier 18, harder 11
- exam fit: NEET 52, school only 6, none 2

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

- C3.2 (1, easier, none): NEET biology never tests elementary subtraction, particularly using arbitrary partial pressure values that deviate from NCERT.
- D1.4 (1, easier, none): The question is fatally flawed because the phrase 'mitochondrial consumption' in the stem directly gives away 'Mitochondria' as the correct answer.
- C1.1 (2, easier, school only): The question suffers from category mismatch and implausible distractors, making the general principle option trivially obvious.
- C1.2 (2, easier, school only): Reduces a physiology concept to a trivial primary-school subtraction problem by spoon-feeding both numbers in the stem, while using a non-NCERT value (100 mm Hg).
- B2.2 (2, harder, school only): An artificial comparative arithmetic puzzle testing algebraic cancellation rather than genuine physiological understanding, with no precedent in past medical entrance exams.
- D3.3 (2, easier, NEET): Suffers from inaccurate physiological phrasing and grossly unscientific distractors that make finding the correct answer trivial compared to real exam questions.
- E3.3 (2, easier, NEET): A poorly constructed recall item where the stem inadvertently defines and gives away the answer through the phrase 'fibrous tissue' while mixing pathological processes with disease entities in the options.
- E4.2 (2, similar, NEET): The underlying concept and options mirror standard NEET questions, but mentioning 'NCERT' directly in the stem is a classic hallmark of coaching institute mock papers.
- A4.2 (3, harder, NEET): The physiological concept is correct, but the two-sentence stem and semicolon-linked options read like a textbook review exercise.
- A5.1 (3, similar, NEET): While testing the correct muscles of forced expiration, the phrasing ('chiefly recruits') and distractors sound like a medical physiology textbook.
- A5.2 (3, harder, NEET): A quantitative problem using artificial numbers and SI notation (min⁻¹) that reads like a physiology worksheet rather than a NEET biology question.
- A5.4 (3, easier, NEET): By defining a hiccup as an 'interrupted inspiratory movement' in the stem, the question gives away the core concept of the original question and reduces it to simple recall of the diaphragm.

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
