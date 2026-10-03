"""Textbook figures of NCERT Physics Class 11, Chapter 2 (Motion in a Straight Line) for the figure bank.

Each figure is a figure tool with the book's own values (figures-phys.js, figures.js), so notes and questions can reuse
it and the notes can add sliders. Writes the textbook entries into frontend/notes/data/figures/<chapter>.json, keeping
any figures collected from the notes; then run figure_bank.py <chapter> to check every figure and refresh the index.

    python experiments/notes_gen/banks/phy11_ch2_textbook.py
"""
import json
import os

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
CHAPTER = "f4639796-d4a8-49ff-b761-032cde9d4ee2"
PATH = os.path.join(ROOT, "frontend", "notes", "data", "figures", f"{CHAPTER}.json")


def fig(num, section, title, caption, tool, params, **extra):
    ref = num if num.startswith("Table") else f"Fig. {num}"
    slug = num.lower().replace("table ", "table-").replace(".", "-")
    fid = f"phy11-02-{slug}" if slug.startswith("table") else f"phy11-02-fig-{slug}"
    return {"id": fid, "book_ref": ref, "origin": "textbook", "title": title, "caption": caption, "section": section,
            "topic_id": None, "subtopic_id": None, "tool": tool, "params": params, **extra}


def mp(x, y, **kw):
    """motion_plot params; x and y are (label, min, max[, ticks])."""
    ax = lambda a: {"label": a[0], "min": a[1], "max": a[2], **({"ticks": a[3]} if len(a) > 3 else {})}
    return {"x": ax(x), "y": ax(y), **kw}


def line(id_, a, b, **kw):
    return {"id": id_, "points": [a, b], "smooth": False, **kw}


def guides(*pairs):
    return [{"from": a, "to": b} for a, b in pairs]


def tk(at, label, above=False):
    return {"at": at, "label": label, **({"above": True} if above else {})}


def panel(params, caption=None):
    return {"tool": "motion_plot", "params": {**params, "compact": True}, **({"caption": caption} if caption else {})}


# Fig 2.12 (b): a bouncing ball. Between bounces v falls with the same slope (−g); at each bounce it jumps from −u to +0.68u.
SLOPE, T_END = 2.3, 4.2
BOUNCE, t, v, v_end = [], -0.85, 1.95, -2.3
while t < T_END:
    t1 = min(t + (v - v_end) / SLOPE, T_END)
    BOUNCE.append(line(f"flight-{len(BOUNCE) + 1}", [round(t, 3), round(v, 3)], [round(t1, 3), round(v - SLOPE * (t1 - t), 3)]))
    v = 0.68 * abs(v_end)
    t, v_end = t1 + 0.05, -v

GALILEO = [["0", "0", "0", "", ""]] + [
    [f"${k}\\tau$" if k > 1 else "$\\tau$", f"$-{k * k}(1/2) g\\tau^2$" if k > 1 else "$-(1/2) g\\tau^2$", f"${k * k} y_0$" if k > 1 else "$y_0$",
     f"${2 * k - 1} y_0$" if k > 1 else "$y_0$", str(2 * k - 1)] for k in range(1, 7)]

FIGURES = [
    fig("2.1", "2.2", "Determining velocity from the position-time graph",
        "Velocity at t = 4 s is the slope of the tangent to the graph at that instant. For x = 0.08 t³ the chords P₁P₂ (Δt = 2 s) "
        "and Q₁Q₂ (Δt = 1 s) give average velocities that approach the slope of the tangent T₁T₂ at P as Δt → 0.",
        "xt_tangent", {"k": 0.08, "n": 3, "t0": 4, "dts": [2, 1], "t_min": 2, "t_max": 6, "x_max": 20}),
    fig("Table 2.1", "2.2", "Limiting value of Δx/Δt at t = 4 s",
        "Average velocity Δx/Δt for x = 0.08 t³ over shrinking intervals centred at t = 4 s; it approaches 3.84 m s⁻¹.",
        "table", {"columns": ["Δt\n(s)", "t_1\n(s)", "t_2\n(s)", "x(t_1)\n(m)", "x(t_2)\n(m)", "Δx\n(m)", "Δx/Δt\n(m s⁻¹)"],
                  "rows": [["2.0", "3.0", "5.0", "2.16", "10.0", "7.84", "3.92"], ["1.0", "3.5", "4.5", "3.43", "7.29", "3.86", "3.86"],
                           ["0.5", "3.75", "4.25", "4.21875", "6.14125", "1.9225", "3.845"],
                           ["0.1", "3.95", "4.05", "4.93039", "5.31441", "0.38402", "3.8402"],
                           ["0.01", "3.995", "4.005", "5.100824", "5.139224", "0.0384", "3.8400"]]}),
    fig("2.2", "2.3", "Position-time graphs for positive, negative and zero acceleration",
        "Position-time graph for motion with (a) positive acceleration; (b) negative acceleration, and (c) zero acceleration. The car above each graph is the motion it shows; faint copies every 0.5 s are closer together where it is slower. Press Play.",
        "panels", {"columns": 3, "panels": [
            panel(mp(("t →", 0, 4), ("x", 0, 4), curves=[{"id": "curve", "fn": "1.1+0.45*(t-2)^2", "from": 0.8, "to": 3.3}], origin="0", title="Positive a", scene={"objects": [{"kind": "car", "x": "1.1+0.45*(t-2)^2"}], "min": 1.0, "max": 1.9, "from": 0.8, "to": 3.3, "step": 0.5}, play_to=3.3)),
            panel(mp(("t →", 0, 4), ("x", 0, 4), curves=[{"id": "curve", "fn": "2.6-0.45*(t-2)^2", "from": 0.8, "to": 3.3}], origin="0", title="Negative a", scene={"objects": [{"kind": "car", "x": "2.6-0.45*(t-2)^2"}], "min": 1.8, "max": 2.7, "from": 0.8, "to": 3.3, "step": 0.5}, play_to=3.3)),
            panel(mp(("t →", 0, 4), ("x", 0, 4), curves=[{"id": "curve", "fn": "0.5+0.9*t", "from": 0.6, "to": 3.5}], origin="0", title="a = 0", scene={"objects": [{"kind": "car", "x": "0.5+0.9*t"}], "min": 1.0, "max": 3.7, "from": 0.6, "to": 3.5, "step": 0.5}, play_to=3.5))]}),
    fig("2.3", "2.3", "Velocity-time graphs for motion with constant acceleration",
        "(a) Motion in positive direction with positive acceleration, (b) motion in positive direction with negative acceleration, "
        "(c) motion in negative direction with negative acceleration, (d) motion of an object with negative acceleration that changes "
        "direction at time t₁. Between 0 and t₁ it moves in the positive x-direction; between t₁ and t₂ it moves in the opposite direction. The car above each graph drives that journey.",
        "panels", {"columns": 2, "panels": [
            panel(mp((" ", 0, 4.8, [tk(4, "t")]), (" ", 0, 4.6, [tk(1.2, "v_0"), tk(3.9, "v")]),
                     curves=[line("line", [0, 1.2], [4, 3.9])], guides=guides(([0, 3.9], [4, 3.9]), ([4, 3.9], [4, 0])), origin="0", scene={"objects": [{"kind": "car", "x": "1.2*t+0.3375*t^2"}], "min": 0, "max": 10.6, "from": 0, "to": 4, "step": 0.5}, play_to=4)),
            panel(mp((" ", 0, 4.8, [tk(4, "t")]), (" ", 0, 4.6, [tk(3.9, "v_0"), tk(1.3, "v")]),
                     curves=[line("line", [0, 3.9], [4, 1.3])], guides=guides(([0, 1.3], [4, 1.3]), ([4, 1.3], [4, 0])), origin="0", scene={"objects": [{"kind": "car", "x": "3.9*t-0.325*t^2"}], "min": 0, "max": 10.8, "from": 0, "to": 4, "step": 0.5}, play_to=4)),
            panel(mp((" ", 0, 4.8, [tk(4, "t", True)]), (" ", -4.6, 0.6, [tk(-1.2, "−v_0"), tk(-3.9, "−v")]),
                     curves=[line("line", [0, -1.2], [4, -3.9])], guides=guides(([0, -3.9], [4, -3.9]), ([4, -3.9], [4, 0])), origin="0", scene={"objects": [{"kind": "car", "x": "-1.2*t-0.3375*t^2"}], "min": -10.6, "max": 0, "from": 0, "to": 4, "step": 0.5}, play_to=4)),
            panel(mp((" ", 0, 4.8, [tk(2.766, "t_1"), tk(4.2, "t_2", True)]), (" ", -2.4, 3.2, [tk(2.7, "v_0"), tk(-1.4, "−v")]),
                     curves=[line("line", [0, 2.7], [4.2, -1.4])], guides=guides(([0, -1.4], [4.2, -1.4]), ([4.2, -1.4], [4.2, 0])), origin="0", scene={"objects": [{"kind": "car", "x": "2.7*t-0.488*t^2"}], "min": 0, "max": 4, "from": 0, "to": 4.2, "step": 0.5}, play_to=4.2))]}),
    fig("2.4", "2.3", "Area under the v-t curve equals displacement",
        "Area under v–t curve equals displacement of the object over a given time interval. For constant velocity u it is the rectangle uT. Play drives the car while the area fills in.",
        "vt_area", {"v0": 3, "a": 0, "t": 4, "v_label": "u", "t_label": "T", "letters": False, "road": True}),
    fig("2.5", "2.4", "Area under the v-t curve for uniform acceleration",
        "Area under v–t curve for an object with uniform acceleration: triangle ABC + rectangle OACD = ½(v − v₀)t + v₀t. Play drives the car: the distance it covers is the area filled in.",
        "vt_area", {"v0": 3, "a": 0.5, "t": 4, "road": True}),
    fig("2.6", "2.4", "Ball thrown vertically upwards from the top of a building (Example 2.3)",
        "A ball is thrown up at 20 m s⁻¹ from A, the top of a 25 m high building. It rises to B, where it stops for an instant, "
        "and falls to C on the ground. y is measured upward from the ground (origin 0), so a = −g = −10 m s⁻².",
        "vertical_throw", {"h0": 25, "v0": 20, "g": 10}),
    fig("2.7", "2.4", "Motion of an object under free fall (Example 2.4)",
        "(a) Variation of acceleration with time. (b) Variation of velocity with time. (c) Variation of distance with time. "
        "Upward is positive, so a = −9.8 m s⁻², v = −9.8t and y = −4.9t². The ball beside (c) falls on the same scale.",
        "panels", {"columns": 3, "panels": [
            panel(mp(("t (s)", 0, 3.1, [1, 2]), ("$a\\ (\\mathrm{m/s^2})$", -12, 0.3, [-5, -10]),
                     curves=[{"id": "a", "fn": "-9.8", "from": 0, "to": 2.7, "label": "$-9.8\\ \\mathrm{m/s^2}$", "label_at": [1.0, -11.3]}], origin="0", play_to=5), "acceleration"),
            panel(mp(("t (s)", 0, 6.2, [1, 2, 3, 4, 5]), ("v (m/s)", -52, 1, [-10, -20, -30, -40, -50]),
                     curves=[{"id": "v", "fn": "-9.8*t", "from": 0, "to": 5}], origin="0", play_to=5), "velocity"),
            panel(mp(("t (s)", 0, 5.0, [1, 2, 3, 4]), ("y (m)", -92, 2, [-20, -40, -60, -80]),
                     curves=[{"id": "y", "fn": "-4.9*t^2", "from": 0, "to": 4.2}], origin="0", play_to=5, scene={"vertical": True, "objects": [{"kind": "ball", "x": "-4.9*t^2"}], "to": 4.2, "step": 0.5}), "distance")]}),
    fig("Table 2.2", "2.4", "Galileo's law of odd numbers (Example 2.5)",
        "Positions of a body falling from rest after equal intervals τ, in units of y₀ = −½gτ²: the distances in successive intervals "
        "are in the ratio 1 : 3 : 5 : 7 : 9 : 11.",
        "table", {"columns": ["t", "y", "y in terms of $y_0$\n$[= -(1/2) g\\tau^2]$", "Distance traversed in\nsuccessive intervals", "Ratio of\ndistances traversed"],
                  "rows": GALILEO}),
    fig("2.8", "2.4", "Measuring the reaction time (Example 2.7)",
        "A friend drops a ruler through the gap between your thumb and forefinger; it falls a distance d before you catch it. "
        "(The book shows a photograph; this is the same set-up as a diagram.)",
        "ruler_drop", {"d": 21}),
    fig("2.9", "Exercises", "Position-time graphs of two children A and B (Exercise 2.2)",
        "x–t graphs of two children A and B returning from their school O to their homes P and Q.",
        "motion_plot", mp(("t", 0, 10, []), ("x", 0, 8.2, [tk(5.5, "P"), tk(7, "Q")]),
                          curves=[line("child-a", [0, 0], [8.65, 5.5], label="A", label_at=[2.9, 2.5]),
                                  line("child-b", [3.65, 0], [6.35, 7], color="ink", label="B", label_at=[5.0, 1.9])], origin="0")),
    fig("2.10", "Exercises", "Which of these graphs cannot represent one-dimensional motion? (Exercise 2.12)",
        "Four graphs (a) to (d): position, velocity, speed and total path length against time.",
        "panels", {"columns": 2, "panels": [
            panel(mp(("t", -1.5, 1.5), ("x", -1.5, 1.5), curves=[{"id": "x", "xy": [
                "1.35*(0.5736*cos(t)-0.8192*sin(t)*cos(t))/(1+sin(t)^2)", "1.35*(0.8192*cos(t)+0.5736*sin(t)*cos(t))/(1+sin(t)^2)"], "arrows": [0.1, 0.6]}])),
            panel(mp(("t", -1.5, 1.5), ("v", -1.5, 1.5), curves=[{"id": "v", "xy": ["0.9*sin(t)", "0.9*cos(t)"], "arrows": [0.1]}])),
            panel(mp(("t", -1.8, 2.0), ("Speed", -1.2, 1.3), curves=[{"id": "speed", "fn": "0.72*sin(2.856*(t-0.25))", "from": -1.55, "to": 1.62}])),
            panel(mp(("t", 0, 3.6), (" ", 0, 1.45), curves=[{"id": "path", "points": [[0, 0], [1, 1], [2, 0], [3.1, 1.05]], "smooth": False}],
                     texts=[{"at": [0.12, 1.33], "text": "Total path length"}]))]}),
    fig("2.11", "Exercises", "x-t plot of a particle (Exercise 2.13)",
        "x–t plot of one-dimensional motion of a particle: x stays 0 for t < 0, then a curve rising like a parabola for t > 0.",
        "motion_plot", mp(("t", -2, 2.8), ("x", 0, 6.6), curves=[{"id": "rest", "fn": "0", "from": -2, "to": 0}, {"id": "moving", "fn": "t^2", "from": 0, "to": 2.55}], origin="0")),
    fig("2.12", "Exercises", "Suggest a physical situation for each graph (Exercise 2.15)",
        "(a) An x–t graph rising to A and falling back past B, (b) a v–t graph of parallel falling lines that get shorter, (c) an a–t graph with a short, sharp pulse.",
        "panels", {"columns": 3, "panels": [
            panel(mp(("t", -4.1, 4.7), ("x", -2.2, 2.6), curves=[{"id": "x", "points": [[-3.9, 0], [-1, 0], [0, 0.75], [1.85, -0.37], [4.2, -0.37]], "smooth": False}],
                     points=[{"id": "a", "at": [0, 0.75], "label": "A", "dot": False, "pos": "nw"}], texts=[{"at": [0.25, -0.8], "text": "B"}])),
            panel(mp(("t", -1.2, 4.4), ("v", -2.6, 2.3), curves=BOUNCE)),
            panel(mp(("t", -0.75, 3.1), ("a", -1.45, 1.75), curves=[{"id": "a", "fn": "1.6*exp(-((t-1.26)/0.12)^2)", "from": -0.75, "to": 2.8}]))]}),
    fig("2.13", "Exercises", "x-t plot of a particle in simple harmonic motion (Exercise 2.16)",
        "x–t plot of a particle executing one-dimensional simple harmonic motion.",
        "motion_plot", mp(("t", -2.5, 4.4, [-2, -1, 1, 2, 3]), ("x", -1.6, 1.6), curves=[{"id": "x", "fn": "-sin(pi*t)", "from": -2.25, "to": 4}], origin="0")),
    fig("2.14", "Exercises", "x-t plot with three equal intervals (Exercise 2.17)",
        "x–t plot of a particle in one-dimensional motion; three equal intervals of time, 1, 2 and 3, are shaded.",
        "motion_plot", mp(("t", 0, 4.4), ("x", -2.8, 2.7),
                          curves=[{"id": "x", "points": [[0, 0.88], [0.5, 1.15], [1, 1.5], [1.5, 1.85], [1.95, 2.22], [2.12, 1.95], [2.3, 1.0], [2.47, 0],
                                                         [2.7, -1.3], [2.95, -2.1], [3.15, -2.3], [3.4, -2.0], [3.9, -1.0]]}],
                          areas=[{"id": f"interval-{i + 1}", "curve": "x", "from": a, "to": a + 0.27, "edges": True} for i, a in enumerate([0.85, 1.88, 2.85])],
                          texts=[{"at": [0.98, -0.5], "text": "1", "anchor": "middle"}, {"at": [2.0, -0.5], "text": "2", "anchor": "middle"},
                                 {"at": [2.98, 0.22], "text": "3", "anchor": "middle"}])),
    fig("2.15", "Exercises", "Speed-time graph with three equal intervals (Exercise 2.18)",
        "Speed-time graph of a particle moving in a constant direction; three equal intervals of time are shaded and points A, B, C and D are marked.",
        "motion_plot", mp(("t", 0, 3.6, [1, 2, 3]), ("Speed", 0, 2.3),
                          curves=[{"id": "speed", "points": [[0, 0.5], [0.5, 0.53], [1, 0.68], [1.35, 0.95], [1.55, 1.45], [1.72, 1.65], [1.9, 1.45], [2.1, 0.95],
                                                             [2.35, 0.68], [2.55, 0.85], [2.8, 1.55], [3.0, 1.98], [3.15, 1.85], [3.25, 1.55]]}],
                          areas=[{"id": f"interval-{i + 1}", "curve": "speed", "from": a - 0.06, "to": a + 0.06, "edges": True} for i, a in enumerate([1, 2, 3])],
                          points=[{"id": "a", "at": [0, 0.5], "label": "A", "dot": False, "pos": "ne"}, {"id": "b", "at": [1.72, 1.65], "label": "B", "dot": False, "pos": "n"},
                                  {"id": "c", "at": [2.35, 0.68], "label": "C", "dot": False, "pos": "se"}, {"id": "d", "at": [3.0, 1.98], "label": "D", "dot": False, "pos": "n"}])),
]


# beyond the book: the walk behind Exercise 2.2 (kept apart from Fig 2.9, which questions use)
EXTRAS = [
    {"id": "phy11-02-extra-walk-home", "book_ref": None, "origin": "extra", "section": "Exercises", "topic_id": None, "subtopic_id": None,
     "title": "The walk behind Fig 2.9: children A and B going home",
     "caption": "The x–t graphs of Fig 2.9 as a walk: A leaves school O at once and walks slowly to P; B leaves later, walks faster, overtakes A once and reaches Q. "
                "Press Play (use it after trying Exercise 2.2).",
     "tool": "motion_plot",
     "params": mp(("t", 0, 10, []), ("x", 0, 8.2, [tk(5.5, "P"), tk(7, "Q")]),
                  curves=[line("child-a", [0, 0], [8.65, 5.5], label="A", label_at=[2.9, 2.5]), line("child-b", [3.65, 0], [6.35, 7], color="ink", label="B", label_at=[5.0, 1.9])],
                  origin="0", play_to=10,
                  scene={"objects": [{"kind": "person", "label": "A", "color": "v", "points": [[0, 0], [8.65, 5.5]]},
                                     {"kind": "person", "label": "B", "color": "ink", "points": [[0, 0], [3.65, 0], [6.35, 7]]}],
                         "min": 0, "max": 7.4, "to": 10, "step": 1, "marks": [{"at": 0, "label": "O"}, {"at": 5.5, "label": "P"}, {"at": 7, "label": "Q"}]})},
]

def main():
    bank = json.load(open(PATH, encoding="utf-8")) if os.path.exists(PATH) else {"schema": "qx-figure-bank/1", "chapter_id": CHAPTER, "figures": []}
    bank.setdefault("book", "NCERT Physics, Class 11 (Part I)")
    bank["figures"] = FIGURES + EXTRAS + [f for f in bank.get("figures") or [] if f.get("origin") not in ("textbook", "extra")]
    os.makedirs(os.path.dirname(PATH), exist_ok=True)
    json.dump(bank, open(PATH, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    print(f"{len(FIGURES)} textbook figures written to {os.path.relpath(PATH, ROOT)}")


if __name__ == "__main__":
    main()
