"""Textbook figures of NCERT Chemistry Class 11, Chapter 1 (Some Basic Concepts of Chemistry) for the figure bank.

All 16 figures of the book (eleven numbered figures and the five portraits), each a figure tool with the book's own
layout and the real chemistry and physics (figures-chem.js, figures-phys.js, figures.js). Fig 1.11 (a photograph of one
mole of various substances) is drawn to scale by mole_samples instead (Option A). The book's section, topic and caption
come from backend/data/textbook_figures/<chapter>.json (the Terra extraction), so nothing here re-derives them. Writes
frontend/notes/data/figures/<chapter>.json, keeping figures collected from notes; then run figure_bank.py <chapter> to
check every figure and refresh the index.

    python experiments/notes_gen/banks/chem11_ch1_textbook.py
"""
import json
import os

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
CHAPTER = "63b0bfb0-3056-4f6a-99e3-8899694055ee"
PATH = os.path.join(ROOT, "frontend", "notes", "data", "figures", f"{CHAPTER}.json")
SOURCE = os.path.join(ROOT, "backend", "data", "textbook_figures", f"{CHAPTER}.json")

FIG_1_3 = {"rows": [{"atoms": ["H", "O", "N", "Cu", "Na"], "caption": "Atoms of different elements"}, {"join": "H2"}, {"join": "O2"}]}

# book label → (bank id suffix, short title, tool, params[, caption when the book's is empty or needs a note])
FIGS = [
    ("Fig. 1.1", "fig-1-1", "Solid, liquid and gas: arrangement of particles", "particles", {}),
    ("Fig. 1.2", "fig-1-2", "Classification of matter", "concept_tree", {"preset": "matter"}),
    ("Fig. 1.3", "fig-1-3", "Atoms and molecules", "molecule", FIG_1_3),
    ("Fig. 1.4", "fig-1-4", "Molecules of water and carbon dioxide", "molecule", {"rows": [{"molecules": ["H2O", "CO2"]}], "scale": 0.3}),
    ("Fig. 1.5", "fig-1-5", "Analytical balance", "balance", {}),
    ("Fig. 1.6", "fig-1-6", "Units of volume: 1 L = 1000 cm³ = 1 dm³", "volume_units", {}),
    ("Fig. 1.7", "fig-1-7", "Volume measuring devices", "glassware", {}),
    ("Fig. 1.8", "fig-1-8", "Thermometers: Kelvin, Celsius, Fahrenheit", "thermometers", {}),
    ("Unnumbered figure p14", "portrait-lavoisier", "Antoine Lavoisier", "portrait", {"person": "lavoisier"}),
    ("Unnumbered figure p15 (1)", "portrait-proust", "Joseph Proust", "portrait", {"person": "proust"}),
    ("Unnumbered figure p15 (2)", "portrait-gaylussac", "Joseph Louis Gay-Lussac", "portrait", {"person": "gaylussac"}),
    ("Unnumbered figure p15 (3)", "portrait-avogadro", "Amedeo Avogadro", "portrait", {"person": "avogadro"}),
    ("Fig. 1.9", "fig-1-9", "Gay-Lussac's law: 2 volumes of hydrogen + 1 of oxygen → 2 of water vapour", "gas_volumes", {}),
    ("John Dalton", "portrait-dalton", "John Dalton", "portrait", {"person": "dalton"},
     "John Dalton (1766–1844). The book prints his dates as (1776–1884); he was born in 1766 and died in 1844."),
    ("Fig. 1.10", "fig-1-10", "Packing of Na⁺ and Cl⁻ ions in sodium chloride", "crystal", {}),
    ("Fig. 1.11", "fig-1-11", "One mole of various substances (drawn to scale)", "mole_samples", {},
     "One mole of various substances. The book shows a photograph; here each sample is drawn to one scale from its molar "
     "mass and density, every one holding 6.022 × 10²³ particles."),
]

# book label → the figure's explore version: the same tool with its understanding values (sliders, Play, taps) and why
# it looks as it does, written from the chunk that cites the figure (textbook_chunks_terra.figures) and the numbers the
# tool computes. The book entry keeps the printed figure (questions draw that; it never gives the answer away).
EXPLORE = {
    "Fig. 1.1": ({"T": 298},
                 "Slide the temperature: the particles stay the same, only their motion changes. Below 273 K water molecules only "
                 "shake in place (solid); between 273 K and 373 K they slide past each other (liquid); above 373 K they fly apart "
                 "(gas). Their average speed is √(3RT/M), about 640 m/s at room temperature. Press Play to watch them. This is why "
                 "heating and cooling turn one state into another."),
    "Fig. 1.2": ({"preset": "matter", "quiz": True},
                 "Sort each substance by asking the question at every split. One kind of particle only? Then it is a pure "
                 "substance, otherwise a mixture. A mixture that is the same all through is homogeneous. A pure substance that "
                 "chemical methods can break into simpler ones is a compound; one that cannot be broken down is an element."),
    "Fig. 1.3": ({"formula": "H2", "turn": 20},
                 "Press Play: two hydrogen atoms come together into one H₂ molecule. Their centres end up 74 pm apart, closer than "
                 "two atom widths, so the atoms overlap where they share electrons. Hydrogen, nitrogen and oxygen gases are made "
                 "of two-atom molecules like this; sodium and copper are made of single atoms."),
    "Fig. 1.4": ({"formula": "H2O", "turn": 0},
                 "Turn the water molecule. Its two O–H bonds meet at 104.5°, so it is bent; carbon dioxide is straight (180°). "
                 "The atoms are always in the same ratio, 2 H to 1 O, which is 1 : 7.94 by mass. That fixed ratio is what makes "
                 "water a compound and not a mixture of hydrogen and oxygen."),
    "Fig. 1.5": ({"mass_g": 12.3456, "weights": [], "rider_mg": 0},
                 "Weigh a 12.3456 g sample yourself. Tap weights onto the right pan, largest first, until the pointer comes back "
                 "to the middle, then slide the rider for the last milligrams. The balance compares the sample with known masses, "
                 "so it measures mass, not weight: it would give the same reading on the Moon."),
    "Fig. 1.6": ({"filled": 0},
                 "Fill the big cube with 1 cm³ cubes (slide or press Play). Each row holds 10, each layer 100, and 10 layers make "
                 "1000. A cube 10 cm on each side is 1 dm³, so 1 L = 1 dm³ = 1000 cm³ = 1000 mL, and 1 mL is the same as 1 cm³."),
    "Fig. 1.7": ({"device": "cylinder", "volume_mL": 62, "eye_mm": 20},
                 "Move your eye up and down. The marks are on the front of the glass and the liquid surface is behind them, so "
                 "looking from above or below shifts the reading: from 20 mm above, a true 62.0 mL reads 62.6 mL. Bring your eye "
                 "level with the bottom of the meniscus (0 mm) and the error goes. Read a burette, pipette or flask the same way."),
    "Fig. 1.8": ({"T_C": 25},
                 "Slide the temperature and all three thermometers follow: K = °C + 273.15 and °F = 9/5 × °C + 32. Between "
                 "freezing and boiling water there are 100 Celsius degrees but 180 Fahrenheit degrees, so 1 °C is 1.8 °F. Slide to "
                 "the bottom: the Kelvin scale stops at 0 K (−273.15 °C), which is why kelvin temperatures are never negative."),
    "Fig. 1.9": ({"counts": True, "volume_mL": 100},
                 "Press Play: the hydrogen and oxygen molecules break apart and their atoms rebuild into water molecules, none made "
                 "or lost. Avogadro's idea: equal volumes of gases hold equal numbers of molecules. With two-atom H₂ and O₂, "
                 "2 volumes + 1 volume give exactly 2 volumes of steam. Slide the volume to see how many molecules one holds."),
    "Fig. 1.10": ({"highlight": True, "turn": 35, "spread": 1.6},
                  "Turn the crystal and spread the ions to see inside. The lit Na⁺ touches six Cl⁻ (above, below, left, right, "
                  "front, back); tap to put a Cl⁻ in the centre and it touches six Na⁺. There is no separate NaCl molecule, so we "
                  "use its formula mass, 58.5 u. The ion sizes give a cube edge of 566 pm and a density of 2.14 g/cm³ (measured 2.165)."),
    "Fig. 1.11": ({"moles": 1, "chips": True},
                  "Every sample holds the same number of particles, 6.022 × 10²³, yet their masses and sizes differ: 18 g of water, "
                  "58.4 g of salt, 342 g of sugar. One mole weighs its molar mass in grams. Tap a chip to add or remove a substance "
                  "(up to six), and slide the amount to compare."),
}


def build():
    src = {f["label"]: f for f in json.load(open(SOURCE, encoding="utf-8"))["figures"]}
    missing = [lab for lab, *_ in FIGS if lab not in src]
    if missing:
        raise SystemExit(f"labels not in {os.path.relpath(SOURCE, ROOT)}: {missing}")
    if len(FIGS) != len(src):
        raise SystemExit(f"{len(src)} figures in the source, {len(FIGS)} here")
    if set(EXPLORE) - set(src):
        raise SystemExit(f"explore for labels not in the source: {sorted(set(EXPLORE) - set(src))}")
    out = []
    for label, suffix, title, tool, params, *caption in FIGS:
        s = src[label]
        fig = {"id": f"chem11-01-{suffix}", "book_ref": label, "origin": "textbook", "title": title,
               "caption": caption[0] if caption else (s.get("caption") or title), "section": s.get("section_number"),
               "topic_id": s.get("topic_id"), "subtopic_id": None, "page": s.get("page"), "tool": tool, "params": params,
               "status": "checked"}
        if label in EXPLORE:
            fig["explore"] = {"params": EXPLORE[label][0], "why": EXPLORE[label][1]}
        out.append(fig)
    return out


def main():
    figures = build()
    bank = json.load(open(PATH, encoding="utf-8")) if os.path.exists(PATH) else {"schema": "qx-figure-bank/1", "chapter_id": CHAPTER, "figures": []}
    bank.setdefault("book", "NCERT Chemistry, Class 11 (Part I)")
    bank["figures"] = figures + [f for f in bank.get("figures") or [] if f.get("origin") != "textbook"]
    os.makedirs(os.path.dirname(PATH), exist_ok=True)
    json.dump(bank, open(PATH, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    print(f"{len(figures)} textbook figures written to {os.path.relpath(PATH, ROOT)}")


if __name__ == "__main__":
    main()
