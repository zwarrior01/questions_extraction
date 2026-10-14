"""Throwaway probe (Exp 3, Stage 1): can the v3 item-model machinery (common.py, verify.py layers 1-2, export.py) carry a
Laws-of-Motion item unchanged, and can a Python generator call the JS engines? No model calls; writes nothing.

    PYTHONDONTWRITEBYTECODE=1 .venv/bin/python -B probe_v3_reuse.py
"""
import json
import subprocess
import sys
from fractions import Fraction as F
from pathlib import Path

ROOT = Path(__file__).resolve().parents[7]
V3 = ROOT / "experiments" / "qb_rules" / "v3"
sys.path.insert(0, str(V3))
sys.dont_write_bytecode = True
from common import candidate, choose_distractors, assemble_options, problem, rng_for, num_tex, rel_close  # noqa: E402
import verify  # noqa: E402  (imports llm, which only loads .env; no call is made)
import export  # noqa: E402
import kb  # noqa: E402

rng = rng_for(3)

# A lift item built the v3 way: code owns the physics, the distractors are named errors.
m, a, g = F(55), F(3, 2), F(10)          # person 55 kg, lift accelerating DOWN at 1.5 m/s^2 (my numbers)
key = m * (g - a)                        # scale reading (N)
cands = [candidate(m * (g + a), "sign_of_a", "Added the acceleration although the lift accelerates downward.", 3),
         candidate(m * g, "ignores_a", "Gave the true weight: the reading is the normal force, not mg.", 3),
         candidate(m * a, "only_ma", "Took the reading as ma, the net force.", 2),
         candidate(m * (g - a) / g, "kg_reading", "Gave the reading in kg-wt instead of newtons.", 1)]
ds = choose_distractors(key, cands, rng, same=lambda x, y: rel_close(float(x), float(y), 0.03), require_any={"sign_of_a"}, balance_rank=float)
render = lambda v: f"${num_tex(float(v), 3)}\\ \\text{{N}}$"
opts, ki = assemble_options(render(key), "Correct: N = m(g - a) when the lift accelerates downward.", ds, render, rng, order="sort",
                            sort_key=lambda o: float(o["text"].strip("$").split("\\ ")[0]))
p = problem("lift_reading", "down", ["LOM-NORMAL-LIFT"], "L2", ["direction of a stated as speeding-up/slowing-down"], "lift:down",
            facts=[{"slot": "mass", "tex": "$55\\ \\text{kg}$", "meaning": "mass of the person"},
                   {"slot": "acc", "tex": "$1.5\\ \\text{m s}^{-2}$", "meaning": "size of the lift's acceleration"},
                   {"slot": "g", "tex": "$g = 10\\ \\text{m s}^{-2}$", "meaning": "g"}],
            ask="the reading of the weighing scale in newtons", ask_alternatives=["the true weight of the person", "the net force on the person"],
            must_state=[{"id": "dir", "say": "that the lift is moving down and speeding up", "any_of": ["speeding up", "speeds up", "gaining speed"]}],
            must_not_state=[{"id": "rule", "say": "that the reading is the normal force or equals m(g - a)", "patterns": [r"normal (force|reaction)", r"m\s*\(\s*g\s*-", r"apparent weight"]}],
            options=opts, key_index=ki, steps=[], brief={"situation": "a person standing on a bathroom scale in a lift", "write": ""},
            explanation_summary="", common_mistake="")
print("options:", [o["text"] for o in p["options"]], "key", ki)
print("distractor errors:", [o["error_id"] for o in p["options"]])

# A fake writer output (I wrote it; no LLM) to exercise record checks, including a deliberate leak in a second copy.
tpl_ok = "A person of mass {mass} stands on a weighing scale in a lift that is moving down and speeding up at {acc}. Take {g}. What does the scale read?"
tpl_leak = tpl_ok.replace("What does", "The scale shows the normal force. What does")
for name, tpl in (("clean", tpl_ok), ("leak", tpl_leak)):
    import realize  # noqa: E402
    stem = realize.fill(tpl, p)
    rec = verify.record_checks(p, {"template": tpl, "stem": stem})
    gen = verify.generic_checks(stem, [o["text"] for o in p["options"]], ki)
    print(name, {k: s for k, (s, _) in rec.items()}, "| generic flags:", [k for k, (s, _) in gen.items() if s == "flag"])

q = export.to_q_obj({"problem": {**p, "steps": []}, "realized": {"stem": realize.fill(tpl_ok, p)}, "seed": 3, "decision": {"status": "auto_pass"}}, 1)
print("export ok, keys:", sorted(q)[:6], "... answer", q["correct_answer"])

# kb: LOM quantities already present with their commonly mistaken dimensions
print("kb quantities useful for LOM:", [k for k in ("force", "tension", "momentum", "impulse", "spring constant", "acceleration") if k in kb.Q])

# Python -> Node bridge: figtools.js compute (existing CLI), used here on a pulley case
fig = {"tool": "pulley_blocks", "params": {"m1": 3, "m2": 2, "mu_k": 0.2, "g": 10}}
out = subprocess.run(["node", str(ROOT / "experiments/notes_gen/figtools.js"), "compute", "-"], input=json.dumps(fig), capture_output=True, text=True)
print("figtools compute from Python:", out.stdout.strip()[:200], out.stderr.strip()[:200])
