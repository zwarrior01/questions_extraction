"""ABS-UNC: maximum error of a sum or difference of measurements (rule PHY-UM-09).

The stem asks for the maximum error and never says how errors combine. Variants: abs (result and its maximum
absolute error, L2; a subtraction is always present, so the misconception 'subtract errors when subtracting' is
live), multiplier (a doubled or halved combination such as a perimeter or a wall thickness, L3) and pct_difference
(the percentage error of a small difference of two large readings, L3: the insight that a difference magnifies
relative error).
"""
from fractions import Fraction as F

from common import candidate, choose_distractors, assemble_options, problem, rel_close

# (id, result name, result symbol, combination [(coefficient, symbol, name)], unit, instrument step, ranges, situation)
SETUPS = [
    ("liquid_mass", "mass of the liquid", "m", [(1, "m_2", "mass of the beaker with the liquid"), (-1, "m_1", "mass of the empty beaker")], "g", "0.1", [(150, 300), (60, 140)],
     "finding the mass of some oil by weighing a beaker before and after filling it"),
    ("extension", "extension of the spring", "x", [(1, "l_2", "length of the loaded spring"), (-1, "l_1", "length of the unloaded spring")], "cm", "0.1", [(25, 40), (12, 24)],
     "measuring how far a spring stretches when a load is hung on it"),
    ("time_interval", "time taken", "t", [(1, "t_2", "stopwatch reading at the finish"), (-1, "t_1", "stopwatch reading at the start")], "s", "0.1", [(40, 90), (5, 30)],
     "timing a toy car between two marks with a running stopwatch"),
    ("temp_rise", "temperature rise", r"\Delta\theta", [(1, r"\theta_2", "final temperature"), (-1, r"\theta_1", "initial temperature")], r"^\circ\text{C}", "0.5", [(50, 80), (20, 35)],
     "heating water in a calorimeter and reading a thermometer before and after"),
    ("joined_rods", "length of the joined rod", "L", [(1, "a", "length of the first rod"), (1, "b", "length of the second rod"), (-1, "c", "length of the overlap")], "cm", "0.1", [(30, 60), (20, 50), (2, 6)],
     "two rods clamped side by side with an overlap to make one long rod"),
    ("perimeter", "perimeter of the sheet", "P", [(2, "l", "length of the sheet"), (2, "b", "breadth of the sheet")], "cm", "0.1", [(20, 40), (10, 25)],
     "finding the perimeter of a rectangular sheet of card"),
    ("wall_thickness", "wall thickness of the pipe", "w", [(F(1, 2), "D", "outer diameter"), (F(-1, 2), "d", "inner diameter")], "cm", "0.01", [(2.5, 4.0), (1.5, 2.4)],
     "finding the wall thickness of a metal pipe with a vernier calliper"),
]


def _fmt(x, step):
    places = len(step.split(".")[1]) if "." in step else 0
    return f"{float(x):.{places}f}"


def generate(rng, variant=None, level=None):
    for _ in range(300):
        st = rng.choice(SETUPS)
        sid, rname, rsym, comb, unit, step, ranges, situation = st
        var = variant or rng.choice(["abs", "multiplier", "pct_difference"])
        if var == "abs" and (any(abs(c) != 1 for c, _, _ in comb) or all(c > 0 for c, _, _ in comb)):
            continue
        if var == "multiplier" and all(abs(c) == 1 for c, _, _ in comb):
            continue
        if var == "pct_difference" and (len(comb) != 2 or comb[1][0] > 0 or abs(comb[0][0]) != 1):
            continue
        lv = {"abs": "L2", "multiplier": "L3", "pct_difference": "L3"}[var]
        if level and lv != level:
            continue
        stp = F(step)
        vals = []
        for lo, hi in ranges:
            vals.append(F(rng.randint(int(F(str(lo)) / stp), int(F(str(hi)) / stp))) * stp)
        if var == "pct_difference":  # a small difference of two large readings
            vals[1] = vals[0] - stp * rng.randint(8, 30)
        u = stp * rng.choice([1, 1, 2])
        unc = [u for _ in vals]  # one instrument, one reading uncertainty
        z = sum(F(c) * v for (c, _, _), v in zip(comb, vals))
        if z <= 0:
            continue
        out = _build(rng, st, vals, unc, z, var, lv)
        if out:
            return out
    return None


def _build(rng, st, vals, unc, z, var, lv):
    sid, rname, rsym, comb, unit, step, ranges, situation = st
    key = sum(abs(F(c)) * u for (c, _, _), u in zip(comb, unc))
    signed = abs(sum(F(c) * u for (c, _, _), u in zip(comb, unc)))
    cands = [candidate(signed, "subtract", "Subtracted the error of the reading that is subtracted.", 3),
             candidate(F(str(sum(float(abs(F(c)) * u) ** 2 for (c, _, _), u in zip(comb, unc)) ** 0.5)), "quadrature", "Combined the errors in quadrature, which gives a typical rather than the maximum error.", 1),
             candidate(sum(unc), "ignore_coeff", "Added the errors but ignored the factor multiplying the readings.", 2),
             candidate(max(unc), "largest_only", "Took only the largest single error.", 1),
             candidate(sum(unc) / len(unc), "average", "Averaged the errors.", 1),
             candidate(sum(abs(F(c)) for c, _, _ in comb) * max(unc), "all_largest", "Gave every reading the largest of the stated errors.", 1),
             candidate(2 * key, "full_range", "Gave the full spread between the largest and smallest possible results instead of the \u00b1 error.", 2)]
    facts = [{"slot": f"r{i + 1}", "tex": f"${s} = ({_fmt(v, step)} \\pm {_fmt(u, step)})\\ \\text{{{unit}}}$" if "^" not in unit else f"${s} = ({_fmt(v, step)} \\pm {_fmt(u, step)})\\ {unit}$",
              "meaning": name} for i, ((c, s, name), v, u) in enumerate(zip(comb, vals, unc))]
    expr = " ".join(("+ " if F(c) > 0 and i else "- " if F(c) < 0 else "") + ("" if abs(F(c)) == 1 else f"\\tfrac{{{abs(F(c)).numerator}}}{{{abs(F(c)).denominator}}}" if F(c).denominator != 1 else f"{abs(F(c))}") + s
                    for i, (c, s, _) in enumerate(comb))
    facts.append({"slot": "relation", "tex": f"${rsym} = {expr}$", "meaning": "how the result is formed"})
    unit_tex = f"\\ \\text{{{unit}}}" if "^" not in unit else f"\\ {unit}"
    require = {"subtract"} if var in ("abs",) else {"ignore_coeff", "subtract"}
    if var in ("abs", "multiplier"):
        ds = choose_distractors(key, [c for c in cands if c["value"] > 0], rng, same=lambda a, b: _fmt(a, step) == _fmt(b, step), require_any=require,
                                balance_rank=float)
        if not ds:
            return None
        zt = _fmt(z, step)
        render = lambda v: f"$({zt} \\pm {_fmt(v, step)}){unit_tex}$"
        opts, ki = assemble_options(render(key), "Correct: in a sum or difference the maximum absolute errors add (scaled by any factor).", ds, render, rng,
                                    order="sort", sort_key=lambda o: float(o["text"].split("\\pm")[1].split(")")[0]))
        ask = f"the {rname} with its maximum absolute error"
        alts = [f"the percentage error in the {rname}", f"the value of {comb[0][2]}", f"the error in {comb[-1][2]}"]
        ans = opts[ki]["text"].strip("$")
    else:
        kp = key / z * 100
        cp = [candidate(sum(u / v for u, v in zip(unc, vals)) * 100, "add_relative", "Added the percentage errors of the two readings, as for a product.", 3),
              candidate(signed / z * 100, "subtract", "Subtracted the errors before dividing by the difference.", 2),
              candidate(key / vals[0] * 100, "wrong_base", "Divided the error by the larger reading instead of by the difference.", 2),
              candidate(key / (vals[0] + vals[1]) * 100, "sum_base", "Divided the error by the sum of the readings.", 1),
              candidate(2 * key / z * 100, "full_range", "Used the full spread of possible differences instead of the \u00b1 error.", 2)]
        ds = choose_distractors(kp, [c for c in cp if c["value"] > 0], rng, same=lambda a, b: f"{float(a):.1f}" == f"{float(b):.1f}" or rel_close(float(a), float(b), 0.1),
                                require_any={"add_relative", "wrong_base"}, balance_rank=float)
        if not ds:
            return None
        render = lambda v: f"${float(v):.1f}\\%$"
        opts, ki = assemble_options(render(kp), "Correct: the absolute errors add, then divide by the (small) difference.", ds, render, rng,
                                    order="sort", sort_key=lambda o: float(o["text"].strip("$").replace("\\%", "")))
        ask = f"the maximum percentage error in the {rname}"
        alts = [f"the {rname} with its absolute error", f"the percentage error in {comb[0][2]}", f"the value of the {rname}"]
        ans = opts[ki]["text"].strip("$")
    must_state = [{"id": "maximum", "say": "that the MAXIMUM error is wanted", "any_of": ["maximum", "worst", "largest possible", "greatest possible"]}]
    must_not = [{"id": "rule", "say": "how errors combine in a sum or difference",
                 "patterns": [r"(errors|uncertainties) (always )?add", r"add(ing)? (the )?(absolute )?(errors|uncertainties)", r"never subtract", r"\\Delta\s*\w+\s*\+\s*\\Delta",
                              r"sum of (the )?(absolute )?(errors|uncertainties)", r"quadrature", r"root.?sum"]}]
    steps = [{"say": f"Find the {rname}.", "answer_tex": f"{rsym} = {_fmt(z, step)}", "slips": []},
             {"say": "Combine the maximum errors.", "answer_tex": " + ".join(f"{abs(F(c))}\\times{_fmt(u, step)}" if abs(F(c)) != 1 else _fmt(u, step) for (c, _, _), u in zip(comb, unc)),
              "slips": [{"value_tex": _fmt(signed, step), "why": cands[0]["why"]}]},
             {"say": "Answer.", "answer_tex": ans, "slips": []}]
    brief = {"situation": situation, "audience": "Class 11, NEET/JEE Main",
             "write": "Two or three sentences: the situation, the readings, how the result is formed ({relation}), then ask for the maximum error. Never say how errors combine."}
    drivers = {"readings": len(comb), "has_subtraction": any(F(c) < 0 for c, _, _ in comb), "multiplier": any(abs(F(c)) != 1 for c, _, _ in comb), "relative_insight": var == "pct_difference"}
    return problem("abs_unc", var, ["PHY-UM-09"], lv, drivers, f"abs_unc:{var}:{sid}", facts, ask, alts, must_state, must_not, opts, ki, steps, brief,
                   "In a sum or a difference the maximum absolute errors always add; a difference of two close readings therefore has a large percentage error.",
                   "Subtracting the error of a reading that is subtracted.")
