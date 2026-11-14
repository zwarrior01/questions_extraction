# Benchmark against real exam questions

57 generated questions judged side by side with real ones of the same kind (Gemini).

- realism (1-5): average 3.26; 1: 1, 2: 8, 3: 29, 4: 13, 5: 6
- difficulty against the real ones: similar 31, easier 21, harder 5
- exam fit: NEET 32, school only 12, JEE Main 11, none 1, JEE Advanced 1

## Blind test (real and generated mixed, unlabelled)

- generated questions spotted as generated: 44% of 57
- real questions wrongly called generated: 53% of 57
- (a perfect disguise gives about the same rate for both)

## Most common tells

- options not in exam style (3)
- options not in exam style (uses functional e(...) notation instead of bare orbital labels) (2)
- missing article in stem ('radiation has...') (1)
- uses 'closest to' for an exact calculated integer (1)
- repeats units in options despite specifying them in the stem (1)
- options use uncharacteristic 'rather than' phrasing instead of paired terms or columns (1)
- artificially combines two disconnected qualitative concepts into one question (1)
- imperative phrasing 'find the...' rather than a completion stem ending in 'is:' (1)
- power value (1.99 mw) artificially tuned for exact numerical cancellation with hc (1)
- distractors separated by wide orders of magnitude rather than calculation traps (1)
- unnatural phrasing 'closest to what value?' for an exact integer result (1)
- giving hc directly in ev nm removes the unit-conversion challenge typical of real papers (1)
- distractors are simple geometric progressions (powers of two) (1)
- textbook phrasing 'clean metal' rather than standard exam terminology like 'photosensitive surface' (1)
- uses 'remain absent' rather than standard options like 'not take place' or 'not occur' (1)

## Lowest realism

- D2.2 (1, harder, none): The use of university-level physics jargon ('saturate') and ℏ notation makes it completely foreign to NEET and JEE chemistry papers.
- A1.2 (2, easier, school only): The question tests basic qualitative facts using an artificial 'rather than' option style typical of foreign worksheets rather than Indian competitive exams.
- B1.3 (2, harder, JEE Main): Simultaneous scaling of n and Z for orbital period is a solid concept, but the parameter tuple notation and sentence-style options read like an introductory physics worksheet.
- B1.4 (2, easier, school only): Using the ℏ symbol violates NCERT Chemistry conventions, and the question reduces to trivial mental arithmetic (5 to 6) without testing any real calculation.
- B4.1 (2, easier, school only): Tests the basic concept of stationary states, but the naive and unphysical distractors make it suitable only for an introductory school worksheet.
- E4.4 (2, easier, NEET): The question needlessly spoon-feeds the argon core electron count and awkwardly formats discrete atomic numbers as floating-point decimals.
- E5.2 (2, similar, JEE Main): A classic JEE hypothetical orbital capacity problem spoiled by inconsistent decimal formatting, units in the options, and an over-specified stem.
- F1.2 (2, easier, school only): This is an introductory textbook exercise that would never appear in NEET or JEE because students can instantly identify the electron's rest mass from memory without using the given data.
- F2.4 (2, easier, school only): The item uses an awkward narrative preamble with an incomplete fill-in-the-blank stem and uncharacteristic distractors.
- A1.1 (3, easier, NEET): A straightforward formula-substitution question that reads like an introductory worksheet drill and is easier than the real exam counterpart.
- A2.1 (3, easier, NEET): Providing hc directly in eV·nm reduces the problem to trivial mental arithmetic, and the phrasing 'closest to what value?' is uncharacteristic of Indian exams.
- B1.2 (3, similar, NEET): The question tests standard Bohr model energy scaling for hydrogen-like ions, but the imperative phrasing and spoon-feeding of carbon's atomic number make it read like a worksheet exercise.

## Why generated questions were spotted (blind test)

- A1.2: Formulaic 2x2 factorial option structure typical of AI question generators.
- A2.2: Textbook AI distractor design targeting specific wave theory misconceptions rather than Indian exam style.
- A1.3: Artificial 1.99 mW value chosen for calculation cancellation and explicit constant instructions.
- A2.1: 'Closest to' phrasing for an exact integer value and prompt-like constant instruction.
- A1.1: Synthetic 'closest to' phrasing for exact answer and standard power-of-ten distractor pattern.
- B1.4: Uses ℏ notation and superfluous He+ specification typical of synthetic questions.
- B1.2: Uncharacteristically provides atomic number of carbon (C=6) with AI-style imperative phrasing.
- B2.1: Contains meta-instructions explaining the notation format for transitions.
- B2.2: Provides basic atomic number of Li and rounded Rydberg constant common in synthetic items.
- B1.3: Abstract parameter phrasing (n, Z) characteristic of LLM question generation.
- B3.1: AI phrasing ('Rydberg wavenumber constant') and pseudo-superscript slash artifact '^-1ᐟ^2'
- B2.4: Synthetic phrasing ('radiative cascades') and float-formatted integer count options
- B3.3: Formal academic qualifiers ('bound electron', 'ε > 0') typical of LLM generation
- B2.3: Synthetic clone of standard transition problem with redundant atomic number hints
- B3.2: AI-synthesized reformulation of standard spectral series limit ratio problem
