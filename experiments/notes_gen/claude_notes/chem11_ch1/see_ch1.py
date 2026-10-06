"""
"See it" explainers for Chemistry 11 Ch 1 (Claude, Oct 6 2026): Phase 1 tools word_roots, timeline, part_whole, sort.

    python experiments/notes_gen/claude_notes/chem11_ch1/see_ch1.py

Each entry is attached to the block it explains (block.see); running again replaces the block's explainers.
Numbers and dates are the book's. Two things go beyond it, marked: "a- = not, tomos = cut" for atom (the book gives
only 'a-tomio' = indivisible) and the 2019 kilogram (outside_source), matching the §1.4 note.
"""

import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))))
D = os.path.join(ROOT, "frontend", "notes", "data", "chapters", "63b0bfb0-3056-4f6a-99e3-8899694055ee")

LAWS = [
    {"year": 1789, "label": "Lavoisier: law of conservation of mass", "detail": "Careful combustion experiments with exact masses of reactants and products."},
    {"year": 1803, "label": "Dalton: law of multiple proportions", "detail": "Hydrogen and oxygen form water and hydrogen peroxide; oxygen masses $16:32=1:2$."},
    {"year": 1808, "label": "Gay-Lussac: law of gaseous volumes", "detail": "$100\\ \\mathrm{mL}$ hydrogen + $50\\ \\mathrm{mL}$ oxygen → $100\\ \\mathrm{mL}$ water vapour."},
    {"year": 1808, "label": "Dalton: *A New System of Chemical Philosophy* (atomic theory)", "detail": "Explained the laws of chemical combination, but not the gaseous volumes."},
    {"year": 1811, "label": "Avogadro's law", "detail": "Equal volumes of gases at the same temperature and pressure hold equal numbers of molecules."},
    {"year": 1860, "label": "Karlsruhe conference: Cannizzaro revives Avogadro's work", "detail": "The first international conference on chemistry, about 50 years after Avogadro."},
]

SEE = {
    "1.1": {
        "indian-chemistry-overview": [{"type": "timeline", "data": {"title": "Chemistry in ancient India", "events": [
            {"year": -1000, "label": "*Atharvaveda* mentions dyes (turmeric, madder, lac)"},
            {"year": -1000, "to": -900, "label": "Glass objects at Maski, South India"},
            {"year": -1000, "to": -400, "label": "*Rigveda*: leather tanning and cotton dyeing"},
            {"year": -1000, "to": -200, "label": "Glass at Hastinapur and Taxila, North India"},
            {"year": -600, "label": "Acharya Kanda born; later proposes *Paramāṇu*", "detail": "About 2500 years before Dalton's atomic theory."},
            {"year": 501, "to": 600, "when": "6th century CE", "approx": True, "label": "Varāhmihir's *Brihat Samhita*", "detail": "Glutinous material for walls and roofs; perfumes, cosmetics and hair dyes."},
            {"year": 800, "label": "*Rsarnavam*: furnaces, crucibles, metals identified by flame colour"},
            {"year": 1300, "to": 1600, "label": "Alchemy and Iatrochemistry"},
        ]}}],
    },
    "1.2": {
        "element-compound-table": [{"type": "sort", "label": "Try sorting: element, compound or mixture", "data": {
            "prompt": "Put each substance in its group.",
            "bins": [{"id": "element", "label": "Element"}, {"id": "compound", "label": "Compound"}, {"id": "mixture", "label": "Mixture"}],
            "items": [
                {"text": "Copper", "bin": "element", "why": "Copper has only one type of atom: an element."},
                {"text": "Silver", "bin": "element", "why": "Silver has only one type of atom: an element."},
                {"text": "Oxygen gas", "bin": "element", "why": "Its molecules are two O atoms of the same type: an element."},
                {"text": "Water", "bin": "compound", "why": "Water has H and O atoms combined in a fixed ratio: a compound."},
                {"text": "Carbon dioxide", "bin": "compound", "why": "C and O combined in a fixed ratio: a compound."},
                {"text": "Glucose", "bin": "compound", "why": "C, H and O in a fixed ratio; it cannot be separated physically: a compound."},
                {"text": "Air", "bin": "mixture", "why": "Air has several pure substances in a variable ratio: a mixture."},
                {"text": "Sugar solution", "bin": "mixture", "why": "Sugar and water in any ratio: a (homogeneous) mixture."},
                {"text": "Tea", "bin": "mixture", "why": "Tea contains several pure substances in any ratio: a mixture."},
            ]}}],
        "mixture-types": [{"type": "sort", "label": "Try sorting: homogeneous or heterogeneous", "data": {
            "prompt": "Is the composition uniform throughout?",
            "bins": [{"id": "homo", "label": "Homogeneous"}, {"id": "hetero", "label": "Heterogeneous"}],
            "items": [
                {"text": "Sugar solution", "bin": "homo", "why": "Sugar spreads uniformly through the water."},
                {"text": "Air", "bin": "homo", "why": "Its gases are uniformly mixed."},
                {"text": "Salt and sugar", "bin": "hetero", "why": "The two kinds of crystal stay separate; the composition is not uniform."},
                {"text": "Grains and pulses with dirt and stone pieces", "bin": "hetero", "why": "The components are visible and unevenly spread."},
            ]}}],
    },
    "1.3": {
        "property-examples": [{"type": "sort", "label": "Try sorting: physical or chemical", "data": {
            "prompt": "Does observing it need a chemical change?",
            "bins": [{"id": "phys", "label": "Physical property"}, {"id": "chem", "label": "Chemical property"}],
            "items": [
                {"text": "Colour", "bin": "phys", "why": "Seen without changing the substance."},
                {"text": "Odour", "bin": "phys", "why": "Smelt without changing the substance."},
                {"text": "Melting point", "bin": "phys", "why": "Melting does not change composition."},
                {"text": "Boiling point", "bin": "phys", "why": "Boiling does not change composition."},
                {"text": "Density", "bin": "phys", "why": "Mass and volume are measured without a chemical change."},
                {"text": "Combustibility", "bin": "chem", "why": "Burning is a chemical change."},
                {"text": "Reactivity with acids", "bin": "chem", "why": "It is seen only by letting a reaction happen."},
                {"text": "Acidity", "bin": "chem", "why": "Shown through characteristic reactions."},
                {"text": "Basicity", "bin": "chem", "why": "Shown through characteristic reactions."},
            ]}}],
        "si-base-units": [{"type": "sort", "label": "Try sorting: base or derived", "data": {
            "prompt": "Is it one of the seven SI base quantities?",
            "bins": [{"id": "base", "label": "Base quantity"}, {"id": "derived", "label": "Derived quantity"}],
            "items": [
                {"text": "Length", "bin": "base", "why": "One of the seven base quantities (metre)."},
                {"text": "Mass", "bin": "base", "why": "One of the seven base quantities (kilogram)."},
                {"text": "Amount of substance", "bin": "base", "why": "One of the seven base quantities (mole)."},
                {"text": "Thermodynamic temperature", "bin": "base", "why": "One of the seven base quantities (kelvin)."},
                {"text": "Luminous intensity", "bin": "base", "why": "One of the seven base quantities (candela)."},
                {"text": "Speed", "bin": "derived", "why": "Length ÷ time: derived."},
                {"text": "Volume", "bin": "derived", "why": "Length cubed: derived."},
                {"text": "Density", "bin": "derived", "why": "Mass ÷ volume: derived."},
            ]}}],
    },
    "1.4": {
        "metre-standard": [{"type": "timeline", "data": {"title": "How the standards changed", "events": [
            {"year": 1889, "label": "Kilogram: a Pt-Ir cylinder at Sèvres", "detail": "Chosen because Pt-Ir resists chemical attack, so its mass stays constant."},
            {"year": 1960, "label": "Metre: $1.65076373\\times10^6$ wavelengths of krypton laser light"},
            {"year": 1983, "label": "Metre: the path of light in vacuum in $1/299\\,792\\,458$ s"},
            {"year": 2019, "outside_source": True, "label": "Kilogram: redefined through the Planck constant", "detail": "As in the SI table of Section 1.3."},
        ]}}],
        "sig-figure-rules": [{"type": "sort", "label": "Try sorting: count the significant figures", "data": {
            "prompt": "How many significant figures?",
            "bins": [{"id": "1", "label": "1"}, {"id": "2", "label": "2"}, {"id": "3", "label": "3"}, {"id": "4", "label": "4"}],
            "items": [
                {"text": "$0.03$", "bin": "1", "why": "Zeros before the first non-zero digit only place the decimal point."},
                {"text": "$100$", "bin": "1", "why": "Terminal zeros without a decimal point are not significant."},
                {"text": "$0.0052$", "bin": "2", "why": "Leading zeros do not count: 5 and 2."},
                {"text": "$0.25$", "bin": "2", "why": "Two non-zero digits."},
                {"text": "$285$", "bin": "3", "why": "All non-zero digits are significant."},
                {"text": "$0.200$", "bin": "3", "why": "Zeros right of the decimal point after a digit are significant."},
                {"text": "$100.$", "bin": "3", "why": "The decimal point makes the terminal zeros significant."},
                {"text": "$4.01\\times10^2$", "bin": "3", "why": "Every digit of the digit term counts; the zero between digits too."},
                {"text": "$2.005$", "bin": "4", "why": "Zeros between non-zero digits are significant."},
                {"text": "$100.0$", "bin": "4", "why": "Terminal zeros after the decimal point are significant."},
                {"text": "$8.256\\times10^{-3}$", "bin": "4", "why": "All four digits of the digit term count."},
            ]}}],
    },
    "1.5": {
        "chemical-combination-opening": [{"type": "timeline", "data": {"title": "The laws in order", "events": LAWS}}],
        "cupric-carbonate-table": [{"type": "part_whole", "data": {
            "title": "Cupric carbonate, % by mass", "unit": "%",
            "bars": [{"label": "Natural sample", "parts": [{"label": "Copper", "value": 51.35}, {"label": "Carbon", "value": 9.74}, {"label": "Oxygen", "value": 38.91}]},
                     {"label": "Synthetic sample", "parts": [{"label": "Copper", "value": 51.35}, {"label": "Carbon", "value": 9.74}, {"label": "Oxygen", "value": 38.91}]}],
            "note": "Identical bars from different sources: a given compound has a fixed composition by mass."}}],
        "water-peroxide-example": [{"type": "part_whole", "data": {
            "title": "Masses that combine", "unit": "g", "compare": "Oxygen",
            "bars": [{"label": "Water", "parts": [{"label": "Hydrogen", "value": 2}, {"label": "Oxygen", "value": 16}]},
                     {"label": "Hydrogen peroxide", "parts": [{"label": "Hydrogen", "value": 2}, {"label": "Oxygen", "value": 32}]}],
            "note": "Hydrogen is the same, $2\\ \\mathrm{g}$, in both, so only the oxygen masses are compared."}}],
    },
    "1.6": {
        "atomic-idea-history": [
            {"type": "word_roots", "data": {"word": "atom", "parts": [
                {"piece": "a", "root": "a-", "lang": "Greek", "meaning": "not"},
                {"piece": "tom", "root": "tomos", "lang": "Greek", "meaning": "cut"}],
                "gloss": "Democritus' ‘a-tomio’: what cannot be cut further, indivisible."}},
            # focus = index of Dalton's theory (this section): Kanda, Democritus, then the laws of §1.5
            {"type": "timeline", "data": {"title": "From an idea to a theory", "focus": 5, "events": [
                {"year": -600, "label": "Kanda (born 600 BCE): indivisible *Paramāṇu*"},
                {"year": -460, "to": -370, "label": "Democritus: matter of indivisible ‘a-tomio’"},
                *[{**e, "from": "1.5"} for e in LAWS[:5]]]}},
        ],
    },
    "1.7": {
        "carbon-isotopes-table": [{"type": "part_whole", "data": {
            "title": "Natural carbon, % of atoms", "unit": "%",
            "bars": [{"label": "Natural carbon", "parts": [{"label": "carbon-12", "value": 98.892}, {"label": "carbon-13", "value": 1.108},
                                                          {"label": "carbon-14", "value": 2e-10}]}],
            "note": "Carbon-12 is almost all of it, so the average atomic mass, $12.011\\ \\mathrm{u}$, sits just above 12."}}],
        "formula-vs-molecular-mass": [{"type": "sort", "label": "Try sorting: molecular or formula mass", "data": {
            "prompt": "Which mass does the substance have?",
            "bins": [{"id": "mol", "label": "Molecular mass"}, {"id": "form", "label": "Formula mass"}],
            "items": [
                {"text": "Methane, $CH_4$", "bin": "mol", "why": "Methane consists of discrete molecules."},
                {"text": "Water, $H_2O$", "bin": "mol", "why": "Water consists of discrete molecules."},
                {"text": "Glucose, $C_6H_{12}O_6$", "bin": "mol", "why": "Glucose consists of discrete molecules."},
                {"text": "Solid sodium chloride, $NaCl$", "bin": "form", "why": "Its solid is a 3D arrangement of ions, with no discrete NaCl molecules."},
            ]}}],
    },
    "1.9": {
        "water-percent": [{"type": "part_whole", "data": {
            "title": "Mass per cent of each element", "unit": "%",
            "bars": [{"label": "Water, $H_2O$", "parts": [{"label": "Hydrogen", "value": 11.19}, {"label": "Oxygen", "value": 88.81}]},
                     {"label": "Ethanol, $C_2H_5OH$", "parts": [{"label": "Carbon", "value": 52.14}, {"label": "Hydrogen", "value": 13.13}, {"label": "Oxygen", "value": 34.73}]}],
            "note": "Water has 2 H atoms to 1 O atom, yet hydrogen is only about 11% of its mass: each O atom is 16 times heavier."}}],
        "moles-trap": [{"type": "part_whole", "data": {
            "title": "Problem 1.2: by mass vs by atoms", "unit": "%",
            "bars": [{"label": "% by mass", "parts": [{"label": "H", "value": 4.07}, {"label": "C", "value": 24.27}, {"label": "Cl", "value": 71.65}]},
                     {"label": "% of atoms ($CH_2Cl$)", "parts": [{"label": "H", "value": 50}, {"label": "C", "value": 25}, {"label": "Cl", "value": 25}]}],
            "note": "Hydrogen is 4% of the mass but half of the atoms. Mass per cent must be turned into moles before finding a formula."}}],
    },
    "1.10": {
        "stoichiometry-word-origin": [{"type": "word_roots", "data": {"word": "stoichiometry", "parts": [
            {"piece": "stoichio", "root": "stoicheion", "lang": "Greek", "meaning": "element"},
            {"piece": "metry", "root": "metron", "lang": "Greek", "meaning": "measure"}],
            "gloss": "Stoichiometry: measuring the elements and substances that take part in a reaction."}}],
        "methane-meaning": [{"type": "part_whole", "data": {
            "title": "Masses in $CH_4+2O_2\\rightarrow CO_2+2H_2O$", "unit": "g",
            "bars": [{"label": "Reactants", "parts": [{"label": "Methane", "value": 16}, {"label": "Oxygen", "value": 64}]},
                     {"label": "Products", "parts": [{"label": "Carbon dioxide", "value": 44}, {"label": "Water", "value": 36}]}],
            "note": "Both bars are $80\\ \\mathrm{g}$: the balanced equation conserves mass."}}],
        "mass-percent-problem": [{"type": "part_whole", "data": {
            "title": "Problem 1.6: the solution", "unit": "g",
            "bars": [{"label": "Solution", "parts": [{"label": "A (solute)", "value": 2}, {"label": "Water (solvent)", "value": 18}]}],
            "note": "$2\\ \\mathrm{g}$ of $20\\ \\mathrm{g}$ is $10\\%$: mass per cent divides by the solution, not by the water."}}],
    },
}


# Phase 3 tools (step_through, unit_chain, scale, compare, mnemonic), added to the blocks above or to new ones.
# The mnemonic phrase is invented (a memory aid, as hooks are); every fact in it is the book's.
PHASE3 = {
    "1.2": {
        "classification-trap": [{"type": "compare", "data": {"a": "mixture", "b": "compound", "only_a": [
            "Components in any ratio", "Separated by physical methods (filtration, distillation…)", "Components keep their own properties"],
            "both": ["Contain more than one kind of particle or atom", "Made from two or more elements or substances"],
            "only_b": ["Atoms of different elements in a fixed ratio", "Separated only by chemical methods",
                       "Properties differ from those of its elements (water vs hydrogen and oxygen)"]}}],
    },
    "1.3": {
        "si-base-units": [{"type": "mnemonic", "label": "Memory aid: the seven base quantities", "data": {
            "title": "Seven SI base quantities, in the table's order", "items": [
                {"word": "Lazy", "stands_for": "Length: metre ($\\mathrm{m}$)"},
                {"word": "Monkeys", "stands_for": "Mass: kilogram ($\\mathrm{kg}$)"},
                {"word": "Take", "stands_for": "Time: second ($\\mathrm{s}$)"},
                {"word": "Coconuts", "stands_for": "Current (electric): ampere ($\\mathrm{A}$)"},
                {"word": "To", "stands_for": "Temperature (thermodynamic): kelvin ($\\mathrm{K}$)"},
                {"word": "Ancient", "stands_for": "Amount of substance: mole ($\\mathrm{mol}$)"},
                {"word": "Lands", "stands_for": "Luminous intensity: candela ($\\mathrm{cd}$)"}]}}],
        "si-prefixes": [{"type": "scale", "label": "See the scale: lengths with prefixes", "data": {
            "title": "One unit of each, in metres", "unit": "m", "items": [
                {"label": "1 nanometre (nm)", "value": 1e-9}, {"label": "1 micrometre (µm)", "value": 1e-6},
                {"label": "1 millimetre (mm)", "value": 1e-3}, {"label": "1 centimetre (cm)", "value": 1e-2},
                {"label": "1 metre (m)", "value": 1}, {"label": "1 kilometre (km)", "value": 1e3}]}}],
    },
    "1.4": {
        "inch-conversion": [{"type": "unit_chain", "data": {"start": {"value": 3, "unit": "in"},
            "factors": [{"num": {"value": 2.54, "unit": "cm"}, "den": {"value": 1, "unit": "in"}}], "result": {"value": 7.62, "unit": "cm"}}}],
        "volume-conversion": [{"type": "unit_chain", "data": {"start": {"value": 2, "unit": "L"},
            "factors": [{"num": {"value": 1000, "unit": "cm^3"}, "den": {"value": 1, "unit": "L"}},
                        {"num": {"value": 1, "unit": "m^3"}, "den": {"value": 1000000, "unit": "cm^3"}}],
            "result": {"value": 0.002, "unit": "m^3"}}}],
        "time-conversion": [{"type": "unit_chain", "data": {"start": {"value": 2, "unit": "day"},
            "factors": [{"num": {"value": 24, "unit": "h"}, "den": {"value": 1, "unit": "day"}},
                        {"num": {"value": 60, "unit": "min"}, "den": {"value": 1, "unit": "h"}},
                        {"num": {"value": 60, "unit": "s"}, "den": {"value": 1, "unit": "min"}}],
            "result": {"value": 172800, "unit": "s"}}}],
    },
    "1.8": {
        "why-mole-needed": [{"type": "scale", "label": "See the scale: counting units", "data": {
            "title": "How many items one unit counts", "items": [
                {"label": "1 dozen", "value": 12}, {"label": "1 score", "value": 20}, {"label": "1 gross", "value": 144},
                {"label": "1 mole", "value": 6.022e23, "note": "the counting unit for atoms and molecules"}]}}],
    },
    "1.10": {
        "propane-steps": [{"type": "step_through", "data": {"title": "Balancing the combustion of propane", "steps": [
            {"show": "$C_3H_8+O_2\\rightarrow CO_2+H_2O$", "say": "Write the correct formulas. Not balanced: 3 C on the left, 1 on the right."},
            {"show": "$C_3H_8+O_2\\rightarrow 3CO_2+H_2O$", "say": "Balance C: the 3 C atoms of propane need $3CO_2$."},
            {"show": "$C_3H_8+O_2\\rightarrow 3CO_2+4H_2O$", "say": "Balance H: 8 H atoms need $4H_2O$ (2 H in each)."},
            {"show": "$C_3H_8+5O_2\\rightarrow 3CO_2+4H_2O$", "say": "Balance O last: the right has $3\\times2+4\\times1=10$ O atoms, so $5O_2$."}],
            "result": "Check: 3 C, 8 H and 10 O on each side. Only coefficients changed, never a formula."}}],
    },
}


# Phase 4 (Oct 7): chemistry tools that compute from formulas (explainers-chem.js) and the learning tools
# (explainers-learn.js). Masses are the ones each worked problem uses, so the tools print the book's numbers.
BOOK_112 = {"H": 1.008, "C": 12.01, "Cl": 35.453}
PHASE4 = {
    "1.7": {
        "glucose-problem": [{"type": "formula_mass", "data": {"title": "Problem 1.1: glucose, atom by atom", "formula": "C6H12O6",
                                                              "unit": "u", "masses": {"C": 12.011, "H": 1.008, "O": 16.00}, "expect": 180.162}}],
        "subscript-trap": [{"type": "spot_mistake", "data": {"title": "Molecular mass of water", "problem": "Find the molecular mass of $H_2O$ (H = $1.008\\ \\mathrm{u}$, O = $16.00\\ \\mathrm{u}$).",
            "lines": ["$H_2O$ has hydrogen and oxygen.", "Molecular mass $= 1.008 + 2(16.00)$", "$= 33.008\\ \\mathrm{u}$"],
            "wrong": 1, "why": "The subscript 2 belongs to H, the element just before it; oxygen has no subscript, so there is one O atom.",
            "fix": "$2(1.008) + 16.00 = 18.016\\ \\mathrm{u}$"}}],
    },
    "1.8": {
        "molar-mass-examples": [{"type": "faded", "label": "Try the next step: grams to moles", "data": {
            "title": "How many moles are in 36.04 g of water?", "problem": "Find the amount of water, in moles, in $36.04\\ \\mathrm{g}$ of $H_2O$.",
            "steps": [
                {"show": "$n = \\dfrac{\\text{mass}}{\\text{molar mass}}$", "say": "The molar mass is the mass of one mole, so dividing by it counts the moles."},
                {"show": "$M(H_2O) = 2(1.008) + 16.00 = 18.02\\ \\mathrm{g\\ mol^{-1}}$", "say": "Molar mass in grams = molecular mass in u.",
                 "ask": {"prompt": "What is the molar mass of water?", "choices": ["$17.01\\ \\mathrm{g\\ mol^{-1}}$", "$18.02\\ \\mathrm{g\\ mol^{-1}}$", "$34.02\\ \\mathrm{g\\ mol^{-1}}$"],
                         "answer": 1, "why": ["That counts one H atom; water has two.", "", "That counts two O atoms; water has one."]}},
                {"show": "$n = \\dfrac{36.04\\ \\mathrm{g}}{18.02\\ \\mathrm{g\\ mol^{-1}}} = 2.000\\ \\mathrm{mol}$", "say": "Grams cancel and mol is left.",
                 "ask": {"prompt": "Now finish it: how many moles?", "choices": ["$649.4\\ \\mathrm{mol}$", "$0.5000\\ \\mathrm{mol}$", "$2.000\\ \\mathrm{mol}$"],
                         "answer": 2, "why": ["That multiplies; divide the mass by the molar mass.", "That divides the wrong way round (molar mass ÷ mass).", ""]}}],
            "result": "$36.04\\ \\mathrm{g}$ of water is $2.000\\ \\mathrm{mol}$, that is $2\\times6.022\\times10^{23}$ molecules."}}],
    },
    "1.9": {
        "water-percent": [{"type": "formula_mass", "label": "Break down the mass: ethanol", "data": {"title": "Ethanol: where its mass per cent comes from",
                                                        "formula": "C2H5OH", "masses": {"C": 12.01, "H": 1.008, "O": 16.00}}}],
        "problem-1-2": [{"type": "empirical", "data": {"title": "Problem 1.2, column by column",
            "composition": [{"el": "C", "percent": 24.27}, {"el": "H", "percent": 4.07}, {"el": "Cl", "percent": 71.65}],
            "molar_mass": 98.96, "masses": BOOK_112, "expect": "C2H4Cl2"}}],
        "moles-trap": [{"type": "spot_mistake", "data": {"title": "Problem 1.2 done the wrong way", "problem": "4.07% H, 24.27% C and 71.65% Cl: find the empirical formula.",
            "lines": ["Take 100 g: H 4.07 g, C 24.27 g, Cl 71.65 g.", "Divide each by the smallest, 4.07: H 1, C 5.96, Cl 17.6.",
                      "Round: H 1, C 6, Cl 18, so the formula is $C_6HCl_{18}$."],
            "wrong": 1, "why": "Masses were divided, not moles. A formula counts atoms, and one Cl atom is about 35 times heavier than one H atom.",
            "fix": "Moles first: H $4.07/1.008=4.04$, C $24.27/12.01=2.021$, Cl $71.65/35.453=2.021$; ÷ 2.021 gives $CH_2Cl$."}}],
    },
    "1.10": {
        "balance-def": [{"type": "reaction_particles", "data": {"title": "Burning methane at the level of atoms", "equation": "CH4 + 2O2 -> CO2 + 2H2O"}}],
        "balance-examples": [{"type": "equation", "data": {"title": "The book's unbalanced example", "equation": "P4(s) + O2(g) -> P4O10(s)"}}],
        "methane-water-problem": [{"type": "mole_bridge", "data": {"title": "Problem 1.3 as a route through moles", "equation": "CH4 + 2O2 -> CO2 + 2H2O",
            "given": {"formula": "CH4", "amount": 16, "unit": "g"}, "find": {"formula": "H2O", "unit": "g"}, "masses": {"C": 12, "H": 1, "O": 16}}}],
        "methane-carbon-dioxide": [{"type": "mole_bridge", "data": {"title": "Problem 1.4 as a route through moles", "equation": "CH4 + 2O2 -> CO2 + 2H2O",
            "given": {"formula": "CO2", "amount": 22, "unit": "g"}, "find": {"formula": "CH4", "unit": "mol"}, "masses": {"C": 12, "H": 1, "O": 16}}}],
        "limiting-idea": [{"type": "limiting", "label": "Which runs out first? (molecules)", "data": {"title": "5 $N_2$ molecules meet 9 $H_2$ molecules",
            "equation": "N2 + 3H2 -> 2NH3", "amounts": [{"formula": "N2", "amount": 5, "unit": "molecules"}, {"formula": "H2", "amount": 9, "unit": "molecules"}]}}],
        "ammonia-problem": [{"type": "limiting", "data": {"title": "Problem 1.5", "equation": "N2 + 3H2 -> 2NH3",
            "amounts": [{"formula": "N2", "amount": 50.0, "unit": "kg"}, {"formula": "H2", "amount": 10.0, "unit": "kg"}],
            "masses": {"N2": 28.0, "H2": 2.016, "NH3": 17.0}}}],
    },
}
# the propane step_through is replaced by the equation tool, which shows the same steps and lets the student try
PHASE3["1.10"]["propane-steps"] = [{"type": "equation", "data": {"title": "Balancing the combustion of propane", "equation": "C3H8(g) + O2(g) -> CO2(g) + H2O(l)"}}]


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    sys.path.insert(0, os.path.join(ROOT, "experiments", "notes_gen"))
    import notes_core as core
    merged = {n: {b: list(v) for b, v in blocks.items()} for n, blocks in SEE.items()}
    for n, blocks in list(PHASE3.items()) + list(PHASE4.items()):
        for b, v in blocks.items():
            merged.setdefault(n, {}).setdefault(b, []).extend(v)
    for num, by_block in merged.items():
        p = os.path.join(D, f"{num}.note.json")
        n = json.load(open(p, encoding="utf-8"))
        found = set()
        for _, b in core._blocks(n):
            b.pop("see", None)
            if b.get("id") in by_block:
                b["see"] = by_block[b["id"]]
                found.add(b["id"])
        missing = set(by_block) - found
        if missing:
            raise SystemExit(f"§{num}: no block {sorted(missing)}")
        probs = core.see_problems(n) + [q for q in core.math_problems(n) if ".see." in q]
        with open(p, "w", encoding="utf-8") as fh:
            json.dump(n, fh, ensure_ascii=False, indent=1)
        print(f"§{num}: {sum(len(v) for v in by_block.values())} explainers", *(f"\n   {q[:160]}" for q in probs))


if __name__ == "__main__":
    main()
