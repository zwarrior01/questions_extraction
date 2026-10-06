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


def build():
    src = {f["label"]: f for f in json.load(open(SOURCE, encoding="utf-8"))["figures"]}
    missing = [lab for lab, *_ in FIGS if lab not in src]
    if missing:
        raise SystemExit(f"labels not in {os.path.relpath(SOURCE, ROOT)}: {missing}")
    if len(FIGS) != len(src):
        raise SystemExit(f"{len(src)} figures in the source, {len(FIGS)} here")
    out = []
    for label, suffix, title, tool, params, *caption in FIGS:
        s = src[label]
        out.append({"id": f"chem11-01-{suffix}", "book_ref": label, "origin": "textbook", "title": title,
                    "caption": caption[0] if caption else (s.get("caption") or title), "section": s.get("section_number"),
                    "topic_id": s.get("topic_id"), "subtopic_id": None, "page": s.get("page"), "tool": tool, "params": params,
                    "status": "checked"})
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
