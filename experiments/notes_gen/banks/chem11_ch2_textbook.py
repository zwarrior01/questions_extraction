"""Textbook figures of NCERT Chemistry Class 11, Chapter 2 (Structure of Atom) for the figure bank.

All 29 figures of the book (numbered figures, the three unnumbered orbital-box figures of p 35 and the six portraits),
each a figure tool with the book's own layout and the real physics (figures-chem.js, figures-phys.js, figures.js). The
book's section, topic and caption come from backend/data/textbook_figures/<chapter>.json (the Terra extraction), so
nothing here re-derives them. Writes frontend/notes/data/figures/<chapter>.json, keeping figures collected from notes;
then run figure_bank.py <chapter> to check every figure and refresh the index.

    python experiments/notes_gen/banks/chem11_ch2_textbook.py
"""
import json
import os

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
CHAPTER = "3a660f57-ab88-4917-b776-29da4183b39c"
PATH = os.path.join(ROOT, "frontend", "notes", "data", "figures", f"{CHAPTER}.json")
SOURCE = os.path.join(ROOT, "backend", "data", "textbook_figures", f"{CHAPTER}.json")

LI_NE = [{"element": s} for s in ["Li", "Be", "B", "C", "N", "O", "F", "Ne"]]

# book label → (bank id suffix, short title, tool, params)
FIGS = [
    ("Fig. 2.1 (a)", "fig-2-1a", "A cathode ray discharge tube", "discharge_tube", {}),
    ("Fig. 2.1 (b)", "fig-2-1b", "A cathode ray discharge tube with perforated anode", "discharge_tube", {"anode": "perforated"}),
    ("Fig. 2.2", "fig-2-2", "Thomson's apparatus for e/m of the electron", "thomson_em", {}),
    ("Fig. 2.3", "fig-2-3", "Millikan's oil drop apparatus", "millikan", {}),
    ("Fig. 2.4", "fig-2-4", "Thomson model of atom", "atom", {"element": "Al", "view": "thomson", "values": False}),
    ("Fig. 2.5", "fig-2-5", "Rutherford's scattering experiment", "rutherford", {}),
    ("Fig. 2.6", "fig-2-6", "Electric and magnetic fields of an electromagnetic wave", "em_wave", {}),
    ("Fig. 2.7", "fig-2-7", "The electromagnetic spectrum and the visible spectrum", "em_spectrum", {}),
    ("Fig. 2.8", "fig-2-8", "Wavelength–intensity relationship (black body)", "blackbody", {}),
    ("Fig. 2.8 (a)", "fig-2-8a", "Black body: a cavity with a small hole", "blackbody", {"mode": "cavity"}),
    ("Fig. 2.9", "fig-2-9", "Equipment for studying the photoelectric effect", "photoelectric", {}),
    ("Max Planck (1858–1947)", "portrait-planck", "Max Planck", "portrait", {"person": "planck"}),
    ("Albert Einstein", "portrait-einstein", "Albert Einstein", "portrait", {"person": "einstein"}),
    ("Fig. 2.10", "fig-2-10", "Atomic emission and absorption spectra of hydrogen", "line_spectrum", {}),
    ("Fig. 2.11", "fig-2-11", "Transitions of the electron in the hydrogen atom", "energy_levels", {}),
    ("Niels Bohr", "portrait-bohr", "Niels Bohr", "portrait", {"person": "bohr"}),
    ("Louis de Broglie", "portrait-debroglie", "Louis de Broglie", "portrait", {"person": "debroglie"}),
    ("Werner Heisenberg photograph", "portrait-heisenberg", "Werner Heisenberg", "portrait", {"person": "heisenberg"}),
    ("Erwin Schrödinger", "portrait-schrodinger", "Erwin Schrödinger", "portrait", {"person": "schrodinger"}),
    ("Fig. 2.12", "fig-2-12", "ψ(r) and ψ²(r) for the 1s and 2s orbitals", "radial_plot", {"zoom": {"2s-psi2": 12}}),   # the book enlarges 2s's second hump too
    ("Fig. 2.13", "fig-2-13", "1s and 2s: probability density and boundary surfaces", "panels",
     {"columns": 2, "letters": False, "panels": [{"tool": "orbital_3d", "params": {"orbital": o, "view": v, "colour": "grey", "extent_pm": 500}, "caption": c}
                                                  for o, v, c in [("1s", "dots", "(a) 1s"), ("2s", "dots", "(a) 2s"), ("1s", "surface", "(b) 1s"), ("2s", "surface", "(b) 2s")]]}),
    ("Fig. 2.14", "fig-2-14", "Boundary surface diagrams of the three 2p orbitals", "panels",
     {"columns": 3, "letters": False, "panels": [{"tool": "orbital_3d", "params": {"orbital": o}} for o in ["2px", "2py", "2pz"]]}),
    ("Fig. 2.15", "fig-2-15", "Boundary surface diagrams of the five 3d orbitals", "panels",
     {"columns": 3, "panels": [{"tool": "orbital_3d", "params": {"orbital": o}} for o in ["3dxy", "3dxz", "3dyz", "3dx2-y2", "3dz2"]]}),
    ("Fig. 2.16", "fig-2-16", "Energy levels: hydrogen and a many-electron atom", "energy_levels", {"mode": "subshells"}),
    ("Fig. 2.17", "fig-2-17", "Order of filling of orbitals", "filling_order", {}),
    ("Unnumbered figure p35 (1)", "p35-1", "Orbital boxes for s, p and d subshells", "orbital_boxes", {"blank": ["s", "p", "d"]}),
    ("Unnumbered figure p35 (2)", "p35-2", "Orbital diagrams of H and He", "orbital_boxes", {"rows": [{"element": "H"}, {"element": "He"}], "layout": "inline"}),
    ("Unnumbered figure p35 (3)", "p35-3", "Orbital diagrams of Li to Ne", "orbital_boxes", {"rows": LI_NE, "subshells": ["1s", "2s", "2p"]}),
    ("Fig. 2.18", "fig-2-18", "Possible exchanges for a d⁵ configuration", "orbital_boxes", {"rows": [{"config": "3d5"}], "exchange": "stacked"}),
]


def build():
    src = {f["label"]: f for f in json.load(open(SOURCE, encoding="utf-8"))["figures"]}
    missing = [lab for lab, *_ in FIGS if lab not in src]
    if missing:
        raise SystemExit(f"labels not in {os.path.relpath(SOURCE, ROOT)}: {missing}")
    if len(FIGS) != len(src):
        raise SystemExit(f"{len(src)} figures in the source, {len(FIGS)} here")
    out = []
    for label, suffix, title, tool, params in FIGS:
        s = src[label]
        out.append({"id": f"chem11-02-{suffix}", "book_ref": label, "origin": "textbook", "title": title,
                    "caption": s.get("caption") or title, "section": s.get("section_number"), "topic_id": s.get("topic_id"),
                    "subtopic_id": None, "page": s.get("page"), "tool": tool, "params": params, "status": "checked"})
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
