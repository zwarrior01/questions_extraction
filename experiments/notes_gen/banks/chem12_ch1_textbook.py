"""Textbook figures of NCERT Chemistry Class 12, Chapter 1 (Solutions).

All 11 figures of the chapter (the whole-page "Source plate" scans in textbook_figures are left out). Tools: henry_law, raoult, osmosis.
Graphs use the shared graph tool and apparatus the shared lab_setup tool wherever they can, so no figure-specific
code is needed for them. Pages, sections and topics come from backend/data/textbook_figures/<chapter>.json. Writes
frontend/notes/data/figures/<chapter>.json, keeping figures collected from notes; then run figure_bank.py <chapter>.

    python experiments/notes_gen/banks/chem12_ch1_textbook.py
"""
import json
import os

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
CHAPTER = "74482fa9-7501-42fb-b013-6ca5ea25bb09"
PATH = os.path.join(ROOT, "frontend", "notes", "data", "figures", f"{CHAPTER}.json")
SOURCE = os.path.join(ROOT, "backend", "data", "textbook_figures", f"{CHAPTER}.json")


# book label → (bank id suffix, short title, tool, params, the book's caption)
FIGS = [
    ('Figure 1.1', 'fig-1-1', 'Pressure and the solubility of a gas', 'henry_law', {'view': 'pistons'}, '(a) and (b): effect of pressure on the solubility of a gas. The concentration of dissolved gas is proportional to the pressure on the gas above the solution.'),
    ('Figure 1.2', 'fig-1-2', "HCl in cyclohexane: Henry's law", 'henry_law', {'view': 'graph'}, "Experimental results for the solubility of HCl gas in cyclohexane at 293 K. The slope of the line is the Henry's Law constant, K_H."),
    ('Figure 1.3', 'fig-1-3', 'Vapour pressure of an ideal solution', 'raoult', {'view': 'ideal'}, 'The plot of vapour pressure and mole fraction of an ideal solution at constant temperature. The dashed lines I and II represent the partial pressure of the components; the total vapour pressure is given by line III.'),
    ('Figure 1.4', 'fig-1-4', 'A non-volatile solute lowers the vapour pressure', 'raoult', {'view': 'surface'}, 'Decrease in the vapour pressure of the solvent on account of the presence of solute in the solvent: (a) evaporation of the molecules of the solvent from its surface, (b) in a solution, solute particles also occupy part of the surface area.'),
    ('Figure 1.5', 'fig-1-5', 'Vapour pressure against mole fraction of solvent', 'raoult', {'view': 'solvent'}, "If a solution obeys Raoult's law for all concentrations, its vapour pressure would vary linearly from zero to the vapour pressure of the pure solvent."),
    ('Figure 1.6', 'fig-1-6', 'Positive and negative deviations', 'panels', {'columns': 2, 'panels': [{'tool': 'raoult', 'params': {'view': 'positive'}, 'caption': 'positive deviation'}, {'tool': 'raoult', 'params': {'view': 'negative'}, 'caption': 'negative deviation'}]}, "The vapour pressures of two-component systems as a function of composition (a) a solution that shows positive deviation from Raoult's law and (b) a solution that shows negative deviation from Raoult's law."),
    ('Figure 1.7', 'fig-1-7', 'Elevation of the boiling point', 'raoult', {'view': 'boiling'}, 'The vapour pressure curve for solution lies below the curve for pure water. The diagram shows that ΔTb denotes the elevation of boiling point of a solvent in solution.'),
    ('Figure 1.8', 'fig-1-8', 'Depression of the freezing point', 'raoult', {'view': 'freezing'}, 'Diagram showing ΔTf, depression of the freezing point of a solvent in a solution.'),
    ('Figure 1.9', 'fig-1-9', 'Osmosis in a thistle funnel', 'osmosis', {'view': 'thistle'}, 'Level of solution rises in the thistle funnel due to osmosis of solvent.'),
    ('Figure 1.10', 'fig-1-10', 'Pressure that stops osmosis', 'osmosis', {'view': 'pistons'}, 'The excess pressure equal to the osmotic pressure must be applied on the solution side to prevent osmosis.'),
    ('Figure 1.11', 'fig-1-11', 'Reverse osmosis', 'osmosis', {'view': 'reverse'}, 'Reverse osmosis occurs when a pressure larger than the osmotic pressure is applied to the solution.'),
]

# book label → the understanding version and why it looks as it does, written from the chapter's text
EXPLORE = {
    'Figure 1.1': ({'view': 'pistons', 'weights': 1},
        "Slide the number of weights on the piston. More weight squeezes the gas into a smaller space, so more molecules strike the liquid surface and more dissolve, until gas enters and leaves the solution at the same rate again. The amount dissolved goes up in proportion to the pressure: Henry's law, x = p / K_H."),
    'Figure 1.2': ({'view': 'graph', 'x': 0.012},
        "The book's measurements for HCl in cyclohexane at 293 K lie on a straight line through the origin: partial pressure ∝ mole fraction dissolved. The slope is K_H (about 41.6 thousand torr here). Slide x to read the pressure; a gas with a larger K_H is less soluble at the same pressure."),
    'Figure 1.3': ({'view': 'ideal', 'x2': 0.3},
        "Slide the mole fraction x₂. Each component's vapour pressure falls in a straight line as it is diluted (p₁ = x₁p₁°, p₂ = x₂p₂°: Raoult's law), and the total is just their sum, another straight line. The numbers are the book's Example 1.5: chloroform 200 and dichloromethane 415 mmHg at 298 K."),
    'Figure 1.4': ({'view': 'surface', 'at': 0},
        'Press Play. In the pure solvent every surface place holds a solvent molecule that can escape. In the solution some places are taken by solute particles, which do not evaporate, so fewer solvent molecules escape and the vapour pressure is lower.'),
    'Figure 1.5': ({'view': 'solvent', 'x1': 0.6},
        "For a solution of a non-volatile solute only the solvent contributes vapour, so p₁ = x₁p₁°: a straight line from 0 (no solvent) to the pure solvent's pressure p₁° (x₁ = 1). Slide the mole fraction of the solvent x₁ and read the vapour pressure as that fraction of p₁°."),
    'Figure 1.6': ({'view': 'positive', 'x2': 0.4},
        'Slide x₂. In a positive deviation (ethanol and acetone) the A–B attractions are weaker than A–A and B–B, so molecules escape more easily and the vapour pressure lies above the Raoult lines (dashed). In a negative deviation (chloroform and acetone, which hydrogen bond to each other) it lies below. Tap positive deviation or negative deviation to switch panels. The curves are drawn for illustration.'),
    'Figure 1.7': ({'view': 'boiling', 'molality': 1},
        "The solution's vapour-pressure curve lies below the pure solvent's, so it must be heated more to reach 1 atm: it boils higher. Slide the molality: ΔTb = Kb m, 0.52 K for each mol kg⁻¹ in water (Table 1.3). Tap benzene or cyclohexane for their larger Kb."),
    'Figure 1.8': ({'view': 'freezing', 'molality': 1},
        "Freezing happens where the solid's vapour pressure equals the liquid's. The solution's lower curve meets the solid curve at a lower temperature: the freezing point falls. Slide the molality: ΔTf = Kf m, 1.86 K per mol kg⁻¹ for water, 20.0 for cyclohexane."),
    'Figure 1.9': ({'view': 'thistle', 'at': 0},
        'Press Play. Solvent passes through the semipermeable membrane into the solution in the funnel, so the level in the stem rises. It stops when the column pushes back as hard as osmosis pulls: the osmotic pressure equals hρg (and Π = CRT).'),
    'Figure 1.10': ({'view': 'pistons', 'applied': 0.6, 'at': 0},
        "Slide the extra pressure on the solution side and press Play. Below Π, solvent flows through the membrane into the solution: the solution's level (and piston) rises and the solvent's falls. At exactly Π the levels stay put: that pressure is the osmotic pressure, Π = CRT. Above Π the flow reverses: the solution level falls and the solvent level rises."),
    'Figure 1.11': ({'view': 'reverse', 'applied': 1.5, 'at': 0},
        'Press Play. The piston pushes on the salt water with more than its osmotic pressure, so water is forced back through the semipermeable membrane into the fresh-water side and drips out of the outlet; the salt water left behind becomes more concentrated. This is reverse osmosis, used to desalinate sea water. Slide the pressure below Π and play again: osmosis wins and water moves into the salt water instead.'),
}


def build():
    src = {f["label"]: f for f in json.load(open(SOURCE, encoding="utf-8"))["figures"]}
    missing = [lab for lab, *_ in FIGS if lab not in src]
    if missing:
        raise SystemExit(f"labels not in {os.path.relpath(SOURCE, ROOT)}: {missing}")
    if len(FIGS) != len(src):
        raise SystemExit(f"{len(src)} figures in the source, {len(FIGS)} here")
    out = []
    for label, suffix, title, tool, params, caption in FIGS:
        s = src[label]
        fig = {"id": f"chem12-01-{suffix}", "book_ref": label, "origin": "textbook", "title": title, "caption": caption,
               "section": s.get("section_number"), "topic_id": s.get("topic_id"), "subtopic_id": None, "page": s.get("page"),
               "tool": tool, "params": params, "status": "checked"}
        if label in EXPLORE:
            fig["explore"] = {"params": EXPLORE[label][0], "why": EXPLORE[label][1]}
            if tool == "panels":
                fig["explore"]["tool"] = params["panels"][0]["tool"]
        out.append(fig)
    return out


def main():
    figures = build()
    bank = json.load(open(PATH, encoding="utf-8")) if os.path.exists(PATH) else {"schema": "qx-figure-bank/1", "chapter_id": CHAPTER, "figures": []}
    bank.setdefault("book", "NCERT Chemistry, Class 12 (Part I)")
    bank.setdefault("chapter", "Solutions")
    bank["figures"] = figures + [f for f in bank.get("figures") or [] if f.get("origin") != "textbook"]
    os.makedirs(os.path.dirname(PATH), exist_ok=True)
    json.dump(bank, open(PATH, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    print(f"{len(figures)} textbook figures written to {os.path.relpath(PATH, ROOT)}")


if __name__ == "__main__":
    main()
