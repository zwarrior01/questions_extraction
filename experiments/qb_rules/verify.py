"""Automated gates for pilot drafts (local, no model call). Manual physics review is separate and recorded by hand.

    python experiments/qb_rules/verify.py UM muse
Gates: Q02 schema, Q04 one correct option / distinct options, Q03 calc expressions (safe arithmetic only),
Q06 assumptions present, Q10 readable (no TODO/empty, balanced $), Q12 similarity to the existing bank (3-word shingles).
"""
import ast, json, math, sys, re
from pathlib import Path
HERE = Path(__file__).parent
OPS = {ast.Add: lambda a, b: a + b, ast.Sub: lambda a, b: a - b, ast.Mult: lambda a, b: a * b, ast.Div: lambda a, b: a / b,
       ast.Pow: lambda a, b: a ** b, ast.USub: lambda a: -a}
FN = {"sqrt": math.sqrt, "log10": math.log10, "log": math.log, "sin": math.sin, "cos": math.cos, "abs": abs}

def ev(n):
    if isinstance(n, ast.Constant) and isinstance(n.value, (int, float)): return n.value
    if isinstance(n, ast.BinOp) and type(n.op) in OPS: return OPS[type(n.op)](ev(n.left), ev(n.right))
    if isinstance(n, ast.UnaryOp) and type(n.op) in OPS: return OPS[type(n.op)](ev(n.operand))
    if isinstance(n, ast.Call) and isinstance(n.func, ast.Name) and n.func.id in FN: return FN[n.func.id](*[ev(a) for a in n.args])
    raise ValueError("disallowed expression")

def shingles(t):
    w = re.findall(r"[a-z0-9]+", t.lower()); return {" ".join(w[i:i + 3]) for i in range(len(w) - 2)}

def check(d, bank):
    f = {}
    need = ("stem", "options", "correct_index", "solution_steps", "distractor_rationales", "assumptions", "question_type")
    f["Q02_schema"] = all(k in d for k in need) and isinstance(d.get("options"), list) and len(d["options"]) == 4 \
        and isinstance(d.get("correct_index"), int) and 0 <= d["correct_index"] <= 3
    opts = [str(o).strip().lower() for o in d.get("options", [])]
    f["Q04_distinct_options"] = len(set(opts)) == len(opts) == 4
    f["Q06_assumptions"] = bool(d.get("assumptions"))
    f["Q10_readable"] = all(isinstance(s, str) and "TODO" not in s and s.strip() for s in [d.get("stem", "")] + d.get("options", [])) \
        and all(str(s).count("$") % 2 == 0 for s in [d.get("stem", "")] + d.get("options", []) + d.get("solution_steps", []))
    bad = []
    for c in d.get("calc") or []:
        try:
            v = ev(ast.parse(str(c["expr"]), mode="eval").body); e = float(c["expected"]); tol = float(c.get("tol", 1e-3))
            if not (abs(v - e) <= tol * max(abs(e), 1e-12)): bad.append(f'{c["expr"]} = {v:.6g} ≠ {e}')
        except Exception as ex: bad.append(f'{c.get("expr")}: {ex}')
    f["Q03_calc"] = not bad and bool(d.get("calc"))
    f["calc_problems"] = bad
    s = shingles(d.get("stem", "") + " " + " ".join(map(str, d.get("options", []))))
    best = 0
    for t in bank:
        b = shingles(t)
        if s and b: best = max(best, len(s & b) / len(s | b))
    f["Q12_max_similarity_to_bank"] = round(best, 2)
    return f

if __name__ == "__main__":
    ch, who = sys.argv[1], sys.argv[2]
    bankf = HERE / "out" / f"{ch}.bank_text.json"
    bank = json.loads(bankf.read_text()) if bankf.exists() else []
    data = json.loads((HERE / "out" / f"{ch}.{who}.drafts.json").read_text())
    rep = []
    for x in data["drafts"]:
        r = {"rule_id": x["rule_id"], "parsed": bool(x["draft"])}
        if x["draft"]: r.update(check(x["draft"], bank))
        rep.append(r)
        print(json.dumps(r, ensure_ascii=False))
    (HERE / "out" / f"{ch}.{who}.gates.json").write_text(json.dumps(rep, indent=1, ensure_ascii=False))
