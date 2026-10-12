"""ERR-PROP: maximum error of a quantity computed as a product of powers (rules PHY-UM-10, PHY-UM-11).

The stem states the relation and the measured values with their uncertainties, and asks for the MAXIMUM (worst-case)
error: that choice of convention is stated because it is a convention. The propagation rule itself (relative errors
add, weighted by the absolute value of the power) is the tested skill and is never stated.

Variants: percent (L2-L3), absolute (L3), dominant (which measurement limits the result, L3: the exponent must
matter, so the item is rejected if the measurement with the largest relative error is also the answer), budget (largest
permissible error in one measurement for a target error in the result, L4) and relative (only percentage errors given,
rule UM-11, L2).
"""
from fractions import Fraction as F

from common import candidate, choose_distractors, assemble_options, problem, num_tex, rel_close, notation_for

# (id, result symbol, result name, relation tex, [(symbol, name, power, unit, lo, hi, step, uncertainty)], situation)
# Values are drawn on the instrument's scale (multiples of `step`) inside a realistic range; uncertainty = one scale step
# unless stated. Constants (pi, g, numbers) are exact.
FORMULAS = [
    ("pendulum_g", "g", "the acceleration due to gravity", r"g = \frac{4\pi^2 l}{T^2}",
     [("l", "length of the pendulum", 1, "cm", 60.0, 120.0, 0.1, 0.1), ("T", "time period", -2, "s", 1.50, 2.20, 0.01, 0.01)],
     "a simple pendulum experiment in the school laboratory"),
    ("sphere_density", r"\rho", "the density of the ball", r"\rho = \frac{6m}{\pi d^3}",
     [("m", "mass of the ball", 1, "g", 20.0, 60.0, 0.1, 0.1), ("d", "diameter of the ball", -3, "cm", 1.80, 2.60, 0.01, 0.01)],
     "finding the density of a steel ball bearing"),
    ("cylinder_density", r"\rho", "the density of the rod", r"\rho = \frac{4m}{\pi d^2 h}",
     [("m", "mass of the rod", 1, "g", 30.0, 90.0, 0.1, 0.1), ("d", "diameter of the rod", -2, "cm", 1.00, 1.60, 0.01, 0.01),
      ("h", "length of the rod", -1, "cm", 8.0, 15.0, 0.1, 0.1)],
     "finding the density of a short brass rod"),
    ("youngs", "Y", "Young's modulus of the wire", r"Y = \frac{4MgL}{\pi d^2 e}",
     [("M", "load", 1, "kg", 2.00, 6.00, 0.01, 0.01), ("L", "length of the wire", 1, "cm", 150.0, 250.0, 0.1, 0.1),
      ("d", "diameter of the wire", -2, "mm", 0.40, 0.90, 0.01, 0.01), ("e", "extension", -1, "mm", 0.80, 1.80, 0.01, 0.01)],
     "a Searle's apparatus experiment on a metal wire"),
    ("kinetic_energy", "K", "the kinetic energy of the trolley", r"K = \tfrac{1}{2}mv^2",
     [("m", "mass of the trolley", 1, "kg", 0.50, 2.00, 0.01, 0.01), ("v", "speed of the trolley", 2, "m/s", 0.50, 1.50, 0.01, 0.02)],
     "a trolley rolling along a track, its speed measured with a light gate"),
    ("centripetal", "F", "the centripetal force", r"F = \frac{mv^2}{r}",
     [("m", "mass of the stopper", 1, "g", 20.0, 60.0, 0.1, 0.1), ("v", "speed of the stopper", 2, "m/s", 1.50, 3.50, 0.01, 0.05),
      ("r", "radius of the circle", -1, "cm", 40.0, 90.0, 0.1, 0.5)],
     "a rubber stopper whirled in a horizontal circle on a string"),
    ("free_fall_g", "g", "the acceleration due to gravity", r"g = \frac{2h}{t^2}",
     [("h", "height of the drop", 1, "cm", 80.0, 200.0, 0.1, 0.1), ("t", "time of fall", -2, "s", 0.40, 0.64, 0.001, 0.001)],
     "a ball released from rest and timed with an electronic timer"),
    ("capillary_tension", r"\sigma", "the surface tension of the liquid", r"\sigma = \frac{r h \rho g}{2}",
     [("r", "radius of the capillary tube", 1, "mm", 0.20, 0.60, 0.01, 0.01), ("h", "height of the liquid column", 1, "cm", 2.00, 6.00, 0.01, 0.01)],
     "measuring capillary rise in a thin glass tube with a travelling microscope (density and g taken as exact)"),
    ("spring_k", "k", "the spring constant", r"k = \frac{4\pi^2 m}{T^2}",
     [("m", "mass hung on the spring", 1, "g", 100.0, 400.0, 1.0, 1.0), ("T", "time period", -2, "s", 0.40, 1.20, 0.01, 0.01)],
     "a mass oscillating on a spring"),
    ("piston_pressure", "p", "the pressure on the piston", r"p = \frac{4F}{\pi d^2}",
     [("F", "force on the piston", 1, "N", 20.0, 80.0, 0.1, 0.1), ("d", "diameter of the piston", -2, "cm", 1.50, 3.00, 0.01, 0.01)],
     "a force applied to a small piston in a syringe"),
    ("string_speed", "v", "the wave speed", r"v = \sqrt{\frac{T}{\mu}}",
     [("T", "tension in the string", F(1, 2), "N", 20.0, 80.0, 0.1, 0.1), ("\\mu", "mass per unit length", F(-1, 2), "g/m", 2.0, 6.0, 0.1, 0.1)],
     "a wave on a stretched string"),
]


# The implied result must be physically plausible: a pendulum that implies g = 7 m/s^2 is a defect even when only the
# percentage error is asked. Values are redrawn until the implied result is in range (units as displayed).
PI = 3.141592653589793
IMPLIED = {"pendulum_g": (lambda v: 4 * PI ** 2 * v["l"] / 100 / v["T"] ** 2, 9.70, 9.90),
           "free_fall_g": (lambda v: 2 * v["h"] / 100 / v["t"] ** 2, 9.60, 10.00),
           "sphere_density": (lambda v: 6 * v["m"] / (PI * v["d"] ** 3), 7.60, 8.00),          # steel, g/cm^3
           "cylinder_density": (lambda v: 4 * v["m"] / (PI * v["d"] ** 2 * v["h"]), 8.30, 8.70),  # brass, g/cm^3
           "youngs": (lambda v: 4 * v["M"] * 9.8 * v["L"] / 100 / (PI * (v["d"] / 1000) ** 2 * v["e"] / 1000), 0.9e11, 2.2e11),
           "capillary_tension": (lambda v: (v["r"] / 1000) * (v["h"] / 100) * 1000 * 9.8 / 2, 0.065, 0.075)}  # water


def plausible(fid, ms):
    if fid not in IMPLIED:
        return True
    fn, lo, hi = IMPLIED[fid]
    z = fn({m["sym"].strip("\\"): float(m["value"]) for m in ms})
    return lo <= z <= hi


def pct(x):
    return 100 * x


def _draw(rng, v):
    sym, name, p, unit, lo, hi, step, unc = v
    n = rng.randint(int(round(lo / step)), int(round(hi / step)))
    val = F(n) * F(str(step))
    return {"sym": sym, "name": name, "p": F(p), "unit": unit, "value": val, "unc": F(str(unc)), "rel": F(str(unc)) / val}


def _qty_tex(m):
    places = len(str(float(m["unc"])).split(".")[1].rstrip("0")) if "." in str(float(m["unc"])) else 0
    fmt = f"{{:.{places}f}}"
    return f"${m['sym']} = ({fmt.format(float(m['value']))} \\pm {fmt.format(float(m['unc']))})\\ \\text{{{m['unit']}}}$"


def _round_pct(x):
    """Percentage errors shown with one decimal place (all options in the same format)."""
    return round(x, 1)


def _pct_tex(v):
    return f"${float(pct(v)):.1f}\\%$"


def generate(rng, variant=None, level=None):
    for _ in range(300):
        f = rng.choice(FORMULAS)
        fid, zsym, zname, rel_tex, vars_, situation = f
        var = variant or rng.choice(["percent", "absolute", "dominant", "budget", "relative"])
        for _ in range(4000):
            ms = [_draw(rng, v) for v in vars_]
            if plausible(fid, ms):
                break
        else:
            continue
        if var == "dominant":
            if len(ms) < 3:
                continue
            for m in ms:  # reading uncertainty can exceed one scale division (parallax, judging an edge)
                m["unc"] = m["unc"] * rng.choice([1, 1, 2, 5])
                m["rel"] = m["unc"] / m["value"]
        lv = {"percent": "L3" if len(ms) >= 3 or any(abs(m["p"]) != 1 for m in ms) else "L2", "absolute": "L3", "dominant": "L3",
              "budget": "L4", "relative": "L2"}[var]
        if level and lv != level:
            continue
        out = _build(rng, f, ms, var, lv)
        if out:
            return out
    return None


def _errors(ms):
    """Relative error of the result under the correct rule and under named wrong rules."""
    terms = [abs(m["p"]) * m["rel"] for m in ms]
    key = sum(terms)
    c = [candidate(sum(m["rel"] for m in ms), "no_powers", "Added the relative errors without multiplying each by its power.", 3),
         candidate(F(str(sum(float(t) ** 2 for t in terms) ** 0.5)), "quadrature", "Combined the errors in quadrature (root-sum-square), which gives a typical, not the maximum, error.", 2),
         candidate(abs(sum(m["p"] * m["rel"] for m in ms)), "signed", "Subtracted the relative errors of quantities in the denominator.", 3),
         candidate(sum(m["p"] ** 2 * m["rel"] for m in ms), "power_squared", "Multiplied each relative error by the square of its power.", 1),
         candidate(max(terms), "largest_only", "Kept only the largest contribution.", 1)]
    if any(m["p"].denominator != 1 for m in ms):
        c.append(candidate(sum(abs(1 / m["p"]) * m["rel"] for m in ms if m["p"]), "inverse_power", "Used the reciprocal of each fractional power (2 instead of 1/2).", 2))
    return key, c


def _build(rng, f, ms, var, lv):
    fid, zsym, zname, rel_tex, vars_, situation = f
    key_rel, cands = _errors(ms)
    facts = [{"slot": "relation", "tex": f"${rel_tex}$", "meaning": "the relation used"}]
    must_state = [{"id": "maximum", "say": "that the MAXIMUM (worst-case) error is wanted", "any_of": ["maximum", "worst", "largest possible", "greatest possible"]}]
    must_not = [{"id": "rule", "say": "how errors combine (that relative errors add, weighted by the powers)",
                 "patterns": [r"\\frac\{\\Delta", r"\\Delta\s*\w+\s*/", r"(relative|fractional|percentage) errors? (are )?add", r"add (the )?(relative|fractional|percentage)",
                              r"sum of (the )?(relative|fractional|percentage)", r"multipl\w+ by (its|the) (power|exponent)", r"times (its|the) power",
                              r"quadrature", r"root.?sum", r"statistical"]}]
    rule = ["PHY-UM-10"]
    if var == "relative":
        rule = ["PHY-UM-11"]
        pcts = [rng.choice([F(1, 2), F(1), F(3, 2), F(2), F(3)]) for _ in ms]
        for m, p in zip(ms, pcts):
            m["rel"] = p / 100
        key_rel, cands = _errors(ms)
        facts += [{"slot": f"e{i + 1}", "tex": f"${m['sym']}$ ({m['name']}) is measured with a maximum error of ${float(pct(m['rel'])):g}\\%$", "meaning": f"error in {m['name']}"} for i, m in enumerate(ms)]
        ask = f"the maximum percentage error in {zname}"
        alts = [f"the value of {zname}", f"the absolute error in {zname}", f"the percentage error in {ms[0]['name']}"]
    else:
        facts += [{"slot": f"m{i + 1}", "tex": _qty_tex(m), "meaning": m["name"]} for i, m in enumerate(ms)]
    same_pct = lambda a, b: abs(_round_pct(float(pct(a))) - _round_pct(float(pct(b)))) < 0.05 or rel_close(float(a), float(b), 0.08)
    if var in ("percent", "relative"):
        ds = choose_distractors(key_rel, [c for c in cands if c["value"] > F(1, 10000)], rng, same=same_pct,
                                require_any={"no_powers", "signed"} if var == "percent" else {"no_powers"}, balance_rank=float)
        if not ds:
            return None
        render = _pct_tex
        opts, ki = assemble_options(render(key_rel), "Correct: relative errors add, each multiplied by the size of its power.", ds, render, rng,
                                    order="sort", sort_key=lambda o: float(o["text"].strip("$").replace("\\%", "")))
        if var == "percent":
            ask = f"the maximum percentage error in {zname}"
            alts = [f"the value of {zname}", f"the absolute error in {zname}", f"the percentage error in {ms[0]['name']}"]
        signature = f"err_prop:{var}:{fid}"
        ans_tex = opts[ki]["text"].strip("$")
    elif var == "absolute":
        PI = 3.141592653589793
        # result in display units, from values in their displayed units
        compute = {"pendulum_g": (lambda v: 4 * PI ** 2 * v["l"] / 100 / v["T"] ** 2, r"\text{m s}^{-2}"),
                   "free_fall_g": (lambda v: 2 * v["h"] / 100 / v["t"] ** 2, r"\text{m s}^{-2}"),
                   "sphere_density": (lambda v: 6 * v["m"] / (PI * v["d"] ** 3), r"\text{g cm}^{-3}"),
                   "cylinder_density": (lambda v: 4 * v["m"] / (PI * v["d"] ** 2 * v["h"]), r"\text{g cm}^{-3}"),
                   "kinetic_energy": (lambda v: 0.5 * v["m"] * v["v"] ** 2, r"\text{J}"),
                   "spring_k": (lambda v: 4 * PI ** 2 * v["m"] / 1000 / v["T"] ** 2, r"\text{N m}^{-1}"),
                   "centripetal": (lambda v: v["m"] / 1000 * v["v"] ** 2 / (v["r"] / 100), r"\text{N}")}
        if fid not in compute:
            return None
        fn, zunit = compute[fid]
        vals = {m["sym"]: float(m["value"]) for m in ms}
        z = fn(vals)
        key_abs = z * float(key_rel)
        cz = [dict(c, value=z * float(c["value"])) for c in cands] + [candidate(float(key_rel), "relative_as_absolute", "Reported the relative error as if it were the absolute error.", 2)]
        ds = choose_distractors(key_abs, [c for c in cz if c["value"] > 0], rng, same=lambda a, b: num_tex(float(a), 2) == num_tex(float(b), 2) or rel_close(float(a), float(b), 0.08),
                                require_any={"no_powers", "signed"}, balance_rank=float)
        if not ds:
            return None
        # options give the absolute error only: a "(value ± error)" layout lets 'pick the consistently rounded one' find the key
        nt = notation_for([key_abs] + [d["value"] for d in ds])
        render = lambda v: f"${num_tex(float(v), 2, force=nt)}\\ {zunit}$"
        opts, ki = assemble_options(render(key_abs), "Correct.", ds, render, rng, order="sort",
                                    sort_key=lambda o: float(o["text"].strip("$").split("\\ ")[0].replace("\\times 10^{", "e").replace("}", "")))
        ask = f"the maximum absolute error in {zname}"
        alts = [f"the maximum percentage error in {zname}", f"the value of {ms[0]['name']}", f"the absolute error in {ms[0]['name']}"]
        signature = f"err_prop:absolute:{fid}"
        ans_tex = opts[ki]["text"].strip("$")
    elif var == "dominant":
        contrib = [abs(m["p"]) * m["rel"] for m in ms]
        k = max(range(len(ms)), key=lambda i: contrib[i])
        naive = max(range(len(ms)), key=lambda i: ms[i]["rel"])
        srt = sorted(contrib, reverse=True)
        if naive == k or srt[0] < 1.25 * srt[1]:
            return None  # the power must decide it, and the winner must be clear
        names = [m["name"] for m in ms]
        opts = [{"text": n.capitalize(), "is_key": i == k, "error_id": None if i == k else ("largest_relative" if i == naive else "other"),
                 "why": ("Correct: its relative error is multiplied by the size of its power." if i == k else
                         "Has the largest relative error, but its power is smaller, so its contribution is smaller." if i == naive else
                         "Its contribution (relative error times power) is smaller.")} for i, n in enumerate(names)]
        if len(opts) == 3:
            opts.append({"text": "All three contribute equally", "is_key": False, "error_id": "equal", "why": "The contributions differ."})
        rng.shuffle(opts)
        ki = next(i for i, o in enumerate(opts) if o["is_key"])
        ask = f"which measurement contributes most to the maximum percentage error in {zname}"
        alts = [f"which measurement has the largest absolute uncertainty", f"the maximum percentage error in {zname}", f"the value of {zname}"]
        signature = f"err_prop:dominant:{fid}"
        ans_tex = names[k]
    else:  # budget
        j = max(range(len(ms)), key=lambda i: (abs(ms[i]["p"]), rng.random()))
        if abs(ms[j]["p"]) < 2 and len(ms) < 3:
            return None
        allowed = rng.choice([F(1, 2), F(1), F(3, 2), F(2)]) / 100  # the answer: largest permissible relative error in ms[j]
        others = sum(abs(m["p"]) * m["rel"] for i, m in enumerate(ms) if i != j)
        target = others + abs(ms[j]["p"]) * allowed
        tgt_pct = float(pct(target))
        if abs(round(tgt_pct, 1) - tgt_pct) > 1e-9:
            # keep the stated target exact at one decimal place
            target = F(str(round(tgt_pct, 1))) / 100
            allowed = (target - others) / abs(ms[j]["p"])
            if allowed <= 0:
                return None
        oth = [m for i, m in enumerate(ms) if i != j]
        facts = [facts[0]] + [{"slot": f"m{i + 1}", "tex": _qty_tex(m), "meaning": m["name"]} for i, m in enumerate(oth)]
        facts.append({"slot": "target", "tex": f"${float(pct(target)):g}\\%$", "meaning": f"the largest acceptable maximum percentage error in {zname}"})
        facts.append({"slot": "unknown", "tex": f"{ms[j]['name']} ${ms[j]['sym']}$", "meaning": "the measurement whose permissible error is asked"})
        cb = [candidate(target - others, "no_divide", "Forgot to divide by the power of this quantity.", 3),
              candidate(target / abs(ms[j]["p"]), "ignore_others", "Ignored the errors in the other measurements.", 2),
              candidate((target - others) * abs(ms[j]["p"]), "multiply", "Multiplied by the power instead of dividing.", 2),
              candidate(target, "whole_budget", "Gave the whole permitted error to this one measurement.", 1),
              candidate(target / len(ms) / abs(ms[j]["p"]), "equal_share", "Shared the permitted error equally among the measurements.", 2)]
        ds = choose_distractors(allowed, [c for c in cb if c["value"] > 0], rng, same=same_pct, require_any={"no_divide"}, balance_rank=float)
        if not ds:
            return None
        render = _pct_tex
        opts, ki = assemble_options(render(allowed), "Correct.", ds, render, rng, order="sort",
                                    sort_key=lambda o: float(o["text"].strip("$").replace("\\%", "")))
        ask = f"the largest permissible percentage error in measuring {ms[j]['name']}"
        alts = [f"the maximum percentage error in {zname}", f"the value of {ms[j]['name']}", f"the percentage error in {oth[0]['name']}"]
        signature = f"err_prop:budget:{fid}:{ms[j]['sym']}"
        rule = ["PHY-UM-10"]
        ans_tex = opts[ki]["text"].strip("$")
    steps = [{"say": "Write the relative error of each measured quantity.", "answer_tex": ",\\ ".join(f"\\Delta {m['sym']}/{m['sym']} = {float(m['rel']):.4g}" for m in ms), "slips": []},
             {"say": "Multiply each by the size of its power and add (maximum error).", "answer_tex": " + ".join(f"{abs(m['p'])}\\times{float(m['rel']):.4g}" for m in ms), "slips": [{"value_tex": f"{float(c['value']):.4g}", "why": c["why"]} for c in cands[:3]]},
             {"say": "Answer.", "answer_tex": ans_tex, "slips": []}]
    brief = {"situation": situation, "audience": "Class 11, NEET/JEE Main",
             "write": "Two or three sentences: the situation, the relation {relation}, the measured values, then the question. Ask for the maximum error in words. Do not explain how errors combine."}
    drivers = {"measured_quantities": len(ms), "max_abs_power": float(max(abs(m["p"]) for m in ms)), "fractional_power": any(m["p"].denominator != 1 for m in ms),
               "inverse": var == "budget", "interpretive": var == "dominant"}
    return problem("err_prop", var, rule, lv, drivers, signature, facts, ask, alts, must_state, must_not, opts, ki, steps, brief,
                   f"For a product of powers, the maximum relative error is the sum of each relative error times the size of its power: here {float(pct(key_rel)):.3g}%.",
                   "Forgetting to multiply each relative error by its power (for example the 2 of a squared quantity).")
