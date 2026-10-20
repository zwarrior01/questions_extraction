"""Video A: the quadratic formula from areas, then the two-taps problem.

One Scene class per beat; render in this order:
Hook, ConceptSquare, ConceptGeneral, Problem, Setup, Solve, Answer
"""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from common import *
from data_a import DATA as D

ORDER = ["Hook", "ConceptSquare", "ConceptGeneral", "Problem", "Setup", "Solve", "Answer"]

# Geometry for the area picture (x drawn as an unknown length, numbers in units of U)
XL = 3.0
U = 0.5


def minus(n):
    """Signed number with a real minus sign for Text captions."""
    return f"−{-n}" if n < 0 else str(n)


def labelled_rect(w, h, fill, tex, font_size=40):
    r = Rectangle(width=w, height=h, stroke_color=INK, stroke_width=2,
                  fill_color=fill, fill_opacity=0.55)
    lab = MathTex(tex, font_size=font_size).move_to(r)
    return r, lab


# =====================================================================
class Hook(BeatScene):
    def construct(self):
        eq = MathTex(f"{D['a']}x^2", "-", f"{-D['b']}x", "+", f"{D['c']}", "=", "0",
                     font_size=60).shift(UP * 1.2)
        eq[0].set_color(C_X)
        cap = swap_caption(self, None, "Real problems turn into quadratics like this.")
        self.play(Write(eq), run_time=1.5)
        self.wait(1)

        formula = MathTex(r"x", "=", r"{-b \pm \sqrt{b^2-4ac}", r"\over", r"2a}",
                          font_size=60).next_to(eq, DOWN, buff=0.9)
        cap = swap_caption(self, cap, "Everyone memorises this formula...")
        self.play(FadeIn(formula, shift=UP * 0.3))
        self.wait(1.2)
        cap = swap_caption(self, cap, "...but where does it come from?")
        self.play(emphasize(formula))
        self.wait(0.6)

        # The formula collapses into a square: the idea of the video
        sq = Square(2.6, stroke_color=INK, fill_color=C_X, fill_opacity=0.5).move_to(formula)
        cap = swap_caption(self, cap, "It comes from a square.\nLet's build it out of areas.")
        self.play(FadeOut(eq, shift=UP * 0.3), FadeTransform(formula, sq), run_time=1.5)
        self.play(sq.animate.move_to(ORIGIN + UP * 0.3))
        self.wait(1.5)
        self.play(FadeOut(sq), FadeOut(cap))


# =====================================================================
class ConceptSquare(BeatScene):
    def construct(self):
        P, H = D["P"], D["half"]
        # --- equation on the right
        eq1 = MathTex("x^2", "+", f"{P}x", "=", f"{D['RHS']}", font_size=52)
        eq1.move_to(RIGHT * 3.6 + UP * 2.6)
        eq1[0].set_color(C_X); eq1[2].set_color(C_P); eq1[4].set_color(C_CONST)
        cap = swap_caption(self, None, "Solve this by treating every term as an area.")
        self.play(Write(eq1))
        self.wait(0.5)

        # --- x^2 square
        TL = np.array([-6.2, 2.2, 0])
        sq, sq_lab = labelled_rect(XL, XL, C_X, "x^2")
        sq.move_to(TL + np.array([XL / 2, -XL / 2, 0]))
        sq_lab.move_to(sq)
        top_x = MathTex("x", color=C_X, font_size=36).next_to(sq, UP, buff=0.12)
        left_x = MathTex("x", color=C_X, font_size=36).next_to(sq, LEFT, buff=0.12)
        cap = swap_caption(self, cap, "x² is a square with side x.")
        self.play(DrawBorderThenFill(sq), ReplacementTransform(eq1[0].copy(), sq_lab))
        self.play(FadeIn(top_x), FadeIn(left_x))

        # --- 6x rectangle
        rect, rect_lab = labelled_rect(P * U, XL, C_P, f"{P}x")
        rect.next_to(sq, RIGHT, buff=0)
        rect_lab.move_to(rect)
        top_p = MathTex(f"{P}", color=C_P, font_size=36).next_to(rect, UP, buff=0.12)
        cap = swap_caption(self, cap, f"{P}x is a rectangle: x tall, {P} wide.")
        self.play(DrawBorderThenFill(rect), ReplacementTransform(eq1[2].copy(), rect_lab))
        self.play(FadeIn(top_p))
        self.wait(0.8)

        # --- split into two strips of width P/2
        sa, sa_lab = labelled_rect(H * U, XL, C_P, f"{H}x", font_size=34)
        sb, sb_lab = labelled_rect(H * U, XL, C_P, f"{H}x", font_size=34)
        sa.align_to(rect, LEFT).align_to(rect, UP)
        sb.next_to(sa, RIGHT, buff=0)
        sa_lab.move_to(sa); sb_lab.move_to(sb)
        top_a = MathTex(f"{H}", color=C_P, font_size=36).next_to(sa, UP, buff=0.12)
        cap = swap_caption(self, cap, f"Cut it into two equal strips, {H} wide each.")
        self.play(ReplacementTransform(rect, VGroup(sa, sb)),
                  ReplacementTransform(rect_lab, VGroup(sa_lab, sb_lab)),
                  ReplacementTransform(top_p, top_a))
        self.wait(0.5)

        # --- move strip B under the square
        target = Rectangle(width=XL, height=H * U).next_to(sq, DOWN, buff=0)
        left_h = MathTex(f"{H}", color=C_P, font_size=36).next_to(target, LEFT, buff=0.12)
        cap = swap_caption(self, cap, "Swing one strip underneath the square.")
        self.play(sb.animate.rotate(-PI / 2).move_to(target),
                  sb_lab.animate.move_to(target), run_time=1.6)
        self.play(FadeIn(left_h))
        self.wait(0.6)

        # --- missing corner
        corner = Square(H * U, stroke_color=C_CORNER, stroke_width=3)
        corner.next_to(sa, DOWN, buff=0)
        corner_dash = DashedVMobject(corner, num_dashes=16)
        cap = swap_caption(self, cap, "Almost a square. One corner is missing.")
        self.play(Create(corner_dash))
        self.wait(0.8)
        corner_fill = corner.copy().set_fill(C_CORNER, 0.6).set_stroke(INK, 2)
        corner_lab = MathTex(f"{D['corner']}", font_size=36).move_to(corner)
        cap = swap_caption(self, cap, f"Its area is {H} × {H} = {D['corner']}. Add it to both sides.")
        self.play(FadeOut(corner_dash), FadeIn(corner_fill), Write(corner_lab))

        eq2 = MathTex("x^2", "+", f"{P}x", "+", f"{D['corner']}", "=",
                      f"{D['RHS']}", "+", f"{D['corner']}", font_size=48)
        eq2.next_to(eq1, DOWN, buff=0.55)
        eq2[0].set_color(C_X); eq2[2].set_color(C_P)
        eq2[4].set_color(C_CORNER); eq2[6].set_color(C_CONST); eq2[8].set_color(C_CORNER)
        self.play(TransformMatchingTex(eq1.copy(), eq2), run_time=1.4)
        self.wait(0.8)

        # --- the completed square
        whole = VGroup(sq, sa, sb, corner_fill)
        brace = Brace(whole, UP, buff=0.5, color=INK)
        brace_lab = MathTex("x", "+", f"{H}", font_size=40).next_to(brace, UP, buff=0.1)
        brace_lab[0].set_color(C_X); brace_lab[2].set_color(C_P)
        eq3 = MathTex("(x+", f"{H}", ")^2", "=", f"{D['total']}", font_size=52)
        eq3.next_to(eq2, DOWN, buff=0.55)
        eq3[1].set_color(C_P); eq3[4].set_color(C_RESULT)
        cap = swap_caption(self, cap, f"Now it IS a square, with side x + {H}.")
        self.play(FadeOut(top_x), FadeOut(top_a), GrowFromCenter(brace), Write(brace_lab))
        self.play(TransformMatchingTex(eq2.copy(), eq3), run_time=1.4)
        self.play(emphasize(whole))
        self.wait(0.6)

        # --- read off the side
        eq4 = MathTex("x+", f"{H}", "=", f"{D['side']}", font_size=52).next_to(eq3, DOWN, buff=0.55)
        eq4[1].set_color(C_P); eq4[3].set_color(C_RESULT)
        eq5 = MathTex("x", "=", f"{D['ex_root']}", font_size=52).next_to(eq4, DOWN, buff=0.55)
        eq5[0].set_color(C_X); eq5[2].set_color(C_RESULT)
        cap = swap_caption(self, cap, f"Area {D['total']} means the side is {D['side']}.")
        self.play(TransformMatchingTex(eq3.copy(), eq4))
        self.play(TransformMatchingTex(eq4.copy(), eq5))
        box = answer_box(eq5)
        self.play(Create(box))
        cap = swap_caption(self, cap, f"(Algebra also allows x + {H} = −{D['side']}, so x = {minus(D['ex_other'])}.)",
                           color=MUTED, size=26)
        self.wait(2.5)
        self.play(*[FadeOut(m) for m in self.mobjects])


# =====================================================================
def eq_step(*parts, size=44):
    """MathTex from parts, with a standard colour map for the general derivation."""
    m = MathTex(*parts, font_size=size)
    for i, p in enumerate(parts):
        if p.startswith("x^2") or p == "x" or p.startswith("\\left(x"):
            m[i].set_color(C_X)
        elif "b}{a}" in p or "b}{2a}" in p:
            m[i].set_color(C_CORNER if "^2" in p else C_P)
        elif "c}{a}" in p or p == "c":
            m[i].set_color(C_CONST)
    return m


class ConceptGeneral(BeatScene):
    """Same picture with letters: the strips are b/2a wide -> quadratic formula."""
    def construct(self):
        XG, SG = 2.6, 1.3           # drawn side of x and of the strip b/2a
        TL = np.array([-6.0, 2.0, 0])
        sq, sq_lab = labelled_rect(XG, XG, C_X, "x^2")
        sq.move_to(TL + np.array([XG / 2, -XG / 2, 0])); sq_lab.move_to(sq)
        sa = Rectangle(width=SG, height=XG, stroke_color=INK, stroke_width=2,
                       fill_color=C_P, fill_opacity=0.55).next_to(sq, RIGHT, buff=0)
        sb = Rectangle(width=XG, height=SG, stroke_color=INK, stroke_width=2,
                       fill_color=C_P, fill_opacity=0.55).next_to(sq, DOWN, buff=0)
        corner = Square(SG, stroke_color=INK, stroke_width=2, fill_color=C_CORNER,
                        fill_opacity=0.6).next_to(sa, DOWN, buff=0)
        corner_lab = MathTex(r"\left(\tfrac{b}{2a}\right)^2", font_size=34).move_to(corner)
        top_x = MathTex("x", color=C_X, font_size=40).next_to(sq, UP, buff=0.12)
        top_s = MathTex(r"\tfrac{b}{2a}", color=C_P, font_size=44).next_to(sa, UP, buff=0.12)
        left_x = MathTex("x", color=C_X, font_size=40).next_to(sq, LEFT, buff=0.12)
        left_s = MathTex(r"\tfrac{b}{2a}", color=C_P, font_size=44).next_to(sb, LEFT, buff=0.12)
        pic = VGroup(sq, sq_lab, sa, sb, top_x, top_s, left_x, left_s)

        EQ_POS = RIGHT * 2.6 + UP * 0.4     # where the current equation sits
        PREV_POS = RIGHT * 2.6 + UP * 2.2   # previous equation, dimmed

        cap = swap_caption(self, None, "Same trick, any quadratic.")
        e0 = eq_step("a", "x^2", "+", "b", "x", "+", "c", "=", "0").move_to(EQ_POS)
        e0[1].set_color(C_X); e0[3].set_color(C_P); e0[6].set_color(C_CONST)
        self.play(Write(e0))
        self.wait(0.8)

        chain = EqChain(self, e0, EQ_POS, PREV_POS, cap)
        chain.step(eq_step("x^2", "+", r"\frac{b}{a}", "x", "=", "-", r"\frac{c}{a}"),
                   "Divide by a, and move the constant across.")
        self.wait(0.4)

        chain.cap = swap_caption(self, chain.cap, "Split the (b/a)x strip in half: two strips b/2a wide.")
        self.play(DrawBorderThenFill(sq), Write(sq_lab), FadeIn(top_x), FadeIn(left_x))
        self.play(FadeIn(sa, shift=LEFT * 0.3), FadeIn(sb, shift=UP * 0.3),
                  FadeIn(top_s), FadeIn(left_s))
        self.wait(1)

        e2 = eq_step("x^2", "+", r"\frac{b}{a}", "x", "+", r"\left(\frac{b}{2a}\right)^2", "=",
                     r"\left(\frac{b}{2a}\right)^2", "-", r"\frac{c}{a}", size=40)
        chain.step(e2, "Fill the missing corner, (b/2a)², on both sides.",
                   extra=[DrawBorderThenFill(corner), Write(corner_lab)])
        self.wait(1)

        whole = VGroup(sq, sa, sb, corner)
        brace = Brace(whole, DOWN, buff=0.15)
        brace_lab = MathTex(r"x+\tfrac{b}{2a}", font_size=40).next_to(brace, DOWN, buff=0.1)
        chain.step(eq_step(r"\left(x+\frac{b}{2a}\right)^2", "=", r"\frac{b^2-4ac}{4a^2}"),
                   "The left side is now one square, side x + b/2a.",
                   extra=[GrowFromCenter(brace), Write(brace_lab)])
        self.play(emphasize(whole))
        self.wait(0.6)

        chain.step(eq_step("x", "+", r"\frac{b}{2a}", "=", r"\pm", r"\frac{\sqrt{b^2-4ac}}{2a}"),
                   "Take the square root: the side, positive or negative.")
        self.wait(0.8)

        e5 = MathTex("x", "=", r"{-b \pm \sqrt{b^2-4ac}", r"\over", r"2a}", font_size=52)
        e5[0].set_color(C_X)
        chain.step(e5, "Move b/2a across. That's the quadratic formula.")
        box = answer_box(e5)
        self.play(Create(box))
        self.wait(0.6)
        swap_caption(self, chain.cap, "Every use of the formula is just\ncompleting this square.")
        self.play(emphasize(VGroup(whole, corner_lab)))
        self.wait(2)
        self.play(*[FadeOut(m) for m in self.mobjects])

# =====================================================================
C_WATER = "#3a7ca5"


def poly_parts(a, b, c, var="x"):
    """['4x^2', '-', '115x', '+', '375', '=', '0'] with real signs from the numbers."""
    return [f"{a}{var}^2", "-" if b < 0 else "+", f"{abs(b)}{var}",
            "-" if c < 0 else "+", f"{abs(c)}", "=", "0"]


def open_tank(w, h):
    """U-shaped open-top tank outline; bottom-left corner at ORIGIN."""
    return VMobject(stroke_color=INK, stroke_width=4).set_points_as_corners(
        [UP * h, ORIGIN, RIGHT * w, RIGHT * w + UP * h])


class Problem(BeatScene):
    def construct(self):
        T, DIFF = D["T_tog_float"], D["DIFF"]
        l1 = Tex(rf"Two taps together fill a tank in ${D['T_tog_tex']}$ hours.", font_size=40)
        l2 = Tex(rf"The larger tap alone needs ${DIFF}$ hours less than the smaller one.",
                 font_size=40)
        VGroup(l1, l2).arrange(DOWN, buff=0.22).to_edge(UP, buff=0.35)

        # tank and taps
        W, H = 3.4, 2.4
        tank = open_tank(W, H).shift(np.array([-W / 2, -2.4, 0]))
        bl = tank.get_corner(DL)
        level = ValueTracker(0.0)
        water = always_redraw(lambda: Rectangle(
            width=W - 0.1, height=max(level.get_value() * (H - 0.08), 0.001), stroke_width=0,
            fill_color=C_WATER, fill_opacity=0.7).move_to(bl + RIGHT * W / 2, aligned_edge=DOWN)
            .shift(UP * 0.04))

        def tap(side, thick):
            sgn = -1 if side == "L" else 1
            pipe = Rectangle(width=2.4, height=thick, stroke_width=0, fill_color=MUTED,
                             fill_opacity=1).move_to(np.array([sgn * 2.1, 0.9, 0]))
            noz = Rectangle(width=thick, height=0.45, stroke_width=0, fill_color=MUTED,
                            fill_opacity=1).next_to(pipe, DOWN, buff=0).align_to(
                pipe, LEFT if side == "R" else RIGHT)
            return VGroup(pipe, noz)
        small, large = tap("L", 0.14), tap("R", 0.34)
        flow = ValueTracker(0.0)

        def stream(t, wdt):
            return always_redraw(lambda: Line(
                t[1].get_bottom(), np.array([t[1].get_x(), bl[1] + 0.04 + level.get_value() * (H - 0.08), 0]),
                stroke_width=wdt, color=C_WATER, stroke_opacity=flow.get_value()))
        s1, s2 = stream(small, 4), stream(large, 11)

        clock = DecimalNumber(0, num_decimal_places=3, font_size=40, color=INK)
        clock.add_updater(lambda m: m.set_value(level.get_value() * T))
        clock_unit = Text("h", font_size=30)
        clock_grp = VGroup(clock, clock_unit)
        clock_unit.add_updater(lambda m: m.next_to(clock, RIGHT, buff=0.12).align_to(clock, DOWN))
        clock.move_to(np.array([3.5, -1.2, 0]))

        cap = swap_caption(self, None, "Read the problem with the picture.")
        self.play(Write(l1), run_time=1.8)
        self.play(Create(tank), FadeIn(small), FadeIn(large), FadeIn(clock_grp))
        self.add(water, s1, s2)
        self.play(flow.animate.set_value(1), run_time=0.4)
        self.play(level.animate.set_value(1), run_time=4, rate_func=linear)
        self.play(flow.animate.set_value(0), run_time=0.4)
        clock.clear_updaters(); clock_unit.clear_updaters()
        final_t = MathTex(D["T_tog_tex"], r"\text{ h}", font_size=44, color=C_CONST).move_to(clock_grp)
        self.play(ReplacementTransform(clock_grp, final_t))
        self.wait(0.6)

        self.play(Write(l2), run_time=2)
        self.play(Indicate(large, color=C_P, scale_factor=1.15))
        self.wait(0.6)
        cap = swap_caption(self, cap, "How long does each tap take on its own?")
        self.play(level.animate.set_value(0), run_time=1)
        self.wait(0.6)

        tag_s = VGroup(Text("smaller tap", font_size=24, color=MUTED),
                       MathTex(r"x", r"\text{ h}", font_size=40, color=C_X)).arrange(RIGHT, buff=0.2)
        tag_l = VGroup(Text("larger tap", font_size=24, color=MUTED),
                       MathTex(rf"x-{DIFF}", r"\text{ h}", font_size=40, color=C_P)).arrange(RIGHT, buff=0.2)
        tag_s.next_to(small[0], UP, buff=0.25)
        tag_l.next_to(large[0], UP, buff=0.25)
        cap = swap_caption(self, cap, "Let the smaller tap take x hours alone.")
        self.play(FadeIn(tag_s, shift=DOWN * 0.2))
        self.wait(0.8)
        cap = swap_caption(self, cap, f"Then the larger tap takes x − {DIFF} hours.")
        self.play(FadeIn(tag_l, shift=DOWN * 0.2))
        self.wait(2)
        self.play(*[FadeOut(m) for m in self.mobjects])


class Setup(BeatScene):
    def construct(self):
        p, q = D["rate_tog"]
        DIFF = D["DIFF"]
        TW, TH = 1.7, 2.1
        xs = [-4.6, -1.3, 3.0]
        names = ["smaller tap", "larger tap", "both together"]
        tanks = [open_tank(TW, TH).move_to(np.array([x0, 1.45, 0])) for x0 in xs]
        heads = [Text(n, font_size=24, color=MUTED).next_to(t, UP, buff=0.2) for n, t in zip(names, tanks)]
        hour = Text("in 1 hour", font_size=24, color=MUTED).next_to(VGroup(*heads), UP, buff=0.2)
        # schematic fill heights (picture only, not to scale)
        hs = [0.16 * TH, 0.26 * TH]

        def fill(t, h, col):
            return Rectangle(width=TW - 0.1, height=h, stroke_width=0, fill_color=col,
                             fill_opacity=0.75).move_to(t.get_bottom() + UP * 0.04, aligned_edge=DOWN)
        f1, f2 = fill(tanks[0], hs[0], C_X), fill(tanks[1], hs[1], C_P)
        lab1 = MathTex(r"\frac{1}{x}", color=C_X, font_size=48).next_to(tanks[0], DOWN, buff=0.3)
        lab2 = MathTex(rf"\frac{{1}}{{x-{DIFF}}}", color=C_P, font_size=48).next_to(tanks[1], DOWN, buff=0.3)
        lab3 = MathTex(rf"\frac{{{p}}}{{{q}}}", color=C_CONST, font_size=48).next_to(tanks[2], DOWN, buff=0.3)
        plus = MathTex("+", font_size=56).move_to((tanks[0].get_right() + tanks[1].get_left()) / 2)
        eqs = MathTex("=", font_size=56).move_to((tanks[1].get_right() + tanks[2].get_left()) / 2)

        cap = swap_caption(self, None, "Think about ONE hour of filling.")
        self.play(FadeIn(hour), *[Create(t) for t in tanks[:2]], *[FadeIn(h) for h in heads[:2]])
        cap = swap_caption(self, cap, "The whole tank takes x hours, so in 1 hour\nthe smaller tap fills 1/x of it.")
        self.play(GrowFromEdge(f1, DOWN), Write(lab1))
        self.wait(1.2)
        cap = swap_caption(self, cap, f"The larger tap fills 1/(x − {DIFF}) of it.")
        self.play(GrowFromEdge(f2, DOWN), Write(lab2))
        self.wait(1)

        cap = swap_caption(self, cap, "Working together, the fills add up.")
        self.play(Create(tanks[2]), FadeIn(heads[2]), Write(plus), Write(eqs))
        f1c = f1.copy(); f2c = f2.copy()
        self.play(f1c.animate.move_to(tanks[2].get_bottom() + UP * 0.04, aligned_edge=DOWN), run_time=1.2)
        self.play(f2c.animate.next_to(f1c, UP, buff=0), run_time=1.2)
        tp, tq = D["T_tog_frac"]
        cap = swap_caption(self, cap, f"Together they fill the tank in {tp}/{tq} h,\nso {p}/{q} of it per hour.")
        self.play(Write(lab3))
        self.wait(1.5)

        # labels become the equation
        e0 = MathTex(r"\frac{1}{x}", "+", rf"\frac{{1}}{{x-{DIFF}}}", "=", rf"\frac{{{p}}}{{{q}}}", font_size=52)
        e0[0].set_color(C_X); e0[2].set_color(C_P); e0[4].set_color(C_CONST)
        e0.move_to(DOWN * 1.75)
        cap = swap_caption(self, cap, "The picture becomes one equation.")
        self.play(ReplacementTransform(lab1.copy(), e0[0]), ReplacementTransform(plus.copy(), e0[1]),
                  ReplacementTransform(lab2.copy(), e0[2]), ReplacementTransform(eqs.copy(), e0[3]),
                  ReplacementTransform(lab3.copy(), e0[4]), run_time=1.6)
        self.play(emphasize(e0))
        self.wait(0.6)
        picture = VGroup(*tanks, *heads, hour, f1, f2, f1c, f2c, lab1, lab2, lab3, plus, eqs)
        self.play(FadeOut(picture), e0.animate.move_to(UP * 0.4), run_time=1)

        a, b, c = D["a"], D["b"], D["c"]
        r0, r1_, r2_ = D["raw"]
        chain = EqChain(self, e0, UP * 0.4, UP * 2.2, cap)
        chain.step(MathTex(f"{q}", rf"(2x-{DIFF})", "=", f"{p}x", rf"(x-{DIFF})", font_size=52),
                   f"Multiply both sides by {q} · x · (x − {DIFF}).")
        self.wait(1)
        chain.step(MathTex(f"{D['lhs_x']}x - {D['lhs_0']}", "=", f"{D['rhs_x2']}x^2 - {D['rhs_x']}x",
                           font_size=52), "Expand both sides.")
        self.wait(1)
        chain.step(MathTex(*poly_parts(r0, r1_, r2_), font_size=52), "Bring everything to one side.")
        self.wait(1)
        e4 = MathTex(*poly_parts(a, b, c), font_size=60)
        e4[0].set_color(C_X); e4[2].set_color(C_P); e4[4].set_color(C_CONST)
        chain.step(e4, f"Divide by {D['g']}. It's a quadratic!")
        self.play(Create(answer_box(e4, color=C_X)))
        self.wait(2)
        self.play(*[FadeOut(m) for m in self.mobjects])

# =====================================================================
class Solve(BeatScene):
    def construct(self):
        a, b, c = D["a"], D["b"], D["c"]
        eq = MathTex(*poly_parts(a, b, c), font_size=52).to_edge(UP, buff=0.5)
        eq[0].set_color(C_X); eq[2].set_color(C_P); eq[4].set_color(C_CONST)
        abc = MathTex(f"a={a}", r",\quad", f"b={b}", r",\quad", f"c={c}", font_size=44)
        abc.next_to(eq, DOWN, buff=0.35)
        abc[2].set_color(C_P); abc[4].set_color(C_CONST)
        self.add(eq)
        cap = swap_caption(self, None, "Read off a, b and c. Mind the sign of b.")
        self.play(TransformFromCopy(eq[0], abc[0]), TransformFromCopy(eq[1:3], abc[2]),
                  TransformFromCopy(eq[4], abc[4]), FadeIn(abc[1]), FadeIn(abc[3]), run_time=1.5)
        self.wait(0.8)

        # --- step 1: formula, step 2: discriminant
        b1 = step_box("1  FORMULA", r"x=\frac{-b\pm\sqrt{b^2-4ac}}{2a}")
        b2 = step_box("2  DISCRIMINANT", rf"b^2-4ac=({b})^2-4({a})({c})",
                      rf"={D['b2']}-{D['fourac']}", rf"={D['disc']}={D['sqrt_disc']}^2",
                      color=C_CORNER)
        VGroup(b1, b2).arrange(RIGHT, buff=0.5, aligned_edge=UP).next_to(abc, DOWN, buff=0.5)
        cap = swap_caption(self, cap, "Start from the formula we just built.")
        self.play(FadeIn(b1[0]), FadeIn(b1[1]), Write(b1[2]))
        self.wait(0.6)
        cap = swap_caption(self, cap, "First the part under the square root.")
        self.play(FadeIn(b2[0]), FadeIn(b2[1]))
        for line in b2[2]:
            self.play(Write(line), run_time=1.1)
            self.wait(0.4)
        self.play(emphasize(b2[2][-1]))
        self.wait(0.6)

        # --- link back to the picture: the completed square for THIS equation
        hp, hq = D["h"]; kp, kq = D["k"]; k2p, k2q = D["k2"]
        self.play(FadeOut(b1), FadeOut(b2), FadeOut(abc))
        side = 3.0
        big = Square(side, stroke_color=INK, stroke_width=2, fill_color=C_CORNER,
                     fill_opacity=0.35).move_to(LEFT * 3.6 + UP * 0.3)
        area = MathTex(rf"\text{{area}}=\tfrac{{{k2p}}}{{{k2q}}}", font_size=40).move_to(big)
        br = Brace(big, DOWN, buff=0.12)
        br_lab = MathTex(rf"x-\tfrac{{{hp}}}{{{hq}}}", font_size=40).next_to(br, DOWN, buff=0.1)
        br_lab[0][0].set_color(C_X)
        sq_eq = MathTex(rf"\left(x-\tfrac{{{hp}}}{{{hq}}}\right)^2", "=", rf"\tfrac{{{k2p}}}{{{k2q}}}",
                        "=", rf"\left(\tfrac{{{kp}}}{{{kq}}}\right)^2", font_size=48)
        sq_eq.move_to(RIGHT * 3.0 + UP * 1.2)
        br_lab.scale(1.15).next_to(br, DOWN, buff=0.1)
        cap = swap_caption(self, cap, "It's the same completed square as before:\n"
                                      f"area {k2p}/{k2q}, so its side is ±{kp}/{kq}.")
        self.play(DrawBorderThenFill(big), Write(area), GrowFromCenter(br), Write(br_lab))
        self.play(Write(sq_eq), run_time=1.5)
        self.wait(1.5)

        # --- step 3: result
        b3 = step_box("3  RESULT", rf"x=\frac{{{-b}\pm{D['sqrt_disc']}}}{{{D['two_a']}}}",
                      color=C_RESULT).move_to(RIGHT * 3.0 + DOWN * 0.5)
        cap = swap_caption(self, cap, f"x = {hp}/{hq} ± {kp}/{kq}: two possible values.")
        self.play(FadeIn(b3[0]), FadeIn(b3[1]), TransformFromCopy(sq_eq, b3[2]), run_time=1.4)
        self.wait(1)

        r_plus = MathTex(rf"x=\frac{{{D['num_plus']}}}{{{D['two_a']}}}={D['r1']}", font_size=48)
        r_minus = MathTex(rf"x=\frac{{{D['num_minus']}}}{{{D['two_a']}}}={D['r2']}", font_size=48)
        roots = VGroup(r_plus, r_minus).arrange(RIGHT, buff=1.4).move_to(DOWN * 0.3)
        self.play(FadeOut(VGroup(big, area, br, br_lab, sq_eq)), b3.animate.next_to(eq, DOWN, buff=0.4))
        cap = swap_caption(self, cap, "Take + and − separately.")
        self.play(TransformFromCopy(b3[2], r_plus), TransformFromCopy(b3[2], r_minus), run_time=1.4)
        self.wait(1)

        # --- check which root makes physical sense
        chk = MathTex(rf"x-{D['DIFF']}={D['r2']}-{D['DIFF']}={D['rej_minus_diff']}\text{{ h}}",
                      font_size=40, color=C_BAD).next_to(r_minus, DOWN, buff=0.5)
        cap = swap_caption(self, cap, f"With x = {D['r2']}, the larger tap would take a negative time.")
        self.play(Write(chk))
        cross = Cross(r_minus, stroke_color=C_BAD, stroke_width=6)
        self.play(Create(cross))
        cap = swap_caption(self, cap, f"Reject it. Only x = {D['r1']} works.")
        self.play(Create(answer_box(r_plus)), r_minus.animate.set_color(MUTED))
        self.wait(2)
        self.play(*[FadeOut(m) for m in self.mobjects])


class Answer(BeatScene):
    def construct(self):
        s, l = D["small"], D["large"]
        p, q = D["rate_tog"]
        ans = VGroup(
            Tex(rf"Smaller tap: \textbf{{{s} hours}}", font_size=52, color=C_X),
            Tex(rf"Larger tap: \textbf{{{l} hours}}", font_size=52, color=C_P),
        ).arrange(DOWN, buff=0.35).move_to(UP * 1.6)
        box = answer_box(ans, buff=0.35)
        cap = swap_caption(self, None, "The answer.")
        self.play(FadeIn(ans[0], shift=UP * 0.2))
        self.play(FadeIn(ans[1], shift=UP * 0.2))
        self.play(Create(box))
        self.wait(0.6)

        chk = MathTex(rf"\frac{{1}}{{{s}}}", "+", rf"\frac{{1}}{{{l}}}", "=",
                      rf"\frac{{{D['chk_l']}}}{{{q}}}", "+", rf"\frac{{{D['chk_r']}}}{{{q}}}", "=",
                      rf"\frac{{{p}}}{{{q}}}", font_size=48).next_to(box, DOWN, buff=0.7)
        chk[0].set_color(C_X); chk[2].set_color(C_P); chk[8].set_color(C_CONST)
        tick = Text("✓", font_size=48, color=C_CONST).next_to(chk, RIGHT, buff=0.3)
        cap = swap_caption(self, cap, f"Check: in one hour they fill {p}/{q} of the tank together.")
        self.play(Write(chk), run_time=2)
        self.play(FadeIn(tick, scale=1.5))
        self.wait(2)

        # --- recap
        self.play(FadeOut(VGroup(ans, box, chk, tick, cap)))
        head = Text("Recap", font_size=44, weight=BOLD).to_edge(UP, buff=0.6)
        lines = VGroup(
            Text("1.  x² + px is a square plus a strip. Cut the strip in half.", font_size=30,
                 t2c={"x²": C_X, "px": C_P}),
            Text("2.  Add the missing corner (p/2)² to complete the square.", font_size=30,
                 t2c={"(p/2)²": C_CORNER}),
            Text("3.  Rates add. Clear the fractions. Reject impossible roots.", font_size=30,
                 t2c={"Reject": C_BAD}),
        ).arrange(DOWN, buff=0.55, aligned_edge=LEFT).move_to(DOWN * 0.2)
        self.play(FadeIn(head))
        for ln in lines:
            self.play(FadeIn(ln, shift=RIGHT * 0.3), run_time=0.8)
            self.wait(1.6)
        self.wait(2)
        self.play(FadeOut(VGroup(head, lines)))
