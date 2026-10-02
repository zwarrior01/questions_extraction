"""Figures of NCERT Physics Class 11, Chapter 3 (Motion in a Plane) for the figure bank.

All 20 figures of the book, each a figure tool with the book's geometry (figures-phys.js: vector_diagram, path_limit,
projectile, circular_motion), plus figures beyond the book (origin "extra") that help the ideas land: live vector
addition, subtraction and resolution, equal ranges for complementary angles, the cliff throw of Example 3.7, the cricket
ball of Example 3.8 and uniform circular motion going round.

    python experiments/notes_gen/banks/phy11_ch3_textbook.py
"""
import json
import os

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
CHAPTER = "0c443508-6b4d-40ed-9b39-957189f55164"
PATH = os.path.join(ROOT, "frontend", "notes", "data", "figures", f"{CHAPTER}.json")


def fig(num, section, title, caption, tool, params, **extra):
    fid = f"phy11-03-fig-{num.replace('.', '-')}"
    return {"id": fid, "book_ref": f"Fig. {num}", "origin": "textbook", "title": title, "caption": caption, "section": section,
            "topic_id": None, "subtopic_id": None, "tool": tool, "params": params, **extra}


def extra(slug, section, title, caption, tool, params, **more):
    return {"id": f"phy11-03-extra-{slug}", "book_ref": None, "origin": "extra", "title": title, "caption": caption, "section": section,
            "topic_id": None, "subtopic_id": None, "tool": tool, "params": params, **more}


def P(id_, at, label=None, pos="ne", dot=False, step=None):
    return {"id": id_, "at": at, "label": label if label is not None else id_, "pos": pos, **({"dot": True} if dot else {}), **({"step": step} if step is not None else {})}


def V(a, b, label=None, side="l", **kw):
    """an arrow; when played: step, start {from, to} (where it appears and moves from), turn (tail|mid), ghost"""
    return {"from": a, "to": b, **({"label": label} if label else {}), "side": side, **kw}


def VD(**kw):
    return {"tool": "vector_diagram", "params": kw}


def panels(items, columns=2, sequence=False):
    """panels; vector diagrams inside are drawn compact so their labels stay readable; sequence: Play builds (a), then (b), …"""
    def fit(t):
        return dict(t, params=dict(t["params"], compact=True)) if t["tool"] == "vector_diagram" else t
    return {"columns": columns, **({"sequence": True} if sequence else {}), "panels": [dict(fit(t), caption=c) if c else fit(t) for t, c in items]}


# Fig 3.1 (b): P, Q and the three journeys
P31b = [0.8, 0.9]
Q31b = [2.2, 3.3]

# Fig 3.4 (d): A, B, C head to tail from O
A4, B4, C4 = (3.06, 0.64), (-1.2, -2.94), (-1.46, -0.26)
O4, P41 = (0, 0), (3.06, 0.64)
P42 = (P41[0] + B4[0], P41[1] + B4[1])
P43 = (P42[0] + C4[0], P42[1] + C4[1])

# Fig 3.10 geometry: OP = A, OQ = B, OS = R; PM ⟂ OS, SN ⟂ ON
OS = (3.1, 1.7)
tM = 2.4 * OS[0] / (OS[0] ** 2 + OS[1] ** 2)
M310 = [round(OS[0] * tM, 3), round(OS[1] * tM, 3)]

# Fig 3.20: the quarter circle the cyclist rides from P to Q
import math
ARC_PQ = [[round(2 * math.cos(k * math.pi / 40), 3), round(2 * math.sin(k * math.pi / 40), 3)] for k in range(21)]

FIGURES = [
    fig("3.1", "3.2", "Position and displacement vectors",
        "(a) Position vectors r = OP and r′ = OP′; the displacement is PP′. (b) The displacement PQ is the same for the journeys PABCQ, PDQ and PBEFQ: "
        "its magnitude is less than or equal to the path length. Press Play to draw it step by step.",
        "panels", panels([
            (VD(axes={"at": [0, 0], "x": 4.6, "y": 4.2, "origin": "O"}, points=[P("P", [1.2, 2.6], pos="nw"), P("P′", [2.8, 3.15], pos="n")],
                curves=[{"points": [[0.25, 1.1], [1.2, 2.6], [2.8, 3.15], [4.1, 3.85]], "arrows": [0.98], "step": 1}],
                vectors=[V([0, 0], "P", "r", step=2), V([0, 0], "P′", "r′", side="r", step=3), V("P", "P′", step=4, color="v")],
                steps=["The object moves along its path", "At time t it is at P: position vector r = OP", "At time t′ it is at P′: position vector r′ = OP′",
                       "Displacement Δr = r′ − r, from P to P′"]), None),
            (VD(axes={"at": [0, 0], "x": 5.6, "y": 4.4, "origin": "O"},
                points=[P("P", P31b, pos="sw", step=0), P("Q", Q31b, pos="n", step=0), P("A", [2.1, 0.55], pos="s", step=1), P("B", [2.9, 1.65], pos="se", step=1),
                        P("C", [4.3, 2.75], pos="e", step=1), P("D", [0.62, 3.45], pos="nw", step=2), P("E", [5.0, 2.4], pos="e", step=3), P("F", [4.6, 4.0], pos="ne", step=3)],
                curves=[{"points": [P31b, [2.1, 0.55], [2.9, 1.65], [4.3, 2.75], Q31b], "step": 1}, {"points": [P31b, [0.45, 2.0], [0.62, 3.45], [1.5, 3.65], Q31b], "step": 2},
                        {"points": [P31b, [5.0, 2.4], [4.6, 4.0], Q31b], "smooth": False, "color": "ink", "step": 3}],
                vectors=[V("P", "Q", width=2.6, step=4)],
                steps=["Journey 1: P → A → B → C → Q", "Journey 2: P → D → Q", "Journey 3: P → E → F → Q", "Every journey: the same displacement PQ"]), None)], sequence=True)),
    fig("3.2", "3.2", "Equal and unequal vectors",
        "(a) Two equal vectors A and B: same magnitude and same direction. (b) A′ and B′ have the same length but different directions, so they are not equal. "
        "Play slides a copy of the first arrow onto the second.",
        "panels", panels([
            (VD(points=[P("O", [0, 0], pos="sw"), P("P", [2.2, 2.3]), P("Q", [1.2, -0.5], pos="sw"), P("S", [3.4, 1.8])],
                vectors=[V("O", "P", "A", step=1), V("Q", "S", "B", side="r", step=2, start={"from": "O", "to": "P"}, ghost=True)],
                steps=["Vector A", "Slide A without turning it: it lies exactly on B, so A = B"]), None),
            (VD(points=[P("O′", [0, 0], pos="sw"), P("P′", [0.9, 2.8]), P("Q′", [0.8, -0.2], pos="sw"), P("S′", [2.9, 1.8])],
                vectors=[V("O′", "P′", "A′", step=1), V("Q′", "S′", "B′", side="r", step=2, start={"from": "O′", "to": "P′"}, turn="mid", ghost=True)],
                steps=["Vector A′", "To fit B′ it has to turn: same length, different direction, A′ ≠ B′"]), None)], sequence=True)),
    fig("3.3", "3.3", "Multiplying a vector by a number",
        "(a) A and 2A: same direction, twice as long. (b) A and the vectors −A and −1.5A: multiplying by a negative number reverses the direction. "
        "Play stretches A, and shrinks it through zero to reverse it.",
        "panels", panels([
            (VD(vectors=[V([0, 0.8], [1.5, 1.15], "A", step=1), V([0, -0.1], [3, 0.6], "2A", side="r", step=2, start={"from": [0, -0.1], "to": [1.5, 0.25]})],
                steps=["Vector A", "Multiply by 2: same direction, twice as long"]), None),
            (VD(vectors=[V([1.5, 1.2], [3.0, 1.55], "A", step=1), V([1.5, 0.6], [0, 0.25], "−A", side="r", step=2, start={"from": [1.5, 0.6], "to": [3.0, 0.95]}),
                         V([2.25, 0.0], [0, -0.525], "−1.5A", side="r", step=3, start={"from": [2.25, 0.0], "to": [3.75, 0.35]})],
                steps=["Vector A", "Multiply by −1: it shrinks through zero and comes out reversed, −A", "Multiply by −1.5: reversed and 1.5 times as long"]), None)], sequence=True)),
    fig("3.4", "3.4", "Adding vectors graphically",
        "(a) Vectors A and B. (b) A and B added head to tail: R = A + B. (c) B and A added: the same R, so A + B = B + A. (d) The associative law: (A + B) + C = A + (B + C). "
        "Press Play to watch each sum being drawn.",
        "panels", panels([
            (VD(vectors=[V([0, 0], [3, 0.6], "A", step=1), V([-0.3, 1.5], [-1.3, -1.4], "B", step=2)], steps=["Vector A", "Vector B"]), None),
            (VD(points=[P("O", [0, 0], pos="w"), P("P", [3, 0.6], pos="e"), P("Q", [2.0, -2.3], pos="s")],
                vectors=[V("O", "P", "A", step=1), V("P", "Q", "B", side="r", step=2, start={"from": [0, 0], "to": [-1.0, -2.9]}, ghost=True),
                         V("O", "Q", "R = A + B", side="r", color="v", step=3)],
                steps=["Draw A from O to P", "Slide B, without turning, until its tail is on the head of A", "R = A + B: from the tail of A to the head of B"]), None),
            (VD(points=[P("Q", [0, 0], pos="n"), P("S", [-1.0, -2.9], pos="sw"), P("P", [2.0, -2.3], pos="e")],
                vectors=[V("Q", "S", "B", side="r", step=1), V("S", "P", "A", side="r", step=2, start={"from": [0, 0], "to": [3.0, 0.6]}, ghost=True),
                         V("Q", "P", "R = B + A", color="v", step=3)],
                steps=["Now start with B", "Slide A until its tail is on the head of B", "The same R: A + B = B + A"]), None),
            (VD(points=[P("o", list(O4), ""), P("p1", list(P41), ""), P("p2", list(P42), ""), P("p3", list(P43), "")],
                vectors=[V("o", "p1", "A", step=1), V("p1", "p2", "B", side="r", step=2), V("p2", "p3", "C", side="r", step=3), V("o", "p2", "A + B", color="v", at=0.4, step=4),
                         V("p1", "p3", "B + C", color="v", at=0.35, side="r", step=6), V("o", "p3", "(A + B) + C", color="v", side="r", at=0.6, step=5)],
                texts=[{"at": [-0.55, -1.2], "text": "A + (B + C)", "anchor": "end", "color": "v", "step": 7}],
                steps=["A", "B, head to tail", "C, head to tail", "A + B", "(A + B) + C, from the tail of A to the head of C", "B + C",
                       "A + (B + C) ends at the same point: the order of adding does not matter"]), None)], sequence=True)),
    fig("3.5", "3.4", "Subtracting vectors",
        "(a) Two vectors A and B; −B is also shown. (b) Subtracting B from A: R₂ = A − B = A + (−B). For comparison, R₁ = A + B is also shown. "
        "Play turns B round into −B, then adds it.",
        "panels", panels([
            (VD(vectors=[V([-1, -0.6], [3, 0.3], "A", step=1), V([7.0, 3.4], [4.2, 0.2], "B", side="r", step=2),
                         V([5.4, 0], [8.2, 3.2], "−B", side="r", step=3, start={"from": [7.0, 3.4], "to": [4.2, 0.2]}, turn="mid")],
                steps=["Vector A", "Vector B", "Turn B right round: same length, opposite direction, −B"]), None),
            (VD(points=[P("o", [0, 0], ""), P("p", [4, 0.9], ""), P("t1", [6.8, 4.1], ""), P("t2", [1.2, -2.3], "")],
                vectors=[V("o", "p", "A", step=1), V("p", "t2", "B", step=2), V("p", "t1", "−B", side="r", step=3, start={"from": "p", "to": "t2"}, turn="tail"),
                         V("o", "t1", "R_2 = A − B", color="v", step=4), V("o", "t2", "R_1 = A + B", color="v", side="r", step=5)],
                steps=["Vector A", "B with its tail on the head of A", "Turn it round its tail: −B", "R₂ = A + (−B) = A − B", "For comparison, R₁ = A + B"]), None)], sequence=True)),
    fig("3.6", "3.4", "The parallelogram method",
        "(a) Two vectors A and B with their tails at a common origin. (b) The sum A + B by the parallelogram method. (c) The parallelogram method is the same as the triangle method. "
        "Press Play to build the parallelogram.",
        "panels", panels([
            (VD(points=[P("O", [0, 0], pos="w"), P("P", [3.2, 0], pos="e"), P("Q", [1.6, 2.2], pos="n")], vectors=[V("O", "P", "A", side="r", step=1), V("O", "Q", "B", step=2)],
                steps=["A from O", "B from the same point O"]), None),
            (VD(points=[P("O", [0, 0], pos="w"), P("P", [3.2, 0], pos="e"), P("Q", [1.6, 2.2], pos="n"), P("S", [4.8, 2.2], pos="e", step=3)],
                vectors=[V("O", "P", "A", side="r", step=1), V("O", "Q", "B", step=2), V("O", "S", "R", color="v", step=4)],
                lines=[{"from": "Q", "to": "S", "step": 3}, {"from": "P", "to": "S", "step": 3}],
                steps=["A from O", "B from O", "Complete the parallelogram: QS parallel to A, PS parallel to B", "R = A + B is the diagonal from O"]), None),
            (VD(points=[P("O", [0, 0], pos="w"), P("P", [3.2, 0], pos="e"), P("Q", [1.6, 2.2], pos="n", step=1), P("S", [4.8, 2.2], pos="e")],
                vectors=[V("O", "P", "A", side="r", step=1), V("P", "S", "B", side="r", step=2, start={"from": "O", "to": "Q"}), V("O", "S", "R", color="v", step=3)],
                lines=[{"from": "O", "to": "Q", "step": 1}, {"from": "Q", "to": "S", "step": 1}],
                steps=["The parallelogram of (b)", "B slides from OQ to PS: it is the same vector", "R closes the triangle OPS: the triangle law gives the same R"]), None)], columns=3, sequence=True)),
    fig("3.7", "3.4", "Rain and wind: where to hold the umbrella (Example 3.1)",
        "Rain falls with v_r = 35 m s⁻¹; wind blows east to west with v_w = 12 m s⁻¹. The resultant R makes θ = tan⁻¹(12/35) ≈ 19° with the vertical, so the umbrella "
        "should lean about 19° towards the east.",
        "vector_diagram", {"points": [P("o", [0, 0], "")], "vectors": [V("o", [-1.2, 0], "v_w", side="r", step=2), V("o", [0, -3.5], "v_r", step=1), V("o", [-1.2, -3.5], "R", color="v", side="r", step=3)],
                           "arcs": [{"at": "o", "from": -109, "to": -90, "r": 30, "label": "θ", "step": 3}], "compass": {"at": [2.6, -1.4], "len": 0.8},
                           "steps": ["Rain falls straight down: v_r = 35 m/s", "Wind blows from east to west: v_w = 12 m/s", "Resultant R, θ = tan⁻¹(12/35) ≈ 19° from the vertical"]}),
    fig("3.8", "3.5", "Resolving a vector along two given directions",
        "(a) Two non-collinear vectors a and b. (b) A = OP resolved into λa (along a) and μb (along b): A = λa + μb.",
        "panels", panels([
            (VD(vectors=[V([0, 0], [1.4, -0.4], "a", side="r", step=1), V([1.0, 1.2], [0.46, 2.24], "b", side="r", step=2)], steps=["Direction a", "Direction b"]), None),
            (VD(points=[P("O", [0, 0], pos="w"), P("Q", [3.08, -0.88], pos="e"), P("P", [1.24, 2.66], pos="n")],
                vectors=[V("O", "P", "A", step=1), V("O", "Q", "λa", side="r", color="v", step=2), V("Q", "P", "μb", side="r", color="v", step=3)],
                steps=["The vector A = OP", "Along a from O to Q: λa", "Along b from Q to P: μb, so A = λa + μb"]), None)], sequence=True)),
    fig("3.9", "3.5", "Unit vectors and the components of a vector",
        "(a) Unit vectors î, ĵ and k̂ along the x-, y- and z-axes. (b) A vector A resolved into A₁ and A₂ along the x- and y-axes. (c) A₁ = A_x î and A₂ = A_y ĵ; θ is the angle A makes with the x-axis.",
        "panels", panels([
            (VD(axes={"at": [0, 0], "x": 3.6, "y": 3.4, "z": 3.4, "origin": "O"},
                vectors=[V([0, 0], [1, 0], "î", side="r", step=1), V([0, 0], [0, 1], "ĵ", side="r", step=2), V([0, 0], [-0.6, -0.6], "k̂", step=3)],
                steps=["î: length 1 along x", "ĵ: length 1 along y", "k̂: length 1 along z"]), None),
            (VD(axes={"at": [0, 0], "x": 3.8, "y": 3.4, "origin": "O"},
                vectors=[V([0, 0], [3, 2.8], "A", side="r", color="v", step=1), V([0, 0], [3, 0], "A_1", side="r", step=3), V([0, 0], [0, 2.8], "A_2", step=3)],
                lines=[{"from": [3, 2.8], "to": [3, 0], "step": 2}, {"from": [3, 2.8], "to": [0, 2.8], "step": 2}],
                steps=["Vector A", "Drop perpendiculars from its head to the axes", "A₁ along x and A₂ along y: A = A₁ + A₂"]), None),
            (VD(axes={"at": [0, 0], "x": 3.8, "y": 3.4, "origin": "O"},
                vectors=[V([0, 0], [3, 2.8], "A", side="r", color="v", step=1), V([0, 0], [3, 0], "A_x î", side="r", step=3), V([0, 0], [0, 2.8], "A_y ĵ", step=3)],
                lines=[{"from": [3, 2.8], "to": [3, 0], "step": 2}, {"from": [3, 2.8], "to": [0, 2.8], "step": 2}], arcs=[{"at": [0, 0], "from": 0, "to": 43, "r": 30, "label": "θ", "step": 1}],
                steps=["A at angle θ to the x-axis", "Perpendiculars to the axes", "A_x î and A_y ĵ, with A_x = A cos θ and A_y = A sin θ"]), None)], columns=3, sequence=True)),
    fig("3.10", "3.6", "Law of cosines and law of sines (Example 3.2)",
        "OP = A and OQ = B make angle θ; OS = R = A + B. SN ⟂ ON and PM ⟂ OS give R² = A² + B² + 2AB cos θ and R/sin θ = A/sin β = B/sin α. Press Play to follow the construction.",
        "vector_diagram", {"points": [P("O", [0, 0], pos="sw"), P("P", [2.4, 0], pos="s"), P("N", [3.1, 0], pos="se"), P("Q", [0.7, 1.7], pos="n"), P("S", list(OS), pos="ne"), P("M", M310, pos="nw")],
                           "vectors": [V("O", "P", "A", side="r", step=1), V("O", "Q", "B", step=2), V("O", "S", "R", color="v", at=0.7, step=4)],
                           "lines": [{"from": "Q", "to": "S", "step": 3}, {"from": "P", "to": "S", "step": 3}, {"from": "P", "to": "N", "step": 5}, {"from": "S", "to": "N", "step": 5},
                                     {"from": "P", "to": "M", "step": 6}],
                           "arcs": [{"at": "O", "from": 0, "to": 67.6, "r": 40, "label": "θ", "step": 2}, {"at": "O", "from": 0, "to": 28.7, "r": 60, "label": "α", "step": 4},
                                    {"at": "P", "from": 0, "to": 67.6, "r": 26, "label": "θ", "step": 5}, {"at": "S", "from": 208.7, "to": 247.6, "r": 30, "label": "β", "step": 6}],
                           "right": [{"at": "N", "a": 180, "b": 90, "step": 5}, {"at": "M", "a": 28.7, "b": -61.3, "step": 6}],
                           "steps": ["A = OP", "B = OQ, at angle θ to A", "Complete the parallelogram OPSQ", "R = OS = A + B, at angle α to A",
                                     "Extend OP to N with SN ⟂ ON: PN = B cos θ, SN = B sin θ, so R² = A² + B² + 2AB cos θ",
                                     "Drop PM ⟂ OS: PM = A sin α = B sin β, which gives the law of sines"]}),
    fig("3.11", "3.6", "Motorboat and water current (Example 3.3)",
        "The boat heads north at v_b = 25 km/h; the current flows at v_c = 10 km/h, 60° east of south. The resultant R ≈ 22 km/h makes φ ≈ 23.4° with north.",
        "vector_diagram", {"points": [P("o", [0, 0], "")], "compass": {"at": [0, 0], "len": 3.4},
                           "vectors": [V("o", [0, 2.5], "v_b", step=1), V("o", [0.866, -0.5], "v_c", side="r", at=0.8, step=2), V("o", [0.866, 2.0], "R", side="r", color="v", at=0.85, step=4)],
                           "lines": [{"from": [0, 2.5], "to": [0.866, 2.0], "step": 3}, {"from": [0.866, -0.5], "to": [0.866, 2.0], "step": 3}],
                           "arcs": [{"at": "o", "from": 66.6, "to": 90, "r": 34, "label": "φ", "step": 4}, {"at": "o", "from": -30, "to": 90, "r": 22, "label": "", "step": 2},
                                    {"at": "o", "from": -90, "to": -30, "r": 30, "label": "60°", "step": 2}], "texts": [{"at": [0.35, 0.25], "text": "θ", "step": 2}],
                           "steps": ["The boat heads north: v_b = 25 km/h", "The current: 10 km/h, 60° east of south (θ = 120° from v_b)", "Complete the parallelogram",
                                     "R ≈ 22 km/h, at φ ≈ 23.4° east of north"]}),
    fig("3.12", "3.7", "Position vector, displacement and average velocity",
        "(a) The position vector r = x î + y ĵ. (b) The displacement Δr from P to P′ and the average velocity v̄, along Δr; Δx and Δy are its components. "
        "Play draws r and its components, then moves the object on from P to P′.",
        "panels", panels([
            (VD(axes={"at": [0, 0], "x": 3.4, "y": 3.8, "origin": "O"}, points=[P("P", [2, 3], pos="ne")], vectors=[V([0, 0], "P", "r", side="r", color="v", step=1)],
                lines=[{"from": "P", "to": [2, 0], "step": 2}, {"from": "P", "to": [0, 3], "step": 2}],
                texts=[{"at": [1.0, -0.35], "text": "x î", "anchor": "middle", "step": 2}, {"at": [-0.15, 1.6], "text": "y ĵ", "anchor": "end", "step": 2}],
                steps=["Position vector r = OP", "Its components along the axes: r = x î + y ĵ"]), None),
            ({"tool": "path_limit", "params": {"mode": "displacement", "dt": 0.32}}, None)], sequence=True)),
    fig("3.13", "3.7", "Average velocity approaches the velocity as Δt → 0",
        "As Δt shrinks (a) → (c), Δr shrinks and its direction turns towards the tangent; (d) in the limit the velocity v is along the tangent to the path. Play shrinks Δt.",
        "panels", panels([({"tool": "path_limit", "params": {"mode": "velocity", "dt": d, **({"index": i} if i else {})}}, None)
                          for d, i in ((0.48, 1), (0.3, 2), (0.14, 3), (0, None))], columns=4)),
    fig("3.14", "3.7", "Components of velocity",
        "The components v_x and v_y of velocity v and the angle θ it makes with the x-axis: v_x = v cos θ, v_y = v sin θ. Play draws v, then its components.",
        "path_limit", {"mode": "components"}),
    fig("3.15", "3.7", "Average acceleration approaches the acceleration as Δt → 0",
        "The average acceleration is along Δv = v′ − v for intervals Δt₁ > Δt₂ > Δt₃ (a)–(c); (d) in the limit Δt → 0 it becomes the acceleration a. Play shrinks Δt.",
        "panels", panels([({"tool": "path_limit", "params": {"mode": "acceleration", "dt": d, **({"index": i} if i else {})}}, None)
                          for d, i in ((0.42, 1), (0.28, 2), (0.14, 3), (0, None))], columns=4)),
    fig("3.16", "3.9", "Motion of an object projected with velocity v₀ at angle θ₀",
        "The launch velocity v₀ has components v₀ cos θ₀ (horizontal, unchanged) and v₀ sin θ₀ (vertical, reduced by gravity); a = −g ĵ. "
        "Play splits v₀ into its components, then launches the ball.",
        "projectile", {"v0": 20, "theta": 55, "mode": "launch"}),
    fig("3.17", "3.9", "The path of a projectile is a parabola",
        "The velocity and its components at several points: v_x stays v₀ cos θ₀; v_y shrinks to 0 at the top (θ = 0) and reaches −v₀ sin θ₀ at landing (θ = −θ₀). "
        "Press Play to fly the ball.",
        "projectile", {"v0": 20, "theta": 60, "mode": "path"}),
    fig("3.18", "3.10", "Velocity and acceleration in uniform circular motion",
        "As the time interval Δt decreases from (a) to (c), Δv = v′ − v (triangle) points ever more exactly towards the centre; in the limit (c) the acceleration a is towards the centre C. "
        "Play draws v and v′, carries them to one point G and draws Δv between their heads.",
        "panels", panels([({"tool": "circular_motion", "params": {"dtheta": 100}}, None), ({"tool": "circular_motion", "params": {"dtheta": 55}}, None),
                          ({"tool": "circular_motion", "params": {"dtheta": 0}}, None)], columns=3, sequence=True)),
    fig("3.19", "Exercises", "Three girls skating from P to Q (Exercise 3.8)",
        "Three girls skate on a circular ice ground of radius 200 m from P to the diametrically opposite point Q along different paths.",
        "vector_diagram", {"circles": [{"at": [0, 0], "r": 2}], "points": [P("P", [0, -2], pos="s"), P("Q", [0, 2], pos="n")],
                           "curves": [{"points": [[0, -2], [0, 2]], "smooth": False, "color": "ink", "arrows": [0.55], "step": 2},
                                      {"points": [[0, -2], [-0.55, -1.2], [-0.7, 0.2], [-0.45, 1.0], [0, 2]], "arrows": [0.6], "step": 1},
                                      {"points": [[0, -2], [1.0, -1.5], [0.55, -0.85], [1.25, -0.3], [1.75, 0.35], [1.1, 0.85], [0.4, 0.7], [0.3, 1.4], [0, 2]], "arrows": [0.3], "step": 3}],
                           "texts": [{"at": [-0.95, 0.1], "text": "A", "step": 1}, {"at": [0.12, 0.1], "text": "B", "step": 2}],
                           "steps": ["Path A: along a curve", "Path B: straight across", "The third path winds about"]}),
    fig("3.20", "Exercises", "Cyclist in a circular park (Exercise 3.9)",
        "A cyclist goes from the centre O to the edge P, along the circumference to Q, and back to O along QO.",
        "vector_diagram", {"circles": [{"at": [0, 0], "r": 2}], "points": [P("O", [0, 0], pos="sw"), P("P", [2, 0], pos="e"), P("Q", [0, 2], pos="n")],
                           "curves": [{"points": [[0, 0], [2, 0]], "smooth": False, "arrows": [0.55], "step": 1}, {"points": ARC_PQ, "smooth": False, "arrows": [0.5], "step": 2},
                                      {"points": [[0, 2], [0, 0]], "smooth": False, "arrows": [0.35], "step": 3}],
                           "steps": ["From the centre O to the edge at P", "Along the edge from P to Q", "Back from Q to O"]}),

    # ---- beyond the book
    extra("triangle-law", "3.4", "Triangle law, live",
          "Press Play: B appears at O and slides, without turning, until its tail sits on the head of A; then R joins the tail of A to the head of B. Change B and its angle to see R = √(A² + B² + 2AB cos θ).",
          "vector_add", {"A": 4, "alpha": 10, "B": 3, "beta": 70, "mode": "triangle"}),
    extra("parallelogram-law", "3.4", "Parallelogram law, live",
          "With both tails at O, R is the diagonal of the parallelogram — the same vector the triangle law gives. Play completes the parallelogram, then draws R.",
          "vector_add", {"A": 4, "alpha": 0, "B": 3, "beta": 60, "mode": "parallelogram"}),
    extra("subtraction", "3.4", "Subtraction, live: A − B = A + (−B)",
          "Reverse B and add it to A. Play turns B right round into −B, slides it to the head of A, then draws A − B.",
          "vector_add", {"A": 4, "alpha": 0, "B": 3, "beta": 60, "mode": "subtract"}),
    extra("resolve", "3.5", "Resolving a vector into components, live",
          "A_x = A cos θ and A_y = A sin θ; turn θ past 90° and watch A_x become negative. Play drops the perpendiculars, then draws the components.",
          "vector_add", {"A": 5, "alpha": 37, "mode": "resolve"}),
    extra("complementary-angles", "3.9", "Equal ranges for complementary angles (Example 3.6)",
          "Same speed, three angles: 30° and 60° (45° ∓ 15°) land at the same point; 45° goes farthest.",
          "projectile", {"v0": 20, "theta": 45, "compare": [30, 60], "mode": "plain"}),
    extra("cliff-throw", "3.9", "A stone thrown horizontally from a cliff (Example 3.7)",
          "Thrown at 15 m/s from 490 m: it falls for 10 s and lands 150 m out. Play it: v_x never changes, v_y grows like free fall.",
          "projectile", {"v0": 15, "theta": 0, "h0": 490, "mode": "plain"}),
    extra("cricket-ball", "3.9", "A cricket ball thrown at 28 m/s, 30° up (Example 3.8)",
          "Greatest height 10 m, back to the same level after 2.9 s, 69 m away. Change the speed and angle to explore.",
          "projectile", {"v0": 28, "theta": 30, "mode": "path", "values": True}),
    extra("circular-play", "3.10", "Uniform circular motion, going round",
          "Press Play: the speed stays the same but the velocity keeps turning, so there is an acceleration — always towards the centre, a = v²/R.",
          "circular_motion", {"full": True, "R": 5, "v": 10}),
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
