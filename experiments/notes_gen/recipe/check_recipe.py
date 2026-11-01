"""Structure check for a recipe (no model, no network).  python check_recipe.py recipes/*.json   exit 1 if any problem.
Run it before committing a recipe; the expander assumes these rules hold."""
import json, re, sys
KINDS = {"formula", "calculate", "work", "text", "derive", "claims"}
ROLES = {"given", "find", "derived"}
def check(r):
    e = []
    for k in ("qid", "question", "variables", "steps", "answer"):
        if k not in r:
            e.append(f"missing {k}")
    if e:
        return e
    if not re.fullmatch(r"MIPL_Q\d{3}|TEST_\w+|[A-Z0-9_]+", r["qid"]):
        e.append("qid looks wrong")
    syms, ids = set(), set()
    for v in r["variables"]:
        for k in ("id", "sym", "meaning", "role", "colour"):
            if k not in v:
                e.append(f"variable {v.get('id', '?')} lacks {k}")
        if v.get("role") not in ROLES:
            e.append(f"variable {v.get('id')} role must be given|find|derived")
        if v.get("colour") not in range(5):
            e.append(f"variable {v.get('id')} colour must be 0 to 4")
        if v.get("role") == "given" and v.get("val", "") == "" and r.get("kind") != "derivation":
            e.append(f"given variable {v.get('id')} needs a val")
        if v["sym"] in syms or v["id"] in ids:
            e.append(f"duplicate variable {v['id']}")
        syms.add(v["sym"]); ids.add(v["id"])
        if re.fullmatch(r"[A-Za-z]", v["sym"]) and v["sym"] == "l":
            e.append("do not use the letter l as a symbol (it draws as a block); use L or ℓ-free names")
        if v["sym"].startswith("_") or " " in v["sym"]:
            e.append(f"symbol {v['sym']!r} is not allowed")
    if not any(v.get("role") == "find" for v in r["variables"]) and r.get("kind") != "conceptual":
        e.append("no variable with role find")
    for i, s in enumerate(r["steps"]):
        k = s.get("kind")
        if k not in KINDS:
            e.append(f"step {i}: kind must be one of {sorted(KINDS)}"); continue
        if k == "calculate" and ("from" not in s or s["from"] not in ids):
            e.append(f"step {i}: calculate needs from = a variable id")
        if k == "calculate" and not any(x.get("kind") == "formula" for x in r["steps"]):
            e.append(f"step {i}: calculate needs a step {{kind: formula}} somewhere before it")
        if k == "work":
            if not s.get("goal"):
                e.append(f"step {i}: work needs a goal")
            for x in s.get("variables", []):
                if x not in ids and x not in {g["sym"] for st in r["steps"] for g in st.get("gives", [])}:
                    e.append(f"step {i}: unknown variable {x}")
            for g in s.get("gives", []):
                if not all(key in g for key in ("sym", "val", "colour")):
                    e.append(f"step {i}: each gives needs sym, val, colour")
        if k == "derive":
            if not isinstance(s.get("chain"), list) or not 2 <= len(s["chain"]) <= 6:
                e.append(f"step {i}: derive chain needs 2 to 6 lines")
            else:
                for j, l in enumerate(s["chain"]):
                    if len(l.get("eq", "")) > 90:
                        e.append(f"step {i} line {j + 1}: longer than 90 characters")
                    if j and not l.get("op"):
                        e.append(f"step {i} line {j + 1}: needs an op label")
        if k == "claims":
            for j, c in enumerate(s.get("claims", [])):
                if c.get("verdict") not in ("true", "false"):
                    e.append(f"claim {j}: verdict must be true or false")
                if len(c.get("reason", "").split()) > 10:
                    e.append(f"claim {j}: reason is longer than 10 words")
                if len(c.get("text", "").split()) > 14:
                    e.append(f"claim {j}: text is longer than 14 words")
            if sum(c.get("verdict") == "true" for c in s.get("claims", [])) == 0:
                e.append("no claim is true")
        if k == "text" and not s.get("lines"):
            e.append(f"step {i}: text needs lines")
        for ln in s.get("lines", []):
            if len(re.sub(r"\$[^$]*\$|\[\[[^|]*\|", "", ln).split()) > 12:
                e.append(f"step {i}: a text line is longer than 12 words: {ln[:50]}")
    if not r["answer"].get("text"):
        e.append("answer needs text")
    return e
if __name__ == "__main__":
    bad = 0
    for p in sys.argv[1:]:
        errs = check(json.load(open(p, encoding="utf-8")))
        print(("OK   " if not errs else "FAIL ") + p)
        for x in errs:
            print("   -", x)
        bad += bool(errs)
    sys.exit(1 if bad else 0)
