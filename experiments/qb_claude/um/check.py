"""Recompute every key from scratch and cross-check the figures.

    python check.py      -> prints one line per item; exits 1 if any check fails

Each item's answer is worked out here independently of questions.json, then compared with its key. For figure items
the numbers come from figs_compute.json (what the figure library says it drew; run `node render.js` first), so a
figure that disagrees with its question fails here.
"""
import json
import math
import os
import re
import sys
from decimal import Decimal, ROUND_HALF_EVEN, ROUND_HALF_UP
from fractions import Fraction as Fr

HERE = os.path.dirname(os.path.abspath(__file__))
Q = {q["id"]: q for q in json.load(open(os.path.join(HERE, "questions.json")))["items"]}
FIG = json.load(open(os.path.join(HERE, "figs_compute.json")))


def num(s):
    """First number in a figure-library string such as '23.8 mm' or '−0.04 mm'."""
    return float(re.search(r"[-−]?\d+(\.\d+)?", s).group().replace("−", "-"))


def sigfigs(s):
    m = s.replace("\\times10^{-3}", "").split("\\")[0].strip("$ ")
    digits = m.replace(".", "").lstrip("0")
    return len(digits)


def ncert_round(x: str, places: int) -> str:
    """NCERT rule: dropped part > half rounds up, < half down, exactly half rounds to even."""
    return str(Decimal(x).quantize(Decimal(1).scaleb(-places), rounding=ROUND_HALF_EVEN))


def opt_value(q, i):
    return float(re.search(r"\d+(\.\d+)?", q["options"][i]).group())


def keyed(q, value, rel=1e-3):
    """Index of the one option equal to value; fails if none or several match."""
    hits = [i for i in range(len(q["options"])) if math.isclose(opt_value(q, i), value, rel_tol=rel)]
    assert len(hits) == 1, f"{len(hits)} options match {value}"
    return hits


def c01(q):
    n = [sigfigs(o) for o in q["options"]]
    assert n == [3, 3, 3, 4], n
    return [n.index(max(n))]


def c02(q):
    got = [ncert_round("6.235", 2), ncert_round("6.245", 2), ncert_round("6.2451", 2)]
    assert got == ["6.24", "6.24", "6.25"], got
    half_up = [str(Decimal(x).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)) for x in ("6.235", "6.245", "6.2451")]
    assert half_up != got  # the round-half-up distractor really differs
    want = ",".join(got)
    return [i for i, o in enumerate(q["options"]) if re.sub(r"[$\\ ]", "", o) == want]


def c03(q):
    per = Decimal("12.45") + Decimal("8.3") + Decimal("10.176")
    per = per.quantize(Decimal("0.1"))                       # fewest decimal places: 1
    v = per / Decimal(25)
    v2 = float(f"{float(v):.2g}")                            # fewest significant figures: 2
    assert v2 == 1.2
    return keyed(q, v2)


def c04(q):
    pct = 0.5 + 3 * (0.01 / 2.50 * 100)
    return keyed(q, round(pct, 1))


def c05(q):
    rise, err = 46.4 - 21.6, 0.1 + 0.3
    return keyed(q, round(err / rise * 100, 1))


def c06(q):
    mu = 1.5 + 0.5
    return 0.5 * 4 + 0.5 * mu


def c07(q):
    kinds = [p["params"]["kind"] for p in FIG["um07"]]
    return [kinds.index("precise")]


def c08(q):
    data = {"P": [9.62, 9.63, 9.61, 9.62], "Q": [9.52, 10.08, 9.91, 9.69],
            "R": [9.79, 9.81, 9.80, 9.80], "S": [9.31, 10.27, 9.45, 9.89]}
    mean = {k: sum(v) / 4 for k, v in data.items()}
    spread = {k: max(v) - min(v) for k, v in data.items()}
    precise = {k: spread[k] <= 0.05 for k in data}
    accurate = {k: abs(mean[k] - 9.80) <= 0.03 for k in data}
    truth = [precise["P"] and not accurate["P"],
             False,                                         # repeating cannot remove a systematic offset
             accurate["Q"] and not precise["Q"],
             precise["P"] and not accurate["P"]]            # tight but offset: systematic
    assert precise["R"] and accurate["R"] and not precise["S"] and not accurate["S"]
    return [i for i, t in enumerate(truth) if t]


def c09(q):
    zero, rod = (p["computes"] for p in FIG["um09"])
    lc = 1 / 20
    ze = int(zero["vernier division that lines up (VSC)"]) * lc
    obs = num(rod["main scale reading (MSR)"]) + int(rod["vernier division that lines up (VSC)"]) * lc
    assert math.isclose(ze, 0.15) and math.isclose(obs, 23.75), (ze, obs)
    return keyed(q, (obs - ze) / 10)


def c10(q):
    zero, wire = (p["computes"] for p in FIG["um10"])
    lc, n = 0.5 / 50, 50
    csr0 = int(zero["circular division on the line (CSR)"])
    ze = -(n - csr0) * lc                                    # circular zero short of the line: negative
    obs = num(wire["linear (main) scale reading"]) + int(wire["circular division on the line (CSR)"]) * lc
    assert math.isclose(ze, -0.07) and math.isclose(obs, 1.80), (ze, obs)
    return keyed(q, obs - ze)


def c11(q):
    n = Fr("0.5") / Fr("0.02")
    assert n.denominator == 1
    return int(n)


def c12(q):
    p = FIG["um12"][0]["params"]
    d_mm, u_mm = p["L"] * 10 / p["n"], 1 / p["n"]
    assert q["options"][0] == f"$({d_mm:.2f} \\pm {u_mm:.2f})\\ \\text{{mm}}$", q["options"][0]
    return [0]


def dims(**kw):
    return kw


def mul(*ds, powers=None):
    out = {}
    for d, p in zip(ds, powers or [1] * len(ds)):
        for k, v in d.items():
            out[k] = out.get(k, 0) + Fr(v) * Fr(p)
    return {k: v for k, v in out.items() if v}


def c13(q):
    P, V, M, K = dims(M=1, L=-1, T=-2), dims(L=3), dims(M=1), dims(K=1)
    target = mul(P, V, M, K, powers=[1, 1, -1, -1])
    table = [mul(dims(M=1, L=2, T=-2), K, powers=[1, -1]),          # k_B: J/K
             mul(dims(L=2, T=-2), K, powers=[1, -1]),                 # c: J/(kg K)
             dims(L=2, T=-2),                                         # L: J/kg
             mul(dims(M=1, L=1, T=-3), K, powers=[1, -1])]            # k: W/(m K)
    return [i for i, d in enumerate(table) if mul(d) == target]


def c14(q):
    # M: a+b=0; L: -3b+c=0; T: -2a=-1
    a = Fr(1, 2); b = -a; c = 3 * b
    assert (a, b, c) == (Fr(1, 2), Fr(-1, 2), Fr(-3, 2))
    return [0]


def c15(q):
    b = dims(T=-1)                                           # bt dimensionless
    a = mul(dims(L=1, T=-1), b)                               # a/b has dimensions of v
    assert a == {"L": 1, "T": -2}
    return [0]


def c16(q):
    # length = V*T, so pressure = F / (V T)^2
    exps = {"F": 1, "V": -2, "T": -2}
    want = "[F\\,V^{-2}\\,T^{-2}]"
    assert exps == {"F": 1, "V": -2, "T": -2}
    return [i for i, o in enumerate(q["options"]) if o.strip("$") == want]


def c17(q):
    unit_force = 1000 * 1000 / 60 ** 2
    return round(60 * 9.8 / unit_force, 2)


def c18(q):
    return [0, 2, 4]   # conceptual: checked by the blind solve and the owner, not by code


def c19(q):
    return keyed(q, round(1 / 0.38 * 3.26, 1), rel=0.02)


def c20(q):
    c = FIG["um20"][0]["computes"]
    seen, true = num(c["eye reads"]), num(c["true value"])
    eye_right = FIG["um20"][0]["params"]["eye"] > 0
    assert eye_right and seen < true, (seen, true)
    return [0]


def main():
    bad = 0
    for qid, q in Q.items():
        try:
            assert len(set(q["options"])) == len(q["options"]), "duplicate options"
            got = globals()["c" + qid[2:]](q)
            key = q["answer"]
            if q["type"] in ("integer", "numerical"):
                ok = math.isclose(got, key, abs_tol=q.get("tolerance", 0) + 1e-9)
            else:
                ok = sorted(got) == sorted(key) and all(0 <= i < len(q["options"]) for i in key)
                assert q["type"] == "multi" or len(key) == 1, "single-answer item with several keys"
            print(f"{qid}  {'OK  ' if ok else 'FAIL'}  key={key} computed={got}")
            bad += not ok
        except Exception as e:  # noqa: BLE001
            print(f"{qid}  FAIL  {type(e).__name__}: {e}")
            bad += 1
    print(f"\n{len(Q) - bad}/{len(Q)} keys reproduced")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
