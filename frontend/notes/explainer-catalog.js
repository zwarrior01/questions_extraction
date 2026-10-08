/* The "See it" explainer tools, described once. Strict JSON after the "=": Python reads it as JSON
   (notes_core.SEE_TYPES, fill_see.TOOLS, explainer_gallery.TOOLS), the page as a script (explainers.js chip labels).
     type      the name saved in notes (block.see[].type): never rename one
     subject   "all", or "chemistry" (offered to chemistry chapters only)
     group     the gallery section;  chip: the icon and label of the chip under a block
     use_when  one line for the gallery;  shape: the data, short;  prompt: the lines a model reads (fill_see.py)
   The order is the prompt's. What code checks and how a tool draws stay with the tool (notes_core / seetools.js,
   explainers*.js). */
(typeof window !== 'undefined' ? window : globalThis).QXExplainCatalog = {
 "tools": [
  {
   "type": "word_roots",
   "subject": "all",
   "group": "Words and ideas",
   "chip": {
    "icon": "fa-spell-check",
    "label": "See the word"
   },
   "use_when": "A term is built from Greek/Latin roots the book names.",
   "shape": "{word, parts: [{piece, root, lang, meaning}], gloss}",
   "prompt": [
    "- word_roots: a scientific word made of Greek or Latin parts.",
    "  {\"word\": \"...\", \"parts\": [{\"piece\": \"...\", \"root\": \"...\", \"lang\": \"Greek\", \"meaning\": \"...\"}], \"gloss\": \"...\", \"from_book\": true|false}",
    "  The pieces joined must spell the word exactly (\"stoichio\" + \"metry\" = \"stoichiometry\"). Use it ONLY for a key term",
    "  this section defines (one the student must learn), whose parts make its meaning obvious (e.g. \"prokaryote\" = \"pro\"",
    "  before + \"karyon\" nucleus). Never for a word the section only mentions in passing. At most one per section.",
    "  from_book: true when the source states the origin; false for standard etymology the source does not give (only if",
    "  you are certain of it)."
   ]
  },
  {
   "type": "timeline",
   "subject": "all",
   "group": "Words and ideas",
   "chip": {
    "icon": "fa-timeline",
    "label": "See the timeline"
   },
   "use_when": "A section tells a history: who found what, when.",
   "shape": "{title?, events: [{year, to?, when?, label, detail?}], focus?}",
   "prompt": [
    "- timeline: 3 or more dated events from the source, in time order.",
    "  {\"title\": \"...\", \"events\": [{\"year\": 1687, \"to\": null, \"label\": \"...\", \"detail\": \"...\"}], \"focus\": <index or null>}",
    "  year is an integer, negative for BCE. For a century or an approximate date add \"when\": \"6th century CE\" and",
    "  \"approx\": true. Every date must be printed in the source. focus = the event this block is about."
   ]
  },
  {
   "type": "part_whole",
   "subject": "all",
   "group": "Numbers",
   "chip": {
    "icon": "fa-chart-simple",
    "label": "See the proportions"
   },
   "use_when": "Parts make up a whole, or the same part compares across wholes.",
   "shape": "{title?, unit, bars: [{label, parts: [{label, value}]}], compare?, note?}",
   "prompt": [
    "- part_whole: numbers from the source as stacked bars, when the proportion itself is the point (a composition, a",
    "  ratio, two totals that match).",
    "  {\"title\": \"...\", \"unit\": \"%\"|\"g\"|..., \"bars\": [{\"label\": \"...\", \"parts\": [{\"label\": \"...\", \"value\": 51.35}]}],",
    "   \"compare\": \"<a part label in every bar, or omit>\", \"note\": \"the one-line point\"}",
    "  Bars in % add to 100. With compare, the tool states that part's ratio across the bars."
   ]
  },
  {
   "type": "sort",
   "subject": "all",
   "group": "Words and ideas",
   "chip": {
    "icon": "fa-shuffle",
    "label": "Try sorting"
   },
   "use_when": "Examples belong to groups the book defines (practice by sorting).",
   "shape": "{prompt, bins: [{id, label}], items: [{text, bin, why?}]}",
   "prompt": [
    "- sort: practice. The student sorts 4-12 items named in the source into the 2-4 groups the source defines.",
    "  {\"prompt\": \"...\", \"bins\": [{\"id\": \"...\", \"label\": \"...\"}], \"items\": [{\"text\": \"...\", \"bin\": \"<bin id>\", \"why\": \"...\"}]}",
    "  why: one sentence shown after a wrong pick, giving the REASON the item belongs to its group (its property), never",
    "  \"it is listed as ...\"."
   ]
  },
  {
   "type": "step_through",
   "subject": "all",
   "group": "Working",
   "chip": {
    "icon": "fa-shoe-prints",
    "label": "Step through it"
   },
   "use_when": "A procedure or derivation, one step at a time.",
   "shape": "{title?, steps: [{show, say}], result?}",
   "prompt": [
    "- step_through: a procedure or argument revealed one step at a time (balancing, solving a problem, a chain of",
    "  reasoning), when seeing the state change step by step is the point.",
    "  {\"title\": \"...\", \"steps\": [{\"show\": \"the state after this step (often an equation in $...$)\", \"say\": \"why this step\"}],",
    "   \"result\": \"the conclusion or check\"}",
    "  3-7 steps. Do not just copy a derivation block that already shows the same steps; use it where the note has a",
    "  procedure in words, or where the order of moves is what students get wrong."
   ]
  },
  {
   "type": "unit_chain",
   "subject": "all",
   "group": "Numbers",
   "chip": {
    "icon": "fa-link",
    "label": "See the units cancel"
   },
   "use_when": "A unit conversion by conversion factors (code checks each factor is 1, the units cancel and the arithmetic).",
   "shape": "{start: {value, unit}, factors: [{num, den}], result: {value, unit}}",
   "prompt": [
    "- unit_chain: a unit conversion as a chain of factors equal to 1, with units cancelling.",
    "  {\"title\": \"...\", \"start\": {\"value\": 72, \"unit\": \"km h^-1\"}, \"factors\": [{\"num\": {\"value\": 1000, \"unit\": \"m\"},",
    "   \"den\": {\"value\": 1, \"unit\": \"km\"}}], \"result\": {\"value\": 20, \"unit\": \"m s^-1\"}}",
    "  Units are space-separated tokens, powers with ^ (\"m s^-2\", \"cm^3\"); a token cancels only against the identical token.",
    "  Each factor's top and bottom are the same amount (1000 m and 1 km), so it equals 1; code checks that too.",
    "  Code multiplies the numbers and cancels the units: they must give the result exactly. Use only for a conversion the",
    "  source performs or needs."
   ]
  },
  {
   "type": "scale",
   "subject": "all",
   "group": "Numbers",
   "chip": {
    "icon": "fa-ruler-horizontal",
    "label": "See the scale"
   },
   "use_when": "Quantities span many powers of ten.",
   "shape": "{title?, unit?, items: [{label, value, note?}]}",
   "prompt": [
    "- scale: 3-8 quantities of one kind with very different sizes on one powers-of-ten line.",
    "  {\"title\": \"...\", \"unit\": \"m\", \"items\": [{\"label\": \"...\", \"value\": 1e-10, \"note\": \"...\"}]}",
    "  Values are positive numbers from the source. Use it when the size gap itself is the lesson."
   ]
  },
  {
   "type": "compare",
   "subject": "all",
   "group": "Words and ideas",
   "chip": {
    "icon": "fa-code-compare",
    "label": "Compare"
   },
   "use_when": "Two things are easily confused: what is only A, shared, only B.",
   "shape": "{a, b, only_a: [], both: [], only_b: []}",
   "prompt": [
    "- compare: two things students confuse: what is only A, what both share, what is only B.",
    "  {\"a\": \"...\", \"b\": \"...\", \"only_a\": [\"...\"], \"both\": [\"...\"], \"only_b\": [\"...\"]}",
    "  Short points from the source. Not where the note already has a table comparing the same two things."
   ]
  },
  {
   "type": "mnemonic",
   "subject": "all",
   "group": "Words and ideas",
   "chip": {
    "icon": "fa-brain",
    "label": "Memory aid"
   },
   "use_when": "A list must be remembered in order.",
   "shape": "{title?, phrase?, items: [{word, stands_for}]}",
   "prompt": [
    "- mnemonic: a memory phrase for a fixed list or order the student must recall (3-9 items).",
    "  {\"title\": \"...\", \"items\": [{\"word\": \"Lazy\", \"stands_for\": \"Length: metre\"}]}",
    "  Each word starts with the first letter of what it stands for, and the words read as a memorable phrase. Only for a",
    "  list the source gives and exams ask for in full."
   ]
  },
  {
   "type": "faded",
   "subject": "all",
   "group": "Working",
   "chip": {
    "icon": "fa-person-chalkboard",
    "label": "Try the next step"
   },
   "use_when": "A worked example where the student chooses later steps before they are shown.",
   "shape": "{title?, problem, steps: [{show, say, ask?: {prompt?, choices, answer, why?}}], result?}",
   "prompt": [
    "- faded: a worked example that hands over to the student: early steps shown, later steps ask \"what next?\" first.",
    "  {\"title\": \"...\", \"problem\": \"...\", \"steps\": [{\"show\": \"...\", \"say\": \"...\", \"ask\": {\"prompt\": \"...\", \"choices\": [\"...\", \"...\"],",
    "   \"answer\": <index of the right choice>, \"why\": [\"why choice 0 is wrong\", \"\", ...]}}], \"result\": \"...\"}",
    "  The first step has no ask; 1-3 later steps ask. Wrong choices are the mistakes students really make, each with its",
    "  reason. Use the source's own worked problem or one with the same method."
   ]
  },
  {
   "type": "spot_mistake",
   "subject": "all",
   "group": "Working",
   "chip": {
    "icon": "fa-magnifying-glass",
    "label": "Spot the mistake"
   },
   "use_when": "A classic error: a full solution with one wrong line to find.",
   "shape": "{title?, problem, lines: [], wrong, why, fix}",
   "prompt": [
    "- spot_mistake: a full solution with ONE classic error for the student to find.",
    "  {\"title\": \"...\", \"problem\": \"...\", \"lines\": [\"...\", \"...\", \"...\"], \"wrong\": <index of the wrong line>, \"why\": \"...\", \"fix\": \"...\"}",
    "  3-6 lines. The error must be the one the source (or its trap) warns about; every other line correct."
   ]
  },
  {
   "type": "equation",
   "subject": "chemistry",
   "group": "Chemistry",
   "chip": {
    "icon": "fa-scale-balanced",
    "label": "Balance it"
   },
   "use_when": "Any chemical equation to balance (code finds the coefficients and walks through inspection).",
   "shape": "{equation: \"C3H8 + O2 -> CO2 + H2O\", title?, order?}",
   "prompt": [
    "- equation: a chemical equation to balance. Code finds the coefficients, counts atoms per side and walks the student",
    "  through balancing by inspection; it also has a \"try it yourself\" mode.",
    "  {\"title\": \"...\", \"equation\": \"C3H8(g) + O2(g) -> CO2(g) + H2O(l)\"}",
    "  Plain formulas (not $...$): Ca(OH)2, CuSO4.5H2O, charges as SO4^2- or Fe^3+, states (g) (l) (s) (aq). Leave the",
    "  coefficients out (code finds them) or write the book's; written coefficients must balance. For equations the",
    "  source balances or asks to balance."
   ]
  },
  {
   "type": "reaction_particles",
   "subject": "chemistry",
   "group": "Chemistry",
   "chip": {
    "icon": "fa-circle-nodes",
    "label": "See the atoms"
   },
   "use_when": "Show atoms regrouping in a reaction: conservation of atoms and mass.",
   "shape": "{equation, title?}",
   "prompt": [
    "- reaction_particles: the reactant molecules break up and their atoms regroup into the products; the atom tally never",
    "  changes (conservation of atoms and mass). {\"title\": \"...\", \"equation\": \"CH4 + O2 -> CO2 + H2O\"}",
    "  Small molecules only (code refuses more than 60 atoms). Where the source states that atoms are rearranged or that",
    "  a balanced equation has equal atoms on both sides."
   ]
  },
  {
   "type": "formula_mass",
   "subject": "chemistry",
   "group": "Chemistry",
   "chip": {
    "icon": "fa-weight-hanging",
    "label": "Break down the mass"
   },
   "use_when": "Molecular/molar mass and mass per cent of a formula.",
   "shape": "{formula, masses?, unit?: \"u\" | \"g mol^-1\", title?}",
   "prompt": [
    "- formula_mass: a formula split into atoms × atomic mass, giving the molecular/molar mass and each element's mass per cent.",
    "  {\"title\": \"...\", \"formula\": \"C2H5OH\", \"unit\": \"u\" | \"g mol^-1\", \"masses\": {\"C\": 12.01, \"H\": 1.008, \"O\": 16.00}}",
    "  masses: the atomic masses the source uses in that calculation (code has NCERT values otherwise)."
   ]
  },
  {
   "type": "empirical",
   "subject": "chemistry",
   "group": "Chemistry",
   "chip": {
    "icon": "fa-table-cells",
    "label": "Find the formula"
   },
   "use_when": "Empirical (and molecular) formula from mass per cent.",
   "shape": "{composition: [{el, percent}], molar_mass?, masses?, title?}",
   "prompt": [
    "- empirical: mass per cent → grams in 100 g → moles → ÷ smallest → whole numbers → empirical formula (→ molecular",
    "  formula with molar_mass). Shows the \"dividing percentages\" mistake too.",
    "  {\"title\": \"...\", \"composition\": [{\"el\": \"C\", \"percent\": 24.27}], \"molar_mass\": 98.96, \"masses\": {...}, \"expect\": \"C2H4Cl2\"}",
    "  expect: the formula the source gets (code checks it)."
   ]
  },
  {
   "type": "mole_bridge",
   "subject": "chemistry",
   "group": "Chemistry",
   "chip": {
    "icon": "fa-route",
    "label": "Follow the moles"
   },
   "use_when": "Stoichiometry: amount of one substance to another through moles.",
   "shape": "{equation, given: {formula, amount, unit}, find: {formula, unit}, masses?, title?}",
   "prompt": [
    "- mole_bridge: stoichiometry as a route through moles: given amount → moles → mole ratio from the equation → moles →",
    "  wanted amount. Code computes every number; the student can change the starting amount.",
    "  {\"title\": \"...\", \"equation\": \"CH4 + 2O2 -> CO2 + 2H2O\", \"given\": {\"formula\": \"CH4\", \"amount\": 16, \"unit\": \"g\"},",
    "   \"find\": {\"formula\": \"H2O\", \"unit\": \"g\"}, \"masses\": {\"C\": 12, \"H\": 1, \"O\": 16}}",
    "  units: g, mol, particles, L (gas at STP, 22.7 L mol^-1). masses: as the source's problem rounds them; a whole",
    "  formula may be given (\"NH3\": 17.0)."
   ]
  },
  {
   "type": "limiting",
   "subject": "chemistry",
   "group": "Chemistry",
   "chip": {
    "icon": "fa-hourglass-half",
    "label": "Which runs out first?"
   },
   "use_when": "Two reactant amounts: which runs out, product formed, excess left.",
   "shape": "{equation, amounts: [{formula, amount, unit}], masses?, title?}",
   "prompt": [
    "- limiting: which reactant runs out first, how much product forms and how much of the other is left.",
    "  {\"title\": \"...\", \"equation\": \"N2 + 3H2 -> 2NH3\", \"amounts\": [{\"formula\": \"N2\", \"amount\": 50.0, \"unit\": \"kg\"},",
    "   {\"formula\": \"H2\", \"amount\": 10.0, \"unit\": \"kg\"}], \"masses\": {...}}",
    "  units: g, kg, mol, molecules (small whole numbers also draw the molecules), particles, L."
   ]
  },
  {
   "type": "electron_fill",
   "subject": "chemistry",
   "group": "Chemistry",
   "chip": {
    "icon": "fa-atom",
    "label": "Fill the electrons"
   },
   "use_when": "Electronic configuration built one electron at a time (Aufbau, Pauli, Hund, exceptions).",
   "shape": "{element, core?, title?}",
   "prompt": [
    "- electron_fill: electronic configuration built one electron at a time, each step labelled Aufbau, Pauli or Hund;",
    "  exceptions (Cr, Cu, ...) then show the real configuration and why. {\"title\": \"...\", \"element\": \"Cr\", \"core\": true}",
    "  core: start from the noble-gas core (default for Z > 20)."
   ]
  }
 ]
};
