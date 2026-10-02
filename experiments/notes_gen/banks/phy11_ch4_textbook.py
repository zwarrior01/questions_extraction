"""Figures of NCERT Physics Class 11, Chapter 4 (Laws of Motion) for the figure bank.

All 16 figures of the book, each a figure tool with the book's values (figures-phys.js). Free-body diagrams use
free_body, which adds its forces with the same vector code as vector_diagram (Ch 3); Fig 4.7 is a vector_diagram whose
sums the tool works out. Figures beyond the book (origin "extra"): friction as the push grows, tilting a plane until the
block slips, a weighing scale in a lift, the recoil of a gun, an Atwood machine and a free-body diagram that moves.

    python experiments/notes_gen/banks/phy11_ch4_textbook.py
"""
import json
import math
import os

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
CHAPTER = "70e43fcc-4ea1-4294-8d81-b6a797b5ca8a"
PATH = os.path.join(ROOT, "frontend", "notes", "data", "figures", f"{CHAPTER}.json")


def fig(num, section, title, caption, tool, params, **extra):
    fid = f"phy11-04-fig-{num.replace('.', '-').replace('(', '').replace(')', '')}"
    return {"id": fid, "book_ref": f"Fig. {num}", "origin": "textbook", "title": title, "caption": caption, "section": section,
            "topic_id": None, "subtopic_id": None, "tool": tool, "params": params, **extra}


def extra(slug, section, title, caption, tool, params, **more):
    return {"id": f"phy11-04-extra-{slug}", "book_ref": None, "origin": "extra", "title": title, "caption": caption, "section": section,
            "topic_id": None, "subtopic_id": None, "tool": tool, "params": params, **more}


def panels(items, columns=2, sequence=False):
    """panels; vector diagrams inside are drawn compact so their labels stay readable; sequence: Play builds (a), then (b), …"""
    def fit(t):
        return dict(t, params=dict(t["params"], compact=True)) if t["tool"] == "vector_diagram" else t
    return {"columns": columns, **({"sequence": True} if sequence else {}), "panels": [dict(fit(t), caption=c) if c else fit(t) for t, c in items]}


def T(tool, **params):
    return {"tool": tool, "params": params}


def F(label, mag, dir=None, angle=None, **kw):
    """a force for free_body"""
    return {"label": label, "mag": mag, **({"dir": dir} if dir else {}), **({"angle": angle} if angle is not None else {}), **kw}


# Example 4.6: 6 kg hung, pulled with 50 N at P (g = 10)
TH46 = math.degrees(math.atan2(50, 60))
T1_46 = math.hypot(50, 60)
# Example 4.9: trolley 20 kg, block 3 kg, μk = 0.04, g = 10 → a = 22/23, T = 27.1 N
A49 = (30 - 0.04 * 200) / 23
T49 = 20 * A49 + 8
# Example 4.8: 4 kg block about to slip at 15°
MG48 = 4 * 9.8
TH48 = math.radians(15)

# Fig 4.7: F₃ = −(F₁ + F₂) for F₁ = 2 at 70°, F₂ = 2.4 at 12° (the triangle closes on itself)
_sx = 2 * math.cos(math.radians(70)) + 2.4 * math.cos(math.radians(12))
_sy = 2 * math.sin(math.radians(70)) + 2.4 * math.sin(math.radians(12))
F3_MAG, F3_ANG = round(math.hypot(_sx, _sy), 4), round(math.degrees(math.atan2(-_sy, -_sx)) % 360, 3)

FIGURES = [
    fig("4.1(a)", "4.3", "Galileo: a ball on an inclined plane",
        "(i) Moving down an inclined plane, the ball speeds up; (ii) moving up, it slows down; (iii) on a level plane its speed stays the same. "
        "On a frictionless level plane an object needs no force to keep moving. Press Play.",
        "panels", panels([(T("galileo_planes", mode="single", kind="down"), "(i)"), (T("galileo_planes", mode="single", kind="up"), "(ii)"),
                          (T("galileo_planes", mode="single", kind="level"), "(iii)")], columns=3, sequence=True) | {"letters": False}),
    fig("4.1(b)", "4.3", "The law of inertia from a double inclined plane",
        "A ball released from rest on one plane rolls down and climbs the other to the same height (no friction). The gentler the second slope, the farther it "
        "goes; when it is level, the ball never stops. Press Play.",
        "panels", panels([(T("galileo_planes", mode="double", angle1=30, angle2=40), None), (T("galileo_planes", mode="double", angle1=30, angle2=15), None),
                          (T("galileo_planes", mode="double", angle1=30, angle2=0), None)], columns=1, sequence=True) | {"letters": False}),
    fig("4.2", "4.4", "Net force zero: a book at rest, a car at constant velocity",
        "(a) A book at rest on the table: its weight W and the normal force R cancel. (b) A car moving with constant velocity: the net force on it is zero. "
        "Play drives the car.",
        "panels", panels([
            (T("free_body", body="box", body_label="book", surface={"angle": 0}, forces=[F("R", 1, "up"), F("W", 1, "down")], net=True, build=True), None),
            (T("free_body", body="car", surface={"angle": 0}, forces=[F("N", 1, "up"), F("W", 1, "down")], net=True, mass=1000, move=True, v0=10), None)], sequence=True)),
    fig("4.3", "4.5", "Catching a cricket ball",
        "Force depends not only on the change in momentum but also on how fast it happens. A seasoned cricketer draws in his hands during a catch, "
        "allowing a longer time to stop the ball, and so needs a smaller force. The same impulse mu (equal areas on the F–t graph). Press Play.",
        "impulse_catch", {"m": 0.15, "u": 20, "t1": 0.01, "t2": 0.1}),
    fig("4.4", "4.5", "A stone whirled on a string",
        "Force is needed to change the direction of momentum even if its size stays the same: we feel it while whirling a stone in a horizontal circle "
        "with uniform speed on a string. The tension T pulls the stone towards the hand. Press Play.",
        "circular_motion", {"full": True, "string": True, "m": 0.2, "R": 1, "v": 4}),
    fig("4.5", "4.5", "A stone dropped from an accelerating train",
        "Acceleration at an instant is set by the force at that instant. The moment after a stone is dropped out of an accelerated train it has no "
        "horizontal acceleration or force (air resistance neglected): it keeps no memory of the train's acceleration. Press Play.",
        "train_drop", {"a": 4, "v0": 10, "h": 2.5}),
    fig("4.6", "4.6", "Billiard balls rebounding from a wall (Example 4.5)",
        "Two identical balls strike a rigid wall with the same speed u and rebound with it: (a) head-on, (b) at 30° to the normal. In both the impulse, "
        "and so the force on the wall, is normal to the wall; the ratio of their sizes is 2mu / (2mu cos 30°) = 2/√3 ≈ 1.2. Press Play.",
        "panels", panels([(T("wall_bounce", angle=0, u=1, m=1), None), (T("wall_bounce", angle=30, u=1, m=1), None)], sequence=True)),
    fig("4.7", "4.8", "Equilibrium under concurrent forces",
        "Two forces in equilibrium are equal and opposite. With three, F₃ is equal and opposite to the resultant of F₁ and F₂ (parallelogram), so the three "
        "forces form a closed triangle taken in the same sense. Press Play to build each one.",
        "panels", panels([
            ({"tool": "vector_diagram", "params": {"vectors": [{"label": "F_1", "mag": 2, "angle": 0, "from": [-2.1, 0]}, {"label": "F_2", "mag": 2, "angle": 180, "from": [2.1, 0]}],
                                                    "points": [{"id": "O", "at": [0, 0], "label": "", "dot": True}], "build": True}}, None),
            ({"tool": "vector_diagram", "params": {"vectors": [{"label": "F_1", "mag": 2, "angle": 70}, {"label": "F_2", "mag": 2.4, "angle": 12, "side": "r"},
                                                                {"label": "", "name": "R", "sum": ["F_1", "F_2"], "construct": "parallelogram", "dashed": True, "color": "pencil", "width": 1.4},
                                                                {"label": "F_3", "sum": ["-F_1", "-F_2"], "side": "r"}], "build": True}}, None),
            ({"tool": "vector_diagram", "params": {"vectors": [{"label": "F_3", "name": "F3", "mag": F3_MAG, "angle": F3_ANG, "side": "r"},
                                                                {"label": "F_1", "mag": 2, "angle": 70, "from": "head:F3"}, {"label": "F_2", "mag": 2.4, "angle": 12, "from": "head:F_1", "side": "r"}],
                                                    "build": True}}, None)], columns=3, sequence=True)),
    fig("4.8", "4.8", "A mass hung by a rope, pulled sideways (Example 4.6)",
        "(a) A 6 kg mass hangs from a 2 m rope; a horizontal 50 N force acts at the mid-point P (g = 10 m s⁻²). (b) Free-body diagram of W: T₂ = 60 N. "
        "(c) Free-body diagram of P: T₁ cos θ = T₂ = 60 N and T₁ sin θ = 50 N, so tan θ = 5/6 and θ = 40°.",
        "panels", panels([
            (T("rope_pull", m=6, g=10, F=50, hints=False), None),
            (T("free_body", body="dot", body_label="W", forces=[F("T_2", 60, "up"), F("60 N", 60, "down")], net=True, build=True), None),
            (T("free_body", body="dot", body_label="P", forces=[F("T_1", round(T1_46, 2), angle=round(90 + TH46, 2)), F("T_2", 60, "down"), F("50 N", 50, "right")], net=True, build=True), None)],
            columns=3, sequence=True)),
    fig("4.9", "4.9", "Some examples of contact forces in mechanics",
        "Tension T in the rope of a crane, the spring force kx, the viscous drag on a rod stirred in a liquid, and the upthrust on a body in a liquid — each "
        "with the weight mg.",
        "panels", panels([(T("contact_forces", kind="crane"), "tension"), (T("contact_forces", kind="spring"), "spring force"),
                          (T("contact_forces", kind="stir"), "viscous drag"), (T("contact_forces", kind="immersed"), "upthrust")], columns=4)),
    fig("4.10", "4.9", "Static and sliding friction",
        "(a) Impending motion of the body is opposed by static friction: f_s equals F. When F exceeds the maximum static friction the body begins to move. "
        "(b) Once in motion it is subject to kinetic friction f_k, which opposes relative motion and is usually less than the maximum static friction. Press Play.",
        "panels", panels([
            (T("free_body", body="box", surface={"angle": 0}, forces=[F("F", 1, "right"), F("f_s", 1, "left")], net=True, build=True), None),
            (T("free_body", body="box", surface={"angle": 0}, forces=[F("F", 1, "right"), F("f_k", 0.6, "left")], mass=1, move=True, v0=0.5), None)], sequence=True)),
    fig("4.11", "4.9", "A block about to slip on an inclined plane (Example 4.8)",
        "A 4 kg block on a plane tilted to θ = 15°, just about to slide: mg sin θ = f_s and mg cos θ = N. At the limit f_s = μ_s N, so μ_s = tan θ_max = tan 15° = 0.27. "
        "Press Play to build the free-body diagram.",
        "free_body", {"body": "box", "body_label": "m", "surface": {"angle": 15}, "mass": 4,
                      "forces": [F("mg", MG48, "down"), F("N", round(MG48 * math.cos(TH48), 3), "normal"), F("f_s", round(MG48 * math.sin(TH48), 3), "up_slope")],
                      "components": [{"of": "mg", "axis": "surface", "labels": ["mg sin θ", "mg cos θ"]}], "net": True, "build": True}),
    fig("4.12", "4.9", "A trolley pulled by a hanging block (Example 4.9)",
        "(a) A 20 kg trolley on a table (μ_k = 0.04) pulled by a 3 kg block over a pulley (g = 10 m s⁻²). (b) Free-body diagram of the block: 30 − T = 3a. "
        "(c) Free-body diagram of the trolley (horizontal forces): T − f_k = 20a. So a = 22/23 ≈ 0.96 m s⁻² and T = 27.1 N. Press Play.",
        "panels", panels([
            (T("pulley_blocks", m1=20, m2=3, mu_k=0.04, g=10, hints=False), None),
            (T("free_body", body="dot", body_label="w", forces=[F("T", round(T49, 2), "up"), F("30 N", 30, "down")], build=True), None),
            (T("free_body", body="dot", body_label="W", forces=[F("T", round(T49, 2), "right"), F("f_k", 8, "left")], build=True), None)], columns=2, sequence=True)),
    fig("4.13", "4.9", "Some ways of reducing friction",
        "(a) Ball bearings placed between moving parts of a machine: rolling friction is much smaller than sliding friction. (b) A compressed cushion of air "
        "between surfaces in relative motion. Press Play.",
        "panels", panels([(T("friction_reducers", kind="bearings"), None), (T("friction_reducers", kind="air_cushion"), None)])),
    fig("4.14", "4.10", "Circular motion of a car on a level road and on a banked road",
        "(a) On a level road the friction f on the tyres provides the centripetal force mv²/R towards the centre O. (b) On a banked road the horizontal parts of "
        "N and f, N sin θ + f cos θ, provide it, while N cos θ = mg + f sin θ. Change θ and μ_s to see the greatest safe speed.",
        "panels", panels([(T("banked_road", mode="level", mu_s=0.6, R=3), None), (T("banked_road", mode="banked", theta=15, mu_s=0.2, R=300), None)], columns=1)),
    fig("4.15", "4.11", "Free-body diagrams: a block, then a block with a cylinder on it (Example 4.12)",
        "A 2 kg block on a soft floor: R = 20 N. With a 25 kg cylinder on top the floor yields and both go down at 0.1 m s⁻²: 270 − R′ = 27 × 0.1, so R′ = 267.3 N "
        "(g = 10 m s⁻²). The free-body diagram of the system shows no internal forces between block and cylinder.",
        "panels", panels([
            (T("free_body", body="box", surface={"angle": 0}, forces=[]), "block on the floor"),
            (T("free_body", body="box", forces=[F("R", 20, "up"), F("20 N", 20, "down")], net=True, build=True), "free-body diagram of the block"),
            (T("free_body", body="block_cylinder", surface={"angle": 0}, forces=[], acceleration={"dir": "down", "label": "0.1 m s⁻²"}), "block + cylinder"),
            (T("free_body", body="block_cylinder", forces=[F("R′", 267.3, "up"), F("270 N", 270, "down")], build=True), "free-body diagram of the system")])),
    fig("4.16", "Exercises", "Position–time graph of a particle of mass 4 kg (Exercise 4.14)",
        "x = 0 for t < 0; x rises uniformly to 3 m at t = 4 s (point A) and stays there after that.",
        "motion_plot", {"x": {"label": "t (s)", "min": -2.5, "max": 7, "ticks": [{"at": 4, "label": "4"}]}, "y": {"label": "x (m)", "min": 0, "max": 4.2, "ticks": [{"at": 3, "label": "3"}]},
                        "curves": [{"id": "graph", "points": [[-2.5, 0], [0, 0], [4, 3], [7, 3]], "smooth": False}], "points": [{"id": "A", "at": [4, 3], "label": "A", "dot": False, "pos": "s"}],
                        "origin": "0"}),

    # ---- beyond the book
    extra("train-drop-two-views", "4.5", "How the path of Fig 4.5 comes about: the ground view and the train view",
          "Above, from the ground: once let go, the stone keeps the speed v₀ it had, while the accelerating train pulls ahead — the red ticks show where the door "
          "is at each moment, and the gap ½at² grows. Below, from the train: that growing gap is the stone falling back behind the door (the book's Fig 4.5). Press Play.",
          "train_drop", {"a": 4, "v0": 3, "h": 2.5, "frame": "both"}),
    extra("friction-graph", "4.9", "Friction as you push harder",
          "Static friction matches the push, up to (f_s)max = μ_s N; then the block slips and kinetic friction μ_k N — smaller — takes over, so the block "
          "speeds up. Press Play to push harder and harder.",
          "friction_ramp", {"m": 2, "mu_s": 0.5, "mu_k": 0.3}),
    extra("incline-tilt", "4.9", "Tilt the plane until the block slips (Example 4.8)",
          "Play tilts the plane slowly: the block stays while mg sin θ ≤ μ_s mg cos θ and slips once tan θ > μ_s — whatever its mass.",
          "incline_tilt", {"mu_s": 0.27, "m": 4}),
    extra("lift-scale", "4.11", "Your weight in a lift (Exercise 4.13)",
          "A weighing scale reads the normal force N = m(g + a): more while the lift accelerates upward, less downward, your true weight at rest or "
          "steady speed, zero in free fall. Change a.",
          "lift_scale", {"m": 70, "a": 5, "g": 10}),
    extra("recoil", "4.7", "Recoil of a gun: momentum is conserved",
          "Before firing, the total momentum is zero; after, the bullet and the gun carry equal and opposite momenta, so the gun recoils with V = mv/M.",
          "recoil", {"M": 4, "m": 0.05, "v": 300}),
    extra("atwood", "4.11", "Two blocks over a pulley (Atwood machine)",
          "The heavier block goes down, the lighter up, both with a = (m₂ − m₁)g/(m₁ + m₂); the string tension is the same on both sides. Press Play.",
          "pulley_blocks", {"m1": 3, "m2": 5, "mode": "atwood", "g": 10}),
    extra("push-block", "4.5", "F = ma: a push and friction move a block",
          "A 2 kg block pushed with 10 N against 4 N of kinetic friction: the net force is 6 N, so a = 3 m s⁻². Press Play to draw the forces, then watch it speed up.",
          "free_body", {"body": "box", "body_label": "2 kg", "surface": {"angle": 0}, "mass": 2, "move": True, "values": True, "net": True, "build": True,
                        "forces": [F("F", 10, "right"), F("f_k", 4, "left"), F("mg", 19.6, "down"), F("N", 19.6, "up")]}),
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
