"""Check the topic items (items/*.json) against code.

    python check2.py            -> one line per item; exits 1 if any coded check fails

An item may carry `calc`, a Python expression worked out independently of the key:
  - a number: for numerical/integer items it must equal the key (within `tolerance`); for option items exactly one
    option's first number must equal it, and that option must be the key;
  - a Dim (D(M=1, L=-1, T=-2)): every option is parsed as a dimensional formula, and the options that match must be
    exactly the keyed ones (works for single and multi-correct);
  - a list of option indices: compared with the key directly.
`FIG[key]` gives the figure library's own numbers for a figure, so a figure that disagrees with its item fails.
Items without `calc` are conceptual; they are counted as "not code-checked" and rely on the blind solve and review.
Also checked for every item: distinct options, keys in range, single-answer types have one key.
"""
import decimal
import glob
import json
import math
import os
import re
import sys
from fractions import Fraction as Fr

HERE = os.path.dirname(os.path.abspath(__file__))
FIG = {k: [p["computes"] for p in v] for k, v in json.load(open(os.path.join(HERE, "figs_compute.json"))).items()}
SINGLE = {"mcq", "assertion_reason", "statements", "match_list"}


class Dim(dict):
    def __mul__(self, o):
        out = Dim(self)
        for k, v in o.items():
            out[k] = out.get(k, 0) + v
        return Dim({k: v for k, v in out.items() if v})

    def __truediv__(self, o):
        return self * o ** -1

    def __pow__(self, n):
        return Dim({k: v * Fr(n) for k, v in self.items() if v * Fr(n)})


def D(**kw):
    return Dim({k: Fr(v) for k, v in kw.items() if v})


def parse_dim(s):
    s = re.sub(r"[\s$\\,]|\\,", "", s)
    m = re.fullmatch(r"\[(.*)\]", s)
    if not m:
        return None
    body = m.group(1)
    if body in ("", "M^{0}L^{0}T^{0}", "dimensionless"):
        return Dim()
    out = Dim()
    pos = 0
    for t in re.finditer(r"([MLTAK])(?:\^\{?(-?\d+(?:/\d+)?)\}?)?", body):
        if t.start() != pos:
            return None
        pos = t.end()
        e = Fr(t.group(2) or 1)
        if e:
            out[t.group(1)] = out.get(t.group(1), 0) + e
    return out if pos == len(body) else None


def first_number(s):
    s = s.replace("\\times10^{", "e").replace("\\times 10^{", "e").replace("−", "-")
    m = re.search(r"-?\d+(?:\.\d+)?(?:e-?\d+)?", s.replace("}", ""))
    return float(m.group()) if m else None


def num(s):
    return float(re.search(r"[-−]?\d+(\.\d+)?", s).group().replace("−", "-"))


def check(q):
    opts = q.get("options", [])
    assert len(set(opts)) == len(opts), "duplicate options"
    t = q["type"]
    key = q["answer"]
    if t in SINGLE:
        assert isinstance(key, list) and len(key) == 1, "single-answer type needs one key"
    if t in SINGLE | {"multi"}:
        assert all(0 <= i < len(opts) for i in key), "key out of range"
    if t == "assertion_reason":
        assert len(opts) == 4
    if "calc" not in q:
        return None
    got = eval(q["calc"], {"math": math, "decimal": decimal, "D": D, "FIG": FIG, "num": num, "Fr": Fr})
    if isinstance(got, Dim):
        dims = [parse_dim(o) for o in opts]
        assert all(d is not None for d in dims), f"unparsed option: {[o for o, d in zip(opts, dims) if d is None]}"
        hits = [i for i, d in enumerate(dims) if d == got]
        return sorted(hits) == sorted(key), f"dims {dict(got)} match options {hits}"
    if isinstance(got, list):
        return sorted(got) == sorted(key), f"computed {got}"
    if t in ("numerical", "integer"):
        return math.isclose(got, key, abs_tol=q.get("tolerance", 0) + 1e-9), f"computed {got:.6g}"
    vals = [first_number(o) for o in opts]
    hits = [i for i, v in enumerate(vals) if v is not None and math.isclose(v, got, rel_tol=q.get("rel", 2e-3))]
    return hits == key, f"computed {got:.6g}, matching options {hits}"


def main():
    items = [q for f in sorted(glob.glob(os.path.join(HERE, "items", "*.json"))) for q in json.load(open(f))]
    ok = fail = skip = 0
    for q in items:
        try:
            r = check(q)
            if r is None:
                skip += 1
                print(f"{q['id']:7} --    conceptual (no code check)")
                continue
            good, why = r
        except Exception as e:  # noqa: BLE001
            good, why = False, f"{type(e).__name__}: {e}"
        ok += good
        fail += not good
        print(f"{q['id']:7} {'OK  ' if good else 'FAIL'}  {why}")
    print(f"\n{len(items)} items: {ok} code-checked OK, {fail} failed, {skip} conceptual")
    sys.exit(1 if fail else 0)


if __name__ == "__main__":
    main()
