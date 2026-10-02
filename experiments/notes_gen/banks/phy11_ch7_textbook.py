"""Textbook figures of NCERT Physics Class 11, Chapter 7 (Gravitation) for the figure bank.

Each figure is a figure tool with the book's own values (figures-phys.js), so notes and questions can reuse it and the
notes can add sliders and animation (the orbits play: equal areas in equal times). Writes the textbook entries into
frontend/notes/data/figures/<chapter>.json, keeping any figures collected from the notes; then run
figure_bank.py <chapter> to check every figure and refresh the index.

    python experiments/notes_gen/banks/phy11_ch7_textbook.py
"""
import json
import os

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
CHAPTER = "002ac91b-31ff-47fa-8e9e-8c008f559dcc"
PATH = os.path.join(ROOT, "frontend", "notes", "data", "figures", f"{CHAPTER}.json")


def fig(num, section, title, caption, tool, params, **extra):
    """num: "7.2", "7.1a" (a part) or "Table 7.1"."""
    if num.startswith("Table"):
        ref, fid = num, f"phy11-07-table-{num.split()[1].replace('.', '-')}"
    else:
        part = num[-1] if num[-1].isalpha() else ""
        ref = f"Fig. {num[:-1]} ({part})" if part else f"Fig. {num}"
        fid = f"phy11-07-fig-{num.replace('.', '-')}"
    return {"id": fid, "book_ref": ref, "origin": "textbook", "title": title, "caption": caption, "section": section,
            "topic_id": None, "subtopic_id": None, "tool": tool, "params": params, **extra}


def mass(id_, at, label=None, **kw):
    return {"id": id_, "at": at, **({"label": label} if label else {}), **kw}


# Fig 7.4: positions read off the book's figure (m₁ at the origin)
FIG_7_4 = {
    "masses": [mass("one", [0, 0], "m_1", pos="e"), mass("two", [0.45, 1.75], "m_2", pos="ne"), mass("three", [-2.45, 0.2], "m_3", pos="nw"),
               mass("four", [-0.65, -1.35], "m_4", pos="sw")],
    "arrows": [{"from": "one", "to": "two", "label": "F_12", "label_pos": "w"},
               {"from": "one", "to": "two", "frac": 0.55, "label": "$\\hat{r}_{12} = (-\\hat{r}_{21})$", "label_pos": "e"},
               {"from": "one", "to": "three", "label": "F_13", "label_pos": "s"},
               {"from": "one", "to": "three", "frac": 0.45, "label": "$\\hat{r}_{13} = (-\\hat{r}_{31})$", "label_pos": "n"},
               {"from": "one", "to": "four", "label": "F_14", "label_pos": "w"},
               {"from": "one", "to": "four", "frac": 0.45, "label": "$\\hat{r}_{14} = (-\\hat{r}_{41})$", "label_pos": "e"}]}

# Fig 7.5 (Example 7.2): equal masses m at A, B, C; 2m at the centroid G, AG = BG = CG = 1 m
FIG_7_5 = {
    "masses": [mass("A", [0, 1], "A", m=1, pos="nw", color="v"), mass("B", [-0.8660254, -0.5], "B", m=1, pos="nw", color="v"),
               mass("C", [0.8660254, -0.5], "C", m=1, pos="ne", color="v"), mass("G", [0, 0], "G", m=2, pos="w", color="pencil")],
    "edges": [["A", "B"], ["B", "C"], ["C", "A"]],
    "axes": {"at": "G", "len": 1.15, "x": "x", "y": "y"},
    "arrows": [{"from": "G", "to": "A", "frac": 0.6, "color": "v", "dashed": True}, {"from": "G", "to": "B", "frac": 0.6, "color": "v", "dashed": True},
               {"from": "G", "to": "C", "frac": 0.6, "color": "v", "dashed": True}],
    "arcs": [{"at": "G", "from": -30, "to": 0, "r": 34, "label": "30°"}],
    "texts": [{"at": [0.09, 1.0], "text": "m"}, {"at": [-0.97, -0.62], "text": "m", "anchor": "end"}, {"at": [0.97, -0.62], "text": "m"},
              {"at": [0.07, 0.07], "text": "2m"}],
    "resultant": "G"}

# Fig 7.9 (Example 7.3): four masses m at the corners of a square of side l
FIG_7_9 = {
    "masses": [mass("a", [0, 1], "m", pos="nw"), mass("b", [1, 1], "m", pos="ne"), mass("c", [1, 0], "m", pos="se"), mass("d", [0, 0], "m", pos="sw")],
    "edges": [["a", "b"], ["b", "c"], ["c", "d"], ["d", "a"]], "dotted": [["a", "c"], ["b", "d"]],
    "arrows": [{"from": "a", "to": [0.5, 0.5], "label": "r", "label_frac": 0.4}], "texts": [{"at": [0.5, 1.07], "text": "l", "anchor": "middle"}]}

FIGURES = [
    fig("7.1a", "7.2", "An ellipse traced out by a planet around the Sun",
        "The closest point is P and the farthest point is A; P is called the perihelion and A the aphelion. The semi-major axis is half the distance AP.",
        "kepler_orbit", {"e": 0.5, "mode": "axes"}),
    fig("7.1b", "7.2", "Drawing an ellipse",
        "A string has its ends fixed at F₁ and F₂. The tip of a pencil holds the string taut and is moved around; F₁T + TF₂ stays the same.",
        "ellipse_draw", {"e": 0.7, "phi": 70}),
    fig("7.2", "7.2", "Law of areas: equal areas in equal times",
        "The planet P moves around the Sun in an elliptical orbit. The shaded area is the area ΔA swept out in a small interval of time Δt; "
        "in the same Δt near the Sun the radius sweeps an equal but shorter, wider area. Play it to see the planet speed up near the Sun.",
        "kepler_orbit", {"e": 0.6, "mode": "areas"}),
    fig("Table 7.1", "7.2", "Data from measurement of planetary motions confirm Kepler’s law of periods",
        "a = semi-major axis in units of 10¹⁰ m; T = time period of revolution in years; Q = T²/a³ in units of 10⁻³⁴ y² m⁻³ — nearly the same for every planet.",
        "table", {"columns": ["Planet", "a", "T", "Q"], "first_column_bold": True,
                  "rows": [["Mercury", "5.79", "0.24", "2.95"], ["Venus", "10.8", "0.615", "3.00"], ["Earth", "15.0", "1", "2.96"], ["Mars", "22.8", "1.88", "2.98"],
                           ["Jupiter", "77.8", "11.9", "3.01"], ["Saturn", "143", "29.5", "2.98"], ["Uranus", "287", "84", "2.98"], ["Neptune", "450", "165", "2.99"]]}),
    fig("7.3", "7.3", "Gravitational force on m₁ due to m₂ is along r",
        "Gravitational force on m₁ due to m₂ is along r, where the vector r is (r₂ − r₁).",
        "position_vectors_3d", {}),
    fig("7.4", "7.3", "Superposition of gravitational forces",
        "Gravitational force on point mass m₁ is the vector sum of the gravitational forces exerted by m₂, m₃ and m₄.",
        "point_masses", FIG_7_4),
    fig("7.5", "7.3", "Three equal masses at the vertices of a triangle, 2m at the centroid (Example 7.2)",
        "Three equal masses are placed at the three vertices of the △ABC. A mass 2m is placed at the centroid G; the net force on it is zero. "
        "Double the mass at A to see Example 7.2 (b).",
        "point_masses", FIG_7_5, controls=["masses.0.m"]),
    fig("7.6", "7.4", "Schematic drawing of Cavendish’s experiment",
        "S₁ and S₂ are large spheres kept on either side (shown shaded) of the masses at A and B. When the big spheres are taken to the other side "
        "of the masses (shown by dotted circles), the bar AB rotates a little since the torque reverses direction.",
        "cavendish", {}),
    fig("7.7", "7.5", "A mass in a mine at a depth d",
        "The mass m is in a mine located at a depth d below the surface of the Earth of mass M_E and radius R_E. We treat the Earth to be spherically symmetric.",
        "earth_g", {"mode": "depth", "d": 2400, "style": "mine"}),
    fig("7.8a", "7.6", "g at a height h above the surface of the Earth",
        "g at a height h above the surface of the Earth: g(h) = GM_E/(R_E + h)², which is about g(1 − 2h/R_E) when h ≪ R_E.",
        "earth_g", {"mode": "height", "h": 5500}),
    fig("7.8b", "7.6", "g at a depth d",
        "g at a depth d. In this case only the smaller sphere of radius (R_E − d) contributes to g: g(d) = g(1 − d/R_E).",
        "earth_g", {"mode": "depth", "d": 2400, "style": "shell"}),
    fig("7.9", "7.7", "Four masses at the corners of a square (Example 7.3)",
        "Four masses m at the corners of a square of side l: four pairs at distance l and two diagonal pairs at distance √2 l; r = √2 l/2 to the centre.",
        "point_masses", FIG_7_9),
    fig("7.10", "7.8", "Two spheres M and 4M and the neutral point N (Example 7.4)",
        "Two uniform solid spheres of equal radii R, masses M and 4M, centres 6R apart. A projectile of mass m leaves the surface of M towards 4M; "
        "N is the neutral point where the two pulls cancel.",
        "two_spheres", {"M2": 4, "sep": 6}),
    fig("7.11", "Exercises", "A hemispherical shell (Exercises 7.10, 7.11)",
        "A hemispherical shell of uniform mass density, with arrows a, b, c at the centre C and d, e, f, g at a point P on its flat face.",
        "hemisphere_shell", {}),
]


def main():
    bank = json.load(open(PATH, encoding="utf-8")) if os.path.exists(PATH) else {"schema": "qx-figure-bank/1", "chapter_id": CHAPTER, "figures": []}
    bank.setdefault("book", "NCERT Physics, Class 11 (Part I)")
    bank["figures"] = FIGURES + [f for f in bank.get("figures") or [] if f.get("origin") != "textbook"]
    os.makedirs(os.path.dirname(PATH), exist_ok=True)
    json.dump(bank, open(PATH, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    print(f"{len(FIGURES)} textbook figures written to {os.path.relpath(PATH, ROOT)}")


if __name__ == "__main__":
    main()
