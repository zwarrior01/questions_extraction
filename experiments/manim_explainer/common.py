"""Shared look and helpers for the explainer videos.

Usage in a video file:
    import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
    from common import *
"""
from manim import *

# ---------- palette (one colour per *kind* of quantity, reuse across videos) ----------
BG = "#0f1117"          # near-black, slightly blue
INK = "#e8e8e8"         # main text
MUTED = "#8a8f98"       # captions, secondary text
C_X = "#58c4dd"         # the unknown / main variable          (3b1b blue)
C_P = "#f4a261"         # coefficient-driven quantities (b, strips)
C_CONST = "#83c167"     # constants / known area (c, RHS)
C_CORNER = "#e76f9a"    # the "missing piece" / completing term
C_RESULT = "#ffd166"    # final answers, boxes
C_BAD = "#ef476f"       # rejected values, warnings
C_NOTE = "#c9b6ff"      # "how we got this" arithmetic notes

config.background_color = BG
Tex.set_default(color=INK)
MathTex.set_default(color=INK)
Text.set_default(color=INK, font="DejaVu Sans")

# Frame is 14.22 x 8 units; keep a margin so nothing touches the edge.
SAFE_X = config.frame_width / 2 - 0.35
SAFE_Y = config.frame_height / 2 - 0.3


# ---------- text helpers ----------
def caption(text, size=30, color=INK):
    """Short on-screen caption (max 2 lines), pinned to bottom of frame."""
    t = Text(text, font_size=size, color=color, line_spacing=0.9)
    assert text.count("\n") <= 1, "captions must be at most 2 lines"
    if t.width > 2 * SAFE_X - 0.2:
        t.scale_to_fit_width(2 * SAFE_X - 0.2)
    return t.to_edge(DOWN, buff=0.45)


def title(text, size=40):
    return Text(text, font_size=size, weight=BOLD).to_edge(UP, buff=0.4)


def swap_caption(scene, old, new_text, **kw):
    """Fade an old caption out and a new one in; returns the new mobject."""
    new = caption(new_text, **kw)
    if old is None:
        scene.play(FadeIn(new, shift=UP * 0.2), run_time=0.6)
    else:
        scene.play(Succession(FadeOut(old, shift=UP * 0.2, run_time=0.3),
                              FadeIn(new, shift=UP * 0.2, run_time=0.4)))
    return new


# ---------- step box: formula -> substitution -> result ----------
def step_box(label, *tex_lines, width=None, color=C_X):
    """A rounded panel with a small label and stacked MathTex lines.

    Returns VGroup(panel, label, lines) where lines is a VGroup of MathTex,
    so callers can reveal lines one at a time with box[2][i].
    """
    lines = VGroup(*[MathTex(t, font_size=40) for t in tex_lines]).arrange(
        DOWN, buff=0.3, aligned_edge=LEFT)
    lab = Text(label, font_size=22, color=color)
    content = VGroup(lab, lines).arrange(DOWN, buff=0.25, aligned_edge=LEFT)
    w = max(content.width + 0.6, width or 0)
    panel = RoundedRectangle(corner_radius=0.15, width=w, height=content.height + 0.5,
                             stroke_color=color, stroke_width=2,
                             fill_color=BG, fill_opacity=0.85)
    content.move_to(panel)
    return VGroup(panel, lab, lines)


def answer_box(mob, color=C_RESULT, buff=0.2):
    return SurroundingRectangle(mob, color=color, buff=buff, corner_radius=0.1, stroke_width=4)


# ---------- equation chain: current line big, previous line dimmed above ----------
class EqChain:
    """Step through a derivation one equation at a time.

    The current equation sits at `pos`; on each step it slides to `prev_pos` and dims,
    the one before it leaves, and the next equation morphs in with TransformMatchingTex.
    """
    def __init__(self, scene, first, pos, prev_pos, cap=None):
        self.scene, self.cur, self.prev = scene, first, None
        self.pos, self.prev_pos, self.cap = pos, prev_pos, cap
        first.move_to(pos)

    def step(self, nxt, text=None, extra=(), run_time=1.4):
        s = self.scene
        nxt.move_to(self.pos)
        if text:
            self.cap = swap_caption(s, self.cap, text)
        anims = [self.cur.animate.move_to(self.prev_pos).set_opacity(0.45)]
        if self.prev is not None:
            anims.append(FadeOut(self.prev, shift=UP * 0.4))
        s.play(*anims, run_time=0.8)
        s.play(TransformMatchingTex(self.cur.copy().set_opacity(1), nxt), *extra, run_time=run_time)
        self.prev, self.cur = self.cur, nxt
        return nxt


# ---------- calculation panel: never jump like a calculator ----------
class CalcPanel:
    """A worked calculation, one small step at a time.

    * The current line is bright; up to `keep` previous lines stay visible (dimmed),
      so the student always sees where the new line came from.
    * Each step may carry a `note` (MathTex string) in the right-hand column that
      shows the actual arithmetic, e.g. r"2\\times 20 = 40", with an arrow to the
      part of the line it explains (`focus` = indices of parts in the new line).
    * `summary()` shows every line of the calculation at once ("full working").
    """
    def __init__(self, scene, top=2.4, x_left=-6.4, note_x=1.6, keep=2,
                 size=44, row_h=1.15, note_size=36):
        self.s, self.top, self.x_left, self.note_x = scene, top, x_left, note_x
        self.keep, self.size, self.row_h, self.note_size = keep, size, row_h, note_size
        self.rows = []      # on-screen rows: (line, note_group or None)
        self.history = []   # every line ever shown, for the summary
        self.extras = []    # answer boxes etc. that clear() must also remove

    def _slot(self, i):
        return self.top - i * self.row_h

    def _place(self, line, i):
        line.move_to([0, self._slot(i), 0]).align_to([self.x_left, 0, 0], LEFT)
        return line

    def _note(self, line, note, focus):
        if note is None:
            return None
        parts = [note] if isinstance(note, str) else list(note)
        txt = VGroup(*[MathTex(p, font_size=self.note_size, color=C_NOTE) for p in parts])
        txt.arrange(DOWN, buff=0.14, aligned_edge=LEFT)
        txt.move_to([0, line.get_y(), 0]).align_to([self.note_x, 0, 0], LEFT)
        room = SAFE_X - self.note_x
        if txt.width > room:
            txt.scale_to_fit_width(room).align_to([self.note_x, 0, 0], LEFT)
        target = VGroup(*[line[i] for i in focus]) if focus else line
        box = SurroundingRectangle(target, color=C_NOTE, buff=0.06, stroke_width=2)
        # the arrow stops at the right end of the line so it never crosses the maths
        end_x = max(box.get_right()[0], line.get_right()[0]) + 0.12
        arrow = Arrow(txt.get_left() + LEFT * 0.1, np.array([end_x, line.get_y(), 0]),
                      buff=0.05, color=C_NOTE, stroke_width=3,
                      max_tip_length_to_length_ratio=0.15)
        if arrow.get_length() < 0.4:      # box already touches the note column
            arrow = VMobject()
        return VGroup(box, arrow, txt)

    def first(self, line, note=None, focus=None, write_time=1.5):
        self._place(line, 0)
        self.s.play(Write(line), run_time=write_time)
        self._finish(line, note, focus)

    def _finish(self, line, note, focus):
        ng = self._note(line, note, focus)
        if ng is not None:
            self.s.play(Create(ng[0]), GrowArrow(ng[1]) if len(ng[1].points) else Wait(0),
                        FadeIn(ng[2], shift=LEFT * 0.2), run_time=0.9)
            self.s.wait(1.0)
        self.rows.append((line, ng))
        self.history.append(line)

    def _make_room(self):
        # one .animate per mobject: two in the same play() overwrite each other
        anims = []
        cur_line, cur_note = self.rows[-1]
        if cur_note is not None:
            anims.append(FadeOut(cur_note))
            self.rows[-1] = (cur_line, None)
        shift = ORIGIN
        if len(self.rows) > self.keep:
            old, _ = self.rows.pop(0)
            anims.append(FadeOut(old, shift=UP * 0.3))
            shift = UP * self.row_h
        for ln, _ in self.rows:
            if ln is cur_line:
                anims.append(ln.animate.shift(shift).set_opacity(0.45))
            elif shift is not ORIGIN:
                anims.append(ln.animate.shift(shift))
        self.s.play(*anims, run_time=0.7)

    def step(self, line, note=None, focus=None, how="match", sources=(), run_time=1.3):
        """Add the next line.

        how="match": morph matching pieces of the previous line into the new one.
        how="write": write it fresh.
        sources: [(mobject_on_screen, part_index_in_line), ...] -> those values
                 visibly fly from where they were into their slot (substitution).
        """
        prev = self.rows[-1][0]
        self._make_room()
        self._place(line, len(self.rows))
        fly = {i for _, i in sources}
        rest = VGroup(*[p for i, p in enumerate(line) if i not in fly])
        if how == "match" and not sources:
            self.s.play(TransformMatchingTex(prev.copy().set_opacity(1), line), run_time=run_time)
        else:
            self.s.play(Write(rest), run_time=run_time)
            if sources:
                self.s.play(LaggedStart(*[ReplacementTransform(src.copy(), line[i])
                                          for src, i in sources], lag_ratio=0.35),
                            run_time=0.9 + 0.35 * len(sources))
        self._finish(line, note, focus)

    def boxed(self, color=C_RESULT):
        """Box the current line as an answer (removed again by clear/summary)."""
        line, ng = self.rows[-1]
        if ng is not None:
            self.s.play(FadeOut(ng), run_time=0.4)
            self.rows[-1] = (line, None)
        box = answer_box(line, color=color)
        self.s.play(Create(box))
        self.extras.append(box)
        return box

    def clear(self):
        mobs = [m for ln, ng in self.rows for m in ([ln] + ([ng] if ng else []))] + self.extras
        self.s.play(*[FadeOut(m) for m in mobs], run_time=0.6)
        self.rows, self.extras = [], []

    def summary(self, title_text="Full working", center=UP * 0.1, max_h=4.8, max_w=12.6,
                color=C_RESULT, keep_on_screen=True):
        """Bring every line back at once, stacked, inside a titled panel."""
        lines = VGroup(*[ln.copy().set_opacity(1) for ln in self.history])
        if len(lines) > 4:      # two columns read top-to-bottom, left then right
            k = (len(lines) + 1) // 2
            c1 = VGroup(*lines[:k]).arrange(DOWN, buff=0.3, aligned_edge=LEFT)
            c2 = VGroup(*lines[k:]).arrange(DOWN, buff=0.3, aligned_edge=LEFT)
            body = VGroup(c1, c2).arrange(RIGHT, buff=1.0, aligned_edge=UP)
        else:
            body = lines.arrange(DOWN, buff=0.3, aligned_edge=LEFT)
        lab = Text(title_text, font_size=26, color=color)
        content = VGroup(lab, body).arrange(DOWN, buff=0.3, aligned_edge=LEFT)
        content.scale(min(1.0, max_h / content.height, max_w / content.width))
        panel = RoundedRectangle(corner_radius=0.15, width=content.width + 0.6,
                                 height=content.height + 0.5, stroke_color=color,
                                 stroke_width=2, fill_color=BG, fill_opacity=0.92)
        VGroup(panel, content).move_to(center)
        content.move_to(panel)
        self.clear()
        self.s.play(FadeIn(panel), FadeIn(lab))
        self.s.play(LaggedStart(*[FadeIn(ln, shift=DOWN * 0.15) for ln in lines], lag_ratio=0.25),
                    run_time=0.4 * len(lines) + 0.6)
        return VGroup(panel, lab, lines)


# ---------- emphasis ----------
def emphasize(mob, color=C_RESULT):
    """Indicate + brief flash outline: the standard 'look here' effect."""
    return Succession(
        Indicate(mob, color=color, scale_factor=1.12),
        Circumscribe(mob, color=color, fade_out=True, run_time=0.8),
    )


# ---------- safe-area check ----------
def check_safe(scene, tag=""):
    """Warn (in the render log) about any top-level mobject outside the safe area."""
    bad = []
    for m in scene.mobjects:
        if m.width == 0 and m.height == 0:
            continue
        l, r = m.get_left()[0], m.get_right()[0]
        b, t = m.get_bottom()[1], m.get_top()[1]
        if l < -SAFE_X or r > SAFE_X or b < -SAFE_Y or t > SAFE_Y:
            bad.append(f"{type(m).__name__}[x {l:.2f}..{r:.2f}, y {b:.2f}..{t:.2f}]")
    if bad:
        print(f"SAFE-AREA WARNING {tag}: " + "; ".join(bad))
    return not bad


class BeatScene(Scene):
    """Scene that runs a safe-area check after every play() call."""
    def play(self, *args, **kwargs):
        super().play(*args, **kwargs)
        check_safe(self, f"{type(self).__name__} t={self.renderer.time:.1f}s")
