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
USAGE = {"calls": 0, "tokens": 0}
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
WORK = """You write the working for ONE step of a physics solution as blocks for a drawing tool. Return ONLY JSON: {{"blocks":[{{"tool":"...","params":{{...}}}}, ...]}}

Question: {question}
Whole solution outline (for context only): {outline}
THIS step is the one titled "{title}". Write the blocks for this step's goal ONLY; later steps are written separately, so do not do their work or repeat earlier steps.
Step goal: {goal}
Formula for this step: {latex}
Variables you may use (never change a value): {variables}
Results of earlier steps (use exactly these symbols and values; never invent a new symbol such as Q): {earlier}

Blocks you may use, in the order that teaches best (usually formula first, then arithmetic):
 formula_sub {{"lhs":"R2/R1","tokens":[...],"vars":[{{"sym":"S2","val":"1","c":1}},...]}}  - formula, then the same formula with values dropped in.
   tokens: var names ("r", "r^2"), operators ("+","−","×","/"), plain numbers ("1/2"), {{"frac":[[...],[...]]}}, {{"sqrt":[...]}}, {{"group":[...],"pow":2}} (brackets with a power, e.g. a fraction squared). Constants (π) are vars. c = colour 0-4 of the variable.
   Every letter in tokens must be a var. At most 8 vars.
 calc_lines {{"lhs":"2θ₁","unit":"","lines":["2×15","30"]}}  - 2 to 6 lines; line 1 = numbers put in, each next line one step further, last = value. Numbers, π, + − × ÷ /, brackets, ^2..^4, and √ of a perfect square (√25, √(9/4)) only; every line has the same value. A root that is not exact cannot be written: end with a formula_sub instead.
 frac_div {{"n":"1","d":"1/2","lhs":"R2/R1"}}  - a number over a fraction (or fraction over fraction), shown as flip and multiply.
 derive_steps {{"lines":[{{"eq":"\\frac{{dv}}{{dt}}=-kv^{{2}}"}},{{"eq":"\\frac{{dv}}{{v^{{2}}}}=-k\\,dt","op":"separate"}}]}}  - symbolic algebra or calculus: 2 to 6 equations in a LaTeX subset (\\frac \\sqrt ^ _ \\int \\sin \\cos \\theta \\vec \\hat \\mathbf), each after the first with an op label (<=14 chars), each line following from the one above.
 trig_value {{"fn":"sin","angle":30}} or {{"fn":"acos","value":"0"}}  - the unit-circle reading of a standard-angle value (0, 30, 45, 60, 90 and multiples).
Use only what the step needs. Do not round. Write negatives in brackets.
Values in vars are numbers, fractions, decimals (at most 4 significant digits, e.g. "0.03385") or π multiples ("2π"); never an expression like 5π^2/1458.
Rules: formula_sub needs at least ONE var with a number as its value; if the step has no numbers (symbols only) use derive_steps instead, never formula_sub.
A function value such as sin θ is a var with its value (e.g. {{"sym":"S","val":"1/2"}}), never a token "sinθ". Every var must appear in tokens, and every letter in tokens must be a var.
Use exactly the colour c given for each variable and each earlier result."""

DERIVE_CHECK = """Check a derivation line by line. Each line is written in LaTeX, and each line after the first names the operation applied to the line above.
Context: {context}
Lines: {lines}
For every line after the first say whether it follows correctly from the line above by that operation (algebra and calculus both; limits applied correctly,
constants of integration may be dropped in definite integrals; a trivial root such as T = 0 may be left out when the context asks for a nonzero time or length). Also say whether the LAST line is a correct result of THIS chain. The chain may be only one part of a longer
solution, so the last line need not be the final answer of the whole question; judge only whether it is correctly obtained and is what the chain set out to find.
Return ONLY JSON: {{"steps":[{{"line":2,"ok":true,"reason":"<=12 words"}}, ...],"final_ok":true,"final_reason":"<=15 words"}}"""

CHECK = """Two answers to the same physics question. A is the list of results from the worked solution (the last relevant one is its answer): {a}   B: {b}
Do the results of the working agree with B (for a calculation, same quantity; for true/false claims, the true option is the one B names) (same value and same units, equivalent form, e.g. 20/10 = 2, 200 cm/s = 2 m/s, 12π = 37.7 within rounding)?
Return ONLY JSON: {{"same":true|false,"reason":"<=15 words","display":"the neatest form to show"}}"""


def as_float(t):
    """'25/71442π^2', '12π', '1/2', '0.0338' -> float, or None when it is not a plain number."""
    import math
    m = re.fullmatch(r"\s*(-?)\s*(\d+(?:\.\d+)?)?(?:/(\d+(?:\.\d+)?))?\s*(π(?:\^(\d))?)?\s*", str(t).replace("−", "-"))
    if not m or not (m.group(2) or m.group(4)):
        return None
    v = float(m.group(2) or 1) / float(m.group(3) or 1)
    if m.group(4):
        v *= math.pi ** int(m.group(5) or 1)
    return -v if m.group(1) else v


def same_value(a, b):
    if str(a) == str(b):
        return True
    x, y = as_float(a), as_float(b)
    return x is not None and y is not None and abs(x - y) <= 1e-3 * max(abs(x), abs(y), 1e-12)


def call(client, prompt, effort="low"):
    r = client.chat.completions.create(model=MODEL, reasoning_effort=effort, max_completion_tokens=6000,
                                       messages=[{"role": "user", "content": prompt}])
    USAGE["calls"] += 1; USAGE["tokens"] += (r.usage.total_tokens if r.usage else 0)
    t = r.choices[0].message.content or ""
    m = re.search(r"\{.*\}", t, re.S)
    if not m:
        return {}
    raw = m.group(0)
    try:
        # LaTeX in JSON strings: \theta, \frac, \nu, \rho start with a valid JSON escape letter and would be silently turned into a tab, a form feed...
        # so make every run of backslashes in front of a letter exactly one escaped backslash first
        return json.loads(re.sub(r"\\+(?=[A-Za-z])", lambda x: "\\\\", raw))
    except ValueError:
        try:
            return json.loads(re.sub(r'\\(?!["\\/bfnrtu])', r'\\\\', raw))
        except ValueError:
            return {}   # malformed JSON counts as an empty answer: the caller asks again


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
            "frac_div": 4, "trig_value": 2, "derive_steps": len(p.get("lines", []))}.get(b["tool"], 2)


def static_check(blocks, recipe):
    """Things the tool validators cannot know: values must match the recipe, the last line must be one value."""
    errs = []
    by = {v["sym"]: v for v in recipe["variables"]}
    for b in blocks:
        if b["tool"] == "formula_sub":
            for v in b["params"].get("vars", []):
                if not isinstance(v, dict) or "sym" not in v:
                    errs.append("each var must be {sym, val, c}"); continue
                if v["sym"] in by and v.get("c") is not None and v["c"] != by[v["sym"]]["colour"]:
                    errs.append(f"{v['sym']} must have colour c={by[v['sym']]['colour']}")
                if v["sym"] in by and by[v["sym"]]["val"] and str(by[v["sym"]]["val"]) != str(v["val"]):
                    errs.append(f"{v['sym']} must be {by[v['sym']]['val']}, not {v['val']}")
    for b in blocks:
        if b["tool"] == "formula_sub":
            names = {v["sym"] for v in b["params"].get("vars", []) if isinstance(v, dict) and "sym" in v}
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
                           constants=json.dumps(recipe.get("constants", []), ensure_ascii=False), find=f"{find['sym']} ({find['meaning']}, unit {find.get('unit', '')})")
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


def expand_work(client, recipe, step, earlier):
    ids = step.get("variables") or [v["id"] for v in recipe["variables"] if v["role"] != "find"]
    vs = [v for v in recipe["variables"] if v["id"] in ids]
    outline = [f"{x.get('title') or x['kind']}: {x.get('goal', '')}" for x in recipe["steps"]]
    prompt = WORK.format(question=recipe["question"], goal=step.get("goal", ""), outline=json.dumps(outline, ensure_ascii=False), title=step.get("title", ""), latex=step.get("formula", ""),
                         variables=json.dumps([{k: v[k] for k in ("sym", "meaning", "val", "unit", "colour")} for v in vs], ensure_ascii=False), earlier=json.dumps(earlier, ensure_ascii=False))
    err = ""
    for a in range(TRIES):
        out = call(client, prompt + (f"\n\nYour last answer was refused: {err}\nFix it." if err else ""))
        blocks = out.get("blocks", [])
        if not blocks:
            err = "no blocks"; continue
        res = node_validate(blocks)
        bad = [f"block {i + 1} ({b.get('tool')}): {'; '.join(r['errors'])}" for i, (b, r) in enumerate(zip(blocks, res)) if r["errors"]] + static_check(blocks, recipe)
        vals = [r["value"] for r in res if r["value"] and "value" in r["value"]]
        gv = step.get("gives") or []
        if len(gv) == 1 and gv[0].get("val") and vals and not bad and not any(b.get("tool") == "trig_value" for b in blocks) and not same_value(vals[-1]["value"], gv[0]["val"]):
            bad = [f"the working ends in {vals[-1]['value']} but the recipe says {gv[0]['sym']} = {gv[0]['val']}"]
        if not bad:
            return blocks, (vals[-1]["value"] if vals else None), a + 1
        err = " | ".join(bad)
    raise RuntimeError("expander gave up on " + step.get("title", "step") + ": " + err)


def build(recipe, client):
    mk = lambda b: {"tool": "maths", "data": {"tool": b["tool"], "params": b["params"], "beats": beats(b)}}
    fs = recipe.get("figure_steps", {})
    withfig = lambda st, key: (st.update({"figure": {"params": fs[key]}}) if key in fs else None) or st
    given = [v for v in recipe["variables"] if v["role"] == "given"]
    find = [v for v in recipe["variables"] if v["role"] == "find"]
    steps, results, known, meta = [], [], [], {"tries": []}
    steps.append(withfig({"title": "Given", "blocks": [{"tool": "text", "data": {"lines": recipe.get("given_lines") or [
        (f"[[{v['part']}|{v['sym']}]] " if v.get("part") else "") + "$\\textcolor{%s}{%s=%s\\ \\mathrm{%s}}$" % (HEX[v["colour"]], v["sym"], v["val"], v.get("unit", "")) for v in given]}}]}, "given"))
    steps.append(withfig({"title": "Find", "blocks": [{"tool": "text", "data": {"lines": recipe.get("find_lines") or [
        (f"[[{v['part']}|{v['sym']}]] " if v.get("part") else "") + r"$\textcolor{%s}{%s=\;?}$" % (HEX[v["colour"]], v["sym"]) for v in find]}}]}, "find"))
    for n, s in enumerate(recipe["steps"]):
        key = s.get("figure_key") or f"step{n}"
        extra = {"figure": {"params": s["figure"]}} if s.get("figure") else ({"figure": {"params": fs[key]}} if key in fs else {})
        if s["kind"] == "calculate":
            blocks, val, tries = expand_calc(client, recipe, s)
            meta["tries"].append(tries); results.append({"step": "calculate", "value": val})
            steps.append(dict({"title": "Formula", "blocks": [mk(blocks[0])]}, **extra))
            steps.append(dict({"title": "Calculate", "blocks": [mk(b) for b in blocks[1:]]}, **extra))
        elif s["kind"] == "work":
            blocks, val, tries = expand_work(client, recipe, s, known)
            meta["tries"].append(tries); results.append({"step": s.get("title"), "value": val})
            for g in s.get("gives", []):
                known.append({"sym": g["sym"], "meaning": g.get("meaning", ""), "val": g.get("val", val), "colour": g.get("colour", 0)})
                if not any(v["sym"] == g["sym"] for v in recipe["variables"]):
                    recipe["variables"].append({"id": g["sym"], "sym": g["sym"], "meaning": g.get("meaning", ""), "val": "", "unit": "", "role": "derived", "colour": g.get("colour", 0)})
            steps.append(dict({"title": s.get("title", "Work"), "blocks": [mk(b) for b in blocks]}, **extra))
        elif s["kind"] == "derive":
            res = node_validate([{"tool": "derive_steps", "params": {"lines": s["chain"]}}])[0]
            if res["errors"]:
                raise RuntimeError("derive chain refused: " + "; ".join(res["errors"]))
            chk = call(client, DERIVE_CHECK.format(context=s.get("context", recipe["question"]), lines=json.dumps(s["chain"], ensure_ascii=False)), "medium")
            meta.setdefault("derive_checks", []).append(chk)
            bad = [x for x in chk.get("steps", []) if not x.get("ok")]
            if bad or not chk.get("final_ok", False):
                raise RuntimeError("derive chain failed the check: " + json.dumps(chk, ensure_ascii=False))
            results.append({"step": s.get("title"), "value": s["chain"][-1]["eq"]})
            steps.append(dict({"title": s.get("title", "Derive"), "blocks": [mk({"tool": "derive_steps", "params": {"lines": s["chain"]}})]}, **extra))
        elif s["kind"] == "claims":
            # conceptual: one step per option, tick or cross + a very short reason, the diagram stays pinned and changes per option
            for c in s["claims"]:
                ok = c["verdict"] == "true"
                mark = r"\textcolor{%s}{\checkmark}" % HEX[4] if ok else r"\textcolor{%s}{\times}" % HEX[3]
                st = {"title": c.get("label", "Option"), "blocks": [{"tool": "text", "data": {"lines": [
                    (f"[[{c['part']}|{c['text']}]]" if c.get("part") else c["text"]) + f" ${mark}$", c["reason"]]}}]}
                if c.get("figure"):
                    st["figure"] = {"params": c["figure"]}
                steps.append(st)
            results.append({"step": "claims", "true": [c.get("label", "") + ": " + c["text"] for c in s["claims"] if c["verdict"] == "true"], "false": [c.get("label", "") + ": " + c["text"] for c in s["claims"] if c["verdict"] != "true"]})
        elif s["kind"] == "text":
            if not s.get("result"):
                results.append({"step": s.get("title"), "text": s["lines"]})
            steps.append(dict({"title": s.get("title", ""), "blocks": [{"tool": "text", "data": {"lines": s["lines"]}}]
                               + ([mk(b) for b in s.get("blocks", [])]) + s.get("raw_blocks", [])}, **extra))
            if s.get("result"):
                results.append({"step": s.get("title"), "value": s["result"]})
    chk = call(client, CHECK.format(a=json.dumps(results, ensure_ascii=False) + " for " + ", ".join(f"{v['sym']} ({v['meaning']}, {v.get('unit', '')})" for v in find), b=recipe["answer"]["text"]))
    meta["answer_check"] = chk
    spec = {"schema": "qx-solution", "schema_version": "3.2", "question_id": recipe["qid"], "steps": steps,
            "answer": {"text": (chk.get("display") or recipe["answer"]["text"]) if {x["kind"] for x in recipe["steps"]} <= {"formula", "calculate", "work"} else recipe["answer"]["text"]}}
    if recipe.get("figure"):
        spec["figure"] = recipe["figure"]
    legend = [{"part": v["part"], "label": v["sym"], "colour": HEX[v["colour"]]} for v in recipe["variables"] if v.get("part")]
    if legend:
        spec["legend"] = legend
    return spec, meta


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
