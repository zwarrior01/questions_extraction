"""
Builds on / Leads to links for Chemistry 11 Ch 1 (Claude, Oct 6 2026), from connections the book itself makes.

    python experiments/notes_gen/claude_notes/chem11_ch1/links.py

Each edge (from, to, leads_to text, builds_on text) writes subtopic.links on both ends; running again replaces them.
The notes page shows "Builds on" under a subtopic's heading and "Leads to" at its end; a tap opens the other topic there.
"""

import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))))
D = os.path.join(ROOT, "frontend", "notes", "data", "chapters", "63b0bfb0-3056-4f6a-99e3-8899694055ee")

# ((topic, subtopic key) from, (topic, subtopic key) to, text shown at "from" (leads to), text shown at "to" (builds on))
EDGES = [
    (("1.1", "development-of-chemistry"), ("1.6", "dalton-s-atomic-theory"),
     "Kanda's *Paramāṇu* came about 2500 years before Dalton's atomic theory.",
     "Kanda's *Paramāṇu*: indivisible particles proposed about 2500 years before Dalton."),
    (("1.1", "importance-of-chemistry"), ("1.2", "states-of-matter"),
     "The basic concepts of chemistry begin with matter itself.",
     "Chemistry studies matter: its preparation, properties, structure and reactions."),
    (("1.2", "states-of-matter"), ("1.3", "density"),
     "How closely particles are packed is measured as density.",
     "Particles are packed closely in solids and far apart in gases."),
    (("1.2", "classification-of-matter"), ("1.5", "law-of-definite-proportions"),
     "A compound's fixed ratio becomes a law: a given compound always has the same composition by mass.",
     "A compound contains different elements in a fixed ratio; a mixture's ratio can vary."),
    (("1.2", "classification-of-matter"), ("1.6", "dalton-s-atomic-theory"),
     "Atoms and molecules, met here as particles, become Dalton's postulates.",
     "Elements have one type of atom; compounds join atoms of different elements in a fixed ratio."),
    (("1.2", "classification-of-matter"), ("1.10", "reactions-in-solutions"),
     "A solution is a homogeneous mixture; its concentration is put into numbers here.",
     "A solution (sugar in water) is a homogeneous mixture."),
    (("1.3", "the-international-system-of-units-si"), ("1.4", "dimensional-analysis"),
     "Converting between units and prefixes is done with unit factors.",
     "SI units and prefixes are the units being converted."),
    (("1.3", "the-international-system-of-units-si"), ("1.8", "mole-concept-and-molar-masses"),
     "The mole, the SI unit of amount of substance, is developed in full.",
     "The mole is one of the seven SI base units (amount of substance, symbol $n$)."),
    (("1.3", "mass-and-weight"), ("1.5", "law-of-conservation-of-mass"),
     "Mass, measured on a balance, is the quantity Lavoisier showed is conserved.",
     "Mass is measured accurately with an analytical balance; Lavoisier's law rests on exact weighing."),
    (("1.3", "volume"), ("1.10", "reactions-in-solutions"),
     "Litres and millilitres are the volumes used in molarity and dilution.",
     "$1\\ \\mathrm{L}=1000\\ \\mathrm{mL}=1\\ \\mathrm{dm^3}$; molarity uses litres of solution."),
    (("1.3", "density"), ("1.10", "reactions-in-solutions"),
     "Density turns a solution's volume into its mass (Problem 1.8, molality).",
     "Mass = density × volume gives the solution's mass, and so the solvent's mass, for molality."),
    (("1.4", "scientific-notation"), ("1.8", "mole-concept-and-molar-masses"),
     "Avogadro's number, $6.022\\times10^{23}$, is written in scientific notation.",
     "Very large numbers are written as $N\\times10^n$."),
    (("1.5", "law-of-conservation-of-mass"), ("1.6", "dalton-s-atomic-theory"),
     "Dalton explained this law: atoms are neither created nor destroyed, only reorganised.",
     "There is no net change in mass in a chemical reaction."),
    (("1.5", "law-of-definite-proportions"), ("1.6", "dalton-s-atomic-theory"),
     "Dalton explained this law: atoms combine in a fixed ratio.",
     "A given compound always has the same composition by mass."),
    (("1.5", "gay-lussac-s-law-of-gaseous-volumes"), ("1.6", "dalton-s-atomic-theory"),
     "Dalton's theory could not explain these volume ratios.",
     "Gases combine in simple volume ratios; Dalton's theory could not explain this."),
    (("1.5", "avogadro-s-law"), ("1.8", "mole-concept-and-molar-masses"),
     "Counting molecules leads to the Avogadro constant, named after him.",
     "Equal gas volumes hold equal numbers of molecules."),
    (("1.5", "law-of-conservation-of-mass"), ("1.10", "balancing-chemical-equations"),
     "A balanced equation is this law written in formulas: the same atoms on both sides.",
     "Mass is conserved, so the atoms of each element must be equal on both sides."),
    (("1.5", "gay-lussac-s-law-of-gaseous-volumes"), ("1.10", "balancing-chemical-equations"),
     "Volume ratios return in equations: $22.7\\ \\mathrm{L}$ $CH_4$ reacts with $45.4\\ \\mathrm{L}$ $O_2$.",
     "Reacting gases have simple volume ratios, like $1:2$ for $CH_4:O_2$."),
    (("1.6", "dalton-s-atomic-theory"), ("1.7", "atomic-mass"),
     "Atoms of different elements differ in mass; their masses are measured relative to carbon-12.",
     "Atoms of one element have identical mass; atoms of different elements differ in mass."),
    (("1.7", "molecular-mass"), ("1.8", "mole-concept-and-molar-masses"),
     "Molar mass in $\\mathrm{g\\ mol^{-1}}$ equals the molecular mass in u.",
     "Atomic, molecular and formula masses in u give the molar mass in grams."),
    (("1.7", "molecular-mass"), ("1.9", "empirical-formula-for-molecular-formula"),
     "Mass per cent of an element = its mass in one molecule ÷ the molecular mass × 100.",
     "Molecular mass from atomic masses (water: $18.02\\ \\mathrm{u}$)."),
    (("1.8", "mole-concept-and-molar-masses"), ("1.9", "empirical-formula-for-molecular-formula"),
     "Moles turn the mass of each element into an atom ratio: the empirical formula.",
     "Mass ÷ molar mass = moles of each element."),
    (("1.8", "mole-concept-and-molar-masses"), ("1.10", "balancing-chemical-equations"),
     "Equation coefficients are mole ratios; molar mass converts them to grams.",
     "Mass ↔ moles uses molar mass; moles ↔ particles uses Avogadro's number."),
    (("1.8", "mole-concept-and-molar-masses"), ("1.10", "reactions-in-solutions"),
     "Molarity and molality count the solute in moles.",
     "Moles of solute = mass ÷ molar mass."),
    (("1.9", "empirical-formula-for-molecular-formula"), ("1.10", "reactions-in-solutions"),
     "The same per cent idea gives the mass per cent of a solution.",
     "Percentage composition: mass of a part ÷ mass of the whole × 100."),
]


def main():
    apply_edges(D, EDGES)


def apply_edges(D: str, EDGES: list):
    """Write the edges into the chapter's note files in folder D (also used by other chapters' links.py)."""
    sys.stdout.reconfigure(encoding="utf-8")
    notes = {}
    for (ft, fs), (tt, ts), fwd, back in EDGES:
        for t in (ft, tt):
            if t not in notes:
                notes[t] = json.load(open(os.path.join(D, f"{t}.note.json"), encoding="utf-8"))
                for s in notes[t]["subtopics"]:
                    s["links"] = []
        subs = {t: {s["key"]: s for s in notes[t]["subtopics"]} for t in (ft, tt)}
        if fs not in subs[ft] or ts not in subs[tt]:
            raise SystemExit(f"unknown subtopic: {ft} {fs} / {tt} {ts}")
        subs[ft][fs]["links"].append({"dir": "leads_to", "topic": tt, "sub": ts, "text": fwd})
        subs[tt][ts]["links"].append({"dir": "builds_on", "topic": ft, "sub": fs, "text": back})
    for t, n in notes.items():
        for s in n["subtopics"]:   # in chapter order on the page
            s["links"].sort(key=lambda l: [int(x) for x in l["topic"].split(".")])
            if not s["links"]:
                del s["links"]
        with open(os.path.join(D, f"{t}.note.json"), "w", encoding="utf-8") as fh:
            json.dump(n, fh, ensure_ascii=False, indent=1)
        print(t, {s["key"]: len(s.get("links", [])) for s in n["subtopics"]})


if __name__ == "__main__":
    main()
