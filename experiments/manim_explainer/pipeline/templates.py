"""Reusable, parameterised diagrams for spec-driven videos.

Each template is a class with:
  * __init__(params)          builds every part (nothing on screen yet)
  * ACTIONS                   {name: method}; a method returns a list of animations
  * parts                     {name: mobject} for highlights from calc steps
  * shown                     list of part names currently visible (for thumbnails)

Templates know nothing about specs; render_spec.py drives them.
"""
import re, sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from common import *

C_FILL_A = C_X          # first area / first object
C_FILL_B = C_P          # second area / second object
C_NEG = C_BAD


def mt(s, color=INK, size=34):
    return MathTex(s, color=color, font_size=size)


class Template:
    ACTIONS = {}

    def __init__(self, params):
        self.p = params
        self.parts = {}
        self.shown = []
        self.group = VGroup()

    def act(self, name, args):
        if name not in self.ACTIONS:
            raise KeyError(f"{type(self).__name__} has no action '{name}'. "
                           f"Available: {sorted(self.ACTIONS)}")
        anims = getattr(self, self.ACTIONS[name])(**(args or {}))
        return anims

    def show(self, *names):
        """Mark parts as visible and return them (for adding to the scene/thumbnail)."""
        out = []
        for n in names:
            if n not in self.shown:
                self.shown.append(n)
            out.append(self.parts[n])
        return out

    def thumbnail(self):
        """A static copy of everything shown so far."""
        return VGroup(*[self.parts[n].copy() for n in self.shown])


# =====================================================================
class VTGraph(Template):
    """Velocity-time graph for constant acceleration.

    params:
      v0, a, T        numbers used only for drawing (any units)
      labels          tex for {v0, v, t, rect, tri, slope_rise, slope_run, total}
    actions: axes, line, slope, rect, tri, total, area_split
    """
    ACTIONS = {"axes": "_axes", "line": "_line", "slope": "_slope", "rect": "_rect",
               "tri": "_tri", "total": "_total", "area_split": "_area_split"}

    def __init__(self, params):
        super().__init__(params)
        p = params
        v0, a, T = float(p["v0"]), float(p["a"]), float(p["T"])
        vT = v0 + a * T
        lab = {"v0": "v_0", "v": "v", "t": "t", "rect": "v_0 t",
               "tri": r"\tfrac12 (v-v_0)\,t", "slope_rise": "v-v_0", "slope_run": "t",
               "total": r"x=\text{area}"}
        lab.update(p.get("labels", {}))
        self.lab = lab
        vmax, vmin = max(v0, vT, 0), min(v0, vT, 0)
        span = (vmax - vmin) or 1.0
        ax = Axes(x_range=[0, T * 1.15, T], y_range=[vmin - 0.08 * span, vmax + 0.15 * span, span],
                  x_length=7.0, y_length=4.6, tips=True,
                  axis_config={"color": MUTED, "include_ticks": False, "stroke_width": 3})
        ax.move_to(LEFT * 1.4 + UP * 0.2)
        self.ax = ax
        xl = mt(p.get("x_axis", r"\text{time}"), MUTED, 30).next_to(ax.x_axis.get_end(), DOWN, buff=0.15)
        yl = mt(p.get("y_axis", r"\text{velocity}"), MUTED, 30).next_to(ax.y_axis.get_end(), RIGHT, buff=0.15)
        self.parts["axes"] = VGroup(ax, xl, yl)

        P0, PT = ax.c2p(0, v0), ax.c2p(T, vT)
        line = Line(P0, PT, color=C_RESULT, stroke_width=5)
        v0l = mt(lab["v0"], C_FILL_A).next_to(ax.c2p(0, v0), LEFT, buff=0.15)
        dash = DashedLine(ax.c2p(0, vT), PT, color=MUTED, stroke_width=2)
        vl = mt(lab["v"], C_RESULT).next_to(ax.c2p(0, vT), LEFT, buff=0.15)
        tick = Line(ax.c2p(T, 0) + DOWN * 0.08, ax.c2p(T, 0) + UP * 0.08, color=MUTED)
        tl = mt(lab["t"], INK).next_to(ax.c2p(T, 0), DOWN, buff=0.15)
        self.parts["line"] = VGroup(line, v0l, dash, vl, tick, tl)

        run = Line(P0, ax.c2p(T, v0), color=C_FILL_B, stroke_width=3)
        rise = Line(ax.c2p(T, v0), PT, color=C_FILL_B, stroke_width=3)
        # the run is already labelled t on the time axis; a second label would sit inside the rectangle
        rise_l = mt(lab["slope_rise"], C_FILL_B, 32).next_to(rise, RIGHT, buff=0.12)
        self.parts["slope"] = VGroup(run, rise, rise_l)

        rect = Polygon(ax.c2p(0, 0), ax.c2p(T, 0), ax.c2p(T, v0), ax.c2p(0, v0),
                       stroke_width=0, fill_color=C_FILL_A, fill_opacity=0.45)
        rect_l = mt(lab["rect"], INK, 34).move_to(rect)
        self.parts["rect"] = VGroup(rect, rect_l)
        tri = Polygon(ax.c2p(0, v0), ax.c2p(T, v0), PT, stroke_width=0,
                      fill_color=C_FILL_B, fill_opacity=0.5)
        tri_l = mt(lab["tri"], INK, 30).move_to(ax.c2p(T * 0.68, v0 + (vT - v0) * 0.35))
        self.parts["tri"] = VGroup(tri, tri_l)
        br = Brace(VGroup(rect, tri), RIGHT, buff=0.35, color=INK)
        br_l = mt(lab["total"], INK, 36).next_to(br, RIGHT, buff=0.12)
        self.parts["total"] = VGroup(br, br_l)

        # signed areas when the line crosses zero (e.g. thrown up, comes down)
        if a != 0 and 0 < -v0 / a < T:
            tz = -v0 / a
            pos = Polygon(ax.c2p(0, 0), ax.c2p(0, v0), ax.c2p(tz, 0), stroke_width=0,
                          fill_color=C_FILL_A, fill_opacity=0.45)
            neg = Polygon(ax.c2p(tz, 0), ax.c2p(T, vT), ax.c2p(T, 0), stroke_width=0,
                          fill_color=C_NEG, fill_opacity=0.45)
            pl = mt(lab.get("pos", r"+\text{up}"), INK, 30).move_to(pos).shift(LEFT * 0.25)
            nl = mt(lab.get("neg", r"-\text{down}"), INK, 30).move_to(neg).shift(RIGHT * 0.2)
            self.parts["area_split"] = VGroup(pos, neg, pl, nl)

    def _axes(self):
        return [Create(m) if i == 0 else FadeIn(m) for i, m in enumerate(self.show("axes")[0])]

    def _line(self):
        g = self.show("line")[0]
        return [Create(g[0]), FadeIn(g[1]), Create(g[2]), FadeIn(g[3]), FadeIn(g[4]), FadeIn(g[5])]

    def _slope(self):
        g = self.show("slope")[0]
        return [Create(g[0]), Create(g[1]), FadeIn(g[2])]

    def _rect(self):
        g = self.show("rect")[0]
        return [FadeIn(g[0]), Write(g[1])]

    def _tri(self):
        g = self.show("tri")[0]
        return [FadeIn(g[0]), Write(g[1])]

    def _total(self):
        g = self.show("total")[0]
        return [GrowFromCenter(g[0]), Write(g[1])]

    def _area_split(self):
        if "area_split" not in self.parts:
            raise ValueError("area_split needs a line that crosses v = 0 inside 0 < t < T")
        g = self.show("area_split")[0]
        return [FadeIn(g[0]), FadeIn(g[1]), Write(g[2]), Write(g[3])]


# =====================================================================
RUN_COLORS = [C_RESULT, C_FILL_A, C_FILL_B]


class Motion1D(Template):
    """Objects moving along one straight track with constant acceleration.

    Readable without audio: a live readout panel (t, position, velocity, acceleration
    for every run), a velocity arrow on each object that grows, shrinks and flips,
    and labelled marks for the given positions.

    params:
      axis            "vertical" | "horizontal"
      range           [min, max] in metres (what the track shows)
      platform        optional height of a building block (vertical only), metres
      marks           [{"value": 25, "label": "y_0=25\\,\\text{m}"}]
      runs            [{"x0", "v0", "a", "label"}]   one object per run (label: short plain text)
      pos_sym         symbol for position in the readout (default "y" vertical, "x" horizontal)
    actions: setup, play{run, t_from, t_to}, point{run, t, label}
    """
    ACTIONS = {"setup": "_setup", "play": "_play", "point": "_point"}

    def __init__(self, params):
        super().__init__(params)
        p = params
        lo, hi = map(float, p["range"])
        self.vertical = p.get("axis", "vertical") == "vertical"
        L = 5.0 if self.vertical else 10.0
        self.k = L / (hi - lo)
        self.lo = lo
        self.origin = np.array([-2.7, -2.15, 0]) if self.vertical else np.array([-5.5, -1.7, 0])
        self.dir = UP if self.vertical else RIGHT
        self.side = RIGHT if self.vertical else UP          # where velocity arrows sit
        track = Line(self.pos(lo), self.pos(hi), color=MUTED, stroke_width=3)
        # ground only on the side away from the mark labels, so it never strikes through them
        ground = Line(self.pos(0) + (LEFT * 0.15 if self.vertical else ORIGIN),
                      self.pos(0) + (RIGHT if self.vertical else UP) * 2.0, color=INK, stroke_width=3)
        items = [track, ground]
        if self.vertical and p.get("platform"):
            h = float(p["platform"]) * self.k
            self.building = Rectangle(width=1.2, height=h, stroke_color=INK, stroke_width=2,
                                      fill_color="#232a36", fill_opacity=1) \
                .next_to(self.pos(0), UP, buff=0).shift(RIGHT * 1.15)
            items.append(self.building)
        # marks: "given" (green), "info" (white), "answer" (yellow, hidden until the replay)
        answer_marks = []
        for m in p.get("marks", []):
            kind = m.get("kind", "info")
            col = {"given": C_CONST, "answer": C_RESULT}.get(kind, INK)
            pt = self.pos(float(m["value"]))
            tk = Line(pt - self.side * 0.12, pt + self.side * 0.12, color=col)
            lb = mt(m["label"], col, 30)
            lb.next_to(pt, LEFT if self.vertical else DOWN, buff=0.25)
            (answer_marks if kind == "answer" else items).extend([tk, lb])
        self.parts["setup"] = VGroup(*items)
        self.parts["answer_marks"] = VGroup(*answer_marks)

        self.runs = p.get("runs", [])
        n = len(self.runs)
        # extra objects sit beside the track, away from the mark labels
        self.lane = [RIGHT * 0.35 * i if self.vertical else UP * 1.25 * i for i in range(n)]
        self.rt = [ValueTracker(0) for _ in range(n)]     # each run's own clock
        self.clock_t = ValueTracker(0)
        # arrow length per m/s, from the fastest speed reached while on the track
        vmax = 1e-9
        for i, r in enumerate(self.runs):
            for k in range(2000):
                t = k * 0.05
                if not lo - 1e-6 <= self.x_at(i, t) <= hi + 1e-6:
                    break
                vmax = max(vmax, abs(self.v_at(i, t)))
        self.kv = 1.3 / vmax
        for i, r in enumerate(self.runs):
            col = RUN_COLORS[i % 3]
            dot = Dot(radius=0.13, color=col)
            dot.add_updater(lambda m, i=i: m.move_to(self.where(i)))
            dot.update()
            arrow = always_redraw(lambda i=i, col=col: self._v_arrow(i, col))
            self.parts[f"run{i}"] = VGroup(dot, arrow)

        # ---- readout panel: what a silent viewer needs to follow the motion
        sym = p.get("pos_sym", "y" if self.vertical else "x")
        self.hide_acc = set(p.get("_hide_acc", []))
        self.acc_q = []
        self.live = []          # (number, unit) pairs that tick during play
        rows = [self._live_row(mt("t=", INK, 34), self.clock_t, r"\,\text{s}", 2)]
        for i, r in enumerate(self.runs):
            col = RUN_COLORS[i % 3]
            name = Text(re.sub(r"[\\$^_{}]", "", r.get("label", f"object {i + 1}")),
                        font_size=22, color=col)
            pos_v = self._live_row(mt(f"{sym}=", col, 32), None, r"\,\text{m}", 1,
                                   lambda i=i: self.x_at(i, self.rt[i].get_value()))
            vel_v = self._live_row(mt("v=", col, 32), None, r"\,\text{m/s}", 1,
                                   lambda i=i: self.v_at(i, self.rt[i].get_value()))
            # an acceleration that is not given (worked out in the calc) shows "?" until the replay
            a_val = mt(rf"{float(r['a']):g}\,\text{{m/s}}^2", col, 32)
            acc = VGroup(mt("a=", col, 32), a_val).arrange(RIGHT, buff=0.08)
            if i in self.hide_acc:
                self.acc_q.append((acc, a_val))     # swapped for "?" once the panel is laid out
            rows.append(VGroup(name, VGroup(pos_v, vel_v, acc).arrange(DOWN, aligned_edge=LEFT, buff=0.12))
                        .arrange(DOWN, aligned_edge=LEFT, buff=0.1))
        if not self.vertical and n > 1:   # side by side so the track keeps the bottom half
            panel = VGroup(rows[0], VGroup(*rows[1:]).arrange(RIGHT, aligned_edge=UP, buff=0.6)) \
                .arrange(DOWN, aligned_edge=LEFT, buff=0.25)
        else:
            panel = VGroup(*rows).arrange(DOWN, aligned_edge=LEFT, buff=0.3)
        box = SurroundingRectangle(panel, color=MUTED, buff=0.2, corner_radius=0.1, stroke_width=1.5)
        self.parts["readout"] = VGroup(box, panel).to_corner(UR, buff=0.4)
        # the box is sized for the real values; a hidden acceleration shows "?" in its place
        for k, (acc, a_val) in enumerate(self.acc_q):
            q = mt("?", C_RESULT, 34).move_to(a_val, aligned_edge=LEFT)
            acc.remove(a_val).add(q)
            self.acc_q[k] = (q, a_val)

        # ---- "To find" box: unknowns as "H = ?" (yellow); they turn into answers in the replay
        self.unknowns = p.get("unknowns", [])
        self.revealed = set()
        if self.unknowns:
            title = Text("To find", font_size=24, color=C_RESULT)
            self.q_rows = [mt(f"{u.get('tex', u['sym'])}=\\,?", C_RESULT, 38) for u in self.unknowns]
            self.a_rows = [mt(f"{u.get('tex', u['sym'])}={u['answer']}", C_RESULT, 38) for u in self.unknowns]
            body = VGroup(*self.q_rows).arrange(DOWN, aligned_edge=LEFT, buff=0.18)
            legend = VGroup(
                VGroup(Dot(radius=0.07, color=C_CONST), Text("given", font_size=20, color=MUTED)).arrange(RIGHT, buff=0.1),
                VGroup(Dot(radius=0.07, color=C_RESULT), Text("to find", font_size=20, color=MUTED)).arrange(RIGHT, buff=0.1),
            ).arrange(RIGHT, buff=0.3)
            inner = VGroup(title, body, legend).arrange(DOWN, aligned_edge=LEFT, buff=0.2)
            fbox = SurroundingRectangle(inner, color=C_RESULT, buff=0.2, corner_radius=0.1, stroke_width=2)
            find = VGroup(fbox, inner)
            if self.vertical:
                find.next_to(self.parts["readout"], DOWN, buff=0.3).align_to(self.parts["readout"], RIGHT)
            else:
                find.to_corner(UL, buff=0.4)
            for qa, aa in zip(self.q_rows, self.a_rows):
                aa.move_to(qa, aligned_edge=LEFT)
            self.parts["find"] = find
            hints = []
            for u in self.unknowns:
                if u.get("run") is None:
                    continue
                i = int(u["run"])
                # on the free side of the object (mark labels are on the other side)
                start = self.pos(float(self.runs[i]["x0"])) + self.lane[i] + self.side * 0.75
                d = self.dir * (1 if float(self.runs[i]["v0"]) >= 0 else -1)
                arr = DashedLine(start, start + d * 1.4, color=C_RESULT, stroke_width=3).add_tip(tip_length=0.18)
                q = mt(f"{u.get('tex', u['sym'])}=\\,?", C_RESULT, 34)
                q.next_to(arr.get_end(), RIGHT if self.vertical else UP, buff=0.12)
                hints.append(VGroup(arr, q))
            self.parts["hints"] = VGroup(*hints)

    # ---- question view (start) and answer view (replay at the end)
    def question_view(self):
        """Everything known, nothing that gives the answer away."""
        return self._setup() + self.ask()

    def ask(self):
        """The 'To find' box and the dashed '?' arrows."""
        if not self.unknowns:
            return []
        return [FadeIn(self.show("find")[0], shift=DOWN * 0.2), Create(self.show("hints")[0])]

    def reveal(self):
        """Answer marks appear and every '? ' still left in the find box becomes its value."""
        anims = []
        if len(self.parts["answer_marks"]):
            anims.append(FadeIn(self.show("answer_marks")[0]))
        if self.unknowns:
            anims += [self.reveal_one(k) for k in range(len(self.unknowns)) if k not in self.revealed]
        return anims

    def reveal_one(self, k):
        self.revealed = getattr(self, "revealed", set()) | {k}
        return Transform(self.q_rows[k], self.a_rows[k])

    def reveal_for_label(self, label):
        """Replay: when a point label names an unknown ('H=20 m'), its '?' turns into the value then."""
        out = []
        for k, u in enumerate(self.unknowns):
            name = u.get("tex", u["sym"])
            if k not in getattr(self, "revealed", set()) and \
                    re.search(r"(^|[\s,])" + re.escape(name) + r"\s*=", label):
                out.append(self.reveal_one(k))
        return out

    def drop_hints(self):
        """The '?' arrows have done their job once the motion starts in the replay."""
        return [FadeOut(self.parts["hints"])] if self.unknowns and len(self.parts["hints"]) else []

    # ---- kinematics
    def pos(self, x):
        return self.origin + self.dir * (x - self.lo) * self.k

    def t_eff(self, i, t):
        """Braking objects (cars) stay at rest once v = 0; thrown objects keep going (gravity)."""
        r = self.runs[i]
        v0, a = float(r["v0"]), float(r["a"])
        if r.get("stops_at_rest", not self.vertical) and a != 0 and v0 * a < 0:
            return min(t, -v0 / a)
        return t

    def x_at(self, i, t):
        r = self.runs[i]
        t = self.t_eff(i, t)
        return float(r["x0"]) + float(r["v0"]) * t + 0.5 * float(r["a"]) * t * t

    def v_at(self, i, t):
        r = self.runs[i]
        return float(r["v0"]) + float(r["a"]) * self.t_eff(i, t)

    def where(self, i):
        return self.pos(self.x_at(i, self.rt[i].get_value())) + self.lane[i]

    def _v_arrow(self, i, col):
        v = self.v_at(i, self.rt[i].get_value())
        if abs(v) * self.kv < 0.12:
            return VMobject()
        x = self.x_at(i, self.rt[i].get_value())
        if self.vertical and x <= 1e-6 and v < 0:      # it has hit the ground: no arrow through it
            return VMobject()
        half = self.dir * v * self.kv / 2      # centred on the object, so it never runs far off
        mid = self.where(i) + self.side * 0.32
        return Arrow(mid - half, mid + half, buff=0, color=col, stroke_width=5,
                     max_tip_length_to_length_ratio=0.3, max_stroke_width_to_length_ratio=12)

    def _live_row(self, head, tracker, unit, places, fn=None):
        num = DecimalNumber(0, num_decimal_places=places, font_size=32)
        num.add_updater(lambda m: m.set_value(fn() if fn else tracker.get_value()))
        num.update()
        u = mt(unit, INK, 32)
        g = VGroup(head, num, u).arrange(RIGHT, buff=0.08)
        u.add_updater(lambda m: m.next_to(num, RIGHT, buff=0.08))
        self.live.append((num, u))
        return g

    def mask_live(self):
        """Question run: the readout numbers would give the answers away, so they become '?'
        while the objects still move (velocity arrows show speeding up / slowing / turning)."""
        anims = []
        for num, u in self.live:
            num.clear_updaters()
            u.clear_updaters()
            q = mt("?", C_RESULT, 34).move_to(num, aligned_edge=LEFT)
            self.parts["readout"].add(q)
            anims += [num.animate.set_opacity(0), u.animate.set_opacity(0), FadeIn(q)]
        return anims

    def unmask_acc(self):
        """Replay: the accelerations worked out in the calc replace their '?'."""
        return [Transform(q, v) for q, v in self.acc_q]

    # ---- actions
    def _setup(self):
        anims = [Create(self.show("setup")[0]), FadeIn(self.show("readout")[0])]
        for i, _ in enumerate(self.runs):
            anims.append(FadeIn(self.show(f"run{i}")[0], scale=1.5))
        return anims

    def _play(self, run=0, t_from=0.0, t_to=1.0, seconds=None):
        runs = run if isinstance(run, list) else [run]
        for i in runs:
            self.rt[i].set_value(float(t_from))
        self.clock_t.set_value(float(t_from))
        self._jump = (runs, float(t_to))
        secs = seconds or min(6.0, max(2.0, (float(t_to) - float(t_from)) * 1.5))
        self.last_secs = secs
        return [self.rt[i].animate(run_time=secs, rate_func=linear).set_value(float(t_to)) for i in runs] + \
               [self.clock_t.animate(run_time=secs, rate_func=linear).set_value(float(t_to))]

    def after_play(self):
        pass

    def jump(self):
        """Put everything where the last play() ended (used to rebuild without animating)."""
        runs, t = self._jump
        for i in runs:
            self.rt[i].set_value(t)
        self.clock_t.set_value(t)

    def _point(self, run=0, t=0.0, label=""):
        pt = self.pos(self.x_at(run, float(t))) + self.lane[run]
        ring = Circle(radius=0.22, color=C_RESULT, stroke_width=3).move_to(pt)
        lb = mt(label, C_RESULT, 34).next_to(ring, RIGHT if self.vertical else UP, buff=0.55)
        bld = getattr(self, "building", None)
        if self.vertical and bld is not None and pt[1] < bld.get_top()[1] + 0.2:
            lb.next_to(bld, RIGHT, buff=0.25).set_y(max(pt[1], self.pos(0)[1] + 0.3))      # clear of building and ground
        name = f"point{len([n for n in self.parts if n.startswith('point')])}"
        self.parts[name] = VGroup(ring, lb)
        self.show(name)
        return [Create(ring), Write(lb)]

    def thumbnail(self):
        # the readout and find box are unreadable at thumbnail size; the picture alone is the reminder
        self.shown = [n for n in self.shown if n not in ("readout", "find")]
        g = VGroup(*[self.parts[n].copy() for n in self.shown])
        for m in g.get_family():
            m.clear_updaters()
        return g


TEMPLATES = {"vt_graph": VTGraph, "motion_1d": Motion1D}
