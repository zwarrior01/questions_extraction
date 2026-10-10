"""Independent reference check for the question-bank pilot pools (stdlib only; shares no code with the JS engine).

    python3 experiments/qb/reference.py                # every pool in frontend/notes/data/qb/instances/
    python3 experiments/qb/reference.py --json         # the same, as JSON (the build script stores it in the review sheet)

Numerical (PROJ-LEVEL): exact fractions from the given decimal strings, and the textbook closed forms, not the
engine's component chain: T = 2 u sinθ / g, R = 2 u² sinθ cosθ / g, t_top = u sinθ / g. Checked: the exact answer, its
rounding (half up) to the stated decimal places, every intermediate value a step asks for, each recognised wrong answer
re-derived from what its id says the mistake is, and the accepted rounded-time alternative.

Conceptual (VA-DIR): the direction of velocity and acceleration from finite differences of the position (not from the
derivatives the engine uses), each option's direction re-derived from its id, and the speed behaviour from the speed
just before and after P (and over the whole motion).

Hand-worked reference cases stored in each template are recomputed here too and compared with the hand values.
Exit status 1 when anything disagrees.
"""
import json
import math
import sys
from fractions import Fraction
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
QB = ROOT / "frontend" / "notes" / "data" / "qb"


def frac(s):
    return Fraction(str(s).strip())


def speed_ms(text):
    """'72 km/h' -> Fraction(20); '15 m/s' -> Fraction(15)."""
    number, unit = text.split()
    factor = {"m/s": Fraction(1), "km/h": Fraction(1000, 3600)}[unit]
    return frac(number) * factor


def accel(text):
    number, unit = text.split()
    assert unit in ("m/s^2", "m/s²"), unit
    return frac(number)


def half_up(x, dp):
    """Round a Fraction half up (away from zero) to dp decimal places, as a string."""
    q = 10 ** dp
    n = math.floor(abs(x) * q + Fraction(1, 2))
    text = str(n // q) + (f".{n % q:0{dp}d}" if dp else "")
    return ("-" if x < 0 else "") + text


def proj_values(u, s, c, g):
    T = 2 * u * s / g
    return {"u_si": u, "uy": u * s, "ux": u * c, "T": T, "Tup": u * s / g, "R": 2 * u * u * s * c / g}


def check_numerical(template, inst):
    errs = []
    ang = next(a for a in template["angles"] if a["id"] == inst["params"]["angle"])
    s, c = frac(ang["sin"]), frac(ang["cos"])
    g = accel(template["contexts"][inst["context"]]["g"])
    u = speed_ms(inst["params"]["u"])
    ref = proj_values(u, s, c, g)
    target, dp = inst["answer"]["target"], inst["answer"]["dp"]
    n, d = inst["answer"]["exact"].split("/")
    if Fraction(int(n), int(d)) != ref[target]:
        errs.append(f"exact {target}: engine {inst['answer']['exact']}, reference {ref[target]}")
    if inst["answer"]["display"] != half_up(ref[target], dp):
        errs.append(f"display {target}: engine {inst['answer']['display']}, reference {half_up(ref[target], dp)}")
    # every value a step asks for
    for step in inst["steps"]:
        for p in step["parts"]:
            if p["kind"] == "number" and abs(p["value"] - float(ref[p["target"]])) > 1e-9 * max(1, abs(float(ref[p["target"]]))):
                errs.append(f"step {p['id']}: engine {p['value']}, reference {float(ref[p['target']])}")
    # each recognised wrong answer, from what its id says the mistake is
    raw = frac(inst["params"]["u"].split()[0])   # the number as written (km/h read as m/s)
    wrong = {
        "T": {"top_only": ref["Tup"], "swap": 2 * u * c / g, "unresolved": 2 * u / g, "no_convert": 2 * raw * s / g},
        "R": {"half_time": ref["R"] / 2, "unresolved_R": u * ref["T"], "no_convert": 2 * raw * raw * s * c / g},
    }[target]
    for w in inst["wrong_answers"]:
        if w["id"] not in wrong:
            errs.append(f"wrong answer {w['id']}: no reference for this mistake")
            continue
        if w["display"] != half_up(wrong[w["id"]], dp):
            errs.append(f"wrong answer {w['id']}: engine {w['display']}, reference {half_up(wrong[w['id']], dp)}")
        if w["display"] == inst["answer"]["display"]:
            errs.append(f"wrong answer {w['id']} equals the answer")
    for a in inst.get("accepted_alternatives", []):
        if a["id"] == "rounded_T":
            t2 = frac(half_up(ref["T"], 2))
            if a["display"] != half_up(ref["ux"] * t2, dp):
                errs.append(f"accepted {a['id']}: engine {a['display']}, reference {half_up(ref['ux'] * t2, dp)}")
    return errs


# ---------- conceptual: finite differences ----------
def position(inst, t):
    p, f = inst["params"], inst["figure"]
    if inst["variant"] == "projectile":
        d = -1.0 if p["travel"] == "left" else 1.0
        s, c = f["sin"], f["cos"]
        return (d * c * t, s * t - 0.5 * t * t)
    w = -1.0 if p["sense"] == "clockwise" else 1.0
    a = math.radians(p["phi"]) + w * t
    return (math.cos(a), math.sin(a))


def fd(inst, t, h=1e-4):
    p0, pm, pp = position(inst, t), position(inst, t - h), position(inst, t + h)
    v = ((pp[0] - pm[0]) / (2 * h), (pp[1] - pm[1]) / (2 * h))
    a = ((pp[0] - 2 * p0[0] + pm[0]) / h ** 2, (pp[1] - 2 * p0[1] + pm[1]) / h ** 2)
    return v, a


def unit(v):
    n = math.hypot(*v)
    return None if n < 1e-6 else (v[0] / n, v[1] / n)


def angle(a, b):
    if a is None or b is None:
        return 0.0 if a is b else 180.0
    return math.degrees(math.acos(max(-1.0, min(1.0, a[0] * b[0] + a[1] * b[1]))))


def option_direction(oid, inst, v, pos):
    vh = unit(v)
    return {
        "travel_tangent": vh,
        "tangent_back": vh and (-vh[0], -vh[1]),
        "horizontal_travel": (math.copysign(1.0, v[0]), 0.0),
        "up": (0.0, 1.0),
        "down": (0.0, -1.0),
        "to_centre": unit((-pos[0], -pos[1])),
        "from_centre": unit(pos),
        "zero": None,
    }[oid]


def check_concept(template, inst):
    errs = []
    p = inst["params"]
    t = p["f"] * 2 * inst["figure"]["sin"] if inst["variant"] == "projectile" else 0.0
    v, a = fd(inst, t)
    pos = position(inst, t)
    truth = {"v": unit(v), "a": unit(a)}
    for step in inst["steps"]:
        part = step["parts"][0]
        right = [o["id"] for o in part["options"] if o["correct"]]
        if step["id"] in ("v", "a"):
            ok = [o["id"] for o in part["options"] if angle(option_direction(o["id"], inst, v, pos), truth[step["id"]]) < 2]
            if ok != right or len(ok) != 1:
                errs.append(f"{step['id']}: engine says {right}, finite differences say {ok}")
        elif step["id"] == "angle":
            ang = angle(unit(v), unit(a))
            want = "eq90" if abs(ang - 90) < 0.5 else "lt90" if ang < 90 else "gt90"
            if right != [want]:
                errs.append(f"angle: engine {right}, reference {want} ({ang:.2f}°)")
        elif step["id"] == "speed":
            h = 1e-3
            sp = lambda tt: math.hypot(*fd(inst, tt)[0])   # noqa: E731
            change = sp(t + h) - sp(t - h)
            if inst["variant"] == "projectile":   # the whole flight, launch to landing
                span = [sp(x * 2 * inst["figure"]["sin"] / 40) for x in range(41)]
            else:                                  # a full turn
                span = [sp(x * 2 * math.pi / 40) for x in range(41)]
            varies = max(span) - min(span) > 1e-4
            want = ("constant" if not varies else "momentary" if abs(change) < 1e-6 else "inc" if change > 0 else "dec")
            if right != [want]:
                errs.append(f"speed: engine {right}, reference {want}")
    return errs


# ---------- generic families (schema v2): their own closed forms, from the parameters alone ----------
RATIOS = {"t345": (Fraction(3, 5), Fraction(4, 5)), "t435": (Fraction(4, 5), Fraction(3, 5)), "t7_24": (Fraction(7, 25), Fraction(24, 25))}
# heading -> (axis θ is measured from, sign of east, sign of north): the geometry written out independently
HEADINGS = {"N_of_E": ("x", 1, 1), "S_of_E": ("x", 1, -1), "N_of_W": ("x", -1, 1),
            "W_of_N": ("y", -1, 1), "E_of_N": ("y", 1, 1), "E_of_S": ("y", 1, -1)}


def qnum(text):
    return frac(str(text).split()[0].replace("°", ""))


def ref_vec_comp(params):
    s, c = RATIOS[params["angle"]]
    axis, ex, ny = HEADINGS[params["heading"]]
    a = qnum(params["A"])
    along, across = a * c, a * s
    return {"x": ex * (along if axis == "x" else across), "y": ny * (across if axis == "x" else along)}


def ref_vec_resultant(params):
    f1, f2 = float(qnum(params["F1"])), float(qnum(params["F2"]))
    th = {"a60": 60, "a90": 90, "a120": 120}[params["angle"]]
    r = math.sqrt(f1 * f1 + f2 * f2 + 2 * f1 * f2 * math.cos(math.radians(th)))
    return {"R": r, "Rmax": f1 + f2, "Rmin": abs(f1 - f2)}


def ref_rel_vel(params):
    # the authored speed pairs, written out again here (boat or swimmer speed relative to the water, river speed)
    pairs = {"s1": (1.0, 0.6), "s2": (1.5, 0.9), "s3": (2.0, 1.2), "s4": (1.25, 0.75), "s5": (1.3, 0.5), "s6": (2.5, 0.7), "s7": (1.0, 0.8),
             "x1": (0.8, 1.0), "x2": (1.2, 1.5), "x3": (1.0, 1.0), "b1": (5, 3), "b2": (5, 4), "b3": (4, 2.4), "b4": (6.5, 2.5), "b5": (6, 3.6),
             "y1": (3, 4), "y2": (2.5, 2.5),
             # v2 additions: realistic swimmers; current equal to or faster than the swimmer or ferry
             "s8": (1.5, 0.9), "s9": (0.75, 0.45), "x4": (0.6, 1.0), "x5": (0.8, 0.8), "y3": (3, 3.6)}
    vb, vr = pairs[params["speeds"]]
    d = float(qnum(params["d"]))
    out = {"t_cross": d / vb, "x_drift": vr * d / vb, "ratio": vr / vb, "can": vr < vb}
    if vr < vb:
        out["veff"] = math.sqrt(vb * vb - vr * vr)
        out["t_opp"] = d / out["veff"]
    return out


def ref_proj_height(params, g):
    s, c = {"horiz": (0.0, 1.0), "t345": (0.6, 0.8), "t435": (0.8, 0.6)}[params["angle"]]
    u, h = float(qnum(params["u"])), float(qnum(params["h"]))
    uy, ux = u * s, u * c
    t = (uy + math.sqrt(uy * uy + 2 * g * h)) / g          # the positive root of h + uy t − g t²/2 = 0
    return {"uy": uy, "T": t, "R": ux * t}


def ref_proj_compare(params, g):
    # the authored pairs written out again: (u, θ in degrees) for A and B; same_uy uses its stated ratios
    pairs = {"comp": ((20, 30), (20, 60)), "double": ((10, 45), (20, 45)), "steeper": ((20, 45), (20, 60)), "flat_fast": ((20, 30), (15, 60)),
             "slow_steep": ((10, 60), (20, 30))}
    if params["pair"] == "same_uy":
        (uyA, uxA), (uyB, uxB) = (15 * 0.8, 15 * 0.6), (20 * 0.6, 20 * 0.8)
    elif params["pair"] == "comp2":
        (uyA, uxA), (uyB, uxB) = (15 * 0.6, 15 * 0.8), (15 * 0.8, 15 * 0.6)
    else:
        (ua, ta), (ub, tb) = pairs[params["pair"]]
        uyA, uxA, uyB, uxB = ua * math.sin(math.radians(ta)), ua * math.cos(math.radians(ta)), ub * math.sin(math.radians(tb)), ub * math.cos(math.radians(tb))
    TA, TB = 2 * uyA / g, 2 * uyB / g
    return {"dT": TA - TB, "dH": (uyA ** 2 - uyB ** 2) / (2 * g), "dR": uxA * TA - uxB * TB, "dTop": uxA - uxB}


def ref_ucm_num(params):
    pi = 3.14                                          # as the questions state
    r = float(qnum(params["L"])) * (0.5 if params["size"] == "diameter" else 1.0)
    v, n = float(qnum(params["v"])), float(qnum(params["n"]))
    w = 2 * pi * n / 60
    return {"r": r, "a": v * v / r, "omega": w, "a2": w * w * r}


def ref_xy_const(params):
    f = {k: float(qnum(params[k])) for k in ("ux", "uy", "ax", "ay", "t", "x0", "y0")}
    t = f["t"]
    vx, vy = f["ux"] + f["ax"] * t, f["uy"] + f["ay"] * t
    dx, dy = f["ux"] * t + 0.5 * f["ax"] * t * t, f["uy"] * t + 0.5 * f["ay"] * t * t
    # parallel to the x-axis: v_y = 0; to the y-axis: v_x = 0
    u, a = (f["uy"], f["ay"]) if params["axis"] == "par_x" else (f["ux"], f["ax"])
    return {"vx": vx, "vy": vy, "speed": math.hypot(vx, vy), "x": f["x0"] + dx, "y": f["y0"] + dy, "dx": dx, "dy": dy,
            "disp": math.hypot(dx, dy), "t_star": -u / a,"from_origin":math.hypot(f["x0"]+dx,f["y0"]+dy)}


def ref_proj_constrained(params, g):
    s, c = {"t345": (0.6, 0.8), "t435": (0.8, 0.6), "t7_24": (0.28, 0.96)}[params["angle"]]
    u, d, hw = float(qnum(params["u"])), float(qnum(params["D"])), float(qnum(params["Hw"]))
    frac = {"two_50": 0.5, "two_70": 0.7, "two_60": 0.6, "two_80": 0.8, "two_90": 0.9, "one": 1.0, "none_110": 1.1, "none_125": 1.25}[params["case"]]
    y = d * s / c - g * d * d / (2 * u * u * c * c)        # the path equation, not the time-stepped route the engine uses
    out = {"tw": d / (u * c), "yw": y, "clears": y > hw, "Rmax": u * u / g, "count": "two" if frac < 1 else "one" if frac == 1 else "none"}
    if frac < 1:
        lo = math.degrees(math.asin(frac)) / 2
        out.update({"th_low": lo, "th_high": 90 - lo})
    return out


GENERIC = {"phys11.mip.proj_constrained": ref_proj_constrained, "phys11.mip.xy_const": ref_xy_const, "phys11.mip.ucm_num": ref_ucm_num, "phys11.mip.vec_comp": ref_vec_comp, "phys11.mip.vec_resultant": ref_vec_resultant, "phys11.mip.rel_vel": ref_rel_vel,
           "phys11.mip.proj_height": ref_proj_height, "phys11.mip.proj_compare": ref_proj_compare}
from completion_reference import REFERENCES, extra_checks, xy_fault_checks
GENERIC.update(REFERENCES)
NEEDS_G = {"phys11.mip.proj_height", "phys11.mip.proj_compare", "phys11.mip.proj_constrained"}


def ref_for(template, params, context):
    f = GENERIC[template["id"]]
    if template["id"] in NEEDS_G:
        return f(params, float(qnum(template["contexts"][context]["data"]["g"])))
    return f(params)


def check_generic(template, inst):
    errs = []
    ref = ref_for(template, inst["params"], inst["context"])
    for step in inst["steps"]:
        for p in step["parts"]:
            if p["kind"] == "number":
                want = float(ref[p["target"]])
                if abs(p["value"] - want) > 1e-9 * max(1, abs(want)):
                    errs.append(f"{p['id']}: engine {p['value']}, reference {want}")
            elif p["kind"] == "choice" and template["id"] == "phys11.mip.proj_compare":
                tol = 1e-6
                truth = {"A": lambda d: d > tol, "B": lambda d: d < -tol, "same": lambda d: abs(d) <= tol}
                key = {"cmp_T": "dT", "cmp_H": "dH", "cmp_R": "dR"}
                stmt = {"T_A": ("dT", "A"), "T_B": ("dT", "B"), "T_eq": ("dT", "same"), "H_A": ("dH", "A"), "H_B": ("dH", "B"), "H_eq": ("dH", "same"),
                        "R_eq": ("dR", "same"), "R_A": ("dR", "A"), "R_B": ("dR", "B"), "top_A": ("dTop", "A"), "top_B": ("dTop", "B"), "top_eq": ("dTop", "same")}
                want = sorted(o["id"] for o in p["options"] if (truth[o["id"]](ref[key[p["id"]]]) if p["id"] in key else truth[stmt[o["id"]][1]](ref[stmt[o["id"]][0]])))
                got = sorted(o["id"] for o in p["options"] if o["correct"])
                if want != got:
                    errs.append(f"{p['id']}: engine {got}, reference {want}")
            elif p["kind"] == "choice" and p["id"] in ("clears", "how_many"):
                got = [o["id"] for o in p["options"] if o["correct"]]
                want = (["over"] if ref["clears"] else ["hits"]) if p["id"] == "clears" else [ref["count"]]
                if got != want:
                    errs.append(f"{p['id']}: engine {got}, reference {want}")
            elif p["kind"] == "choice" and p["id"] == "can_land":
                got = [o["id"] for o in p["options"] if o["correct"]]
                if got != (["yes"] if ref["can"] else ["no"]):
                    errs.append(f"can_land: engine {got}, reference {'yes' if ref['can'] else 'no'}")
            elif p["kind"] == "choice" and any("value" in o for o in p["options"]) and p.get("correct_if"):
                lo, hi = float(ref["Rmin"]), float(ref["Rmax"])     # "which sizes are possible": the triangle inequality
                want = sorted(o["id"] for o in p["options"] if lo - 1e-9 <= o["value"] <= hi + 1e-9)
                got = sorted(o["id"] for o in p["options"] if o["correct"])
                if want != got:
                    errs.append(f"{p['id']}: engine {got}, reference {want}")
    if inst.get("fault") and template["id"] == "phys11.mip.ucm_num":
        # the student's values, from what each mistake means, written out again: the first line that differs is the fault
        p = inst["params"]
        wrong = dict(ref)
        m = inst["fault"]["mistake"]
        if m == "diameter":
            wrong["r"] = float(qnum(p["L"]))
        if m in ("no_2pi", "no_60"):
            n = float(qnum(p["n"]))
            wrong["omega"] = n / 60 if m == "no_2pi" else 2 * 3.14 * n
        wrong["a2"] = wrong["omega"] ** 2 * wrong["r"] if m != "no_square" else ref["omega"] * ref["r"]
        first = next(k + 1 for k, key in enumerate(["r", "omega", "a2"]) if abs(wrong[key] - ref[key]) > 1e-9 * max(1, abs(ref[key])))
        if first != inst["fault"]["line"]:
            errs.append(f"fault line: engine {inst['fault']['line']}, reference {first}")
        right = [o["id"] for o in inst["steps"][0]["parts"][0]["options"] if o["correct"]]
        if right != [f"L{first}"]:
            errs.append(f"which_line: engine {right}, reference L{first}")
    if inst.get("fault") and template["id"] == "phys11.mip.xy_const":
        errs.extend(xy_fault_checks(inst, ref))
    if "value" in inst.get("answer", {}):                     # the stored answer value itself, not only its display
        want = float(ref[inst["answer"]["target"]])
        if abs(inst["answer"]["value"] - want) > 1e-9 * max(1, abs(want)):
            errs.append(f"answer: engine {inst['answer']['value']}, reference {want}")
    if "value" in inst.get("answer", {}) and inst["answer"].get("dp") is not None:
        t = inst["answer"]["target"]
        if inst["answer"]["display"] != f"{float(ref[t]):.{inst['answer']['dp']}f}" and inst["answer"]["display"] != half_up(Fraction(ref[t]).limit_denominator(10**9), inst["answer"]["dp"]):
            errs.append(f"display: engine {inst['answer']['display']}, reference {float(ref[t])}")
    if template["id"] in REFERENCES:
        errs.extend(extra_checks(template, inst))
    return errs


def check_reference_cases(template):
    """The template's hand-worked cases, recomputed here and compared with the hand values."""
    errs = []
    for case in template.get("reference_cases", []):
        if template["id"] in GENERIC:
            ref = ref_for(template, case["params"], case["context"])
            for k, hand in case["expect"].items():
                dp = len(hand.split(".")[1]) if "." in hand else 0     # compare at the hand value's own precision
                if f"{float(ref[k]):.{dp}f}" != f"{float(hand):.{dp}f}" and abs(float(ref[k]) - float(hand)) > 1e-9:
                    errs.append(f"hand case {case['variant']} {case['params']}: {k} by hand {hand}, reference {float(ref[k])}")
        elif template["kind"] == "numerical":
            ang = next(a for a in template["angles"] if a["id"] == case["params"]["angle"])
            ref = proj_values(speed_ms(case["params"]["u"]), frac(ang["sin"]), frac(ang["cos"]), accel(template["contexts"][case["context"]]["g"]))
            for k, hand in case["expect"].items():
                dp = len(hand.split(".")[1]) if "." in hand else 0
                if half_up(ref[k], dp) != hand and float(ref[k]) != float(hand):
                    errs.append(f"hand case {case['variant']}/{case['context']} {case['params']}: {k} by hand {hand}, reference {float(ref[k])}")
        else:
            # a pseudo-instance with only what the finite differences need; options are re-derived from the ids
            v = template["variants"][case["variant"]]
            fig = {}
            if case["variant"] == "projectile":
                fig = {"sin": float(v["angles"][case["params"]["angle"]]["sin"]), "cos": float(v["angles"][case["params"]["angle"]]["cos"])}
            inst = {"variant": case["variant"], "params": case["params"], "figure": fig}
            t = case["params"]["f"] * 2 * fig["sin"] if case["variant"] == "projectile" else 0.0
            vel, acc = fd(inst, t)
            pos = position(inst, t)
            for sid, truth in (("v", unit(vel)), ("a", unit(acc))):
                d = option_direction(case["expect"][sid], inst, vel, pos)
                if angle(d, truth) >= 2:
                    errs.append(f"hand case {case['variant']} {case['params']}: {sid} by hand {case['expect'][sid]}, finite differences disagree")
    return errs


def run():
    results = {"pools": [], "failures": []}
    for path in sorted((QB / "instances").glob("*.json")):
        if path.name == "index.json":
            continue
        pool = json.loads(path.read_text(encoding="utf-8"))
        tpath = QB / "templates" / f"{pool['template_id']}.v{pool['template_version']}.json"
        template = json.loads(tpath.read_text(encoding="utf-8"))
        hand = check_reference_cases(template)
        per = {}
        for inst in pool["instances"]:
            errs = (check_generic(template, inst) if template["id"] in GENERIC
                    else check_numerical(template, inst) if inst["kind"] == "numerical" else check_concept(template, inst))
            per[inst["id"]] = errs
            results["failures"] += [f"{inst['id']}: {e}" for e in errs]
        results["failures"] += [f"{template['id']}: {e}" for e in hand]
        results["pools"].append({"template": f"{template['id']}@{template['version']}", "instances": len(pool["instances"]),
                                 "agree": sum(1 for e in per.values() if not e), "hand_cases": len(template.get("reference_cases", [])),
                                 "hand_case_failures": hand, "per_instance": per})
    return results


if __name__ == "__main__":
    out = run()
    if "--json" in sys.argv:
        print(json.dumps(out, indent=1))
    else:
        for p in out["pools"]:
            print(f"{p['template']}: {p['agree']}/{p['instances']} instances agree with the reference; "
                  f"{p['hand_cases'] - len(p['hand_case_failures'])}/{p['hand_cases']} hand-worked cases agree")
        for f in out["failures"]:
            print("  FAIL", f)
    sys.exit(1 if out["failures"] else 0)
