"""Figures of NCERT Physics Class 11, Chapter 6 (Systems of Particles and Rotational Motion) for the figure bank.

All 33 figures and both tables of the book, each a figure tool with the book's values (figures-phys.js). The tools share one
centre-of-mass function (cmOf: CM figures, the exploding shell, the decaying nucleus, binary stars), one moment-of-inertia
table (Table 6.1, the flywheel), vector_diagram's sum (rolling velocities, rod forces, the ladder's F₂) and the free-body
tool's net force (rod_forces). Earlier tools are reused: projectile bursts in mid-air for Fig 6.12, vector_diagram draws
Figs 6.22 and 6.30, the table family draws Table 6.2, and vt_area draws the ω–t graph of Example 6.11.
Figures beyond the book (origin "extra"): how a rolling cylinder's velocities add up, the CM as a balance point, a decay seen
from both frames, a × b and b × a, where to push a door, an unbalanced see-saw and the ω–t graph of Example 6.11.

    python experiments/notes_gen/banks/phy11_ch6_textbook.py
"""
import json
import math
import os

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
CHAPTER = "947d3c10-b14d-41c0-a23c-59db601bf2be"
PATH = os.path.join(ROOT, "frontend", "notes", "data", "figures", f"{CHAPTER}.json")


def fig(num, section, title, caption, tool, params, **extra):
    fid = f"phy11-06-{'table' if num.startswith('T') else 'fig'}-{num.lstrip('T').replace('.', '-').replace('(', '').replace(')', '')}"
    ref = f"Table {num[1:]}" if num.startswith("T") else f"Fig. {num}"
    return {"id": fid, "book_ref": ref, "origin": "textbook", "title": title, "caption": caption, "section": section,
            "topic_id": None, "subtopic_id": None, "tool": tool, "params": params, **extra}


def extra(slug, section, title, caption, tool, params, **more):
    return {"id": f"phy11-06-extra-{slug}", "book_ref": None, "origin": "extra", "title": title, "caption": caption, "section": section,
            "topic_id": None, "subtopic_id": None, "tool": tool, "params": params, **more}


def panels(items, columns=2, sequence=False):
    def fit(t):
        return dict(t, params=dict(t["params"], compact=True)) if t["tool"] == "vector_diagram" else t
    return {"columns": columns, **({"sequence": True} if sequence else {}), "panels": [dict(fit(t), caption=c) if c else fit(t) for t, c in items]}


def T(tool, **params):
    return {"tool": tool, "params": params}


def F(label, at, mag=None, dir=None, angle=None, **kw):
    """a force on a rod for rod_forces"""
    return {"label": label, "at": at, **({"mag": mag} if mag is not None else {}), **({"dir": dir} if dir else {}), **({"angle": angle} if angle is not None else {}), **kw}


# Example 6.8: bar 70 cm, knife edges 10 cm from each end, 6 kg hung 30 cm from A, bar 4 kg (g = 9.8)
W1_68, W_68 = 6 * 9.8, 4 * 9.8
# Example 6.9: 3 m ladder, foot 1 m from the wall, top 2√2 m up, weight 20 kg × 9.8
LADDER_ANGLE = round(math.degrees(math.atan2(2 * math.sqrt(2), 1)), 3)
# Example 6.11: 1200 rpm → 3120 rpm in 16 s
W0_611, AL_611 = round(2 * math.pi * 1200 / 60, 4), round(2 * math.pi * (3120 - 1200) / 60 / 16, 4)
# Exercise 6.8: bar 2 m, strings at 36.9° and 53.1°: the CG is 0.72 m from the left end (the answer, not written on the figure)
D_EX68 = 0.72

LAMINA_LETTERS = [{"at": [0, 2], "name": "F", "coord": "(0,2)"}, {"at": [1, 2], "name": "E", "coord": "(1,2)"}, {"at": [1, 1], "name": "D", "coord": "(1,1)"},
                  {"at": [2, 1], "name": "B", "coord": "(2,1)"}, {"at": [2, 0], "name": "A", "coord": "(2,0)"}, {"at": [0, 0], "name": "O", "coord": "(0,0)"}]

FIGURES = [
    fig("6.1", "6.1", "Translational (sliding) motion of a block down an inclined plane",
        "A block sliding down an incline without turning is in pure translation: any point like P₁ or P₂ of the block moves with the same velocity at any instant. "
        "Press Play: the arrows stay equal as it speeds up.",
        "rigid_motion", {"mode": "slide", "theta": 28}),
    fig("6.2", "6.1", "Rolling motion of a cylinder",
        "Rolling is not pure translation: the points P₁, P₂, P₃ and P₄ have different velocities at any instant. The velocity of the point of contact P₃ is zero "
        "if the cylinder rolls without slipping. Press Play.",
        "rigid_motion", {"mode": "roll", "theta": 28}),
    fig("6.3", "6.1", "Rotation about a fixed axis",
        "(a) A ceiling fan and (b) a potter's wheel turn about a fixed axis: every particle moves in a circle about it. Press Play.",
        "panels", panels([(T("rotating_objects", kind="ceiling_fan"), "ceiling fan"), (T("rotating_objects", kind="potter_wheel"), "potter's wheel")])),
    fig("6.4", "6.1", "A rigid body rotating about the z-axis",
        "Each point of the body, such as P₁ or P₂, describes a circle with its centre (C₁ or C₂) on the axis of rotation; the radius r₁ or r₂ is its perpendicular "
        "distance from the axis. A point on the axis like P₃ stays at rest. Press Play.",
        "axis_rotation", {"mode": "circles"}),
    fig("6.5", "6.1", "Rotation about a fixed point: a spinning top and an oscillating table fan",
        "(a) The point of contact O of a spinning top with the ground is fixed; its axis sweeps out a cone about the vertical (precession). (b) The pivot O of an "
        "oscillating table fan is fixed: the blades rotate while their axis swings sideways. Press Play.",
        "panels", panels([(T("rotating_objects", kind="top"), "spinning top"), (T("rotating_objects", kind="table_fan"), "oscillating table fan")])),
    fig("6.6", "6.1", "Pure translation, and translation with rotation",
        "The same body along the same path at three instants (O its centre of mass, P any point). (a) Pure translation: OP keeps its direction (α₁ = α₂ = α₃) and O "
        "and P have the same velocity. (b) Translation with rotation: OP turns, and the velocities of O and P differ. Press Play.",
        "panels", panels([(T("rigid_motion", mode="path"), "pure translation"), (T("rigid_motion", mode="path", rotate=True), "translation + rotation")], columns=1, sequence=True)),
    fig("6.7", "6.2", "Centre of mass of two particles on a line",
        "Particles m₁ and m₂ at x₁ and x₂ from O: their centre of mass C is at X = (m₁x₁ + m₂x₂)/(m₁ + m₂), nearer the heavier one. Press Play: the CM moves "
        "as the second mass is added.",
        "centre_of_mass", {"masses": [{"at": 2, "m": 2, "label": "m_1"}, {"at": 5, "m": 3, "label": "m_2"}], "line": True, "build": True}),
    fig("6.8", "6.2", "Determining the CM of a thin rod",
        "With the origin at the geometric centre of a uniform thin rod, every element dm at x has an equal element at −x, so ∫x dm = 0: the centre of mass is "
        "at the geometric centre (reflection symmetry). Press Play.",
        "centre_of_mass", {"mode": "rod"}),
    fig("6.9", "6.2", "Centre of mass of three particles at the corners of a triangle (Example 6.1)",
        "Masses 100 g, 150 g and 200 g at the vertices O, A and B of an equilateral triangle of side 0.5 m. X = 5/18 m and Y = 1/(3√3) m: the CM C is not the "
        "geometric centre of the triangle, because the masses differ. Press Play to add the masses one by one.",
        "centre_of_mass", {"masses": [{"at": [0, 0], "m": 100, "label": "100 g", "name": "O"}, {"at": [0.5, 0], "m": 150, "label": "150 g", "name": "A", "coord": "(0.5, 0)"},
                                      {"at": [0.25, round(0.25 * math.sqrt(3), 4)], "m": 200, "label": "200 g", "name": "B", "coord": "(0.25, 0.25√3)"}],
                           "edges": [[0, 1], [1, 2], [2, 0]], "cm_coord": "(5/18, 1/(3√3))", "build": True}),
    fig("6.10", "6.2", "Centre of mass of a triangular lamina (Example 6.2)",
        "Divide the lamina LMN into narrow strips parallel to MN: each balances at its midpoint, so the CM lies on the median LP — and likewise on MQ and NR. "
        "The CM is G, where the medians meet. Press Play.",
        "centre_of_mass", {"mode": "triangle"}),
    fig("6.11", "6.2", "Centre of mass of an L-shaped lamina (Example 6.3)",
        "The L of three 1 m squares (1 kg each): put each square's mass at its centre C₁, C₂, C₃; the CM of these points is X = Y = 5/6 m, on the line OD. "
        "Press Play.",
        "centre_of_mass", {"mode": "lamina", "letters": LAMINA_LETTERS, "build": True}),
    fig("6.12", "6.3", "A projectile explodes in mid-air",
        "The forces of the explosion are internal, so the centre of mass of the fragments continues along the same parabolic path the projectile would have "
        "followed without the explosion. Press Play: the cross is worked out from where the fragments are.",
        "projectile", {"v0": 20, "theta": 55, "explode": {"at": 0.55}}),
    fig("6.13", "6.4", "Radioactive decay of a radium nucleus",
        "(a) A moving radium nucleus splits into radon and an alpha particle: the CM of the system goes on in uniform motion along the same line. (b) Seen from "
        "the centre of mass, the nucleus is at rest and the two products fly back to back. Press Play.",
        "panels", panels([(T("split_cm", frame="lab"), None), (T("split_cm", frame="cm", angle=90), None)], columns=1, sequence=True)),
    fig("6.14", "6.4", "Binary stars",
        "(a) Trajectories of two stars of equal mass, S₁ (dotted) and S₂ (solid), with their centre of mass C in uniform motion. (b) The same binary system with "
        "the centre of mass at rest: the stars move in a circle, always diametrically opposite. Press Play.",
        "binary_stars", {"frame": "both"}),
    fig("6.15", "6.5", "Rules for the direction of a vector product",
        "c = a × b is perpendicular to the plane of a and b. (a) Right-handed screw: turn its head from a to b and its tip advances along c. (b) Right hand: curl the "
        "fingers from a to b and the stretched thumb points along c. Press Play.",
        "panels", panels([(T("cross_product", mode="screw"), "right-handed screw"), (T("cross_product", mode="hand"), "right hand")], sequence=True)),
    fig("6.16", "6.6", "Rotation about a fixed axis: a particle P",
        "A particle P of a rigid body rotating about the fixed z-axis moves in a circle with centre C on the axis. In time Δt it moves to P′; the angle Δθ "
        "(angle PCP′) is its angular displacement, and ω = dθ/dt. Its velocity v is along the tangent. Press Play.",
        "axis_rotation", {"mode": "particle"}),
    fig("6.17(a)", "6.6", "The direction of angular velocity",
        "If the head of a right-handed screw rotates with the body, the screw advances in the direction of the angular velocity ω. If the sense of rotation "
        "(anticlockwise or clockwise) changes, so does the direction of ω. Press Play.",
        "panels", panels([(T("rotating_objects", kind="disc", sense="acw"), None), (T("rotating_objects", kind="disc", sense="cw"), None)])),
    fig("6.17(b)", "6.6", "v = ω × r",
        "The angular velocity ω is along the fixed axis. The linear velocity of the particle at P is v = ω × r: perpendicular to both ω and r, along the tangent "
        "to the circle, of size ω r⊥ (r⊥ = CP). Press Play.",
        "axis_rotation", {"mode": "omega"}),
    fig("6.18", "6.7", "Moment of a force: τ = r × F",
        "τ = r × F is perpendicular to the plane containing r and F, its direction given by the right-handed screw rule; its size is τ = rF sin θ = r⊥F, "
        "r⊥ = r sin θ being the perpendicular distance of the line of F from O. Press Play to build it.",
        "cross_product", {"mode": "torque"}),
    fig("6.19", "6.7", "Angular momentum of a particle moving in a straight line (Example 6.5)",
        "As the particle moves with velocity v along the line, r and θ change but r sin θ = OM does not, so l = m v r sin θ stays the same in size, and its "
        "direction (perpendicular to the page) does not change: it is conserved. Press Play.",
        "line_angular_momentum", {"d": 2, "v": 3, "m": 1, "hints": False}),
    fig("6.20(a)", "6.8", "Two equal parallel forces on a light rod",
        "Equal forces F at the ends A and B of a light rod, in the same direction: their moments about the midpoint C are equal (aF) and opposite, so the rod is in "
        "rotational equilibrium but not in translational equilibrium (ΣF ≠ 0). Press Play.",
        "rod_forces", {"length": 2, "points": [{"name": "C", "at": 1, "side": "below"}], "pivot": "C",
                       "forces": [F("F", "A", 10, "down", name="F_A", arc=True), F("F", "B", 10, "down", name="F_B", arc=True)],
                       "dims": [{"from": "A", "to": "C", "label": "a"}, {"from": "C", "to": "B", "label": "a"}], "move": True}),
    fig("6.20(b)", "6.8", "A couple",
        "The force at B is reversed: two equal forces in opposite directions with different lines of action. Their moments are equal and in the same sense, so "
        "the rod turns without moving along: rotational but not translational motion. Press Play.",
        "rod_forces", {"length": 2, "points": [{"name": "C", "at": 1, "side": "below"}], "pivot": "C",
                       "forces": [F("F", "A", 10, "down", name="F_A", arc=True), F("F", "B", 10, "up", name="F_B", arc=True)],
                       "dims": [{"from": "A", "to": "C", "label": "a"}, {"from": "C", "to": "B", "label": "a"}], "move": True}),
    fig("6.21(a)", "6.8", "Our fingers apply a couple to turn the lid",
        "Turning the lid of a bottle, the fingers push in opposite directions at the two ends of a diameter: a couple, which turns the lid without moving it.",
        "rod_forces", {"length": 2, "body": "lid", "ends": [], "pivot": 1, "forces": [F("F", "A", 10, "down", name="F_1"), F("F", "B", 10, "up", name="F_2")]}),
    fig("6.21(b)", "6.8", "A compass needle in the earth's magnetic field",
        "The earth's field pulls the north pole towards the north and the south pole towards the south with equal forces; unless the needle points north–south "
        "these do not act along one line, so they form a couple.",
        "rod_forces", {"length": 2, "angle": -8, "body": "needle", "ends": [], "pivot": 1, "supports": [{"at": 1, "kind": "stand"}],
                       "forces": [F("", "A", 10, angle=-45, name="F_S"), F("", "B", 10, angle=135, name="F_N")]}),
    fig("6.22", "6.8", "The moment of a couple does not depend on the point (Example 6.7)",
        "Forces F and −F act at B and A, whose position vectors from O are r₂ and r₁. The moment of the couple is r₁ × (−F) + r₂ × F = (r₂ − r₁) × F = AB × F, "
        "whatever O is.",
        "vector_diagram", {"points": [{"id": "O", "at": [0, 0], "label": "O", "pos": "s", "dot": True}, {"id": "A", "at": [-1.6, 1.0], "label": "A", "pos": "n", "dot": True},
                                      {"id": "B", "at": [1.7, 1.0], "label": "B", "pos": "n", "dot": True}],
                           "lines": [{"from": "A", "to": "B", "dashed": False}],
                           "vectors": [{"label": "r_1", "from": "O", "to": "A", "side": "l"}, {"label": "r_2", "from": "O", "to": "B", "side": "r"},
                                       {"label": "F", "mag": 0.75, "angle": 38, "from": "B", "dashed": True}, {"label": "−F", "name": "mF", "mag": 0.75, "angle": 218, "from": "A", "dashed": True}]}),
    fig("6.23", "6.8", "A lever: the principle of moments",
        "A light rod pivoted at the fulcrum O, with forces F₁ and F₂ at distances d₁ and d₂; R is the reaction of the support. In equilibrium R − F₁ − F₂ = 0 and "
        "d₁F₁ = d₂F₂ (load arm × load = effort arm × effort). Press Play.",
        "rod_forces", {"length": 3, "points": [{"name": "O", "at": 1}], "supports": [{"at": "O", "kind": "pivot"}], "pivot": "O",
                       "forces": [F("F_1", "A", 20, "down", arc=True), F("F_2", "B", 10, "down", arc=True), F("R", "O", 30, "up")],
                       "dims": [{"from": "A", "to": "O", "label": "d_1"}, {"from": "O", "to": "B", "label": "d_2"}], "move": True}),
    fig("6.24", "6.8", "Balancing a cardboard on the tip of a pencil",
        "The point of support G is the centre of gravity: the reaction R of the tip balances the weight Mg, and the torques of the weights m₁g, m₂g … of the "
        "particles about G add up to zero. Press Play.",
        "centre_of_gravity", {"mode": "balance"}),
    fig("6.25", "6.8", "Determining the centre of gravity of an irregular body",
        "Suspend the body from A: the vertical AA₁ through A passes through G. Suspend it from B and from C: the verticals BB₁ and CC₁ also pass through G, so G "
        "is where they meet. Press Play to hang it from each point in turn.",
        "centre_of_gravity", {"mode": "suspend"}),
    fig("6.26", "6.8", "A metal bar on two knife edges (Example 6.8)",
        "A 70 cm, 4 kg bar on knife edges K₁ and K₂ 10 cm from each end, with a 6 kg load hung at P, 30 cm from A; W acts at the centre of gravity G. Taking "
        "forces and moments (about G): R₁ = 54.88 N, R₂ = 43.12 N.",
        "rod_forces", {"length": 0.7, "body": "bar", "pivot": "G",
                       "points": [{"name": "K_1", "at": 0.1, "side": "below"}, {"name": "P", "at": 0.3}, {"name": "G", "at": 0.35}, {"name": "K_2", "at": 0.6, "side": "below"}],
                       "supports": [{"at": "K_1"}, {"at": "K_2"}],
                       "forces": [F("R_1", "K_1", dir="up", arc=True), F("R_2", "K_2", dir="up", arc=True), F("W_1", "P", round(W1_68, 2), "down"), F("W", "G", round(W_68, 2), "down")],
                       "solve": ["R_1", "R_2"]}),
    fig("6.27", "6.8", "A ladder against a frictionless wall (Example 6.9)",
        "A 3 m, 20 kg ladder with its feet 1 m from the wall. Its weight W acts at D; the wall pushes with F₁ (perpendicular to it, no friction); the floor's force F₂ "
        "has parts N and F. ΣF = 0 and moments about A: F₁ = F = 34.6 N, N = 196 N, F₂ = 199 N at about 80° to the horizontal.",
        "rod_forces", {"length": 3, "angle": LADDER_ANGLE, "body": "ladder", "walls": {"floor": True, "wall_x": 1}, "points": [{"name": "D", "at": 1.5}], "pivot": "A",
                       "forces": [F("F_1", "B", dir="left"), F("W", "D", 196, "down"), F("N", "A", dir="up"), F("F", "A", dir="right"), {"label": "F_2", "sum": ["N", "F"], "at": "A"}],
                       "solve": ["F_1", "N", "F"]}),
    fig("6.28", "6.9", "A light rod with a pair of masses",
        "A light rod of length l with masses M/2 at its ends, rotating about an axis through the centre of mass C perpendicular to the rod: I = (M/2)(l/2)² × 2 = Ml²/4. "
        "Press Play.",
        "moment_of_inertia", {"body": "dumbbell", "M": 1, "L": 1}),
    fig("T6.1", "6.9", "Moments of inertia of some regular shaped bodies about specific axes",
        "Table 6.1: a ring, rod, disc, cylinders and a sphere, each about the given axis. I = Mk² in every case; k is the radius of gyration. Press Play to turn them.",
        "moment_of_inertia", {"table": True}),
    fig("6.29", "6.10", "Specifying the angular position of a rigid body",
        "The angular position of the whole body is the angle θ that the line from C to a particle P makes with a fixed direction x′ (parallel to x) in the plane of P's "
        "motion; θ₀ is its value at t = 0. Press Play: θ = θ₀ + ω₀t + ½αt².",
        "axis_rotation", {"mode": "angle", "omega0": 0.6, "alpha": 0}),
    fig("T6.2", "6.11", "Comparison of translational and rotational motion",
        "Table 6.2: each quantity of linear motion and its analogue for rotation about a fixed axis.",
        "table", {"columns": ["", "Linear Motion", "Rotational Motion about a Fixed Axis"],
                  "rows": [["1", "Displacement x", "Angular displacement θ"], ["2", "Velocity v = dx/dt", "Angular velocity ω = dθ/dt"],
                           ["3", "Acceleration a = dv/dt", "Angular acceleration α = dω/dt"], ["4", "Mass M", "Moment of inertia I"],
                           ["5", "Force F = Ma", "Torque τ = I α"], ["6", "Work dW = F ds", "Work W = τ dθ"], ["7", "Kinetic energy K = Mv²/2", "Kinetic energy K = Iω²/2"],
                           ["8", "Power P = F v", "Power P = τω"], ["9", "Linear momentum p = Mv", "Angular momentum L = Iω"]]}),
    fig("6.30", "6.11", "Work done by a torque",
        "A force F₁ acts on a particle at P₁ of a body rotating about a fixed axis through C (perpendicular to the page). In turning through dθ the particle moves "
        "ds₁ = r₁ dθ along its circle; the work done is F₁ ds₁ cos φ₁ = F₁ r₁ dθ sin α₁ = τ₁ dθ.",
        "vector_diagram", {"axes": {"at": [0, 0], "x": 4.2, "y": 3.3, "xl": "x′", "yl": "y′", "origin": "C"},
                           "points": [{"id": "P1", "at": [round(3 * math.cos(math.radians(20)), 4), round(3 * math.sin(math.radians(20)), 4)], "label": "P_1", "pos": "se", "dot": True},
                                      {"id": "P1b", "at": [round(3 * math.cos(math.radians(34)), 4), round(3 * math.sin(math.radians(34)), 4)], "label": "P_1′", "pos": "nw", "dot": True}],
                           "curves": [{"points": [[round(3 * math.cos(math.radians(a)), 4), round(3 * math.sin(math.radians(a)), 4)] for a in range(0, 76, 5)], "color": "ink", "arrows": [1]}],
                           "lines": [{"from": [0, 0], "to": "P1b", "dashed": False},
                                     {"from": "P1", "to": [round(4.1 * math.cos(math.radians(20)), 4), round(4.1 * math.sin(math.radians(20)), 4)]},
                                     {"from": "P1", "to": [round(3 * math.cos(math.radians(20)) - 1.0 * math.sin(math.radians(20)), 4), round(3 * math.sin(math.radians(20)) + 1.0 * math.cos(math.radians(20)), 4)]}],
                           "vectors": [{"label": "r_1", "from": [0, 0], "to": "P1", "side": "r", "at": 0.6},
                                       {"label": "F_1", "mag": 1.5, "angle": 55, "from": "P1", "color": "v"}],
                           "arcs": [{"at": [0, 0], "from": 0, "to": 20, "label": "θ", "r": 44}, {"at": [0, 0], "from": 20, "to": 34, "label": "dθ", "r": 92},
                                    {"at": "P1", "from": 20, "to": 55, "label": "α_1", "r": 26}, {"at": "P1", "from": 55, "to": 110, "label": "φ_1", "r": 40}],
                           "texts": [{"at": [2.55, 1.45], "text": "ds_1", "anchor": "end"}]}),
    fig("6.31", "6.11", "A flywheel turned by a cord (Example 6.12)",
        "A cord wound on a 20 kg, 20 cm flywheel is pulled with a steady 25 N: τ = FR = 5 N m, I = MR²/2 = 0.4 kg m², α = 12.5 rad s⁻². Unwinding 2 m, the pull does "
        "50 J of work and the wheel gains ½Iω² = 50 J of kinetic energy (no friction). Press Play.",
        "flywheel", {"M": 20, "R": 0.2, "F": 25, "s": 2}),
    fig("6.32", "6.12", "Conservation of angular momentum",
        "(a) A girl on a swivel chair turns slower with her arms stretched out and faster when she brings them close to her body. (b) An acrobat or diver tucks "
        "in to spin faster. With no external torque, L = Iω stays the same: a smaller I gives a larger ω. Press Play.",
        "panels", panels([(T("spin_change", kind="chair"), None), (T("spin_change", kind="diver"), None)], columns=1)),
    fig("6.33", "Exercises", "A bar hung by two strings (Exercise 6.8)",
        "A non-uniform bar of weight W, 2 m long, hangs at rest from two strings making 36.9° and 53.1° with the vertical. Find the distance d of its centre of gravity "
        "from the left end.",
        "rod_forces", {"length": 2, "body": "bar", "ends": [], "walls": {"sides": True}, "hints": False,
                       "strings": [{"at": "A", "angle": -36.9, "label": "36.9°"}, {"at": "B", "angle": 53.1, "label": "53.1°"}],
                       "forces": [F("W", D_EX68, 10, "down")],
                       "dims": [{"from": "A", "to": "B", "label": "2 m", "offset": 20}, {"from": "A", "to": D_EX68, "label": "d", "offset": -40}]}),

    # ---- beyond the book
    extra("rolling-velocities", "6.1", "How the velocities of a rolling cylinder come about",
          "Each point's velocity is the velocity of the centre v_cm (grey, the same for all) plus its turning velocity ω × r about the centre (amber). At the top "
          "they add: 2v_cm. At the point of contact they cancel: 0. Press Play.",
          "rigid_motion", {"mode": "roll", "theta": 28, "decompose": True}),
    extra("cm-balance", "6.2", "The centre of mass is the balance point",
          "Two masses on a light rod balance on a support placed under their centre of mass, X = (m₁x₁ + m₂x₂)/(m₁ + m₂) — nearer the heavier mass. Press Play.",
          "centre_of_mass", {"masses": [{"at": 1, "m": 3, "label": "m_1 = 3 kg"}, {"at": 5, "m": 1, "label": "m_2 = 1 kg"}], "line": True, "balance": True, "build": True}),
    extra("decay-both-frames", "6.4", "One decay, seen from the lab and from the centre of mass",
          "The same split on one clock: from the lab the products fly off in different directions while their CM keeps moving along the original line; from the CM "
          "they fly back to back. Separating motion of the CM from motion about it makes the decay simple. Press Play.",
          "split_cm", {"frame": "both"}),
    extra("cross-product-order", "6.5", "a × b = −b × a",
          "Swapping the order reverses the turn (b to a instead of a to b), so the product points the other way, with the same size ab sin θ. Press Play.",
          "panels", panels([(T("cross_product", mode="plain"), "a × b"), (T("cross_product", mode="plain", reverse=True), "b × a")], sequence=True)),
    extra("door-torque", "6.7", "Where you push a door matters",
          "A door seen from above, hinged at A. The same push turns it fastest at the outer edge, at right angles to the door; at the middle the torque is half; "
          "pushed towards the hinge it does not turn at all (τ = r F sin θ = 0). Press Play.",
          "panels", panels([(T("rod_forces", length=1, body="bar", ends=["hinge", ""], pivot="A", supports=[{"at": "A", "kind": "pivot"}], forces=[F("F", "B", 10, "normal", arc=True)], move=True, net=True), "at the edge"),
                            (T("rod_forces", length=1, body="bar", ends=["hinge", ""], pivot="A", supports=[{"at": "A", "kind": "pivot"}], forces=[F("F", 0.5, 10, "normal", arc=True)], move=True, net=True), "at the middle"),
                            (T("rod_forces", length=1, body="bar", ends=["hinge", ""], pivot="A", supports=[{"at": "A", "kind": "pivot"}], forces=[F("F", "B", 10, "left")], move=True, net=True), "towards the hinge")],
                           columns=1, sequence=True)),
    extra("seesaw-unbalanced", "6.8", "When d₁F₁ ≠ d₂F₂ the lever tips",
          "The fulcrum is moved so the moments no longer balance: d₁F₁ = 20 N m against d₂F₂ = 30 N m. The net torque turns the lever towards the larger moment. Press Play.",
          "rod_forces", {"length": 4, "points": [{"name": "O", "at": 1}], "supports": [{"at": "O", "kind": "fulcrum"}], "pivot": "O", "values": True, "net": True, "move": True,
                         "forces": [F("F_1", "A", 20, "down", arc=True), F("F_2", "B", 10, "down", arc=True)],
                         "dims": [{"from": "A", "to": "O", "label": "d_1 = 1 m"}, {"from": "O", "to": "B", "label": "d_2 = 3 m"}]}),
    extra("omega-t-graph", "6.10", "The ω–t graph of Example 6.11: the area is the angle turned",
          "A motor wheel speeds up uniformly from 1200 rpm (40π rad/s) to 3120 rpm (104π rad/s) in 16 s: α = 4π rad/s². Just as distance is the area under v–t, the "
          "angle turned is the area under ω–t: θ = ω₀t + ½αt² = 1152π rad = 576 revolutions. Press Play.",
          "vt_area", {"v0": W0_611, "a": AL_611, "t": 16, "rotation": True, "road": True, "values": True}),
]


def main():
    bank = json.load(open(PATH, encoding="utf-8")) if os.path.exists(PATH) else {"schema": "qx-figure-bank/1", "chapter_id": CHAPTER, "figures": []}
    bank.setdefault("book", "NCERT Physics, Class 11 (Part I)")
    bank["figures"] = FIGURES + [f for f in bank.get("figures") or [] if f.get("origin") not in ("textbook", "extra")]
    os.makedirs(os.path.dirname(PATH), exist_ok=True)
    json.dump(bank, open(PATH, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    print(f"{len(FIGURES)} figures written to {os.path.relpath(PATH, ROOT)}")


if __name__ == "__main__":
    main()
