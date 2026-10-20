"""Deterministic checker for video specs. No LLM involved.

    python check_spec.py specs/foo.json [--key answer_key.json]

What it checks
  structure   beat types, required fields, template/action names, part indices
  layout      caption <= 2 lines of <= 70 chars, recap 3 lines, header length
  maths       every displayed step is parsed from its LaTeX and must hold:
                derivation: an identity after substituting `facts` (and facts
                            introduced by "concept" steps, which are flagged
                            for human review)
                problem:    numerically true after substituting `knowns`
  notes       every "a = b" inside a note is checked the same way
  answers     spec["answers"] must equal the external answer key
Exit code 1 if there are errors. Prints a JSON report.
"""
import json, re, sys, pathlib
import sympy as sp
from sympy.parsing.latex import parse_latex

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
TEMPLATE_ACTIONS = {
    "vt_graph": {"axes", "line", "slope", "rect", "tri", "total", "area_split"},
    "motion_1d": {"setup", "play", "point"},
}
TEMPLATE_PARAMS = {"vt_graph": {"v0", "a", "T"}, "motion_1d": {"range", "runs"}}
BEATS = {"title", "problem", "visual", "calc", "answer", "recap"}
ROLES = {"var", "coef", "const", "corner", "result", "bad", "note", "muted", "ink"}
CAP_LINE = 70


# ------------------------------------------------------------------ latex -> sympy
def clean_tex(s):
    s = re.sub(r"\\text\{[^{}]*\}", " ", s)
    s = re.sub(r"\\(mathrm|operatorname)\{[^{}]*\}", " ", s)
    for a, b in [(r"\tfrac", r"\frac"), (r"\dfrac", r"\frac"), (r"\left", ""), (r"\right", ""),
                 (r"\bigl", ""), (r"\bigr", ""), (r"\big", ""), (r"\Big", ""), (r"\approx", "="),
                 (r"\times", r"\cdot "), (r"\qquad", " "), (r"\quad", " "), (r"\,", " "),
                 (r"\;", " "), (r"\!", ""), (r"\ ", " ")]:
        s = s.replace(a, b)
    s = re.sub(r"\^\s*\\circ", r"\\cdot\\frac{\\pi}{180}", s)
    return s.strip().rstrip(".,;")


def split_top(s, ch):
    out, depth, cur = [], 0, ""
    for c in s:
        depth += c in "{(["
        depth -= c in "})]"
        if c == ch and depth == 0:
            out.append(cur)
            cur = ""
        else:
            cur += c
    out.append(cur)
    return out


def norm(expr):
    """Rename symbols like v_{0} -> v_0 so they match `facts`/`knowns` keys."""
    rep = {s: sp.Symbol(s.name.replace("{", "").replace("}", "")) for s in expr.free_symbols}
    return expr.xreplace(rep)


def sides(tex):
    """'a = b = c' -> [sympy a, sympy b, sympy c]; raises on parse failure."""
    s = clean_tex(tex)
    parts = [p for p in split_top(s, "=")]
    if any(not p.strip() for p in parts):
        raise ValueError("empty side")
    return [norm(parse_latex(p)) for p in parts]


# ------------------------------------------------------------------ maths checks
class Maths:
    def __init__(self, spec):
        self.kind = spec.get("kind")
        self.facts = {sp.Symbol(k): sp.sympify(v, locals=self._loc(v)) for k, v in spec.get("facts", {}).items()}
        self.knowns = {sp.Symbol(k): sp.nsimplify(v) for k, v in spec.get("knowns", {}).items()}

    @staticmethod
    def _loc(v):
        return {n: sp.Symbol(n) for n in re.findall(r"[A-Za-z_][A-Za-z_0-9]*", str(v))
                if n not in ("sqrt", "sin", "cos", "tan", "pi", "Rational")}

    def subst(self, e):
        for _ in range(6):
            e2 = e.xreplace(self.facts)
            if e2 == e:
                break
            e = e2
        return e

    def holds(self, a, b, approx=False):
        """True / False / None (cannot decide)."""
        d = a - b
        if self.kind == "problem":
            d = self.subst(d).xreplace(self.knowns)
            if d.free_symbols:
                return None
            val = complex(sp.N(d))
            scale = max(1.0, abs(complex(sp.N(a.xreplace(self.knowns)))) if not a.xreplace(self.knowns).free_symbols else 1.0)
            tol = 0.006 * scale if approx else 1e-9 * scale
            return abs(val) <= tol
        d = sp.simplify(self.subst(d))
        if d == 0:
            return True
        if not d.free_symbols:
            return abs(complex(sp.N(d))) < 1e-9
        return False

    def check_chain(self, tex, approx=False):
        ss = sides(tex)
        if len(ss) < 2:
            return None, "no '=' to check"
        res = [self.holds(ss[i], ss[i + 1], approx) for i in range(len(ss) - 1)]
        if all(r is True for r in res):
            return True, ""
        if any(r is False for r in res):
            return False, f"not equal: {[str(x) for x in ss]}"
        return None, f"undecided (free symbols) in {[str(x) for x in ss]}"

    def add_concept_fact(self, tex):
        ss = sides(tex)
        if len(ss) >= 2 and isinstance(ss[0], sp.Symbol):
            self.facts[ss[0]] = ss[-1]


def _num(s):
    try:
        float(s)
        return True
    except ValueError:
        return False


# ------------------------------------------------------------------ main check
def check(spec, key=None):
    E, W, review = [], [], []
    M = Maths(spec)
    if spec.get("kind") not in ("derivation", "problem"):
        E.append("kind must be 'derivation' or 'problem'")
    givens = {g["sym"]: g for g in spec.get("givens", [])}
    for sym, g in givens.items():
        if spec.get("kind") == "problem" and str(sp.Symbol(sym)) not in {str(k) for k in M.knowns}:
            E.append(f"given {sym} missing from knowns")

    def cap(where, text, lines=2):
        if not isinstance(text, str):
            E.append(f"{where}: caption must be a string")
            return
        ls = text.split("\n")
        if len(ls) > lines:
            E.append(f"{where}: caption has {len(ls)} lines (max {lines})")
        for l in ls:
            if len(l) > CAP_LINE:
                E.append(f"{where}: caption line {len(l)} chars > {CAP_LINE}: {l!r}")

    for bi, b in enumerate(spec.get("beats", [])):
        w = f"beat {bi} ({b.get('type')})"
        t = b.get("type")
        if t not in BEATS:
            E.append(f"{w}: unknown beat type")
            continue
        if t in ("title", "problem", "answer"):
            cap(w, b.get("caption", ""))
        if t == "problem":
            if not 1 <= len(b.get("lines", [])) <= 3:
                E.append(f"{w}: problem needs 1-3 statement lines")
        if t == "visual":
            tpl = b.get("template")
            if tpl not in TEMPLATE_ACTIONS:
                E.append(f"{w}: unknown template {tpl}")
                continue
            missing = TEMPLATE_PARAMS[tpl] - set(b.get("params", {}))
            if missing:
                E.append(f"{w}: params missing {sorted(missing)}")
            if tpl == "motion_1d" and spec.get("kind") == "problem" and not missing:
                p = b["params"]
                for m in p.get("marks", []):
                    if m.get("kind", "info") not in ("given", "info", "answer"):
                        E.append(f"{w}: mark kind must be given/info/answer")
                unk = {u.get("sym"): u for u in p.get("unknowns", [])}
                for sym, val in spec.get("answers", {}).items():
                    u = unk.get(sym)
                    if u is None:
                        E.append(f"{w}: answer {sym} needs an entry in params.unknowns")
                        continue
                    nums = re.findall(r"-?\d+(?:\.\d+)?", u.get("answer", ""))
                    if not nums or abs(float(nums[0]) - float(sp.N(sp.sympify(val)))) > 0.01 * max(1, abs(float(sp.N(sp.sympify(val))))):
                        E.append(f"{w}: unknowns[{sym}].answer {u.get('answer')!r} does not match answers[{sym}]={val}")
                    if u.get("run") is not None and not 0 <= int(u["run"]) < len(p["runs"]):
                        E.append(f"{w}: unknowns[{sym}].run out of range")
                # an answer value printed on a non-answer mark would give it away
                for sym, val in spec.get("answers", {}).items():
                    v = float(sp.N(sp.sympify(val)))
                    for m in p.get("marks", []):
                        if m.get("kind", "info") != "answer" and abs(float(m["value"]) - v) < 1e-9 and v != 0:
                            E.append(f"{w}: mark at {m['value']} shows the answer {sym}; give it kind 'answer'")
                # the question run (start of the video) uses q_caption: it must not state an answer
                gv = {abs(float(sp.N(sp.sympify(g["value"])))) for g in spec.get("givens", [])}
                ans = {sym: float(sp.N(sp.sympify(v))) for sym, v in spec.get("answers", {}).items()}
                for ai, a in enumerate(b.get("actions", [])):
                    if a.get("do") not in ("play", "point"):
                        continue
                    qc = a.get("q_caption")
                    if not qc:
                        E.append(f"{w}: action {ai} ({a['do']}) needs a q_caption for the question run")
                        continue
                    cap(f"{w} action {ai} q_caption", qc)
                    for n in re.findall(r"\d+(?:\.\d+)?", qc):
                        for sym, v in ans.items():
                            if abs(float(n) - abs(v)) < 1e-9 and abs(v) not in gv and v != 0:
                                E.append(f"{w}: action {ai} q_caption shows {n}, the answer {sym}")
            if tpl == "motion_1d" and not missing:
                lo, hi = map(float, b["params"]["range"])
                runs = b["params"]["runs"]
                for a in b.get("actions", []):
                    if a.get("do") != "play":
                        continue
                    ar = a.get("args") or {}
                    rs = ar.get("run", 0)
                    for r in (rs if isinstance(rs, list) else [rs]):
                        if not 0 <= int(r) < len(runs):
                            E.append(f"{w}: play run {r} does not exist")
                            continue
                        R = runs[int(r)]
                        t0, t1 = float(ar.get("t_from", 0)), float(ar.get("t_to", 1))
                        for k in range(101):
                            tt = t0 + (t1 - t0) * k / 100
                            x = float(R["x0"]) + float(R["v0"]) * tt + 0.5 * float(R["a"]) * tt * tt
                            if not lo - 1e-6 <= x <= hi + 1e-6:
                                E.append(f"{w}: run {r} reaches {x:.2f} m at t={tt:.2f} s, outside range {lo}..{hi}")
                                break
            for ai, a in enumerate(b.get("actions", [])):
                if a.get("do") not in TEMPLATE_ACTIONS[tpl]:
                    E.append(f"{w} action {ai}: '{a.get('do')}' not in {sorted(TEMPLATE_ACTIONS[tpl])}")
                if a.get("caption"):
                    cap(f"{w} action {ai}", a["caption"])
        if t == "calc":
            if len(b.get("header", "")) > 60:
                E.append(f"{w}: header longer than 60 chars")
            for si, s in enumerate(b.get("steps", [])):
                ws = f"{w} step {si}"
                tex = s.get("tex")
                if not tex or not isinstance(tex, list):
                    E.append(f"{ws}: tex must be a non-empty list of parts")
                    continue
                n = len(tex)
                for f in s.get("focus") or []:
                    if not 0 <= int(f) < n:
                        E.append(f"{ws}: focus index {f} out of range (0..{n - 1})")
                for k, role in (s.get("colors") or {}).items():
                    if not 0 <= int(k) < n or role not in ROLES:
                        E.append(f"{ws}: bad colour {k}:{role}")
                for k, sym in (s.get("sources") or {}).items():
                    if not 0 <= int(k) < n:
                        E.append(f"{ws}: source index {k} out of range")
                    elif sym not in givens:
                        E.append(f"{ws}: source '{sym}' is not a given")
                    elif str(givens[sym]["value"]) not in tex[int(k)]:
                        E.append(f"{ws}: part {k} {tex[int(k)]!r} does not contain given {sym}={givens[sym]['value']}")
                if s.get("caption"):
                    cap(ws, s["caption"])
                note = s.get("note")
                notes = [note] if isinstance(note, str) else (note or [])
                if len(notes) > 3:
                    E.append(f"{ws}: note has {len(notes)} lines (max 3)")
                full = "".join(tex)
                approx = r"\approx" in full
                # the displayed line itself
                if s.get("check") == "concept":
                    review.append(f"{ws}: {full}")
                    try:
                        M.add_concept_fact(full)
                    except Exception as ex:
                        W.append(f"{ws}: concept line not parseable ({ex})")
                else:
                    try:
                        ok, why = M.check_chain(full, approx)
                        if ok is False:
                            E.append(f"{ws}: WRONG MATHS {why}")
                        elif ok is None:
                            W.append(f"{ws}: could not verify ({why})")
                    except Exception as ex:
                        W.append(f"{ws}: could not parse displayed line {full!r} ({type(ex).__name__})")
                # arithmetic inside notes
                merged = []
                for nl in notes:          # a line starting with "=" continues the previous one
                    if merged and nl.lstrip().startswith("="):
                        merged[-1] += " " + nl
                    else:
                        merged.append(nl)
                for nl in merged:
                    body = re.sub(r"\\text\{[^{}]*\}", " ", nl)
                    for seg in split_top(body, ","):
                        if "=" not in seg or r"\to" in seg or r"\neq" in seg:
                            continue
                        if any(not re.sub(r"\\(div|times|cdot|tfrac12)|[\s+\-:]", "", p)
                               for p in split_top(clean_tex(seg), "=")):
                            continue      # words only on one side, e.g. "slope = rise / run"
                        try:
                            ok, why = M.check_chain(seg, r"\approx" in seg)
                            if ok is False:
                                E.append(f"{ws}: WRONG NOTE {seg.strip()!r}: {why}")
                        except Exception:
                            W.append(f"{ws}: note segment not parseable: {seg.strip()!r}")
        if t == "answer":
            for li, l in enumerate(b.get("lines", [])):
                tex = "".join(l) if isinstance(l, list) else l
                try:
                    ok, why = M.check_chain(tex, r"\approx" in tex)
                    if ok is False:
                        E.append(f"{w} line {li}: WRONG ANSWER LINE {why}")
                except Exception:
                    W.append(f"{w} line {li}: not parseable")
        if t == "recap":
            ls = b.get("lines", [])
            if len(ls) != 3:
                E.append(f"{w}: recap needs exactly 3 lines")
            for l in ls:
                if len(l) > CAP_LINE:
                    E.append(f"{w}: recap line > {CAP_LINE} chars")

    # silent-viewer rule: every given value must be visible somewhere in the picture
    if spec.get("kind") == "problem":
        shown = []
        for b in spec.get("beats", []):
            if b.get("type") != "visual":
                continue
            p = b.get("params", {})
            shown += [m.get("label", "") for m in p.get("marks", [])]
            shown += list((p.get("labels") or {}).values())
            for r in p.get("runs", []):      # the readout panel shows x0, v0 and a live
                shown += [str(r.get(k)) for k in ("x0", "v0", "a")]
            shown += [str((a.get("args") or {}).get("label", "")) for a in b.get("actions", [])]
        blob = " ".join(shown)
        for sym, g in givens.items():
            val = str(g["value"])
            nums = re.findall(r"-?\d+(?:\.\d+)?", blob)
            if not any(abs(float(n) - float(val)) < 1e-9 for n in nums if _num(val)):
                E.append(f"given {sym}={val} is not shown in the diagram (add a mark/label with it)")

    if spec.get("kind") == "problem":
        if key is None:
            W.append("no answer key supplied: answers not checked against an independent source")
        else:
            for k, v in key.items():
                got = spec.get("answers", {}).get(k)
                if got is None:
                    E.append(f"answer '{k}' missing")
                elif abs(float(sp.N(sp.sympify(got))) - float(v)) > 1e-6 * max(1, abs(float(v))):
                    E.append(f"answer {k}={got} but key says {v}")
            for k, v in spec.get("answers", {}).items():
                kv = M.knowns.get(sp.Symbol(k))
                if kv is None or abs(float(kv) - float(sp.N(sp.sympify(v)))) > 1e-9:
                    E.append(f"answer {k} must also be in knowns with the same value")
    return {"errors": E, "warnings": W, "needs_review": review}


if __name__ == "__main__":
    spec = json.load(open(sys.argv[1]))
    key = None
    if "--key" in sys.argv:
        key = json.load(open(sys.argv[sys.argv.index("--key") + 1]))
    rep = check(spec, key)
    print(json.dumps(rep, indent=1))
    sys.exit(1 if rep["errors"] else 0)
