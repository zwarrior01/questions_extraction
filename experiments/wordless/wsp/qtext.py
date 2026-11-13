"""Question text from the database -> the plain text the wordless player shows.

The questions table stores text with inline LaTeX ("$\\lambda = 400 \\text{ nm}$", "$4.5 \\times 10^{14} \\text{ Hz}$").
The player marks quantities inside plain text (the question box is HTML, not maths), and a plan's quotes must be
copied from the text the student sees. So every question is turned into plain Unicode text first, and the solving
model sees (and quotes) only that text: "λ = 400 nm", "4.5 × 10¹⁴ Hz".

  python -m wsp.qtext "<text with $...$>"
"""
import re
import sys

_SUP = str.maketrans("0123456789-+()n", "⁰¹²³⁴⁵⁶⁷⁸⁹⁻⁺⁽⁾ⁿ")
_SUB = str.maketrans("0123456789-+()aeoxmn", "₀₁₂₃₄₅₆₇₈₉₋₊₍₎ₐₑₒₓₘₙ")
_SYM = {
    "alpha": "α", "beta": "β", "gamma": "γ", "delta": "δ", "Delta": "Δ", "epsilon": "ε", "varepsilon": "ε", "eta": "η",
    "theta": "θ", "lambda": "λ", "mu": "μ", "nu": "ν", "pi": "π", "rho": "ρ", "sigma": "σ", "tau": "τ", "phi": "φ",
    "varphi": "φ", "omega": "ω", "Omega": "Ω", "psi": "ψ", "chi": "χ", "kappa": "κ", "zeta": "ζ", "xi": "ξ",
    "times": "×", "cdot": "·", "approx": "≈", "sim": "~", "le": "≤", "leq": "≤", "ge": "≥", "geq": "≥", "neq": "≠",
    "pm": "±", "infty": "∞", "circ": "°", "degree": "°", "AA": "Å", "to": "→", "rightarrow": "→", "propto": "∝",
    "%": "%", "ell": "ℓ", "hbar": "ħ", "prime": "′",
}


def _sup(s):
    out = s.translate(_SUP)
    return out if all(c in "⁰¹²³⁴⁵⁶⁷⁸⁹⁻⁺⁽⁾ⁿ" for c in out) else "^(" + s + ")"


def _sub(s):
    out = s.translate(_SUB)
    return out if all(c in "₀₁₂₃₄₅₆₇₈₉₋₊₍₎ₐₑₒₓₘₙ" for c in out) else "_" + s


def _group(t, i):
    """the argument at t[i]: a {braced group} or one character/command -> (text, next index)"""
    while i < len(t) and t[i] == " ":
        i += 1
    if i < len(t) and t[i] == "{":
        d, j = 1, i + 1
        while j < len(t) and d:
            d += {"{": 1, "}": -1}.get(t[j], 0)
            j += 1
        return t[i + 1:j - 1], j
    if i < len(t) and t[i] == "\\":
        m = re.match(r"\\[A-Za-z]+", t[i:])
        if m:
            return m.group(0), i + len(m.group(0))
    return t[i:i + 1], i + 1


def math_to_text(t):
    out, i = [], 0
    while i < len(t):
        c = t[i]
        if c == "\\":
            m = re.match(r"\\([A-Za-z]+|.)", t[i:])
            name = m.group(1)
            i += len(m.group(0))
            if name in ("text", "mathrm", "textrm", "mathit", "operatorname", "boldsymbol", "mathbf", "vec"):
                g, i = _group(t, i)
                out.append(math_to_text(g) if name not in ("text", "textrm") else g)
            elif name in ("frac", "dfrac", "tfrac"):
                a, i = _group(t, i)
                b, i = _group(t, i)
                a, b = math_to_text(a), math_to_text(b)
                out.append((a if re.fullmatch(r"[\w.]+", a) else f"({a})") + "/" + (b if re.fullmatch(r"[\w.]+", b) else f"({b})"))
            elif name == "sqrt":
                a, i = _group(t, i)
                out.append("√" + (a if len(a) == 1 else f"({math_to_text(a)})"))
            elif name in (",", ";", ":", "!", " ", "quad", "qquad"):
                out.append(" " if name not in ("!",) else "")
            elif name in ("left", "right", "big", "Big", "displaystyle"):
                pass
            elif name in _SYM:
                out.append(_SYM[name])
            else:
                out.append(name)
        elif c in "^_":
            g, i = _group(t, i + 1)
            g = math_to_text(g)
            out.append("°" if c == "^" and g in ("°", "∘") else (_sup(g) if c == "^" else _sub(g)))
        elif c in "{}":
            i += 1
        else:
            out.append(c)
            i += 1
    s = "".join(out)
    s = re.sub(r"\s+", " ", s)
    s = re.sub(r"\s*×\s*", " × ", s)
    return s.strip()


def plain(text):
    """'$\\nu_0 = 4.5 \\times 10^{14} \\text{ Hz}$' -> 'ν₀ = 4.5 × 10¹⁴ Hz'"""
    parts = re.split(r"(\$\$.*?\$\$|\$.*?\$)", text or "", flags=re.S)
    out = "".join(math_to_text(p.strip("$")) if p.startswith("$") else p for p in parts)
    return re.sub(r"[ \t]+", " ", out).strip()


if __name__ == "__main__":
    print(plain(sys.argv[1]))
