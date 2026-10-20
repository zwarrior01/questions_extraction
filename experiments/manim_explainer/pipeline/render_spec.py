"""Generic renderer: one spec JSON -> one Manim Scene class per beat.

    SPEC=specs/foo.json manim render -ql render_spec.py B03_calc

Scene class names are B<index>_<type>, in beat order. `python render_spec.py specs/foo.json`
prints them.
"""
import json, os, re, sys, pathlib
HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
sys.path.insert(0, str(HERE))
from common import *
from templates import TEMPLATES
import sympy as sp

ROLE = {"var": C_X, "coef": C_P, "const": C_CONST, "corner": C_CORNER, "result": C_RESULT,
        "bad": C_BAD, "note": C_NOTE, "muted": MUTED, "ink": INK}


def read_time(text):
    """Seconds to leave a caption on screen: ~14 characters per second, at least 1.6 s."""
    return max(1.6, len(text) / 14.0)


def scene_names(spec):
    return [f"B{i:02d}_{b['type']}" for i, b in enumerate(spec["beats"])]


def build_tex(parts, colors=None, size=42):
    m = MathTex(*parts, font_size=size)
    for k, role in (colors or {}).items():
        m[int(k)].set_color(ROLE.get(role, INK))
    return m


def unit_tex(u):
    r"""'m/s^2' -> \,\text{m/s}^{2}  (powers must leave text mode)."""
    if not u:
        return ""
    out = re.sub(r"\^\{?(-?\d+)\}?", r"}^{\1}\\text{", u)
    return rf"\,\text{{{out}}}".replace(r"\text{}", "")


def givens_bar(spec):
    """Returns (group, {sym: mobject for the value part})."""
    parts, idx = [], {}
    for i, g in enumerate(spec.get("givens", [])):
        if i:
            parts.append(r"\qquad")
        parts.append(f"{g['tex']}=")
        idx[g["sym"]] = len(parts)
        parts.append(f"{g['value']}{unit_tex(g.get('unit'))}")
    m = MathTex(*parts, font_size=34)
    for g in spec.get("givens", []):
        m[idx[g["sym"]]].set_color(C_CONST)
    box = SurroundingRectangle(m, color=MUTED, buff=0.16, corner_radius=0.1, stroke_width=1.5)
    grp = VGroup(box, m).to_corner(UL, buff=0.35)
    if grp.width > 8.6:
        grp.scale_to_fit_width(8.6).to_corner(UL, buff=0.35)
    return grp, {s: m[i] for s, i in idx.items()}


def question_mode(spec, b):
    """Problems hide the answers: the visual beat shows only the question view."""
    return spec.get("kind") == "problem" and hasattr(TEMPLATES[b["template"]], "question_view")


def normalize(spec):
    """Problems get a 'replay' beat (the full motion with answers) just before the answer box."""
    beats = spec["beats"]
    vis = [b for b in beats if b["type"] == "visual"]
    if vis and question_mode(spec, vis[0]) and not any(b["type"] == "replay" for b in beats):
        at = next((i for i, b in enumerate(beats) if b["type"] == "answer"), len(beats))
        beats.insert(at, {"type": "replay"})
    return spec


def given_values(spec):
    """Numbers a question may show: the givens (and their sizes) and zero."""
    out = {0.0}
    for g in spec.get("givens", []):
        try:
            out.add(abs(float(sp.N(sp.sympify(g["value"])))))
        except Exception:
            pass
    return out


def _shown(nums, keep):
    return all(any(abs(abs(float(n)) - k) < 1e-9 for k in keep) for n in nums)


def mask_label(tex, keep, hide=()):
    r"""'v=0,\ H=20\,\text{m}' -> 'v=0,\ H=\,?'. A value is shown only if it is given (or 0)
    and its symbol is not one of the unknowns in `hide`."""
    out = []
    for seg in re.split(r"((?<!\\),(?:\\ |\s)*)", tex):
        if seg.startswith(","):
            out.append(seg)
            continue
        lhs = seg.split("=", 1)[0].strip() if "=" in seg else None
        nums = re.findall(r"\d+(?:\.\d+)?", re.sub(r"_\{?\w\}?", "", seg.split("=", 1)[-1]))
        if not nums or (_shown(nums, keep) and lhs not in hide):
            out.append(seg)
        elif lhs is not None:
            out.append(lhs + r"=\,?")
        else:
            out.append("?")
    return "".join(out)


def hidden_syms(b):
    return {u.get("tex", u["sym"]) for u in b["params"].get("unknowns", [])} | \
           {u["sym"] for u in b["params"].get("unknowns", [])}


def tpl_params(spec, b):
    """Template params plus what a question view must hide (accelerations that are not given)."""
    p = dict(b["params"])
    if spec.get("kind") == "problem" and b["template"] == "motion_1d":
        keep = given_values(spec)
        p["_hide_acc"] = [i for i, r in enumerate(p.get("runs", [])) if not _shown([r["a"]], keep)]
    return p


def last_visual(spec, upto):
    return next((b for b in reversed(spec["beats"][:upto]) if b["type"] == "visual"), None)


def replay_visual(spec, upto):
    """Rebuild the most recent visual before beat `upto` as it looked at the end of that beat
    (question view for problems, so a thumbnail never gives the answer away)."""
    b = last_visual(spec, upto)
    if b is None:
        return None
    tpl = TEMPLATES[b["template"]](tpl_params(spec, b))
    if question_mode(spec, b):
        tpl.question_view()
    else:
        for a in b["actions"]:
            tpl.act(a["do"], a.get("args"))
            if a["do"] == "play":
                tpl.jump()
    for m in tpl.parts.values():
        m.update()
    return tpl


def interleave(actions):
    """A point inside a play's time span pauses the motion there (the ball stops at the top,
    gets its label, then carries on), the way a teacher would freeze the moment."""
    out, i = [], 0
    while i < len(actions):
        a = actions[i]
        if a["do"] == "play":
            ar = a.get("args") or {}
            runs = ar.get("run", 0)
            runs = runs if isinstance(runs, list) else [runs]
            t0, t1 = float(ar.get("t_from", 0)), float(ar.get("t_to", 1))
            pts, j = [], i + 1
            while j < len(actions) and actions[j]["do"] == "point" and \
                    (actions[j].get("args") or {}).get("run", 0) in runs and \
                    t0 < float(actions[j]["args"].get("t", 0)) <= t1 + 1e-9:
                pts.append(actions[j])
                j += 1
            if pts:
                cur = t0
                for k, pt in enumerate(sorted(pts, key=lambda q: float(q["args"]["t"]))):
                    tp = float(pt["args"]["t"])
                    if tp > cur:
                        out.append(dict(a, args=dict(ar, t_from=cur, t_to=tp), caption=a.get("caption") if k == 0 else "",
                                        _cont=True))
                    out.append(pt)
                    cur = tp
                if cur < t1:
                    out.append(dict(a, args=dict(ar, t_from=cur, t_to=t1), caption=""))
                i = j
                continue
        out.append(a)
        i += 1
    return out


class SpecScene(BeatScene):
    spec = None
    index = 0

    @property
    def beat(self):
        return self.spec["beats"][self.index]

    def caption(self, old, text, **kw):
        new = swap_caption(self, old, text, **kw)
        return new

    def construct(self):
        getattr(self, "beat_" + self.beat["type"])(self.beat)
        self.wait(0.5)
        self.play(*[FadeOut(m) for m in self.mobjects])

    # ---------------------------------------------------------------- title
    def beat_title(self, b):
        t = Text(b["text"], font_size=44, weight=BOLD)
        if t.width > 12.5:
            t.scale_to_fit_width(12.5)
        cap = self.caption(None, b["caption"])
        self.play(Write(t), run_time=1.5)
        self.wait(read_time(b["caption"]))

    # ---------------------------------------------------------------- problem statement
    def beat_problem(self, b):
        lines = VGroup(*[Tex(s, font_size=40) for s in b["lines"]]).arrange(DOWN, buff=0.25)
        if lines.width > 12.8:
            lines.scale_to_fit_width(12.8)
        lines.move_to(UP * 0.8)
        cap = self.caption(None, b["caption"])
        for ln in lines:
            self.play(Write(ln), run_time=min(3.0, 0.04 * len(ln.tex_string) + 0.8))
        self.wait(read_time(b["caption"]))
        bar, _ = givens_bar(self.spec)
        cap = self.caption(cap, b.get("givens_caption", "What we know:"))
        bar.move_to(DOWN * 1.3)
        self.play(FadeIn(bar[0]), Write(bar[1]), run_time=1.5)
        self.wait(1.5)

    # ---------------------------------------------------------------- visual
    def beat_visual(self, b):
        tpl = TEMPLATES[b["template"]](tpl_params(self.spec, b))
        cap = None
        if question_mode(self.spec, b):
            # the question: the motion plays, but every number that would give an answer away is "?"
            setup = next((a for a in b["actions"] if a["do"] == "setup"), {})
            # build the picture piece by piece while the caption is read, not all at once then a pause
            text = setup.get("caption", "Here is the situation.")
            cap = self.caption(cap, text)
            self.play(LaggedStart(*tpl._setup(), lag_ratio=0.45), run_time=max(2.5, read_time(text) * 0.75))
            self.wait(0.6)
            text = b.get("find_caption", "Green values are given. Yellow ? are what we must find.")
            cap = self.caption(cap, text)
            self.play(LaggedStart(*tpl.ask(), lag_ratio=0.5), run_time=max(2.0, read_time(text) * 0.6))
            self.wait(read_time(text) * 0.4)
            text = b.get("watch_caption", "Watch the motion. Every ? is something we will work out.")
            cap = self.caption(cap, text)
            self.play(*(tpl.drop_hints() + tpl.mask_live()))
            self.wait(read_time(text) * 0.6)
            keep = given_values(self.spec)
            blind = [dict(a, caption=a.get("q_caption", ""),
                          args=dict(a.get("args") or {}, label=mask_label(a["args"].get("label", ""), keep, hidden_syms(b)))
                          if a["do"] == "point" else a.get("args"))
                     for a in b["actions"] if a["do"] != "setup"]
            cap = self.run_actions(tpl, blind, cap)
            text = b.get("next_caption", "Now let's find each ? step by step.")
            cap = self.caption(cap, text)
            if "find" in tpl.parts:
                self.play(Indicate(tpl.parts["find"], color=C_RESULT, scale_factor=1.05))
            self.wait(1.0)
            return
        self.run_actions(tpl, b["actions"], cap)

    def run_actions(self, tpl, actions, cap=None, reveal=False):
        for a in interleave(actions):
            anims = tpl.act(a["do"], a.get("args"))
            if a.get("caption"):
                cap = self.caption(cap, a["caption"])
            # the caption is read while things move; only the remainder is a pause
            if a["do"] == "play":
                self.play(*anims)
                tpl.after_play()
                moved = getattr(tpl, "last_secs", 2.0)
            else:
                self.play(*anims, run_time=a.get("seconds", 1.4))
                moved = 0.6
                if reveal and a["do"] == "point" and hasattr(tpl, "reveal_for_label"):
                    found = tpl.reveal_for_label((a.get("args") or {}).get("label", ""))
                    if found:
                        self.play(*found, run_time=1.0)
                        self.play(*[Circumscribe(f.mobject, color=C_RESULT, buff=0.08) for f in found], run_time=0.8)
                        moved += 1.8
            if a.get("_cont"):
                self.wait(0.3)
            else:
                self.wait(max(0.8, read_time(a.get("caption", "")) - moved))
        return cap

    # ---------------------------------------------------------------- replay with answers
    def beat_replay(self, b):
        vb = last_visual(self.spec, self.index)
        tpl = TEMPLATES[vb["template"]](tpl_params(self.spec, vb))
        self.play(*tpl.question_view(), run_time=1.2)
        cap = self.caption(None, b.get("caption", "Revision: the same motion, now with every value."))
        self.play(*(tpl.drop_hints() + tpl.unmask_acc()))
        self.wait(1.2)
        cap = self.run_actions(tpl, [a for a in vb["actions"] if a["do"] != "setup"], cap, reveal=True)
        cap = self.caption(cap, b.get("reveal_caption", "Every ? is now found."))
        self.play(*tpl.reveal(), run_time=1.5)
        if "find" in tpl.parts:
            self.play(Circumscribe(tpl.parts["find"], color=C_RESULT))
        self.wait(3)

    # ---------------------------------------------------------------- calculation
    def beat_calc(self, b):
        tpl = replay_visual(self.spec, self.index)
        thumb = None
        if tpl is not None and b.get("thumbnail", True):
            thumb = tpl.thumbnail()
            thumb.scale(min(3.3 / thumb.width, 2.3 / thumb.height)).to_corner(UR, buff=0.5)
            frame = SurroundingRectangle(thumb, color=MUTED, buff=0.1, stroke_width=1, corner_radius=0.08)
            self.add(frame, thumb)
        sources = {}
        if self.spec.get("givens") and self.spec.get("kind") == "problem":
            bar, sources = givens_bar(self.spec)
            self.add(bar)
            top = bar.get_bottom()[1] - 0.75
        else:
            head = Text(b.get("header", ""), font_size=30, color=C_X).to_corner(UL, buff=0.4)
            if head.width > 8.8:
                head.scale_to_fit_width(8.8)
            self.play(FadeIn(head))
            top = 1.0 if thumb is not None else 2.3
        top = min(top, 1.0 if thumb is not None else top)
        cp = CalcPanel(self, top=top, x_left=-6.45, note_x=b.get("note_x", 1.2), size=b.get("size", 42),
                       row_h=b.get("row_h", 1.3), note_size=32)
        cap = None
        for k, s in enumerate(b["steps"]):
            line = build_tex(s["tex"], s.get("colors"), size=b.get("size", 42))
            if s.get("caption"):
                cap = self.caption(cap, s["caption"])
            src = [(sources[sym], int(i)) for i, sym in (s.get("sources") or {}).items() if sym in sources]
            note = s.get("note")
            focus = s.get("focus")
            if k == 0:
                cp.first(line, note=note, focus=focus)
            else:
                cp.step(line, note=note, focus=focus, how=s.get("how", "match"), sources=src)
            if s.get("highlight") and tpl is not None and s["highlight"] in tpl.shown:
                i = tpl.shown.index(s["highlight"])
                self.play(Indicate(thumb[i], color=C_RESULT, scale_factor=1.15))
            self.wait(read_time(s.get("caption", "")) * 0.5)
        if b.get("box_last", True):
            cp.boxed()
            self.wait(1.0)
        if b.get("summary"):
            cap = self.caption(cap, b.get("summary_caption", "The whole working in one place."))
            if thumb is not None:
                self.play(FadeOut(thumb), FadeOut(frame))
            cp.summary(b["summary"], center=DOWN * 0.25, max_h=4.5)
            self.wait(max(3.0, 0.6 * len(cp.history)))

    # ---------------------------------------------------------------- answer
    def beat_answer(self, b):
        lines = VGroup(*[build_tex(l if isinstance(l, list) else [l], None, 50) for l in b["lines"]])
        lines.arrange(DOWN, buff=0.45, aligned_edge=LEFT).move_to(UP * 0.9)
        for ln in lines:
            ln.set_color(C_RESULT)
        box = answer_box(lines, buff=0.35)
        cap = self.caption(None, b["caption"])
        for ln in lines:
            self.play(FadeIn(ln, shift=UP * 0.2))
        self.play(Create(box))
        self.wait(read_time(b["caption"]) + 1.0)

    # ---------------------------------------------------------------- recap
    def beat_recap(self, b):
        head = Text("Recap", font_size=44, weight=BOLD).to_edge(UP, buff=0.6)
        lines = VGroup(*[Text(f"{i + 1}.  {s}", font_size=30) for i, s in enumerate(b["lines"])])
        lines.arrange(DOWN, buff=0.55, aligned_edge=LEFT).move_to(DOWN * 0.2)
        if lines.width > 12.8:
            lines.scale_to_fit_width(12.8)
        self.play(FadeIn(head))
        for ln in lines:
            self.play(FadeIn(ln, shift=RIGHT * 0.3), run_time=0.8)
            self.wait(read_time(ln.text) * 0.7)
        self.wait(1.5)


def make_scenes(spec):
    out = {}
    for i, name in enumerate(scene_names(spec)):
        out[name] = type(name, (SpecScene,), {"spec": spec, "index": i})
    return out


_spec_path = os.environ.get("SPEC")
if _spec_path:
    _spec = normalize(json.load(open(_spec_path)))
    globals().update(make_scenes(_spec))

if __name__ == "__main__":
    print(" ".join(scene_names(normalize(json.load(open(sys.argv[1]))))))
