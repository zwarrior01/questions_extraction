"""Textbook figures of NCERT Chemistry Class 11, Chapter 4 (Chemical Bonding and Molecular Structure).

All 22 figures of the book, each drawn by a figure tool (figures-chem.js: bond_radii, resonance, vsepr, h2_bond,
orbital_overlap, hybrid_orbitals, mo_diagram, h_bond). Pages, sections and topics come from
backend/data/textbook_figures/<chapter>.json (saved from the textbook_figures table); the extracted captions there are
mostly just the label, so the book's captions are written here. Writes frontend/notes/data/figures/<chapter>.json,
keeping figures collected from notes; then run figure_bank.py <chapter> to check every figure and refresh the index.

    python experiments/notes_gen/banks/chem11_ch4_textbook.py
"""
import json
import os

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
CHAPTER = "89087082-8c54-474e-a7b2-6ecf46e022e2"
PATH = os.path.join(ROOT, "frontend", "notes", "data", "figures", f"{CHAPTER}.json")
SOURCE = os.path.join(ROOT, "backend", "data", "textbook_figures", f"{CHAPTER}.json")


def hyb(mol, caption_a="", caption_b=""):
    return {"columns": 2, "panels": [{"tool": "hybrid_orbitals", "params": {"molecule": mol, "view": "formation"}, "caption": caption_a},
                                     {"tool": "hybrid_orbitals", "params": {"molecule": mol, "view": "molecule"}, "caption": caption_b}]}


# book label → (bank id suffix, short title, tool, params, the book's caption)
FIGS = [
    ("Fig. 4.1", "fig-4-1", "Bond length R = rA + rB", "bond_radii", {"view": "bond_length"},
     "The bond length in a covalent molecule AB. R = rA + rB (R is the bond length and rA and rB are the covalent radii of atoms A and B)."),
    ("Fig. 4.2", "fig-4-2", "Covalent and van der Waals radii of chlorine", "bond_radii", {"view": "chlorine"},
     "Covalent and van der Waals radii in a chlorine molecule. The inner circles correspond to the size of the chlorine atom (r_vdw and r_c are van der Waals and covalent radii respectively)."),
    ("Fig. 4.3", "fig-4-3", "Resonance in O₃", "resonance", {"molecule": "O3", "show": "both"},
     "Resonance in the O₃ molecule (structures I and II represent the two canonical forms while the structure III is the resonance hybrid)."),
    ("Fig. 4.4", "fig-4-4", "Resonance in CO₃²⁻", "resonance", {"molecule": "CO3"},
     "Resonance in CO₃²⁻; I, II and III represent the three canonical forms."),
    ("Fig. 4.5", "fig-4-5", "Resonance in CO₂", "resonance", {"molecule": "CO2", "style": "dots", "lengths": False},
     "Resonance in CO₂ molecule; I, II and III represent the three canonical forms."),
    ("Fig. 4.6", "fig-4-6", "Shapes when the central atom has no lone pair", "panels",
     {"columns": 2, "letters": False, "panels": [{"tool": "vsepr", "params": {"molecule": m}, "caption": c} for m, c in
                                                   [("BeCl2", ""), ("BF3", ""), ("CH4", ""), ("PCl5", "")]]},
     "The shapes of molecules in which the central atom has no lone pair."),
    ("Fig. 4.7", "fig-4-7", "Attraction and repulsion as H₂ forms", "h2_bond", {"view": "forces"},
     "Forces of attraction and repulsion during the formation of the H₂ molecule."),
    ("Fig. 4.8", "fig-4-8", "Potential energy curve of H₂", "h2_bond", {"view": "energy"},
     "The potential energy curve for the formation of the H₂ molecule as a function of internuclear distance of the H atoms. The minimum in the curve corresponds to the most stable state of H₂."),
    ("Fig. 4.9", "fig-4-9", "Positive, negative and zero overlap", "orbital_overlap", {},
     "Positive, negative and zero overlaps of s and p atomic orbitals."),
    ("Fig. 4.10", "fig-4-10", "sp hybrids and BeCl₂", "panels", hyb("BeCl2", "sp hybrids from s and p", "the linear BeCl₂ molecule"),
     "(a) Formation of sp hybrids from s and p orbitals; (b) Formation of the linear BeCl₂ molecule."),
    ("Fig. 4.11", "fig-4-11", "sp² hybrids and BCl₃", "panels", hyb("BCl3", "sp² hybrids", "BCl₃"),
     "Formation of sp² hybrids and the BCl₃ molecule."),
    ("Fig. 4.12", "fig-4-12", "sp³ hybrids and CH₄", "panels", hyb("CH4", "sp³ hybrids from s, px, py, pz", "CH₄"),
     "Formation of sp³ hybrids by the combination of s, px, py and pz atomic orbitals of carbon and the formation of the CH₄ molecule."),
    ("Fig. 4.13", "fig-4-13", "Formation of NH₃", "hybrid_orbitals", {"molecule": "NH3"}, "Formation of the NH₃ molecule."),
    ("Fig. 4.14", "fig-4-14", "Formation of H₂O", "hybrid_orbitals", {"molecule": "H2O"}, "Formation of the H₂O molecule."),
    ("Fig. 4.15", "fig-4-15", "σ and π bonds in ethene", "hybrid_orbitals", {"molecule": "C2H4"}, "Formation of sigma and pi bonds in ethene."),
    ("Fig. 4.16", "fig-4-16", "σ and π bonds in ethyne", "hybrid_orbitals", {"molecule": "C2H2"}, "Formation of sigma and pi bonds in ethyne."),
    ("Fig. 4.17", "fig-4-17", "Trigonal bipyramidal PCl₅", "vsepr", {"molecule": "PCl5", "view": "polyhedron"}, "Trigonal bipyramidal geometry of the PCl₅ molecule."),
    ("Fig. 4.18", "fig-4-18", "Octahedral SF₆", "vsepr", {"molecule": "SF6", "view": "polyhedron"}, "Octahedral geometry of the SF₆ molecule."),
    ("Fig. 4.19", "fig-4-19", "Bonding and antibonding molecular orbitals", "mo_diagram", {"view": "pair"},
     "Formation of bonding (σ) and antibonding (σ*) molecular orbitals by the linear combination of atomic orbitals ψA and ψB centred on two atoms A and B respectively."),
    ("Fig. 4.20", "fig-4-20", "Shapes of bonding and antibonding MOs", "mo_diagram", {"view": "contours"},
     "Contours and energies of bonding and antibonding molecular orbitals formed through combinations of (a) 1s atomic orbitals; (b) 2pz atomic orbitals and (c) 2px atomic orbitals."),
    ("Fig. 4.21", "fig-4-21", "MO occupancy and properties, B₂ to Ne₂", "mo_diagram", {"view": "second_row"},
     "MO occupancy and molecular properties for B₂ through Ne₂."),
    ("Fig. 4.22", "fig-4-22", "Intramolecular hydrogen bond in o-nitrophenol", "h_bond", {"view": "ortho"},
     "Intramolecular hydrogen bonding in the o-nitrophenol molecule."),
]

# book label → the understanding version (taps, sliders) and why it looks as it does, written from the chapter's text
EXPLORE = {
    "Fig. 4.1": ({"view": "bond_length", "a": "H", "b": "Cl", "chips": True},
                 "A bond length is the distance between the two nuclei, and it is close to the sum of the two covalent radii. "
                 "For H–Cl that sum is 37 + 99 = 136 pm, but the measured bond is 127 pm: the bond is polar, and the partial "
                 "charges pull the atoms closer. Compare other pairs to see when rA + rB works well."),
    "Fig. 4.2": ({"view": "chlorine", "chips": True},
                 "Inside a Cl₂ molecule the nuclei are 198 pm apart, so the covalent radius is 99 pm. Two Cl atoms in "
                 "neighbouring molecules can only touch: their nuclei stay 360 pm apart, so the van der Waals radius, the "
                 "atom's size when it is not bonded, is 180 pm."),
    "Fig. 4.3": ({"molecule": "O3", "show": "both", "selected": 0},
                 "Each canonical form has one O–O single bond (148 pm) and one O=O double bond (121 pm), but both bonds in "
                 "real ozone measure 128 pm. The molecule is the hybrid III, never I or II. Tap a form to see its formal "
                 "charges (+1 on the middle O, −1 on the singly bonded end); every form has the same 18 valence electrons."),
    "Fig. 4.4": ({"molecule": "CO3", "selected": 0},
                 "Three equally good structures put the C=O double bond on a different oxygen each time. The real ion is "
                 "their average: each C–O bond has bond order 4/3, and each oxygen carries −2/3 of a charge. Tap a form to "
                 "see where its two −1 formal charges sit."),
    "Fig. 4.5": ({"molecule": "CO2", "lengths": True, "selected": 1},
                 "The measured C–O bonds in CO₂ are 115 pm, between a C=O double bond (121 pm) and a C≡O triple bond "
                 "(110 pm). So CO₂ is a hybrid of I, II and III. Forms II and III put + and − formal charges on the two "
                 "oxygens; tap a form to see them."),
    "Fig. 4.6": ({"molecule": "PCl5", "turn": 30},
                 "Electron pairs around the central atom keep as far apart as they can: 2 pairs give a line (180°), 3 a "
                 "triangle (120°), 4 a tetrahedron (109.5°), 5 a trigonal bipyramid (90° and 120°). Turn the molecule to "
                 "see that PCl₅'s axial and equatorial bonds are not alike."),
    "Fig. 4.7": ({"view": "both", "r_pm": 120},
                 "When two H atoms come close, new forces appear: each nucleus pulls the other atom's electron (attraction), "
                 "and the two nuclei, and the two electrons, push apart (repulsion). Slide the distance: far apart "
                 "attraction wins; at 74 pm the two balance; closer than that repulsion takes over."),
    "Fig. 4.8": ({"view": "energy", "r_pm": 74},
                 "The energy falls as the atoms approach and reaches its lowest value, −435.8 kJ mol⁻¹, at 74 pm: that is "
                 "the bond length, and 435.8 kJ is needed to break one mole of H₂ bonds. Slide the distance to see the "
                 "energy climb steeply when the nuclei are pushed closer."),
    "Fig. 4.9": ({"pair": "pz_pz", "angle": 0},
                 "A bond forms only where orbitals of the same sign (phase) meet: positive overlap. Opposite signs give "
                 "negative overlap, and an orbital at right angles gives zero overlap because its + and − halves cancel. "
                 "Turn the right orbital: the overlap follows cos θ, falling to zero at 90°. Tap to flip its phase."),
    "Fig. 4.10": ({"molecule": "BeCl2", "view": "all", "turn": 25},
                  "Be (2s²) promotes one 2s electron to 2p, then mixes the 2s and one 2p into two equal sp hybrids pointing "
                  "opposite ways (180°). Each overlaps a Cl 2p orbital end on, giving two σ bonds and a linear BeCl₂."),
    "Fig. 4.11": ({"molecule": "BCl3", "view": "all", "turn": 25},
                  "B (2s² 2p¹) promotes one electron and mixes 2s with two 2p orbitals: three sp² hybrids in a plane at "
                  "120°. Each holds one electron and bonds to a Cl, so BCl₃ is trigonal planar."),
    "Fig. 4.12": ({"molecule": "CH4", "view": "all", "turn": 25},
                  "C (2s² 2p²) promotes a 2s electron and mixes 2s with all three 2p orbitals: four sp³ hybrids (25% s, "
                  "75% p) pointing to the corners of a tetrahedron, 109.5° apart. Each overlaps an H 1s orbital: four equal "
                  "C–H σ bonds."),
    "Fig. 4.13": ({"molecule": "NH3", "view": "all", "turn": 25},
                  "N also uses four sp³ hybrids, but one holds a lone pair. The lone pair repels the bond pairs more than "
                  "they repel each other, so the H–N–H angle closes from 109.5° to 107°: a pyramid."),
    "Fig. 4.14": ({"molecule": "H2O", "view": "all", "turn": 25},
                  "O uses four sp³ hybrids: two hold lone pairs and two bond to H. Two lone pairs push harder still, so the "
                  "H–O–H angle closes to 104.5°: a bent molecule."),
    "Fig. 4.15": ({"molecule": "C2H4", "view": "all", "turn": 20},
                  "Each C is sp²: three hybrids make σ bonds (two to H, one to the other C) in one plane at 120°. The "
                  "unhybridised 2p orbitals stand up from that plane and overlap side by side above and below it: one π "
                  "bond. C=C is one σ plus one π."),
    "Fig. 4.16": ({"molecule": "C2H2", "view": "all", "turn": 20},
                  "Each C is sp: two hybrids at 180° make the C–H and C–C σ bonds in a line. The two unhybridised 2p "
                  "orbitals on each C overlap side by side in two planes at right angles: two π bonds. C≡C is one σ plus two π."),
    "Fig. 4.17": ({"molecule": "PCl5", "view": "polyhedron", "turn": 20},
                  "P uses five sp³d hybrids. Three equatorial bonds lie in a plane at 120°; two axial bonds stand at 90° to "
                  "it. The axial bonds feel more repulsion, so they are slightly longer and weaker."),
    "Fig. 4.18": ({"molecule": "SF6", "view": "polyhedron", "turn": 20},
                  "S uses six sp³d² hybrids pointing to the corners of an octahedron: every F–S–F angle is 90° (or 180° "
                  "across), and all six S–F bonds are alike."),
    "Fig. 4.19": ({"view": "pair", "molecule": "He2", "chips": True},
                  "Two atomic orbitals combine into two molecular orbitals: ψA + ψB (bonding, lower in energy) and ψA − ψB "
                  "(antibonding, higher). H₂ puts both electrons in σ: bond order 1. Here is He₂: its four electrons fill σ "
                  "and σ*, so bond order (2 − 2)/2 = 0 and He₂ does not exist. Try H₂⁺ and He₂⁺."),
    "Fig. 4.20": ({"view": "contours", "row": "2px"},
                  "Adding the wave functions piles electron density between the nuclei (bonding); subtracting puts a node "
                  "there (antibonding). Head-on 1s or 2pz overlap gives σ orbitals, round about the axis; side-by-side 2px "
                  "overlap gives π orbitals, with density above and below the axis."),
    "Fig. 4.21": ({"view": "second_row", "molecule": "O2"},
                  "Fill the MOs in order, two electrons per box, singly first in the π pair (Hund). Bond order = (Nb − Na)/2 "
                  "rises from B₂ (1) to N₂ (3), then falls to Ne₂ (0); bond energy follows it and bond length goes the other "
                  "way. O₂ ends with two unpaired π* electrons: it is paramagnetic, which a Lewis structure cannot explain. "
                  "Tap a column."),
    "Fig. 4.22": ({"view": "para", "chips": True},
                  "In o-nitrophenol the O–H hydrogen bonds to an oxygen of the NO₂ group in the same molecule "
                  "(intramolecular). In p-nitrophenol the groups are too far apart, so the H bond joins neighbouring "
                  "molecules (intermolecular). Holding molecules together raises the boiling point, so p-nitrophenol boils "
                  "higher and o-nitrophenol is more volatile."),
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
    for label, suffix, title, tool, params, caption in FIGS:
        s = src[label]
        fig = {"id": f"chem11-04-{suffix}", "book_ref": label, "origin": "textbook", "title": title, "caption": caption,
               "section": s.get("section_number"), "topic_id": s.get("topic_id"), "subtopic_id": None, "page": s.get("page"),
               "tool": tool, "params": params, "status": "checked"}
        if label in EXPLORE:
            ex_params, why = EXPLORE[label]
            # a book figure drawn as panels gets its explore version from the tool it is made of
            fig["explore"] = {"params": ex_params, "why": why}
            if tool == "panels":
                fig["explore"]["tool"] = params["panels"][0]["tool"]
        out.append(fig)
    return out


def main():
    figures = build()
    bank = json.load(open(PATH, encoding="utf-8")) if os.path.exists(PATH) else {"schema": "qx-figure-bank/1", "chapter_id": CHAPTER, "figures": []}
    bank.setdefault("book", "NCERT Chemistry, Class 11 (Part I)")
    bank.setdefault("chapter", "Chemical Bonding and Molecular Structure")
    bank["figures"] = figures + [f for f in bank.get("figures") or [] if f.get("origin") != "textbook"]
    os.makedirs(os.path.dirname(PATH), exist_ok=True)
    json.dump(bank, open(PATH, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    print(f"{len(figures)} textbook figures written to {os.path.relpath(PATH, ROOT)}")


if __name__ == "__main__":
    main()
