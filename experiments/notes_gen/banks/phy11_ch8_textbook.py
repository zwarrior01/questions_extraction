"""Textbook figures of NCERT Physics Class 11, Chapter 8 (Mechanical Properties of Solids) for the figure bank.

Each figure is a figure tool with the book's own values (figures-phys.js), so notes and questions can reuse it and the
notes can add sliders: the deformation follows the load (magnified on a log scale; the readout gives the true numbers).
Fig 8.4 is a photograph in the book; it is drawn here as the situation of Example 8.3. Tables 8.1–8.4 are checked
against the PDF pages. Writes the textbook entries into frontend/notes/data/figures/<chapter>.json, keeping any
figures collected from the notes; then run figure_bank.py <chapter> to check every figure and refresh the index.

    python experiments/notes_gen/banks/phy11_ch8_textbook.py
"""
import json
import os

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
CHAPTER = "dc50d588-a261-4d0e-a68c-5cff99b7cd20"
PATH = os.path.join(ROOT, "frontend", "notes", "data", "figures", f"{CHAPTER}.json")
# the database is not reachable everywhere; the bank names its chapter itself (an authored value wins)
META = {"chapter": "Mechanical Properties of Solids", "chapter_number": 8, "class": "Class 11", "subject": "Physics", "unit": None,
        "book": "NCERT Physics, Class 11 (Part II)"}


def fig(num, section, title, caption, tool, params, origin="textbook", **extra):
    """num: "8.2", "Table 8.1", or an id for a figure beyond the book ("example-8-1")."""
    if num.startswith("Table"):
        ref, fid = num, f"phy11-08-table-{num.split()[1].replace('.', '-')}"
    elif origin == "extra":
        ref, fid = None, f"phy11-08-{num}"
    else:
        ref, fid = f"Fig. {num}", f"phy11-08-fig-{num.replace('.', '-')}"
    return {"id": fid, "book_ref": ref, "origin": origin, "title": title, "caption": caption, "section": section,
            "topic_id": None, "subtopic_id": None, "tool": tool, "params": params, **extra}


# Example 8.1: structural steel rod, r = 10 mm, L = 1.0 m, 100 kN
ROD = {"kind": "tension", "F": 1.0e5, "A": 3.1416e-4, "L": 1.0, "material": "steel"}
# Fig 8.9 read off the book's grid: a straight line through (0.002, 150) to about (0.0038, 285), the top near 300
FIG_8_9 = {"curve": "points", "points": [[0, 0], [0.0038, 285], [0.004, 294], [0.0041, 296], [0.0042, 293], [0.0043, 286]], "straight": 1,
           "x": {"label": "Strain", "max": 0.0045, "ticks": 0.001, "scale": 1},
           "y": {"label": "Stress (10⁶ N m⁻²)", "max": 330, "ticks": 50, "scale": 1e6}, "grid": True, "at": 0.002}
# Fig 8.10 read off the book (drawn to the same scale, no numbers): strain and stress as fractions of the axes
FIG_8_10_A = [[0, 0], [0.107, 0.654], [0.164, 0.715], [0.27, 0.73], [0.45, 0.77], [0.63, 0.846], [0.68, 0.86], [0.72, 0.81]]
FIG_8_10_B = [[0, 0], [0.25, 0.846], [0.286, 0.885], [0.343, 0.823], [0.407, 0.846], [0.464, 0.83], [0.52, 0.85]]


def ab(points, name):
    return {"tool": "stress_strain", "caption": name,
            "params": {"curve": "points", "points": points, "x": {"label": "Strain", "max": 1}, "y": {"label": "Stress", "max": 1}, "name": name}}


TABLE_8_4 = [
    ["Tensile or\ncompressive\n(σ = F/A)", "Two equal and\nopposite forces\nperpendicular to\nopposite faces", "Elongation or\ncompression parallel\nto force direction\n(ΔL/L)\n(longitudinal strain)",
     "Yes", "No", "Y = (F L)/(A ΔL)", "Young's\nmodulus", "Solid"],
    ["Shearing\n(σ_s = F/A)", "Two equal and\nopposite forces\nparallel to opposite\nsurfaces; forces in\neach case such that\ntotal force and total\ntorque on the body\nvanishes",
     "Pure shear, θ", "Yes", "No", "G = F/(A θ)", "Shear modulus\nor modulus\nof rigidity", "Solid"],
    ["Hydraulic", "Forces perpendicular\neverywhere to the\nsurface, force per\nunit area (pressure)\nsame everywhere", "Volume change\n(compression or\nelongation)\n(ΔV/V)",
     "No", "Yes", "B = −p/(ΔV/V)", "Bulk\nmodulus", "Solid, liquid\nand gas"],
]

FIGURES = [
    fig("8.1", "8.2", "Tensile, shearing and hydraulic stress",
        "(a) A cylindrical body under tensile stress elongates by ΔL. (b) Shearing stress on a cylinder deforming it by an angle θ. "
        "(c) A body subjected to shearing stress. (d) A solid body under a stress normal to the surface at every point (hydraulic stress). "
        "The volumetric strain is ΔV/V, but there is no change in shape.",
        "panels", {"columns": 2, "panels": [
            {"tool": "stress_body", "caption": "tensile stress", "params": dict(ROD, values=False)},
            {"tool": "stress_body", "caption": "shearing stress on a cylinder", "params": {"kind": "shear", "F": 2.0e5, "A": 0.01, "L": 0.3, "material": "aluminium", "values": False}},
            {"tool": "stress_body", "caption": "a book pushed sideways", "params": {"kind": "book", "F": 50, "A": 0.03, "L": 0.04, "modulus": 0.01, "values": False}},
            {"tool": "stress_body", "caption": "hydraulic stress", "params": {"kind": "hydraulic", "p": 30, "material": "water", "values": False}}]}),
    fig("8.2", "8.4", "A typical stress–strain curve for a metal",
        "O to A: stress is proportional to strain (Hooke's law); A is the proportional limit. B is the yield point (elastic limit), "
        "stress σ_y. Loaded beyond B to C and unloaded, the wire returns along a line parallel to OA and keeps a permanent set. "
        "D is the ultimate tensile strength σ_u; the wire fractures at E. Move the point along the curve.",
        "stress_strain", {"curve": "metal", "at": 0.45, "unload": True}),
    fig("8.3", "8.4", "Stress–strain curve for the elastic tissue of the aorta",
        "Stress–strain curve for the elastic tissue of the aorta, the large tube (vessel) carrying blood from the heart. "
        "There is no straight part: the tissue stretches a lot under small stress and stiffens as it stretches, and it does not obey Hooke's law.",
        "stress_strain", {"curve": "tissue", "at": 0.8}),
    fig("8.4", "8.5.1", "Human pyramid in a circus (Example 8.3)",
        "The whole pyramid, 280 kg, rests on the legs of a 60 kg performer lying on his back. Each thighbone, 50 cm long with an effective "
        "radius of 2.0 cm, carries half of (280 − 60) × 9.8 N = 2156 N and is compressed by about 4.6 × 10⁻⁵ m. "
        "(The book shows a photograph; this is the same situation as a diagram.)",
        "human_pyramid", {"M": 280, "m": 60, "L_cm": 50, "r_cm": 2.0}),
    fig("Table 8.1", "8.5.1", "Young's moduli and yield strengths of some materials",
        "# Substance tested under compression. For metals Young's moduli are large: a large force gives a small change in length.",
        "table", {"columns": ["Substance", "Density ρ\n(kg m⁻³)", "Young's\nmodulus Y\n(10⁹ N m⁻²)", "Ultimate\nstrength σ_u\n(10⁶ N m⁻²)", "Yield\nstrength σ_y\n(10⁶ N m⁻²)"],
                  "first_column_bold": True,
                  "rows": [["Aluminium", "2710", "70", "110", "95"], ["Copper", "8890", "110", "400", "200"], ["Iron (wrought)", "7800–7900", "190", "330", "170"],
                           ["Steel", "7860", "200", "400", "250"], ["Glass#", "2190", "65", "50", "—"], ["Concrete", "2320", "30", "40", "—"],
                           ["Wood#", "525", "13", "50", "—"], ["Bone#", "1900", "9.4", "170", "—"], ["Polystyrene", "1050", "3", "48", "—"]]}),
    fig("Table 8.2", "8.5.2", "Shear moduli (G) of some common materials",
        "G in 10⁹ N m⁻² (GPa). The shear modulus is generally less than Young's modulus; for most materials G ≈ Y/3.",
        "table", {"columns": ["Material", "G (10⁹ N m⁻²\nor GPa)"], "first_column_bold": True,
                  "rows": [["Aluminium", "25"], ["Brass", "36"], ["Copper", "42"], ["Glass", "23"], ["Iron", "70"], ["Lead", "5.6"], ["Nickel", "77"],
                           ["Steel", "84"], ["Tungsten", "150"], ["Wood", "10"]]}),
    fig("8.5", "8.5.2", "A slab riveted to the floor, sheared by a force on its top (Example 8.4)",
        "A square lead slab of side 50 cm and thickness 10 cm, its lower edge riveted to the floor, with a shearing force of 9.0 × 10⁴ N on its "
        "narrow top face: A = 0.05 m², stress 1.80 × 10⁶ N m⁻², G = 5.6 × 10⁹ N m⁻², so the top edge moves Δx = 1.6 × 10⁻⁴ m = 0.16 mm. "
        "(The book's working writes 9.4 × 10⁴ N, a misprint: its 1.80 × 10⁶ N m⁻² and 0.16 mm follow from 9.0 × 10⁴ N.)",
        "shear_slab", {"F": 9.0e4, "side": 0.5, "thickness": 0.1, "material": "lead"}),
    fig("Table 8.3", "8.5.3", "Bulk moduli (B) of some common materials",
        "B in 10⁹ N m⁻² (GPa). Solids are the least compressible and gases the most: the bulk modulus of air is about 10⁴ times smaller than water's.",
        "table", {"columns": ["", "Material", "B (10⁹ N m⁻² or GPa)"], "first_column_bold": True,
                  "rows": [["Solids", "Aluminium", "72"], ["", "Brass", "61"], ["", "Copper", "140"], ["", "Glass", "37"], ["", "Iron", "100"], ["", "Nickel", "260"],
                           ["", "Steel", "160"], ["Liquids", "Water", "2.2"], ["", "Ethanol", "0.9"], ["", "Carbon disulphide", "1.56"], ["", "Glycerine", "4.76"],
                           ["", "Mercury", "25"], ["Gases", "Air (at STP)", "1.0 × 10⁻⁴"]]}),
    fig("Table 8.4", "8.5.3", "Stress, strain and various elastic moduli",
        "The three kinds of stress, the strain each produces, whether shape or volume changes, the modulus and the states of matter it applies to.",
        "table", {"columns": ["Type of\nstress", "Stress", "Strain", "Change in\nshape", "Change in\nvolume", "Elastic\nmodulus", "Name of\nmodulus", "State of\nmatter"],
                  "first_column_bold": True, "rows": TABLE_8_4}),
    fig("8.6", "8.6", "A beam supported at the ends and loaded at the centre",
        "A bar of length l, breadth b and depth d loaded at the centre by a load W sags by δ = W l³/(4bd³Y) (Eq. 8.16). "
        "Increasing the depth reduces the sag most: δ ∝ 1/d³ but only ∝ 1/b. Try the sliders.",
        "beam_bending", {"W": 500, "l": 1.0, "b": 0.04, "d": 0.02, "material": "steel", "values": False}),
    fig("8.7", "8.6", "Different cross-sectional shapes of a beam",
        "(a) Rectangular section of a bar; (b) a thin bar and how it can buckle; (c) commonly used section for a load-bearing bar: "
        "enough depth to prevent bending, a large load-bearing surface, and less weight.",
        "panels", {"columns": 3, "panels": [
            {"tool": "beam_section", "caption": "rectangular section", "params": {"shape": "bar", "b": 4, "d": 12, "values": False}},
            {"tool": "beam_section", "caption": "a thin bar buckles", "params": {"shape": "thin"}},
            {"tool": "beam_section", "caption": "I-section", "params": {"shape": "i_section", "b": 10, "d": 20, "web": 1.5, "flange": 2, "values": False}}]}),
    fig("8.8", "8.6", "Pillars or columns",
        "(a) A pillar with rounded ends, (b) a pillar with distributed ends. The one with distributed ends supports more load.",
        "panels", {"columns": 2, "panels": [
            {"tool": "pillar", "caption": "rounded ends", "params": {"ends": "rounded"}},
            {"tool": "pillar", "caption": "distributed ends", "params": {"ends": "distributed"}}]}),
    fig("8.9", "Exercises", "Stress–strain curve of a material (Exercise 8.2)",
        "The stress–strain curve for a given material: read Young's modulus from the slope of the straight part and the approximate yield strength "
        "from where it ends (Exercise 8.2).",
        "stress_strain", FIG_8_9),
    fig("8.10", "Exercises", "Stress–strain graphs of materials A and B (Exercise 8.3)",
        "The stress–strain graphs for materials A and B, drawn to the same scale: which has the greater Young's modulus, and which is stronger?",
        "panels", {"columns": 2, "letters": False, "panels": [ab(FIG_8_10_A, "A"), ab(FIG_8_10_B, "B")]}),
    fig("8.11", "Exercises", "A steel and a brass wire loaded with 4.0 kg and 6.0 kg (Exercise 8.5)",
        "Two wires of diameter 0.25 cm: the steel wire, 1.5 m long, carries both masses (10 kg); the brass wire, 1.0 m long, carries 6.0 kg.",
        "hanging_wires", {"wires": [{"L": 1.5, "d_mm": 2.5, "material": "steel", "name": "Steel", "m": 4.0},
                                    {"L": 1.0, "d_mm": 2.5, "material": "brass", "name": "Brass", "m": 6.0}]}),
    # beyond the book: the worked examples and ideas of the chapter that have no figure of their own
    fig("elastic-plastic", "8.1", "Elastic or plastic: a spring and a lump of putty",
        "Pulled and let go, a helical spring regains its length: elastic deformation. Pressed and let go, putty keeps the dent: plastic deformation. "
        "Play it to see the force put on and taken off.",
        "elastic_plastic", {"kind": "compare"}, origin="extra"),
    fig("atoms-springs", "8.1", "Atoms joined by spring-like bonds",
        "A solid pictured as atoms joined by bonds that act like springs: pulled, the bonds stretch and pull back on the atoms (the restoring force); "
        "let go, the solid returns to its shape.",
        "elastic_plastic", {"kind": "lattice"}, origin="extra"),
    fig("tensile-test", "8.4", "A tensile test: the wire and its stress–strain curve",
        "Played, the force rises step by step: the point climbs the curve while the test wire beside it lengthens; past D the wire necks, and at E it breaks.",
        "stress_strain", {"curve": "metal", "specimen": True, "regions": True}, origin="extra"),
    fig("example-8-1", "8.5.1", "A steel rod stretched by 100 kN (Example 8.1)",
        "A structural steel rod of radius 10 mm and length 1.0 m stretched by 100 kN: stress 3.18 × 10⁸ N m⁻², strain 1.59 × 10⁻³, elongation 1.59 mm.",
        "stress_body", ROD, origin="extra"),
    fig("example-8-2", "8.5.1", "A copper and a steel wire end to end (Example 8.2)",
        "A copper wire 2.2 m long and a steel wire 1.6 m long, both 3.0 mm in diameter, connected end to end carry the same load: "
        "a load of about 1.8 × 10² N stretches the pair by 0.70 mm.",
        "hanging_wires", {"wires": [{"L": 2.2, "d_mm": 3.0, "material": "copper", "name": "Copper"}, {"L": 1.6, "d_mm": 3.0, "material": "steel", "name": "Steel"}],
                          "F": 180}, origin="extra"),
    fig("example-8-5", "8.5.3", "Water at the bottom of the Indian Ocean (Example 8.5)",
        "3000 m of water presses with p = hρg = 3 × 10⁷ N m⁻² on the bottom layer; with B = 2.2 × 10⁹ N m⁻² its fractional compression is ΔV/V = 1.36 × 10⁻².",
        "stress_body", {"kind": "hydraulic", "p": 30, "material": "water"}, origin="extra"),
    fig("poisson-ratio", "8.5.4", "Poisson's ratio: a stretched wire gets thinner",
        "The lateral strain Δd/d is proportional to the longitudinal strain ΔL/L; their ratio is Poisson's ratio, 0.28 to 0.30 for steels.",
        "stress_body", dict(ROD, poisson=0.29), origin="extra"),
    fig("elastic-energy", "8.5.5", "Elastic potential energy per unit volume u = ½σε",
        "The energy stored per unit volume of a stretched wire is the area under the straight part of its stress–strain graph, u = ½ × stress × strain (Eq. 8.14).",
        "stress_strain", dict(FIG_8_9, energy=True), origin="extra"),
    fig("crane-rope", "8.6", "How thick should a crane's steel rope be? (Eq. 8.15)",
        "To lift 10 tonnes without deforming the rope permanently, the stress must stay below the yield strength, about 300 × 10⁶ N m⁻²: "
        "A ≥ Mg/σ_y = 3.3 × 10⁻⁴ m², a radius of about 1 cm. With a safety factor of ten in the load, a radius of about 3 cm is used.",
        "hanging_wires", {"wires": [{"L": 10, "d_mm": 20.5, "material": "steel", "name": "steel rope", "m": 10000}], "yield_MPa": 300}, origin="extra"),
    fig("i-section-meter", "8.6", "An I-section against a solid block of the same breadth and depth",
        "The I-section keeps most of the bending stiffness of a solid b × d block for a fraction of its weight: the flanges, far from the middle, do most of the work.",
        "beam_section", {"shape": "i_section", "b": 10, "d": 20, "web": 1.5, "flange": 2, "meter": True}, origin="extra"),
    fig("pillar-compare", "8.6", "Rounded ends and distributed ends under the same load",
        "Under the same 500 kN load, a rounded end touches the floor over a small patch and the stress there is about 44 times that under a distributed end.",
        "pillar", {"ends": "compare", "W": 500, "D": 0.5}, origin="extra"),
    fig("mountain-height", "8.6", "Why no mountain is much higher than 10 km",
        "The rock at the base of a mountain of height h carries a stress hρg. With an elastic limit of about 30 × 10⁷ N m⁻² and ρ = 3 × 10³ kg m⁻³, "
        "h_max = σ/(ρg) ≈ 10 km, a little above Mt. Everest (8.85 km).",
        "mountain", {"sigma": 3, "rho": 3000}, origin="extra"),
]


def main():
    bank = json.load(open(PATH, encoding="utf-8")) if os.path.exists(PATH) else {"schema": "qx-figure-bank/1", "chapter_id": CHAPTER, "figures": []}
    bank.update(META)
    bank["figures"] = FIGURES + [f for f in bank.get("figures") or [] if f.get("origin") not in ("textbook", "extra")]
    os.makedirs(os.path.dirname(PATH), exist_ok=True)
    json.dump(bank, open(PATH, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    print(f"{sum(f['origin'] == 'textbook' for f in FIGURES)} textbook and {sum(f['origin'] == 'extra' for f in FIGURES)} beyond-the-book figures written to {os.path.relpath(PATH, ROOT)}")


if __name__ == "__main__":
    main()
