"""Textbook figures of NCERT Chemistry Class 11, Chapter 5 (Thermodynamics).

All 11 figures of the book, each drawn by a figure tool (figures-chem.js: thermo_system, pv_work, gas_box, calorimeter,
enthalpy_diagram, gas_mixing). Pages, sections and topics come from backend/data/textbook_figures/<chapter>.json (saved
from the textbook_figures table); the book's captions are written here. Writes frontend/notes/data/figures/<chapter>.json,
keeping figures collected from notes; then run figure_bank.py <chapter> to check every figure and refresh the index.

    python experiments/notes_gen/banks/chem11_ch5_textbook.py
"""
import json
import os

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
CHAPTER = "437781cc-2c72-41e0-898a-6485b299668d"
PATH = os.path.join(ROOT, "frontend", "notes", "data", "figures", f"{CHAPTER}.json")
SOURCE = os.path.join(ROOT, "backend", "data", "textbook_figures", f"{CHAPTER}.json")


def panels(tool, items, columns=None):
    return {"columns": columns or len(items), "panels": [{"tool": tool, "params": p, "caption": c} for p, c in items]}


# book label → (bank id suffix, short title, tool, params, the book's caption)
FIGS = [
    ("Fig. 5.1", "fig-5-1", "System and the surroundings", "thermo_system", {"kind": "surroundings"}, "System and the surroundings."),
    ("Fig. 5.2", "fig-5-2", "Open, closed and isolated systems", "panels",
     panels("thermo_system", [({"kind": "open"}, "Open system"), ({"kind": "closed"}, "Closed system"), ({"kind": "isolated"}, "Isolated system")]),
     "Open, closed and isolated systems."),
    ("Fig. 5.3", "fig-5-3", "An adiabatic system", "thermo_system", {"kind": "adiabatic"},
     "An adiabatic system which does not permit the transfer of heat through its boundary."),
    ("Fig. 5.4", "fig-5-4", "Heat transfer through the boundary", "thermo_system", {"kind": "diathermic"},
     "A system which allows heat transfer through its boundary."),
    ("Fig. 5.5", "fig-5-5", "Work done on a gas compressed in one step", "pv_work", {"mode": "single"},
     "(a) Work done on an ideal gas in a cylinder when it is compressed by a constant external pressure, pex (in a single step), is equal to the shaded area."),
    ("Fig. 5.6", "fig-5-6", "A gas at V and T; the partition", "panels",
     panels("gas_box", [({}, "a gas at volume V and temperature T"), ({"partition": True}, "partition: each part has half the volume")]),
     "(a) A gas at volume V and temperature T. (b) Partition, each part having half the volume of the gas."),
    ("Fig. 5.7", "fig-5-7", "Bomb calorimeter", "calorimeter", {"kind": "bomb"}, "Bomb calorimeter."),
    ("Fig. 5.8", "fig-5-8", "Constant-pressure calorimeter", "calorimeter", {"kind": "cup"},
     "Calorimeter for measuring heat changes at constant pressure (atmospheric pressure)."),
    ("Fig. 5.9", "fig-5-9", "Born–Haber cycle for NaCl", "enthalpy_diagram", {"view": "born_haber"},
     "Enthalpy diagram for the lattice enthalpy of NaCl."),
    ("Fig. 5.10", "fig-5-10", "Enthalpy diagrams: exothermic and endothermic", "panels",
     panels("enthalpy_diagram", [({"view": "reaction", "kind": "exothermic"}, "exothermic"), ({"view": "reaction", "kind": "endothermic"}, "endothermic")]),
     "(a) Enthalpy diagram for exothermic reactions; (b) enthalpy diagram for endothermic reactions."),
    ("Fig. 5.11", "fig-5-11", "Diffusion of two gases", "panels",
     panels("gas_mixing", [({}, "partition in place"), ({"mixed": True}, "after diffusion")]), "Diffusion of two gases."),
]

EXPLORE = {
    "Fig. 5.1": ({"kind": "diathermic", "q": 1000, "w": 0},
                 "The system is the part we study (here a beaker of water); everything else is the surroundings. Give heat q "
                 "across the boundary and watch the first law: ΔU = q + w. 1000 J warms 100 g of water by 2.39 K."),
    "Fig. 5.2": ({"kind": "closed", "q": 1000, "w": 500},
                 "An open system exchanges matter and energy with its surroundings; a closed one exchanges only energy (heat "
                 "and work); an isolated one exchanges neither. In this closed beaker both q and w change U: slide them."),
    "Fig. 5.3": ({"kind": "adiabatic", "w": 1000},
                 "An adiabatic wall lets no heat through, so q = 0 and ΔU = w: the only way to change the internal energy is "
                 "to do work on the system (stirring, compressing). 1000 J of work warms the water just as 1000 J of heat would."),
    "Fig. 5.4": ({"kind": "diathermic", "q": 1000},
                 "With conducting walls the same change in temperature can come from heat instead of work: ΔU = q. U is a state "
                 "function: it depends only on the state reached, not on whether we got there by heat or by work."),
    "Fig. 5.5": ({"mode": "single", "pushed": 0, "chips": True},
                 "Slide 'push the piston' to compress 1 mol of gas from 20 L to 10 L. In one step the outside pressure pex is the final pressure from the start, so it stays above the gas pressure (red, on the isotherm) and the piston moves in until the two are equal; the work done on the gas, w = pex × the volume swept, fills the rectangle (2479 J in all). Tap 3 steps: pex rises in stages and the work is less. Tap reversible: pex is always just above the gas pressure and the work is the least, the area under the curve, 1718 J."),
    "Fig. 5.6": ({"molecules": True},
                 "Tap the box to put a partition in. Each half has half the volume, half the molecules and half the energy "
                 "(extensive properties), but the same temperature, pressure and density (intensive properties)."),
    "Fig. 5.7": ({"kind": "bomb", "at": 0},
                 "Press Play: 1 g of graphite burns in oxygen inside the sealed steel bomb. The volume cannot change, so no work "
                 "is done and the heat is ΔU. The water warms by 1 K; with C = 20.7 kJ K⁻¹, q = −20.7 kJ for 1 g, so "
                 "ΔU = −20.7 × 12 ≈ −248 kJ mol⁻¹ (NCERT Problem 5.6)."),
    "Fig. 5.8": ({"kind": "cup", "at": 0},
                 "An open, insulated cup works at atmospheric pressure, so the heat measured is qp = ΔH. Press Play: an "
                 "exothermic reaction warms the mixture (ΔH < 0); tap to switch to an endothermic one, which cools it (ΔH > 0)."),
    "Fig. 5.9": ({"view": "born_haber", "at": 0},
                 "The lattice enthalpy cannot be measured directly, so we go round the cycle (Hess's law). Press Play: from "
                 "Na(s) + ½Cl₂(g) sublime Na (+108.4), ionize it (+495.6), break half a Cl–Cl bond (+121), add the electron to "
                 "Cl (−348.6). Since NaCl(s) lies 411.2 below the start, the ions lie 787.6 ≈ 788 kJ mol⁻¹ above NaCl(s)."),
    "Fig. 5.10": ({"view": "reaction", "reaction": "h2o", "chips": True},
                  "If the products have less enthalpy than the reactants, the difference leaves as heat: exothermic, ΔrH < 0 "
                  "(water: −285.8 kJ mol⁻¹). If they have more, heat must be taken in: endothermic, ΔrH > 0 (CS₂: +128.5). "
                  "Tap a reaction; the gap is drawn to scale."),
    "Fig. 5.11": ({"at": 0},
                  "Press Play: the partition is lifted and the gases spread into each other, though nothing is heated (ΔH = 0). "
                  "Mixed arrangements vastly outnumber unmixed ones: the entropy rises, ΔmixS = 2R ln 2 = 11.5 J K⁻¹ for a mole "
                  "of each. The chance that 24 molecules of A all drift back to the left is (½)²⁴, about 6 in 100 million."),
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
        fig = {"id": f"chem11-05-{suffix}", "book_ref": label, "origin": "textbook", "title": title, "caption": caption,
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
    bank.setdefault("book", "NCERT Chemistry, Class 11 (Part I)")
    bank.setdefault("chapter", "Thermodynamics")
    bank["figures"] = figures + [f for f in bank.get("figures") or [] if f.get("origin") != "textbook"]
    os.makedirs(os.path.dirname(PATH), exist_ok=True)
    json.dump(bank, open(PATH, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    print(f"{len(figures)} textbook figures written to {os.path.relpath(PATH, ROOT)}")


if __name__ == "__main__":
    main()
