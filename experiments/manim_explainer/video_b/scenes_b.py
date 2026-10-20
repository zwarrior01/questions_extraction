"""Video B: projectile motion up an inclined plane.

Render order: Hook, TiltSplit, DeriveT, DeriveR, Problem, SolveT, SolveR, Flight, Answer
"""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from common import *
from data_b import DATA as D

ORDER = ["Hook", "TiltSplit", "DeriveT", "DeriveR", "Problem", "SolveT", "SolveR", "Flight", "Answer"]

# colours for this video (one per quantity, used everywhere)
C_VEL = INK             # launch velocity u
C_GRAV = C_CONST        # gravity g
C_ALONG = C_X           # anything along the slope (x')
C_PERP = C_P            # anything perpendicular to the slope (y')
C_TH = C_CORNER         # angle theta (from the slope)
C_AL = "#e9c46a"        # angle alpha (slope angle)
WEDGE = "#232a36"

A = D["ALPHA"] * DEGREES
DIR = np.array([np.cos(A), np.sin(A), 0])      # along the slope (x')
NRM = np.array([-np.sin(A), np.cos(A), 0])     # perpendicular to the slope (y')


def slope(O, length):
    """Filled wedge with the slope surface drawn on top; O is the foot of the slope."""
    top = O + length * DIR
    wedge = Polygon(O, top, np.array([top[0], O[1], 0]), stroke_width=0,
                    fill_color=WEDGE, fill_opacity=1)
    ground = Line(O + LEFT * 0.8, np.array([top[0] + 0.4, O[1], 0]), color=MUTED, stroke_width=2)
    surface = Line(O, top, color=INK, stroke_width=4)
    return VGroup(wedge, ground, surface)


def flight_point(O, S, t):
    """Ball position at time t (ordinary x, y physics), drawn with scale S units per metre."""
    phi = D["PHI"] * DEGREES
    x = D["u"] * np.cos(phi) * t
    y = D["u"] * np.sin(phi) * t - 0.5 * D["g"] * t * t
    return O + S * np.array([x, y, 0])


def tex(s, color=INK, size=40):
    return MathTex(s, color=color, font_size=size)


# =====================================================================
class Hook(BeatScene):
    def construct(self):
        O, S = np.array([-5.6, -2.1, 0]), 0.26
        hill = slope(O, D["R_float"] * S + 0.9)
        land = flight_point(O, S, D["T_float"])
        cap = swap_caption(self, None, "Throw a ball up a slope.\nHow far up the slope does it land?")
        self.play(FadeIn(hill[0]), Create(hill[1]), Create(hill[2]))
        t = ValueTracker(0)
        ball = always_redraw(lambda: Dot(flight_point(O, S, t.get_value()), radius=0.09, color=C_RESULT))
        trail = TracedPath(ball.get_center, stroke_color=C_RESULT, stroke_width=3, stroke_opacity=0.7)
        self.add(trail, ball)
        self.play(t.animate.set_value(D["T_float"]), run_time=2.6, rate_func=linear)
        br = BraceBetweenPoints(O, land, direction=-NRM, color=C_ALONG)
        q = tex("R = ?", C_ALONG, 44).next_to(br.get_center(), -NRM, buff=0.35)
        self.play(GrowFromCenter(br), Write(q))
        self.wait(0.8)

        flat = MathTex(r"R=\frac{u^2\sin 2\theta}{g}", font_size=48).move_to(RIGHT * 4 + DOWN * 0.8)
        cap = swap_caption(self, cap, "The usual range formula assumes flat ground.")
        self.play(Write(flat))
        self.wait(0.6)
        cross = Cross(flat, stroke_color=C_BAD, stroke_width=6)
        cap = swap_caption(self, cap, "Here the ground is tilted, so it gives the wrong answer.")
        self.play(Create(cross))
        self.wait(1)
        cap = swap_caption(self, cap, "The trick: tilt your axes to match the slope.")
        self.wait(1.8)
        self.play(*[FadeOut(m) for m in self.mobjects])


# =====================================================================
class TiltSplit(BeatScene):
    def construct(self):
        O = np.array([-4.8, -2.4, 0])
        hill = slope(O, 9.0)
        self.add(hill)

        # --- ordinary axes, then rotate them onto the slope
        L = 3.4
        xa = Arrow(O, O + RIGHT * L, buff=0, color=MUTED, stroke_width=4)
        ya = Arrow(O, O + UP * L, buff=0, color=MUTED, stroke_width=4)
        xl = tex("x", MUTED).next_to(xa.get_end(), DOWN, buff=0.15)
        yl = tex("y", MUTED).next_to(ya.get_end(), LEFT, buff=0.15)
        cap = swap_caption(self, None, "Usual axes: x along flat ground, y straight up.")
        self.play(GrowArrow(xa), GrowArrow(ya), FadeIn(xl), FadeIn(yl))
        self.wait(0.6)

        a_arc = Arc(radius=1.1, start_angle=0, angle=A, arc_center=O, color=C_AL, stroke_width=4)
        a_lab = tex(r"\alpha", C_AL, 40).move_to(O + 1.45 * np.array([np.cos(A / 2), np.sin(A / 2), 0]))
        cap = swap_caption(self, cap, "The slope rises at angle α.")
        self.play(Create(a_arc), Write(a_lab))
        self.wait(0.5)

        cap = swap_caption(self, cap, "Rotate the axes by α: now x′ runs along the slope.")
        xl2 = tex("x'", C_ALONG).move_to(O + DIR * (L + 0.35) + NRM * 0.3)
        yl2 = tex("y'", C_PERP).move_to(O + NRM * (L + 0.35) + DIR * 0.3)
        self.play(Rotate(VGroup(xa, ya), angle=A, about_point=O), FadeOut(xl), FadeOut(yl), run_time=1.6)
        self.play(xa.animate.set_color(C_ALONG), ya.animate.set_color(C_PERP), FadeIn(xl2), FadeIn(yl2))
        cap = swap_caption(self, cap, "Landing on the slope now just means y′ = 0 again.")
        self.play(Indicate(hill[2], color=C_ALONG))
        self.wait(1)

        # --- split the launch velocity
        th = D["THETA"] * DEGREES
        UL = 3.0
        uvec = Arrow(O, O + UL * np.array([np.cos(A + th), np.sin(A + th), 0]), buff=0,
                     color=C_VEL, stroke_width=6)
        ulab = tex("u", C_VEL, 44).next_to(uvec.get_end(), UP, buff=0.12)
        th_arc = Arc(radius=1.6, start_angle=A, angle=th, arc_center=O, color=C_TH, stroke_width=4)
        th_lab = tex(r"\theta", C_TH).move_to(O + 1.95 * np.array([np.cos(A + th / 2), np.sin(A + th / 2), 0]))
        cap = swap_caption(self, cap, "Launch speed u, at angle θ measured from the slope.")
        self.play(GrowArrow(uvec), Write(ulab))
        self.play(Create(th_arc), Write(th_lab))
        self.wait(0.6)

        tip = uvec.get_end()
        along_end = O + UL * np.cos(th) * DIR
        perp_end = O + UL * np.sin(th) * NRM
        d1 = DashedLine(tip, along_end, color=MUTED, stroke_width=2)
        d2 = DashedLine(tip, perp_end, color=MUTED, stroke_width=2)
        ua = Arrow(O, along_end, buff=0, color=C_ALONG, stroke_width=7)
        up = Arrow(O, perp_end, buff=0, color=C_PERP, stroke_width=7)
        ua_lab = tex(r"u\cos\theta", C_ALONG, 36).move_to(O + DIR * 2.7 - NRM * 0.5)
        up_lab = tex(r"u\sin\theta", C_PERP, 36).next_to(perp_end, LEFT, buff=0.15)
        cap = swap_caption(self, cap, "Split u along the new axes:\nu cos θ along the slope, u sin θ away from it.")
        self.play(Create(d1), Create(d2))
        self.play(GrowArrow(ua), Write(ua_lab))
        self.play(GrowArrow(up), Write(up_lab))
        self.wait(1.2)

        # --- split gravity (in an inset with its own piece of slope)
        P = np.array([4.5, 1.7, 0])
        GL = 2.2
        g_along_end = P - DIR * GL * np.sin(A)
        g_perp_end = P - NRM * GL * np.cos(A)          # lands exactly on the inset slope
        inset_slope = Line(g_perp_end - DIR * 2.0, g_perp_end + DIR * 1.15, color=INK, stroke_width=4)
        ball = Dot(P, radius=0.11, color=C_RESULT)
        gvec = Arrow(P, P + DOWN * GL, buff=0, color=C_GRAV, stroke_width=6)
        glab = tex("g", C_GRAV, 44).next_to(gvec.get_end(), DOWN + RIGHT * 0.2, buff=0.08)
        cap = swap_caption(self, cap, "Gravity still points straight down,\nso it is tilted compared with the new axes.")
        self.play(Create(inset_slope), FadeIn(ball))
        self.play(GrowArrow(gvec), Write(glab))
        self.wait(0.6)

        al_arc = Arc(radius=0.8, start_angle=-PI / 2, angle=A, arc_center=P, color=C_AL, stroke_width=4)
        al_lab = tex(r"\alpha", C_AL, 36).move_to(P + 1.1 * np.array([np.cos(-PI / 2 + A / 2),
                                                                      np.sin(-PI / 2 + A / 2), 0]))
        cap = swap_caption(self, cap, "The angle between g and the y′ direction is α,\nthe same angle as the slope.")
        dg = DashedLine(P - NRM * GL * np.cos(A), P + DOWN * GL, color=MUTED, stroke_width=2)
        gp = Arrow(P, g_perp_end, buff=0, color=C_PERP, stroke_width=7)
        self.play(Create(dg), GrowArrow(gp))
        self.play(Create(al_arc), Write(al_lab))
        self.wait(1)
        ga = Arrow(P, g_along_end, buff=0, color=C_ALONG, stroke_width=7)
        dg2 = DashedLine(g_along_end, P + DOWN * GL, color=MUTED, stroke_width=2)
        ga_lab = tex(r"g\sin\alpha", C_ALONG, 36).next_to(g_along_end, LEFT, buff=0.12)
        gp_lab = tex(r"g\cos\alpha", C_PERP, 36).next_to(g_perp_end, UP + RIGHT * 0.6, buff=0.12)
        cap = swap_caption(self, cap, "So gravity pulls g sin α back down the slope\nand g cos α into the slope.")
        self.play(GrowArrow(ga), Create(dg2), Write(ga_lab), Write(gp_lab))
        self.wait(1.2)

        # --- two independent motions
        rows = VGroup(
            MathTex(r"x':", r"\ \text{start }u\cos\theta,", r"\ \text{slows by }g\sin\alpha", font_size=34),
            MathTex(r"y':", r"\ \text{start }u\sin\theta,", r"\ \text{pulled by }g\cos\alpha", font_size=34),
        ).arrange(DOWN, buff=0.3, aligned_edge=LEFT)
        rows[0].set_color(C_ALONG); rows[1].set_color(C_PERP)
        box = SurroundingRectangle(rows, color=MUTED, buff=0.25, corner_radius=0.1,
                                   fill_color=BG, fill_opacity=0.92)
        VGroup(box, rows).to_corner(DR, buff=0.4).shift(UP * 0.75)
        cap = swap_caption(self, cap, "Two separate straight-line motions. Solve each one.")
        self.play(Create(box), FadeIn(rows[0], shift=LEFT * 0.2))
        self.play(FadeIn(rows[1], shift=LEFT * 0.2))
        self.wait(2.5)
        self.play(*[FadeOut(m) for m in self.mobjects])

# =====================================================================
def header(text, color):
    return Text(text, font_size=30, color=color).to_edge(UP, buff=0.35)


class DeriveT(BeatScene):
    """Across the slope: when does y' come back to 0?"""
    def construct(self):
        head = header("Across the slope (y′): when does the ball land?", C_PERP)
        self.play(FadeIn(head))
        cap = swap_caption(self, None, "Across the slope it is just an up-and-down throw.")
        cp = CalcPanel(self, top=1.9, x_left=-6.4, note_x=1.3, size=42, row_h=1.25, note_size=32)

        l1 = MathTex("y'", "=", r"(u\sin\theta)", "t", "-", r"\tfrac12", r"(g\cos\alpha)", "t^2", font_size=42)
        l1[2].set_color(C_PERP); l1[6].set_color(C_PERP)
        cp.first(l1, note=(r"\text{like } y=ut-\tfrac12 gt^2,", r"\text{with } u\to u\sin\theta,\ g\to g\cos\alpha"),
                 focus=[2, 6])

        cap = swap_caption(self, cap, "It lands when y′ is 0 again. Call that time T.")
        l2 = MathTex("0", "=", r"(u\sin\theta)", "T", "-", r"\tfrac12", r"(g\cos\alpha)", "T^2", font_size=42)
        l2[2].set_color(C_PERP); l2[6].set_color(C_PERP)
        cp.step(l2, note=(r"y'=0", r"\text{at } t=T"), focus=[0, 3, 7])

        cap = swap_caption(self, cap, "Both terms contain T, so take T out.")
        l3 = MathTex("0", "=", "T", r"\left(", r"u\sin\theta", "-", r"\tfrac12", r"g\cos\alpha", r"\,T", r"\right)",
                     font_size=42)
        l3[4].set_color(C_PERP); l3[7].set_color(C_PERP)
        cp.step(l3, note=(r"T\cdot T = T^2,", r"\text{so one } T \text{ comes outside}"), focus=[2])

        cap = swap_caption(self, cap, "T = 0 is the launch. So the bracket must be 0.")
        l4 = MathTex(r"u\sin\theta", "=", r"\tfrac12", r"g\cos\alpha", r"\,T", font_size=42)
        l4[0].set_color(C_PERP); l4[3].set_color(C_PERP)
        cp.step(l4, note=(r"\text{bracket}=0", r"\text{move the } -\tfrac12 g\cos\alpha\,T \text{ across}"),
                focus=[2, 3, 4])

        cap = swap_caption(self, cap, "Multiply both sides by 2, divide by g cos α.")
        l5 = MathTex("T", "=", r"\frac{2u\sin\theta}{g\cos\alpha}", font_size=48)
        l5[0].set_color(C_RESULT)
        cp.step(l5, note=(r"\times 2:\ 2u\sin\theta = g\cos\alpha\,T", r"\div g\cos\alpha:\ T=\dots"), focus=[2])
        cp.boxed()
        self.wait(1.2)

        cap = swap_caption(self, cap, "Here is the whole working in one place.")
        cp.summary("Full working: time of flight")
        self.wait(3)
        self.play(*[FadeOut(m) for m in self.mobjects])


class DeriveR(BeatScene):
    """Along the slope: where is x' at time T?"""
    def construct(self):
        head = header("Along the slope (x′): how far does it get?", C_ALONG)
        self.play(FadeIn(head))
        cap = swap_caption(self, None, "Along the slope: start u cos θ, slowing by g sin α.")
        cp = CalcPanel(self, top=2.0, x_left=-6.45, note_x=2.4, size=38, row_h=1.3, note_size=30)

        l1 = MathTex("R", "=", r"(u\cos\theta)", "T", "-", r"\tfrac12", r"(g\sin\alpha)", "T^2", font_size=40)
        l1[2].set_color(C_ALONG); l1[6].set_color(C_ALONG)
        cp.first(l1, note=(r"x' = ut-\tfrac12 at^2", r"\text{at } t=T"), focus=[2, 6])

        cap = swap_caption(self, cap, "Put in the T we just found (and T² for the second term).")
        l2 = MathTex("R", "=", r"(u\cos\theta)", r"\cdot\frac{2u\sin\theta}{g\cos\alpha}", "-", r"\tfrac12",
                     r"(g\sin\alpha)", r"\cdot\frac{4u^2\sin^2\theta}{g^2\cos^2\alpha}", font_size=38)
        l2[2].set_color(C_ALONG); l2[6].set_color(C_ALONG)
        cp.step(l2, note=(r"T=\frac{2u\sin\theta}{g\cos\alpha}", r"T^2=\frac{4u^2\sin^2\theta}{g^2\cos^2\alpha}"),
                focus=[3, 7])

        cap = swap_caption(self, cap, "Multiply out each term.")
        l3 = MathTex("R", "=", r"\frac{2u^2\sin\theta\cos\theta}{g\cos\alpha}", "-",
                     r"\frac{2u^2\sin^2\theta\sin\alpha}{g\cos^2\alpha}", font_size=38)
        cp.step(l3, note=(r"\text{1st: } u\cdot 2u = 2u^2", r"\text{2nd: } \tfrac12\cdot 4 = 2,\ \ \tfrac{g}{g^2}=\tfrac1g"),
                focus=[2, 4])

        cap = swap_caption(self, cap, "Both terms share a common piece. Take it out.")
        l4 = MathTex("R", "=", r"\frac{2u^2\sin\theta}{g\cos^2\alpha}",
                     r"\big(\cos\theta\cos\alpha", "-", r"\sin\theta\sin\alpha\big)", font_size=38)
        cp.step(l4, note=(r"\text{1st term: top and bottom}", r"\text{multiplied by }\cos\alpha"), focus=[2])

        cap = swap_caption(self, cap, "The bracket is a standard identity: cos(θ + α).")
        l5 = MathTex("R", "=", r"\frac{2u^2\sin\theta\,\cos(\theta+\alpha)}{g\cos^2\alpha}", font_size=46)
        l5[0].set_color(C_RESULT)
        cp.step(l5, note=(r"\cos A\cos B-\sin A\sin B", r"=\cos(A+B)"), focus=[2])
        cp.boxed()
        self.wait(1.2)

        cap = swap_caption(self, cap, "The whole working in one place.")
        cp.summary("Full working: range up the slope")
        self.wait(3.5)
        self.play(*[FadeOut(m) for m in self.mobjects])

# =====================================================================
def givens_bar():
    """u=20  theta=30  alpha=30  g=10 ; numeric parts are at indices 1, 3, 5, 7."""
    th, al = D["THETA"], D["ALPHA"]
    m = MathTex("u=", f"{D['u']}", r"\qquad\theta=", rf"{th}^\circ", r"\qquad\alpha=", rf"{al}^\circ",
                r"\qquad g=", f"{D['g']}", font_size=38)
    m[0:2].set_color(C_VEL); m[2:4].set_color(C_TH); m[4:6].set_color(C_AL); m[6:8].set_color(C_GRAV)
    box = SurroundingRectangle(m, color=MUTED, buff=0.18, corner_radius=0.1, stroke_width=1.5)
    return VGroup(box, m).to_edge(UP, buff=0.4)


class Problem(BeatScene):
    def construct(self):
        u, PHI, AL = D["u"], D["PHI"], D["ALPHA"]
        l1 = Tex(rf"A ball is thrown at ${u}$ m/s, at ${PHI}^\circ$ above the horizontal,", font_size=38)
        l2 = Tex(rf"from the foot of a ${AL}^\circ$ slope. Find its time of flight and range up the slope.",
                 font_size=38)
        stmt = VGroup(l1, l2).arrange(DOWN, buff=0.2).to_edge(UP, buff=0.35)
        stmt.scale_to_fit_width(min(stmt.width, 13.0))
        cap = swap_caption(self, None, "Read it, then draw it.")
        self.play(Write(l1), run_time=2)
        self.play(Write(l2), run_time=2.4)

        O = np.array([-4.6, -2.3, 0])
        hill = slope(O, 7.2)
        phi = PHI * DEGREES
        uvec = Arrow(O, O + 3.0 * np.array([np.cos(phi), np.sin(phi), 0]), buff=0, color=C_VEL, stroke_width=6)
        ulab = tex(rf"{u}\text{{ m/s}}", C_VEL, 34).next_to(uvec.get_end(), UP, buff=0.1)
        phi_arc = Arc(radius=0.9, start_angle=0, angle=phi, arc_center=O, color=INK, stroke_width=3)
        phi_lab = tex(rf"{PHI}^\circ", INK, 32).move_to(O + 1.25 * np.array([np.cos(phi * 0.62), np.sin(phi * 0.62), 0]))
        self.play(FadeIn(hill))
        self.play(GrowArrow(uvec), Write(ulab), Create(phi_arc), Write(phi_lab))
        self.wait(0.8)

        al_arc = Arc(radius=2.0, start_angle=0, angle=A, arc_center=O, color=C_AL, stroke_width=4)
        al_lab = tex(rf"{AL}^\circ", C_AL, 32).move_to(O + 2.45 * np.array([np.cos(A / 2), np.sin(A / 2), 0]))
        cap = swap_caption(self, cap, "Trap! Our θ is measured from the SLOPE, not from the ground.")
        self.play(Create(al_arc), Write(al_lab))
        th_arc = Arc(radius=2.6, start_angle=A, angle=phi - A, arc_center=O, color=C_TH, stroke_width=5)
        th_lab = tex(r"\theta", C_TH, 40).move_to(O + 2.95 * np.array([np.cos((A + phi) / 2), np.sin((A + phi) / 2), 0]))
        self.play(Create(th_arc), Write(th_lab))
        self.wait(0.6)

        p, a, t = D["PHI_MINUS"]
        th_eq = MathTex(r"\theta", "=", rf"{p}^\circ", "-", rf"{a}^\circ", "=", rf"{t}^\circ", font_size=46)
        th_eq.move_to(RIGHT * 4.3 + DOWN * 0.4)
        th_eq[0].set_color(C_TH); th_eq[4].set_color(C_AL); th_eq[6].set_color(C_TH)
        cap = swap_caption(self, cap, "Angle from the slope = angle from the ground − slope angle.")
        self.play(Write(th_eq[0:2]))
        self.play(ReplacementTransform(phi_lab.copy(), th_eq[2]), FadeIn(th_eq[3]),
                  ReplacementTransform(al_lab.copy(), th_eq[4]), run_time=1.4)
        self.play(Write(th_eq[5:]))
        self.play(emphasize(th_eq[6]))
        self.wait(0.6)

        gb = givens_bar()
        cap = swap_caption(self, cap, "So the values for our formulas are:")
        self.play(FadeOut(stmt))
        self.play(FadeIn(gb[0]), Write(gb[1]), run_time=1.6)
        self.wait(2.2)
        self.play(*[FadeOut(m) for m in self.mobjects if m is not gb])
        self.wait(0.3)


def calc_panel(scene):
    return CalcPanel(scene, top=1.75, x_left=-6.45, note_x=1.1, size=44, row_h=1.4, note_size=34)


class SolveT(BeatScene):
    def construct(self):
        gb = givens_bar(); self.add(gb)
        G = gb[1]
        cap = swap_caption(self, None, "(a) Time of flight. Start from the formula.")
        cp = calc_panel(self)
        l1 = MathTex("T", "=", r"\frac{2u\sin\theta}{g\cos\alpha}", font_size=44)
        cp.first(l1, note=r"\text{from the derivation}")

        cap = swap_caption(self, cap, "Put each value in its place.")
        l2 = MathTex("T", "=", r"\frac{2\times", f"{D['u']}", r"\times\sin", rf"{D['THETA']}^\circ", "}{",
                     f"{D['g']}", r"\times\cos", rf"{D['ALPHA']}^\circ", "}", font_size=44)
        l2[3].set_color(C_VEL); l2[5].set_color(C_TH); l2[7].set_color(C_GRAV); l2[9].set_color(C_AL)
        cp.step(l2, sources=[(G[1], 3), (G[3], 5), (G[7], 7), (G[5], 9)],
                note=(r"u\to 20,\ \ \theta\to30^\circ", r"g\to10,\ \ \alpha\to30^\circ"), focus=[3, 5, 7, 9])

        cap = swap_caption(self, cap, "Replace sin 30° and cos 30° by their values.")
        l3 = MathTex("T", "=", rf"\frac{{2\times {D['u']}\times", r"\tfrac12", "}{", rf"{D['g']}\times", r"\tfrac{\sqrt3}{2}",
                     "}", font_size=44)
        cp.step(l3, note=(r"\sin30^\circ=\tfrac12", r"\cos30^\circ=\tfrac{\sqrt3}{2}"), focus=[3, 6])

        cap = swap_caption(self, cap, "Multiply the top, then the bottom.")
        l4 = MathTex("T", "=", r"\frac{", f"{D['T_num']}", "}{", D["T_den_tex"], "}", font_size=44)
        cp.step(l4, note=(rf"\text{{top: }}2\times{D['u']}={D['T_num_1']}",
                          rf"{D['T_num_1']}\times\tfrac12={D['T_num']}",
                          rf"\text{{bottom: }}{D['g']}\times\tfrac{{\sqrt3}}{{2}}={D['T_den_tex']}"), focus=[3, 5])

        cap = swap_caption(self, cap, "Divide 20 by 5.")
        n, d = D["T_div"]
        l5 = MathTex("T", "=", D["T_exact_tex"], r"\text{ s}", font_size=44)
        cp.step(l5, note=rf"{n}\div{d}={D['T_div_num']}", focus=[2])

        cap = swap_caption(self, cap, "Use √3 ≈ 1.732 for a decimal answer.")
        l6 = MathTex("T", r"\approx", rf"\frac{{{D['T_div_num']}}}{{{D['SQRT3']}}}", r"\approx", D["T_approx"],
                     r"\text{ s}", font_size=44)
        l6[4].set_color(C_RESULT)
        cp.step(l6, note=(rf"\sqrt3\approx{D['SQRT3']}", rf"{D['T_div_num']}\div{D['SQRT3']}\approx{D['T_approx']}"),
                focus=[2, 4])
        cp.boxed()
        self.wait(1.2)

        cap = swap_caption(self, cap, "The full working for (a).")
        cp.summary("(a) Time of flight: full working", center=DOWN * 0.3, max_h=4.5)
        self.wait(3.5)
        self.play(*[FadeOut(m) for m in self.mobjects if m is not gb])


class SolveR(BeatScene):
    def construct(self):
        gb = givens_bar(); self.add(gb)
        G = gb[1]
        cap = swap_caption(self, None, "(b) Range up the slope. Start from the formula.")
        cp = calc_panel(self)
        l1 = MathTex("R", "=", r"\frac{2u^2\sin\theta\,\cos(\theta+\alpha)}{g\cos^2\alpha}", font_size=44)
        cp.first(l1, note=r"\text{from the derivation}")

        cap = swap_caption(self, cap, "Put each value in its place.")
        th, al = D["THETA"], D["ALPHA"]
        l2 = MathTex("R", "=", r"\frac{2\times", f"{D['u']}", r"^2\times\sin", rf"{th}^\circ", r"\times\cos(",
                     rf"{th}^\circ", "+", rf"{al}^\circ", ")}{", f"{D['g']}", r"\times\cos^2", rf"{al}^\circ", "}",
                     font_size=40)
        for i, c in [(3, C_VEL), (5, C_TH), (7, C_TH), (9, C_AL), (11, C_GRAV), (13, C_AL)]:
            l2[i].set_color(c)
        cp.step(l2, sources=[(G[1], 3), (G[3], 5), (G[3], 7), (G[5], 9), (G[7], 11), (G[5], 13)],
                note=(r"u\to 20,\ \ \theta\to30^\circ", r"g\to10,\ \ \alpha\to30^\circ"),
                focus=[3, 5, 7, 9, 11, 13])

        cap = swap_caption(self, cap, "Work out 20² and the angle θ + α.")
        l3 = MathTex("R", "=", r"\frac{2\times", f"{D['u2']}", rf"\times\sin{th}^\circ\times\cos", rf"{D['TH_PLUS_A']}^\circ",
                     "}{", rf"{D['g']}\times\cos^2 {al}^\circ", "}", font_size=40)
        cp.step(l3, note=(rf"20^2=20\times20={D['u2']}", rf"{th}^\circ+{al}^\circ={D['TH_PLUS_A']}^\circ"),
                focus=[3, 5])

        cap = swap_caption(self, cap, "Replace the sin and cos values.")
        l4 = MathTex("R", "=", rf"\frac{{2\times{D['u2']}\times", r"\tfrac12", r"\times", r"\tfrac12", "}{",
                     rf"{D['g']}\times", r"\tfrac34", "}", font_size=44)
        cp.step(l4, note=(r"\sin30^\circ=\tfrac12,\ \ \cos60^\circ=\tfrac12",
                          r"\cos^2 30^\circ=\left(\tfrac{\sqrt3}{2}\right)^2=\tfrac34"), focus=[3, 5, 8])

        cap = swap_caption(self, cap, "Multiply the top, then the bottom.")
        rd = f"{D['R_den']:g}"
        l5 = MathTex("R", "=", r"\frac{", f"{D['R_num']}", "}{", rd, "}", font_size=44)
        cp.step(l5, note=(rf"\text{{top: }}2\times{D['u2']}={D['R_n1']}",
                          rf"{D['R_n1']}\times\tfrac12={D['R_n2']},\ \ {D['R_n2']}\times\tfrac12={D['R_num']}",
                          rf"\text{{bottom: }}{D['g']}\times\tfrac34={rd}"), focus=[3, 5])

        cap = swap_caption(self, cap, "Remove the decimal: multiply top and bottom by 10.")
        n10, d10 = D["R_x10"]
        l6 = MathTex("R", "=", r"\frac{", f"{n10}", "}{", f"{d10}", "}", font_size=44)
        cp.step(l6, note=(rf"{D['R_num']}\times10={n10}", rf"{rd}\times10={d10}"), focus=[3, 5])

        cap = swap_caption(self, cap, "Simplify (both divide by 25), then divide.")
        k = D["R_gcd"]
        l7 = MathTex("R", "=", D["R_exact_tex"], r"\approx", D["R_approx"], r"\text{ m}", font_size=44)
        l7[4].set_color(C_RESULT)
        cp.step(l7, note=(rf"{n10}\div{k}={n10 // k},\ \ {d10}\div{k}={d10 // k}",
                          rf"{n10 // k}\div{d10 // k}\approx{D['R_approx']}"), focus=[2, 4])
        cp.boxed()
        self.wait(1.2)

        cap = swap_caption(self, cap, "The full working for (b).")
        cp.summary("(b) Range up the slope: full working", center=DOWN * 0.3, max_h=4.5)
        self.wait(4)
        self.play(*[FadeOut(m) for m in self.mobjects])


# =====================================================================
class Flight(BeatScene):
    def construct(self):
        O, S = np.array([-4.6, -2.3, 0]), 0.27
        hill = slope(O, D["R_float"] * S + 0.9)
        xa = Arrow(O, O + DIR * 8.2, buff=0, color=C_ALONG, stroke_width=3, stroke_opacity=0.6)
        ya = Arrow(O, O + NRM * 3.0, buff=0, color=C_PERP, stroke_width=3, stroke_opacity=0.6)
        xl = tex("x'", C_ALONG, 36).next_to(xa.get_end(), DOWN, buff=0.1)
        yl = tex("y'", C_PERP, 36).next_to(ya.get_end(), LEFT, buff=0.1)
        self.play(FadeIn(hill), GrowArrow(xa), GrowArrow(ya), FadeIn(xl), FadeIn(yl))
        cap = swap_caption(self, None, "Now watch the real flight, with its two shadows.")

        ux, uy, gx, gy = D["ux"], D["uy"], D["gx"], D["gy"]
        t = ValueTracker(0)

        def xp(): return ux * t.get_value() - 0.5 * gx * t.get_value() ** 2
        def yp(): return uy * t.get_value() - 0.5 * gy * t.get_value() ** 2
        ball = always_redraw(lambda: Dot(flight_point(O, S, t.get_value()), radius=0.1, color=C_RESULT))
        sx = always_redraw(lambda: Dot(O + S * xp() * DIR, radius=0.09, color=C_ALONG))
        sy = always_redraw(lambda: Dot(O + S * yp() * NRM, radius=0.09, color=C_PERP))
        lx = always_redraw(lambda: DashedLine(ball.get_center(), sx.get_center(), color=C_ALONG,
                                              stroke_width=2, dash_length=0.08))
        ly = always_redraw(lambda: DashedLine(ball.get_center(), sy.get_center(), color=C_PERP,
                                              stroke_width=2, dash_length=0.08))
        trail = TracedPath(ball.get_center, stroke_color=C_RESULT, stroke_width=3, stroke_opacity=0.6)
        clock = DecimalNumber(0, num_decimal_places=2, font_size=44)
        clock.add_updater(lambda m: m.set_value(t.get_value()))
        clock_grp = VGroup(tex("t=", INK, 44), clock, tex(r"\text{ s}", INK, 44)).arrange(RIGHT, buff=0.1)
        clock_grp.to_corner(UR, buff=0.6)
        clock_grp[2].add_updater(lambda m: m.next_to(clock, RIGHT, buff=0.1))
        self.add(trail, lx, ly, sx, sy, ball, clock_grp)
        cap = swap_caption(self, cap, "x′ keeps going but slows down.  y′ rises, then comes back to 0.")
        self.play(t.animate.set_value(D["T_float"]), run_time=6, rate_func=linear)
        clock.clear_updaters()
        self.wait(0.5)

        cap = swap_caption(self, cap, f"y′ is back to 0 at T ≈ {D['T_approx']} s: it has landed.")
        self.play(Circumscribe(clock_grp, color=C_RESULT))
        land = flight_point(O, S, D["T_float"])
        br = BraceBetweenPoints(O, land, direction=-NRM, color=C_ALONG)
        rl = tex(rf"R\approx {D['R_approx']}\text{{ m}}", C_ALONG, 42).next_to(br.get_center(), -NRM, buff=0.4)
        cap = swap_caption(self, cap, f"And the x′ shadow stopped at R ≈ {D['R_approx']} m.")
        self.play(GrowFromCenter(br), Write(rl))
        self.play(emphasize(rl))
        self.wait(2)
        self.play(*[FadeOut(m) for m in self.mobjects])


class Answer(BeatScene):
    def construct(self):
        a1 = MathTex(r"\text{(a)}\ \ T", "=", D["T_exact_tex"], r"\approx", D["T_approx"], r"\text{ s}", font_size=50)
        a2 = MathTex(r"\text{(b)}\ \ R", "=", D["R_exact_tex"], r"\approx", D["R_approx"], r"\text{ m}", font_size=50)
        ans = VGroup(a1, a2).arrange(DOWN, buff=0.45, aligned_edge=LEFT).move_to(UP * 1.3)
        a1[4].set_color(C_RESULT); a2[4].set_color(C_RESULT)
        box = answer_box(ans, buff=0.35)
        cap = swap_caption(self, None, "The answers.")
        self.play(FadeIn(a1, shift=UP * 0.2))
        self.play(FadeIn(a2, shift=UP * 0.2))
        self.play(Create(box))
        self.wait(1.5)
        p, a, t = D["PHI_MINUS"]
        warn = Tex(rf"Remember: $\theta$ is measured from the slope (${p}^\circ-{a}^\circ={t}^\circ$).",
                   font_size=38, color=C_TH).next_to(box, DOWN, buff=0.6)
        self.play(FadeIn(warn))
        self.wait(2.5)

        self.play(FadeOut(VGroup(ans, box, warn, cap)))
        head = Text("Recap", font_size=44, weight=BOLD).to_edge(UP, buff=0.6)
        lines = VGroup(
            Text("1.  Tilt the axes: x′ along the slope, y′ across it.", font_size=30,
                 t2c={"x′": C_ALONG, "y′": C_PERP}),
            Text("2.  Split u and g:  g sin α pulls along,  g cos α pulls across.", font_size=30,
                 t2c={"g sin α": C_ALONG, "g cos α": C_PERP}),
            Text("3.  Lands when y′ = 0 gives T.  Then R = x′ at time T.", font_size=30,
                 t2c={"y′ = 0": C_PERP, "R = x′": C_ALONG}),
        ).arrange(DOWN, buff=0.55, aligned_edge=LEFT).move_to(DOWN * 0.2)
        self.play(FadeIn(head))
        for ln in lines:
            self.play(FadeIn(ln, shift=RIGHT * 0.3), run_time=0.8)
            self.wait(1.8)
        self.wait(2)
        self.play(FadeOut(VGroup(head, lines)))
