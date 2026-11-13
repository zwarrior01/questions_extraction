"""Solve and check a wordless solution plan (wsp-1).

solve_plan(plan, key=None, manifest=None) -> Result
  Result.errors   precise, numbered problems for the repair loop ({code, where, message, hint})
  Result.warnings things worth a look that do not block
  Result.model    everything the compiler needs (quantities with work values, steps with display trees, answers)

The solving model only chooses quantities, equations and their order. Everything exact happens here: units are
checked on both sides of every equation, values are converted to the working units (SI by default), each equation is
rearranged for its unknown by sympy, numbers are substituted and folded step by step, every equation is checked
again with the final values, and the answers are compared with an answer key when one is given.
"""
import json
import math
import os
import re
import unicodedata
from fractions import Fraction

import sympy as sp

from . import expr as X
from .numfmt import ValueError_, fmt, fmt_exact, parse_value, sig_figs
from .units import Q_, UnitError, convert_value, dims, is_offset, parse_unit, si_unit_str, unit_tex

HERE = os.path.dirname(os.path.abspath(__file__))
SCHEMA = json.load(open(os.path.join(HERE, "schema.json")))


SOFT = {"QUOTE_NOT_FOUND", "MISSING_QUOTE"}       # reported, but checking goes on (one repair round sees everything)


def exact(x):
    """a number -> exact Rational at any scale, or None if it has no short ratio (never use sp.nsimplify on values:
    it returns 0 for anything below ~1e-15, e.g. Planck's constant)"""
    if isinstance(x, sp.Rational):
        return x
    f = float(x)
    if f == 0:
        return sp.Integer(0)
    e = math.floor(math.log10(abs(f)))
    m = Fraction(f / 10.0 ** e).limit_denominator(10 ** 6)
    r = sp.Rational(m.numerator, m.denominator) * sp.Rational(10) ** e
    return r if abs(float(r) - f) <= 1e-12 * abs(f) else None


def exact_or_float(x):
    r = exact(x)
    return r if r is not None else sp.Float(x, 18)


class Result:
    def __init__(self):
        self.errors, self.warnings, self.model = [], [], None

    @property
    def ok(self):
        return not self.errors

    @property
    def blocked(self):
        return any(e["code"] not in SOFT for e in self.errors)

    def err(self, code, where, message, hint=""):
        self.errors.append({"code": code, "where": where, "message": message, "hint": hint})

    def warn(self, code, where, message):
        self.warnings.append({"code": code, "where": where, "message": message})

    def report(self):
        return {"ok": self.ok, "errors": self.errors, "warnings": self.warnings,
                "answers": (self.model or {}).get("answers", {})}


def norm_text(s):
    s = unicodedata.normalize("NFKC", s or "")
    s = s.replace("−", "-").replace("–", "-").replace("×", "x").replace(" ", " ")
    s = re.sub(r"\$|\\,|\\ |\\mathrm\{([^}]*)\}|\\text\{([^}]*)\}", lambda m: m.group(1) or m.group(2) or " ", s)
    return re.sub(r"\s+", " ", s).strip().lower()


_QNUM = re.compile(r"10\s*(?:\^\s*[-−]?\d+|[⁻⁺]?[⁰¹²³⁴⁵⁶⁷⁸⁹]+)"           # a bare power of ten first: '10³ kg'
                   r"|[-+−]?\d[\d,]*(?:\.\d+)?(?:\s*(?:[eE][-+]?\d+|[×x*]\s*10\s*(?:\^\s*\{?[-−]?\d+\}?|[⁻⁺]?[⁰¹²³⁴⁵⁶⁷⁸⁹]+)))?")


UNIT_WORDS = set("""m cm mm km nm um µm μm Å pm g kg mg s ms µs min h hr hour hours N kN Pa kPa MPa J kJ MJ eV keV MeV
cal kcal W kW MW watt watts Hz kHz MHz GHz mol mole moles kmol kmole K °C ℃ % L l mL ml dm cc atm bar mbar dyne dynes erg
V mV kV A mA C µC μC Ω ohm T G Wb F µF μF rad ° deg degree degrees m² m³ cm² cm³ mm² s² s⁻¹ joule joules newton newtons
metre metres meter meters second seconds gram grams kilogram kilograms litre litres liter liters""".split())


def quote_unit(quote, value):
    """the unit printed right after the quantity's own number in its quote: '40g' -> ('g', unit); None if unclear"""
    for m in _QNUM.finditer(quote or ""):
        try:
            v, _, _ = parse_value(m.group(0).replace(",", ""))
        except ValueError_:
            continue
        if not value or abs(float(v) - float(value)) > 1e-9 * abs(float(value)):
            continue
        rest = re.split(r"\d|\s(?:and|for|of|at|in|on|respectively|is|are)\b|[,;()\[\]]", quote[m.end():])[0].strip().rstrip(".:× ")
        words = []
        for w in rest.split():                      # the run of unit words: '10 m below' -> 'm', '0.010 kg mass' -> 'kg'
            if not all(re.sub(r"(\^?[-−]?\d+|[⁻⁺⁰¹²³⁴⁵⁶⁷⁸⁹]+)$", "", b) in UNIT_WORDS for b in w.split("/") if b):
                break
            words.append(w)
        if not words:
            return None
        try:
            return " ".join(words), parse_unit(" ".join(words))
        except UnitError:
            return None
    return None


def find_quote(question, quote):
    """True if quote occurs in the question (whitespace, unicode and simple LaTeX differences ignored)"""
    return norm_text(quote) in norm_text(question)


# ------------------------------------------------------------------ main
def solve_plan(plan, key=None, manifest=None):
    R = Result()
    # 1 - schema
    try:
        import jsonschema
        v = jsonschema.Draft202012Validator(SCHEMA)
        for e in sorted(v.iter_errors(plan), key=lambda e: list(e.path)):
            path = "/".join(str(p) for p in e.path) or "(top)"
            R.err("SCHEMA", path, e.message, "Follow the plan format exactly (see the format in the instructions).")
    except ImportError:
        pass
    if R.errors:
        return R
    question = plan["question"]
    mode = plan.get("unit_mode", "si")
    Q = {}
    # 2 - quantities
    for i, q in enumerate(plan["quantities"]):
        where = f"quantities[{i}] '{q.get('id')}'"
        qid = q["id"]
        if qid in Q:
            R.err("DUPLICATE_ID", where, f"the id '{qid}' is used twice.", "Give every quantity its own id.")
            continue
        if qid in X.RESERVED and not (qid == "pi" and q.get("role") == "constant"):
            R.err("RESERVED_ID", where, f"'{qid}' cannot be a quantity id (it is a function, constant or Python keyword).",
                  "For wavelength use 'lam', for the constant pi just write pi in equations.")
            continue
        role = q["role"]
        if role in ("given", "constant") and "value" not in q:
            R.err("MISSING_VALUE", where, f"a {role} quantity needs a value.", "Add \"value\": \"5.0\" (the number as printed).")
            continue
        if role in ("find", "intermediate") and "value" in q:
            R.err("UNEXPECTED_VALUE", where, f"a {role} quantity must not have a value: the solver calculates it.", "Remove \"value\".")
            continue
        try:
            u = parse_unit(q["unit"])
        except UnitError as e:
            R.err("UNIT", where, str(e))
            continue
        rec = {"id": qid, "symbol": q["symbol"], "unit": q["unit"], "role": role, "u": u, "part": q.get("part"),
               "quote": q.get("quote"), "sig": q.get("sig_figs"), "neg": q.get("allow_negative", False), "known": False}
        if "value" in q:
            try:
                val, sig, vtex = parse_value(q["value"])
            except ValueError_ as e:
                R.err("VALUE", where, str(e))
                continue
            rec.update(given_value=val, given_sig=sig, given_tex=vtex, known=True)
        if q.get("quote"):
            if not find_quote(question, q["quote"]):
                R.err("QUOTE_NOT_FOUND", where, f"the quote '{q['quote']}' is not in the question text.",
                      "A quote must be copied exactly from the question (the number with its unit, e.g. '5.0 cm'), or left out for constants not printed in the question.")
            elif rec["known"]:
                printed = quote_unit(q["quote"], rec["given_value"])
                if printed and dims(printed[1]) == dims(u) and (is_offset(printed[0]) != is_offset(q["unit"]) or
                                                                 abs((1 * printed[1]).to(u).magnitude - 1) > 1e-9):
                    if q.get("misprint"):
                        R.warn("BOOK_MISPRINT", where, f"printed '{q['quote']}' is used as '{q['unit']}': {q['misprint']}")
                    else:
                        R.err("QUOTE_UNIT", where, f"the question prints this value in {printed[0]} ('{q['quote']}'), but the quantity's unit is '{q['unit']}'.",
                              "Keep the value and its unit exactly as printed: the program converts units. (If the book's unit is a misprint, add \"misprint\": \"<what is wrong>\" to the quantity: a human decides.)")
        elif role == "given":
            R.err("MISSING_QUOTE", where, "a given quantity needs the quote: the exact text in the question where it is given.",
                  "Example: \"quote\": \"5.0 cm\".")
        if q.get("work_unit"):
            try:
                wu = parse_unit(q["work_unit"])
                if dims(wu) != dims(u):
                    R.err("UNIT", where, f"work_unit '{q['work_unit']}' does not match the unit '{q['unit']}'.")
                rec["work_unit"] = q["work_unit"]
            except UnitError as e:
                R.err("UNIT", where, str(e))
        Q[qid] = rec
    if R.blocked:
        return R
    finds = [q for q in Q.values() if q["role"] == "find"]
    if not finds:
        R.err("NO_FIND", "quantities", "no quantity has role 'find'.", "Mark the quantity the question asks for with \"role\": \"find\".")
        return R

    # 3 - working units
    if mode == "as_given":
        by_dim = {}
        for q in Q.values():
            if q["role"] in ("given", "constant") and dims(q["u"]):
                by_dim.setdefault(str(dims(q["u"])), set()).add(q["unit"].strip())
        for d, us in by_dim.items():
            if len(us) > 1:
                R.err("MIXED_UNITS", "unit_mode", f"unit_mode 'as_given' needs one unit per kind of quantity, but {d} appears as {sorted(us)}.",
                      "Use \"unit_mode\": \"si\" (the solver converts everything), or give these quantities the same unit.")
        if R.blocked:
            return R
    for q in Q.values():
        if "work_unit" in q:
            wu = q["work_unit"]
        elif mode == "si":
            wu = si_unit_str(q["u"], q["unit"])
            if not dims(q["u"]) and ("degree" in str(q["u"]) or q["unit"].strip() in ("°", "deg", "degree", "degrees")):   # an angle, not °C
                wu = "rad"
        else:
            same = [p for p in Q.values() if p["role"] in ("given", "constant") and dims(p["u"]) == dims(q["u"]) and dims(q["u"])]
            wu = same[0]["unit"] if same else q["unit"]
        q["work"] = wu
        q["wu"] = parse_unit(wu)
        if q["known"]:
            conv = None
            if q["unit"].strip() != wu.strip() and not (wu == "rad"):
                try:
                    if is_offset(q["unit"]):
                        wv = sp.Rational(str(round(convert_value(q["given_value"], q["unit"], wu), 10)))
                        badge = r"+273.15"
                    else:
                        f = (1 * q["u"]).to(q["wu"]).magnitude
                        f_exact = exact_or_float(f)
                        wv = q["given_value"] * f_exact
                        badge = factor_badge(f_exact)
                except Exception as e:
                    R.err("CONVERT", f"quantity '{q['id']}'", f"cannot convert {q['unit']} to {wu}: {e}")
                    continue
                if wv == q["given_value"] and badge in (r"\times1", ""):
                    conv = None
                else:
                    conv = {"badge": badge, "tex": fmt(wv, q["given_sig"], keep_zeros=True), "unit": wu}
                q["work_value"] = wv
            else:
                q["work_value"] = q["given_value"] if wu != "rad" else sp.Float(convert_value(q["given_value"], q["unit"], "rad"), 18)
            q["work_tex"] = conv["tex"] if conv else (q["given_tex"] + (r"^{\circ}" if wu == "rad" else ""))
            q["conv"] = conv
    if R.blocked:
        return R

    # 4 - steps
    syms = {qid: sp.Symbol(qid, real=True) for qid in Q}
    names = {s: qid for qid, s in syms.items()}
    ids = set(Q)
    known = {qid for qid, q in Q.items() if q["known"]}
    units = {qid: q["wu"] for qid, q in Q.items()}
    solved, steps = set(), []
    counter = [0]
    for i, st in enumerate(plan["steps"]):
        where = f"steps[{i}] ({st['find']})"
        f = st["find"]
        if f not in Q:
            R.err("UNKNOWN_FIND", where, f"'{f}' is not a declared quantity.", "Every step's find must be a quantity id.")
            continue
        if Q[f]["role"] not in ("find", "intermediate"):
            R.err("FIND_ROLE", where, f"'{f}' has role '{Q[f]['role']}'; a step can only find a quantity with role 'find' or 'intermediate'.")
            continue
        if f in solved:
            R.err("SOLVED_TWICE", where, f"'{f}' is already found in an earlier step.", "Find each quantity in exactly one step.")
            continue
        try:
            L, Rn = X.parse_equation(st["equation"], ids, where)
        except X.EqError as e:
            R.err(e.code, where, e.message, e.hint)
            continue
        used = set()
        _collect(L, used); _collect(Rn, used)
        if f not in used:
            R.err("FIND_NOT_IN_EQUATION", where, f"the equation '{st['equation']}' does not contain '{f}'.", "The equation of a step must contain the quantity it finds.")
            continue
        missing = sorted(u for u in used if u != f and u not in known)
        if missing:
            later = [m for m in missing if any(s2["find"] == m for s2 in plan["steps"][i + 1:])]
            R.err("NOT_KNOWN_YET", where, f"the equation uses {', '.join(missing)}, which {'is' if len(missing) == 1 else 'are'} not known at this step.",
                  ("Move the step that finds " + ", ".join(later) + " before this one." if later else
                   "Each step may contain only ONE unknown (its find). Declare the missing values as given/constant, or add steps that find them first."))
            continue
        tt = _temp_twice(L, Q) or _temp_twice(Rn, Q)
        if tt:
            R.err("TEMP_TWICE", where, f"'{st['equation']}' adds 273 to '{tt}', but '{tt}' is given in °C and the program already works it in kelvin.",
                  "Use the temperature on its own. Never convert units yourself (no + 273, × 1000, ÷ 100 in equations).")
            continue
        # units: both sides must match
        try:
            ul, ur = X.unit_of(L, units, Q_, where), X.unit_of(Rn, units, Q_, where)
        except X.EqError as e:
            R.err(e.code, where, e.message, e.hint)
            continue
        if ul.dimensionality != ur.dimensionality:
            heat = "[heat]" in str(ul.dimensionality) + str(ur.dimensionality)
            R.err("UNITS_EQUATION", where, f"the two sides of '{st['equation']}' have different units: left {X.pretty(ul)}, right {X.pretty(ur)}.",
                  "Calories become joules only through the mechanical equivalent J (e.g. 4.2 J cal^-1): declare it (given if the "
                  "question prints it, else constant) and multiply by it." if heat else
                  "The equation is wrong or a quantity has the wrong unit. Check powers, missing factors and each quantity's unit.")
            continue
        fac = X.scale(ur, ul, Q_)
        if abs(fac - 1) > 1e-9:
            wus = ", ".join(f"{k} in {Q[k]['work'] or 'no unit'}" for k in sorted(_ids(L) | _ids(Rn)))
            R.err("UNITS_SCALE", where, f"the two sides of '{st['equation']}' are the same kind of quantity, but with the working units "
                  f"({wus}) the right side comes out in units {fac:g} times the left side's, so the numbers would be wrong.", X.SCALE_HINT)
            continue
        # rearrange
        direct = None
        if L.kind == "sym" and L.var == f and f not in _ids(Rn):
            direct = Rn
        elif Rn.kind == "sym" and Rn.var == f and f not in _ids(L):
            direct = L
        eq = sp.Eq(X.to_sympy(L, syms), X.to_sympy(Rn, syms))
        subs = {syms[k]: Q[k]["work_value"] for k in known}
        try:
            sols = sp.solve(eq, syms[f])
        except Exception as e:
            R.err("NOT_SOLVABLE", where, f"sympy could not solve '{st['equation']}' for {f} ({type(e).__name__}).",
                  "Write the equation more simply, or split it into two steps.")
            continue
        cands = []
        for s in sols:
            try:
                val = sp.N(s.subs(subs), 30)
            except Exception:
                continue
            if val.is_real is False or (val.is_real is None and abs(sp.im(val)) > 1e-12 * (abs(sp.re(val)) + 1e-300)):
                continue
            val = sp.re(val)
            cands.append((s, val))
        if not cands:
            R.err("NO_REAL_ANSWER", where, f"'{st['equation']}' has no real solution for {f} with the given values.",
                  "Check the equation and the values (signs, units, a square root of a negative number).")
            continue
        if not Q[f]["neg"]:
            pos = [c for c in cands if c[1] > 0]
            if not pos:
                R.err("NEGATIVE_ANSWER", where, f"{f} comes out negative or zero ({fmt(cands[0][1], 4)}).",
                      "Check signs in the equation; if a negative value is correct, set \"allow_negative\": true for this quantity.")
                continue
            cands = pos
        if len(cands) > 1:
            if st.get("root") in ("larger", "smaller"):
                cands.sort(key=lambda c: float(c[1]))
                cands = [cands[-1] if st["root"] == "larger" else cands[0]]
            else:
                R.err("TWO_ANSWERS", where, f"'{st['equation']}' gives two valid values for {f}: {', '.join(fmt(c[1], 4) for c in cands)}.",
                      "Add \"root\": \"larger\" or \"smaller\" to this step to choose one.")
                continue
        sol, val = cands[0]
        exact_v = sol.subs(subs) if all(getattr(Q[k]["work_value"], "is_Rational", False) for k in known if syms[k] in sol.free_symbols) and not sol.has(sp.pi, sp.log, sp.exp, sp.sin, sp.cos, sp.tan) else None
        work_val = exact_v if exact_v is not None and exact_v.is_Rational else sp.Float(val, 18)
        # display trees
        node = direct.copy() if direct is not None else X.from_sympy(sol, names)
        vals = {k: (Q[k]["work_value"], Q[k]["work_tex"] if Q[k]["role"] in ("given", "constant") else Q[k]["sub_tex"]) for k in known}
        sub = X.substitute(node, vals)
        try:
            trees = X.fold_all(sub, counter)
        except X.EqError as e:
            R.err(e.code, where, e.message)
            continue
        last = trees[-1].value
        if not X_same(last, work_val):
            R.err("INTERNAL_CHECK", where, f"step calculation {float(last):.6g} differs from the solved value {float(work_val):.6g}.", "")
        uses = sorted(k for k in _ids(node) if k in known)
        Q[f]["work_value"] = work_val
        Q[f]["from_given"] = set().union(*[Q[k].get("from_given", {k} if Q[k]["role"] == "given" else set()) for k in uses])
        sig = (Q[f]["sig"] or default_sig(Q, Q[f]["from_given"])) if Q[f]["role"] == "find" else 4
        Q[f]["ans_sig"] = sig
        t, rounded = answer_tex(work_val, sig, force=bool(Q[f]["sig"]))
        Q[f]["ans_work_tex"] = t
        Q[f]["ans_rounded"] = rounded
        # later lines substitute it with at least 3 figures, so their arithmetic can be redone from what is shown
        # (an answer forced to 1 figure, F = 2e-11, would otherwise make 2e-11 / 3.1e-10 'equal' 0.066)
        Q[f]["sub_tex"] = t if sig >= 3 else answer_tex(work_val, 4)[0]
        Q[f]["known"] = True
        known.add(f); solved.add(f)
        form = "direct" if direct is Rn else ("flip" if direct is L else "solve")      # how the working line is reached
        steps.append({"find": f, "equation": st["equation"], "L": L, "R": Rn, "form": form, "node": node, "trees": trees, "uses": uses,
                      "value": work_val, "tex": t, "rounded": rounded, "sympy": sol})
    if R.blocked:
        return R
    for q in Q.values():
        if q["role"] == "find" and q["id"] not in solved:
            R.err("FIND_NOT_SOLVED", f"quantity '{q['id']}'", f"no step finds '{q['id']}'.", "Add a step whose find is this quantity.")
        if q["role"] == "intermediate" and q["id"] not in solved:
            R.err("INTERMEDIATE_NOT_SOLVED", f"quantity '{q['id']}'", f"'{q['id']}' is an intermediate but no step finds it.", "Remove it or add a step.")
    used_all = set()
    for s in steps:
        _collect(s["L"], used_all); _collect(s["R"], used_all)
    for q in Q.values():
        if q["role"] == "given" and q["id"] not in used_all:
            R.warn("UNUSED_GIVEN", f"quantity '{q['id']}'", f"the given '{q['id']}' is not used in any equation.")
    if R.blocked:
        return R

    # 5 - final checks: every equation holds with the final values
    allsubs = {syms[k]: Q[k]["work_value"] for k in Q}
    for i, s in enumerate(steps):
        l = sp.N(X.to_sympy(s["L"], syms).subs(allsubs), 25)
        r = sp.N(X.to_sympy(s["R"], syms).subs(allsubs), 25)
        if abs(l - r) > 1e-9 * max(abs(l), abs(r), sp.Float(1e-300)):
            R.err("BACK_SUBSTITUTION", f"steps[{i}]", f"with the final values the equation '{s['equation']}' does not hold ({float(l):.6g} vs {float(r):.6g}).")
    # answers in the declared units
    answers = {}
    for q in Q.values():
        if q["role"] != "find":
            continue
        v = q["work_value"]
        angle = q["work"] == "rad" and q["unit"].strip() not in ("rad", "radian", "radians", "")   # an angle asked in degrees
        f = exact_or_float((1 * q["wu"]).to(q["u"]).magnitude) if (dims(q["u"]) or angle) and not is_offset(q["unit"]) else None
        if q["unit"].strip() != q["work"].strip() and (dims(q["u"]) or angle) and f != 1:       # 'N/m' vs 'N m^-1': no line
            vd = convert_value(v, q["work"], q["unit"]) if is_offset(q["unit"]) else v * f
            t, rd = answer_tex(vd, q["ans_sig"], force=bool(q["sig"]))
            q["ans_conv"] = {"badge": factor_badge(f), "tex": t, "unit": q["unit"], "value": vd, "rounded": rd}
        else:
            vd, t, rd = v, q["ans_work_tex"], q["ans_rounded"]
        answers[q["id"]] = {"value": float(vd), "unit": q["unit"], "tex": t, "part": q["part"], "symbol": q["symbol"]}
    # 6 - answer key: every expected answer must equal some find of the same kind (the plan names its own ids)
    if key:
        for k in key:
            if "option" in k:
                continue
            cands = [k] + list(k.get("alt", []))
            hit = False
            for c in cands:
                try:
                    ku = parse_unit(c.get("unit", ""))
                except UnitError:
                    continue
                for a in answers.values():
                    au = Q_(1, parse_unit(a["unit"]) if a["unit"] else "")
                    if dims(ku) != au.dimensionality:
                        continue
                    want = float(convert_value(sp.Float(c["value"]), c.get("unit", ""), a["unit"])) if c.get("unit") else float(c["value"])
                    if abs(a["value"] - want) <= k.get("rel_tol", 0.02) * abs(want):
                        hit = True
            if not hit:
                R.err("KEY_MISMATCH", f"answer {k.get('label', '')}", f"no answer of the plan matches the expected answer for '{k.get('label', '?')}'.",
                      "Recheck the equations used, every quantity's value and unit, and that this part of the question has a find quantity.")
    # 7 - options
    chosen = None
    if plan.get("options"):
        aid = plan.get("answer_for_options") or (finds[-1]["id"])
        if aid not in answers:
            R.err("OPTIONS_ANSWER", "answer_for_options", f"'{aid}' is not a find quantity.")
        else:
            a = answers[aid]
            best = None
            for o in plan["options"]:
                try:
                    ov = parse_option(o["value"])
                except ValueError_ as e:
                    R.err("OPTION_VALUE", f"option {o['label']}", str(e))
                    continue
                ou = o.get("unit", a["unit"])
                try:
                    ov_in = float(convert_value(ov, ou, a["unit"])) if ou != a["unit"] else float(ov)
                except Exception:
                    R.err("OPTION_UNIT", f"option {o['label']}", f"the option's unit '{ou}' does not match the answer's unit '{a['unit']}'.")
                    continue
                d = abs(ov_in - a["value"]) / max(abs(a["value"]), 1e-300)
                if best is None or d < best[0]:
                    best = (d, o["label"])
            if best and best[0] <= 0.03:
                chosen = best[1]
            elif best:
                R.err("OPTION_NO_MATCH", "options", f"the answer {a['value']:.4g} {a['unit']} matches no option (closest is ({best[1]}), {best[0] * 100:.0f} % away).",
                      "Recheck the equations; or the option values and their units.")
    if key and chosen is not None:
        for k in key:
            if "option" in k and k["option"] != chosen:
                R.err("KEY_MISMATCH", "options", f"the answer picks option ({chosen}), not the expected option.",
                      "Recheck the equations (which quantity is divided by which) and the option values.")
    # 8 - figure
    fig = plan.get("figure")
    if fig and manifest is not None:
        tools = manifest.get("tools", {})
        if fig["tool"] not in tools:
            R.err("FIGURE_TOOL", "figure.tool", f"there is no figure tool '{fig['tool']}'.", f"Use one of: {', '.join(sorted(tools))}, or \"figure\": null.")
        else:
            slots = tools[fig["tool"]]["slots"]
            seen = set()
            for slot, qid in fig["bind"].items():
                if slot not in slots:
                    R.err("FIGURE_SLOT", f"figure.bind.{slot}", f"the tool {fig['tool']} has no slot '{slot}'.", f"Its slots: {', '.join(slots)}.")
                    continue
                if qid not in Q:
                    R.err("FIGURE_BIND", f"figure.bind.{slot}", f"'{qid}' is not a quantity id.")
                    continue
                if qid in seen:
                    R.err("FIGURE_BIND", f"figure.bind.{slot}", f"'{qid}' is bound to two slots.")
                seen.add(qid)
                alt = slots[slot].get("alt_of")
                if alt and alt in fig["bind"]:
                    R.err("FIGURE_ALT", f"figure.bind.{slot}", f"slots '{slot}' and '{alt}' are alternatives (the same part drawn two ways): bind only one.",
                          f"Keep the one the question gives ('{alt}' or '{slot}').")
                su = parse_unit(slots[slot]["unit"])
                if dims(su) != dims(Q[qid]["u"]):
                    R.err("FIGURE_UNITS", f"figure.bind.{slot}", f"slot '{slot}' shows a {slots[slot]['label']} ({slots[slot]['unit']}), but '{qid}' is in {Q[qid]['unit'] or 'no units'}.",
                          "Bind each slot to a quantity of the same kind, or leave the slot out.")
            _figure_rules(R, Q, fig, tools[fig["tool"]])
    # 9 - names and links: which law each equation is, and which step fills which unknown (the plan map)
    try:
        from .laws import name_steps
        name_steps(steps, Q, syms, plan, R)
    except Exception as e:                      # naming is never worth losing a solution: the cards stay unnamed
        for s in steps:
            s.setdefault("law", None)
        R.warn("LAW_MATCH", "steps", f"law matching failed ({type(e).__name__}: {e})")
    R.model = {"plan": plan, "Q": Q, "steps": steps, "answers": answers, "chosen": chosen, "mode": mode}
    return R


# ------------------------------------------------------------------ helpers
def _si(q):
    """a known quantity's value in SI base units (for comparing two slots of the same kind)"""
    v = q.get("work_value")
    return None if v is None else float(Q_(float(v), q["wu"]).to_base_units().magnitude)


def _figure_rules(R, Q, fig, tool):
    """the same figure whichever model wrote the plan: each slot is a fixed part of the drawing (sizes are checked),
    and every slot that one of the plan's quantities fills is filled (or skipped on purpose)"""
    slots, bind, skip = tool["slots"], fig["bind"], set(fig.get("skip", []))
    for a, rel, b in tool.get("order", []):
        if a in bind and b in bind and bind[a] in Q and bind[b] in Q:
            va, vb = _si(Q[bind[a]]), _si(Q[bind[b]])
            if va is not None and vb is not None and not va > vb:
                R.err("FIGURE_ORDER", f"figure.bind", f"slot '{a}' ({slots[a]['label']}) must be larger than slot '{b}' ({slots[b]['label']}), "
                      f"but '{bind[a]}' is {fmt(va, 3)} and '{bind[b]}' is {fmt(vb, 3)} (SI).",
                      "Each slot is a fixed part of the drawing: put each quantity on the part it belongs to (swap these two).")
    for s in skip - set(slots):
        R.err("FIGURE_SLOT", "figure.skip", f"the tool has no slot '{s}' to skip.", f"Its slots: {', '.join(slots)}.")
    shown = set(bind.values())
    for slot, meta in slots.items():
        if slot in bind or slot in skip or meta.get("alt_of") in bind or any(m.get("alt_of") == slot and s in bind for s, m in slots.items()):
            continue
        su = dims(parse_unit(meta["unit"]))
        cands = [k for k, q in Q.items() if k not in shown and dims(q["u"]) == su and (su or q["role"] != "constant")]
        if cands:
            R.err("UNBOUND_SLOT", f"figure.bind.{slot}", f"slot '{slot}' ({meta['label']}, {meta['unit'] or 'no unit'}) is empty, but "
                  f"{', '.join(repr(c) for c in cands)} of the same kind is shown nowhere in the figure.",
                  f"Bind '{slot}' if one of them is that quantity; if none is, add \"{slot}\" to \"skip\" in figure.")


def _temp_twice(n, Q):
    """a °C temperature plus 273 (the program already works °C in kelvin): the name of that temperature, or None"""
    if n.kind == "add":
        terms = [x for _, x in n.value]
        hot = [x.var for x in terms if x.kind == "sym" and is_offset(Q[x.var]["unit"])]
        k273 = [x for x in terms if (x.kind == "num" and x.value is not None and abs(float(x.value) - 273.15) < 0.2)
                or (x.kind == "sym" and Q[x.var].get("given_value") is not None and abs(float(Q[x.var]["given_value"]) - 273.15) < 0.2)]
        if hot and k273:
            return hot[0]
    for a in n.args:
        t = _temp_twice(a, Q)
        if t:
            return t
    return None


def _collect(n, acc):
    if n.kind == "sym":
        acc.add(n.var)
    for a in n.args:
        _collect(a, acc)


def _ids(n):
    s = set()
    _collect(n, s)
    return s


def X_same(a, b):
    a, b = float(sp.N(a, 20)), float(sp.N(b, 20))
    return abs(a - b) <= 1e-9 * max(abs(a), abs(b), 1e-300)


def factor_badge(f):
    """conversion factor -> badge LaTeX: x10^k, ÷3.6, x1000, x 5/18 ..."""
    fl = float(f)
    if fl <= 0:
        return r"\times" + fmt(fl, 4)
    import math
    k = math.log10(fl)
    if abs(k - round(k)) < 1e-9:
        k = int(round(k))
        return r"\times10^{%d}" % k if k not in (0,) else ""
    inv = 1 / fl
    if abs(inv - round(inv)) < 1e-9 and round(inv) < 10000:
        return r"\div %d" % round(inv)
    if abs(inv * 10 - round(inv * 10)) < 1e-9:
        return r"\div %s" % fmt(inv, 3)
    if abs(fl - round(fl)) < 1e-9:
        return r"\times %d" % round(fl)
    return r"\times " + fmt(fl, 4)


def default_sig(Q, uses):
    """answer significant figures: the fewest among the given values used, directly or through intermediates, kept
    between 3 and 4 (book data like '10 m s^-2' or '1000 m' count as 1 figure, yet NCERT answers keep 3)"""
    sigs = [Q[k]["given_sig"] for k in uses if Q[k].get("given_sig") and Q[k]["role"] == "given"]
    if not sigs:
        return 3
    return max(3, min(4, min(sigs)))


def answer_tex(v, sig, force=False):
    """(LaTeX, rounded?) of an answer: exact integers and short decimals as they are, else sig figs.
    force: the plan asked for these significant figures explicitly"""
    if getattr(v, "is_Rational", False) and not force:
        t, r = fmt_exact(v, sig)
        if not r and "tfrac" not in t:          # answers read as decimals (0.67 cm), fractions stay in the working
            digits = len(t.replace("-", "").replace(".", "").lstrip("0"))
            if digits <= max(sig, 4):
                return t, False
    t = fmt(float(v), sig, keep_zeros=force)      # asked for 2 figures: 0.80, not 0.8
    return t, not X_same(tex_to_float(t), v)


def tex_to_float(t):
    """'1.87\\times10^{5}' -> 187000.0 (the numbers fmt() writes)"""
    m = re.match(r"^(-?[\d.]+)(?:\\times10\^\{(-?\d+)\})?$", t)
    if not m:
        return float("nan")
    return float(m.group(1)) * 10 ** int(m.group(2) or 0)


def parse_option(v):
    """an option's value: a number ('2.25', '1.5e3'), a ratio ('9:4', 'sqrt(3):sqrt(2)', '√3:√2') or a simple expression"""
    if isinstance(v, (int, float)):
        return sp.Rational(str(v))
    t = str(v).strip().replace("√", "sqrt").replace("×", "*").replace("−", "-").replace("^", "**")
    t = re.sub(r"sqrt\s*(\d+(?:\.\d+)?)", r"sqrt(\1)", t)
    try:
        return parse_value(t)[0]
    except ValueError_:
        pass
    parts = t.split(":")
    if len(parts) > 2 or not re.match(r"^[\d\s.()*/+\-sqrt:e]+$", t):
        raise ValueError_(f"cannot read the option value '{v}'. Write a number ('2.25'), a ratio ('9:4') or sqrt(3):sqrt(2).")
    try:
        vals = [sp.sympify(p_, locals={"sqrt": sp.sqrt}) for p_ in parts]
    except Exception:
        raise ValueError_(f"cannot read the option value '{v}'.")
    return vals[0] / vals[1] if len(vals) == 2 else vals[0]
