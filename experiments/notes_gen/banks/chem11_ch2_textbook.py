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

ORB = {"turn": -35, "tilt": 18}

# book label → the figure's explore version: its understanding values (sliders, Play, taps), why it looks as it does
# (from the chunk that cites the figure, textbook_chunks_terra.figures, and the numbers the tool computes), and a tool
# when it differs from the book's (a panels figure explores one orbital). The book entry keeps the printed figure.
# Not here: the portraits, and Fig. 2.8 (a), whose book figure already plays.
EXPLORE = {
    "Fig. 2.1 (a)": ({"pressure_mmHg": 0.01, "voltage_kV": 10},
                     "Change the pressure and the voltage. At ordinary pressure nothing happens. Pump the gas out to about "
                     "1 mmHg and it glows; lower still and the tube goes dark while cathode rays stream from the cathode to the "
                     "anode. A discharge needs very low pressure and high voltage. Whatever gas is left, the rays have the same "
                     "e/m, 1.76 × 10¹¹ C/kg, so they are the same particles, electrons, in every atom."),
    "Fig. 2.1 (b)": ({"anode": "perforated", "pressure_mmHg": 0.01, "voltage_kV": 10},
                     "Press Play. Electrons leave the cathode, pass through the hole in the anode and strike the zinc sulphide "
                     "coating, which glows where they land. The rays themselves cannot be seen; only the glow shows them. With no "
                     "electric or magnetic field they travel in straight lines, from the cathode towards the anode."),
    "Fig. 2.2": ({"V_plates": 100, "B_mT": 0, "why": True},
                 "Only the electric field is on, so the beam bends up to A. Raise the magnetic field: its push evB is opposite to "
                 "the electric push eE, and at about 0.38 mT they cancel and the spot returns to B. Then v = E/B, and with the "
                 "size of the deflection Thomson found e/mₑ = 1.76 × 10¹¹ C/kg. More charge or less mass bends the beam more."),
    "Fig. 2.3": ({"radius_um": 1, "n": 3, "voltage": 0, "why": True},
                 "With no voltage the drop falls, pulled by gravity and held back by air drag. Raise the voltage until the "
                 "electric force qE balances its weight; a 1 μm drop with 3 charges hangs still at about 1136 V. Change n: the "
                 "voltage that holds the drop jumps in steps, because charge comes only in whole numbers of e (q = ne)."),
    "Fig. 2.4": ({"element": "Al", "view": "thomson", "turn": 30},
                 "Turn the sphere. In Thomson's model the positive charge (+13e for aluminium) is spread through the whole atom, "
                 "about 10⁻¹⁰ m across, with 13 electrons set in it like seeds in a watermelon. Press Play: the electrons settle "
                 "into the arrangement with the least energy. The atom is neutral and its mass is spread evenly; Rutherford's "
                 "experiment showed that this last idea is wrong."),
    "Fig. 2.5": ({"mode": "single", "b_fm": 40},
                 "Follow one α particle past one gold nucleus and slide how far off-centre it aims (b). Far off, it barely "
                 "bends; close in, the nucleus repels it through a large angle; head-on it comes straight back. Very few aim "
                 "that close, so only about 1 in 100 000 bounce back (NCERT says about 1 in 20 000). A spread-out Thomson atom "
                 "could turn one by only about 0.02°, so the positive charge and mass must sit in a tiny nucleus."),
    "Fig. 2.6": ({"wavelength_nm": 600, "E0": 100, "probe": True},
                 "Press Play. The electric (E) and magnetic (B) fields rise and fall together, at right angles to each other and "
                 "to the direction the wave travels. Change the wavelength: the frequency follows ν = c/λ, but the speed stays "
                 "3.00 × 10⁸ m/s, with no medium needed. B₀ = E₀/c, so the magnetic part is tiny in tesla."),
    "Fig. 2.7": ({"log_lambda": -6.3},
                 "Slide the marker from radio waves to γ-rays (or press Play). Every wave has ν × λ = c, so a shorter "
                 "wavelength means a higher frequency and more energy per photon, E = hν. Visible light, about 400 to 750 nm, "
                 "is only a thin slice of the whole spectrum."),
    "Fig. 2.8": ({"T": [3000, 4000], "classical": True},
                 "Change the two temperatures. A hotter body gives out more at every wavelength (total σT⁴), and its peak moves "
                 "to shorter wavelengths (λmax × T = 2.898 mm K): red-hot, then white-hot. The classical wave-theory curve keeps "
                 "rising at short wavelengths instead of coming back down. That failure is why Planck proposed that energy "
                 "comes in quanta, E = hν."),
    "Fig. 2.9": ({"wavelength_nm": 400, "intensity": 1, "metal": "K"},
                 "Change the colour and brightness of the light on potassium. Above 551 nm (below the threshold frequency) no "
                 "electrons come out, however bright the light. Below it they leave at once, with ½mv² = hν − W₀. Brightness "
                 "changes how many electrons leave, not how fast. Waves cannot explain this; photons of energy hν can."),
    "Fig. 2.10": ({"absorb": 0},
                  "Slide between emission and absorption. Hydrogen gives out and takes in light only at certain wavelengths "
                  "(656, 486, 434, 410 nm …), at the same places in both spectra. Tap a line to see the electron jump that made "
                  "it. Every element has its own set of lines, like a fingerprint."),
    "Fig. 2.11": ({"n_i": 3, "n_f": 2, "Z": 1},
                  "Choose the starting and final levels. Each level has a fixed energy, so a jump gives out or takes in one "
                  "photon of exactly ΔE = hν. Jumps that end on n = 2 are the Balmer series, the visible lines (3 → 2 gives "
                  "656 nm, red); ending on n = 1 gives Lyman (ultraviolet), on n = 3 Paschen (infrared). Change Z for He⁺ or "
                  "Li²⁺: every level is Z² times deeper."),
    "Fig. 2.12": ({"n": 2, "l": 0, "why": True, "quantities": ["psi", "psi2", "radial"]},
                  "Choose n and l. ψ can be positive or negative, but ψ², the probability density, never is. Where ψ crosses "
                  "zero, ψ² is zero too: a node. The 2s orbital has one, at 106 pm; an ns orbital has n − 1. The third plot, "
                  "4πr²ψ², shows how likely the electron is to be found at each distance from the nucleus."),
    "Fig. 2.13": ({"mode": "boundary", "n": 2, "enclose": 90},
                  "Parts (a) and (b) of the book are one idea. Each dot is a place the electron was found; the boundary surface "
                  "is simply the sphere that holds 90% of those dots, which is also 90% of the area under the 4πr²ψ² curve. "
                  "Slide 'enclose' towards 100%: the sphere keeps growing and never closes, because ψ² never reaches zero, "
                  "so 90% is drawn instead. Change n: ns has n − 1 nodes (empty shells, where the curve touches zero), and "
                  "1s < 2s < 3s in size.", "orbital_lab"),
    "Fig. 2.14": ({"mode": "p", "orbital": "pz", "theta": 30, **ORB},
                  "A p orbital is two lobes with a nodal plane between them, through the nucleus, where ψ = 0 and the electron "
                  "is never found. Move the probe: ψ ∝ cos θ, so it is + in one lobe, − in the other (same density, ψ² ∝ cos²θ) "
                  "and zero at 90°. Tap 2pₓ, 2p_y, 2p_z: three values of mₗ give three orbitals of the same shape and energy at "
                  "right angles. Tap 'all three': their densities add up to a sphere, which is why a full p subshell is round.",
                  "orbital_lab"),
    "Fig. 2.15": ({"mode": "d", "orbital": "dxy", **ORB},
                  "Every d orbital (l = 2) has two angular nodes. Tap through the five: d_xy, d_yz and d_xz have their lobes "
                  "between the axes and two nodal planes; d_x²−y² is the same shape turned 45°, with its lobes on the x and y "
                  "axes; d_z² has its lobes on z and a ring of opposite sign, because its nodes are two cones at 54.7° instead "
                  "of planes. The slice shows the four alternating + and − lobes. All five have the same energy in a free atom.",
                  "orbital_lab"),
    "Fig. 2.16": ({"mode": "subshells", "split": 0.5},
                  "Slide the repulsion between electrons from 0 (hydrogen) to 1 (many electrons). In hydrogen the energy "
                  "depends only on n, so 2s = 2p and 3s = 3p = 3d. As repulsion grows the subshells of a shell split, s < p < d, "
                  "and 4s drops below 3d, as the (n + l) rule says."),
    "Fig. 2.17": ({"step": 6},
                  "Step along the arrows one subshell at a time; each step says why that subshell comes next: lower n + l "
                  "first, and lower n when n + l is equal. So 4s (n + l = 4) fills before 3d (n + l = 5), and potassium's "
                  "19th electron goes into 4s."),
    "Unnumbered figure p35 (1)": ({"electrons": 21},
                                  "Add electrons one at a time. Each goes into the lowest free subshell on the energy ladder, "
                                  "and its four quantum numbers are shown. An s subshell has 1 box, p has 3 and d has 5, and each "
                                  "box holds 2 electrons. At 21 electrons (scandium) the first 3d box gets an electron, after 4s "
                                  "is full."),
    "Unnumbered figure p35 (2)": ({"electrons": 2},
                                  "Hydrogen's one electron sits in 1s. Helium's second electron joins it with the opposite spin "
                                  "(↑↓), and 1s is full: two electrons in one orbital must have opposite spins (Pauli). Slide up "
                                  "to build the next atoms."),
    "Unnumbered figure p35 (3)": ({"target": "N", "place": {"1s": ["ud"], "2s": ["ud"], "2p": ["", "", ""]}},
                                  "Build nitrogen: tap the 2p boxes to place its last three electrons. By Hund's rule each box "
                                  "gets one electron, all with the same spin, before any pair up, so nitrogen has three unpaired "
                                  "electrons. A wrong placement is marked with the rule it breaks: Pauli, Hund or aufbau."),
    "Fig. 2.18": ({"rows": [{"subshell": "3d", "electrons": 5}], "chart": True},
                  "Slide the number of d electrons. Two electrons with the same spin in a subshell can exchange places, and "
                  "every exchange lowers the energy. The chart counts them: d⁵ has 10, and adding a sixth electron, which must "
                  "pair, adds none. Only d¹⁰ has more (20). This exchange energy is why half-filled and full subshells are extra "
                  "stable."),
}
# explore views that need the full row: 2.12 puts ψ, ψ² and 4πr²ψ² side by side (1150 × 260); 2.13–2.15 are the
# orbital_lab pages (760 wide, text inside)
WIDE = {"Fig. 2.12", "Fig. 2.13", "Fig. 2.14", "Fig. 2.15"}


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
    for label, suffix, title, tool, params in FIGS:
        s = src[label]
        fig = {"id": f"chem11-02-{suffix}", "book_ref": label, "origin": "textbook", "title": title,
               "caption": s.get("caption") or title, "section": s.get("section_number"), "topic_id": s.get("topic_id"),
               "subtopic_id": None, "page": s.get("page"), "tool": tool, "params": params, "status": "checked"}
        if label in EXPLORE:
            ep, why, *etool = EXPLORE[label]
            fig["explore"] = {"params": ep, "why": why, **({"tool": etool[0]} if etool else {}),
                              **({"wide": True} if label in WIDE else {})}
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
