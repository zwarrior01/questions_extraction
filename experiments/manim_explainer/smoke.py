from manim import *


class Smoke(Scene):
    def construct(self):
        t = Text("Manim works")
        eq = MathTex(r"x = \frac{-b \pm \sqrt{b^2-4ac}}{2a}").next_to(t, DOWN)
        self.play(Write(t))
        self.play(Write(eq))
        self.wait(0.5)


class Bench(Scene):
    """5-second benchmark: shapes, text, one MathTex."""
    def construct(self):
        sq = Square(2, color=BLUE, fill_opacity=0.5).shift(LEFT * 3)
        ci = Circle(1, color=YELLOW, fill_opacity=0.5)
        tr = Triangle(color=GREEN, fill_opacity=0.5).shift(RIGHT * 3)
        title = Text("Benchmark", font_size=40).to_edge(UP)
        eq = MathTex(r"(a+b)^2 = a^2 + 2ab + b^2").to_edge(DOWN)
        self.play(FadeIn(title), Create(sq), Create(ci), Create(tr), run_time=1.5)
        self.play(Write(eq), Rotate(sq, PI / 2), ci.animate.scale(1.4), run_time=1.5)
        self.play(tr.animate.shift(UP), sq.animate.set_color(RED), run_time=1)
        self.wait(1)
