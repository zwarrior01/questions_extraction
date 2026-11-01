# Figure and maths tool catalog

Generated from the tool library (137 tools). Use a tool by its `tool` name:
- as the pinned picture of a solution: `figure: {tool, params}` (a step can light parts with `fig: {light: [part ids]}` or change params with `fig: {params}`);
- or as an animated maths picture inside a step: `maths: {tool, params, caption?}` (tools marked **plays** animate move by move as the reader scrolls).

Two more maths pictures are not in this list: `maths: {eq: "3x + 7 = 22", solve: "x"}` (solve an equation step by step; also `{eq: "18/24"}` to simplify, `{eq: "13/12", mixed: true}` for a mixed number) and `maths: {longdiv: [1, 5]}` (long division).

## Biology

### `cycle` — Cycle wheel
Use when: Any repeating sequence of stages: cell cycle, Krebs cycle, Calvin cycle, water/carbon/nitrogen cycle, menstrual cycle, a thermodynamic cycle in words.
Parts (for light): each stage id, the branch id, group
Params:
- `stages`: array, required: in order: {id, label, sub (optional short line), weight (relative arc size, default 1), color (v|a|amber|green|ink)}
- `clockwise`: boolean: default true
- `center`: string: text in the middle, e.g. "Cell cycle"
- `group`: object: {label, stages: [ids]}: an outer bracket arc, e.g. Interphase over G1, S, G2
- `branch`: object: {from: stage id, id, label, sub, back: true if it can return}: an exit branch such as G0
Example: `{"stages":[{"id":"g1","label":"G₁ phase","weight":4},{"id":"s","label":"S phase","sub":"DNA synthesis","weight":4},{"id":"g2","label":"G₂ phase","weight":3},{"id":"m","label":"M phase","sub":"mitosis + cytokinesis","weight":1,"color":"a"}],"center":"Cell cycle","group":{"label":"Interphase","stages":["g1","s","g2"]},"branch":{"from":"g1","id":"g0","label":"G₀","sub":"quiescent stage","back":true}}`

### `graph` — Graph of functions and data (any subject): curves, data points, bars, a moving point, tangents, sliders (plays)
Use when: Any graph: motion graphs, areas under curves, chords and tangents, straight-line relations, sketching y = f(x), experimental data with a best-fit line, bar charts. Live: name numbers in vars and use them in the formulas, give sliders for them (the curves move), play: {var, from, to, seconds} animates one, a marker rides on a curve at x = a var, a tangent shows the slope there.
Parts (for light): the id of each item
Params:
- `x`: object, required: {label, min, max, ticks (optional step for a numbered scale, e.g. 20)}
- `y`: object, required: {label, min, max, ticks}
- `grid`: boolean: graph-paper grid at the ticks (data graphs from a book or experiment)
- `items`: array, required: curve {id, fn, color, label, from?, to?} | area {id, fn, from, to, color: pos|neg} | line {id, from:[x,y], to:[x,y], color, dashed, label} | point {id, at:[x,y], label} | points {id, data:[[x,y],…], color, label} | marker {id, fn, at, label, digits, guides} | tangent {id, fn, at, span, label, digits} | chord {id, fn, from, to, label} | bars {id, groups:[{label, values}], series:[{label, color}]} | text {id, at:[x,y], text}. Colours: ink v a amber green red pos neg or #hex. Any number may be a var name.
- `vars`: object: named numbers used in formulas and positions, e.g. {"k": 0.5, "T": 300}
- `sliders`: array: sliders for vars: [{var, label, min, max, step, unit}]
- `play`: object: {var, from, to, seconds}: Play moves that var from → to
- `readout`: array: rows worked out live: [{label, fn (in the vars, no x), unit, digits}] or [{label, marker: item id}] / [{label, tangent: item id}]
- `at`: number, ≥ 0: Play time, s (with play)
Example: `{"x":{"label":"t","min":0,"max":6},"y":{"label":"v","min":-6,"max":6},"items":[{"id":"line","type":"curve","fn":"6 - 2*x","label":"v = 6 − 2t"},{"id":"pos","type":"area","fn":"6 - 2*x","from":0,"to":3,"color":"pos"},{"id":"neg","type":"area","fn":"6 - 2*x","from":3,"to":6,"color":"neg"}]}`

### `table` — Data table
Use when: A table of values from the book or a question: readings, comparisons, partial pressures, observations. "\n" in a cell breaks the line, "_" makes a subscript (O_2), *Homo sapiens* is italic.
Parts (for light): row-<n> (from 1), head
Params:
- `columns`: array, required: header cells, left to right
- `rows`: array, required: list of rows; each row is a list of cells (text or numbers), as many as columns
- `title`: string: optional heading drawn above the table
- `first_column_bold`: boolean: the first column names the rows
Example: `{"columns":["Gas","Alveoli","Tissues"],"rows":[["O_2",104,40],["CO_2",40,45]],"first_column_bold":true}`

### `panels` — Several figures side by side, lettered (a), (b), (c) (plays)
Use when: A textbook figure made of parts (a), (b), (c): four protists, three fungi, a virus and a phage. Each panel is any figure tool with its own values; numbered labels restart in each panel.
Parts (for light): each panel's own parts
Params:
- `panels`: array, required: 2–6 panels: {tool, params, caption} (caption: e.g. "*Euglena*"; *…* is italic)
- `columns`: number, ≥ 1, ≤ 4: panels per row (default 2; a short last row is centred)
- `letters`: boolean: prefix captions with (a), (b), … (default true)
- `label_mode`: string, one of text|numbers|blank: passed to every labelled panel
- `sequence`: boolean: when played, the panels play one after another, (a) then (b) … (default: all together)
- `at`: number, ≥ 0: time when played, s: passed to every panel that can play (set by Play)
Example: `{"panels":[{"tool":"triangle","params":{"a":5,"b":4,"c":3},"caption":"right-angled"},{"tool":"triangle","params":{"a":6,"b":6,"c":6},"caption":"equilateral"}]}`

### `concept_tree` — Classification chart (concept tree): tap a box, or sort substances into it
Use when: Any textbook classification chart drawn as boxes joined by lines: matter into mixtures and pure substances (NCERT Chem 11 Fig 1.2, preset "matter"), kinds of numbers, forces, tissues. To understand it: tap a box for its test and the chapter's examples (explore), or a quiz where the student taps the box a substance belongs in and gets the question to ask at the branch where they went wrong.
Parts (for light): node-<id> for each box (with its line to the parent)
Params:
- `preset`: string, one of matter: a chapter's own tree with its tests, examples and quiz
- `root`: object: or your own tree: {id, label, test, question, examples: [...], children: [...]}; label may contain \n
- `items`: array: quiz items {name, answer: <node id>, why} (default: the preset's)
- `selected`: string: explore: the box whose test and examples are shown (a tap)
- `quiz`: boolean: the sorting quiz: tap the box where the substance belongs
- `quiz_at`: number, ≥ 0: quiz: which item (0 = first)
- `picked`: string: quiz: the right box, once found
- `wrong`: array: quiz: wrong taps on this item
- `score`: number, ≥ 0: quiz: items right at the first tap
- `tried`: number, ≥ 0: quiz: items finished
Example: `{"preset":"matter"}`

## Chemistry

### `cycle` — Cycle wheel
Use when: Any repeating sequence of stages: cell cycle, Krebs cycle, Calvin cycle, water/carbon/nitrogen cycle, menstrual cycle, a thermodynamic cycle in words.
Parts (for light): each stage id, the branch id, group
Params:
- `stages`: array, required: in order: {id, label, sub (optional short line), weight (relative arc size, default 1), color (v|a|amber|green|ink)}
- `clockwise`: boolean: default true
- `center`: string: text in the middle, e.g. "Cell cycle"
- `group`: object: {label, stages: [ids]}: an outer bracket arc, e.g. Interphase over G1, S, G2
- `branch`: object: {from: stage id, id, label, sub, back: true if it can return}: an exit branch such as G0
Example: `{"stages":[{"id":"g1","label":"G₁ phase","weight":4},{"id":"s","label":"S phase","sub":"DNA synthesis","weight":4},{"id":"g2","label":"G₂ phase","weight":3},{"id":"m","label":"M phase","sub":"mitosis + cytokinesis","weight":1,"color":"a"}],"center":"Cell cycle","group":{"label":"Interphase","stages":["g1","s","g2"]},"branch":{"from":"g1","id":"g0","label":"G₀","sub":"quiescent stage","back":true}}`

### `graph` — Graph of functions and data (any subject): curves, data points, bars, a moving point, tangents, sliders (plays)
Use when: Any graph: motion graphs, areas under curves, chords and tangents, straight-line relations, sketching y = f(x), experimental data with a best-fit line, bar charts. Live: name numbers in vars and use them in the formulas, give sliders for them (the curves move), play: {var, from, to, seconds} animates one, a marker rides on a curve at x = a var, a tangent shows the slope there.
Parts (for light): the id of each item
Params:
- `x`: object, required: {label, min, max, ticks (optional step for a numbered scale, e.g. 20)}
- `y`: object, required: {label, min, max, ticks}
- `grid`: boolean: graph-paper grid at the ticks (data graphs from a book or experiment)
- `items`: array, required: curve {id, fn, color, label, from?, to?} | area {id, fn, from, to, color: pos|neg} | line {id, from:[x,y], to:[x,y], color, dashed, label} | point {id, at:[x,y], label} | points {id, data:[[x,y],…], color, label} | marker {id, fn, at, label, digits, guides} | tangent {id, fn, at, span, label, digits} | chord {id, fn, from, to, label} | bars {id, groups:[{label, values}], series:[{label, color}]} | text {id, at:[x,y], text}. Colours: ink v a amber green red pos neg or #hex. Any number may be a var name.
- `vars`: object: named numbers used in formulas and positions, e.g. {"k": 0.5, "T": 300}
- `sliders`: array: sliders for vars: [{var, label, min, max, step, unit}]
- `play`: object: {var, from, to, seconds}: Play moves that var from → to
- `readout`: array: rows worked out live: [{label, fn (in the vars, no x), unit, digits}] or [{label, marker: item id}] / [{label, tangent: item id}]
- `at`: number, ≥ 0: Play time, s (with play)
Example: `{"x":{"label":"t","min":0,"max":6},"y":{"label":"v","min":-6,"max":6},"items":[{"id":"line","type":"curve","fn":"6 - 2*x","label":"v = 6 − 2t"},{"id":"pos","type":"area","fn":"6 - 2*x","from":0,"to":3,"color":"pos"},{"id":"neg","type":"area","fn":"6 - 2*x","from":3,"to":6,"color":"neg"}]}`

### `table` — Data table
Use when: A table of values from the book or a question: readings, comparisons, partial pressures, observations. "\n" in a cell breaks the line, "_" makes a subscript (O_2), *Homo sapiens* is italic.
Parts (for light): row-<n> (from 1), head
Params:
- `columns`: array, required: header cells, left to right
- `rows`: array, required: list of rows; each row is a list of cells (text or numbers), as many as columns
- `title`: string: optional heading drawn above the table
- `first_column_bold`: boolean: the first column names the rows
Example: `{"columns":["Gas","Alveoli","Tissues"],"rows":[["O_2",104,40],["CO_2",40,45]],"first_column_bold":true}`

### `panels` — Several figures side by side, lettered (a), (b), (c) (plays)
Use when: A textbook figure made of parts (a), (b), (c): four protists, three fungi, a virus and a phage. Each panel is any figure tool with its own values; numbered labels restart in each panel.
Parts (for light): each panel's own parts
Params:
- `panels`: array, required: 2–6 panels: {tool, params, caption} (caption: e.g. "*Euglena*"; *…* is italic)
- `columns`: number, ≥ 1, ≤ 4: panels per row (default 2; a short last row is centred)
- `letters`: boolean: prefix captions with (a), (b), … (default true)
- `label_mode`: string, one of text|numbers|blank: passed to every labelled panel
- `sequence`: boolean: when played, the panels play one after another, (a) then (b) … (default: all together)
- `at`: number, ≥ 0: time when played, s: passed to every panel that can play (set by Play)
Example: `{"panels":[{"tool":"triangle","params":{"a":5,"b":4,"c":3},"caption":"right-angled"},{"tool":"triangle","params":{"a":6,"b":6,"c":6},"caption":"equilateral"}]}`

### `concept_tree` — Classification chart (concept tree): tap a box, or sort substances into it
Use when: Any textbook classification chart drawn as boxes joined by lines: matter into mixtures and pure substances (NCERT Chem 11 Fig 1.2, preset "matter"), kinds of numbers, forces, tissues. To understand it: tap a box for its test and the chapter's examples (explore), or a quiz where the student taps the box a substance belongs in and gets the question to ask at the branch where they went wrong.
Parts (for light): node-<id> for each box (with its line to the parent)
Params:
- `preset`: string, one of matter: a chapter's own tree with its tests, examples and quiz
- `root`: object: or your own tree: {id, label, test, question, examples: [...], children: [...]}; label may contain \n
- `items`: array: quiz items {name, answer: <node id>, why} (default: the preset's)
- `selected`: string: explore: the box whose test and examples are shown (a tap)
- `quiz`: boolean: the sorting quiz: tap the box where the substance belongs
- `quiz_at`: number, ≥ 0: quiz: which item (0 = first)
- `picked`: string: quiz: the right box, once found
- `wrong`: array: quiz: wrong taps on this item
- `score`: number, ≥ 0: quiz: items right at the first tap
- `tried`: number, ≥ 0: quiz: items finished
Example: `{"preset":"matter"}`

### `portrait` — Portrait of a scientist (public-domain photograph with its credit)
Use when: The side boxes about scientists (NCERT Chem 11 Ch 1: Lavoisier, Proust, Gay-Lussac, Avogadro, Dalton; Ch 2: Planck, Einstein, Bohr, de Broglie, Heisenberg, Schrödinger; Ch 6: Faraday, Arrhenius).
Parts (for light): photo
Params:
- `person`: string, required, one of planck|einstein|bohr|debroglie|heisenberg|schrodinger|lavoisier|proust|gaylussac|avogadro|dalton|faraday|arrhenius: who
- `credit`: boolean: false hides the source line under the picture (keep it on in the notes)
Example: `{"person":"bohr"}`

### `equation_steps` — Solving an equation or simplifying a fraction by moving its pieces (plays)
Use when: Class 6–8 equations and rearranging any formula (v = u + at for t): a term crosses "=" and its sign turns into its partner as it passes; a factor crosses as ÷ with a fraction bar unrolling under the whole other side; with blocked: true, a factor first tries to leave while another term still holds it, and snaps back. No rule is written: the motion shows it. Numbers are worked out as soon as a side is all numbers. A fraction alone ("12/18", "6ab/3b", "(2+3)/2") is simplified: shared factors light up in one colour and cancel, a number cracks into factors when needed, a factor inside a sum is held back. strategy "decimal" never cancels 10, 100 or 1000 below the bar: it scales the bottom up to one and writes the decimal (2/10 → 0.2, 3/4 → 75/100 → 0.75). An improper fraction first becomes a mixed number: the top breaks into copies of the bottom, each copy over the bottom cancels to 1, and only the proper part is turned into a decimal (7/3 → 2⅓ → 2 + 0.3̄ → 2.3̄). mixed: true stops at the mixed number in a fraction question.
Parts (for light): equation
Params:
- `equation`: string, required: e.g. "x + 7 = 12", "ab + c = d", "v = u + at", or a fraction "12/18"
- `strategy`: string, one of fraction|decimal: how numbers are simplified (default fraction)
- `solve`: string: the letter to find (default x)
- `blocked`: boolean: show a factor trying to leave too early
- `mixed`: boolean: end an improper fraction as a mixed number (fraction questions)
- `at`: number, ≥ 0: Play time, s (1.6 s per move)
Example: `{"equation":"ab + c = d","solve":"a","blocked":true}`

### `double_line` — A double number line for percentages and ratios: the same ÷ and × on both lines (plays)
Use when: Class 7–8 percentages, unit rate and proportion. Two lines share their marks: top value a matches bottom value b (e.g. 80 marks ↔ 100 %). To reach the target, both lines take the same steps: ÷ down to a common factor, then × up (25 % of 80: ÷4 on both, so 25 % ↔ 20). on: which line the target is on (default bottom).
Parts (for light): lines, steps, answer
Params:
- `a`: number, required, ≥ 0: known value on the top line
- `b`: number, required, ≥ 0: the value it matches on the bottom line
- `target`: number, required, ≥ 0: the value to find the partner of
- `on`: string, one of top|bottom: which line the target is on (default bottom)
- `top`: string: top line label (default the value units, e.g. "marks")
- `bottom`: string: bottom line label (default "%")
- `at`: number, ≥ 0: Play time, s
Example: `{"a":80,"b":100,"target":25,"top":"marks","bottom":"%"}`

### `em_spectrum` — Electromagnetic spectrum: regions by frequency and wavelength, and the visible part (plays)
Use when: The electromagnetic spectrum (NCERT Chem 11 Fig 2.7; Physics 12 EM waves): γ, X, UV, visible, IR, microwave, radio; c = νλ links the two scales; the visible band 400–750 nm. To understand it: slide a marker (or Play from radio to γ) and read ν, λ, wavenumber and photon energy E = hν, which region and what it is used for; ν × λ stays c.
Parts (for light): gamma, xray, uv, visible, ir, microwave, radio (regions), frequency_axis, wavelength_axis, visible_spectrum, marker
Params:
- `log_lambda`: number, ≥ -14, ≤ 5: a marker at λ = 10^log_lambda m (a slider)
- `wavelength_nm`: number, ≥ 0.00001: a marker at this wavelength, nm (e.g. 580)
- `frequency_hz`: number, ≥ 1: a marker at this frequency, Hz (e.g. 1368000)
- `visible`: boolean: false hides the (b) visible strip (default shown, as in the book)
- `values`: boolean: false hides the marker's numbers (for a question)
- `at`: number, ≥ 0: time when played, s: the marker sweeps from radio waves to γ rays
Example: `{}`

### `em_wave` — Electromagnetic wave: electric and magnetic fields at right angles, travelling together (plays)
Use when: NCERT Chem 11 Fig 2.6 and Physics 12 EM waves: E and B oscillate in phase, perpendicular to each other and to the direction of travel, B₀ = E₀/c, c = νλ. To understand it: change λ (more waves fit in the same space), Play to see the wave travel and the fields swing at one point, show the field vectors.
Parts (for light): electric_field, magnetic_field, propagation, axes, probe
Params:
- `wavelength_nm`: number, ≥ 200, ≤ 1200: wavelength, nm (default 600); the drawing shows 1.2 μm of space
- `E0`: number, ≥ 1, ≤ 1000: electric amplitude, V/m (default 100): B₀ = E₀/c
- `mode`: string, one of wave|origin: "wave" Fig 2.6 (default); "origin": where the wave comes from, a charge oscillating on an antenna sends out the fields at speed c (Play)
- `vectors`: boolean: draw field arrows along both curves
- `probe`: boolean: mark one point and its two field arrows (default on when played)
- `values`: boolean: false hides the numbers
- `at`: number, ≥ 0: time when played (one wave period is stretched to 2 s so it can be seen)
Example: `{}`

### `blackbody` — Black-body radiation: Planck's intensity–wavelength curves (and the cavity black body) (plays)
Use when: NCERT Chem 11 Figs 2.8 and 2.8 a; Physics 11 thermal radiation: the curves rise, peak and fall; the peak moves to shorter λ as T rises (Wien, λmax T = 2.898 mm K); total power σT⁴; the glow colour; why classical physics failed (Rayleigh–Jeans, the ultraviolet catastrophe) and Planck's E = hν fixed it; a cavity with a small hole as a black body.
Parts (for light): curve-1, curve-2 …, peaks, classical, visible_band, axes; ray, cavity (cavity mode)
Params:
- `mode`: string, one of curves|cavity: "curves" Fig 2.8 (default); "cavity" Fig 2.8 a
- `T`: array: temperatures, K (1–3 of them, 300–12000); default [3000, 4000] (T₁ < T₂, as in the book)
- `classical`: boolean: add the classical Rayleigh–Jeans prediction for the hottest curve (the "why")
- `lambda_max_nm`: number, ≥ 500, ≤ 10000: right end of the wavelength axis (default 3000 nm, as in the book)
- `visible`: boolean: shade the visible band (default true)
- `values`: boolean: false hides the axis numbers and readings (for a question)
- `at`: number, ≥ 0: cavity mode, time when played: the ray bounces
Example: `{}`

### `discharge_tube` — Cathode ray discharge tube (with a perforated anode and fluorescent coating) (plays)
Use when: NCERT Chem 11 Figs 2.1 a, b: cathode rays go from cathode (−) to anode (+), in straight lines, seen only where they make a fluorescent coating glow; discharge needs low pressure and high voltage; the same rays for any gas (electrons). To understand it: pump the air out and raise the voltage (sliders), Play to see electrons stream out.
Parts (for light): cathode, anode, tube, pump, supply, coating, rays
Params:
- `anode`: string, one of plate|perforated: "plate" Fig 2.1 a (default); "perforated" Fig 2.1 b with the fluorescent coating
- `pressure_mmHg`: number, ≥ 0.001, ≤ 760: gas pressure in the tube, mmHg (a slider; default 0.01)
- `voltage_kV`: number, ≥ 0, ≤ 30: voltage across the electrodes, kV (a slider; default 10)
- `gas`: string, one of air|hydrogen|neon: gas left in the tube (the rays do not depend on it)
- `electrons`: boolean: show the electrons as − dots (default on when played)
- `values`: boolean: false hides the readings
- `at`: number, ≥ 0: time when played: electrons stream from the cathode
Example: `{}`

### `thomson_em` — Thomson's apparatus for e/m: a cathode-ray beam between charged plates and a magnet
Use when: NCERT Chem 11 Fig 2.2 (spot at A with the electric field only, C with the magnetic only, B when balanced); Physics 12 moving charges. To understand it: change the plate voltage, B and the accelerating voltage; the spot moves by the real amount; at balance v = E/B and e/m comes out as 1.76 × 10¹¹ C/kg; "why" shows the two forces.
Parts (for light): cathode, anode, plates, magnet, beam, screen, forces
Params:
- `field`: string, one of both|electric|magnetic|none: which fields are on (default both, balanced: spot at B)
- `V_plates`: number, ≥ 0, ≤ 500: voltage across the plates, V (a slider; default 100)
- `B_mT`: number, ≥ 0, ≤ 2: magnetic field, mT (a slider; default: the field that balances E)
- `V_accel`: number, ≥ 200, ≤ 10000: accelerating voltage, V (default 2000)
- `why`: boolean: show one electron between the plates with its two forces
- `points`: boolean: mark A, B and C on the screen (default true, as in the book)
- `values`: boolean: false hides the readings
Example: `{}`

### `millikan` — Millikan's oil drop apparatus: a charged drop between two plates, seen through a telescope (plays)
Use when: NCERT Chem 11 Fig 2.3: atomiser, charged plates, X-rays ionising the air, telescope; the forces on a drop (gravity, electric, viscous drag); q = ne. To understand it: change the drop size, its charge n and the plate voltage; Play shows it fall, rise or hang still; the readout gives the balancing voltage V = mgd/(ne).
Parts (for light): chamber, top_plate, bottom_plate, atomizer, telescope, xray, drop, forces
Params:
- `radius_um`: number, ≥ 0.3, ≤ 3: drop radius, μm (a slider; default 1)
- `n`: number, ≥ 0, ≤ 10: charges on the drop, q = ne (a slider; default 3)
- `voltage`: number, ≥ 0, ≤ 2000: plate voltage, V (a slider; default: the voltage that holds the drop still)
- `why`: boolean: arrows for the three forces on the observed drop
- `values`: boolean: false hides the readings
- `at`: number, ≥ 0: time when played: the drop moves (speed shown ×2000 so it can be seen)
Example: `{}`

### `rutherford` — Rutherford's α-particle scattering: the apparatus, a schematic gold foil, and one path near a nucleus (plays)
Use when: NCERT Chem 11 Fig 2.5 (A apparatus, B schematic view of the foil); Physics 12 Atoms. Most α particles pass straight through, a few are deflected, about 1 in 10⁴–10⁵ bounces back. To understand it: aim one α particle (impact parameter, energy, target) — θ = 2 arctan(d₀/2b); the "why" mode compares a Thomson atom (≈ 0.02° at most) with a nucleus.
Parts (for light): source, lead_plate, foil, screen, flashes, nuclei, paths, nucleus, path
Params:
- `mode`: string, one of book|apparatus|foil|single|why: "book": A above B (default); "single": one α near one nucleus (sliders); "why": Thomson atom against a nucleus
- `b_fm`: number, ≥ 1, ≤ 300: single: impact parameter, fm (a slider; default 40)
- `energy_MeV`: number, ≥ 1, ≤ 10: α energy, MeV (default 5)
- `target`: string, one of Au|Ag|Al: foil element (default gold)
- `foil_nm`: number, ≥ 10, ≤ 1000: foil thickness, nm (default 100, as in the book)
- `values`: boolean: false hides the readings
- `at`: number, ≥ 0: time when played: α particles fly
Example: `{}`

### `photoelectric` — Photoelectric effect: light on a clean metal in a vacuum ejects electrons (and when it does not) (plays)
Use when: NCERT Chem 11 Fig 2.9 and Table 2.2; Physics 12 dual nature: threshold frequency, no time lag, number of electrons ∝ brightness, kinetic energy ½mv² = h(ν − ν₀) independent of brightness. To understand it: change the wavelength, the brightness and the metal; bars compare hν with W₀; the "why" mode shows what classical physics predicted.
Parts (for light): light, metal, electrons, detector, chamber, ammeter, battery, bars
Params:
- `wavelength_nm`: number, ≥ 200, ≤ 800: light wavelength, nm (a slider; default 400)
- `intensity`: number, ≥ 0, ≤ 3: brightness, relative (a slider; default 1)
- `metal`: string, one of Li|Na|K|Mg|Cu|Ag: metal surface (Table 2.2; default K)
- `mode`: string, one of apparatus|energy|why: "apparatus" Fig 2.9 (default); "energy": hν against W₀ bars; "why": classical vs observed
- `values`: boolean: false hides the readings
- `at`: number, ≥ 0: time when played: photons arrive, electrons fly to the detector
Example: `{}`

### `thermometers` — Thermometers: Kelvin, Celsius and Fahrenheit scales together
Use when: Temperature scales (NCERT Chem 11 Fig 1.8; Physics, thermal properties of matter): K = °C + 273.15, °F = 9/5 °C + 32; boiling and freezing points of water, body and room temperature. With T_C (a slider) all three columns move together, the graduations show 100 Celsius degrees = 180 Fahrenheit degrees, the named points can be tapped, and absolute zero (0 K = −273.15 °C) appears when it is cold enough.
Parts (for light): kelvin, celsius, fahrenheit, point-<°C> (each named point), absolute-zero
Params:
- `T_C`: number, ≥ -273.15, ≤ 400: temperature, °C: the understanding view (a slider); without it, the book figure
- `values`: boolean: false: show symbols only (F, d, θ) instead of the given numbers
Example: `{}`

### `volume_units` — Volume units: a 10 cm cube of 1000 one-centimetre cubes (1 cm³ = 1 mL, 1 dm³ = 1 L) (plays)
Use when: Units of volume (NCERT Chem 11 Fig 1.6; Physics Ch 1 Units and Measurement): 1 L = 1000 mL, 1000 cm³ = 1 dm³, 1 cm³ = 1 mL, 1 L = 10⁻³ m³. With filled (a slider, or Play) the big cube fills one millilitre cube at a time so a student sees why 1000 cm³ make one litre.
Parts (for light): litre (the big cube), cube (the 1 cm³ cube), edge, unit-edge
Params:
- `filled`: number, ≥ 0, ≤ 1000: how many 1 cm³ cubes are in, 0–1000 (a slider); without it, the book figure (all 1000)
- `at`: number, ≥ 0: time when played, s: fills 1000 cubes in 10 s
- `values`: boolean: false: show symbols only (F, d, θ) instead of the given numbers
Example: `{}`

### `glassware` — Volume measuring glassware: burette, pipette, graduated cylinder, volumetric flask; reading the meniscus
Use when: Measuring volumes of liquids (NCERT Chem 11 Fig 1.7; titration practicals). Without device: the book's four devices. With device and eye_mm (sliders): the meniscus magnified, the line of sight from the eye, and the reading the eye gets: correct only at eye level (the error is computed from the tube's radius).
Parts (for light): burette, pipette, cylinder, flask (book view); device, meniscus, scale, sight, eye (one device)
Params:
- `device`: string, one of burette|cylinder|pipette|flask: one device, magnified at the meniscus (the understanding view)
- `volume_mL`: number, ≥ 0, ≤ 1100: true reading at the bottom of the meniscus (a slider)
- `eye_mm`: number, ≥ -60, ≤ 60: eye height above (+) or below (−) the bottom of the meniscus, mm (a slider)
- `values`: boolean: false: show symbols only (F, d, θ) instead of the given numbers
Example: `{}`

### `balance` — Analytical balance: weights, rider and pointer, reading to 0.0001 g
Use when: Measuring mass in the laboratory (NCERT Chem 11 Fig 1.5; practicals): the parts of an analytical balance. With mass_g: weigh a sample by tapping weights from the box onto the pan, sliding the 10 mg rider along the beam and reading the pointer (1 division = 0.1 mg), so the mass is known to 0.0001 g.
Parts (for light): rider-carrier, beam, rider-knob, pan, levelling-screw, pan-release, beam-release, pointer, weights, sample, box
Params:
- `mass_g`: number, ≥ 0, ≤ 30: the sample's true mass, g: the weighing view
- `weights`: array: weights on the right pan (tap the box to add or remove)
- `rider_mg`: number, ≥ 0, ≤ 10: rider position on the beam, mg (a slider)
- `values`: boolean: false: show symbols only (F, d, θ) instead of the given numbers
Example: `{}`

### `sci_notation` — Powers of ten: a number as a × 10ⁿ, products, quotients, sums and differences in standard form (plays)
Use when: Physics and chemistry numbers such as 6.023 × 10²³, 1.6 × 10⁻¹⁹ or 5.83 × 10⁻⁶. By default (only n): a long number written as a × 10ⁿ: the point slides one place at a time to just after the first non-zero digit, and the places it moved are the power (right = negative, left = positive). With op: mul or div: multiply or divide the numbers, add or subtract the powers, then tidy so the number is between 1 and 10. With op: add or sub: both numbers get the same power of ten first, then the numbers are added or subtracted. Numbers are written like "5.2e3" or "3e-4". Use it for Avogadro-sized and atomic-sized numbers, ppm, charge, energy and wavelength calculations.
Parts (for light): number, point, power, result
Params:
- `n`: string: write mode: a plain number as digits, e.g. "0.0000058" or "602300000000000000000000"
- `op`: string, one of mul|div|add|sub: a calculation with two standard-form numbers
- `a`: string: first number, e.g. "5.2e3" (mantissa e power); a plain "7" is 7 × 10⁰
- `b`: string: second number, e.g. "3e-4"
- `places`: number, ≥ 0, ≤ 6: div: decimal places kept when the mantissas do not divide exactly (default 3)
- `at`: number, ≥ 0: Play time, s
Example: `{"n":"0.0000058"}`

### `decimal_column` — Adding and subtracting decimals in a column: points under points, carries and borrows (plays)
Use when: Any sum or difference of decimals in physics and chemistry: total moles 0.213 + 0.47, a temperature change 354.11 − 353.23, 1 − 0.504, 273.15 − 2.2. The numbers are written so the points sit under each other, the missing places are filled with 0, then the columns are worked from the right with the carries or borrows written; the answer's point drops straight down. For subtraction the first number must be the larger.
Parts (for light): top, bottom, point, answer, carry
Params:
- `a`: string, required: first number as plain digits, e.g. "354.11"
- `b`: string, required: second number, e.g. "353.23"
- `op`: string, one of add|sub: add (default) or sub (a − b, with a ≥ b)
- `at`: number, ≥ 0: Play time, s
Example: `{"a":"0.213","b":"0.47","op":"add"}`

### `square_root` — Square roots: √n squeezed between two squares, digit by digit (plays)
Use when: A square root in physics or chemistry that is not a quick perfect square: √(2gh) = √196 = 14, √2, √19.6, √0.5. √n lies between two whole-number squares; the next digit is found by trying tenths, then hundredths, so the interval shrinks around the root; a perfect square stops at once; the last place is rounded by testing the middle. Exact digits, no calculator. (Squares as areas: multiply_model, or mistake with case square_sum.)
Parts (for light): interval, answer
Params:
- `n`: string, required: the number as plain digits, e.g. "196", "2", "0.041"
- `places`: number, ≥ 0, ≤ 4: decimal places wanted (default 2)
- `at`: number, ≥ 0: Play time, s
Example: `{"n":"2"}`

### `trig_value` — Exact trig special angles and inverse values with reference triangles (plays)
Use when: Exact sin, cos, tan (special angles through 360°) or inverse values; show a reference triangle, signed quadrant and exact symbolic ratio.
Parts (for light): reference, triangle, angle, circle, point, opposite, adjacent, hypotenuse, quadrant, ratio, value, answer
Params:
- `fn`: string, required, one of sin|cos|tan|asin|acos|atan: sin, cos, tan, asin, acos, atan
- `angle`: number: whole-number special angle from 0 through 360 degrees (direct functions only)
- `value`: string: exact string for inverse functions, e.g. 1/2, sqrt3/2, -sqrt2/2
- `at`: number, ≥ 0: Play time, s
Example: `{"fn":"sin","angle":30}`

### `unit_convert` — Exact dimensional-analysis conversion with cancelling units (plays)
Use when: Length, time, speed, mass and energy conversions using cancelling conversion fractions, with exact decimal or rational results.
Parts (for light): input, factor, cancellation, arithmetic, answer, exponent
Params:
- `value`: string, required: signed exact plain decimal string, e.g. 36 or 0.125
- `from`: string, required: km, m, cm, mm, year, day, h, min, s, km/h, m/s, t, kg, g, kJ, J
- `to`: string, required: target unit of the same kind
- `at`: number, ≥ 0: Play time, s
Example: `{"value":"36","from":"km/h","to":"m/s"}`

### `math_expr` — A fraction, square root or power written correctly
Use when: Whenever a figure or a note must show p/q, a surd or a power exactly: 3/4, -sqrt2/2, 1/sqrt3, x^2/3, 10^-3. Give the expression as text; the bar, the root sign and the power are drawn for you, so they are never mistyped.
Parts (for light): expression
Params:
- `expr`: string, required: one fraction at most: -sqrt2/2, 3/4, 1/sqrt3, 5/x^2, sqrt3, 2^10. sqrt3 and √3 both work
- `label`: string: optional text written before it, e.g. "cos 135° ="
- `size`: number, ≥ 16, ≤ 48: text size (default 34)
Example: `{"expr":"-sqrt2/2","label":"cos 135° ="}`

### `formula_sub` — A formula, then the same formula with the given values put in (colour-matched) (plays)
Use when: Whenever a step uses a formula: show the formula first, then put the numbers in. Each symbol has its own colour and its value keeps that colour as it drops into place, so no sentence is needed to say which number went where. Do the arithmetic after it with the other maths tools.
Parts (for light): formula, values
Params:
- `lhs`: string: left side, e.g. "A·B", "v", "F"
- `tokens`: array, required: the right side in order. A var name ("r", or "r^2" for a power 2 to 4), an operator ("+", "−", "×", "/"), a plain number ("1/2", "2"), a stacked fraction {"frac":[[tokens],[tokens]]}, a root {"sqrt":[tokens]} or a bracketed group with a power {"group":[tokens],"pow":2}. Two factors side by side are a product. A constant such as π is a var too: {sym:"π", val:"π"}
- `vars`: array, required: each symbol with its value: {sym:"A_x", val:"1"}; "_" makes a subscript; a value may be -sqrt2/2, 3/4, 2.5 or π; negative values go in brackets. Optional c picks the colour (0 blue, 1 amber, 2 purple, 3 red, 4 green)
- `title`: string: a short heading, e.g. "Scalar product from components"
- `at`: number, ≥ 0: Play time, s
Example: `{"lhs":"A·B","title":"Scalar product from components","tokens":["A_x","B_x","+","A_y","B_y"],"vars":[{"sym":"A_x","val":"1"},{"sym":"B_x","val":"1"},{"sym":"A_y","val":"1"},{"sym":"B_y","val":"-1"}]}`

### `calc_lines` — A calculation worked line by line, each line the one above worked one step further (plays)
Use when: Any arithmetic in Class 11 and 12: substituting numbers, multiplying out, cancelling, adding or subtracting, dividing. The lines are written one under the other; each new line slides in from the one above with the changed line lit, and ends in a green answer box. Use it instead of a picture for adding, subtracting or multiplying. Numbers, + − × ÷ / and brackets only (fractions with /, nested fractions with brackets: 1/(1/2)). Every line must have the same value; the tool checks this exactly.
Parts (for light): lines, answer
Params:
- `lhs`: string: what the first line equals, e.g. "A·B", "R₂", "cos θ"
- `lines`: array, required: the working, first to last, e.g. ["1×1 + 1×(−1)", "1 − 1", "0"]; 2 to 6 lines
- `unit`: string: a unit written after the last line, e.g. "m", "m/s"
- `at`: number, ≥ 0: Play time, s
Example: `{"lhs":"A·B","lines":["1×1 + 1×(−1)","1 − 1","0"]}`

### `frac_div` — A fraction over a fraction, e.g. 1/(1/2): flip the lower fraction, move it up as a product, multiply across, simplify (plays)
Use when: Whenever a calculation has a fraction divided by a fraction or by a number (1/(1/2), (3/4)/(5/6), 2/(1/3), (1/2)/3), the step most students get wrong. It shows the lower fraction flipping, moving up beside the upper one with ×, the numerators multiplying together and the denominators multiplying together, then the simplified answer, each number keeping its colour.
Parts (for light): upper, lower, answer
Params:
- `n`: string, required: the upper part: a whole number or a fraction, e.g. "1", "3/4"
- `d`: string, required: the lower part: a whole number or a fraction, e.g. "1/2", "5/6", "3"
- `lhs`: string: what it equals, e.g. "R₂/R₁"
- `at`: number, ≥ 0: Play time, s
Example: `{"n":"1","d":"1/2","lhs":"R₂/R₁"}`

### `derive_steps` — A derivation as a chain of equations, each line from the one above with its operation named (plays)
Use when: Calculus and algebra derivations: separate the variables, integrate with limits, apply the limits, solve for the result, differentiate to check. Each line slides in under the last with a short label (separate, integrate, limits, solve) and the parts that changed in amber; the last line is the result, boxed in green. Lines are written in a small LaTeX subset: \frac{a}{b}, \sqrt{x}, x^{2}, x_{1}, \int_{0}^{t}, \ln, \sin, greek letters (\theta), + - = ( ). Each line must follow from the one above; the tool checks only that the lines can be written, so the content is checked separately.
Parts (for light): lines, answer
Params:
- `lines`: array, required: 2 to 6 items {eq, op}: eq the equation in the LaTeX subset, op a label of up to 14 characters such as "separate", "integrate", "limits", "solve" (the first line has none)
- `at`: number, ≥ 0: Play time, s
Example: `{"lines":[{"eq":"\\frac{dv}{dt}=-kv^{2}"},{"eq":"\\frac{dv}{v^{2}}=-k\\,dt","op":"separate"},{"eq":"-\\frac{1}{v}+\\frac{1}{u}=-kt","op":"integrate"},{"eq":"v=\\frac{u}{1+kut}","op":"solve"}]}`

### `frac_pq` — Any expression over any expression, drawn as a proper fraction (P over Q) (plays)
Use when: Whenever a fraction has a whole expression on top or underneath: R₂/R₁ = sin 2θ₂ / sin 2θ₁, (a + b − c)/(d × e), cos θ = A·B / |A||B|. Write p and q as plain text (x_1, x^2, √(...), greek words, + − × ·, even \frac{}{} inside) and the bar is drawn as wide as the wider part. Optional steps write the same fraction again on the lines below, each line equal to the one above (put the values in, simplify). Numerator and denominator come in one after the other and are named, so students see which is which.
Parts (for light): numerator, denominator, bar
Params:
- `lhs`: string: what the fraction equals, shown before the "=", e.g. "R₂/R₁" or "cos θ"
- `p`: string, required: the numerator, any expression, e.g. "a + b − c"
- `q`: string, required: the denominator, any expression, e.g. "|A| × |B|"
- `steps`: array: up to 3 more {p, q}: the same fraction again, each equal to the one above
- `names`: boolean: write "numerator" and "denominator" beside the first fraction (default true when there is room)
- `pcolor`: string: numerator colour, #rrggbb
- `qcolor`: string: denominator colour, #rrggbb
- `at`: number, ≥ 0: Play time, s
Example: `{"lhs":"R₂/R₁","p":"sin 2θ_2","q":"sin 2θ_1","steps":[{"p":"sin 90°","q":"sin 30°"},{"p":"1","q":"\\frac{1}{2}"}]}`

## Mathematics

### `triangle` — Triangle (solved from given sides/angles)
Use when: Geometry and trigonometry, triangle law of vectors, resolving forces into a triangle, ray geometry. Give ONE set: {a,b,c} or {b,c,A} or {a,B,C}.
Parts (for light): side-a, side-b, side-c, angle-A, angle-B, angle-C
Params:
- `a`: number, ≥ 0.01: side BC (opposite A)
- `b`: number, ≥ 0.01: side CA (opposite B)
- `c`: number, ≥ 0.01: side AB (opposite C)
- `A`: number, ≥ 0.5, ≤ 179: angle at A in degrees
- `B`: number, ≥ 0.5, ≤ 179: angle at B
- `C`: number, ≥ 0.5, ≤ 179: angle at C
- `names`: object: vertex names, e.g. {"A":"P","B":"Q","C":"R"}
- `side_labels`: object: override side text, e.g. {"a":"x"}; default is the length
- `unit`: string: e.g. "cm"
- `show`: array: default ["sides","angles"]
Example: `{"a":5,"b":4,"c":3,"unit":"cm","show":["sides","angles"]}`

### `graph` — Graph of functions and data (any subject): curves, data points, bars, a moving point, tangents, sliders (plays)
Use when: Any graph: motion graphs, areas under curves, chords and tangents, straight-line relations, sketching y = f(x), experimental data with a best-fit line, bar charts. Live: name numbers in vars and use them in the formulas, give sliders for them (the curves move), play: {var, from, to, seconds} animates one, a marker rides on a curve at x = a var, a tangent shows the slope there.
Parts (for light): the id of each item
Params:
- `x`: object, required: {label, min, max, ticks (optional step for a numbered scale, e.g. 20)}
- `y`: object, required: {label, min, max, ticks}
- `grid`: boolean: graph-paper grid at the ticks (data graphs from a book or experiment)
- `items`: array, required: curve {id, fn, color, label, from?, to?} | area {id, fn, from, to, color: pos|neg} | line {id, from:[x,y], to:[x,y], color, dashed, label} | point {id, at:[x,y], label} | points {id, data:[[x,y],…], color, label} | marker {id, fn, at, label, digits, guides} | tangent {id, fn, at, span, label, digits} | chord {id, fn, from, to, label} | bars {id, groups:[{label, values}], series:[{label, color}]} | text {id, at:[x,y], text}. Colours: ink v a amber green red pos neg or #hex. Any number may be a var name.
- `vars`: object: named numbers used in formulas and positions, e.g. {"k": 0.5, "T": 300}
- `sliders`: array: sliders for vars: [{var, label, min, max, step, unit}]
- `play`: object: {var, from, to, seconds}: Play moves that var from → to
- `readout`: array: rows worked out live: [{label, fn (in the vars, no x), unit, digits}] or [{label, marker: item id}] / [{label, tangent: item id}]
- `at`: number, ≥ 0: Play time, s (with play)
Example: `{"x":{"label":"t","min":0,"max":6},"y":{"label":"v","min":-6,"max":6},"items":[{"id":"line","type":"curve","fn":"6 - 2*x","label":"v = 6 − 2t"},{"id":"pos","type":"area","fn":"6 - 2*x","from":0,"to":3,"color":"pos"},{"id":"neg","type":"area","fn":"6 - 2*x","from":3,"to":6,"color":"neg"}]}`

### `table` — Data table
Use when: A table of values from the book or a question: readings, comparisons, partial pressures, observations. "\n" in a cell breaks the line, "_" makes a subscript (O_2), *Homo sapiens* is italic.
Parts (for light): row-<n> (from 1), head
Params:
- `columns`: array, required: header cells, left to right
- `rows`: array, required: list of rows; each row is a list of cells (text or numbers), as many as columns
- `title`: string: optional heading drawn above the table
- `first_column_bold`: boolean: the first column names the rows
Example: `{"columns":["Gas","Alveoli","Tissues"],"rows":[["O_2",104,40],["CO_2",40,45]],"first_column_bold":true}`

### `panels` — Several figures side by side, lettered (a), (b), (c) (plays)
Use when: A textbook figure made of parts (a), (b), (c): four protists, three fungi, a virus and a phage. Each panel is any figure tool with its own values; numbered labels restart in each panel.
Parts (for light): each panel's own parts
Params:
- `panels`: array, required: 2–6 panels: {tool, params, caption} (caption: e.g. "*Euglena*"; *…* is italic)
- `columns`: number, ≥ 1, ≤ 4: panels per row (default 2; a short last row is centred)
- `letters`: boolean: prefix captions with (a), (b), … (default true)
- `label_mode`: string, one of text|numbers|blank: passed to every labelled panel
- `sequence`: boolean: when played, the panels play one after another, (a) then (b) … (default: all together)
- `at`: number, ≥ 0: time when played, s: passed to every panel that can play (set by Play)
Example: `{"panels":[{"tool":"triangle","params":{"a":5,"b":4,"c":3},"caption":"right-angled"},{"tool":"triangle","params":{"a":6,"b":6,"c":6},"caption":"equilateral"}]}`

### `concept_tree` — Classification chart (concept tree): tap a box, or sort substances into it
Use when: Any textbook classification chart drawn as boxes joined by lines: matter into mixtures and pure substances (NCERT Chem 11 Fig 1.2, preset "matter"), kinds of numbers, forces, tissues. To understand it: tap a box for its test and the chapter's examples (explore), or a quiz where the student taps the box a substance belongs in and gets the question to ask at the branch where they went wrong.
Parts (for light): node-<id> for each box (with its line to the parent)
Params:
- `preset`: string, one of matter: a chapter's own tree with its tests, examples and quiz
- `root`: object: or your own tree: {id, label, test, question, examples: [...], children: [...]}; label may contain \n
- `items`: array: quiz items {name, answer: <node id>, why} (default: the preset's)
- `selected`: string: explore: the box whose test and examples are shown (a tap)
- `quiz`: boolean: the sorting quiz: tap the box where the substance belongs
- `quiz_at`: number, ≥ 0: quiz: which item (0 = first)
- `picked`: string: quiz: the right box, once found
- `wrong`: array: quiz: wrong taps on this item
- `score`: number, ≥ 0: quiz: items right at the first tap
- `tried`: number, ≥ 0: quiz: items finished
Example: `{"preset":"matter"}`

## Maths

### `place_value` — Place value: a number as blocks or discs, its chart, expanded form and name; regroup between places (plays)
Use when: Class 6 Number Play / Large Numbers (and the idea under every carry and borrow): what each digit of a number is worth, shown as base-ten blocks (proportional) or place-value discs (marked 1, 10, 100, 1000), a place-value chart, expanded form and the number name. Regroup: break tens into ones or hundreds into tens and see that the number does not change (4 tens 3 ones = 3 tens 13 ones). Play builds the number place by place.
Parts (for light): ones, tens, hundreds, thousands, chart, expanded
Params:
- `n`: number, required, ≥ 0, ≤ 9999: the number (0–9999)
- `view`: string, one of blocks|discs: objects: base-ten blocks (default) or discs
- `break_tens`: number, ≥ 0, ≤ 9: tens broken into ones (a slider)
- `break_hundreds`: number, ≥ 0, ≤ 9: hundreds broken into tens (a slider)
- `at`: number, ≥ 0: Play time, s (0–6): the number is built place by place
Example: `{"n":3478}`

### `add_sub` — Addition and subtraction with base-ten blocks, the column method and an open number line (plays)
Use when: Class 6 (and revision for anyone): adding or subtracting whole numbers up to 999. Blocks: the ones of both numbers come together; when there are ten or more, ten of them press into one rod and move to the tens (the carry). Subtracting: when there are too few ones, a rod moves over and breaks into ten ones (the borrow), then the second number is taken away. The column method fills in digit by digit as the blocks move, with the engine's words for each place. The line view adds or takes away hundreds, tens and ones as jumps. Opens with an estimate.
Parts (for light): ones, tens, hundreds, carry, borrow, column, line, estimate
Params:
- `op`: string, required, one of add|subtract
- `a`: number, required, ≥ 0, ≤ 999: first number
- `b`: number, required, ≥ 0, ≤ 999: second number (subtract: not larger than a)
- `view`: string, one of blocks|line: blocks (default) or open number line
- `at`: number, ≥ 0: Play time, s
Example: `{"op":"add","a":478,"b":356}`

### `multiply_model` — Multiplication as an array or an area: turn it, split it, and see where the rows of long multiplication come from (plays)
Use when: Class 6 multiplication and its properties, and the same picture later for fractions, squares and algebraic identities. Array (up to 12 × 12): rows of dots counted in skips; turn it to see a × b = b × a; split it to see a × b = a₁ × b + a₂ × b (distributive). Area (up to 99 × 99): each side split by place value, each cell coloured by the place of its product (tens × tens give hundreds), the cells added, and each row of cells shown to be one row of the column method.
Parts (for light): array, rows, split, cells, partials, column
Params:
- `a`: number, required, ≥ 1, ≤ 99: first number (across)
- `b`: number, required, ≥ 1, ≤ 99: second number (down)
- `view`: string, one of array|area: array (default when both ≤ 12) or area
- `turned`: boolean: array: turned a quarter turn (a tap)
- `split`: number, ≥ 0, ≤ 98: array: split the rows after this many (0 = no split; a slider)
- `at`: number, ≥ 0: Play time, s
Example: `{"a":47,"b":36,"view":"area"}`

### `share_divide` — Division as fair sharing with place-value discs, place by place, beside long division (plays)
Use when: Class 6 division with remainders, and the meaning of every line of long division. The dividend is laid out as discs (100, 10, 1) and shared equally among the groups, hundreds first. What cannot be shared is exchanged for ten discs of the next place (the "bring down" step). The leftover ones are the remainder. Long division fills in beside it: each quotient digit is the number of discs each group got. Dividend up to 999, divisor 2 to 9.
Parts (for light): pool, groups, exchange, quotient, remainder, longdiv
Params:
- `a`: number, required, ≥ 1, ≤ 999: dividend
- `b`: number, required, ≥ 2, ≤ 9: divisor: the number of equal groups
- `at`: number, ≥ 0: Play time, s
Example: `{"a":156,"b":4}`

### `equation_steps` — Solving an equation or simplifying a fraction by moving its pieces (plays)
Use when: Class 6–8 equations and rearranging any formula (v = u + at for t): a term crosses "=" and its sign turns into its partner as it passes; a factor crosses as ÷ with a fraction bar unrolling under the whole other side; with blocked: true, a factor first tries to leave while another term still holds it, and snaps back. No rule is written: the motion shows it. Numbers are worked out as soon as a side is all numbers. A fraction alone ("12/18", "6ab/3b", "(2+3)/2") is simplified: shared factors light up in one colour and cancel, a number cracks into factors when needed, a factor inside a sum is held back. strategy "decimal" never cancels 10, 100 or 1000 below the bar: it scales the bottom up to one and writes the decimal (2/10 → 0.2, 3/4 → 75/100 → 0.75). An improper fraction first becomes a mixed number: the top breaks into copies of the bottom, each copy over the bottom cancels to 1, and only the proper part is turned into a decimal (7/3 → 2⅓ → 2 + 0.3̄ → 2.3̄). mixed: true stops at the mixed number in a fraction question.
Parts (for light): equation
Params:
- `equation`: string, required: e.g. "x + 7 = 12", "ab + c = d", "v = u + at", or a fraction "12/18"
- `strategy`: string, one of fraction|decimal: how numbers are simplified (default fraction)
- `solve`: string: the letter to find (default x)
- `blocked`: boolean: show a factor trying to leave too early
- `mixed`: boolean: end an improper fraction as a mixed number (fraction questions)
- `at`: number, ≥ 0: Play time, s (1.6 s per move)
Example: `{"equation":"ab + c = d","solve":"a","blocked":true}`

### `long_division` — Long division past the decimal point: watch the remainders come back (plays)
Use when: Class 7–9 decimals and rational numbers: a fraction or a division written as a decimal (3 ÷ 8 = 0.375, 7 ÷ 3 = 2.3̄, 1 ÷ 7 = 0.1̄42857̄). Zeros appear after the point as they are brought down. Every remainder after the point is a coloured chip in a trail, and the quotient digit it makes has the same colour; when a remainder comes back, the two chips light up and an arrow loops back, the bar is drawn over the digits that will repeat and ghost copies run on. A remainder of 0 turns green and the division stops. Dividend up to 9999, divisor 2 to 99.
Parts (for light): division
Params:
- `a`: number, required, ≥ 0, ≤ 9999: dividend (the top of the fraction)
- `b`: number, required, ≥ 2, ≤ 99: divisor (the bottom)
- `places`: number, ≥ 1, ≤ 10: most digits after the point (default 8)
- `at`: number, ≥ 0: Play time, s (1.4 s per step)
Example: `{"a":1,"b":7}`

### `number_names` — Large numbers: commas, places, periods and the number name, in the Indian or the international system (plays)
Use when: Class 6–8 large numbers. The digits stay put; the toggle (or Play) slides the commas to their places in the other system and regroups the periods (ones, thousands, lakhs, crores ↔ ones, thousands, millions), with each period in its own colour on the digits, the place chart, the brackets and the number name. 0 to 999,999,999.
Parts (for light): digits, chart, periods, name
Params:
- `n`: number, required, ≥ 0, ≤ 999999999: the number
- `system`: string, one of indian|international: which system to show (default indian)
- `at`: number, ≥ 0: Play time, s (0–3.2): slides into the other system
Example: `{"n":123456789}`

### `integer_ops` — Adding and subtracting integers with + and − counters, or as a walk on the number line (plays)
Use when: Class 6–7 integers. Counters: a + and a − together make 0, so they meet and vanish as a pair; to take away counters that are not there, pairs that make 0 appear first (this is why 2 − 5 and 3 − (−4) work). Line: the walker starts at the first number facing the + side; subtracting turns it around; a negative number makes it walk backwards, so subtracting a negative walks forwards. −12 to 12.
Parts (for light): counters, pairs, line, walker
Params:
- `a`: number, required, ≥ -12, ≤ 12: the first number
- `b`: number, required, ≥ -12, ≤ 12: the second number
- `op`: string, required, one of add|subtract: a + b or a − b
- `view`: string, one of counters|line: counters (default) or number line
- `at`: number, ≥ 0: Play time, s
Example: `{"a":3,"b":-5,"op":"subtract"}`

### `factor_tree` — Factor tree: split a number until only primes are left, then gather the primes into powers (plays)
Use when: Class 6–7 prime factorisation (and the start of HCF and LCM). Each split writes the number as two factors; primes are ringed in their own colour (2 blue, 3 red, 5 green, 7 amber…) and stop. At the end the primes drop into one row, smallest first, and gather into powers. Tap "split another way": the tree changes, the primes do not.
Parts (for light): tree, primes, powers
Params:
- `n`: number, required, ≥ 2, ≤ 999999999: the number (up to 999 999 999)
- `split`: string, one of balanced|smallest: first split near the square root (default) or by the smallest prime
- `at`: number, ≥ 0: Play time, s
Example: `{"n":360}`

### `hcf_lcm` — HCF and LCM from prime factors in two overlapping circles (plays)
Use when: Class 6–7 HCF and LCM (and Class 10 fundamental theorem of arithmetic). Each number is written as its primes. Primes the two numbers share pair up, glow, and meet in the overlap; the rest go to their own side. The overlap multiplied is the HCF; everything in both circles multiplied is the LCM. 2 to 999. With c, three circles: each prime goes to the region of exactly the numbers that share it; the middle (all three) is the HCF.
Parts (for light): rows, pairs, venn, hcf, lcm
Params:
- `a`: number, required, ≥ 2, ≤ 999: first number
- `b`: number, required, ≥ 2, ≤ 999: second number
- `c`: number, ≥ 2, ≤ 999: a third number (three circles)
- `at`: number, ≥ 0: Play time, s
Example: `{"a":84,"b":90}`

### `fraction_bar` — Fraction strips: equivalent fractions, comparing, adding and subtracting by cutting into equal parts (plays)
Use when: Class 6–7 fractions. equivalent: a strip a/b and below it the same strip with every part cut into 2, 3, 4… (rows appear one by one; the shaded part never changes length). compare / add / subtract: two strips a/b and c/d are both cut into parts of the same size (the LCM of b and d), so the parts can be counted against each other or slid onto one strip. Denominators up to 12.
Parts (for light): strips, cuts, result
Params:
- `a`: number, required, ≥ 0, ≤ 12: first numerator
- `b`: number, required, ≥ 1, ≤ 12: first denominator
- `c`: number, ≥ 0, ≤ 12: second numerator (compare, add, subtract)
- `d`: number, ≥ 1, ≤ 12: second denominator
- `mode`: string, required, one of equivalent|compare|add|subtract: what to show
- `k`: number, ≥ 2, ≤ 6: equivalent: cut each part into up to k (default 4)
- `at`: number, ≥ 0: Play time, s
Example: `{"a":3,"b":4,"c":2,"d":3,"mode":"compare"}`

### `properties` — Why the number properties hold: rods, arrays and rectangles that move with the expression (plays)
Use when: Class 6–7 properties of whole numbers and integers, with no rule written. law: commutative_add (two rods swap; the end marker does not move), commutative_mul (an array turns a quarter turn: rows become columns), associative_add (a bracket slides from the first pair to the last pair; the total stays), distributive (an a by (b + c) rectangle splits in two and "a ×" is copied to each part), subtract (a − b and b − a: taking more than there is runs past zero, so the order matters). The expression above moves with the picture.
Parts (for light): expression, model
Params:
- `law`: string, required, one of commutative_add|commutative_mul|associative_add|distributive|subtract: which property
- `a`: number, required, ≥ 1, ≤ 12: first number
- `b`: number, required, ≥ 1, ≤ 12: second number
- `c`: number, ≥ 1, ≤ 9: third number (associative_add, distributive)
- `at`: number, ≥ 0: Play time, s
Example: `{"law":"distributive","a":4,"b":3,"c":5}`

### `decimal_place` — Decimals: wholes, tenths, hundredths and thousandths; ×10 and ÷10 move the digits; comparing column by column (plays)
Use when: Class 6–7 decimals. By default: the number as blocks (a whole square is cut into 10 tenth strips and 100 hundredth squares, so a tenth is a strip and a hundredth a small square), its place chart, and its tenths form (2.375 = 2 + 3/10 + 7/100 + 5/1000 = 2375/1000). shift k: × 10^k (or ÷ for negative k): the point stays still and the digits slide past it, zeros appearing where a place is left empty. vs: two decimals in one chart; the missing zeros are filled in, then the columns are compared from the left. Up to 99.999.
Parts (for light): blocks, chart, expanded, compare
Params:
- `n`: number, required, ≥ 0, ≤ 99.999: the decimal (up to 3 places)
- `shift`: number, ≥ -3, ≤ 3: multiply by 10 this many times (negative: divide)
- `vs`: number, ≥ 0, ≤ 99.999: a second decimal to compare with
- `at`: number, ≥ 0: Play time, s
Example: `{"n":2.375}`

### `ratio_tape` — Sharing in a ratio with a tape diagram: equal blocks, the known amount spread over its blocks, then all (plays)
Use when: Class 6–8 ratio and proportion. Two rows of equal blocks (a blocks and b blocks). The known amount (the total, the first part, the second part, or the difference) is marked with a brace, split equally over the blocks it covers, and then every block gets the same value. Use for "share 60 in the ratio 2 : 3" style questions. Ratios are not reduced to decimals.
Parts (for light): blocks, brace, values
Params:
- `a`: number, required, ≥ 1, ≤ 12: first part of the ratio
- `b`: number, required, ≥ 1, ≤ 12: second part of the ratio
- `value`: number, required, ≥ 0: the known amount
- `known`: string, one of total|first|second|difference: what the known amount is (default total)
- `names`: string: two names separated by a comma, e.g. "Asha,Ravi"
- `at`: number, ≥ 0: Play time, s
Example: `{"a":2,"b":3,"value":60,"names":"Asha,Ravi"}`

### `double_line` — A double number line for percentages and ratios: the same ÷ and × on both lines (plays)
Use when: Class 7–8 percentages, unit rate and proportion. Two lines share their marks: top value a matches bottom value b (e.g. 80 marks ↔ 100 %). To reach the target, both lines take the same steps: ÷ down to a common factor, then × up (25 % of 80: ÷4 on both, so 25 % ↔ 20). on: which line the target is on (default bottom).
Parts (for light): lines, steps, answer
Params:
- `a`: number, required, ≥ 0: known value on the top line
- `b`: number, required, ≥ 0: the value it matches on the bottom line
- `target`: number, required, ≥ 0: the value to find the partner of
- `on`: string, one of top|bottom: which line the target is on (default bottom)
- `top`: string: top line label (default the value units, e.g. "marks")
- `bottom`: string: bottom line label (default "%")
- `at`: number, ≥ 0: Play time, s
Example: `{"a":80,"b":100,"target":25,"top":"marks","bottom":"%"}`

### `algebra_tiles` — Algebra tiles: collecting like terms, and expanding brackets as the area of a rectangle (plays)
Use when: Class 7–9 algebra. collect: an expression in x, x², y and numbers ("3x + 2 − x + 4", "2x² + 3x − x² − 5 + 2") as tiles; tiles of one kind slide together while the terms of the expression move the same way; a tile and its negative vanish as a pair; what is left is the answer. expand: (px + q)(rx + s) as a rectangle px + q wide and rx + s tall, filled with x², x and 1 tiles; counting each kind gives the expanded expression.
Parts (for light): tiles, expression, rectangle
Params:
- `mode`: string, required, one of collect|expand|factor: what to show
- `expr`: string: collect: the expression
- `p`: number, ≥ 0, ≤ 3: expand: (px + q)(rx + s)
- `q`: number, ≥ 0, ≤ 5: expand
- `r`: number, ≥ 0, ≤ 3: expand
- `s`: number, ≥ 0, ≤ 5: expand
- `b`: number, ≥ 0, ≤ 10: factor: x² + bx + c
- `c`: number, ≥ 0, ≤ 25: factor
- `at`: number, ≥ 0: Play time, s
Example: `{"mode":"collect","expr":"3x + 2 - x + 4"}`

### `mistake` — Mistake doctor: a common wrong step, tested with a picture, next to the right one (plays)
Use when: Any class, as a "common mistake" figure: the slip is written the way students write it, a picture tests it (a balance that tips when the answer is put back in; fraction strips; bars of hundredths; the square of a + b; a hundred square; an arrow flipped twice), the slip is struck out, and the right step passes the same test. Cases: transpose_sign, cancel_sum, add_fractions, decimal_length, square_sum, decimal_multiply, subtract_negative.
Parts (for light): slip, test, fix
Params:
- `case`: string, required, one of transpose_sign|cancel_sum|add_fractions|decimal_length|square_sum|decimal_multiply|subtract_negative: which mistake
- `a`: number: first number of the case
- `b`: number: second number
- `c`: number: third number (add_fractions)
- `d`: number: fourth number (add_fractions)
- `at`: number, ≥ 0: Play time, s
Example: `{"case":"add_fractions","a":1,"b":2,"c":1,"d":3}`

### `prime_proof` — Proofs with prime chips: a prime that divides a² divides a; why √n is irrational (plays)
Use when: Class 10 Real Numbers (Theorem 1.2 and the irrationality proofs). square_divides (a, p): the primes of a are chips; a² is two copies of them, so a prime p of a² is one of the chips of a itself, and a prime that is not in a finds no match in a². sqrt_irrational (n prime): a and b are bags of primes with nothing in common; squaring and the theorem push n into the bag of a, then into the bag of b, and the "nothing in common" wall breaks.
Parts (for light): chips, bags, working
Params:
- `show`: string, required, one of square_divides|sqrt_irrational: which proof
- `a`: number, ≥ 2, ≤ 999: square_divides: the number a
- `p`: number, ≥ 2, ≤ 97: square_divides: a prime that divides a
- `n`: number, ≥ 2, ≤ 13: sqrt_irrational: the prime under the root
- `at`: number, ≥ 0: Play time, s
Example: `{"show":"sqrt_irrational","n":2}`

### `worked_steps` — A worked example played step by step: numbers copied from the question into a moving maths picture and the answers copied back (plays)
Use when: Any maths worked example or exercise solution: the question stays on top, the steps appear one at a time as the reader scrolls (or plays), and a step can carry pictures: an equation whose terms move across "=" ({eq, solve}), a long division ({longdiv: [a, b]}) or any maths figure tool ({tool, params}, e.g. factor_tree, hcf_lcm, prime_proof). With in/out the number flies from the question into the picture and the answer flies back into the step. In notes, an example block uses it through "play": one entry per step, null or a picture or a list.
Parts (for light): question, steps, picture
Params:
- `problem`: string: the question, shown on top (numbers fly from here)
- `steps`: array, required: list of {say: "words, may hold $…$ maths", maths?: picture or list of pictures; a picture is {eq, solve, …} | {longdiv: [a, b], places} | {tool, params}, each with optional in (a number in the question or the step) and out (maths written exactly so in say)}
- `at`: number, ≥ 0: Play time, s
Example: `{"problem":"Find the HCF of 6 and 20.","steps":[{"say":"$6=2\\times3$ and $20=2^2\\times5$.","maths":[{"tool":"factor_tree","params":{"n":6},"in":"6","out":"2\\times3"},{"tool":"factor_tree","params":{"n":20},"in":"20","out":"2^2\\times5"}]},{"say":"The common prime 2 gives $\\operatorname{HCF}=2$."}]}`

### `geometry` — Geometry kit: pieces are cut, slid and turned to show why angle and area facts are true (plays)
Use when: Classes 6–10 geometry. show: angle_measure (a, a protractor reads it), triangle_angle_sum (a, b: the corners slide to the top and fill a straight line), parallel_transversal (a = angle, relation corresponding | alternate | co_interior), parallelogram_area (base, height, slant), triangle_area (base, height, apex), circle_area (r, slices), pythagoras (a, b legs). Lengths and angles keep one colour in the picture and in the working.
Parts (for light): figure, working
Params:
- `show`: string, required, one of angle_measure|triangle_angle_sum|parallel_transversal|parallelogram_area|triangle_area|circle_area|pythagoras: which picture
- `a`: number: an angle in degrees (angle_measure, triangle_angle_sum, parallel_transversal) or a leg (pythagoras)
- `b`: number: second angle (triangle_angle_sum) or second leg (pythagoras)
- `relation`: string, one of corresponding|alternate|co_interior: parallel_transversal: which pair
- `base`: number, ≥ 1, ≤ 12: parallelogram/triangle base
- `height`: number, ≥ 1, ≤ 8: parallelogram/triangle height
- `slant`: number, ≥ 0, ≤ 6: parallelogram: how far the top is shifted; triangle: where the apex sits along the base
- `r`: number, ≥ 1, ≤ 20: circle radius
- `slices`: number, ≥ 8, ≤ 32: circle_area: number of slices (even)
- `at`: number, ≥ 0: Play time, s
Example: `{"show":"triangle_angle_sum","a":50,"b":60}`

### `sci_notation` — Powers of ten: a number as a × 10ⁿ, products, quotients, sums and differences in standard form (plays)
Use when: Physics and chemistry numbers such as 6.023 × 10²³, 1.6 × 10⁻¹⁹ or 5.83 × 10⁻⁶. By default (only n): a long number written as a × 10ⁿ: the point slides one place at a time to just after the first non-zero digit, and the places it moved are the power (right = negative, left = positive). With op: mul or div: multiply or divide the numbers, add or subtract the powers, then tidy so the number is between 1 and 10. With op: add or sub: both numbers get the same power of ten first, then the numbers are added or subtracted. Numbers are written like "5.2e3" or "3e-4". Use it for Avogadro-sized and atomic-sized numbers, ppm, charge, energy and wavelength calculations.
Parts (for light): number, point, power, result
Params:
- `n`: string: write mode: a plain number as digits, e.g. "0.0000058" or "602300000000000000000000"
- `op`: string, one of mul|div|add|sub: a calculation with two standard-form numbers
- `a`: string: first number, e.g. "5.2e3" (mantissa e power); a plain "7" is 7 × 10⁰
- `b`: string: second number, e.g. "3e-4"
- `places`: number, ≥ 0, ≤ 6: div: decimal places kept when the mantissas do not divide exactly (default 3)
- `at`: number, ≥ 0: Play time, s
Example: `{"n":"0.0000058"}`

### `decimal_column` — Adding and subtracting decimals in a column: points under points, carries and borrows (plays)
Use when: Any sum or difference of decimals in physics and chemistry: total moles 0.213 + 0.47, a temperature change 354.11 − 353.23, 1 − 0.504, 273.15 − 2.2. The numbers are written so the points sit under each other, the missing places are filled with 0, then the columns are worked from the right with the carries or borrows written; the answer's point drops straight down. For subtraction the first number must be the larger.
Parts (for light): top, bottom, point, answer, carry
Params:
- `a`: string, required: first number as plain digits, e.g. "354.11"
- `b`: string, required: second number, e.g. "353.23"
- `op`: string, one of add|sub: add (default) or sub (a − b, with a ≥ b)
- `at`: number, ≥ 0: Play time, s
Example: `{"a":"0.213","b":"0.47","op":"add"}`

### `square_root` — Square roots: √n squeezed between two squares, digit by digit (plays)
Use when: A square root in physics or chemistry that is not a quick perfect square: √(2gh) = √196 = 14, √2, √19.6, √0.5. √n lies between two whole-number squares; the next digit is found by trying tenths, then hundredths, so the interval shrinks around the root; a perfect square stops at once; the last place is rounded by testing the middle. Exact digits, no calculator. (Squares as areas: multiply_model, or mistake with case square_sum.)
Parts (for light): interval, answer
Params:
- `n`: string, required: the number as plain digits, e.g. "196", "2", "0.041"
- `places`: number, ≥ 0, ≤ 4: decimal places wanted (default 2)
- `at`: number, ≥ 0: Play time, s
Example: `{"n":"2"}`

### `trig_value` — Exact trig special angles and inverse values with reference triangles (plays)
Use when: Exact sin, cos, tan (special angles through 360°) or inverse values; show a reference triangle, signed quadrant and exact symbolic ratio.
Parts (for light): reference, triangle, angle, circle, point, opposite, adjacent, hypotenuse, quadrant, ratio, value, answer
Params:
- `fn`: string, required, one of sin|cos|tan|asin|acos|atan: sin, cos, tan, asin, acos, atan
- `angle`: number: whole-number special angle from 0 through 360 degrees (direct functions only)
- `value`: string: exact string for inverse functions, e.g. 1/2, sqrt3/2, -sqrt2/2
- `at`: number, ≥ 0: Play time, s
Example: `{"fn":"sin","angle":30}`

### `unit_convert` — Exact dimensional-analysis conversion with cancelling units (plays)
Use when: Length, time, speed, mass and energy conversions using cancelling conversion fractions, with exact decimal or rational results.
Parts (for light): input, factor, cancellation, arithmetic, answer, exponent
Params:
- `value`: string, required: signed exact plain decimal string, e.g. 36 or 0.125
- `from`: string, required: km, m, cm, mm, year, day, h, min, s, km/h, m/s, t, kg, g, kJ, J
- `to`: string, required: target unit of the same kind
- `at`: number, ≥ 0: Play time, s
Example: `{"value":"36","from":"km/h","to":"m/s"}`

### `math_expr` — A fraction, square root or power written correctly
Use when: Whenever a figure or a note must show p/q, a surd or a power exactly: 3/4, -sqrt2/2, 1/sqrt3, x^2/3, 10^-3. Give the expression as text; the bar, the root sign and the power are drawn for you, so they are never mistyped.
Parts (for light): expression
Params:
- `expr`: string, required: one fraction at most: -sqrt2/2, 3/4, 1/sqrt3, 5/x^2, sqrt3, 2^10. sqrt3 and √3 both work
- `label`: string: optional text written before it, e.g. "cos 135° ="
- `size`: number, ≥ 16, ≤ 48: text size (default 34)
Example: `{"expr":"-sqrt2/2","label":"cos 135° ="}`

### `formula_sub` — A formula, then the same formula with the given values put in (colour-matched) (plays)
Use when: Whenever a step uses a formula: show the formula first, then put the numbers in. Each symbol has its own colour and its value keeps that colour as it drops into place, so no sentence is needed to say which number went where. Do the arithmetic after it with the other maths tools.
Parts (for light): formula, values
Params:
- `lhs`: string: left side, e.g. "A·B", "v", "F"
- `tokens`: array, required: the right side in order. A var name ("r", or "r^2" for a power 2 to 4), an operator ("+", "−", "×", "/"), a plain number ("1/2", "2"), a stacked fraction {"frac":[[tokens],[tokens]]}, a root {"sqrt":[tokens]} or a bracketed group with a power {"group":[tokens],"pow":2}. Two factors side by side are a product. A constant such as π is a var too: {sym:"π", val:"π"}
- `vars`: array, required: each symbol with its value: {sym:"A_x", val:"1"}; "_" makes a subscript; a value may be -sqrt2/2, 3/4, 2.5 or π; negative values go in brackets. Optional c picks the colour (0 blue, 1 amber, 2 purple, 3 red, 4 green)
- `title`: string: a short heading, e.g. "Scalar product from components"
- `at`: number, ≥ 0: Play time, s
Example: `{"lhs":"A·B","title":"Scalar product from components","tokens":["A_x","B_x","+","A_y","B_y"],"vars":[{"sym":"A_x","val":"1"},{"sym":"B_x","val":"1"},{"sym":"A_y","val":"1"},{"sym":"B_y","val":"-1"}]}`

### `calc_lines` — A calculation worked line by line, each line the one above worked one step further (plays)
Use when: Any arithmetic in Class 11 and 12: substituting numbers, multiplying out, cancelling, adding or subtracting, dividing. The lines are written one under the other; each new line slides in from the one above with the changed line lit, and ends in a green answer box. Use it instead of a picture for adding, subtracting or multiplying. Numbers, + − × ÷ / and brackets only (fractions with /, nested fractions with brackets: 1/(1/2)). Every line must have the same value; the tool checks this exactly.
Parts (for light): lines, answer
Params:
- `lhs`: string: what the first line equals, e.g. "A·B", "R₂", "cos θ"
- `lines`: array, required: the working, first to last, e.g. ["1×1 + 1×(−1)", "1 − 1", "0"]; 2 to 6 lines
- `unit`: string: a unit written after the last line, e.g. "m", "m/s"
- `at`: number, ≥ 0: Play time, s
Example: `{"lhs":"A·B","lines":["1×1 + 1×(−1)","1 − 1","0"]}`

### `frac_div` — A fraction over a fraction, e.g. 1/(1/2): flip the lower fraction, move it up as a product, multiply across, simplify (plays)
Use when: Whenever a calculation has a fraction divided by a fraction or by a number (1/(1/2), (3/4)/(5/6), 2/(1/3), (1/2)/3), the step most students get wrong. It shows the lower fraction flipping, moving up beside the upper one with ×, the numerators multiplying together and the denominators multiplying together, then the simplified answer, each number keeping its colour.
Parts (for light): upper, lower, answer
Params:
- `n`: string, required: the upper part: a whole number or a fraction, e.g. "1", "3/4"
- `d`: string, required: the lower part: a whole number or a fraction, e.g. "1/2", "5/6", "3"
- `lhs`: string: what it equals, e.g. "R₂/R₁"
- `at`: number, ≥ 0: Play time, s
Example: `{"n":"1","d":"1/2","lhs":"R₂/R₁"}`

### `derive_steps` — A derivation as a chain of equations, each line from the one above with its operation named (plays)
Use when: Calculus and algebra derivations: separate the variables, integrate with limits, apply the limits, solve for the result, differentiate to check. Each line slides in under the last with a short label (separate, integrate, limits, solve) and the parts that changed in amber; the last line is the result, boxed in green. Lines are written in a small LaTeX subset: \frac{a}{b}, \sqrt{x}, x^{2}, x_{1}, \int_{0}^{t}, \ln, \sin, greek letters (\theta), + - = ( ). Each line must follow from the one above; the tool checks only that the lines can be written, so the content is checked separately.
Parts (for light): lines, answer
Params:
- `lines`: array, required: 2 to 6 items {eq, op}: eq the equation in the LaTeX subset, op a label of up to 14 characters such as "separate", "integrate", "limits", "solve" (the first line has none)
- `at`: number, ≥ 0: Play time, s
Example: `{"lines":[{"eq":"\\frac{dv}{dt}=-kv^{2}"},{"eq":"\\frac{dv}{v^{2}}=-k\\,dt","op":"separate"},{"eq":"-\\frac{1}{v}+\\frac{1}{u}=-kt","op":"integrate"},{"eq":"v=\\frac{u}{1+kut}","op":"solve"}]}`

### `frac_pq` — Any expression over any expression, drawn as a proper fraction (P over Q) (plays)
Use when: Whenever a fraction has a whole expression on top or underneath: R₂/R₁ = sin 2θ₂ / sin 2θ₁, (a + b − c)/(d × e), cos θ = A·B / |A||B|. Write p and q as plain text (x_1, x^2, √(...), greek words, + − × ·, even \frac{}{} inside) and the bar is drawn as wide as the wider part. Optional steps write the same fraction again on the lines below, each line equal to the one above (put the values in, simplify). Numerator and denominator come in one after the other and are named, so students see which is which.
Parts (for light): numerator, denominator, bar
Params:
- `lhs`: string: what the fraction equals, shown before the "=", e.g. "R₂/R₁" or "cos θ"
- `p`: string, required: the numerator, any expression, e.g. "a + b − c"
- `q`: string, required: the denominator, any expression, e.g. "|A| × |B|"
- `steps`: array: up to 3 more {p, q}: the same fraction again, each equal to the one above
- `names`: boolean: write "numerator" and "denominator" beside the first fraction (default true when there is room)
- `pcolor`: string: numerator colour, #rrggbb
- `qcolor`: string: denominator colour, #rrggbb
- `at`: number, ≥ 0: Play time, s
Example: `{"lhs":"R₂/R₁","p":"sin 2θ_2","q":"sin 2θ_1","steps":[{"p":"sin 90°","q":"sin 30°"},{"p":"1","q":"\\frac{1}{2}"}]}`

## Physics

### `vectors` — Vectors on axes
Use when: Vector addition (triangle or parallelogram law), resolving a vector into x/y components, relative velocity, displacement on a plane.
Parts (for light): v-<label> for each vector, resultant, components, parallelogram
Params:
- `vectors`: array, required: list of {label, magnitude (>0), angle (degrees from +x, anticlockwise), color (ink|v|a|amber|green), from: "origin" | "tip:<label of an earlier vector>"}
- `show_components`: boolean: dashed x/y components for vectors drawn from the origin
- `show_resultant`: boolean: draw the resultant from the origin to the final tip (tip-to-tail) or the vector sum (all from origin)
- `resultant_label`: string: default "R"
- `parallelogram`: boolean: with exactly two vectors from the origin, draw the dashed parallelogram
- `show_angles`: boolean: arc and θ value for each vector from the origin
- `unit`: string: unit shown after magnitudes, e.g. "N" or "m/s"
Example: `{"vectors":[{"label":"A","magnitude":4,"angle":0,"color":"v"},{"label":"B","magnitude":3,"angle":60,"color":"a"}],"show_resultant":true,"parallelogram":true,"show_angles":true}`

### `triangle` — Triangle (solved from given sides/angles)
Use when: Geometry and trigonometry, triangle law of vectors, resolving forces into a triangle, ray geometry. Give ONE set: {a,b,c} or {b,c,A} or {a,B,C}.
Parts (for light): side-a, side-b, side-c, angle-A, angle-B, angle-C
Params:
- `a`: number, ≥ 0.01: side BC (opposite A)
- `b`: number, ≥ 0.01: side CA (opposite B)
- `c`: number, ≥ 0.01: side AB (opposite C)
- `A`: number, ≥ 0.5, ≤ 179: angle at A in degrees
- `B`: number, ≥ 0.5, ≤ 179: angle at B
- `C`: number, ≥ 0.5, ≤ 179: angle at C
- `names`: object: vertex names, e.g. {"A":"P","B":"Q","C":"R"}
- `side_labels`: object: override side text, e.g. {"a":"x"}; default is the length
- `unit`: string: e.g. "cm"
- `show`: array: default ["sides","angles"]
Example: `{"a":5,"b":4,"c":3,"unit":"cm","show":["sides","angles"]}`

### `incline` — Block on an inclined plane (free-body diagram)
Use when: Forces on an incline: weight and its components, normal reaction, friction, an applied push/pull along the plane.
Parts (for light): weight, normal, friction, components, applied, angle
Params:
- `angle`: number, required, ≥ 5, ≤ 70: incline angle θ in degrees
- `forces`: array: default ["weight","normal","friction"]
- `friction`: string, one of up|down: friction direction along the slope (default "up": the block tends to slide down)
- `applied`: string, one of up|down: direction of the applied force along the slope
- `labels`: object: override text, e.g. {"weight":"W","applied":"F"}
- `angle_label`: string: default "θ"; use e.g. "30°"
Example: `{"angle":30,"forces":["weight","normal","friction","components"],"friction":"up"}`

### `cycle` — Cycle wheel
Use when: Any repeating sequence of stages: cell cycle, Krebs cycle, Calvin cycle, water/carbon/nitrogen cycle, menstrual cycle, a thermodynamic cycle in words.
Parts (for light): each stage id, the branch id, group
Params:
- `stages`: array, required: in order: {id, label, sub (optional short line), weight (relative arc size, default 1), color (v|a|amber|green|ink)}
- `clockwise`: boolean: default true
- `center`: string: text in the middle, e.g. "Cell cycle"
- `group`: object: {label, stages: [ids]}: an outer bracket arc, e.g. Interphase over G1, S, G2
- `branch`: object: {from: stage id, id, label, sub, back: true if it can return}: an exit branch such as G0
Example: `{"stages":[{"id":"g1","label":"G₁ phase","weight":4},{"id":"s","label":"S phase","sub":"DNA synthesis","weight":4},{"id":"g2","label":"G₂ phase","weight":3},{"id":"m","label":"M phase","sub":"mitosis + cytokinesis","weight":1,"color":"a"}],"center":"Cell cycle","group":{"label":"Interphase","stages":["g1","s","g2"]},"branch":{"from":"g1","id":"g0","label":"G₀","sub":"quiescent stage","back":true}}`

### `line_motion` — Motion along a straight line (positions and displacements on the x-axis)
Use when: Position, path length vs displacement, choosing an origin and positive direction, a trip out and back, relative positions of two bodies on a line.
Parts (for light): p-<point label>, m-<index of move, from 1>
Params:
- `points`: array, required: marked positions: {label, x (number), note (optional short text below)}; the origin O at x = 0 is drawn automatically
- `moves`: array: arrows between positions, drawn in order: {from (x), to (x), label (e.g. "displacement +360 m"), color (v|a|green|amber|ink)}
- `unit`: string: unit for the scale, e.g. "m"
- `origin_label`: string: default "O"
Example: `{"points":[{"label":"P","x":360},{"label":"Q","x":240}],"moves":[{"from":0,"to":360,"label":"O → P: +360 m","color":"v"},{"from":360,"to":240,"label":"P → Q: −120 m","color":"a"}],"unit":"m"}`

### `graph` — Graph of functions and data (any subject): curves, data points, bars, a moving point, tangents, sliders (plays)
Use when: Any graph: motion graphs, areas under curves, chords and tangents, straight-line relations, sketching y = f(x), experimental data with a best-fit line, bar charts. Live: name numbers in vars and use them in the formulas, give sliders for them (the curves move), play: {var, from, to, seconds} animates one, a marker rides on a curve at x = a var, a tangent shows the slope there.
Parts (for light): the id of each item
Params:
- `x`: object, required: {label, min, max, ticks (optional step for a numbered scale, e.g. 20)}
- `y`: object, required: {label, min, max, ticks}
- `grid`: boolean: graph-paper grid at the ticks (data graphs from a book or experiment)
- `items`: array, required: curve {id, fn, color, label, from?, to?} | area {id, fn, from, to, color: pos|neg} | line {id, from:[x,y], to:[x,y], color, dashed, label} | point {id, at:[x,y], label} | points {id, data:[[x,y],…], color, label} | marker {id, fn, at, label, digits, guides} | tangent {id, fn, at, span, label, digits} | chord {id, fn, from, to, label} | bars {id, groups:[{label, values}], series:[{label, color}]} | text {id, at:[x,y], text}. Colours: ink v a amber green red pos neg or #hex. Any number may be a var name.
- `vars`: object: named numbers used in formulas and positions, e.g. {"k": 0.5, "T": 300}
- `sliders`: array: sliders for vars: [{var, label, min, max, step, unit}]
- `play`: object: {var, from, to, seconds}: Play moves that var from → to
- `readout`: array: rows worked out live: [{label, fn (in the vars, no x), unit, digits}] or [{label, marker: item id}] / [{label, tangent: item id}]
- `at`: number, ≥ 0: Play time, s (with play)
Example: `{"x":{"label":"t","min":0,"max":6},"y":{"label":"v","min":-6,"max":6},"items":[{"id":"line","type":"curve","fn":"6 - 2*x","label":"v = 6 − 2t"},{"id":"pos","type":"area","fn":"6 - 2*x","from":0,"to":3,"color":"pos"},{"id":"neg","type":"area","fn":"6 - 2*x","from":3,"to":6,"color":"neg"}]}`

### `table` — Data table
Use when: A table of values from the book or a question: readings, comparisons, partial pressures, observations. "\n" in a cell breaks the line, "_" makes a subscript (O_2), *Homo sapiens* is italic.
Parts (for light): row-<n> (from 1), head
Params:
- `columns`: array, required: header cells, left to right
- `rows`: array, required: list of rows; each row is a list of cells (text or numbers), as many as columns
- `title`: string: optional heading drawn above the table
- `first_column_bold`: boolean: the first column names the rows
Example: `{"columns":["Gas","Alveoli","Tissues"],"rows":[["O_2",104,40],["CO_2",40,45]],"first_column_bold":true}`

### `panels` — Several figures side by side, lettered (a), (b), (c) (plays)
Use when: A textbook figure made of parts (a), (b), (c): four protists, three fungi, a virus and a phage. Each panel is any figure tool with its own values; numbered labels restart in each panel.
Parts (for light): each panel's own parts
Params:
- `panels`: array, required: 2–6 panels: {tool, params, caption} (caption: e.g. "*Euglena*"; *…* is italic)
- `columns`: number, ≥ 1, ≤ 4: panels per row (default 2; a short last row is centred)
- `letters`: boolean: prefix captions with (a), (b), … (default true)
- `label_mode`: string, one of text|numbers|blank: passed to every labelled panel
- `sequence`: boolean: when played, the panels play one after another, (a) then (b) … (default: all together)
- `at`: number, ≥ 0: time when played, s: passed to every panel that can play (set by Play)
Example: `{"panels":[{"tool":"triangle","params":{"a":5,"b":4,"c":3},"caption":"right-angled"},{"tool":"triangle","params":{"a":6,"b":6,"c":6},"caption":"equilateral"}]}`

### `concept_tree` — Classification chart (concept tree): tap a box, or sort substances into it
Use when: Any textbook classification chart drawn as boxes joined by lines: matter into mixtures and pure substances (NCERT Chem 11 Fig 1.2, preset "matter"), kinds of numbers, forces, tissues. To understand it: tap a box for its test and the chapter's examples (explore), or a quiz where the student taps the box a substance belongs in and gets the question to ask at the branch where they went wrong.
Parts (for light): node-<id> for each box (with its line to the parent)
Params:
- `preset`: string, one of matter: a chapter's own tree with its tests, examples and quiz
- `root`: object: or your own tree: {id, label, test, question, examples: [...], children: [...]}; label may contain \n
- `items`: array: quiz items {name, answer: <node id>, why} (default: the preset's)
- `selected`: string: explore: the box whose test and examples are shown (a tap)
- `quiz`: boolean: the sorting quiz: tap the box where the substance belongs
- `quiz_at`: number, ≥ 0: quiz: which item (0 = first)
- `picked`: string: quiz: the right box, once found
- `wrong`: array: quiz: wrong taps on this item
- `score`: number, ≥ 0: quiz: items right at the first tap
- `tried`: number, ≥ 0: quiz: items finished
Example: `{"preset":"matter"}`

### `fig-vt-slope` — v–t curve with chord (average a) and tangent (instantaneous a)
Use when: v–t curve with chord (average a) and tangent (instantaneous a)
Parts (for light): chord, tangent
Params:
Example: `{}`

### `fig-signs` — 4 panels: velocity and acceleration arrows, same vs opposite direction
Use when: 4 panels: velocity and acceleration arrows, same vs opposite direction
Parts (for light): same, opp
Params:
Example: `{}`

### `fig-vt-shapes` — constant acceleration: sloping v–t line next to a flat a–t line
Use when: constant acceleration: sloping v–t line next to a flat a–t line
Parts (for light): vt, at
Params:
Example: `{}`

### `fig-xt-curves` — three x–t graphs: curving up, straight, curving down
Use when: three x–t graphs: curving up, straight, curving down
Parts (for light): up, straight, down
Params:
Example: `{}`

### `fig-area` — interactive v = 6 − 2t graph with a time slider; green area above, red below
Use when: interactive v = 6 − 2t graph with a time slider; green area above, red below
Parts (for light): pos, neg
Params:
Example: `{}`

### `portrait` — Portrait of a scientist (public-domain photograph with its credit)
Use when: The side boxes about scientists (NCERT Chem 11 Ch 1: Lavoisier, Proust, Gay-Lussac, Avogadro, Dalton; Ch 2: Planck, Einstein, Bohr, de Broglie, Heisenberg, Schrödinger; Ch 6: Faraday, Arrhenius).
Parts (for light): photo
Params:
- `person`: string, required, one of planck|einstein|bohr|debroglie|heisenberg|schrodinger|lavoisier|proust|gaylussac|avogadro|dalton|faraday|arrhenius: who
- `credit`: boolean: false hides the source line under the picture (keep it on in the notes)
Example: `{"person":"bohr"}`

### `equation_steps` — Solving an equation or simplifying a fraction by moving its pieces (plays)
Use when: Class 6–8 equations and rearranging any formula (v = u + at for t): a term crosses "=" and its sign turns into its partner as it passes; a factor crosses as ÷ with a fraction bar unrolling under the whole other side; with blocked: true, a factor first tries to leave while another term still holds it, and snaps back. No rule is written: the motion shows it. Numbers are worked out as soon as a side is all numbers. A fraction alone ("12/18", "6ab/3b", "(2+3)/2") is simplified: shared factors light up in one colour and cancel, a number cracks into factors when needed, a factor inside a sum is held back. strategy "decimal" never cancels 10, 100 or 1000 below the bar: it scales the bottom up to one and writes the decimal (2/10 → 0.2, 3/4 → 75/100 → 0.75). An improper fraction first becomes a mixed number: the top breaks into copies of the bottom, each copy over the bottom cancels to 1, and only the proper part is turned into a decimal (7/3 → 2⅓ → 2 + 0.3̄ → 2.3̄). mixed: true stops at the mixed number in a fraction question.
Parts (for light): equation
Params:
- `equation`: string, required: e.g. "x + 7 = 12", "ab + c = d", "v = u + at", or a fraction "12/18"
- `strategy`: string, one of fraction|decimal: how numbers are simplified (default fraction)
- `solve`: string: the letter to find (default x)
- `blocked`: boolean: show a factor trying to leave too early
- `mixed`: boolean: end an improper fraction as a mixed number (fraction questions)
- `at`: number, ≥ 0: Play time, s (1.6 s per move)
Example: `{"equation":"ab + c = d","solve":"a","blocked":true}`

### `double_line` — A double number line for percentages and ratios: the same ÷ and × on both lines (plays)
Use when: Class 7–8 percentages, unit rate and proportion. Two lines share their marks: top value a matches bottom value b (e.g. 80 marks ↔ 100 %). To reach the target, both lines take the same steps: ÷ down to a common factor, then × up (25 % of 80: ÷4 on both, so 25 % ↔ 20). on: which line the target is on (default bottom).
Parts (for light): lines, steps, answer
Params:
- `a`: number, required, ≥ 0: known value on the top line
- `b`: number, required, ≥ 0: the value it matches on the bottom line
- `target`: number, required, ≥ 0: the value to find the partner of
- `on`: string, one of top|bottom: which line the target is on (default bottom)
- `top`: string: top line label (default the value units, e.g. "marks")
- `bottom`: string: bottom line label (default "%")
- `at`: number, ≥ 0: Play time, s
Example: `{"a":80,"b":100,"target":25,"top":"marks","bottom":"%"}`

### `dot_product` — Scalar (dot) product of two vectors, with projections
Use when: A·B = AB cos θ; the projection of B on A (B cos θ) or of A on B (A cos θ); the sign of a dot product.
Parts (for light): vec-a, vec-b, angle, proj-b, proj-a
Params:
- `A`: number, required, ≥ 0.1: magnitude of A (drawn along +x)
- `B`: number, required, ≥ 0.1: magnitude of B
- `theta`: number, required, ≥ 0, ≤ 180: angle between A and B, degrees
- `show`: string, one of angle|proj_b|proj_a|both: angle only, projection of B on A, of A on B, or both
- `names`: object: vector names, default {"A":"A","B":"B"}
- `values`: boolean: false: show symbols only (F, d, θ) instead of the given numbers
Example: `{"A":4,"B":3,"theta":50,"show":"proj_b"}`

### `work_force` — Work done by a constant force at an angle to the displacement
Use when: W = F d cos θ; positive, zero and negative work; the component of a force along the displacement.
Parts (for light): block, force, along, perp, displacement, angle
Params:
- `F`: number, required, ≥ 0: force, N
- `theta`: number, required, ≥ 0, ≤ 180: angle between F and the displacement, degrees
- `d`: number, required, ≥ 0: displacement, m (to the right)
- `components`: boolean: show F cos θ and F sin θ (default true)
- `values`: boolean: false: show symbols only (F, d, θ) instead of the given numbers
Example: `{"F":50,"theta":30,"d":4}`

### `force_area` — Work by a variable force: strips under F(x) and the area under the curve
Use when: W ≈ Σ F(x)Δx with rectangular strips, and W = ∫F dx as the strips get thinner; area under a force–displacement graph.
Parts (for light): curve, strips, strip, area, xi, xf
Params:
- `fn`: string, required: F(x) as a formula in x, e.g. "2 + 3*(1 - exp(-x/2))"
- `x_max`: number, required, ≥ 0.1: right end of the x axis
- `y_max`: number, required: top of the F axis
- `y_min`: number: bottom of the F axis (default 0)
- `xi`: number, required: initial position
- `xf`: number, required: final position
- `strips`: number, ≥ 0, ≤ 60: number of rectangles; 0 = the exact area
- `highlight`: number: strip number (1 = first) drawn hatched, with ΔW = F(x)Δx
- `ticks`: boolean: numbered axes (default false: the textbook look, only xᵢ and x_f)
- `x_label`: string
- `y_label`: string
- `unit`: string: unit of the work, e.g. "J"
Example: `{"fn":"2.2 + 2.2*(1 - exp(-0.45*x)) - 0.05*x","x_max":10,"y_max":5,"xi":1.5,"xf":8.5,"strips":10,"highlight":3}`

### `fx_graph` — Force–displacement graph of straight pieces, with the work shown as areas
Use when: Work from the area under an F–x graph made of lines (rectangles, triangles, trapeziums); applied and frictional forces; positive and negative areas.
Parts (for light): f-<id> for each force
Params:
- `forces`: array, required: list of {id, label, points: [[x, F], ...] in order of x, color (v|a|amber|green|ink), shade (default true)}
- `x_max`: number, required, ≥ 0.1
- `y_max`: number, required
- `y_min`: number
- `x_ticks`: array: numbers or {at, label}
- `y_ticks`: array: numbers or {at, label}
- `vertices`: array: letters at points: [{at: [x, F], text}]
- `x_label`: string
- `y_label`: string
- `unit`: string: unit of work (default J)
Example: `{"forces":[{"id":"F","label":"F","points":[[0,100],[10,100],[20,50]],"color":"v"},{"id":"f","label":"f","points":[[0,-50],[20,-50]],"color":"a"}],"x_max":22,"y_max":120,"y_min":-70,"x_ticks":[10,20],"y_ticks":[50,100,-50],"x_label":"x (m)","y_label":"Force (N)"}`

### `free_fall_energy` — Ball dropped from a height: potential energy turning into kinetic energy
Use when: Conservation of mechanical energy in free fall: E = mgH = mgh + ½mv² = ½mv_f²; speed at a height.
Parts (for light): cliff, ball-top, ball-h, ball-ground, height-H, height-h, energy-U, energy-K
Params:
- `H`: number, required, ≥ 0.1: height of the drop, m
- `h`: number, required, ≥ 0: a height on the way down, m (≤ H)
- `m`: number, ≥ 0: mass, kg (for the energies)
- `g`: number, ≥ 0.1: default 9.8
- `bars`: boolean: energy bars beside the drop (default true)
- `values`: boolean: false: show symbols only (F, d, θ) instead of the given numbers
Example: `{"H":20,"h":8,"m":1}`

### `vertical_circle` — Bob on a string moving in a vertical circle
Use when: Motion in a vertical circle: speed and tension at the lowest point, the side and the top; the least speed for a complete circle (√(5gL)); where the string goes slack.
Parts (for light): string, bob, v0, tension-a, weight-a, point-b, point-c, tension-c, weight-c, path, slack
Params:
- `L`: number, required, ≥ 0.05: string length, m
- `v0`: number, required, ≥ 0: speed given at the lowest point A, m/s
- `m`: number, ≥ 0: mass of the bob, kg (for the tensions)
- `g`: number, ≥ 0.1: default 9.8
- `forces`: boolean: tension and weight arrows at A and C (default true)
- `hints`: boolean: false: no verdict, no slack point and a plain path (for questions: the figure must not show the answer)
- `values`: boolean: false: show symbols only (F, d, θ) instead of the given numbers
Example: `{"L":1,"v0":7,"m":0.5}`

### `spring_block` — Block on a spring fixed to a wall: displacement x and the spring force F_s = −kx
Use when: Hooke's law and the sign of the spring force (stretched, compressed, at equilibrium); spring potential energy ½kx²; a car hitting a spring with friction (Fig 5.9).
Parts (for light): wall, spring, block, equilibrium, displacement, spring-force, normal, weight, friction, velocity
Params:
- `x`: number, required: displacement from equilibrium, m (+ stretched, − compressed)
- `k`: number, required, ≥ 0: spring constant, N/m
- `x_max`: number, ≥ 0.01: largest |x| the drawing has room for (default 1.5 × |x|, at least 0.5 m)
- `body`: string, one of block|car: block (default) or car on wheels
- `forces`: array: forces to draw (default ["spring"])
- `moving`: string, one of left|right|none: direction of motion (velocity arrow; friction opposes it)
- `m`: number, ≥ 0: mass, kg (for weight and friction)
- `mu`: number, ≥ 0: coefficient of kinetic friction
- `signs`: boolean: write "x is positive, F_s is negative" (default true)
- `values`: boolean: false: show symbols only (F, d, θ) instead of the given numbers
Example: `{"x":0.3,"k":200}`

### `spring_work_graph` — Spring force against displacement: work done by the spring as a triangle area
Use when: F_s = −kx is a straight line through the origin; the work done by the spring from 0 to x_m is the triangle area −½kx_m²; the pulling force does +½kx_m².
Parts (for light): line, area, xm
Params:
- `k`: number, required, ≥ 0.01: N/m
- `xm`: number, required: final displacement x_m, m (negative for compression)
- `x_lim`: number, ≥ 0.01: half-width of the x axis (default 1.4 |x_m|)
- `values`: boolean: false: show symbols only (F, d, θ) instead of the given numbers
Example: `{"k":200,"xm":0.4}`

### `spring_energy` — Potential and kinetic energy of a block on a spring (parabolas), with E = K + V constant
Use when: Energy exchange in spring–mass oscillation: V = ½kx², K = ½k(x_m² − x²), E = ½kx_m²; speed is largest at x = 0; turning points at ±x_m.
Parts (for light): potential, kinetic, total, marker, turning
Params:
- `k`: number, required, ≥ 0.01
- `xm`: number, required, ≥ 0.001: amplitude x_m, m
- `x`: number: mark a position x (between −x_m and x_m)
- `m`: number, ≥ 0: mass, kg (for the speed)
- `values`: boolean: false: show symbols only (F, d, θ) instead of the given numbers
Example: `{"k":200,"xm":0.3,"x":0.15,"m":2}`

### `collision_2d` — Collision in two dimensions: m₁ strikes m₂ at rest and both fly off at angles
Use when: Oblique collisions: momentum conserved along x and y; elastic case (kinetic energy also conserved); equal masses fly off at 90° to each other.
Parts (for light): m1-before, m2-before, m1-after, m2-after, angle-1, angle-2
Params:
- `m1`: number, required, ≥ 0.01
- `m2`: number, required, ≥ 0.01
- `v1i`: number, required, ≥ 0: speed of m₁ before, m/s
- `theta1`: number, required, ≥ 0, ≤ 89: angle of m₁ after, degrees above x
- `mode`: string, one of elastic|given: elastic: v₁f, v₂f and θ₂ follow from the values; given: use v1f, v2f, theta2
- `v1f`: number, ≥ 0
- `v2f`: number, ≥ 0
- `theta2`: number, ≥ 0, ≤ 89
- `values`: boolean: false: show symbols only (F, d, θ) instead of the given numbers
Example: `{"m1":1,"m2":1,"v1i":4,"theta1":37}`

### `collision_1d` — Collision in one dimension: velocities before and after
Use when: Head-on collisions: momentum always conserved; elastic (kinetic energy also conserved, v₁ = (m₁ − m₂)u₁/(m₁ + m₂), v₂ = 2m₁u₁/(m₁ + m₂)) or perfectly inelastic (they stick, kinetic energy lost).
Parts (for light): before, after, m1, m2
Params:
- `m1`: number, required, ≥ 0.01
- `m2`: number, required, ≥ 0.01
- `u1`: number, required: velocity of m₁ before, m/s (+ to the right)
- `u2`: number: velocity of m₂ before (default 0)
- `type`: string, one of elastic|perfectly_inelastic: default elastic
- `values`: boolean: false: show symbols only (F, d, θ) instead of the given numbers
Example: `{"m1":2,"m2":1,"u1":3,"u2":0,"type":"elastic"}`

### `ball_rows` — Rows of balls with their speeds (before, and possible results after)
Use when: Multiple-choice collision pictures: a starting arrangement and several "after" rows, each ball numbered, groups touching, speeds written under them.
Parts (for light): before, row-1, row-2, …
Params:
- `before`: object, required: {groups: [{balls: [{label, color}], speed: "V", moving: true}]} drawn on the left
- `rows`: array, required: [{tag: "(i)", groups: [...]}] options drawn on the right, one per row
Example: `{"before":{"groups":[{"balls":[{"label":"1","color":"v"}],"speed":"V","moving":true},{"balls":[{"label":"2","color":"ink"},{"label":"3","color":"sky"}]}]},"rows":[{"tag":"(i)","groups":[{"balls":[{"label":"1","color":"v"}],"speed":"V = 0"},{"balls":[{"label":"2","color":"ink"},{"label":"3","color":"sky"}],"speed":"V/2","moving":true}]},{"tag":"(ii)","groups":[{"balls":[{"label":"1","color":"v"},{"label":"2","color":"ink"}],"speed":"V = 0"},{"balls":[{"label":"3","color":"sky"}],"speed":"V","moving":true}]},{"tag":"(iii)","groups":[{"balls":[{"label":"1","color":"v"},{"label":"2","color":"ink"},{"label":"3","color":"sky"}],"speed":"V/3","moving":true}]}]}`

### `potential_curve` — Potential energy curve V(x) with a total energy level E
Use when: Where a particle of total energy E can and cannot be (K = E − V ≥ 0), turning points, the least energy needed; step, well and parabolic (½kx²) potentials.
Parts (for light): curve, energy, forbidden, turning
Params:
- `fn`: string: V(x) as one formula (use pieces for steps)
- `pieces`: array: [{from, to, fn}] in order of x; fn may be a number for a flat step
- `x_min`: number, required
- `x_max`: number, required
- `y_min`: number, required
- `y_max`: number, required
- `E`: number, required: total energy
- `forbidden`: boolean: shade where V > E (default true)
- `x_ticks`: array: numbers or {at, label}
- `y_ticks`: array: numbers or {at, label}
- `x_label`: string
- `y_label`: string
- `unit`: string
Example: `{"fn":"0.25*x^2","x_min":-3,"x_max":3,"y_min":0,"y_max":2,"E":1,"x_ticks":[-2,2],"y_label":"V(x)","unit":"J"}`

### `carry_vs_pull` — Carrying a load horizontally vs pulling it up with a rope over a pulley
Use when: Work is zero when the force is perpendicular to the displacement (carrying a load across level ground); work = mgh when the load is raised.
Parts (for light): carry, carry-force, carry-displacement, pull, rope, pulley, load-rise
Params:
- `m`: number, required, ≥ 0: mass of the load, kg
- `d`: number, required, ≥ 0: distance walked, m
- `g`: number, ≥ 0.1
- `values`: boolean: false: show symbols only (F, d, θ) instead of the given numbers
Example: `{"m":15,"d":2}`

### `pendulum` — Pendulum bob released from an angle θ: height fallen h = L(1 − cos θ)
Use when: Speed at the lowest point √(2gL(1 − cos θ)); energy lost to air; a bob hitting an identical bob at rest (elastic: they exchange velocities).
Parts (for light): string, bob-a, bob-b, angle, height, path
Params:
- `L`: number, required, ≥ 0.05: m
- `theta`: number, required, ≥ 1, ≤ 90: release angle from the vertical, degrees
- `bob_b`: boolean: a second bob B at rest at the bottom, on a table
- `loss`: number, ≥ 0, ≤ 100: per cent of the energy lost on the way down
- `g`: number, ≥ 0.1
- `values`: boolean: false: show symbols only (F, d, θ) instead of the given numbers
Example: `{"L":1.5,"theta":30,"bob_b":true}`

### `energy_bars` — Energy bar chart: kinetic, potential and heat at several moments
Use when: Showing where the energy is at each stage of a motion (top, middle, bottom; before and after a collision); conservation and losses to friction.
Parts (for light): kinetic, potential, heat, state-1, state-2, …
Params:
- `states`: array, required: [{label, K, U, Q}] energies at each moment (Q = heat or work lost to friction)
- `unit`: string: default J
- `values`: boolean: false: show symbols only (F, d, θ) instead of the given numbers
Example: `{"states":[{"label":"top","K":0,"U":100},{"label":"halfway","K":45,"U":50,"Q":5},{"label":"bottom","K":90,"U":0,"Q":10}]}`

### `incline_energy` — Block sliding down an incline of height h: energy at the bottom
Use when: Work done by gravity depends only on the height (mgh), not on the slope or path (conservative force); with friction some energy is lost: W_f = −μmg cos θ · (h / sin θ).
Parts (for light): incline, block, height, slope, angle
Params:
- `h`: number, required, ≥ 0.01: height, m
- `theta`: number, required, ≥ 5, ≤ 85: slope angle, degrees
- `mu`: number, ≥ 0: coefficient of kinetic friction (default 0)
- `m`: number, ≥ 0
- `g`: number, ≥ 0.1
- `values`: boolean: false: show symbols only (F, d, θ) instead of the given numbers
Example: `{"h":5,"theta":30,"mu":0,"m":2}`

### `lift_power` — Lift moving up at constant speed: the motor's power P = F v
Use when: Power delivered by a force at constant velocity, P = F·v; the motor balances weight plus friction; watts and horsepower.
Parts (for light): motor, cable, cabin, weight, friction, velocity
Params:
- `m`: number, required, ≥ 0: lift + load, kg
- `v`: number, required, ≥ 0: speed, m/s
- `f`: number, ≥ 0: friction opposing the motion, N
- `g`: number, ≥ 0.1
- `values`: boolean: false: show symbols only (F, d, θ) instead of the given numbers
Example: `{"m":1800,"v":2,"f":4000,"g":10}`

### `vertical_throw` — Ball thrown vertically up (or down) from the top of a building (plays)
Use when: Motion under gravity along a vertical line: how high the ball rises, time to the top, time to reach the ground, speed at the ground; choosing the y-axis (origin at the ground, up positive, a = −g).
Parts (for light): building, height, point-a, point-b, point-c, path-up, path-down, rise, y-axis, accel, v0, ball, ghosts, velocity
Params:
- `h0`: number, required, ≥ 0: height of the launch point A above the ground, m (0 = thrown from the ground)
- `v0`: number, required: launch velocity, m/s (+ up, − thrown down, 0 dropped)
- `g`: number, ≥ 0.1: default 9.8 (the book uses 10 in Example 2.3)
- `show_v0`: boolean: draw the launch velocity arrow at A (default false: the textbook figure gives v₀ in the text)
- `hints`: boolean: false: the top point B is not drawn to scale, so the figure does not show how high the ball rises (for questions)
- `at`: number, ≥ 0: time since the throw, s: draws the ball at that instant (set by Play in the notes; leave out for the textbook figure)
- `values`: boolean: false: show symbols only (F, d, θ) instead of the given numbers
Example: `{"h0":25,"v0":20,"g":10}`

### `motion_plot` — Motion graph: x–t, v–t, a–t or speed–time, sketched or to scale (plays)
Use when: Any graph of motion along a line: position, velocity, speed or acceleration against time; slopes, areas under v–t, equal intervals to compare, graphs that cannot happen. Curves from a formula in t, through points (smoothed) or parametric.
Parts (for light): the id of each curve, area and point
Params:
- `x`: object, required: {label, min, max, ticks: [number | {at, label}]} (the time axis)
- `y`: object, required: {label, min, max, ticks}
- `curves`: array: {id, fn (formula in t) | points [[t, y], …] | xy [x(s), y(s)] (parametric, s from…to), from, to, smooth (default true), color (v|a|ink|amber|green), dashed, width, arrows [fractions of its length], label, label_at [t, y]}
- `areas`: array: shaded down to the time axis: {id, curve (an id) | fn, from, to, color (gray|v|a|amber|green), edges (dashed sides)}, or a polygon {id, poly [[t, y], …], color}
- `guides`: array: dashed lines {from [t, y], to [t, y]}
- `points`: array: {id, at [t, y], label, dot (default true), pos n|ne|e|se|s|sw|w|nw}
- `dims`: array: double-headed arrows {from [t, y], to [t, y], label}
- `texts`: array: {at [t, y], text, anchor, color}
- `origin`: string: label where the axes cross, e.g. "0" or "O"
- `title`: string: heading above the graph, e.g. "Positive a"
- `compact`: boolean: a smaller drawing (300 wide) so its labels stay readable side by side in panels
- `play_to`: number, ≥ 0: makes the graph playable: Play draws the curves in time up to this t (the x axis is time)
- `scene`: object: the situation behind the graph: {objects: [{kind car|ball|person, x (formula in t) | points [[t, x], …], label, color}], min, max (track range), marks [{at, label}], vertical (a column beside the y axis, using the graph’s scale — for y–t), step (ghost every step of t, default 1), from, to (times)}
- `hints`: boolean: false: leave the scene out (for questions — a moving car can give the answer away)
- `at`: number: time when played (set by Play): curves stop at t = at, with a dot and a time line
Example: `{"x":{"label":"t","min":0,"max":5,"ticks":[{"at":4,"label":"t"}]},"y":{"label":"v","min":0,"max":5,"ticks":[{"at":1.2,"label":"v_0"},{"at":4,"label":"v"}]},"curves":[{"id":"line","points":[[0,1.2],[4,4]],"smooth":false}],"guides":[{"from":[0,4],"to":[4,4]},{"from":[4,4],"to":[4,0]}],"origin":"0"}`

### `xt_tangent` — Instantaneous velocity: chords of an x–t curve shrinking to the tangent (plays)
Use when: Average velocity over Δt as the slope of a chord, instantaneous velocity as the slope of the tangent (Δt → 0), for x = k tⁿ (the book: x = 0.08 t³ at t = 4 s).
Parts (for light): curve, chord-1, chord-2, tangent, point-p
Params:
- `k`: number, required, ≥ 0: x = k tⁿ, m
- `n`: number, ≥ 1, ≤ 4: power (default 3)
- `t0`: number, required, ≥ 0: the instant P, s
- `dts`: array: chord widths Δt centred at t0, s (default [2, 1]); chords are labelled P₁P₂, Q₁Q₂
- `tangent`: boolean: draw the tangent T₁T₂ at P (default true)
- `at`: number, ≥ 0: time when played, s (set by Play): Q₁Q₂ shrinks from 2 s to 0.02 s over 5 s
- `t_min`: number: left end of the time axis (default t0 − 2)
- `t_max`: number: right end (default t0 + 2)
- `x_max`: number: top of the x axis (default from the curve)
Example: `{"k":0.08,"n":3,"t0":4,"dts":[2,1],"t_min":2,"t_max":6,"x_max":20}`

### `vt_area` — Area under a velocity–time graph equals the displacement (plays)
Use when: Displacement as the area under v–t: a rectangle uT for constant velocity (Fig 2.4); rectangle OACD + triangle ABC = v₀t + ½at² for constant acceleration (Fig 2.5).
Parts (for light): rectangle, triangle, line, rise, road
Params:
- `v0`: number, required, ≥ 0: velocity at t = 0, m/s
- `a`: number: acceleration, m/s² (default 0); v must stay ≥ 0 up to t
- `t`: number, required, ≥ 0.01: end of the interval, s
- `v_label`: string: symbol for v₀ on the axis (default "v_0"; the book uses "u" in Fig 2.4)
- `t_label`: string: symbol for the end time (default "t"; "T" in Fig 2.4)
- `letters`: boolean: corner letters O, A, B, C, D (default true when a ≠ 0)
- `values`: boolean: true: numbers on the axes instead of symbols
- `road`: boolean: a car on a road above the graph; Play drives it while the area under the line fills in (area = distance)
- `rotation`: boolean: rotation about a fixed axis: the same graph with ω for v and θ for x (area = angular displacement); with road, a wheel turns instead of a car (Example 6.11)
- `at`: number, ≥ 0: time when played (set by Play)
Example: `{"v0":2,"a":1.2,"t":4}`

### `ruler_drop` — Measuring reaction time: catching a dropped ruler (plays)
Use when: Reaction time from the distance a ruler falls before it is caught: d = ½ g t_r², t_r = √(2d/g).
Parts (for light): ruler, friends-hand, your-hand, fall
Params:
- `d`: number, required, ≥ 1, ≤ 40: distance the ruler falls before it is caught, cm
- `g`: number, ≥ 0.1: default 9.8
- `at`: number, ≥ 0: time when played, s of slow motion (10× slower; set by Play)
- `values`: boolean: false: show symbols only (F, d, θ) instead of the given numbers
Example: `{"d":21}`

### `kepler_orbit` — Planet on an elliptical orbit around the Sun (Kepler’s laws) (plays)
Use when: Kepler’s first law (Sun at a focus; perihelion P, aphelion A, semi-major axis a) and second law (equal areas in equal times; the planet is fastest at P and slowest at A).
Parts (for light): orbit, sun, planet, sector, sector-p, r, force, velocity, axes, foci, sweeps
Params:
- `e`: number, required, ≥ 0, ≤ 0.9: eccentricity of the orbit
- `mode`: string, one of axes|areas: axes: P, A, B, C, foci, 2a and 2b (Fig 7.1 a); areas: the area ΔA swept in Δt, r, F and v (Fig 7.2, default)
- `period`: number, ≥ 1: seconds one orbit takes when played (default 8)
- `at`: number, ≥ 0: time when played, s (set by Play; leave out for the still figure)
Example: `{"e":0.6,"mode":"areas"}`

### `ellipse_draw` — Drawing an ellipse with a string pinned at the two foci (plays)
Use when: What an ellipse is: for every point T on it, F₁T + TF₂ is the same (the length of the string, 2a); foci F₁, F₂, centre O, P and A.
Parts (for light): axes, ellipse, string, pencil, foci
Params:
- `e`: number, required, ≥ 0, ≤ 0.9: eccentricity
- `a`: number, ≥ 0.1: semi-major axis, cm (default 5; for the numbers)
- `phi`: number: where the pencil is, degrees round from A (default 70)
- `at`: number, ≥ 0: time when played, s (set by Play)
Example: `{"e":0.75}`

### `position_vectors_3d` — Two point masses: position vectors r₁, r₂ and r = r₂ − r₁
Use when: Vector form of Newton’s law of gravitation: r̂ points from m₁ to m₂, r = r₂ − r₁.
Parts (for light): axes, r1, r2, r, masses, F
Params:
- `p1`: array: [x, y, z] of m₁ (default [0.62, 0, 0.97])
- `p2`: array: [x, y, z] of m₂ (default [1.55, 0, 0.84])
- `force`: boolean: also draw the force F on m₂, towards m₁ (opposite to r; not in the book’s figure)
Example: `{}`

### `point_masses` — Point masses: gravitational forces on one of them, and their resultant
Use when: Superposition of gravitational forces: forces on a mass from several others, the resultant (zero at the centroid of equal masses), potential energy of a system of masses.
Parts (for light): masses, edges, arrows, resultant, axes
Params:
- `masses`: array, required: {id, at [x, y] (y up), label, m (number, in units of m; default 1), pos (label place n|ne|e|se|s|sw|w|nw), color}
- `edges`: array: solid sides [[id, id], …]
- `dotted`: array: dotted lines [[id, id], …]
- `arrows`: array: {from, to (an id or [x, y]), frac (0–1 of the way, default 1), label, label_frac, label_pos (n|ne|e|se|s|sw|w|nw), color, dashed}
- `axes`: object: {at (an id or [x, y]), len, x, y}: dashed axes
- `arcs`: array: {at, from, to (degrees, anticlockwise from +x), r, label}
- `resultant`: string: id of a mass: draw the net gravitational force on it (G = 1)
- `texts`: array: {at [x, y], text, anchor, color}
Example: `{"masses":[{"id":"A","at":[0,1],"label":"A"},{"id":"B","at":[-0.866,-0.5],"label":"B"},{"id":"C","at":[0.866,-0.5],"label":"C"},{"id":"G","at":[0,0],"label":"G","m":2}],"edges":[["A","B"],["B","C"],["C","A"]],"resultant":"G"}`

### `cavendish` — Cavendish’s experiment (schematic)
Use when: Measuring G: a light bar AB with small spheres hangs from a fine wire; large spheres S₁, S₂ beside them twist the wire; moved to S₁′, S₂′ the torque reverses.
Parts (for light): support, wire, bar, big-spheres, other-side, path
Params:
- `labels`: boolean: letters A, B, S₁, S₂, S₁′, S₂′ (default true)
Example: `{}`

### `earth_g` — Acceleration due to gravity above and below the Earth’s surface
Use when: g at a height h: g(h) = GM_E/(R_E + h)² ≈ g(1 − 2h/R_E); g at a depth d: only the sphere of radius R_E − d pulls, g(d) = g(1 − d/R_E); g is largest at the surface.
Parts (for light): earth, inner, point, radius, height, depth, surface
Params:
- `mode`: string, required, one of height|depth: a point above the surface or inside the Earth
- `h`: number, ≥ 0: height above the surface, km (mode height)
- `d`: number, ≥ 0: depth below the surface, km (mode depth)
- `style`: string, one of mine|shell: depth only — mine: mass m at P on the inner sphere, r and R_E (Fig 7.7); shell: d at the top, M_s and M_E (Fig 7.8 b)
- `R`: number, ≥ 1: radius of the Earth, km (default 6400)
- `g`: number, ≥ 0.1: g at the surface (default 9.8)
Example: `{"mode":"depth","d":1700,"style":"mine"}`

### `two_spheres` — Two fixed spheres, a projectile between them and the neutral point N
Use when: Neutral point where two gravitational pulls cancel; least speed to cross it (energy conservation), Example 7.4.
Parts (for light): sphere-1, sphere-2, projectile, neutral, dims
Params:
- `M2`: number, ≥ 0.1: mass of the second sphere in units of M (default 4)
- `sep`: number, ≥ 2.5: centre-to-centre distance in units of R (default 6)
Example: `{"M2":4,"sep":6}`

### `hemisphere_shell` — Hemispherical shell with direction arrows at the centre C and at a point P
Use when: Direction of the gravitational intensity of a hemispherical shell at its centre and on its flat face (Exercises 7.10, 7.11) — the figure only offers the choices.
Parts (for light): shell, rim, centre-arrows, point-arrows
Params:
- `point`: boolean: draw P and its arrows d, e, f, g (default true)
Example: `{}`

### `angle_measure` — Plane angle (radian) and solid angle (steradian)
Use when: Definitions of the radian, dθ = ds/r, and the steradian, dΩ = dA/r²; both dimensionless.
Parts (for light): radius, arc, angle, cone, patch
Params:
- `mode`: string, required, one of plane|solid: plane angle (Fig 1.1 a) or solid angle (Fig 1.1 b)
- `r`: number, ≥ 0.01: radius, m (with values: true)
- `s`: number, ≥ 0: arc length, m (plane)
- `A`: number, ≥ 0: area on the sphere, m² (solid)
- `values`: boolean: true: numbers instead of the symbols r, ds, dA
- `unit`: string: length unit of r and s written on the picture (default m), e.g. cm
Example: `{"mode":"plane"}`

### `vernier_caliper` — Vernier callipers: main scale, vernier scale, least count and zero error (plays)
Use when: Reading vernier callipers: least count = 1 MSD − 1 VSD; reading = MSR + VSC × LC; positive and negative zero error and the corrected reading.
Parts (for light): main-scale, vernier, fixed-jaw, moving-jaw, object, zoom, match
Params:
- `reading`: number, required, ≥ 0, ≤ 4: true length of the object, cm (0 with no object: jaws closed, to show the zero error)
- `n`: number, ≥ 5, ≤ 50: vernier divisions (n VSD = n − 1 MSD; default 10, so LC = 0.1 mm)
- `zero_error`: number: zero error in vernier divisions: + when the vernier 0 is right of the main 0 with the jaws closed
- `object`: boolean: draw the cylinder between the jaws (default: when reading > 0)
- `hints`: boolean: false: no highlighted division, no part names (for questions: the student reads the scale)
- `at`: number, ≥ 0: time when played (set by Play): the jaw slides open over 3 s
Example: `{"reading":2.34,"n":10}`

### `screw_gauge` — Screw gauge: pitch, circular scale, least count and zero error (plays)
Use when: Reading a screw gauge: least count = pitch / number of circular divisions; reading = linear scale + CSR × LC; zero error and backlash.
Parts (for light): frame, anvil, spindle, sleeve, thimble, ratchet, object, line, zoom
Params:
- `reading`: number, required, ≥ 0, ≤ 6: true diameter of the wire, mm (0 with no wire: anvil and spindle touching, to show the zero error)
- `pitch`: number, ≥ 0.1: pitch, mm (default 1)
- `n`: number, ≥ 10: divisions on the circular scale (default 100)
- `zero_error`: number: zero error in circular divisions: + when the circular 0 is past the reference line with the faces touching
- `object`: boolean: draw the wire between anvil and spindle (default: when reading > 0)
- `hints`: boolean: false: no highlighted division, no part names (for questions: the student reads the scale)
- `at`: number, ≥ 0: time when played (set by Play): the thimble turns from closed to the reading
Example: `{"reading":2.37,"pitch":1,"n":100}`

### `parallax_reading` — Parallax error: reading a scale with the eye not straight above the mark (plays)
Use when: Personal error from parallax: the eye must be directly in line with the mark; looking from the side gives a reading too large or too small.
Parts (for light): scale, object, eyes, sight
Params:
- `value`: number, required, ≥ 1: true position of the edge, cm
- `gap`: number, ≥ 0.5: height of the edge above the scale marks, mm (default 2)
- `eye`: number: one eye, shifted this many cm sideways (leave out for three eyes A, B, C)
- `hints`: boolean: false: no highlighted division, no part names (for questions: the student reads the scale)
- `at`: number, ≥ 0: time when played (set by Play): the eye moves from left to right
Example: `{"value":4.3}`

### `wound_thread` — Measuring the diameter of a thin thread by winding it on a rod
Use when: Measuring something smaller than the least count of a metre scale: wind n close turns, measure their length L, diameter = L/n.
Parts (for light): rod, thread, scale, length
Params:
- `n`: number, required, ≥ 2, ≤ 60: number of close turns
- `L`: number, required, ≥ 0.2: length of the windings along the rod, cm
- `hints`: boolean: false: no highlighted division, no part names (for questions: the student reads the scale)
Example: `{"n":20,"L":2.4}`

### `target_shots` — Accuracy and precision shown as shots on a target
Use when: Accuracy (close to the true value) versus precision (close to each other, small random error); systematic error shifts every reading the same way.
Parts (for light): target, shots
Params:
- `kind`: string, required, one of accurate_precise|precise|accurate|neither: precise only: tight but off-centre (systematic error); accurate only: spread around the centre
- `shots`: number, ≥ 3, ≤ 20: number of shots (default 8)
- `seed`: number: changes the pattern
- `name`: boolean: write the kind under the target (default true; off inside captioned panels)
Example: `{"kind":"precise"}`

### `vector_diagram` — Vector diagram: arrows, points, paths, angles and axes (plays)
Use when: Any drawing of vectors in a plane: equal vectors, multiplying by a number, triangle and parallelogram laws, subtraction, resolution into components, position and displacement vectors, paths.
Parts (for light): vector-<n>, points, curves, axes
Params:
- `points`: array: {id, at [x, y] (y up), label, pos (n|ne|e|se|s|sw|w|nw), dot}
- `vectors`: array: each {label, name (to refer to it; default the label), and ONE of: mag + angle (size, and degrees anticlockwise from +x) with from (default [0, 0]); sum ["A", "B"] or ["A", "-B"] (the tool adds earlier vectors itself, drawn from the tail of the first or from `from`; construct: "parallelogram" draws the dashed sides); or to (a point id or [x, y]). from/to may be [x, y], a point id, "head:A" or "tail:A". Also: value (write "= size" on the label), unit, components (draw its x and y parts), slide (with build and from "head:X": slides there from the tail of X), side (l|r of the arrow), at (0–1 along it), color (ink|v|a|amber|green), dashed, width; when played: step, start {from, to} (the pose it appears in, then moves from), turn (tail|mid: turn round instead of sliding), ghost (dashed copy where it started)}
- `lines`: array: {from, to, dashed (default true), color, step}
- `curves`: array: {points [[x, y], …], smooth (default true), color (default v), arrows [fractions], label, label_at [x, y], step (drawn along with a moving dot)}
- `arcs`: array: angle marks: {between: ["A", "B"]} at their common tail, {of: "A"} from +x, or {at, from, to (degrees anticlockwise from +x)}; r (px), label ("auto" writes the degrees), step
- `right`: array: right-angle marks {at, a, b (two directions in degrees), step}
- `circles`: array: {at, r (data units), dashed, step}
- `axes`: object: {at [x, y], x, y (lengths), xl, yl (names, default x, y), z (an oblique axis length), zl, origin (label), step}
- `compass`: object: {at [x, y], len, step}: N, S, E, W arrows
- `texts`: array: {at [x, y], text, anchor, color, size, step}
- `compact`: boolean: a smaller drawing (380 wide) so labels stay readable side by side in panels
- `steps`: array: what each step does, shown under the drawing while it plays ("Put the tail of B on the head of A")
- `build`: boolean: Play draws the vectors one at a time in the order listed (steps and captions made automatically)
- `values`: boolean: write the size of each vector on its label ("R = 6.08 N")
- `unit`: string: unit for the sizes, e.g. "N", "m/s"
- `hints`: boolean: false: leave out every sum vector (the answer), for questions
- `at`: number, ≥ 0: time when played (set by Play): the parts with a step are drawn in order
Example: `{"vectors":[{"label":"A","mag":4,"angle":0,"side":"r"},{"label":"B","mag":3,"angle":60,"from":"head:A","slide":true},{"label":"R","sum":["A","B"],"color":"v","value":true}],"arcs":[{"between":["A","R"],"label":"auto"}],"build":true,"unit":"N"}`

### `vector_add` — Adding, subtracting and resolving vectors (live) (plays)
Use when: Triangle and parallelogram laws, R = √(A² + B² + 2AB cos θ), subtraction A − B = A + (−B), components A cos θ and A sin θ.
Parts (for light): A, B, R, construction, components
Params:
- `A`: number, required, ≥ 0: magnitude of A
- `alpha`: number: direction of A, degrees from +x (default 0)
- `B`: number, ≥ 0: magnitude of B
- `beta`: number: direction of B, degrees from +x
- `mode`: string, one of triangle|parallelogram|subtract|resolve: default triangle
- `hints`: boolean: false: no resultant drawn (for questions)
- `at`: number, ≥ 0: time when played (set by Play): the sum is built step by step (B appears, turns round for −B, slides to the head of A, then R)
Example: `{"A":4,"alpha":0,"B":3,"beta":60,"mode":"triangle"}`

### `path_limit` — Average velocity and acceleration over Δt, and the limit Δt → 0, on a curved path (plays)
Use when: Position and displacement vectors in a plane; average velocity along Δr; instantaneous velocity along the tangent; average acceleration along Δv; components v_x = v cos θ, v_y = v sin θ.
Parts (for light): path, r, r2, dr, direction, v, v2, triangle, components
Params:
- `mode`: string, required, one of velocity|acceleration|displacement|components: velocity: r, r′, Δr (Fig 3.13); acceleration: v, v′, Δv (Fig 3.15); displacement: Δr with Δx, Δy (Fig 3.12 b); components: v_x, v_y, θ (Fig 3.14)
- `dt`: number, ≥ 0, ≤ 0.8: how far along the path P′ is after P (fraction of the path); 0 = the limit
- `point`: number, ≥ 0, ≤ 1: where P is on the path (fraction)
- `index`: number: subscript for P′, r′, Δr (1, 2, 3 as in the book; default ′)
- `path`: array: points [[x, y], …] in 0–1 the path passes through (smoothed)
- `at`: number, ≥ 0: time when played (set by Play): Δt shrinks to 0 (velocity, acceleration); P′ moves away from P (displacement); v, then its components (components)
Example: `{"mode":"velocity","dt":0.4}`

### `projectile` — Projectile: launch velocity components, the parabolic path, velocity along the way (plays)
Use when: Projectile motion: v₀ cos θ₀ and v₀ sin θ₀; v_x constant, v_y = v₀ sin θ₀ − gt; time of flight, maximum height, range; equal ranges for θ and 90° − θ; thrown horizontally from a height.
Parts (for light): path, launch, components, velocities, ball, others
Params:
- `v0`: number, required, ≥ 0.1: launch speed, m/s
- `theta`: number, required, ≥ -89, ≤ 90: launch angle above the horizontal, degrees
- `h0`: number, ≥ 0: launch height above the ground, m (default 0)
- `g`: number, ≥ 0.1: default 9.8
- `mode`: string, one of launch|path|plain: launch: v₀ and its components (Fig 3.16); path: velocity components at several points (Fig 3.17); plain: just the path
- `compare`: array: other launch angles to draw with the same speed, e.g. [30, 60]
- `explode`: object: {at (fraction of the flight time, default 0.55), pieces [{m (share of the mass), dv [vx, vy] (m/s, kick relative to the shell)}]}: it bursts in mid-air (Fig 6.12). Internal forces only: the kicks are made to carry no net momentum, so the CM of the fragments keeps to the parabola
- `values`: boolean: true: numbers (range, height) on the figure
- `hints`: boolean: false: no highlighted division, no part names (for questions: the student reads the scale)
- `at`: number, ≥ 0: time when played, s (set by Play)
Example: `{"v0":20,"theta":50,"mode":"path"}`

### `circular_motion` — Uniform circular motion: velocity, change of velocity and centripetal acceleration (plays)
Use when: Uniform circular motion: v tangent, Δv points to the centre, a_c = v²/R towards the centre; similar triangles |Δv|/v = |Δr|/R.
Parts (for light): circle, r, v, dr, triangle, a
Params:
- `dtheta`: number, ≥ 0, ≤ 150: angle Δθ between P and P′, degrees (0 = the limit: a at P, Fig 3.18 c)
- `triangle`: boolean: draw the triangle v, v′, Δv beside the circle (default true when Δθ > 0)
- `R`: number, ≥ 0.01: radius, m (for the numbers)
- `v`: number, ≥ 0: speed, m/s (for the numbers)
- `full`: boolean: draw the whole circle (default: the arc the book shows)
- `string`: boolean: with full: a stone whirled on a string — the force towards the centre is the tension T = mv²/R (needs m for the number)
- `m`: number, ≥ 0: mass, kg (with string)
- `at`: number, ≥ 0: time when played (set by Play): with full, the object goes round (one turn takes 4 s); otherwise v and v′ are drawn, carried to G and Δv joins their heads
Example: `{"dtheta":90}`

### `free_body` — Free-body diagram: a body with the forces on it, the net force and the motion it causes (plays)
Use when: Any free-body diagram: forces on a block, ball, car or point (weight, normal reaction, friction, tension, applied, spring, buoyancy), on level ground, on an incline or hanging; components along and across a slope; equilibrium (net force zero); F = ma. The tool adds the forces itself; Play can draw them one by one and move the body under the net force.
Parts (for light): body, surface, force-<name>, components, net, acceleration
Params:
- `forces`: array, required: each {label (e.g. "mg", "N", "T_1"), name (to refer to it), mag (size; arrows are drawn to scale), angle (degrees anticlockwise from +x) OR dir (right|left|up|down|up_slope|down_slope|normal|into), value (write "= size unit" on the label), unknown (true: never write its size), color (ink|v|a|amber|green), dashed, note (caption for its step when played), angle_mark (optional text, e.g. "θ = 37°": draws the angle between the force and the surface, or the floor line, with this label)}
- `body`: string, one of box|dot|ball|car|block_cylinder|trolley: what the forces act on (default box; dot for a particle or a point of a rope)
- `body_label`: string: written on the body, e.g. "m", "20 kg", "W"
- `surface`: object: {angle (degrees; > 0 rises to the right), label (angle name, default θ), kind (ground default | none)} — the body rests on it and slope words follow it
- `components`: array: resolve a force along and across the surface (or an axis): {of (force name), axis ("surface" or degrees), labels [along, across] e.g. ["mg sin θ", "mg cos θ"], chain ("along" | "across": drawn head to tail ending at the force tip, that part first, instead of both from the body)}
- `net`: boolean: draw the net force (the tool adds the forces); "net force = 0" is written when they cancel
- `acceleration`: object: an acceleration arrow beside the body: {label (default a), angle or dir, value text e.g. "0.1 m s⁻²"}
- `mass`: number, ≥ 0: kg: compute() gives a = F_net / m, and Play moves the body
- `move`: boolean: Play moves the body along the surface (or along x) under the net force, a = F_net / m (needs mass)
- `v0`: number: speed along the surface at the start, m/s (+ = up the slope / to the right), when it moves
- `values`: boolean: write every known size on its label
- `unit`: string: force unit (default N)
- `build`: boolean: Play draws the forces one at a time in the order listed (then components, then the net force), before any motion
- `hints`: boolean: false: no net force, no sizes of unknown forces (for questions)
- `avoid_arrows`: boolean: true: names and values are placed clear of the arrows as well as of each other (default false: beside the arrow heads as usual)
- `at`: number, ≥ 0: time when played (set by Play)
Example: `{"body":"box","body_label":"m","surface":{"angle":15},"mass":4,"values":true,"forces":[{"label":"mg","mag":39.2,"dir":"down"},{"label":"N","mag":37.86,"dir":"normal"},{"label":"f_s","mag":10.15,"dir":"up_slope"}],"components":[{"of":"mg","axis":"surface","labels":["mg sin θ","mg cos θ"]}],"net":true,"build":true}`

### `galileo_planes` — Galileo’s inclined planes: a ball rolling down, up, along the level, and on a double incline (plays)
Use when: The law of inertia (first law): down a slope a ball speeds up, up a slope it slows down, on a level frictionless plane its speed stays the same; on a double incline it rises to the same height, and travels for ever if the second plane is level.
Parts (for light): plane, ball, path, same-height
Params:
- `mode`: string, one of single|double: single: one plane (kind); double: down one plane and up another (Fig 4.1 b)
- `kind`: string, one of down|up|level: single: which way the ball moves
- `angle1`: number, ≥ 5, ≤ 70: slope of the first plane, degrees (default 30)
- `angle2`: number, ≥ 0, ≤ 70: double: slope of the second plane, degrees; 0 = level (default 30)
- `h`: number, ≥ 0.1: starting height, m (default 1)
- `g`: number, ≥ 0.1
- `at`: number, ≥ 0: time when played (set by Play), slowed down so the run takes about 4 s
Example: `{"mode":"double","angle1":30,"angle2":15}`

### `impulse_catch` — Catching a ball: hands held still versus drawn back (impulse = F Δt) (plays)
Use when: Force depends on how fast momentum changes: a fielder draws the hands back to stop the ball over a longer time, so the force is smaller; impulse F Δt = Δp = mu is the same; F–t areas equal.
Parts (for light): still, drawn-back, graph
Params:
- `m`: number, required, ≥ 0.001: mass of the ball, kg
- `u`: number, required, ≥ 0.1: speed of the ball, m/s
- `t1`: number, required, ≥ 0.001: stopping time with the hands held still, s
- `t2`: number, required, ≥ 0.001: stopping time with the hands drawn back, s
- `hints`: boolean: false: no forces written (for questions)
- `at`: number, ≥ 0: time when played: the ball comes in, then each catch in slow motion
Example: `{"m":0.15,"u":20,"t1":0.01,"t2":0.1}`

### `train_drop` — A stone dropped from an accelerating train: no horizontal force once it is let go (plays)
Use when: The second law is local in time: acceleration depends on the force now, not on the motion before. Once released, the stone has only g (no horizontal acceleration); seen from the train it falls back behind the window.
Parts (for light): train, stone, path
Params:
- `a`: number, ≥ 0: acceleration of the train, m/s² (default 2)
- `v0`: number, ≥ 0: speed of the train at release, m/s (default 10)
- `h`: number, ≥ 0.2: height of release above the ground, m (default 2.5)
- `g`: number, ≥ 0.1
- `frame`: string, one of train|ground|both: the path as seen from the train (the book’s figure, default), from the ground, or both one above the other on one clock (how the book’s path comes about)
- `at`: number, ≥ 0: time when played (slowed down: the fall takes 3 s)
Example: `{"a":2,"v0":10,"h":2.5}`

### `wall_bounce` — A ball rebounding from a rigid wall at the same speed: the impulse (and force) is normal to the wall (plays)
Use when: Impulse = change of momentum; a ball striking a wall head-on or obliquely at the same speed; the y-component of momentum is unchanged, the x-component reverses: impulse 2mu cos θ along the normal.
Parts (for light): wall, in, out, normal, impulse, axes
Params:
- `angle`: number, required, ≥ 0, ≤ 80: angle with the normal to the wall, degrees (0 = head-on)
- `u`: number, ≥ 0: speed before and after, m/s (for the numbers)
- `m`: number, ≥ 0: mass, kg (for the numbers)
- `impulse`: boolean: draw the impulse on the ball (normal to the wall, away from it)
- `at`: number, ≥ 0: time when played: the ball comes in and goes out
Example: `{"angle":30,"u":5,"m":0.2}`

### `rope_pull` — A weight hung by a rope, pulled sideways at a point P: equilibrium of three forces
Use when: Equilibrium of concurrent forces: tensions T₁ (upper rope), T₂ (lower rope, = W) and a horizontal pull F at P; T₁ cos θ = W, T₁ sin θ = F, tan θ = F/W.
Parts (for light): ceiling, rope, pull, weight, angle
Params:
- `W`: number, ≥ 0: weight hung, N (or give m and g)
- `m`: number, ≥ 0: mass hung, kg
- `g`: number, ≥ 0.1: default 10
- `F`: number, required, ≥ 0: horizontal pull at P, N
- `L1`: number, ≥ 0: rope above P, m (label only, default 1)
- `L2`: number, ≥ 0: rope below P, m (label only, default 1)
- `values`: boolean: false: show symbols only (F, d, θ) instead of the given numbers
- `hints`: boolean: false: θ is not worked out on the figure (it is drawn to scale but named θ)
Example: `{"m":6,"g":10,"F":50}`

### `contact_forces` — Examples of contact forces: tension in a crane rope, a spring force, viscous drag, buoyancy
Use when: Contact forces in mechanics: tension T in a rope, spring force kx, viscous drag in a liquid, upthrust (buoyant force) on a body in a fluid — each with the weight mg.
Parts (for light): object, force
Params:
- `kind`: string, required, one of crane|spring|stir|immersed: which example
Example: `{"kind":"spring"}`

### `pulley_blocks` — Blocks joined by a string over a pulley: a trolley on a table pulled by a hanging block (or two hanging blocks) (plays)
Use when: Connected bodies and tension: m₂g − T = m₂a, T − μ_k m₁g = m₁a; the Atwood machine a = (m₂ − m₁)g/(m₁ + m₂). Play moves them.
Parts (for light): table, trolley, string, pulley, hanging, forces
Params:
- `m1`: number, required, ≥ 0.01: kg: the body on the table (Atwood: the left block)
- `m2`: number, required, ≥ 0.01: kg: the hanging block (Atwood: the right block)
- `mu_k`: number, ≥ 0: coefficient of kinetic friction on the table (default 0)
- `g`: number, ≥ 0.1
- `mode`: string, one of table|atwood: default table
- `values`: boolean: false: show symbols only (F, d, θ) instead of the given numbers
- `hints`: boolean: false: no tension or acceleration worked out (for questions)
- `at`: number, ≥ 0: time when played: the blocks move
Example: `{"m1":20,"m2":3,"mu_k":0.04,"g":10}`

### `friction_reducers` — Reducing friction: ball bearings between moving parts, a cushion of air (plays)
Use when: Rolling friction is much smaller than sliding friction (ball bearings); a thin cushion of air between surfaces (air-cushion puck, hovercraft) reduces friction further.
Parts (for light): outer, balls, shaft, balloon, disc, air
Params:
- `kind`: string, required, one of bearings|air_cushion
- `at`: number, ≥ 0: time when played: the shaft turns and the balls roll; air flows out
Example: `{"kind":"bearings"}`

### `banked_road` — Car turning on a level road (friction provides the centripetal force) and on a banked road (N sin θ + f cos θ)
Use when: Circular motion of a car: on a level road f = mv²/R ≤ μ_s mg so v_max = √(μ_s R g); on a banked road N cos θ = mg + f sin θ, N sin θ + f cos θ = mv²/R, v_max = √(Rg(μ_s + tan θ)/(1 − μ_s tan θ)), no friction needed at v_o = √(Rg tan θ).
Parts (for light): road, car, forces, components
Params:
- `mode`: string, required, one of level|banked
- `theta`: number, ≥ 0, ≤ 60: banking angle, degrees (banked)
- `mu_s`: number, ≥ 0: coefficient of static friction
- `R`: number, ≥ 0.1: radius of the turn, m (for the numbers)
- `g`: number, ≥ 0.1
- `hints`: boolean: false: no speeds worked out (for questions)
Example: `{"mode":"banked","theta":15,"mu_s":0.2,"R":300}`

### `friction_ramp` — Static and kinetic friction as the applied force grows (friction against applied force) (plays)
Use when: Static friction is self-adjusting: it equals the applied force up to (f_s)max = μ_s N; once the block slides, kinetic friction μ_k N (smaller) acts and the block accelerates.
Parts (for light): block, graph
Params:
- `m`: number, required, ≥ 0.01: mass of the block, kg
- `mu_s`: number, required, ≥ 0: coefficient of static friction
- `mu_k`: number, required, ≥ 0: coefficient of kinetic friction (≤ μ_s)
- `g`: number, ≥ 0.1
- `F`: number, ≥ 0: applied force shown on the still figure, N (default 0.7 of the limit)
- `at`: number, ≥ 0: time when played: the push grows steadily to 1.5 × the limit over 5 s
Example: `{"m":2,"mu_s":0.5,"mu_k":0.3}`

### `incline_tilt` — Tilting a plane until the block just slips: tan θ_max = μ_s (plays)
Use when: Angle of repose: on an incline mg sin θ is balanced by static friction up to μ_s mg cos θ, so the block slips when tan θ > μ_s, whatever its mass.
Parts (for light): body, surface, components
Params:
- `mu_s`: number, required, ≥ 0.01, ≤ 1.5: coefficient of static friction
- `m`: number, ≥ 0.01: mass, kg (default 4)
- `g`: number, ≥ 0.1
- `theta`: number, ≥ 0, ≤ 80: angle shown on the still figure, degrees (default just below the limit)
- `hints`: boolean: false: θ_max not written (for questions)
- `at`: number, ≥ 0: time when played: the plane tilts slowly from 0
Example: `{"mu_s":0.27,"m":4}`

### `lift_scale` — A person on a weighing scale in a lift: apparent weight N = m(g + a) (plays)
Use when: Apparent weight in a lift: the scale reads the normal force N = m(g + a) (a up positive): more when accelerating up, less when accelerating down, the true weight at rest or uniform speed, zero in free fall.
Parts (for light): lift, person, scale, forces
Params:
- `m`: number, required, ≥ 1: mass of the person, kg
- `a`: number, required: acceleration of the lift, m/s² (+ up, − down; −g = free fall)
- `v`: number: velocity of the lift, m/s (+ up), for Play (default 0)
- `g`: number, ≥ 0.1: default 10
- `hints`: boolean: false: no reading on the scale (for questions)
- `at`: number, ≥ 0: time when played: the lift moves
Example: `{"m":70,"a":5,"g":10}`

### `recoil` — Recoil of a gun: equal and opposite momenta, total momentum zero (plays)
Use when: Conservation of momentum: before firing the total momentum is zero, after it the bullet and gun have equal and opposite momenta, so the recoil speed V = m v / M.
Parts (for light): gun, bullet, momenta
Params:
- `M`: number, required, ≥ 0.01: mass of the gun, kg
- `m`: number, required, ≥ 0.0001: mass of the bullet, kg
- `v`: number, required, ≥ 0: speed of the bullet, m/s
- `hints`: boolean: false: recoil speed not written
- `at`: number, ≥ 0: time when played: fired at 0.5 s
Example: `{"M":4,"m":0.05,"v":300}`

### `rigid_motion` — Pure translation and translation with rotation: a block sliding, a cylinder rolling, a body along a path (plays)
Use when: Kinds of motion of a rigid body: in pure translation every particle has the same velocity at any instant (block sliding down an incline, Fig 6.1; a body carried along a path without turning, Fig 6.6 a); rolling is translation plus rotation, so the particles of a rolling cylinder have different velocities and the point of contact is at rest (Fig 6.2; Fig 6.6 b).
Parts (for light): incline, body, points, velocities, path
Params:
- `mode`: string, required, one of slide|roll|path: slide: block down an incline (Fig 6.1); roll: cylinder rolling down it (Fig 6.2); path: a body at three instants along a curved path (Fig 6.6)
- `theta`: number, ≥ 10, ≤ 45: slope of the incline, degrees (default 28)
- `rotate`: boolean: path: the body also turns as it moves (Fig 6.6 b); default false: pure translation (Fig 6.6 a)
- `decompose`: boolean: roll: draw each velocity as v_cm plus the turning part ω × r, head to tail
- `hints`: boolean: false: leave out what a question asks for (no worked-out numbers, no answer drawn)
- `at`: number, ≥ 0: time when played: the body moves
Example: `{"mode":"roll"}`

### `rotating_objects` — Rotation about an axis: ceiling fan, potter’s wheel, spinning top, oscillating table fan, a disc with its angular velocity (plays)
Use when: Rotation about a fixed axis (ceiling fan, potter’s wheel, Fig 6.3); rotation about a fixed point with a moving axis (spinning top precessing, oscillating table fan, Fig 6.5); the direction of angular velocity by the right-hand screw rule (Fig 6.17 a). Play turns the body.
Parts (for light): body, axis, omega
Params:
- `kind`: string, required, one of ceiling_fan|potter_wheel|top|table_fan|disc: which body
- `sense`: string, one of acw|cw: disc: anticlockwise or clockwise as you look at its face (default acw); ω points towards you or away
- `labels`: boolean: names of the axes and points (default true)
- `at`: number, ≥ 0: time when played: the body turns
Example: `{"kind":"table_fan"}`

### `axis_rotation` — Rotation about a fixed axis: circles of the particles, angular displacement, v = ω × r (plays)
Use when: Rotation of a rigid body about a fixed (z) axis: each particle moves in a circle in a plane perpendicular to the axis with its centre on the axis, particles on the axis stay at rest (Fig 6.4); angular displacement Δθ and angular velocity ω = dθ/dt (Fig 6.16); ω along the axis and v = ω × r = ω r⊥ (Fig 6.17 b); angular position θ from a fixed direction x′ (Fig 6.29).
Parts (for light): body, axes, circles, points, radius, velocity, omega, angles
Params:
- `mode`: string, required, one of circles|particle|omega|angle: circles: P₁, P₂ on circles, P₃ on the axis (Fig 6.4); particle: P, P′ and Δθ (Fig 6.16); omega: ω, r, r⊥ and v (Fig 6.17 b); angle: θ₀ and θ from x′ (Fig 6.29)
- `omega0`: number, ≥ 0: angle mode: angular velocity at t = 0, rad/s (default 0.6)
- `alpha`: number: angle mode: angular acceleration, rad/s² (default 0): θ = θ₀ + ω₀t + ½αt²
- `hints`: boolean: false: leave out what a question asks for (no worked-out numbers, no answer drawn)
- `at`: number, ≥ 0: time when played: the body turns
Example: `{"mode":"circles"}`

### `centre_of_mass` — Centre of mass of particles and of uniform bodies (rod, triangle, L-shape) (plays)
Use when: Centre of mass X = Σ m x / M (two particles on a line, Fig 6.7; three particles at the corners of a triangle, Fig 6.9); by symmetry for a uniform rod (Fig 6.8); of a triangular lamina where the medians meet (Fig 6.10); of an L-shaped lamina from the CMs of its squares (Fig 6.11). Play builds it up step by step.
Parts (for light): axes, masses, cm, dims, strips, medians, squares
Params:
- `mode`: string, one of points|rod|triangle|lamina: points (default): point masses; rod: thin rod, elements dm at ±x; triangle: strips and medians; lamina: squares of side 1
- `masses`: array: points: {at (x, or [x, y]), m, label (e.g. "m_1", "100 g"), name (a point letter, e.g. "A"), coord (text written beside it, e.g. "(0.5, 0)")}
- `edges`: array: points: sides joining masses by index, e.g. [[0, 1], [1, 2], [2, 0]]
- `line`: boolean: points: masses on the x-axis with x₁, x₂ and X marked as distances from O (Fig 6.7)
- `squares`: array: lamina: lower-left corners of unit squares (default [[0,0],[1,0],[0,1]], the L of Fig 6.11)
- `square_masses`: array: lamina: mass of each square (default 1 each)
- `letters`: array: lamina: corner names {at [x, y], name, coord}
- `cm_label`: string: name of the centre of mass (default C)
- `cm_coord`: string: text beside it, e.g. "(5/18, 1/(3√3))"
- `balance`: boolean: points on a line: a light rod through them balanced on a support under the CM
- `build`: boolean: Play adds the masses (or squares, strips, medians) one at a time; the CM moves to the new weighted average
- `hints`: boolean: false: leave out what a question asks for (no worked-out numbers, no answer drawn)
- `at`: number, ≥ 0: time when played
Example: `{"masses":[{"at":2,"m":2,"label":"m_1"},{"at":5,"m":3,"label":"m_2"}],"line":true}`

### `split_cm` — A nucleus splits in two: the centre of mass keeps moving as before (plays)
Use when: Conservation of momentum for a system of particles: a radium nucleus (moving, or at rest) decays into radon and an alpha particle; with no external force the CM moves on unchanged (Fig 6.13 a), and in the CM frame the products fly back to back (Fig 6.13 b).
Parts (for light): parent, products, cm
Params:
- `frame`: string, one of lab|cm|both: lab: the nucleus was moving (Fig 6.13 a); cm: seen from the CM, at rest (Fig 6.13 b); both, one above the other
- `m1`: number, ≥ 0.1: mass of the heavier product (Rn), default 4 (not to scale: radon is 222/4 times the alpha)
- `m2`: number, ≥ 0.1: mass of the lighter product (He), default 1
- `V`: number, ≥ 0: lab frame: speed of the nucleus before (and of the CM after), default 1
- `angle`: number: direction the alpha particle flies off, seen from the CM, degrees from +x (default 140)
- `u`: number, ≥ 0.1: speed of the alpha particle seen from the CM (default 1.6)
- `names`: object: {parent, a, b}: default Ra, Rn, He
- `at`: number, ≥ 0: time when played: the nucleus moves, splits at 1.4 s
Example: `{"frame":"lab"}`

### `binary_stars` — Binary stars: the CM moves like a free particle; about it the two stars go round in circles (plays)
Use when: Separating the motion of a system into the motion of its CM and motion about the CM: two stars bound by gravity; with no external force the CM moves uniformly (Fig 6.14 a), seen from the CM the stars move in circles, always opposite each other (Fig 6.14 b).
Parts (for light): paths, stars, cm
Params:
- `frame`: string, one of lab|cm|both: lab: CM moving (Fig 6.14 a); cm: CM at rest (Fig 6.14 b); both, side by side
- `m1`: number, ≥ 0.1: mass of S₁ (default 1)
- `m2`: number, ≥ 0.1: mass of S₂ (default 1)
- `V`: number, ≥ 0: lab: speed of the CM compared with the stars’ speed round it (default 0.5)
- `at`: number, ≥ 0: time when played
Example: `{"frame":"both"}`

### `cross_product` — Vector product c = a × b (right-handed screw, right hand), and torque τ = r × F (plays)
Use when: Vector (cross) product: |a × b| = ab sin θ, perpendicular to the plane of a and b, direction by the right-handed screw or right-hand rule (Fig 6.15); a × b = −b × a; the moment of a force about a point, τ = r × F, τ = rF sin θ = r⊥F, perpendicular to the plane of r and F (Fig 6.18). Play turns the screw or curls the fingers from a to b.
Parts (for light): axes, a, b, angle, c, screw, hand, perpendicular
Params:
- `mode`: string, one of screw|hand|plain|torque: screw (Fig 6.15 a), hand (Fig 6.15 b), plain: just the three vectors, torque: τ = r × F with r⊥ = r sin θ (Fig 6.18)
- `a`: number, ≥ 0.1: magnitude of a (or r), default 1
- `b`: number, ≥ 0.1: magnitude of b (or F), default 0.85
- `theta`: number, ≥ 0, ≤ 180: angle between them, degrees (default 50)
- `reverse`: boolean: draw b × a instead: it points the other way
- `names`: object: {a, b, c}: default a, b, c = a × b; torque mode r, F, τ
- `values`: boolean: false: show symbols only (F, d, θ) instead of the given numbers
- `at`: number, ≥ 0: time when played
Example: `{"mode":"screw"}`

### `line_angular_momentum` — Angular momentum of a particle moving in a straight line: l = m v r sin θ is constant (plays)
Use when: Angular momentum l = r × p of a particle about a point O: as it moves uniformly along a line, r and θ change but r sin θ (= OM, the perpendicular distance of the line) does not, so l stays the same (Example 6.5, Fig 6.19).
Parts (for light): line, O, r, v, angle, perpendicular
Params:
- `d`: number, ≥ 0.1: perpendicular distance OM of the line from O, m (default 2)
- `v`: number, ≥ 0.01: speed, m/s (default 3)
- `m`: number, ≥ 0.001: mass, kg (default 1)
- `x`: number: distance MP on the still figure, m (default 3)
- `hints`: boolean: false: leave out what a question asks for (no worked-out numbers, no answer drawn)
- `at`: number, ≥ 0: time when played: P moves along the line
Example: `{"d":2,"v":3,"m":1}`

### `rod_forces` — Forces on a rigid rod: couples, levers, supports, ladders — net force and net torque (plays)
Use when: Equilibrium of a rigid body: ΣF = 0 and Στ = 0. Two equal parallel forces (no rotation, Fig 6.20 a); a couple (rotation without translation, Fig 6.20 b, 6.21); the principle of moments for a lever d₁F₁ = d₂F₂ (Fig 6.23); reactions of knife-edge supports (Fig 6.26); a ladder against a wall (Fig 6.27); a bar hung by two strings (Fig 6.33). The tool adds the forces, takes moments about the pivot, and can solve for unknown forces.
Parts (for light): rod, supports, strings, walls, force-<name>, dims, net
Params:
- `length`: number, ≥ 0.01: length of the rod AB, m (default 1)
- `angle`: number, ≥ -89, ≤ 89: tilt of the rod, degrees anticlockwise from +x (default 0)
- `body`: string, one of rod|bar|needle|ladder|lid: how it is drawn (default rod; needle = compass needle on a pivot, lid = a jar lid seen from the side, the rod is its diameter)
- `ends`: array: names of the two ends (default ["A", "B"]; [] for none)
- `points`: array: named points on the rod {name, at (m from A), side (above|below)}
- `forces`: array, required: each {label, name, at (m from A or a point name), mag, angle (degrees from +x) OR dir (up|down|left|right|normal = perpendicular to the rod, upwards|into), value, unknown, color, from_below (draw the arrow ending at the point, a push from underneath), arc (true/false: draw its turning sense)} — or {label, sum: [names], at}: a resultant of earlier forces, drawn dashed (not added again)
- `supports`: array: {at, kind (knife|fulcrum|pivot|stand)} drawn under the rod
- `strings`: array: {at, angle (degrees from the vertical; + leans right going up), length (m, default 0.9 × rod), label}: a string from the point up to a wall or ceiling; angle marked at the wall
- `walls`: object: {floor (true: ground through A), wall_x (m: a vertical wall at this x, for a ladder), sides (true: walls at the tops of the strings)}
- `dims`: array: {from, to (m along the rod, point names, or [x, y] in m), label, offset (px, + above)}
- `pivot`: string|number: point (name, or a number of m from A) about which moments are taken (default the first support, else A)
- `solve`: array: names of forces whose sizes are unknown: found from ΣF = 0 and Στ = 0 (up to 3)
- `net`: boolean: write the net force and net torque under the drawing
- `move`: boolean: Play: an unbalanced rod moves — tips about its support, or slides and turns if it is free
- `build`: boolean: Play draws the forces one at a time
- `values`: boolean: write every known size on its label
- `unit`: string: force unit (default N)
- `hints`: boolean: false: no solved sizes, no net force/torque (for questions)
- `at`: number, ≥ 0: time when played
Example: `{"length":2,"points":[{"name":"C","at":1}],"forces":[{"label":"F","at":"A","mag":10,"dir":"down"},{"label":"F","name":"F2","at":"B","mag":10,"dir":"up"}],"pivot":"C","net":true,"move":true}`

### `centre_of_gravity` — Centre of gravity of an irregular lamina: balanced on a pencil tip; found by hanging it from three points (plays)
Use when: Centre of gravity: the point where the total gravitational torque is zero, so a support there balances the body (Fig 6.24); found by suspending the body from points A, B, C — each time the vertical through the point of suspension passes through G (Fig 6.25). In uniform gravity it is the centre of mass.
Parts (for light): lamina, support, forces, lines, G
Params:
- `mode`: string, required, one of balance|suspend: balance: on a pencil tip (Fig 6.24); suspend: hung from A, B, C in turn (Fig 6.25)
- `hints`: boolean: false: leave out what a question asks for (no worked-out numbers, no answer drawn)
- `at`: number, ≥ 0: time when played: suspend mode hangs it from A, then B, then C, drawing the vertical each time
Example: `{"mode":"suspend"}`

### `moment_of_inertia` — Moment of inertia: I = Σ m r², for two masses on a rod and for regular bodies (Table 6.1) (plays)
Use when: Moment of inertia and radius of gyration: two masses M/2 at l/2 from the axis, I = Ml²/4 (Fig 6.28); I of a ring, rod, disc, cylinder, sphere about the given axis (Table 6.1); rotational kinetic energy K = ½ I ω²; I depends on how the mass is spread about the axis. Play turns the body.
Parts (for light): body, axis, masses, dims, table
Params:
- `body`: string, one of ring|ring_diameter|rod|disc|disc_diameter|hollow_cylinder|solid_cylinder|sphere|dumbbell: which body (dumbbell = Fig 6.28)
- `table`: boolean: draw the whole of Table 6.1: every body, its axis and I
- `M`: number, ≥ 0: mass, kg (default 1)
- `R`: number, ≥ 0: radius, m (default 0.5)
- `L`: number, ≥ 0: length l or L, m (default 1)
- `omega`: number, ≥ 0: angular speed, rad/s, for the kinetic energy (default 2)
- `values`: boolean: false: show symbols only (F, d, θ) instead of the given numbers
- `at`: number, ≥ 0: time when played: the body turns
Example: `{"body":"dumbbell","M":2,"L":1}`

### `flywheel` — A flywheel turned by a cord pulled with a steady force: τ = FR = Iα, work done = gain in ½Iω² (plays)
Use when: Dynamics of rotation about a fixed axis (Example 6.12, Fig 6.31): torque τ = FR, angular acceleration α = τ/I with I = MR²/2, work done by the pull F s equals the kinetic energy gained ½Iω².
Parts (for light): wheel, cord, force
Params:
- `M`: number, ≥ 0.01: mass of the wheel, kg (default 20)
- `R`: number, ≥ 0.01: radius, m (default 0.2)
- `F`: number, ≥ 0: steady pull on the cord, N (default 25)
- `s`: number, ≥ 0: length of cord unwound, m (default 2)
- `values`: boolean: write M, R and F on the figure (default true)
- `hints`: boolean: false: leave out what a question asks for (no worked-out numbers, no answer drawn)
- `at`: number, ≥ 0: time when played (slowed down 3×): the cord unwinds and the wheel speeds up
Example: `{"M":20,"R":0.2,"F":25,"s":2}`

### `spin_change` — Conservation of angular momentum: a spinning person pulls the arms in (or a diver tucks) and turns faster (plays)
Use when: With no external torque L = Iω stays the same: a person on a swivel chair turns faster on bringing the arms in (Fig 6.32 a); an acrobat or diver tucks to spin faster (Fig 6.32 b).
Parts (for light): person, chair, axis
Params:
- `kind`: string, required, one of chair|diver: chair (Fig 6.32 a) or diver (Fig 6.32 b)
- `I_out`: number, ≥ 0.1: moment of inertia stretched out, kg m² (default 3)
- `I_in`: number, ≥ 0.1: pulled in / tucked, kg m² (default 1.2)
- `omega0`: number, ≥ 0: angular speed stretched out, rad/s (default 1.6)
- `arms`: string, one of out|in: still figure: arms out (default) or in
- `hints`: boolean: false: leave out what a question asks for (no worked-out numbers, no answer drawn)
- `at`: number, ≥ 0: time when played: spins stretched out for 3 s, then pulls in
Example: `{"kind":"chair"}`

### `em_spectrum` — Electromagnetic spectrum: regions by frequency and wavelength, and the visible part (plays)
Use when: The electromagnetic spectrum (NCERT Chem 11 Fig 2.7; Physics 12 EM waves): γ, X, UV, visible, IR, microwave, radio; c = νλ links the two scales; the visible band 400–750 nm. To understand it: slide a marker (or Play from radio to γ) and read ν, λ, wavenumber and photon energy E = hν, which region and what it is used for; ν × λ stays c.
Parts (for light): gamma, xray, uv, visible, ir, microwave, radio (regions), frequency_axis, wavelength_axis, visible_spectrum, marker
Params:
- `log_lambda`: number, ≥ -14, ≤ 5: a marker at λ = 10^log_lambda m (a slider)
- `wavelength_nm`: number, ≥ 0.00001: a marker at this wavelength, nm (e.g. 580)
- `frequency_hz`: number, ≥ 1: a marker at this frequency, Hz (e.g. 1368000)
- `visible`: boolean: false hides the (b) visible strip (default shown, as in the book)
- `values`: boolean: false hides the marker's numbers (for a question)
- `at`: number, ≥ 0: time when played, s: the marker sweeps from radio waves to γ rays
Example: `{}`

### `em_wave` — Electromagnetic wave: electric and magnetic fields at right angles, travelling together (plays)
Use when: NCERT Chem 11 Fig 2.6 and Physics 12 EM waves: E and B oscillate in phase, perpendicular to each other and to the direction of travel, B₀ = E₀/c, c = νλ. To understand it: change λ (more waves fit in the same space), Play to see the wave travel and the fields swing at one point, show the field vectors.
Parts (for light): electric_field, magnetic_field, propagation, axes, probe
Params:
- `wavelength_nm`: number, ≥ 200, ≤ 1200: wavelength, nm (default 600); the drawing shows 1.2 μm of space
- `E0`: number, ≥ 1, ≤ 1000: electric amplitude, V/m (default 100): B₀ = E₀/c
- `mode`: string, one of wave|origin: "wave" Fig 2.6 (default); "origin": where the wave comes from, a charge oscillating on an antenna sends out the fields at speed c (Play)
- `vectors`: boolean: draw field arrows along both curves
- `probe`: boolean: mark one point and its two field arrows (default on when played)
- `values`: boolean: false hides the numbers
- `at`: number, ≥ 0: time when played (one wave period is stretched to 2 s so it can be seen)
Example: `{}`

### `blackbody` — Black-body radiation: Planck's intensity–wavelength curves (and the cavity black body) (plays)
Use when: NCERT Chem 11 Figs 2.8 and 2.8 a; Physics 11 thermal radiation: the curves rise, peak and fall; the peak moves to shorter λ as T rises (Wien, λmax T = 2.898 mm K); total power σT⁴; the glow colour; why classical physics failed (Rayleigh–Jeans, the ultraviolet catastrophe) and Planck's E = hν fixed it; a cavity with a small hole as a black body.
Parts (for light): curve-1, curve-2 …, peaks, classical, visible_band, axes; ray, cavity (cavity mode)
Params:
- `mode`: string, one of curves|cavity: "curves" Fig 2.8 (default); "cavity" Fig 2.8 a
- `T`: array: temperatures, K (1–3 of them, 300–12000); default [3000, 4000] (T₁ < T₂, as in the book)
- `classical`: boolean: add the classical Rayleigh–Jeans prediction for the hottest curve (the "why")
- `lambda_max_nm`: number, ≥ 500, ≤ 10000: right end of the wavelength axis (default 3000 nm, as in the book)
- `visible`: boolean: shade the visible band (default true)
- `values`: boolean: false hides the axis numbers and readings (for a question)
- `at`: number, ≥ 0: cavity mode, time when played: the ray bounces
Example: `{}`

### `discharge_tube` — Cathode ray discharge tube (with a perforated anode and fluorescent coating) (plays)
Use when: NCERT Chem 11 Figs 2.1 a, b: cathode rays go from cathode (−) to anode (+), in straight lines, seen only where they make a fluorescent coating glow; discharge needs low pressure and high voltage; the same rays for any gas (electrons). To understand it: pump the air out and raise the voltage (sliders), Play to see electrons stream out.
Parts (for light): cathode, anode, tube, pump, supply, coating, rays
Params:
- `anode`: string, one of plate|perforated: "plate" Fig 2.1 a (default); "perforated" Fig 2.1 b with the fluorescent coating
- `pressure_mmHg`: number, ≥ 0.001, ≤ 760: gas pressure in the tube, mmHg (a slider; default 0.01)
- `voltage_kV`: number, ≥ 0, ≤ 30: voltage across the electrodes, kV (a slider; default 10)
- `gas`: string, one of air|hydrogen|neon: gas left in the tube (the rays do not depend on it)
- `electrons`: boolean: show the electrons as − dots (default on when played)
- `values`: boolean: false hides the readings
- `at`: number, ≥ 0: time when played: electrons stream from the cathode
Example: `{}`

### `thomson_em` — Thomson's apparatus for e/m: a cathode-ray beam between charged plates and a magnet
Use when: NCERT Chem 11 Fig 2.2 (spot at A with the electric field only, C with the magnetic only, B when balanced); Physics 12 moving charges. To understand it: change the plate voltage, B and the accelerating voltage; the spot moves by the real amount; at balance v = E/B and e/m comes out as 1.76 × 10¹¹ C/kg; "why" shows the two forces.
Parts (for light): cathode, anode, plates, magnet, beam, screen, forces
Params:
- `field`: string, one of both|electric|magnetic|none: which fields are on (default both, balanced: spot at B)
- `V_plates`: number, ≥ 0, ≤ 500: voltage across the plates, V (a slider; default 100)
- `B_mT`: number, ≥ 0, ≤ 2: magnetic field, mT (a slider; default: the field that balances E)
- `V_accel`: number, ≥ 200, ≤ 10000: accelerating voltage, V (default 2000)
- `why`: boolean: show one electron between the plates with its two forces
- `points`: boolean: mark A, B and C on the screen (default true, as in the book)
- `values`: boolean: false hides the readings
Example: `{}`

### `millikan` — Millikan's oil drop apparatus: a charged drop between two plates, seen through a telescope (plays)
Use when: NCERT Chem 11 Fig 2.3: atomiser, charged plates, X-rays ionising the air, telescope; the forces on a drop (gravity, electric, viscous drag); q = ne. To understand it: change the drop size, its charge n and the plate voltage; Play shows it fall, rise or hang still; the readout gives the balancing voltage V = mgd/(ne).
Parts (for light): chamber, top_plate, bottom_plate, atomizer, telescope, xray, drop, forces
Params:
- `radius_um`: number, ≥ 0.3, ≤ 3: drop radius, μm (a slider; default 1)
- `n`: number, ≥ 0, ≤ 10: charges on the drop, q = ne (a slider; default 3)
- `voltage`: number, ≥ 0, ≤ 2000: plate voltage, V (a slider; default: the voltage that holds the drop still)
- `why`: boolean: arrows for the three forces on the observed drop
- `values`: boolean: false hides the readings
- `at`: number, ≥ 0: time when played: the drop moves (speed shown ×2000 so it can be seen)
Example: `{}`

### `rutherford` — Rutherford's α-particle scattering: the apparatus, a schematic gold foil, and one path near a nucleus (plays)
Use when: NCERT Chem 11 Fig 2.5 (A apparatus, B schematic view of the foil); Physics 12 Atoms. Most α particles pass straight through, a few are deflected, about 1 in 10⁴–10⁵ bounces back. To understand it: aim one α particle (impact parameter, energy, target) — θ = 2 arctan(d₀/2b); the "why" mode compares a Thomson atom (≈ 0.02° at most) with a nucleus.
Parts (for light): source, lead_plate, foil, screen, flashes, nuclei, paths, nucleus, path
Params:
- `mode`: string, one of book|apparatus|foil|single|why: "book": A above B (default); "single": one α near one nucleus (sliders); "why": Thomson atom against a nucleus
- `b_fm`: number, ≥ 1, ≤ 300: single: impact parameter, fm (a slider; default 40)
- `energy_MeV`: number, ≥ 1, ≤ 10: α energy, MeV (default 5)
- `target`: string, one of Au|Ag|Al: foil element (default gold)
- `foil_nm`: number, ≥ 10, ≤ 1000: foil thickness, nm (default 100, as in the book)
- `values`: boolean: false hides the readings
- `at`: number, ≥ 0: time when played: α particles fly
Example: `{}`

### `photoelectric` — Photoelectric effect: light on a clean metal in a vacuum ejects electrons (and when it does not) (plays)
Use when: NCERT Chem 11 Fig 2.9 and Table 2.2; Physics 12 dual nature: threshold frequency, no time lag, number of electrons ∝ brightness, kinetic energy ½mv² = h(ν − ν₀) independent of brightness. To understand it: change the wavelength, the brightness and the metal; bars compare hν with W₀; the "why" mode shows what classical physics predicted.
Parts (for light): light, metal, electrons, detector, chamber, ammeter, battery, bars
Params:
- `wavelength_nm`: number, ≥ 200, ≤ 800: light wavelength, nm (a slider; default 400)
- `intensity`: number, ≥ 0, ≤ 3: brightness, relative (a slider; default 1)
- `metal`: string, one of Li|Na|K|Mg|Cu|Ag: metal surface (Table 2.2; default K)
- `mode`: string, one of apparatus|energy|why: "apparatus" Fig 2.9 (default); "energy": hν against W₀ bars; "why": classical vs observed
- `values`: boolean: false hides the readings
- `at`: number, ≥ 0: time when played: photons arrive, electrons fly to the detector
Example: `{}`

### `thermometers` — Thermometers: Kelvin, Celsius and Fahrenheit scales together
Use when: Temperature scales (NCERT Chem 11 Fig 1.8; Physics, thermal properties of matter): K = °C + 273.15, °F = 9/5 °C + 32; boiling and freezing points of water, body and room temperature. With T_C (a slider) all three columns move together, the graduations show 100 Celsius degrees = 180 Fahrenheit degrees, the named points can be tapped, and absolute zero (0 K = −273.15 °C) appears when it is cold enough.
Parts (for light): kelvin, celsius, fahrenheit, point-<°C> (each named point), absolute-zero
Params:
- `T_C`: number, ≥ -273.15, ≤ 400: temperature, °C: the understanding view (a slider); without it, the book figure
- `values`: boolean: false: show symbols only (F, d, θ) instead of the given numbers
Example: `{}`

### `volume_units` — Volume units: a 10 cm cube of 1000 one-centimetre cubes (1 cm³ = 1 mL, 1 dm³ = 1 L) (plays)
Use when: Units of volume (NCERT Chem 11 Fig 1.6; Physics Ch 1 Units and Measurement): 1 L = 1000 mL, 1000 cm³ = 1 dm³, 1 cm³ = 1 mL, 1 L = 10⁻³ m³. With filled (a slider, or Play) the big cube fills one millilitre cube at a time so a student sees why 1000 cm³ make one litre.
Parts (for light): litre (the big cube), cube (the 1 cm³ cube), edge, unit-edge
Params:
- `filled`: number, ≥ 0, ≤ 1000: how many 1 cm³ cubes are in, 0–1000 (a slider); without it, the book figure (all 1000)
- `at`: number, ≥ 0: time when played, s: fills 1000 cubes in 10 s
- `values`: boolean: false: show symbols only (F, d, θ) instead of the given numbers
Example: `{}`

### `glassware` — Volume measuring glassware: burette, pipette, graduated cylinder, volumetric flask; reading the meniscus
Use when: Measuring volumes of liquids (NCERT Chem 11 Fig 1.7; titration practicals). Without device: the book's four devices. With device and eye_mm (sliders): the meniscus magnified, the line of sight from the eye, and the reading the eye gets: correct only at eye level (the error is computed from the tube's radius).
Parts (for light): burette, pipette, cylinder, flask (book view); device, meniscus, scale, sight, eye (one device)
Params:
- `device`: string, one of burette|cylinder|pipette|flask: one device, magnified at the meniscus (the understanding view)
- `volume_mL`: number, ≥ 0, ≤ 1100: true reading at the bottom of the meniscus (a slider)
- `eye_mm`: number, ≥ -60, ≤ 60: eye height above (+) or below (−) the bottom of the meniscus, mm (a slider)
- `values`: boolean: false: show symbols only (F, d, θ) instead of the given numbers
Example: `{}`

### `balance` — Analytical balance: weights, rider and pointer, reading to 0.0001 g
Use when: Measuring mass in the laboratory (NCERT Chem 11 Fig 1.5; practicals): the parts of an analytical balance. With mass_g: weigh a sample by tapping weights from the box onto the pan, sliding the 10 mg rider along the beam and reading the pointer (1 division = 0.1 mg), so the mass is known to 0.0001 g.
Parts (for light): rider-carrier, beam, rider-knob, pan, levelling-screw, pan-release, beam-release, pointer, weights, sample, box
Params:
- `mass_g`: number, ≥ 0, ≤ 30: the sample's true mass, g: the weighing view
- `weights`: array: weights on the right pan (tap the box to add or remove)
- `rider_mg`: number, ≥ 0, ≤ 10: rider position on the beam, mg (a slider)
- `values`: boolean: false: show symbols only (F, d, θ) instead of the given numbers
Example: `{}`

### `elastic_plastic` — Elastic or plastic: a spring springs back, putty keeps its new shape (plays)
Use when: Elasticity and plasticity (Section 8.1): a helical spring pulled and let go regains its length (elastic deformation); a lump of putty or mud pressed and let go stays dented (plastic deformation); lattice: atoms joined by spring-like bonds, the picture behind the restoring force.
Parts (for light): spring, putty, force, original, atoms, bonds, restoring
Params:
- `kind`: string, required, one of compare|spring|putty|lattice: compare: spring and putty side by side; lattice: atoms and bonds stretched
- `t`: number, ≥ 0: time when played, s: pulled or pressed, held, then let go
Example: `{"kind":"compare"}`

### `stress_body` — A body under stress: stretched, compressed, sheared or squeezed all round (plays)
Use when: Stress and strain (Fig 8.1): a cylinder stretched by ΔL or compressed (Young's modulus, Example 8.1), a cylinder or a book sheared through an angle θ (shear modulus), a body in a fluid losing volume ΔV (bulk modulus, Example 8.5); Poisson's ratio: the stretched rod gets thinner; atoms: the bonds inside stretch and pull back (the restoring force). Moduli from the book's Tables 8.1–8.3 by material.
Parts (for light): body, original, force, strain-mark, angle, atoms, restoring
Params:
- `kind`: string, required, one of tension|compression|shear|book|hydraulic: tension or compression: a cylinder along its length (Fig 8.1 a); shear: a cylinder sheared through θ (8.1 b); book: a book pushed sideways (8.1 c); hydraulic: a body in a fluid (8.1 d)
- `F`: number, ≥ 0: force, N (all kinds but hydraulic)
- `A`: number, ≥ 1e-12: area, m²: the cross-section (tension) or the face the force acts along (shear)
- `d_mm`: number, ≥ 0.01: instead of A: the diameter of a round rod, mm (A = πd²/4; gives a diameter slider)
- `L`: number, ≥ 0.000001: length (tension) or height (shear), m
- `p`: number, ≥ 0: hydraulic: pressure, MPa
- `V`: number, ≥ 1e-12: hydraulic: volume, m³ (optional)
- `material`: string, one of aluminium|brass|copper|iron|steel|glass|lead|nickel|tungsten|wood|concrete|bone|polystyrene|water|ethanol|carbon_disulphide|glycerine|mercury|air: takes Y, G or B from Tables 8.1–8.3
- `modulus`: number, ≥ 0.000001: the modulus that applies (Y, G or B), GPa; wins over material
- `poisson`: number, ≥ 0, ≤ 0.5: tension: Poisson's ratio — the waist narrows and the readout gives the lateral strain
- `atoms`: boolean: an inset: the atoms inside, their bonds stretched (or sheared, squeezed) and pulling back
- `choose`: array: live notes: tappable chips to switch the kind of stress or the material
- `t`: number, ≥ 0: time when played, s: the load goes on (set by Play)
- `release`: boolean: when played, take the load off again at the end (default true): an elastic body springs back
- `values`: boolean: false: show symbols only (F, d, θ) instead of the given numbers
Example: `{"kind":"tension","F":100000,"A":0.00031416,"L":1,"material":"steel"}`

### `stress_strain` — Stress–strain curve: Hooke's law, yield point, permanent set and fracture (plays)
Use when: The stress–strain curve of a metal (Fig 8.2: proportional limit A, yield point B, permanent set, ultimate strength D, fracture E), of elastic tissue (Fig 8.3: no linear part), a book's data curve to read Young's modulus and yield strength from (Fig 8.9), two materials compared (Fig 8.10, or one graph with also); elastic energy per volume u = ½σε as the area under the line. Played: a tensile test with the test wire drawn beside it (specimen).
Parts (for light): axes, curve, point, unloading, permanent-set, energy, proportional-limit, yield-point, ultimate, fracture, elastic-region, plastic-region, specimen, also
Params:
- `curve`: string, required, one of metal|tissue|points: metal: Fig 8.2; tissue: Fig 8.3 (aorta); points: your own curve
- `points`: array: points: [[strain, stress], …] in axis units, from [0, 0]
- `straight`: number, ≥ 0: points: segments drawn straight from the origin (the Hooke's-law part; default 1), the rest is smooth
- `x`: object: points: strain axis {label, max, ticks (step), scale: SI per unit (default 1)}
- `y`: object: points: stress axis {label, max, ticks (step), scale: N m⁻² per unit, e.g. 1e6}
- `grid`: boolean: graph-paper grid at the ticks (Fig 8.9)
- `name`: string: a letter written by the curve (Fig 8.10: "A")
- `also`: object: points: a second material on the same axes {points, name, straight} (Fig 8.10 as one graph)
- `at`: number, ≥ 0: strain of the moving point (axis units; metal: fraction of the strain at fracture)
- `unload`: boolean: from the point, unload: back along a line parallel to the straight part, leaving a permanent set
- `energy`: boolean: shade the area under the straight part up to the point: energy per unit volume ½σε
- `labels`: boolean: metal: the book's names (proportional limit, yield point, fracture point); default true
- `regions`: boolean: metal: shade the elastic region (O to B) and the plastic region (B to E)
- `specimen`: boolean: draw the test wire beside the graph: it lengthens with the strain, necks after D, breaks at E, keeps its permanent set
- `t`: number, ≥ 0: time when played, s: the tensile test runs up the curve to at (and back down with unload)
Example: `{"curve":"metal","at":0.45,"unload":true}`

### `human_pyramid` — Human pyramid: the load on the bottom performer's thighbones (plays)
Use when: Example 8.3 and Fig 8.4: the whole pyramid rests on the legs of a performer lying on his back; each thighbone (femur) carries half the extra load and is compressed by ΔL = FL/(AY), Y of bone from Table 8.1. Played, the pyramid is built up and the femur shortens.
Parts (for light): performer, femur, pyramid, load, bone
Params:
- `M`: number, required, ≥ 0: total mass of everyone and everything, kg (book 280)
- `m`: number, required, ≥ 0: mass of the performer at the bottom, kg (book 60)
- `L_cm`: number, required, ≥ 1: length of each thighbone, cm (book 50)
- `r_cm`: number, required, ≥ 0.1: effective radius of a thighbone, cm (book 2.0)
- `Y`: number, ≥ 0.01: Young's modulus of bone, GPa (default 9.4, Table 8.1)
- `g`: number, ≥ 0.1: default 9.8
- `t`: number, ≥ 0: time when played, s: the performers climb on, two then one
- `values`: boolean: false: show symbols only (F, d, θ) instead of the given numbers
Example: `{"M":280,"m":60,"L_cm":50,"r_cm":2}`

### `shear_slab` — A slab riveted to the floor, sheared by a force along its top (plays)
Use when: Shear modulus (Fig 8.5, Example 8.4, Exercise 8.6): a force on the top face, parallel to it, displaces the top by Δx = (F/A)L/G; A is the face the force acts along (side × thickness), L the height. Played, the force goes on and comes off: the slab springs back.
Parts (for light): floor, slab, original, force, displacement, angle
Params:
- `F`: number, required, ≥ 0: shearing force, N
- `side`: number, required, ≥ 0.0001: height L of the slab (and its width), m
- `thickness`: number, required, ≥ 0.0001: thickness, m: A = side × thickness
- `material`: string, one of aluminium|brass|copper|iron|steel|glass|lead|nickel|tungsten|wood: G from Table 8.2
- `G`: number, ≥ 0.001: shear modulus, GPa; wins over material
- `choose`: array: live notes: tappable chips to switch the material (Table 8.2)
- `t`: number, ≥ 0: time when played, s: the load goes on (set by Play)
- `release`: boolean: when played, take the load off again at the end (default true): an elastic body springs back
- `values`: boolean: false: show symbols only (F, d, θ) instead of the given numbers
Example: `{"F":90000,"side":0.5,"thickness":0.1,"material":"lead"}`

### `beam_bending` — A beam supported at its ends and loaded at the centre sags by δ = Wl³/(4bd³Y) (plays)
Use when: Bending of a beam (Fig 8.6, Eq. 8.16): sag δ = W l³/(4 b d³ Y); depth d matters most (δ ∝ 1/d³), breadth b only as 1/b, span l as l³, so beams are deep and spans short. Live: turn the same beam on its side (swap b and d), change the material; played, the load is lowered on.
Parts (for light): beam, original, supports, load, sag, span, depth, section
Params:
- `W`: number, required, ≥ 0: load at the centre, N
- `l`: number, required, ≥ 0.01: length (span), m
- `b`: number, required, ≥ 0.0001: breadth, m
- `d`: number, required, ≥ 0.0001: depth, m
- `material`: string, one of aluminium|brass|copper|iron|steel|glass|wood|concrete|bone|polystyrene: Y from Table 8.1
- `Y`: number, ≥ 0.01: Young's modulus, GPa; wins over material
- `choose`: array: live notes: tappable chips to switch the material, or turn the beam on its side (b ↔ d)
- `t`: number, ≥ 0: time when played, s: the load goes on (set by Play)
- `release`: boolean: when played, lift the load off again at the end (default false)
- `values`: boolean: false: show symbols only (F, d, θ) instead of the given numbers
Example: `{"W":500,"l":1,"b":0.04,"d":0.02,"material":"steel"}`

### `beam_section` — Cross-section of a beam: deep bar, thin bar that buckles, I-section (plays)
Use when: Fig 8.7: why load-bearing bars are deep (stiffness ∝ bd³), why a deep thin bar buckles sideways (played: the load grows until the bar suddenly bows out), and why the I-section is used: depth for stiffness, flanges for a wide load-bearing surface, less weight (meter: stiffness and weight against a solid block).
Parts (for light): section, breadth, depth, buckled, load, stiffness, weight
Params:
- `shape`: string, required, one of bar|thin|i_section: bar: rectangular section b × d (8.7 a); thin: a thin deep bar and how it buckles (8.7 b); i_section (8.7 c)
- `b`: number, ≥ 0.1: breadth, cm (bar, i_section: flange width)
- `d`: number, ≥ 0.1: depth, cm
- `web`: number, ≥ 0.05: i_section: web thickness, cm
- `flange`: number, ≥ 0.05: i_section: flange thickness, cm
- `meter`: boolean: bar, i_section: bars for stiffness (∝ I) and weight (∝ area) against a solid b × d block
- `choose`: array: live notes: tappable chips to switch between the solid bar and the I-section of the same b × d
- `t`: number, ≥ 0: thin, when played, s: the load on top grows; past the critical load the bar buckles
- `values`: boolean: false: show symbols only (F, d, θ) instead of the given numbers
Example: `{"shape":"bar","b":4,"d":12}`

### `pillar` — Pillar or column with rounded ends or distributed ends (plays)
Use when: Fig 8.8: a pillar with distributed (spread-out) ends supports more load than one with rounded ends: a rounded end touches the floor over a small patch, so the stress there is large; flared ends spread the load over a larger area. compare: both under the same load, with the stress at the ends.
Parts (for light): pillar, ends, load, contact, stress
Params:
- `ends`: string, required, one of rounded|distributed|compare: compare: both side by side under the same load
- `W`: number, ≥ 0: load on the pillar, kN (optional: draws the load and gives the stress at the ends)
- `D`: number, ≥ 0.01: diameter of the shaft, m (default 0.5)
- `D_end`: number, ≥ 0.01: distributed: diameter of the ends, m (default 2 × D)
- `contact`: number, ≥ 0.05, ≤ 1: rounded: diameter of the patch that touches, as a fraction of D (default 0.3)
- `t`: number, ≥ 0: time when played, s: the load goes on (set by Play)
- `values`: boolean: false: show symbols only (F, d, θ) instead of the given numbers
Example: `{"ends":"distributed","W":500,"D":0.5}`

### `hanging_wires` — Wires hanging one below another, loaded: tension, stress and extension of each (plays)
Use when: Fig 8.11 (Exercise 8.5: a mass hangs below each wire, so the upper wire carries both), Example 8.2 (two wires end to end carry the same load), a crane rope (Eq. 8.15: stress must stay below the yield strength; a diameter slider), one wire stretched by a load; ΔL = TL/(AY) for each wire. Played, the masses are hung on one at a time.
Parts (for light): ceiling, wire-<n>, mass-<n>, load, tension-<n>, original, yield
Params:
- `wires`: array, required: 1–3 wires from the top: {L (m), d_mm (diameter), material or Y (GPa), name (e.g. "Steel"), m (kg hung at its lower end)}
- `F`: number, ≥ 0: a load W pulling the lowest end, N (instead of, or with, the masses)
- `yield_MPa`: number, ≥ 0: yield strength to compare the stress with, MPa (crane rope)
- `g`: number, ≥ 0.1: default 9.8
- `t`: number, ≥ 0: time when played, s: the loads are hung on one at a time
- `values`: boolean: false: show symbols only (F, d, θ) instead of the given numbers
Example: `{"wires":[{"L":1.5,"d_mm":2.5,"material":"steel","name":"Steel","m":4},{"L":1,"d_mm":2.5,"material":"brass","name":"Brass","m":6}]}`

### `mountain` — The highest a mountain can be: base stress hρg against the rock's elastic limit (plays)
Use when: Section 8.6: the stress at the base of a mountain of height h is hρg; once it passes the elastic limit of rock (about 30 × 10⁷ N m⁻²) the base flows, so h_max = σ/(ρg) ≈ 10 km, a little above Mt. Everest. Played, the mountain grows until its base gives.
Parts (for light): mountain, base, everest, limit, stress
Params:
- `sigma`: number, ≥ 0.1: elastic limit (critical shear stress) of the rock, 10⁸ N m⁻² (book 3)
- `rho`: number, ≥ 100: density of rock, kg m⁻³ (book 3 × 10³)
- `g`: number, ≥ 0.1: default 10, as in the book
- `h_km`: number, ≥ 0: height drawn, km (default: h_max; a slider to try heights)
- `t`: number, ≥ 0: time when played, s: the mountain grows from nothing
Example: `{"sigma":3,"rho":3000}`

### `sci_notation` — Powers of ten: a number as a × 10ⁿ, products, quotients, sums and differences in standard form (plays)
Use when: Physics and chemistry numbers such as 6.023 × 10²³, 1.6 × 10⁻¹⁹ or 5.83 × 10⁻⁶. By default (only n): a long number written as a × 10ⁿ: the point slides one place at a time to just after the first non-zero digit, and the places it moved are the power (right = negative, left = positive). With op: mul or div: multiply or divide the numbers, add or subtract the powers, then tidy so the number is between 1 and 10. With op: add or sub: both numbers get the same power of ten first, then the numbers are added or subtracted. Numbers are written like "5.2e3" or "3e-4". Use it for Avogadro-sized and atomic-sized numbers, ppm, charge, energy and wavelength calculations.
Parts (for light): number, point, power, result
Params:
- `n`: string: write mode: a plain number as digits, e.g. "0.0000058" or "602300000000000000000000"
- `op`: string, one of mul|div|add|sub: a calculation with two standard-form numbers
- `a`: string: first number, e.g. "5.2e3" (mantissa e power); a plain "7" is 7 × 10⁰
- `b`: string: second number, e.g. "3e-4"
- `places`: number, ≥ 0, ≤ 6: div: decimal places kept when the mantissas do not divide exactly (default 3)
- `at`: number, ≥ 0: Play time, s
Example: `{"n":"0.0000058"}`

### `decimal_column` — Adding and subtracting decimals in a column: points under points, carries and borrows (plays)
Use when: Any sum or difference of decimals in physics and chemistry: total moles 0.213 + 0.47, a temperature change 354.11 − 353.23, 1 − 0.504, 273.15 − 2.2. The numbers are written so the points sit under each other, the missing places are filled with 0, then the columns are worked from the right with the carries or borrows written; the answer's point drops straight down. For subtraction the first number must be the larger.
Parts (for light): top, bottom, point, answer, carry
Params:
- `a`: string, required: first number as plain digits, e.g. "354.11"
- `b`: string, required: second number, e.g. "353.23"
- `op`: string, one of add|sub: add (default) or sub (a − b, with a ≥ b)
- `at`: number, ≥ 0: Play time, s
Example: `{"a":"0.213","b":"0.47","op":"add"}`

### `square_root` — Square roots: √n squeezed between two squares, digit by digit (plays)
Use when: A square root in physics or chemistry that is not a quick perfect square: √(2gh) = √196 = 14, √2, √19.6, √0.5. √n lies between two whole-number squares; the next digit is found by trying tenths, then hundredths, so the interval shrinks around the root; a perfect square stops at once; the last place is rounded by testing the middle. Exact digits, no calculator. (Squares as areas: multiply_model, or mistake with case square_sum.)
Parts (for light): interval, answer
Params:
- `n`: string, required: the number as plain digits, e.g. "196", "2", "0.041"
- `places`: number, ≥ 0, ≤ 4: decimal places wanted (default 2)
- `at`: number, ≥ 0: Play time, s
Example: `{"n":"2"}`

### `trig_value` — Exact trig special angles and inverse values with reference triangles (plays)
Use when: Exact sin, cos, tan (special angles through 360°) or inverse values; show a reference triangle, signed quadrant and exact symbolic ratio.
Parts (for light): reference, triangle, angle, circle, point, opposite, adjacent, hypotenuse, quadrant, ratio, value, answer
Params:
- `fn`: string, required, one of sin|cos|tan|asin|acos|atan: sin, cos, tan, asin, acos, atan
- `angle`: number: whole-number special angle from 0 through 360 degrees (direct functions only)
- `value`: string: exact string for inverse functions, e.g. 1/2, sqrt3/2, -sqrt2/2
- `at`: number, ≥ 0: Play time, s
Example: `{"fn":"sin","angle":30}`

### `unit_convert` — Exact dimensional-analysis conversion with cancelling units (plays)
Use when: Length, time, speed, mass and energy conversions using cancelling conversion fractions, with exact decimal or rational results.
Parts (for light): input, factor, cancellation, arithmetic, answer, exponent
Params:
- `value`: string, required: signed exact plain decimal string, e.g. 36 or 0.125
- `from`: string, required: km, m, cm, mm, year, day, h, min, s, km/h, m/s, t, kg, g, kJ, J
- `to`: string, required: target unit of the same kind
- `at`: number, ≥ 0: Play time, s
Example: `{"value":"36","from":"km/h","to":"m/s"}`

### `math_expr` — A fraction, square root or power written correctly
Use when: Whenever a figure or a note must show p/q, a surd or a power exactly: 3/4, -sqrt2/2, 1/sqrt3, x^2/3, 10^-3. Give the expression as text; the bar, the root sign and the power are drawn for you, so they are never mistyped.
Parts (for light): expression
Params:
- `expr`: string, required: one fraction at most: -sqrt2/2, 3/4, 1/sqrt3, 5/x^2, sqrt3, 2^10. sqrt3 and √3 both work
- `label`: string: optional text written before it, e.g. "cos 135° ="
- `size`: number, ≥ 16, ≤ 48: text size (default 34)
Example: `{"expr":"-sqrt2/2","label":"cos 135° ="}`

### `formula_sub` — A formula, then the same formula with the given values put in (colour-matched) (plays)
Use when: Whenever a step uses a formula: show the formula first, then put the numbers in. Each symbol has its own colour and its value keeps that colour as it drops into place, so no sentence is needed to say which number went where. Do the arithmetic after it with the other maths tools.
Parts (for light): formula, values
Params:
- `lhs`: string: left side, e.g. "A·B", "v", "F"
- `tokens`: array, required: the right side in order. A var name ("r", or "r^2" for a power 2 to 4), an operator ("+", "−", "×", "/"), a plain number ("1/2", "2"), a stacked fraction {"frac":[[tokens],[tokens]]}, a root {"sqrt":[tokens]} or a bracketed group with a power {"group":[tokens],"pow":2}. Two factors side by side are a product. A constant such as π is a var too: {sym:"π", val:"π"}
- `vars`: array, required: each symbol with its value: {sym:"A_x", val:"1"}; "_" makes a subscript; a value may be -sqrt2/2, 3/4, 2.5 or π; negative values go in brackets. Optional c picks the colour (0 blue, 1 amber, 2 purple, 3 red, 4 green)
- `title`: string: a short heading, e.g. "Scalar product from components"
- `at`: number, ≥ 0: Play time, s
Example: `{"lhs":"A·B","title":"Scalar product from components","tokens":["A_x","B_x","+","A_y","B_y"],"vars":[{"sym":"A_x","val":"1"},{"sym":"B_x","val":"1"},{"sym":"A_y","val":"1"},{"sym":"B_y","val":"-1"}]}`

### `calc_lines` — A calculation worked line by line, each line the one above worked one step further (plays)
Use when: Any arithmetic in Class 11 and 12: substituting numbers, multiplying out, cancelling, adding or subtracting, dividing. The lines are written one under the other; each new line slides in from the one above with the changed line lit, and ends in a green answer box. Use it instead of a picture for adding, subtracting or multiplying. Numbers, + − × ÷ / and brackets only (fractions with /, nested fractions with brackets: 1/(1/2)). Every line must have the same value; the tool checks this exactly.
Parts (for light): lines, answer
Params:
- `lhs`: string: what the first line equals, e.g. "A·B", "R₂", "cos θ"
- `lines`: array, required: the working, first to last, e.g. ["1×1 + 1×(−1)", "1 − 1", "0"]; 2 to 6 lines
- `unit`: string: a unit written after the last line, e.g. "m", "m/s"
- `at`: number, ≥ 0: Play time, s
Example: `{"lhs":"A·B","lines":["1×1 + 1×(−1)","1 − 1","0"]}`

### `frac_div` — A fraction over a fraction, e.g. 1/(1/2): flip the lower fraction, move it up as a product, multiply across, simplify (plays)
Use when: Whenever a calculation has a fraction divided by a fraction or by a number (1/(1/2), (3/4)/(5/6), 2/(1/3), (1/2)/3), the step most students get wrong. It shows the lower fraction flipping, moving up beside the upper one with ×, the numerators multiplying together and the denominators multiplying together, then the simplified answer, each number keeping its colour.
Parts (for light): upper, lower, answer
Params:
- `n`: string, required: the upper part: a whole number or a fraction, e.g. "1", "3/4"
- `d`: string, required: the lower part: a whole number or a fraction, e.g. "1/2", "5/6", "3"
- `lhs`: string: what it equals, e.g. "R₂/R₁"
- `at`: number, ≥ 0: Play time, s
Example: `{"n":"1","d":"1/2","lhs":"R₂/R₁"}`

### `derive_steps` — A derivation as a chain of equations, each line from the one above with its operation named (plays)
Use when: Calculus and algebra derivations: separate the variables, integrate with limits, apply the limits, solve for the result, differentiate to check. Each line slides in under the last with a short label (separate, integrate, limits, solve) and the parts that changed in amber; the last line is the result, boxed in green. Lines are written in a small LaTeX subset: \frac{a}{b}, \sqrt{x}, x^{2}, x_{1}, \int_{0}^{t}, \ln, \sin, greek letters (\theta), + - = ( ). Each line must follow from the one above; the tool checks only that the lines can be written, so the content is checked separately.
Parts (for light): lines, answer
Params:
- `lines`: array, required: 2 to 6 items {eq, op}: eq the equation in the LaTeX subset, op a label of up to 14 characters such as "separate", "integrate", "limits", "solve" (the first line has none)
- `at`: number, ≥ 0: Play time, s
Example: `{"lines":[{"eq":"\\frac{dv}{dt}=-kv^{2}"},{"eq":"\\frac{dv}{v^{2}}=-k\\,dt","op":"separate"},{"eq":"-\\frac{1}{v}+\\frac{1}{u}=-kt","op":"integrate"},{"eq":"v=\\frac{u}{1+kut}","op":"solve"}]}`

### `frac_pq` — Any expression over any expression, drawn as a proper fraction (P over Q) (plays)
Use when: Whenever a fraction has a whole expression on top or underneath: R₂/R₁ = sin 2θ₂ / sin 2θ₁, (a + b − c)/(d × e), cos θ = A·B / |A||B|. Write p and q as plain text (x_1, x^2, √(...), greek words, + − × ·, even \frac{}{} inside) and the bar is drawn as wide as the wider part. Optional steps write the same fraction again on the lines below, each line equal to the one above (put the values in, simplify). Numerator and denominator come in one after the other and are named, so students see which is which.
Parts (for light): numerator, denominator, bar
Params:
- `lhs`: string: what the fraction equals, shown before the "=", e.g. "R₂/R₁" or "cos θ"
- `p`: string, required: the numerator, any expression, e.g. "a + b − c"
- `q`: string, required: the denominator, any expression, e.g. "|A| × |B|"
- `steps`: array: up to 3 more {p, q}: the same fraction again, each equal to the one above
- `names`: boolean: write "numerator" and "denominator" beside the first fraction (default true when there is room)
- `pcolor`: string: numerator colour, #rrggbb
- `qcolor`: string: denominator colour, #rrggbb
- `at`: number, ≥ 0: Play time, s
Example: `{"lhs":"R₂/R₁","p":"sin 2θ_2","q":"sin 2θ_1","steps":[{"p":"sin 90°","q":"sin 30°"},{"p":"1","q":"\\frac{1}{2}"}]}`

## Social Science

### `table` — Data table
Use when: A table of values from the book or a question: readings, comparisons, partial pressures, observations. "\n" in a cell breaks the line, "_" makes a subscript (O_2), *Homo sapiens* is italic.
Parts (for light): row-<n> (from 1), head
Params:
- `columns`: array, required: header cells, left to right
- `rows`: array, required: list of rows; each row is a list of cells (text or numbers), as many as columns
- `title`: string: optional heading drawn above the table
- `first_column_bold`: boolean: the first column names the rows
Example: `{"columns":["Gas","Alveoli","Tissues"],"rows":[["O_2",104,40],["CO_2",40,45]],"first_column_bold":true}`

### `panels` — Several figures side by side, lettered (a), (b), (c) (plays)
Use when: A textbook figure made of parts (a), (b), (c): four protists, three fungi, a virus and a phage. Each panel is any figure tool with its own values; numbered labels restart in each panel.
Parts (for light): each panel's own parts
Params:
- `panels`: array, required: 2–6 panels: {tool, params, caption} (caption: e.g. "*Euglena*"; *…* is italic)
- `columns`: number, ≥ 1, ≤ 4: panels per row (default 2; a short last row is centred)
- `letters`: boolean: prefix captions with (a), (b), … (default true)
- `label_mode`: string, one of text|numbers|blank: passed to every labelled panel
- `sequence`: boolean: when played, the panels play one after another, (a) then (b) … (default: all together)
- `at`: number, ≥ 0: time when played, s: passed to every panel that can play (set by Play)
Example: `{"panels":[{"tool":"triangle","params":{"a":5,"b":4,"c":3},"caption":"right-angled"},{"tool":"triangle","params":{"a":6,"b":6,"c":6},"caption":"equilateral"}]}`

### `concept_tree` — Classification chart (concept tree): tap a box, or sort substances into it
Use when: Any textbook classification chart drawn as boxes joined by lines: matter into mixtures and pure substances (NCERT Chem 11 Fig 1.2, preset "matter"), kinds of numbers, forces, tissues. To understand it: tap a box for its test and the chapter's examples (explore), or a quiz where the student taps the box a substance belongs in and gets the question to ask at the branch where they went wrong.
Parts (for light): node-<id> for each box (with its line to the parent)
Params:
- `preset`: string, one of matter: a chapter's own tree with its tests, examples and quiz
- `root`: object: or your own tree: {id, label, test, question, examples: [...], children: [...]}; label may contain \n
- `items`: array: quiz items {name, answer: <node id>, why} (default: the preset's)
- `selected`: string: explore: the box whose test and examples are shown (a tap)
- `quiz`: boolean: the sorting quiz: tap the box where the substance belongs
- `quiz_at`: number, ≥ 0: quiz: which item (0 = first)
- `picked`: string: quiz: the right box, once found
- `wrong`: array: quiz: wrong taps on this item
- `score`: number, ≥ 0: quiz: items right at the first tap
- `tried`: number, ≥ 0: quiz: items finished
Example: `{"preset":"matter"}`

