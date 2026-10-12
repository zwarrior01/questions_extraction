"""UNIT-SYS: the numerical value of a quantity in a system with different base units (rules PHY-UM-03, PHY-UM-18).

n2 = n1 * prod (u1/u2)^d. Variants: forward (SI -> new, L2-L3), reverse (new -> SI, L3) and base_unit (find the size
of one new base unit from the two values of a quantity, L4: needs a root, rule UM-18). The stem never states the
dimensions of the quantity or the conversion rule: knowing them is the skill. Distractors come from named errors:
inverting the ratios (the commonest), ignoring the powers, forgetting to convert one base unit, a wrong sign on the
time power, and using a wrong dimensional formula for the quantity (from the knowledge base).
"""
from fractions import Fraction as F
import math

import kb
from common import candidate, choose_distractors, assemble_options, problem, num_tex, rel_close, notation_for

# (quantity, SI value, plain-words situation). Values are typical magnitudes, not taken from any question source.
QUANT = [
    ("power", F(1500), "the power of an electric kettle"), ("power", F(75000), "the power of a small car engine"),
    ("power", F(60), "the power of a ceiling fan"), ("pressure", F(220000), "the gauge pressure of air in a car tyre"),
    ("pressure", F(101000), "atmospheric pressure at sea level"), ("energy", F(3600000), "the energy used by a heater in one hour"),
    ("density", F(7800), "the density of steel"), ("density", F(2700), "the density of aluminium"),
    ("force", F(600), "the weight of a student"), ("momentum", F(24000), "the momentum of a car on a highway"),
    ("surface tension", F("0.072"), "the surface tension of water"), ("coefficient of viscosity", F("1.5"), "the viscosity of glycerine"),
    ("acceleration due to gravity", F("9.8"), "the acceleration due to gravity"), ("spring constant", F(200), "the spring constant of a bathroom-scale spring"),
    ("torque", F(40), "the torque applied with a spanner to a wheel nut"), ("angular momentum", F("0.6"), "the angular momentum of a spinning top"),
    ("Young's modulus", F(200000000000), "Young's modulus of steel"), ("gravitational constant", F("6.67e-11"), "the gravitational constant"),
]
UNITS = {"M": [("0.5 kg", F(1, 2)), ("2 kg", F(2)), ("5 kg", F(5)), ("10 kg", F(10)), ("100 g", F(1, 10)), ("200 g", F(1, 5)), ("50 g", F(1, 20))],
         "L": [("10 cm", F(1, 10)), ("20 cm", F(1, 5)), ("50 cm", F(1, 2)), ("2 m", F(2)), ("5 m", F(5)), ("10 m", F(10))],
         "T": [("0.1 s", F(1, 10)), ("0.5 s", F(1, 2)), ("2 s", F(2)), ("5 s", F(5)), ("10 s", F(10))]}
NAMES = {"M": "mass", "L": "length", "T": "time"}


def convert(n1, d, size):
    """value in the new system: n1 * prod size_b^(-d_b)."""
    out = F(n1)
    for b in "MLT":
        e = d[kb.BASE.index(b)]
        out *= F(size[b]) ** (-e) if e.denominator == 1 else F(1)
    return out


def _f(x):
    return float(x)


def generate(rng, variant=None, level=None):
    for _ in range(200):
        q, n1, what = rng.choice(QUANT)
        d = kb.qdim(q)
        used = [b for b in "MLT" if d[kb.BASE.index(b)] != 0]
        if any(d[kb.BASE.index(b)] != 0 for b in ("K", "I", "N")):
            continue
        pick = {b: rng.choice(UNITS[b]) for b in "MLT"}
        size = {b: pick[b][1] for b in "MLT"}
        var = variant or rng.choice(["forward", "forward", "reverse", "base_unit"])
        unfamiliar = kb.Q[q][3] >= 2  # recalling the dimensions is itself a step for less familiar quantities
        lv = {"forward": "L3" if unfamiliar else "L2", "reverse": "L3", "base_unit": "L4"}[var]
        if level and lv != level:
            continue
        out = _build(rng, q, n1, what, d, used, pick, size, var, lv)
        if out:
            return out
    return None


def _wrong_values(n1, d, size, q, used):
    """Named mistakes for the forward conversion."""
    c = []
    inv = F(n1)
    for b in used:
        inv *= F(size[b]) ** d[kb.BASE.index(b)]
    c.append(candidate(inv, "inverted", "Multiplied by (new unit / old unit) instead of (old unit / new unit): the ratios are inverted.", 3))
    ign = F(n1)
    for b in used:
        e = d[kb.BASE.index(b)]
        ign *= F(size[b]) ** (-(1 if e > 0 else -1))
    c.append(candidate(ign, "no_powers", "Converted each base unit once, ignoring the powers in the dimensional formula.", 2))
    for b in used:
        if F(size[b]) == 1:
            continue
        x = F(n1)
        for b2 in used:
            if b2 != b:
                x *= F(size[b2]) ** (-d[kb.BASE.index(b2)])
        c.append(candidate(x, f"skip:{b}", f"Forgot to convert the {NAMES[b]} unit.", 2))
    if "T" in used:
        dd = list(d); ti = kb.BASE.index("T"); dd[ti] = -dd[ti]
        c.append(candidate(convert(n1, tuple(dd), size), "sign_T", "Used the time power with the wrong sign.", 2))
    for wd, why in kb.Q[q][4]:
        if all(x.denominator == 1 for x in wd) and not any(wd[kb.BASE.index(b)] for b in ("K", "I", "N")):
            c.append(candidate(convert(n1, wd, size), f"wrong_dim:{q}", f"{why[0].upper() + why[1:]}.", 2))
    return c


def _system_text(pick, used, hide=None):
    parts = [f"the unit of {NAMES[b]} is ${pick[b][0].split()[0]}\\ \\text{{{pick[b][0].split()[1]}}}$" for b in "MLT" if b in used and b != hide]
    return parts


def _build(rng, q, n1, what, d, used, pick, size, var, lv):
    sym = kb.qsym(q)
    unit = kb.Q[q][2]
    same = lambda a, b: rel_close(_f(a), _f(b), 0.06)
    sysparts = _system_text(pick, used)
    if var in ("forward", "reverse"):
        n2 = convert(n1, d, size)
        if not (F(1, 1000) <= abs(n2) <= 10 ** 12) and q != "gravitational constant":
            return None
        cands = _wrong_values(n1, d, size, q, used)
        if var == "forward":
            key, given_tex = n2, f"${sym} = {num_tex(_f(n1))}\\ {unit}$"
            ask = f"the numerical value of {q} in the new system of units"
            alts = [f"the numerical value of {q} in SI units", "the size of the new unit of time", f"the dimensions of {q}"]
            render = None
            steps_note = f"$n_2 = n_1 \\prod (u_1/u_2)^{{d}}$ with the dimensions of {q}"
        else:
            # given the value in the new system, find the SI value: the inverse errors invert too
            key, given_tex = F(n1), f"${num_tex(_f(n2))}$ units of {q} in the new system"
            cands = [dict(c, value=F(n1) * n2 / c["value"]) for c in cands if c["value"]]  # same mistake made in the reverse direction
            ask = f"the value of {q} in SI units"
            alts = [f"the numerical value of {q} in the new system", "the size of the new unit of length", f"the dimensions of {q}"]
        ds = choose_distractors(key, cands, rng, same=same, require_any={"inverted", "no_powers", "wrong_dim"}, balance_rank=_f)
        if not ds or any(not (1e-15 < abs(_f(x["value"])) < 1e16) for x in ds):
            return None
        nt = notation_for([key] + [x["value"] for x in ds])
        u_tex = "" if var == "forward" else f"\\ {unit}"
        render = lambda v: f"${num_tex(_f(v), force=nt)}{u_tex}$"
        key_text = render(key)
        opts, ki = assemble_options(key_text, "Correct.", ds, render, rng, order="sort",
                                    sort_key=lambda o: float(o["text"].strip("$").split("\\ ")[0].replace("\\times 10^{", "e").replace("}", "")))
        facts = [{"slot": "quantity", "tex": what, "meaning": "the physical quantity and its situation"},
                 {"slot": "given", "tex": given_tex, "meaning": "its value"},
                 {"slot": "system", "tex": "; ".join(sysparts), "meaning": "the sizes of the new base units"}]
        rule = ["PHY-UM-03"]
        signature = f"unit_sys:{var}:{q}:{''.join(used)}"
        expl = f"The dimensions of {q} are ${kb.dim_tex(d)}$, so the numerical value scales as $n_2 = n_1 \\prod (u_1/u_2)^{{d}}$."
    else:  # base_unit: find one base unit's size from n1 (SI) and n2 (new), the other units known
        hide = max(used, key=lambda b: (abs(d[kb.BASE.index(b)]), rng.random()))
        e = d[kb.BASE.index(hide)]
        if abs(e) < 2:
            return None
        n2 = convert(n1, d, size)
        key = size[hide]
        def solve_with(dd, power, skip_others=False):
            # n2 = n1 * size_h^(-e) * rest  ->  size_h = (n1*rest/n2)^(1/e)
            rest = F(1)
            for b in used:
                if b != hide and not skip_others:
                    rest *= F(size[b]) ** (-dd[kb.BASE.index(b)])
            ratio = _f(F(n1) * rest / n2)
            return ratio ** (1 / power) if ratio > 0 and power != 0 else None
        cands = []
        r1 = solve_with(d, e)
        if r1 is None or not rel_close(r1, _f(key), 1e-9):
            return None
        cands.append(candidate(solve_with(d, 1), "no_root", f"Found the value of (unit)^{e} and did not take the root.", 3))
        cands.append(candidate(1 / _f(key), "inverted", "Inverted the ratio of the units.", 3))
        cands.append(candidate(solve_with(d, e, skip_others=True), "skip_others", "Left out the conversion of the other base units.", 2))
        for wd, why in kb.Q[q][4]:
            ew = wd[kb.BASE.index(hide)]
            if ew and all(x.denominator == 1 for x in wd):
                cands.append(candidate(solve_with(wd, ew), f"wrong_dim:{q}", f"{why[0].upper() + why[1:]}.", 2))
        cands = [c for c in cands if c["value"] and c["value"] > 0]
        ds = choose_distractors(_f(key), cands, rng, same=lambda a, b: rel_close(_f(a), _f(b), 0.08), balance_rank=_f)
        if not ds:
            return None
        base_unit = {"M": "kg", "L": "m", "T": "s"}[hide]
        nt = notation_for([key] + [x["value"] for x in ds])
        render = lambda v: f"${num_tex(_f(v), force=nt)}\\ \\text{{{base_unit}}}$"
        opts, ki = assemble_options(render(key), "Correct.", ds, render, rng, order="sort",
                                    sort_key=lambda o: float(o["text"].strip("$").split("\\ ")[0].replace("\\times 10^{", "e").replace("}", "")))
        known = _system_text(pick, used, hide=hide)
        facts = [{"slot": "quantity", "tex": what, "meaning": "the physical quantity"},
                 {"slot": "si_value", "tex": f"${sym} = {num_tex(_f(n1))}\\ {unit}$", "meaning": "its value in SI units"},
                 {"slot": "new_value", "tex": f"${num_tex(_f(n2), 4)}$", "meaning": "its numerical value in the new system"},
                 {"slot": "system", "tex": "; ".join(known), "meaning": "the known new base units"}]
        ask = f"the size of the new unit of {NAMES[hide]} in SI units"
        alts = [f"the numerical value of {q} in the new system", f"the size of the new unit of {NAMES[[b for b in used if b != hide][0]]}", f"the dimensions of {q}"]
        rule = ["PHY-UM-18"]
        signature = f"unit_sys:base_unit:{q}:{hide}"
        expl = f"With dimensions ${kb.dim_tex(d)}$, the {NAMES[hide]} unit enters with power {e}; solve $n_2 = n_1\\prod(u_1/u_2)^d$ for it and take the root."
    must_not = [{"id": "dimensions", "say": f"the dimensions or SI base-unit form of {q}",
                 "patterns": [r"\[\s*M", r"\bM\s*\^", r"\bL\s*\^", r"kg\s*\\?[,;]?\s*\\?\s*m\s*\^", r"\\text\{kg\s*m", r"kg\s*m\^?\{?2"]},
                {"id": "rule", "say": "the conversion rule", "patterns": [r"n_?2\s*=", r"n_?1", r"u_?1\s*/\s*u_?2", r"multiply by", r"divide by"]}]
    steps = [{"say": f"Write the dimensions of {q}.", "answer_tex": kb.dim_tex(d), "slips": [{"value_tex": kb.dim_tex(wd), "why": w} for wd, w in kb.Q[q][4]]},
             {"say": "Write how the numerical value changes with the base units.", "answer_tex": "n_2 = n_1 \\prod (u_1/u_2)^{d}", "slips": []},
             {"say": "Substitute and evaluate.", "answer_tex": opts[ki]["text"].strip("$"), "slips": [{"value_tex": o["text"], "why": o["why"]} for o in opts if not o["is_key"]]}]
    brief = {"situation": f"{what}, and a system of units with different base units (only the listed base units differ from SI; others are as in SI)",
             "audience": "Class 11, NEET/JEE Main",
             "write": "One to three sentences: introduce the quantity and its value, describe the new system with {system}, ask the question. Say that base units not listed are unchanged only if needed. No formulas."}
    drivers = {"base_units_converted": len(used), "max_power": max(abs(int(d[kb.BASE.index(b)])) for b in used), "inverse_problem": var != "forward",
               "unfamiliar_quantity": kb.Q[q][3] >= 2}
    return problem("unit_sys", var, rule, lv, drivers, signature, facts, ask, alts,
                   [{"id": "unchanged_units", "say": "that any base unit not mentioned is unchanged", "any_of": ["unchanged", "same as", "remains", "as in SI", "SI value", "not changed", "still"] if len(used) < 3 else []}],
                   must_not, opts, ki, steps, brief, expl, "Inverting the ratio of units (multiplying by new/old instead of old/new) is the commonest mistake.")
