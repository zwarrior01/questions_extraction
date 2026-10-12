"""Offline tests for the v3 item models (no model calls). Run: python -m pytest -q test_models.py  (or python test_models.py)

Every model, every variant, many seeds: the key is among the options and re-derivable, options are distinct, every
rendered slot and option is valid TeX for the app (balanced $, no TeX outside maths), no tuple-valued key is the
component-wise majority, and the knowledge-base relations still validate.
"""
import re
import sys
from fractions import Fraction as F
from pathlib import Path

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE)); sys.path.insert(0, str(HERE / "models"))
import kb  # noqa: E402
from common import rng_for, majority_tuple  # noqa: E402
import dim_power, unit_sys, err_prop, abs_unc, sigfig, dim_const, dim_equiv  # noqa: E402

VARIANTS = {dim_power: ["exponents", "one_exponent", "drops_out"], unit_sys: ["forward", "reverse", "base_unit"],
            err_prop: ["percent", "absolute", "dominant", "budget", "relative"], abs_unc: ["abs", "multiplier", "pct_difference"],
            sigfig: ["product", "sum", "mixed"], dim_const: ["lin_quad", "shift_recip", "exp_decay", "sine", "quad_over", "wave"],
            dim_equiv: ["same", "not_same"]}
SEEDS = range(40)


def tex_ok(t):
    if t.count("$") % 2:
        return False
    bare = re.sub(r"\$[^$]*\$", " ", t)
    return not re.search(r"\\[a-zA-Z]+|\\,|\^\{|_\{", bare)


def items():
    for m, vs in VARIANTS.items():
        for v in vs:
            for s in SEEDS:
                p = m.generate(rng_for(s), variant=v)
                yield m.__name__, v, s, p


def test_relations_validate():
    assert kb.validate() == []


def test_every_variant_generates():
    missing = {(m.__name__, v) for m, vs in VARIANTS.items() for v in vs if not any(m.generate(rng_for(s), variant=v) for s in range(10))}
    assert not missing, missing


def test_items_well_formed():
    bad = []
    for name, v, s, p in items():
        if p is None:
            continue
        texts = [o["text"] for o in p["options"]]
        if len(texts) != 4 or len(set(texts)) != 4:
            bad.append((name, v, s, "options not 4 distinct", texts))
        if sum(o["is_key"] for o in p["options"]) != 1 or not p["options"][p["key_index"]]["is_key"]:
            bad.append((name, v, s, "key flag"))
        for t in texts + [f["tex"] for f in p["facts"]]:
            if not tex_ok(t):
                bad.append((name, v, s, "tex", t))
            if re.search(r"\bNone\b|\bnan\b|\binf\b", t):
                bad.append((name, v, s, "bad value", t))
        if p["level_target"] not in ("L1", "L2", "L3", "L4", "L5"):
            bad.append((name, v, s, "level"))
    assert not bad, bad[:10]


def test_dim_power_key_rederived():
    for s in SEEDS:
        p = dim_power.generate(rng_for(s), variant="exponents")
        rel = next(r for r in kb.RELATIONS if r["id"] == p["signature"].split(":")[2])
        st, sol, _ = kb.solve_exponents(kb.qdim(rel["target"]), [kb.qdim(f) for f in rel["factors"]])
        want = ",\\ ".join(f"{'abc'[i]} = " + (str(x.numerator) if x.denominator == 1 else f"{'-' if x < 0 else ''}\\tfrac{{{abs(x.numerator)}}}{{{x.denominator}}}") for i, x in enumerate(sol))
        assert p["options"][p["key_index"]]["text"] == f"${want}$"
        tuples = []
        for o in p["options"]:
            vals = re.findall(r"= (-?\\tfrac\{\d+\}\{\d+\}|-?\d+)", o["text"])
            tuples.append(tuple(F(x.replace("\\tfrac{", "").replace("}{", "/").replace("}", "")) for x in vals))
        maj = majority_tuple(tuples)
        assert not (all(m is not None for m in maj) and maj == tuples[p["key_index"]]), (s, tuples)


def test_unit_sys_key_rederived():
    for s in SEEDS:
        p = unit_sys.generate(rng_for(s), variant="forward")
        q = p["signature"].split(":")[2]
        d = kb.qdim(q)
        val = F(re.search(r"= ([\d.]+)(?:\\times 10\^\{(-?\d+)\})?", p["facts"][1]["tex"]).group(1))
        m = re.search(r"= ([\d.]+)(?:\\times 10\^\{(-?\d+)\})?", p["facts"][1]["tex"])
        val = F(m.group(1)) * (F(10) ** int(m.group(2)) if m.group(2) else 1)
        sizes = {}
        for b, name in (("M", "mass"), ("L", "length"), ("T", "time")):
            mm = re.search(rf"unit of {name} is \$([\d.]+)\\ \\text\{{(\w+)\}}", p["facts"][2]["tex"])
            if mm:
                conv = {"kg": 1, "g": F(1, 1000), "m": 1, "cm": F(1, 100), "s": 1}[mm.group(2)]
                sizes[b] = F(mm.group(1)) * conv
        n2 = val
        for b in "MLT":
            e = d[kb.BASE.index(b)]
            if e:
                n2 *= sizes[b] ** (-e)
        key_text = p["options"][p["key_index"]]["text"].strip("$")
        km = re.match(r"([\d.]+)(?:\\times 10\^\{(-?\d+)\})?", key_text)
        shown = float(km.group(1)) * (10 ** int(km.group(2)) if km.group(2) else 1)
        assert abs(shown - float(n2)) <= 0.006 * abs(float(n2)), (s, key_text, float(n2))


def test_err_prop_implied_values_realistic():
    import err_prop
    for v in ("percent", "absolute", "dominant", "budget"):
        for s in SEEDS:
            p = err_prop.generate(rng_for(s), variant=v)
            fid = p["signature"].split(":")[2]
            if fid not in err_prop.IMPLIED or v == "budget":
                continue  # a budget item omits one value, so nothing is implied
            vals = {}
            for f in p["facts"][1:]:
                m = re.match(r"\$\\?(\w+) = \(([\d.]+)", f["tex"])
                if m:
                    vals[m.group(1)] = float(m.group(2))
            fn, lo, hi = err_prop.IMPLIED[fid]
            z = fn(vals)
            assert lo <= z <= hi, (v, s, fid, vals, z)


if __name__ == "__main__":
    import inspect
    fails = 0
    for name, fn in list(globals().items()):
        if name.startswith("test_") and inspect.isfunction(fn):
            try:
                fn(); print("ok  ", name)
            except AssertionError as e:
                fails += 1; print("FAIL", name, str(e)[:900])
    sys.exit(1 if fails else 0)
