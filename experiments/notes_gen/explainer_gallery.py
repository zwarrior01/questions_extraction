"""
Builds frontend/notes/data/explainer_gallery.json for explainers.html, the "See it" tool gallery (Claude, Oct 7 2026).

Each tool gets a short card: what it is for, the data a model writes, and examples. Tools already used in the notes
show real examples taken from the published chapters; new tools show sample data (marked "sample"), including data
for chapters not written yet, so every tool can be tried before a chapter needs it. Every example is checked with
notes_core.see_problems first, so the gallery shows only data the pipeline would accept.

    python experiments/notes_gen/explainer_gallery.py
"""

import glob
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import notes_core  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(HERE))
CHAPTERS = os.path.join(ROOT, "frontend", "notes", "data", "chapters")
OUT = os.path.join(ROOT, "frontend", "notes", "data", "explainer_gallery.json")
NAMES = {"63b0bfb0": "Chemistry 11 Ch 1", "3a660f57": "Chemistry 11 Ch 2", "70e43fcc": "Physics 11 Ch 4", "1d2be7d4": "Biology 11 Ch 2"}

TOOLS = [
    # (type, group, subjects, use when, data shape)
    ("word_roots", "Words and ideas", "all", "A term is built from Greek/Latin roots the book names.", "{word, parts: [{piece, root, lang, meaning}], gloss}"),
    ("timeline", "Words and ideas", "all", "A section tells a history: who found what, when.", "{title?, events: [{year, to?, when?, label, detail?}], focus?}"),
    ("compare", "Words and ideas", "all", "Two things are easily confused: what is only A, shared, only B.", "{a, b, only_a: [], both: [], only_b: []}"),
    ("sort", "Words and ideas", "all", "Examples belong to groups the book defines (practice by sorting).", "{prompt, bins: [{id, label}], items: [{text, bin, why?}]}"),
    ("mnemonic", "Words and ideas", "all", "A list must be remembered in order.", "{title?, phrase?, items: [{word, stands_for}]}"),
    ("part_whole", "Numbers", "all", "Parts make up a whole, or the same part compares across wholes.", "{title?, unit, bars: [{label, parts: [{label, value}]}], compare?, note?}"),
    ("scale", "Numbers", "all", "Quantities span many powers of ten.", "{title?, unit?, items: [{label, value, note?}]}"),
    ("unit_chain", "Numbers", "all", "A unit conversion by conversion factors (code checks each factor is 1, the units cancel and the arithmetic).", "{start: {value, unit}, factors: [{num, den}], result: {value, unit}}"),
    ("step_through", "Working", "all", "A procedure or derivation, one step at a time.", "{title?, steps: [{show, say}], result?}"),
    ("faded", "Working", "all", "A worked example where the student chooses later steps before they are shown.", "{title?, problem, steps: [{show, say, ask?: {prompt?, choices, answer, why?}}], result?}"),
    ("spot_mistake", "Working", "all", "A classic error: a full solution with one wrong line to find.", "{title?, problem, lines: [], wrong, why, fix}"),
    ("equation", "Chemistry", "chemistry", "Any chemical equation to balance (code finds the coefficients and walks through inspection).", "{equation: \"C3H8 + O2 -> CO2 + H2O\", title?, order?}"),
    ("reaction_particles", "Chemistry", "chemistry", "Show atoms regrouping in a reaction: conservation of atoms and mass.", "{equation, title?}"),
    ("formula_mass", "Chemistry", "chemistry", "Molecular/molar mass and mass per cent of a formula.", "{formula, masses?, unit?: \"u\" | \"g mol^-1\", title?}"),
    ("empirical", "Chemistry", "chemistry", "Empirical (and molecular) formula from mass per cent.", "{composition: [{el, percent}], molar_mass?, masses?, title?}"),
    ("mole_bridge", "Chemistry", "chemistry", "Stoichiometry: amount of one substance to another through moles.", "{equation, given: {formula, amount, unit}, find: {formula, unit}, masses?, title?}"),
    ("limiting", "Chemistry", "chemistry", "Two reactant amounts: which runs out, product formed, excess left.", "{equation, amounts: [{formula, amount, unit}], masses?, title?}"),
    ("electron_fill", "Chemistry", "chemistry", "Electronic configuration built one electron at a time (Aufbau, Pauli, Hund, exceptions).", "{element, core?, title?}"),
]

# sample data for tools not yet in the notes (and extra cases for later chapters); "for" says where each belongs
SAMPLES = {
    "equation": [
        {"for": "Ch 1 §1.10 (book example)", "data": {"title": "Combustion of propane", "equation": "C3H8(g) + O2(g) -> CO2(g) + H2O(l)"}},
        {"for": "Ch 1 (a fraction appears)", "data": {"title": "Combustion of ethane", "equation": "C2H6 + O2 -> CO2 + H2O"}},
        {"for": "Ch 8 Redox (sample)", "data": {"title": "Ionic equation: charge balances too", "equation": "MnO4^- + Fe^2+ + H^+ -> Mn^2+ + Fe^3+ + H2O"}},
    ],
    "reaction_particles": [
        {"for": "Ch 1 §1.10 (sample)", "data": {"title": "Methane burns", "equation": "CH4 + O2 -> CO2 + H2O"}},
        {"for": "Ch 1 §1.5 (sample)", "data": {"title": "Hydrogen and oxygen give water", "equation": "H2 + O2 -> H2O"}},
    ],
    "formula_mass": [
        {"for": "Ch 1 §1.9 (book example)", "data": {"title": "Ethanol", "formula": "C2H5OH"}},
        {"for": "Ch 1 §1.7 (book example)", "data": {"title": "Molecular mass of glucose", "formula": "C6H12O6", "unit": "u"}},
        {"for": "Brackets and hydrates (sample)", "data": {"title": "Blue vitriol", "formula": "CuSO4.5H2O"}},
    ],
    "empirical": [
        {"for": "Ch 1 Problem 1.2 (book example)", "data": {"title": "4.07% H, 24.27% C, 71.65% Cl; molar mass 98.96 g/mol",
         "composition": [{"el": "C", "percent": 24.27}, {"el": "H", "percent": 4.07}, {"el": "Cl", "percent": 71.65}], "molar_mass": 98.96}},
        {"for": "A ratio that needs × 2 (sample)", "data": {"title": "69.9% Fe, 30.1% O",
         "composition": [{"el": "Fe", "percent": 69.9}, {"el": "O", "percent": 30.1}]}},
    ],
    "mole_bridge": [
        {"for": "Ch 1 Problem 1.3 (book example)", "data": {"title": "Water from 16 g of methane", "equation": "CH4 + 2O2 -> CO2 + 2H2O",
         "given": {"formula": "CH4", "amount": 16, "unit": "g"}, "find": {"formula": "H2O", "unit": "g"}, "masses": {"C": 12, "H": 1, "O": 16}}},
        {"for": "Gas volume at STP (sample)", "data": {"title": "Oxygen needed to burn 22 g of propane", "equation": "C3H8 + 5O2 -> 3CO2 + 4H2O",
         "given": {"formula": "C3H8", "amount": 22, "unit": "g"}, "find": {"formula": "O2", "unit": "L"}, "masses": {"C": 12, "H": 1, "O": 16}}},
    ],
    "limiting": [
        {"for": "Ch 1 Problem 1.5 (book example)", "data": {"title": "50.0 kg $N_2$ and 10.0 kg $H_2$ make ammonia", "equation": "N2 + 3H2 -> 2NH3",
         "amounts": [{"formula": "N2", "amount": 50.0, "unit": "kg"}, {"formula": "H2", "amount": 10.0, "unit": "kg"}], "masses": {"N": 14, "H": 1}}},
        {"for": "Ch 1 §1.10 (molecule picture, sample)", "data": {"title": "5 $N_2$ molecules meet 9 $H_2$ molecules", "equation": "N2 + 3H2 -> 2NH3",
         "amounts": [{"formula": "N2", "amount": 5, "unit": "molecules"}, {"formula": "H2", "amount": 9, "unit": "molecules"}]}},
    ],
    "electron_fill": [
        {"for": "Ch 2 §2.6 (nitrogen: Hund's rule)", "data": {"element": "N"}},
        {"for": "Ch 2 §2.6 (chromium: an exception)", "data": {"element": "Cr"}},
        {"for": "Ch 2 §2.6 (copper: an exception)", "data": {"element": "Cu"}},
    ],
    "faded": [
        {"for": "Ch 1 §1.8 (sample)", "data": {"title": "How many moles in 36 g of water?", "problem": "Find the number of moles of water in $36\\ \\mathrm{g}$ of $H_2O$ ($M = 18\\ \\mathrm{g\\ mol^{-1}}$).",
         "steps": [
             {"show": "$n = \\dfrac{m}{M}$", "say": "Moles = mass ÷ molar mass."},
             {"show": "$M(H_2O) = 2(1) + 16 = 18\\ \\mathrm{g\\ mol^{-1}}$", "say": "Add the atomic masses.",
              "ask": {"prompt": "What is the molar mass of water?", "choices": ["$17\\ \\mathrm{g\\ mol^{-1}}$", "$18\\ \\mathrm{g\\ mol^{-1}}$", "$34\\ \\mathrm{g\\ mol^{-1}}$"], "answer": 1,
                      "why": ["That counts only one H: water has two.", "", "That doubles the O: water has one O atom."]}},
             {"show": "$n = \\dfrac{36\\ \\mathrm{g}}{18\\ \\mathrm{g\\ mol^{-1}}} = 2\\ \\mathrm{mol}$", "say": "Grams cancel, leaving mol.",
              "ask": {"prompt": "Now finish it: how many moles?", "choices": ["$648\\ \\mathrm{mol}$", "$0.5\\ \\mathrm{mol}$", "$2\\ \\mathrm{mol}$"], "answer": 2,
                      "why": ["You multiplied; moles = mass ÷ molar mass.", "That is molar mass ÷ mass, upside down.", ""]}}],
         "result": "$36\\ \\mathrm{g}$ of water is $2\\ \\mathrm{mol}$."}},
    ],
    "spot_mistake": [
        {"for": "Ch 1 §1.9 (sample)", "data": {"title": "Empirical formula", "problem": "A compound has $40\\%$ C, $6.7\\%$ H and $53.3\\%$ O. Find its empirical formula.",
         "lines": ["In 100 g: C 40 g, H 6.7 g, O 53.3 g.", "Divide by the smallest mass: C 40/6.7 = 6, H 1, O 53.3/6.7 = 8.", "So the empirical formula is $C_6HO_8$."],
         "wrong": 1, "why": "Masses were divided, not moles. The formula counts atoms, and atoms of C, H and O have different masses.",
         "fix": "Moles: C 40/12 = 3.33, H 6.7/1 = 6.7, O 53.3/16 = 3.33; ÷ 3.33 gives 1 : 2 : 1, so $CH_2O$."}},
        {"for": "Physics (sample)", "data": {"title": "Average speed", "problem": "A car goes 60 km at 30 km/h, then 60 km at 60 km/h. Find its average speed.",
         "lines": ["Time for the first part: 60/30 = 2 h.", "Time for the second part: 60/60 = 1 h.", "Average speed = (30 + 60)/2 = 45 km/h."],
         "wrong": 2, "why": "Average speed is total distance ÷ total time, not the average of the two speeds (the car spends longer at 30 km/h).",
         "fix": "Average speed = 120 km ÷ 3 h = 40 km/h."}},
    ],
}


def note_examples() -> dict:
    """Up to two examples per tool from the published notes, preferring different subjects."""
    found = {}
    for d, name in NAMES.items():
        for f in sorted(glob.glob(os.path.join(CHAPTERS, d + "*", "*.note.json"))):
            topic = os.path.basename(f).replace(".note.json", "")
            n = json.load(open(f, encoding="utf-8"))
            for b in list(n.get("intro") or []) + [b for s in n["subtopics"] for b in s["blocks"]]:
                for v in b.get("see") or []:
                    found.setdefault(v["type"], []).append({"for": f"{name} §{topic} (in the notes)", "data": v["data"]})
    out = {}
    for t, lst in found.items():
        other = [e for e in lst[1:] if e["for"].split()[0] != lst[0]["for"].split()[0]]
        out[t] = [lst[0]] + (other[:1] or lst[1:2])
    return out


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    real = note_examples()
    tools, bad = [], []
    for t, group, subj, use, shape in TOOLS:
        ex = (real.get(t) or []) + SAMPLES.get(t, [])
        for e in ex:
            probs = notes_core.see_problems({"subtopics": [{"blocks": [{"id": "g", "type": "text", "see": [{"type": t, "data": e["data"]}]}]}]})
            if probs:
                bad.append((t, e["for"], probs))
        tools.append({"type": t, "group": group, "subjects": subj, "use_when": use, "shape": shape, "examples": ex})
    for b in bad:
        print("PROBLEM", b)
    json.dump({"tools": tools}, open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"wrote {OUT}: {len(tools)} tools, {sum(len(t['examples']) for t in tools)} examples, {len(bad)} with problems")


if __name__ == "__main__":
    main()
