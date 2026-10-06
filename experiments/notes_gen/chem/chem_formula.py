"""
Chemical formulas and equations in code (Claude, Oct 7 2026): the Python twin of frontend/notes/explainers-chem.js.

The "See it" chemistry tools take only what a model can state reliably (a formula, an equation, the given amounts);
this module does the counting and arithmetic, so notes_core.see_problems can check the data and the page can show it.

    parse("Ca(OH)2")                      -> {'Ca': 1, 'O': 2, 'H': 2}
    parse("CuSO4.5H2O")                   -> hydrates with '.' or '·'
    parse("SO4^2-")                       -> charge kept under the key '+' (-2)
    equation("C3H8 + O2 -> CO2 + H2O")    -> {'reactants': [...], 'products': [...], 'coefficients': [1, 5, 3, 4]}
    molar_mass("C2H5OH")                  -> 46.07 (NCERT Appendix II masses from elements.json; override with masses=)

    python experiments/notes_gen/chem/chem_formula.py        # writes frontend/notes/explainers-chem-data.js
"""

import json
import math
import os
import re
from fractions import Fraction

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
ELEMENTS = os.path.join(ROOT, "frontend", "notes", "data", "elements.json")
OUT_JS = os.path.join(ROOT, "frontend", "notes", "explainers-chem-data.js")

_EL = None


def elements() -> dict:
    """symbol -> {'z', 'mass', 'name', 'config', 'exception'} from the shared element data (NCERT Appendix II masses)."""
    global _EL
    if _EL is None:
        d = json.load(open(ELEMENTS, encoding="utf-8"))
        _EL = {e["symbol"]: {"z": e["z"], "mass": e["atomic_mass"]["value"], "name": e["name"]["value"],
                             "config": e["configuration"]["value"], "exception": bool(e["configuration"].get("exception"))}
               for e in d["elements"]}
    return _EL


STATE = re.compile(r"\((?:s|l|g|aq)\)$")


def split_species(s: str):
    """'2H2O(l)' -> (2, 'H2O', '(l)'); a fraction '7/2O2' -> (Fraction(7, 2), 'O2', '')."""
    s = s.strip()
    st = STATE.search(s)
    state = st.group(0) if st else ""
    if st:
        s = s[:st.start()].strip()
    m = re.match(r"^(\d+(?:/\d+)?)\s*(?=[A-Z(\[e])", s)
    coef = Fraction(m.group(1)) if m else None
    return coef, (s[m.end():] if m else s), state


def parse(formula: str) -> dict:
    """Atom counts of one formula; charge (written ^2-, ^+, ^3+) under '+'. 'e-' or 'e^-' is an electron (charge -1)."""
    f = formula.strip()
    if f in ("e-", "e^-", "e"):
        return {"+": -1}
    charge = 0
    m = re.search(r"\^?(\d*)([+-])$", f)
    if m and (f.endswith("+") or f.endswith("-")):
        charge = (int(m.group(1)) if m.group(1) else 1) * (1 if m.group(2) == "+" else -1)
        f = f[:m.start()]
    counts = {}
    for k, part in enumerate(re.split(r"[.·*]", f)):
        mult = 1
        mm = re.match(r"^(\d+)(?=[A-Z(\[])", part)
        if mm and k > 0:          # the 5 in CuSO4.5H2O
            mult, part = int(mm.group(1)), part[mm.end():]
        for el, n in _parse_group(part).items():
            counts[el] = counts.get(el, 0) + n * mult
    if charge:
        counts["+"] = charge
    if not counts:
        raise ValueError(f"empty formula '{formula}'")
    return counts


def _parse_group(s: str) -> dict:
    stack, i = [{}], 0
    while i < len(s):
        c = s[i]
        if c in "([":
            stack.append({}); i += 1
        elif c in ")]":
            if len(stack) == 1:
                raise ValueError(f"unbalanced bracket in '{s}'")
            g = stack.pop(); i += 1
            m = re.match(r"\d+", s[i:])
            n = int(m.group(0)) if m else 1
            i += m.end() if m else 0
            for el, k in g.items():
                stack[-1][el] = stack[-1].get(el, 0) + k * n
        else:
            m = re.match(r"([A-Z][a-z]?)(\d*)", s[i:])
            if not m:
                raise ValueError(f"cannot read '{s[i:]}' in formula '{s}'")
            el = m.group(1)
            if el not in elements():
                raise ValueError(f"unknown element '{el}' in '{s}'")
            stack[-1][el] = stack[-1].get(el, 0) + (int(m.group(2)) if m.group(2) else 1)
            i += m.end()
    if len(stack) != 1:
        raise ValueError(f"unbalanced bracket in '{s}'")
    return stack[0]


def molar_mass(formula: str, masses: dict | None = None) -> float:
    """masses overrides atomic masses ({"C": 12}) or a whole formula's molar mass ({"NH3": 17.0}), as the book rounds."""
    if masses and formula in masses:
        return float(masses[formula])
    m = dict((k, v["mass"]) for k, v in elements().items())
    m.update(masses or {})
    return sum(m[el] * n for el, n in parse(formula).items() if el != "+")


def _nullspace_one(rows: list, ncols: int):
    """The single positive integer vector x with rows·x = 0, or None when there is none or more than one."""
    A = [[Fraction(v) for v in r] for r in rows]
    piv_cols, r = [], 0
    for c in range(ncols):
        p = next((i for i in range(r, len(A)) if A[i][c] != 0), None)
        if p is None:
            continue
        A[r], A[p] = A[p], A[r]
        A[r] = [v / A[r][c] for v in A[r]]
        for i in range(len(A)):
            if i != r and A[i][c] != 0:
                A[i] = [a - A[i][c] * b for a, b in zip(A[i], A[r])]
        piv_cols.append(c); r += 1
    free = [c for c in range(ncols) if c not in piv_cols]
    if len(free) != 1:
        return None
    x = [Fraction(0)] * ncols
    x[free[0]] = Fraction(1)
    for i, c in enumerate(piv_cols):
        x[c] = -A[i][free[0]]
    lcm = 1
    for v in x:
        lcm = lcm * v.denominator // math.gcd(lcm, v.denominator)
    xi = [int(v * lcm) for v in x]
    if all(v < 0 for v in xi):
        xi = [-v for v in xi]
    if any(v <= 0 for v in xi):
        return None
    g = 0
    for v in xi:
        g = math.gcd(g, v)
    return [v // g for v in xi]


def equation(text: str) -> dict:
    """Parse 'A + B -> C + D' (also →, =, ⟶). Coefficients written in the text must balance; otherwise code finds them.
    Returns reactants/products as [{'formula', 'state', 'atoms'}], the lowest whole-number coefficients, and whether the
    text already had them ('given')."""
    parts = re.split(r"\s*(?:->|→|⟶|=)\s*", text.strip())
    if len(parts) != 2:
        raise ValueError(f"equation needs one arrow: '{text}'")
    sides, given = [], []
    for side in parts:
        lst = []
        for s in re.split(r"\s+\+\s+", side.strip()):
            coef, f, state = split_species(s)
            lst.append({"formula": f, "state": state, "atoms": parse(f)})
            given.append(coef)
        sides.append(lst)
    species = sides[0] + sides[1]
    keys = sorted({k for s in species for k in s["atoms"]})
    rows = [[s["atoms"].get(k, 0) * (1 if j < len(sides[0]) else -1) for j, s in enumerate(species)] for k in keys]
    solved = _nullspace_one(rows, len(species))
    out = {"reactants": sides[0], "products": sides[1], "coefficients": solved, "given": any(c is not None for c in given)}
    if out["given"]:
        g = [c if c is not None else Fraction(1) for c in given]
        bad = [k for k, r in zip(keys, rows) if sum(Fraction(v) * c for v, c in zip(r, g)) != 0]
        if bad:
            raise ValueError(f"'{text}' is not balanced for {', '.join(bad)}")
        out["written"] = g
    if solved is None and not out["given"]:
        raise ValueError(f"'{text}' has no single balanced form; write the coefficients")
    if solved is None:
        out["coefficients"] = [int(c) if c.denominator == 1 else c for c in out["written"]]
    return out


def ratio(eq: dict, a: str, b: str) -> Fraction:
    """Moles of b per mole of a, from the coefficients."""
    sp = [s["formula"] for s in eq["reactants"] + eq["products"]]
    co = eq["coefficients"]
    return Fraction(co[sp.index(b)]) / Fraction(co[sp.index(a)])


def empirical(composition: list, masses: dict | None = None) -> dict:
    """[{'el': 'C', 'percent': 24.27}, ...] -> moles, ratios, the multiplier and the empirical formula (as the page does)."""
    m = dict((k, v["mass"]) for k, v in elements().items())
    m.update(masses or {})
    moles = [c["percent"] / m[c["el"]] for c in composition]
    small = min(moles)
    rat = [x / small for x in moles]
    mult = next((k for k in range(1, 7) if all(abs(r * k - round(r * k)) <= 0.1 for r in rat)), None)
    if mult is None:
        raise ValueError(f"ratios {[round(r, 3) for r in rat]} do not become whole numbers")
    whole = [round(r * mult) for r in rat]
    formula = "".join(c["el"] + (str(n) if n > 1 else "") for c, n in zip(composition, whole))
    return {"moles": moles, "ratios": rat, "multiplier": mult, "whole": whole, "formula": formula,
            "mass": sum(m[c["el"]] * n for c, n in zip(composition, whole))}


def build_js():
    """Compact element data for the page: masses (Appendix II) and the configurations that break the Aufbau order."""
    E = elements()
    by_z = sorted(E.items(), key=lambda kv: kv[1]["z"])
    data = {"symbols": [s for s, _ in by_z], "masses": [v["mass"] for _, v in by_z],
            "names": [v["name"] for _, v in by_z],
            "exceptions": {s: v["config"] for s, v in by_z if v["exception"]}}
    js = ("/* Generated by experiments/notes_gen/chem/chem_formula.py from data/elements.json: do not edit by hand.\n"
          "   Atomic masses are NCERT Class 11 Appendix II; exceptions are configurations that break the Aufbau order. */\n"
          f"window.QXChemData = {json.dumps(data, ensure_ascii=False, separators=(',', ':'))};\n")
    with open(OUT_JS, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(js)
    print(f"wrote {OUT_JS} ({len(js)} chars)")


if __name__ == "__main__":
    build_js()
    for t in ["C3H8 + O2 -> CO2 + H2O", "C2H6 + O2 -> CO2 + H2O", "Fe + H2O -> Fe3O4 + H2", "N2 + H2 -> NH3",
              "KMnO4 + HCl -> KCl + MnCl2 + H2O + Cl2", "MnO4^- + Fe^2+ + H^+ -> Mn^2+ + Fe^3+ + H2O",
              "2H2 + O2 -> 2H2O", "CuSO4.5H2O -> CuSO4 + H2O"]:
        e = equation(t)
        print(t, "->", e["coefficients"])
    print(round(molar_mass("C2H5OH"), 3), round(molar_mass("C6H12O6"), 3))
    print(empirical([{"el": "C", "percent": 24.27}, {"el": "H", "percent": 4.07}, {"el": "Cl", "percent": 71.65}]))
