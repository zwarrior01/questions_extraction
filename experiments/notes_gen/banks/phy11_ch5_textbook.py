"""Textbook figures of NCERT Physics Class 11, Chapter 5 (Work, Energy and Power) for the figure bank.

Each figure is a figure tool with the book's own values (figures-phys.js), so notes and questions can reuse it and the
notes can add sliders. Writes the textbook entries into frontend/notes/data/figures/<chapter>.json, keeping any figures
collected from the notes; then run figure_bank.py <chapter> to check every figure and refresh the index.

    python experiments/notes_gen/banks/phy11_ch5_textbook.py
"""
import json
import os

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
CHAPTER = "e0103b20-60ae-445d-96a7-86183eecb470"
PATH = os.path.join(ROOT, "frontend", "notes", "data", "figures", f"{CHAPTER}.json")


def fig(num, section, title, caption, tool, params, **extra):
    ref = num if num.startswith("Table") else f"Fig. {num}"
    slug = num.lower().replace("table ", "table-").replace(".", "-")
    fid = f"phy11-05-{slug}" if slug.startswith("table") else f"phy11-05-fig-{slug}"
    return {"id": fid, "book_ref": ref, "origin": "textbook", "title": title, "caption": caption, "section": section,
            "topic_id": None, "subtopic_id": None, "tool": tool, "params": params, **extra}


# Fig 5.11 (d): a well of depth V1 between −a/2 and a/2, and walls falling off as V0·e^(−k(|x| − a/2)) outside
WELL = [{"from": -4, "to": -1, "fn": "3*exp(-0.9*(-x-1))"}, {"from": -1, "to": 1, "fn": "-1.5"}, {"from": 1, "to": 4, "fn": "3*exp(-0.9*(x-1))"}]
B2 = round(1 + __import__("math").log(2) / 0.9, 2)          # where the wall falls to E = 1.5 (V0/2): x = b/2

FIGURES = [
    fig("5.1", "5.1", "Scalar product of two vectors and the projections",
        "(a) The scalar product A·B = AB cos θ. (b) B cos θ is the projection of B onto A. (c) A cos θ is the projection of A onto B.",
        "panels", {"panels": [
            {"tool": "dot_product", "params": {"A": 4, "B": 3, "theta": 50, "show": "angle", "values": False}},
            {"tool": "dot_product", "params": {"A": 4, "B": 3, "theta": 50, "show": "proj_b", "values": False}},
            {"tool": "dot_product", "params": {"A": 4, "B": 3, "theta": 50, "show": "proj_a", "values": False}}], "columns": 3}),
    fig("5.2", "5.3", "Work done by a constant force", "An object undergoes a displacement d under the influence of the force F.",
        "work_force", {"F": 50, "theta": 30, "d": 4, "values": False}),
    fig("Table 5.1", "5.3", "Alternative units of work/energy in J", "Other units of work and energy, in joules.",
        "table", {"columns": ["Unit", "Value"], "rows": [["erg", "$10^{-7}$ J"], ["electron volt (eV)", "$1.6 \\times 10^{-19}$ J"],
                                                         ["calorie (cal)", "4.186 J"], ["kilowatt hour (kWh)", "$3.6 \\times 10^{6}$ J"]], "first_column_bold": True}),
    fig("Table 5.2", "5.4", "Typical kinetic energies (K)", "Kinetic energies of everyday objects, K = ½mv².",
        "table", {"columns": ["Object", "Mass (kg)", "Speed (m/s)", "K (J)"],
                  "rows": [["Car", "2000", "25", "$6.3 \\times 10^{5}$"], ["Running athlete", "70", "10", "$3.5 \\times 10^{3}$"],
                           ["Bullet", "$5 \\times 10^{-2}$", "200", "$10^{3}$"], ["Stone dropped from 10 m", "1", "14", "$10^{2}$"],
                           ["Rain drop at terminal speed", "$3.5 \\times 10^{-5}$", "9", "$1.4 \\times 10^{-3}$"],
                           ["Air molecule", "$\\approx 10^{-26}$", "500", "$\\approx 10^{-21}$"]], "first_column_bold": True}),
    fig("5.3", "5.5", "Work done by a variable force",
        "(a) The shaded rectangle is the work done by F(x) over a small Δx: ΔW = F(x)Δx. (b) As Δx → 0, the sum of the rectangles becomes the area under the curve, which is exactly the work done by F(x).",
        "panels", {"panels": [
            {"tool": "force_area", "params": {"fn": "2.2 + 2.2*(1 - exp(-0.45*x)) - 0.05*x", "x_max": 10, "y_max": 5, "xi": 1.5, "xf": 8.5, "strips": 10, "highlight": 3}},
            {"tool": "force_area", "params": {"fn": "2.2 + 2.2*(1 - exp(-0.45*x)) - 0.05*x", "x_max": 10, "y_max": 5, "xi": 1.5, "xf": 8.5, "strips": 0}}], "columns": 2}),
    fig("5.4", "5.5", "Force applied by the woman and friction against displacement (Example 5.5)",
        "Plot of the force F applied by the woman and the opposing frictional force f versus displacement. Work = area: W_F = area ABCD + area CEID = 1750 J; W_f = area AGHI = −1000 J.",
        "fx_graph", {"forces": [{"id": "F", "label": "F", "points": [[0, 100], [10, 100], [20, 50]], "color": "v"},
                                {"id": "f", "label": "f", "points": [[0, -50], [20, -50]], "color": "a"}],
                     "x_max": 23, "y_max": 125, "y_min": -70, "x_ticks": [{"at": 10, "label": "10 m"}, {"at": 20, "label": "20 m"}],
                     "y_ticks": [100, 50, -50], "x_label": "x", "y_label": "Force (N)",
                     "vertices": [{"at": [0, 100], "text": "B"}, {"at": [10, 100], "text": "C"}, {"at": [20, 50], "text": "E"},
                                  {"at": [0, 0], "text": "A"}, {"at": [10, 0], "text": "D"}, {"at": [20, 0], "text": "I"},
                                  {"at": [0, -50], "text": "G"}, {"at": [20, -50], "text": "H"}]},
        controls=[{"param": "forces.0.points.0.1", "paths": ["forces.0.points.0.1", "forces.0.points.1.1"], "label": "push at first", "min": 0, "max": 120, "step": 5, "unit": "N"},
                  {"param": "forces.0.points.1.0", "label": "tires after", "min": 0, "max": 20, "step": 1, "unit": "m"},
                  {"param": "forces.0.points.2.1", "label": "push at 20 m", "min": 0, "max": 120, "step": 5, "unit": "N"},
                  {"param": "forces.1.points.0.1", "paths": ["forces.1.points.0.1", "forces.1.points.1.1"], "label": "friction", "min": -100, "max": 0, "step": 5, "unit": "N"}]),
    fig("5.5", "5.8", "Ball dropped from a height H", "The conversion of potential energy to kinetic energy for a ball of mass m dropped from a height H.",
        "free_fall_energy", {"H": 20, "h": 8, "m": 1, "values": False}),
    fig("5.6", "5.8", "Bob moving in a vertical circle (Example 5.7)",
        "A bob of mass m on a light string of length L, given speed v₀ at the lowest point A, just completes the circle: the string goes slack only at the top C.",
        "vertical_circle", {"L": 1, "v0": 7, "m": 0.5, "values": False, "hints": False}),
    fig("5.7", "5.9", "Spring force with a block attached to the free end of the spring",
        "(a) At equilibrium x = 0 and F_s = 0. (b) Stretched: x > 0 and F_s < 0. (c) Compressed: x < 0 and F_s > 0. (d) F_s against x; the shaded triangle's area is the work done by the spring, W_s = −kx_m²/2.",
        "panels", {"panels": [
            {"tool": "spring_block", "params": {"x": 0, "k": 200, "x_max": 0.5, "values": False}},
            {"tool": "spring_block", "params": {"x": 0.3, "k": 200, "x_max": 0.5, "values": False}},
            {"tool": "spring_block", "params": {"x": -0.3, "k": 200, "x_max": 0.5, "values": False}},
            {"tool": "spring_work_graph", "params": {"k": 200, "xm": 0.4, "values": False}}], "columns": 2}),
    fig("5.8", "5.9", "Potential and kinetic energy of a block on a spring",
        "Parabolic plots of the potential energy V and kinetic energy K of a block attached to a spring obeying Hooke's law. They are complementary; the total E = K + V stays constant.",
        "spring_energy", {"k": 200, "xm": 0.3, "values": False}),
    fig("5.9", "5.9", "Forces acting on the car (Example 5.9)",
        "A car compressing a spring on a rough road: the spring force kx and friction μmg both oppose the compression; N and mg act vertically.",
        "spring_block", {"x": -1.35, "k": 6250, "x_max": 2, "body": "car", "forces": ["spring", "normal", "weight", "friction"],
                         "moving": "left", "m": 1000, "mu": 0.5, "g": 10, "values": False}),
    fig("5.10", "5.11", "Collision of a moving mass with a stationary mass",
        "Collision of mass m₁ with a stationary mass m₂. After the collision they fly off in different directions at angles θ₁ and θ₂.",
        "collision_2d", {"m1": 1, "m2": 2, "v1i": 4, "theta1": 40, "values": False}),
    fig("5.11", "Exercises", "Potential energy functions in one dimension (Exercise 5.3)",
        "Four potential energy functions V(x). The total energy E of the particle is marked by a cross on the V axis; the shaded regions are where the particle cannot be found.",
        "panels", {"panels": [
            {"tool": "potential_curve", "params": {"pieces": [{"from": 0, "to": 2, "fn": 0}, {"from": 2, "to": 5, "fn": 3}], "x_min": 0, "x_max": 5, "y_min": -0.5, "y_max": 4,
                                                   "E": 1.8, "forbidden": False, "x_ticks": [{"at": 2, "label": "a"}], "y_ticks": [{"at": 3, "label": "V_0"}]}},
            {"tool": "potential_curve", "params": {"pieces": [{"from": 0, "to": 1.5, "fn": 1.6}, {"from": 1.5, "to": 2.5, "fn": 2.1}, {"from": 2.5, "to": 3.5, "fn": 2.6},
                                                              {"from": 3.5, "to": 4.5, "fn": 3.4}, {"from": 4.5, "to": 5.5, "fn": 1.9}],
                                                   "x_min": 0, "x_max": 5.5, "y_min": -0.5, "y_max": 4, "E": 0.9, "forbidden": False,
                                                   "x_ticks": [{"at": 1.5, "label": "a"}, {"at": 2.5, "label": "c"}, {"at": 3.5, "label": "b"}, {"at": 4.5, "label": "d"}],
                                                   "y_ticks": [{"at": 1.6, "label": "V_0"}, {"at": 3.4, "label": "V_3"}]}},
            {"tool": "potential_curve", "params": {"pieces": [{"from": -1, "to": 2, "fn": 3}, {"from": 2, "to": 4, "fn": -1.2}, {"from": 4, "to": 5.5, "fn": 3}],
                                                   "x_min": -1, "x_max": 5.5, "y_min": -2, "y_max": 4, "E": 1.6, "forbidden": False,
                                                   "x_ticks": [{"at": 2, "label": "a"}, {"at": 4, "label": "b"}], "y_ticks": [{"at": 3, "label": "V_0"}, {"at": -1.2, "label": "−V_1"}]}},
            {"tool": "potential_curve", "params": {"pieces": WELL, "x_min": -4, "x_max": 4, "y_min": -2, "y_max": 3.6, "E": 1.5, "forbidden": False,
                                                   "x_ticks": [{"at": -B2, "label": "−b/2"}, {"at": -1, "label": "−a/2"}, {"at": 1, "label": "a/2"}, {"at": B2, "label": "b/2"}],
                                                   "y_ticks": [{"at": 3, "label": "V_0"}, {"at": -1.5, "label": "−V_1"}]}}], "columns": 2}),
    fig("5.12", "Exercises", "Potential energy of a linear simple harmonic oscillator (Exercise 5.4)",
        "V(x) = kx²/2 with k = 0.5 N m⁻¹. A particle of total energy 1 J must turn back where V = E, at x = ±2 m.",
        "potential_curve", {"fn": "0.25*x^2", "x_min": -3, "x_max": 3, "y_min": 0, "y_max": 2, "E": 1, "forbidden": False, "x_ticks": [-2, 2], "y_ticks": [1], "unit": "J", "x_label": "x (m)"}),
    fig("5.13", "Exercises", "Carrying a load vs pulling it over a pulley (Exercise 5.5 d)",
        "(i) The man walks 2 m carrying a 15 kg mass on his hands. (ii) He walks the same distance pulling a rope over a pulley; a 15 kg mass hangs at its other end.",
        "carry_vs_pull", {"m": 15, "d": 2}),
    fig("5.14", "Exercises", "Possible results of an elastic collision of three ball bearings (Exercise 5.16)",
        "Ball 1 moving with speed V hits balls 2 and 3 at rest and in contact. Which of (i), (ii), (iii) is a possible result if the collision is elastic?",
        "ball_rows", {"before": {"groups": [{"balls": [{"label": "1", "color": "v"}], "speed": "V", "moving": True},
                                            {"balls": [{"label": "2", "color": "ink"}, {"label": "3", "color": "sky"}]}]},
                      "rows": [{"tag": "(i)", "groups": [{"balls": [{"label": "1", "color": "v"}], "speed": "V = 0"},
                                                         {"balls": [{"label": "2", "color": "ink"}, {"label": "3", "color": "sky"}], "speed": "V/2", "moving": True}]},
                               {"tag": "(ii)", "groups": [{"balls": [{"label": "1", "color": "v"}, {"label": "2", "color": "ink"}], "speed": "V = 0"},
                                                          {"balls": [{"label": "3", "color": "sky"}], "speed": "V", "moving": True}]},
                               {"tag": "(iii)", "groups": [{"balls": [{"label": "1", "color": "v"}, {"label": "2", "color": "ink"}, {"label": "3", "color": "sky"}], "speed": "V/3", "moving": True}]}]}),
    fig("5.15", "Exercises", "Pendulum bob A released from 30° hits bob B at rest (Exercise 5.17)",
        "Bob A, released from 30° to the vertical, hits an identical bob B resting on the table. In an elastic collision they exchange velocities.",
        "pendulum", {"L": 1.5, "theta": 30, "bob_b": True}),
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
