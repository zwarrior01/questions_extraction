"""Move detection (tools/moves.py) on small chains, without a browser:

    ~/manim-test/.venv/bin/python experiments/solution_player/tests/test_moves.py
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "tools"))
import moves  # noqa: E402
import solspec  # noqa: E402

SPEC = {"math": {"symbols": {"r": {}, "F": {}},
                 "quantities": {"r1": {"expr": "2*r", "sym": "r_1", "role": "given", "label": ""},
                                "F1": {"expr": "F", "sym": "F_1", "role": "given", "label": ""},
                                "F2": {"expr": "F", "sym": "F_2", "role": "given", "label": ""},
                                "A1": {"expr": "pi*r1**2", "sym": "A_1", "role": "derived", "label": ""}},
                 "answer": {"expr": "1", "tex": ""}}}
M = solspec.Math(SPEC, solspec.Report("t"))
P = solspec.Printer(M)
fails = []


def case(prev, cur, kind, q=None, note=""):
    mv = moves.detect(prev, cur, M, P)
    got = mv and mv["kind"]
    ok = got == kind and (q is None or (mv and mv["q"] == q))
    print(("  ok   " if ok else "  FAIL ") + f"{prev}  ->  {cur}: {got} {mv['q'] if mv else ''} {note}")
    if not ok:
        fails.append(prev)
    return mv


case("2*F/F", "2", "cancel", note="(2F / F = 2)")
case("4/2", "2", None, note="(arithmetic: the 'compute' move, not built yet)")
case("pi*r1**2", "pi*v(r1)**2", "substitute", ["r1"])
case("F1/A1", "v(F1)/v(A1)", "substitute", ["A1", "F1"])
mv = case("(v(F1)/v(A1))*(v(A1)/v(F2))", "v(A1)/v(A1)", "cancel", ["F1", "F2"])
case("pi*r**2/(4*pi*r**2)", "1/4", "cancel", note="(pi r^2 on top and below)")
case("2*F/F", "3", None, note="(not equal: no move)")
case("F1/A1", "v(F2)/v(A1)", None, note="(F2 is not what was there: no substitution)")
case("r1*F/F", "r1", "cancel")
case("F1*r/F1", "r", "cancel", ["F1"])
print("PASS" if not fails else f"FAIL ({len(fails)})")
sys.exit(1 if fails else 0)
