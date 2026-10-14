"""Validate the executable error operators (operators.py). No model calls.

    python test_operators.py   -> evidence/outputs/operators_report.json (+ a printed summary); exit 1 on a failed check

Checks per case:
  1. HAND     the key formula reproduces the hand-worked value (relative error < 1e-5)
  2. VALID    the worked case satisfies the physical-validity predicate
  3. DISTINCT on the worked case, every operator differs from the key by >= 5% and is finite
Measured (not pass/fail) over 2000 random valid samples per case:
  4. key_collision_rate     share of samples where the operator is within 5% of the key (cannot be a distractor there)
  5. pair_collision_rate    for each pair of operators, share within 5% of each other (one question cannot tell the
                            two mistakes apart there)
  6. valid_rate             share of sampled parameter sets that pass the validity predicate
"""
import json
import math
import random
import zlib
import sys
from itertools import combinations
from pathlib import Path

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE))
from operators import CASES  # noqa: E402

TOL = 0.05


def close(a, b):
    if a is None or b is None or not (math.isfinite(a) and math.isfinite(b)):
        return False
    scale = max(abs(a), abs(b), 1e-9)
    return abs(a - b) / scale < TOL


def main():
    report, failures = [], []
    for c in CASES:
        p = c["params"]
        k = c["key"](p)
        row = {"case": c["id"], "skill": c["skill"], "desc": c["desc"], "unit": c["unit"], "key_worked": k, "hand": c["hand"], "ops": {}}
        if abs(k - c["hand"]) > 1e-5 * max(1, abs(c["hand"])):
            failures.append(f"{c['id']} HAND: key {k} != hand {c['hand']}")
        if not c["valid"](p):
            failures.append(f"{c['id']} VALID: worked case fails its validity predicate")
        for oid, f in c["ops"].items():
            v = f(p)
            ok = math.isfinite(v) and not close(v, k)
            row["ops"][oid] = {"worked": v, "distinct_on_worked": ok, "declared_weak": c["weak"].get(oid), "unit": c["op_units"].get(oid, c["unit"])}
            if not ok and not (oid in c["weak"] and math.isfinite(v)):
                failures.append(f"{c['id']} DISTINCT: op {oid} = {v} vs key {k} on the worked case")
        rng = random.Random(zlib.crc32(c["id"].encode()))  # deterministic (hash() is salted per run)
        samples = [c["sample"](rng) for _ in range(2000)]
        valid = [s for s in samples if c["valid"](s)]
        row["valid_rate"] = round(len(valid) / len(samples), 3)
        for oid, f in c["ops"].items():
            hits = sum(close(f(s), c["key"](s)) for s in valid)
            row["ops"][oid]["key_collision_rate"] = round(hits / len(valid), 3) if valid else None
        row["pair_collision_rate"] = {}
        for (a, fa), (b, fb) in combinations(c["ops"].items(), 2):
            hits = sum(close(fa(s), fb(s)) for s in valid)
            row["pair_collision_rate"][f"{a}~{b}"] = round(hits / len(valid), 3) if valid else None
        report.append(row)
    out = HERE / "evidence" / "outputs" / "operators_report.json"
    out.write_text(json.dumps({"tolerance": TOL, "cases": report, "failures": failures}, indent=1))
    n_ops = sum(len(c["ops"]) for c in CASES)
    print(f"{len(CASES)} cases, {n_ops} operators, {len({c['skill'] for c in CASES})} skills; failures: {len(failures)}")
    for f in failures:
        print("  FAIL", f)
    weak = [(r["case"], o, v["key_collision_rate"], "declared" if v["declared_weak"] else "") for r in report for o, v in r["ops"].items() if (v["key_collision_rate"] or 0) >= 0.10]
    print(f"operators within 5% of the key in >= 10% of valid samples: {len(weak)}")
    for w in weak:
        print("  ", w)
    pairs = [(r["case"], k, v) for r in report for k, v in r["pair_collision_rate"].items() if (v or 0) >= 0.10]
    print(f"operator pairs indistinguishable in >= 10% of valid samples: {len(pairs)}")
    for w in pairs:
        print("  ", w)
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
