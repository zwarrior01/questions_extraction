"""v2 deterministic verification. Everything here is computed from a draft's structured `spec` by code written
separately from the generator: dimension algebra (Fractions), Decimal rounding, interval brute force, exponent systems.
The model's own `calc` list is NOT used for independence (kept only as a labelled self-consistency note).
"""
import ast, itertools, math, re
from decimal import Decimal, ROUND_HALF_EVEN, ROUND_HALF_UP
from fractions import Fraction as F

# ---------------------------------------------------------------- dimensions
BASE = ("M", "L", "T", "K", "I", "N", "J")
def v(**k): return tuple(F(k.get(b, 0)) for b in BASE)
def vadd(a, b): return tuple(x + y for x, y in zip(a, b))
def vmul(a, n): return tuple(x * F(n) for x in a)
ZERO = v()
QTY = {
 "length": v(L=1), "mass": v(M=1), "time": v(T=1), "electric current": v(I=1), "thermodynamic temperature": v(K=1),
 "temperature": v(K=1), "amount of substance": v(N=1), "luminous intensity": v(J=1),
 "area": v(L=2), "volume": v(L=3), "speed": v(L=1, T=-1), "velocity": v(L=1, T=-1), "acceleration": v(L=1, T=-2),
 "force": v(M=1, L=1, T=-2), "weight": v(M=1, L=1, T=-2), "momentum": v(M=1, L=1, T=-1), "impulse": v(M=1, L=1, T=-1),
 "energy": v(M=1, L=2, T=-2), "work": v(M=1, L=2, T=-2), "heat": v(M=1, L=2, T=-2), "power": v(M=1, L=2, T=-3),
 "pressure": v(M=1, L=-1, T=-2), "stress": v(M=1, L=-1, T=-2), "energy density": v(M=1, L=-1, T=-2),
 "density": v(M=1, L=-3), "frequency": v(T=-1), "angular velocity": v(T=-1), "angular frequency": v(T=-1),
 "surface tension": v(M=1, T=-2), "spring constant": v(M=1, T=-2), "torque": v(M=1, L=2, T=-2),
 "moment of inertia": v(M=1, L=2), "angular momentum": v(M=1, L=2, T=-1),
 "specific heat capacity": v(L=2, T=-2, K=-1), "heat capacity": v(M=1, L=2, T=-2, K=-1),
 "latent heat per unit mass": v(L=2, T=-2), "dynamic viscosity": v(M=1, L=-1, T=-1), "kinematic viscosity": v(L=2, T=-1),
 "gravitational constant": v(M=-1, L=3, T=-2), "planck constant": v(M=1, L=2, T=-1), "angle": ZERO, "strain": ZERO,
 "refractive index": ZERO, "electric charge": v(T=1, I=1), "potential difference": v(M=1, L=2, T=-3, I=-1),
 "wavelength": v(L=1), "radius": v(L=1), "diameter": v(L=1), "thickness": v(L=1), "flow rate": v(L=3, T=-1),
 "coefficient of elasticity": v(M=1, L=-1, T=-2), "gravitational acceleration": v(L=1, T=-2),
}
def dim_of(expr):
    """expr: {quantity name: exponent}. Raises KeyError on an unknown quantity (a verifier gap, reported)."""
    out = ZERO
    for name, e in expr.items():
        out = vadd(out, vmul(QTY[name.lower()], F(str(e))))
    return out

def solve_exponents(target, factors):
    """Solve sum_i x_i * dim(factor_i) = dim(target). Returns (status, solution|None). Exact (Fractions)."""
    cols = [QTY[f] for f in factors]; t = QTY[target]
    n = len(cols); rows = [[cols[j][i] for j in range(n)] + [t[i]] for i in range(len(BASE))]
    piv, r = [], 0
    for c in range(n):
        p = next((i for i in range(r, len(rows)) if rows[i][c] != 0), None)
        if p is None: continue
        rows[r], rows[p] = rows[p], rows[r]
        pv = rows[r][c]; rows[r] = [x / pv for x in rows[r]]
        for i in range(len(rows)):
            if i != r and rows[i][c] != 0:
                f = rows[i][c]; rows[i] = [x - f * y for x, y in zip(rows[i], rows[r])]
        piv.append(c); r += 1
    if any(all(x == 0 for x in row[:-1]) and row[-1] != 0 for row in rows): return "inconsistent", None
    if len(piv) < n: return "underdetermined", None
    sol = [F(0)] * n
    for i, c in enumerate(piv): sol[c] = rows[i][-1]
    return "unique", tuple(sol)

# ---------------------------------------------------------------- small helpers
def sf_count(lit, int_trailing_sig=False):
    """Significant figures of a numeric literal ('0.006030', '6000', '5.010e2')."""
    m = lit.lower().split("e")[0].lstrip("+-")
    if "." in m:
        digits = m.replace(".", "").lstrip("0")
        return len(digits)
    digits = m.lstrip("0")
    return len(digits) if int_trailing_sig else len(digits.rstrip("0"))

def round_sf(x: Decimal, n, mode):
    if x == 0: return x
    exp = x.adjusted() - n + 1
    return x.quantize(Decimal(1).scaleb(exp), rounding=ROUND_HALF_EVEN if mode == "half_even" else ROUND_HALF_UP)

def close(a, b, rel=0.02, ab=1e-9): return abs(a - b) <= max(rel * max(abs(a), abs(b)), ab)

SAFE = {ast.Add: lambda a, b: a + b, ast.Sub: lambda a, b: a - b, ast.Mult: lambda a, b: a * b, ast.Div: lambda a, b: a / b, ast.Pow: lambda a, b: a ** b}
def sev(n):
    if isinstance(n, ast.Constant) and isinstance(n.value, (int, float)): return Decimal(str(n.value))
    if isinstance(n, ast.BinOp) and type(n.op) in SAFE: return SAFE[type(n.op)](sev(n.left), sev(n.right))
    if isinstance(n, ast.UnaryOp) and isinstance(n.op, ast.USub): return -sev(n.operand)
    raise ValueError("disallowed")
def evald(expr): return sev(ast.parse(expr, mode="eval").body)

# ---------------------------------------------------------------- SI classification table (own, not the generator's)
CAT = {}
for n in "length mass time electric_current thermodynamic_temperature amount_of_substance luminous_intensity".split(): CAT[n.replace("_", " ")] = "base_quantity"
for n in "metre meter kilogram second ampere kelvin mole candela".split(): CAT[n] = "base_unit"
for n in "velocity speed acceleration force momentum energy work power pressure density area volume frequency torque charge electric_charge".split(): CAT[n.replace("_", " ")] = "derived_quantity"
for n in "newton joule watt pascal hertz coulomb".split(): CAT[n] = "derived_unit"
CAT.update({"temperature": "base_quantity"})

# ---------------------------------------------------------------- solvers: spec -> {answer, ops, alt, skill_problems}
def s_classify(sp):
    ok = []
    if isinstance(sp["target"], dict):   # e.g. {"base_quantity": 3, "base_unit": 1}: exact category counts
        for items in sp["option_items"]:
            cnt = {}
            for i in items:
                c = CAT.get(i.lower())
                if c is None: raise KeyError(i)
                cnt[c] = cnt.get(c, 0) + 1
            ok.append(all(cnt.get(k, 0) == n for k, n in sp["target"].items()) and sum(cnt.values()) == sum(sp["target"].values()) + sum(v for k, v in cnt.items() if k not in sp["target"]))
        return {"correct_set": [i for i, o in enumerate(ok) if o], "ops": 2, "alt": {}, "skill_problems": []}
    for items in sp["option_items"]:
        cats = [CAT.get(i.lower()) for i in items]
        if None in cats: raise KeyError([i for i, c in zip(items, cats) if c is None])
        ok.append(all(c == sp["target"] for c in cats))
    kinds = {c for items in sp["option_items"] for c in (CAT[i.lower()] for i in items)}
    prob = [] if {"base_unit", "derived_quantity"} <= kinds or {"base_unit"} <= kinds and len(kinds) >= 2 else ["distractors do not contrast quantity vs unit/derived"]
    return {"correct_set": [i for i, o in enumerate(ok) if o], "ops": 1, "alt": {}, "skill_problems": prob}

def s_dim_equal(sp):
    res = [dim_of(a) == dim_of(b) for a, b in sp["option_pairs"]]
    return {"correct_set": [i for i, r in enumerate(res) if r], "ops": 2, "alt": {}, "skill_problems": []}

def s_unit_scale(sp):
    val = Decimal(sp["value"]); res = Decimal(1)
    dims = {"M": 0, "L": 0, "T": 0}; dims.update(sp["dims"])
    out = val
    for k, e in dims.items():
        size = Fraction_from(sp["new_units"].get(k, "1"))
        out = out * Decimal(size.numerator) / Decimal(size.denominator) ** 1 if False else out * (Decimal(size.numerator) / Decimal(size.denominator)) ** (-e)
    ans = float(out)
    n_ops = sum(1 for k in dims if dims[k] != 0 and sp["new_units"].get(k, "1") not in ("1", 1)) + 1
    return {"value": ans, "ops": n_ops, "tol": 0.006, "alt": {}, "skill_problems": []}
def Fraction_from(s): return F(str(s))

def s_sig_figs(sp):
    its = sp["items"]; ans = []
    for it in its:
        ans.append("exact" if it.get("exact") else sf_count(it["literal"], it.get("int_trailing_significant", False)))
    classes = set()
    for it in its:
        if it.get("exact"): classes.add("exact"); continue
        l = it["literal"].lower()
        if "e" in l: classes.add("scientific")
        elif l.startswith("0.") and re.search(r"0\.0+[1-9]", l): classes.add("leading_zeros")
        if "." not in l and "e" not in l and l.endswith("0"): classes.add("integer_trailing")
        if "." in l and l.endswith("0"): classes.add("decimal_trailing")
    for it in its:
        lc = it.get("least_count_decimals")
        if lc is not None and not it.get("exact") and "e" not in it["literal"].lower():
            dec = len(it["literal"].split(".")[1]) if "." in it["literal"] else 0
            if dec != lc: classes.add("__lc_mismatch__")
    prob = [] if len(classes) >= 3 and "__lc_mismatch__" not in classes else [f"only {len(classes)} literal classes (need >=3): {sorted(classes)}"]
    return {"value": ans, "ops": 1, "alt": {"int_trailing_significant": [sf_count(i["literal"], True) if not i.get("exact") else "exact" for i in its]}, "skill_problems": prob}

def s_round(sp):
    n = sp["sig_figs"]; mode = sp["rule"]
    ans = [str(round_sf(Decimal(x), n, mode)) for x in sp["values"]]
    alt = [str(round_sf(Decimal(x), n, "half_up" if mode == "half_even" else "half_even")) for x in sp["values"]]
    prob = [] if any(a != b for a, b in zip(ans, alt)) else ["no value separates the stated rule from the alternative rule"]
    return {"value": ans, "ops": 2, "alt": {"other_rule": alt}, "skill_problems": prob}

def s_order(sp):
    x = evald(sp["expr"]); n = x.adjusted(); a = x.scaleb(-n)
    th = Decimal(str(sp["threshold"]))
    ans = n + 1 if a >= th else n
    alt = n + 1 if a >= Decimal("3.162") else n
    return {"value": ans, "ops": 2, "alt": {"log_midpoint": alt}, "meta": {"A": float(a)}, "skill_problems": [] if abs(float(a) - float(th)) > 0.3 else ["mantissa too close to the threshold"]}

def s_abs_unc(sp):
    t = sp["terms"]; nom = sum(Decimal(str(x["value"])) * x["sign"] for x in t)
    vals = []
    for signs in itertools.product((-1, 1), repeat=len(t)):
        vals.append(sum((Decimal(str(x["value"])) + s * Decimal(str(x["unc"]))) * x["sign"] for x, s in zip(t, signs)))
    half = (max(vals) - min(vals)) / 2
    alt_quad = math.sqrt(sum(float(x["unc"]) ** 2 for x in t))
    return {"value": (float(nom), float(half)), "ops": len(t), "alt": {"quadrature": (float(nom), alt_quad)}, "skill_problems": []}

def s_frac_err(sp):
    ms = sp["measured"]; ex = sp["exponents"]
    f = lambda vals: math.prod(vals[m["name"]] ** ex[m["name"]] for m in ms)
    nom = {m["name"]: float(m["value"]) for m in ms}; f0 = f(nom)
    dev = 0.0
    for signs in itertools.product((-1, 1), repeat=len(ms)):
        pt = {m["name"]: float(m["value"]) + s * float(m["unc"]) for m, s in zip(ms, signs)}
        dev = max(dev, abs(f(pt) - f0))
    first = f0 * sum(abs(ex[m["name"]]) * float(m["unc"]) / float(m["value"]) for m in ms)
    quad = f0 * math.sqrt(sum((abs(ex[m["name"]]) * float(m["unc"]) / float(m["value"])) ** 2 for m in ms))
    k = float(sp.get("constant", 1)); sc = float(sp.get("scale", 1))
    f0, first, dev, quad = f0 * k / sc, first * k / sc, dev * k / sc, quad * k / sc
    return {"value": (f0, first), "ops": 3, "alt": {"quadrature": (f0, quad), "corner_search": (f0, dev)},
            "skill_problems": [], "meta": {"corner_vs_first_order_pct": round(abs(dev - first) / first * 100, 1)}}

def s_power(sp):
    st, sol = solve_exponents(sp["target"], sp["factors"])
    prob = []
    ov = [tuple(F(str(x)) for x in o) for o in sp["option_values"]]
    if len(set(ov)) < 3: prob.append(f"options carry only {len(set(ov))} distinct exponent sets: a student can pick the answer without solving the system")
    return {"value": sol, "status": st, "ops": 3 + len(sp["factors"]) // 2, "alt": {}, "skill_problems": prob}

def atom_truth(a):
    if a["type"] == "dim_equal": return dim_of(a["a"]) == dim_of(a["b"])
    if a["type"] == "dim_homogeneous": return len({dim_of(t) for t in a["terms"]}) == 1
    raise ValueError(a["type"])

def s_ar(sp):
    prob, truth = [], {}
    for side in ("assertion", "reason"):
        atoms = sp[side].get("atoms") or []
        if atoms:
            vals = [atom_truth(a) == a["expected"] for a in atoms]
            truth[side] = all(vals) and sp[side]["truth"]
            if not all(vals): prob.append(f"{side}: an atom disagrees with the dimension table")
        else:
            truth[side] = None
    if not sp.get("shared_quantities"): prob.append("assertion and reason share no named quantity/system (relation arguable)")
    if sp.get("relation_R_explains_A") and not sp.get("bridge"): prob.append("R is meant to explain A but no single bridging step is recorded")
    A, R, ex = sp["assertion"]["truth"], sp["reason"]["truth"], sp["relation_R_explains_A"]
    idx = 0 if (A and R and ex) else 1 if (A and R) else 2 if A else 3 if R else None
    return {"value": idx, "ops": 3, "alt": {}, "skill_problems": prob, "meta": {"atoms_checked": truth}}

SOLVERS = {"classify": s_classify, "dim_equal_choice": s_dim_equal, "unit_scale": s_unit_scale, "sig_figs": s_sig_figs,
           "round_rule": s_round, "abs_uncertainty": s_abs_unc, "frac_error": s_frac_err, "order_of_magnitude": s_order,
           "power_law": s_power, "assertion_reason": s_ar}

def compare(sp, res, ci):
    """Does the solver's answer equal the keyed option, and no other option? Returns (ok, detail)."""
    k = sp["kind"]; ov = sp.get("option_values")
    if k in ("classify", "dim_equal_choice"):
        return res["correct_set"] == [ci], f"solver says correct option(s) {res['correct_set']}, key {ci}"
    if k == "assertion_reason":
        return res["value"] == ci, f"relation table gives option {res['value']}, key {ci}"
    def eq(a, b):
        if k == "unit_scale": return close(a, float(b), rel=0.006)
        if k == "sig_figs": return [str(x) for x in a] == [str(x) for x in b]
        if k == "round_rule": return [Decimal(x) for x in a] == [Decimal(x) for x in b]
        if k == "order_of_magnitude": return int(a) == int(b)
        if k == "abs_uncertainty": return close(a[0], b[0], 0.003) and close(a[1], b[1], 0.03)
        if k == "frac_error": return close(a[0], b[0], 0.003) and close(a[1], b[1], 0.03)
        if k == "power_law": return tuple(a) == tuple(F(str(x)) for x in b)
    hits = [i for i, o in enumerate(ov) if eq(res["value"], o)]
    return hits == [ci], f"solver value {res['value']}; matches options {hits}, key {ci}"

# ---------------------------------------------------------------- realism: instruments (units normalised to cm, g, s)
INSTR = {"metre_scale": dict(lc=0.1, lo=0, hi=100), "vernier_caliper": dict(lc=0.01, lo=0, hi=15),
         "screw_gauge": dict(lc=0.001, lo=0, hi=2.5), "digital_balance": dict(lc=0.01, lo=0, hi=5000),
         "stopwatch": dict(lc=0.01, lo=0, hi=3600)}
TOCM = {"cm": 1, "mm": 0.1, "m": 100}; TOG = {"g": 1, "kg": 1000, "mg": 0.001}
PLAUS = {"solid_density_kg_m3": (500, 23000), "rice_grain_mass_g": (0.01, 0.05), "wire_diameter_mm": (0.05, 10),
         "bulk_food_mass_kg": (0.1, 1000), "pendulum_period_s": (0.2, 10), "human_height_m": (0.5, 2.3),
         "rod_length_cm": (1, 200), "plate_thickness_mm": (0.1, 50), "liquid_density_kg_m3": (600, 14000), "plastic_density_kg_m3": (800, 2300), "metal_density_kg_m3": (1700, 23000)}
def realism(sp):
    out = []
    for m in sp.get("measurements", []) or []:
        if m.get("kind") != "measured": continue
        ins = INSTR.get(m["instrument"])
        if not ins: out.append(f"{m['name']}: unknown instrument {m['instrument']}"); continue
        u = m["unit"]; fac = TOCM.get(u, 1) if m["instrument"] in ("metre_scale", "vernier_caliper", "screw_gauge") else TOG.get(u, 1)
        val = Decimal(str(m["value"])) * Decimal(str(fac)); lc = Decimal(str(ins["lc"]))
        if (val / lc) != (val / lc).to_integral_value(): out.append(f"{m['name']}={m['value']} {u} is not a multiple of the {m['instrument']} least count {ins['lc']} (cm/g/s)")
        if not (ins["lo"] <= float(val) <= ins["hi"]): out.append(f"{m['name']}={m['value']} {u} is outside the {m['instrument']} range {ins['lo']}-{ins['hi']}")
        if m.get("unc") is not None and Decimal(str(m["unc"])) * Decimal(str(fac)) < lc: out.append(f"REVIEW:{m['name']}: uncertainty below the default least count of {m['instrument']} (least count not stated in the stem?)")
    for p in sp.get("plausibility", []) or []:
        rng = PLAUS.get(p["what"])
        if rng is None: out.append(f"plausibility key {p['what']!r} not in table (review)")
        elif not (rng[0] <= float(p["value"]) <= rng[1]): out.append(f"{p['what']}={p['value']} outside {rng}")
    return out

BANDS = {"L1": (1, 1), "L2": (1, 3), "L3": (2, 4), "L4": (3, 6), "L5": (4, 8)}
def difficulty(rule_level, ops):
    lo, hi = BANDS[rule_level]; return lo <= ops <= hi, f"{ops} required operations; band for {rule_level} is {lo}-{hi}"

CONVENTION_WORDS = {"sig_figs": ["trailing", "significant"], "round_rule": ["half", "even", "round"],
                    "order_of_magnitude": ["order of magnitude", "threshold", "nearest", "5"],
                    "abs_uncertainty": ["worst", "maximum", "add"], "frac_error": ["worst", "maximum", "not", "quadrature"],
                    "unit_scale": ["unit"], "power_law": ["dimension"], "dim_equal_choice": ["dimension"], "classify": ["si"],
                    "assertion_reason": []}
def numbers_in(text): return {str(float(x)).rstrip("0").rstrip(".") for x in re.findall(r"(?<![\w.])\d+(?:\.\d+)?", text.replace(",", ""))}
