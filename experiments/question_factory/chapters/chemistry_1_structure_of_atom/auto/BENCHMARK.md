# Benchmark against real exam questions

76 generated questions judged side by side with real ones of the same kind (Gemini).

- realism (1-5): average 3.53; 3: 47, 4: 18, 5: 11
- difficulty against the real ones: similar 46, easier 25, harder 5
- exam fit: NEET 50, JEE Main 13, school only 11, JEE Advanced 2

## Blind test (real and generated mixed, unlabelled)

- generated questions spotted as generated: 44% of 57
- real questions wrongly called generated: 53% of 57
- (a perfect disguise gives about the same rate for both)

## Most common tells

- options not in exam style (uses functional e(...) notation instead of bare orbital labels) (2)
- missing article in stem ('radiation has...') (1)
- uses 'closest to' for an exact calculated integer (1)
- repeats units in options despite specifying them in the stem (1)
- imperative phrasing 'find the...' rather than a completion stem ending in 'is:' (1)
- power value (1.99 mw) artificially tuned for exact numerical cancellation with hc (1)
- distractors separated by wide orders of magnitude rather than calculation traps (1)
- unnatural phrasing 'closest to what value?' for an exact integer result (1)
- giving hc directly in ev nm removes the unit-conversion challenge typical of real papers (1)
- distractors are simple geometric progressions (powers of two) (1)
- textbook phrasing 'clean metal' rather than standard exam terminology like 'photosensitive surface' (1)
- uses 'remain absent' rather than standard options like 'not take place' or 'not occur' (1)
- explicitly gives the atomic number of carbon (z = 6), which is assumed knowledge in competitive exams (1)
- uses imperative phrasing ('find the...') instead of a standard exam declarative stem ending in a colon (1)
- includes an explicit meta-instruction explaining notation ('transitions are written as initial n → final n.') which real exams take for granted (1)

## Lowest realism

- A1.1 (3, easier, NEET): A straightforward formula-substitution question that reads like an introductory worksheet drill and is easier than the real exam counterpart.
- A2.1 (3, easier, NEET): Providing hc directly in eV·nm reduces the problem to trivial mental arithmetic, and the phrasing 'closest to what value?' is uncharacteristic of Indian exams.
- B1.2 (3, similar, NEET): The question tests standard Bohr model energy scaling for hydrogen-like ions, but the imperative phrasing and spoon-feeding of carbon's atomic number make it read like a worksheet exercise.
- B2.2 (3, similar, NEET): The distractors are exceptionally well-designed for catching common Rydberg formula errors, but the imperative phrasing and spoon-fed atomic number give it the tone of a textbook exercise.
- B2.4 (3, similar, NEET): The line-counting concept is typical of NEET, but float-formatted options and phrasing like 'radiative cascades' clearly indicate an online worksheet source.
- B3.1 (3, similar, JEE Main): A typical Rydberg formula inversion that reads like a worksheet problem due to pedantic terminology ('wavenumber constant') and unsimplified negative fractional powers in the options.
- B3.3 (3, similar, NEET): Tests the standard Bohr orbit virial relationship, but redundantly specifies zero reference at infinity and ε > 0, which real exam papers always leave implicit.
- C2.2 (3, easier, school only): Spoon-feeding the kinetic energy formula and using generic masses makes this read like a school worksheet problem rather than an entrance exam question.
- D1.3 (3, similar, JEE Main): Tests an authentic JEE trap regarding mass independence in momentum uncertainty, but relies on college textbook jargon like 'lower bounds'.
- D2.1 (3, easier, NEET): A direct single-step substitution using clean numbers and textbook-style phrasing, making it simpler and less formal than actual NEET questions.
- E1.3 (3, similar, school only): Featuring discrete electron counts formatted as decimals and a purely theoretical filled n=5 shell, this reads like a school worksheet exercise rather than a competitive exam question.
- B4.2 (3, similar, JEE Main): A conceptually sound question on the limitations of Bohr's model, though its defensive stem qualification and college textbook terminology diverge from typical competitive exam style.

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
