"""Textbook figures of NCERT Chemistry Class 11, Chapter 3 (Classification of Elements and Periodicity in Properties).

All 9 figures of the book, each drawn by a figure tool from the element data (figures-chem.js: periodic_table,
mendeleev_table, trend_plot; values from frontend/notes/data/elements.json, NCERT first). The book's section, topic,
page and caption come from backend/data/textbook_figures/<chapter>.json, so nothing here re-derives them. Writes
frontend/notes/data/figures/<chapter>.json, keeping figures collected from notes; then run figure_bank.py <chapter>
(or figtools.js checkbank) to check every figure and refresh the index.

    python experiments/notes_gen/banks/chem11_ch3_textbook.py
"""
import json
import os

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
CHAPTER = "eb003ad4-1a17-4bdf-a66a-661c02ed2417"
PATH = os.path.join(ROOT, "frontend", "notes", "data", "figures", f"{CHAPTER}.json")
SOURCE = os.path.join(ROOT, "backend", "data", "textbook_figures", f"{CHAPTER}.json")

PERIOD2 = ["Li", "Be", "B", "C", "N", "O", "F"]
ALKALI = ["Li", "Na", "K", "Rb", "Cs"]
HALOGENS = ["F", "Cl", "Br", "I"]

# book label → (bank id suffix, short title, tool, params[, caption when the book's needs a note])
FIGS = [
    ("Fig. 3.1", "fig-3-1", "Mendeleev's Periodic Table", "mendeleev_table", {}),
    ("Fig. 3.2", "fig-3-2", "Long form of the Periodic Table", "periodic_table", {"view": "long"}),
    ("Fig. 3.3", "fig-3-3", "The s, p, d and f blocks; metals, non-metals and metalloids", "periodic_table", {"view": "blocks"}),
    ("Fig. 3.4 (a)", "fig-3-4a", "Atomic radius across the second period", "trend_plot",
     {"property": "atomic_radius", "series": [PERIOD2], "labels": "symbol", "x": [0, 10, 2], "y": [60, 160, 20]}),
    ("Fig. 3.4 (b)", "fig-3-4b", "Atomic radius down group 1 and group 17", "trend_plot",
     {"property": "atomic_radius", "series": [ALKALI, HALOGENS], "labels": "value", "x": [0, 60, 10], "y": [50, 300, 50],
      "note": "The book's graph prints F(72); its Table 3.6 gives 64 pm, used here."},
     "Variation of atomic radius with atomic number for alkali metals and halogens. The book's graph prints 72 pm for F; "
     "its Table 3.6 gives 64 pm, which is plotted here."),
    ("Fig. 3.5", "fig-3-5", "First ionization enthalpy for Z = 1 to 60", "trend_plot",
     {"property": "ie1", "z_range": [1, 60], "labels": "peaks", "x": [0, 60, 10], "y": [0, 2500, 500]}),
    ("Fig. 3.6 (b)", "fig-3-6b", "First ionization enthalpy down group 1", "trend_plot",
     {"property": "ie1", "series": [ALKALI], "labels": "value", "x": [0, 60, 10], "y": [350, 550, 50]}),
    ("Fig. 3.6 (a)", "fig-3-6a", "First ionization enthalpy across the second period", "trend_plot",
     {"property": "ie1", "series": [PERIOD2 + ["Ne"]], "labels": "value", "x": [0, 10, 2], "y": [500, 2500, 500]}),
    ("Fig. 3.7", "fig-3-7", "The periodic trends of elements", "periodic_table", {"view": "trends"}),
]

# book label → the figure's explore version: the same tool with its understanding values (taps, Play, colours) and why it
# looks as it does, written from the chunk that cites the figure (textbook_chunks_terra.figures) and the tool's numbers.
EXPLORE = {
    "Fig. 3.1": ({"gaps": True, "inversion": True},
                 "Mendeleev arranged elements by atomic weight but put properties first. He left gaps under aluminium and silicon "
                 "for elements not yet found and predicted them: eka-aluminium, atomic weight 68 (gallium, found: 70), and "
                 "eka-silicon, 72 (germanium, found: 72.6). Tap a gap to compare his predictions with what was found. He also put "
                 "tellurium (127.6) before the lighter iodine (126.9) so that iodine sits with fluorine, chlorine and bromine."),
    "Fig. 3.2": ({"view": "long", "at": 3},
                 "Press Play: the elements arrive in order of atomic number. A new period starts each time a new shell n begins, "
                 "and its length is the number of electrons the subshells filled in that period can hold: 2, 8, 8, 18, 18, 32. "
                 "Elements in a column have the same outer configuration, which is why a group behaves alike. Tap an element for "
                 "its configuration."),
    "Fig. 3.3": ({"view": "blocks", "color": "block"},
                 "The block is the subshell the last electron enters: s (groups 1–2), p (13–18), d (3–12) and f (the two rows "
                 "below). Helium is strictly s-block but sits with the noble gases because its shell is full. Tap an element to "
                 "see its configuration; switch the colours back to the book's to see metals on the left, non-metals at the top "
                 "right and the metalloids along the border."),
    "Fig. 3.4 (a)": ({"property": "atomic_radius", "series": [PERIOD2], "labels": "value", "x": [0, 10, 2], "y": [60, 160, 20], "selected": "C"},
                     "From lithium (152 pm) to fluorine (64 pm) every electron goes into the same n = 2 shell while the nuclear "
                     "charge rises by one each step. The effective nuclear charge grows, so the electrons are pulled closer and the "
                     "atom shrinks. Tap any point for its reason."),
    "Fig. 3.4 (b)": ({"property": "atomic_radius", "series": [ALKALI, HALOGENS], "labels": "value", "x": [0, 60, 10], "y": [50, 300, 50], "selected": "K"},
                     "Down a group each element has one more shell, and the filled inner shells shield the outer electrons from the "
                     "nucleus, so the atoms get larger: Li 152 pm to Cs 262 pm, F 64 pm to I 133 pm. A halogen is always smaller "
                     "than the alkali metal of its period. Tap a point."),
    "Fig. 3.5": ({"property": "ie1", "z_range": [1, 60], "labels": "peaks", "x": [0, 60, 10], "y": [0, 2500, 500], "selected": "Ne"},
                 "The pattern repeats: peaks at the noble gases, whose closed shells hold their electrons tightly, and minima at "
                 "the alkali metals, whose single outer electron is far out and shielded (and why they are so reactive). Tap any "
                 "point: each peak or dip has a reason."),
    "Fig. 3.6 (b)": ({"property": "ie1", "series": [ALKALI], "labels": "value", "x": [0, 60, 10], "y": [350, 550, 50], "selected": "Na"},
                     "Down group 1 the outer s electron is one shell farther out each time and better shielded, so less energy "
                     "removes it: Li 520, Na 496, K 419, Rb 403, Cs 374 kJ mol⁻¹."),
    "Fig. 3.6 (a)": ({"property": "ie1", "series": [PERIOD2 + ["Ne"]], "labels": "value", "x": [0, 10, 2], "y": [500, 2500, 500], "selected": "B"},
                     "Across period 2 ΔᵢH rises from 520 (Li) to 2080 kJ mol⁻¹ (Ne) because the nuclear charge outweighs the "
                     "shielding. Two dips break the rise. Boron (801) is below beryllium (899): its electron comes from 2p, which "
                     "penetrates less than 2s. Oxygen (1314) is below nitrogen (1402): its fourth 2p electron is paired, and the "
                     "repulsion makes it easier to remove. Tap B and O."),
    "Fig. 3.7": ({"view": "trends", "trend": "ionization_enthalpy"},
                 "Each arrow points the way a property increases. Tap an arrow: the table is coloured by that property's real "
                 "values. Ionization enthalpy, electronegativity and electron gain enthalpy rise towards the top right; atomic "
                 "radius and metallic character rise towards the bottom left."),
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
        fig = {"id": f"chem11-03-{suffix}", "book_ref": label, "origin": "textbook", "title": title,
               "caption": caption[0] if caption else (s.get("caption") or title), "section": s.get("section_number"),
               "topic_id": s.get("topic_id"), "subtopic_id": None, "page": s.get("page"), "tool": tool, "params": params,
               "status": "checked"}
        if label in EXPLORE:
            fig["explore"] = {"params": EXPLORE[label][0], "why": EXPLORE[label][1]}
        out.append(fig)
    # the book's order is by page; 3.6 (a) comes before 3.6 (b)
    out.sort(key=lambda f: (f["page"] or 0, f["book_ref"]))
    return out


def main():
    figures = build()
    bank = json.load(open(PATH, encoding="utf-8")) if os.path.exists(PATH) else {"schema": "qx-figure-bank/1", "chapter_id": CHAPTER, "figures": []}
    bank.setdefault("book", "NCERT Chemistry, Class 11 (Part I)")
    bank.setdefault("chapter", "Classification of Elements and Periodicity in Properties")
    bank["figures"] = figures + [f for f in bank.get("figures") or [] if f.get("origin") != "textbook"]
    os.makedirs(os.path.dirname(PATH), exist_ok=True)
    json.dump(bank, open(PATH, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    print(f"{len(figures)} textbook figures written to {os.path.relpath(PATH, ROOT)}")


if __name__ == "__main__":
    main()
