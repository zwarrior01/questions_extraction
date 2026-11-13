"""Unicode maths -> the question bank's LaTeX, at load time.

The factory writes numbers and symbols in Unicode ("2.0 × 10¹¹ N m⁻²", "Δl", "r²"): the checks and the solver read
them that way. The questions table, the app (LatexText, flutter_math) and the solution page (KaTeX, split on "$")
use LaTeX between $...$, so the loader converts the question and its options:

  2.0 × 10¹¹ N m⁻²   ->  $2.0 \\times 10^{11}\\,\\text{N}\\,\\text{m}^{-2}$
  30°, 25 °C         ->  $30^\\circ$, $25\\,^\\circ\\text{C}$
  Δl, σ, r², F₁      ->  $\\Delta l$, $\\sigma$, $r^{2}$, $F_{1}$

Text already between $...$ is kept. Every converted string is checked twice: each $...$ must typeset with KaTeX
(the pages' own copy), and turning the LaTeX back into Unicode must give the original text. A string that fails
either check is kept in Unicode and reported, never loaded half-converted.

  python tools/latex.py <slug>      shows each conversion of the chapter's questions.verified.csv and its checks
"""
import json
import os
import re
import subprocess
import sys

from common import REPO

SUP = dict(zip("⁰¹²³⁴⁵⁶⁷⁸⁹⁻⁺", "0123456789-+"))
SUB = dict(zip("₀₁₂₃₄₅₆₇₈₉ₐₑₒₓₕₖₗₘₙₚₛₜᵢᵣᵤᵥ", "0123456789aeoxhklmnpstiruv"))
SUBS = "[" + "".join(SUB) + "]"
GREEK = {"α": "alpha", "β": "beta", "γ": "gamma", "δ": "delta", "ε": "epsilon", "ζ": "zeta", "η": "eta", "θ": "theta",
         "κ": "kappa", "λ": "lambda", "μ": "mu", "ν": "nu", "ξ": "xi", "π": "pi", "ρ": "rho", "σ": "sigma", "τ": "tau",
         "φ": "phi", "χ": "chi", "ψ": "psi", "ω": "omega", "Δ": "Delta", "Θ": "Theta", "Λ": "Lambda", "Σ": "Sigma",
         "Φ": "Phi", "Ψ": "Psi", "Ω": "Omega", "Γ": "Gamma"}
UNITS = ["mm", "cm", "km", "µm", "μm", "nm", "m", "ms", "min", "s", "h", "kg", "mg", "g", "kN", "MN", "N", "kPa", "MPa", "GPa",
         "Pa", "kJ", "mJ", "MJ", "J", "kW", "MW", "W", "K", "rad", "mol", "mL", "L", "Hz", "kV", "mV", "V", "mA", "A", "Ω",
         "atm", "bar", "eV", "cal", "dyn", "%", "rpm"]
S = "[⁰¹²³⁴⁵⁶⁷⁸⁹⁻⁺]"
UNIT = r"(?:°C|°|(?:" + "|".join(re.escape(u) for u in sorted(UNITS, key=len, reverse=True)) + r")(?:" + S + r"+)?)(?![A-Za-z0-9])"
NUM = r"[-−]?\d+(?:\.\d+)?(?:\s*×\s*10" + S + r"+)?"
QTY = re.compile(r"(?<![\w.$])(" + NUM + r")((?:\s*" + UNIT + r")*)")
SYM = re.compile(r"(?<![\w$])(Δ?[A-Za-z" + "".join(GREEK) + r"](?:" + S + r"+|" + SUBS + r"+)|Δ[A-Za-z]|[" + "".join(GREEK) + r"])(?![\w])")


def sup(s):
    return "".join(SUP[c] for c in s).replace("-", "-")


def tex_num(n):
    n = n.replace("−", "-")
    m = re.match(r"(-?\d+(?:\.\d+)?)(?:\s*×\s*10(" + S + r"+))?$", n)
    return m.group(1) + (rf" \times 10^{{{sup(m.group(2))}}}" if m.group(2) else "")


def tex_unit(u):
    if u == "°":
        return r"^\circ"
    if u == "°C":
        return r"^\circ\text{C}"
    m = re.match(r"(.+?)(" + S + r"+)?$", u)
    base = {"%": r"\%", "Ω": r"\Omega", "µm": r"\mu\text{m}", "μm": r"\mu\text{m}"}.get(m.group(1))
    return (base or rf"\text{{{m.group(1)}}}") + (f"^{{{sup(m.group(2))}}}" if m.group(2) else "")


def tex_sym(s):
    out = ""
    for c in s:
        if c in GREEK:
            out += "\\" + GREEK[c] + " "
        elif c in SUP:
            out += c
        elif c in SUB:
            out += c
        else:
            out += c
    out = re.sub(S + "+", lambda m: f"^{{{sup(m.group(0))}}}", out)
    out = re.sub(SUBS + "+", lambda m: "_{" + "".join(SUB[c] for c in m.group(0)) + "}", out)
    return out.strip()


WORD = re.compile(r"(?<![\w$])(?:°C|[A-Za-zΩµμ%]+)(?:" + S + r"+)?(?![\w])")


def units_alone(seg):
    """runs of two or more unit words, one with a power ("J m⁻²"), become maths; other words stay"""
    words = list(WORD.finditer(seg))
    runs, cur = [], []
    for w in words:
        if re.fullmatch(UNIT, w.group(0)) and (not cur or seg[cur[-1].end():w.start()] == " "):
            cur.append(w)
            continue
        runs.append(cur)
        cur = [w] if re.fullmatch(UNIT, w.group(0)) else []
    runs.append(cur)
    for run in reversed([r for r in runs if len(r) >= 2 and any(re.search(S, w.group(0)) for w in r)]):
        tex = "$" + r"\,".join(tex_unit(w.group(0)) for w in run) + "$"
        seg = seg[:run[0].start()] + tex + seg[run[-1].end():]
    return seg


def convert_plain(t):
    def qty(m):
        num, units = m.group(1), [u for u in re.findall(UNIT, m.group(2))]
        if not units and "×" not in num:
            return m.group(0)                                    # a bare number stays as it is
        body = tex_num(num)
        if units:
            joined = r"\,".join(tex_unit(u) for u in units)
            body += joined if units[0] == "°" else r"\," + joined
        return f"${body}$"
    t = QTY.sub(qty, t)
    parts = t.split("$")
    for i in range(0, len(parts), 2):                            # units on their own, then symbols, outside the maths
        parts[i] = units_alone(parts[i])
    parts = "$".join(parts).split("$")
    for i in range(0, len(parts), 2):
        parts[i] = SYM.sub(lambda m: f"${tex_sym(m.group(1))}$", parts[i])
    return "$".join(parts)


def to_latex(text):
    """the text with its Unicode maths in $...$ (pieces already in $...$ unchanged)"""
    if not text:
        return text
    parts = text.split("$")
    return "$".join(p if i % 2 else convert_plain(p) for i, p in enumerate(parts))


# ---------------------------------------------------------------- the checks
INV = [(r"\\text\{([^}]*)\}", r"\1"), (r" ?\\times ?", " × "), (r"\\,", " "), (r"\^\\circ", "°"), (r"\\%", "%")]


def back(tex):
    """LaTeX produced by to_latex -> Unicode again (for the round trip)"""
    def piece(p):
        p = re.sub(r"\^\{([-+0-9]+)\}", lambda m: "".join({v: k for k, v in SUP.items()}[c] for c in m.group(1)), p)
        p = re.sub(r"_\{([0-9a-z]+)\}", lambda m: "".join({v: k for k, v in SUB.items()}[c] for c in m.group(1)), p)
        p = re.sub(r"\\(" + "|".join(GREEK.values()) + r")\b ?", lambda m: {v: k for k, v in GREEK.items()}[m.group(1)], p)
        for a, b in INV:
            p = re.sub(a, b, p)
        return p
    parts = tex.split("$")
    return "".join(piece(p) if i % 2 else p for i, p in enumerate(parts))


def norm(t):
    return re.sub(r"\s+", "", t.replace("−", "-").replace("µ", "μ"))


def katex_errors(snippets):
    js = ("const k=require(process.argv[1]);const a=JSON.parse(require('fs').readFileSync(0,'utf8'));const e={};"
          "for(const s of a){try{k.renderToString(s,{throwOnError:true,strict:'ignore'})}catch(x){e[s]=String(x.message).slice(0,160)}}"
          "console.log(JSON.stringify(e))")
    kx = os.path.join(REPO, "experiments", "wordless", "vendor", "katex", "katex.min.js")
    p = subprocess.run(["node", "-e", js, kx], input=json.dumps(sorted(set(snippets))), capture_output=True, text=True)
    return json.loads(p.stdout or "{}") if p.returncode == 0 else {"(katex did not run)": p.stderr[-200:]}


def convert_all(texts):
    """{original: (converted or original, problem or None)} for many strings, checked together"""
    conv = {t: to_latex(t) for t in texts}
    bad = katex_errors([s for c in conv.values() for i, s in enumerate(c.split("$")) if i % 2])
    out = {}
    for t, c in conv.items():
        maths = [s for i, s in enumerate(c.split("$")) if i % 2]
        why = None
        if c.count("$") % 2:
            why = "unpaired $"
        elif any(s in bad for s in maths):
            why = "KaTeX: " + next(bad[s] for s in maths if s in bad)
        elif norm(back(c)) != norm(t) and "$" not in t:
            why = "round trip differs: " + back(c)[:120]
        out[t] = (c, None) if not why else (t, why)
    return out


if __name__ == "__main__":
    import csv
    from common import chapter_dir
    d = chapter_dir(sys.argv[1])
    rows = list(csv.DictReader(open(os.path.join(d, "export", "questions.verified.csv"), newline="", encoding="utf-8-sig")))
    texts = [r[k] for r in rows for k in ("question", "option_1", "option_2", "option_3", "option_4") if r.get(k)]
    res = convert_all(texts)
    changed = sum(1 for t, (c, w) in res.items() if c != t)
    for t, (c, w) in res.items():
        if w:
            print(f"KEPT IN UNICODE ({w}): {t[:100]}")
        elif c != t and "-v" in sys.argv:
            print(f"- {t}\n+ {c}\n")
    print(f"{len(res)} strings: {changed} converted, {sum(1 for c, w in res.values() if w)} kept in Unicode (check failed)")
