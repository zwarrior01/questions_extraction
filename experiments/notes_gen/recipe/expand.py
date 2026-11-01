"""Recipe -> player steps.  python expand.py recipes/cylinder.json
The cheap model (Terra) turns each `calculate` step into maths blocks; node validates them (calc_lines refuses a line whose
value differs); a second call checks the expanded answer against the recipe's answer. Given / Find / Formula are built by code."""
import json, os, re, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
MAIN = "/home/san/projects/questions_extraction"
sys.path.insert(0, MAIN)
from dotenv import load_dotenv
load_dotenv(os.path.join(MAIN, "backend", ".env")); load_dotenv(os.path.join(MAIN, ".env"))
from openai import OpenAI
MODEL, TRIES = "gpt-5.6-terra", 3
HEX = ["#2F5BB7", "#B7791F", "#7A4FB0", "#C0392B", "#1E7B4E"]   # blue amber purple red green, the order of `colour` 0 to 4

EXPAND = """You write the working for ONE calculation step of a physics solution as blocks for a drawing tool. Return ONLY JSON:
{{"blocks":[{{"tool":"formula_sub","params":{{...}}}},{{"tool":"calc_lines","params":{{...}}}}]}}

Question: {question}
Formula: {latex}   ({why})
Variables (use these values and colours exactly, never change a value): {variables}
Constants: {constants}
Find: {find}

Block 1, formula_sub: the formula written with symbols, then the same formula with the values put in.
 {{"lhs":"<symbol being found>","tokens":[...],"vars":[{{"sym":"r","val":"2","c":0}}, ...]}}
 - tokens = the right side in order. A symbol is a name from vars; "r^2" means that symbol squared (power 2 to 4 only). Anything else is an operator
   token: "+", "−", "×", "/". Two symbols side by side are a product. Constants such as π are also vars: {{"sym":"π","val":"π","c":0}}.
 - A plain number that is part of the formula (the 1/2 in 1/2 m v^2, the 2 in 2 π r) is a token written as text: "1/2", "2". NEVER make a variable for it.
 - A stacked fraction is the token {{"frac":[[numerator tokens],[denominator tokens]]}}, a square root is {{"sqrt":[tokens]}}. Use them whenever the formula
   has a fraction bar or a root, e.g. R = u^2 sin2θ / g is tokens [{{"frac":[["u^2","S"],["g"]]}}] with S standing for sin 2θ (a var whose val is the number).
 - A trig value or other function result is a var too: {{"sym":"S","val":"1/2"}}; say in calc lines only numbers.
 - c = the variable's colour number from the list above (constants use c 3). At most 8 vars, at most 12 tokens.
Block 2, calc_lines: the arithmetic written line by line. 2 to 6 lines, the FIRST line is the formula with the numbers put in (same order as the tokens),
 each next line is the line above worked ONE step further, the LAST line is the final value. {{"lhs":"V","unit":"m³","lines":["π × 2^2 × 3","π × 4 × 3","12π"]}}
 - Only numbers, π, + − × ÷ /, brackets and ^ with a whole power 2 to 4. No letters, no units inside the lines, no decimals unless the data has them.
 - If the formula has a fraction bar, keep it in line 1 as a fraction with brackets: (20^2 × 1/2)/10, not 20^2 × 1/2 ÷ 10.
 - Keep π as the symbol π unless the question asks for a number. Do not round. Every line must have exactly the same value.
 - Put the unit of the find quantity in "unit". Write negatives in brackets: 3 × (−2).
If a fraction is divided by a fraction, add a third block {{"tool":"frac_div","params":{{"n":"1","d":"1/2","lhs":"..."}}}} before the calc_lines that uses it."""
CHECK = """Two answers to the same physics question. A: {a}   B: {b}
Are they the same quantity (same value and same units, equivalent form, e.g. 20/10 = 2, 200 cm/s = 2 m/s, 12π = 37.7 within rounding)?
Return ONLY JSON: {{"same":true|false,"reason":"<=15 words","display":"the neatest form to show"}}"""


def call(client, prompt, effort="low"):
    r = client.chat.completions.create(model=MODEL, reasoning_effort=effort, max_completion_tokens=6000,
                                       messages=[{"role": "user", "content": prompt}])
    t = r.choices[0].message.content or ""
    m = re.search(r"\{.*\}", t, re.S)
    return json.loads(m.group(0)) if m else {}


def node_validate(blocks):
    p = subprocess.run(["node", os.path.join(HERE, "validate_blocks.js")], input=json.dumps(blocks), capture_output=True, text=True)
    if p.returncode:
        raise RuntimeError(p.stderr[-400:])
    return json.loads(p.stdout)


def flat(ts):
    for t in ts:
        if isinstance(t, dict):
            for sub in (t.get("frac") or [t.get("sqrt") or []]):
                yield from flat(sub)
        else:
            yield t


def beats(b):
    p = b["params"]
    return {"calc_lines": len(p.get("lines", [])), "formula_sub": len([t for t in flat(p.get("tokens", [])) if re.sub(r"\^[2-4]$", "", str(t)) in {v["sym"] for v in p.get("vars", [])}]),
            "frac_div": 4, "trig_value": 2}.get(b["tool"], 2)


def static_check(blocks, recipe):
    """Things the tool validators cannot know: values must match the recipe, the last line must be one value."""
    errs = []
    by = {v["sym"]: v for v in recipe["variables"]}
    for b in blocks:
        if b["tool"] == "formula_sub":
            for v in b["params"].get("vars", []):
                if v["sym"] in by and by[v["sym"]]["val"] and str(by[v["sym"]]["val"]) != str(v["val"]):
                    errs.append(f"{v['sym']} must be {by[v['sym']]['val']}, not {v['val']}")
    for b in blocks:
        if b["tool"] == "formula_sub":
            names = {v["sym"] for v in b["params"].get("vars", [])}
            def leaves(ts):
                for t in ts:
                    if isinstance(t, dict):
                        for sub in (t.get("frac") or [t.get("sqrt") or []]):
                            yield from leaves(sub)
                    else:
                        yield str(t)
            for t in leaves(b["params"].get("tokens", [])):
                base = re.sub(r"\^[2-4]$", "", t)
                if re.search(r"[A-Za-zα-ωΑ-Ω]", base) and base not in names:
                    errs.append(f"token {t} is a letter but not in vars")
    return errs


def expand_calc(client, recipe, step):
    find = next(v for v in recipe["variables"] if v["id"] == step["from"])
    formula = next(s for s in recipe["steps"] if s["kind"] == "formula")
    prompt = EXPAND.format(question=recipe["question"], latex=formula["latex"], why=formula.get("why", ""),
                           variables=json.dumps([{k: v[k] for k in ("sym", "meaning", "val", "unit", "colour")} for v in recipe["variables"] if v["role"] != "find"], ensure_ascii=False),
                           constants=json.dumps(recipe.get("constants", []), ensure_ascii=False), find=f"{find['sym']} ({find['meaning']}, unit {find['unit']})")
    err = ""
    for a in range(TRIES):
        out = call(client, prompt + (f"\n\nYour last answer was refused: {err}\nFix it." if err else ""))
        blocks = out.get("blocks", [])
        if not blocks or blocks[0].get("tool") != "formula_sub":
            err = "the first block must be formula_sub"; continue
        res = node_validate(blocks)
        bad = [f"block {i + 1} ({b['tool']}): {'; '.join(r['errors'])}" for i, (b, r) in enumerate(zip(blocks, res)) if r["errors"]] + static_check(blocks, recipe)
        if not bad:
            last = res[-1]["value"]
            return blocks, (last or {}).get("value"), a + 1
        err = " | ".join(bad)
    raise RuntimeError("expander gave up: " + err)


def build(recipe, client):
    col = {v["sym"]: HEX[v["colour"]] for v in recipe["variables"]}
    vs = {v["id"]: v for v in recipe["variables"]}
    steps, final = [], None
    given = [v for v in recipe["variables"] if v["role"] == "given"]
    steps.append({"title": "Given", "blocks": [{"tool": "text", "data": {"lines": [
        (f"[[{v['part']}|{v['sym']}]] " if v.get("part") else "") + "$\\textcolor{%s}{%s=%s\\ \\mathrm{%s}}$" % (HEX[v["colour"]], v["sym"], v["val"], v["unit"]) for v in given]}}]})
    find = [v for v in recipe["variables"] if v["role"] == "find"]
    steps.append({"title": "Find", "blocks": [{"tool": "text", "data": {"lines": [r"$\textcolor{%s}{%s=\;?}$" % (HEX[v["colour"]], v["sym"]) for v in find]}}]})
    meta = {}
    for s in recipe["steps"]:
        if s["kind"] == "calculate":
            blocks, final, tries = expand_calc(client, recipe, s)
            meta["expander_tries"] = tries
            mk = lambda b: {"tool": "maths", "data": {"tool": b["tool"], "params": b["params"], "beats": beats(b)}}
            # the formula step IS the formula_sub block (formula, then values dropping in); the arithmetic follows under Calculate
            steps.append({"title": "Formula", "blocks": [mk(blocks[0])]})
            steps.append({"title": "Calculate", "blocks": [mk(b) for b in blocks[1:]]})
    fv = find[0]
    got = f"{fv['sym']} = {final} {fv['unit']}"
    chk = call(client, CHECK.format(a=got, b=recipe["answer"]["text"]))
    meta["answer_check"] = chk
    return {"schema": "qx-solution", "schema_version": "3.2", "question_id": recipe["qid"], "steps": steps,
            "answer": {"text": chk.get("display") or recipe["answer"]["text"]}}, meta


if __name__ == "__main__":
    recipe = json.load(open(sys.argv[1], encoding="utf-8"))
    spec, meta = build(recipe, OpenAI())
    print(json.dumps(meta, ensure_ascii=False))
    for s in spec["steps"]:
        print("--", s["title"])
        for b in s["blocks"]:
            print("  ", json.dumps(b["data"] if b["tool"] != "maths" else {**b["data"]["params"], "_tool": b["data"]["tool"], "_beats": b["data"]["beats"]}, ensure_ascii=False))
    print("ANSWER", spec["answer"]["text"])
    out = os.path.join(HERE, "out"); os.makedirs(out, exist_ok=True)
    json.dump(spec, open(os.path.join(out, recipe["qid"] + ".json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
