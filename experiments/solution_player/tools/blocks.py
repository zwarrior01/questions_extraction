"""Build and check theory solutions made of explanation tools (schema qx-solution 3.2). solspec.py hands every spec
with schema_version 3.2 here; numericals (3.0) never reach this file.

    $PY tools/solspec.py build DEFN_Q001        # same command as for a numerical
    $PY tools/blocks.py catalog                 # check every tool's examples, write frontend/solution/data/tools.json

A solution is a few steps; each step is a few blocks {"tool": name, "data": {...}}. Six tools, picked freely (the
question type does not decide them): text, compare, venn, flowchart, reaction, maths (a calculation that moves with
the scroll: frontend/shared/mathmotion.js, checked by drawing every frame with the page's own code). Their formats and examples are in
explain_tools/<name>.json; the page draws them with frontend/solution/tools.js.

A figure works like a numerical's: the spec pins ONE figure (spec.figure = any tool of the notes' figure library,
frontend/notes/figures*.js) in the sticky stage, a step may change its params (step.figure.params), and words in any
text link to its parts with [[part|words]]. The question may carry its own figure too (question.figure).

The checks never look at how the question is worded:
  1. schema    the spec matches schema/solution-blocks.schema.json, and each block's data matches its tool's format
               (text lengths are capped so every tool fits a phone)
  2. tools     flowchart links point at real boxes, every box can be reached, groups exist; a compare row has one
               value per column; an equation's formulas parse and it balances as written (chem-core.js)
  3. figure    the figure's params are right (checked by the figure library itself) and it draws, at every step;
               every [[part]] link names a part the drawn figure has. Equations and figures go through
               tools/check_node.js, so the page's own code decides
  4. answer    the answer agrees with the question's key: the keyed option, True/False, the expected word, or (for a
               written answer) a model answer
  5. tex       $ pairs up and braces balance in every text
"""
import json
import os
import re
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from solspec import Report, validate, spec_hash, norm  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
SCHEMA = os.path.join(ROOT, "schema", "solution-blocks.schema.json")
TOOLS = os.path.join(ROOT, "explain_tools")
PAGE = os.path.join(os.path.dirname(os.path.dirname(ROOT)), "frontend", "solution")
BUILD_VERSION = "solspec-3.2"
OPTION_TYPES = {"mcq", "statements", "assertion_reason", "match"}
GROUPS = ["Explain", "Compare", "Process", "Chemistry", "Maths"]


def catalog():
    """Every tool, in gallery order."""
    tools = []
    for f in sorted(os.listdir(TOOLS)):
        if f.endswith(".json"):
            with open(os.path.join(TOOLS, f)) as fh:
                tools.append(json.load(fh))
    return sorted(tools, key=lambda t: GROUPS.index(t["group"]) if t["group"] in GROUPS else 99)


# ---------------------------------------------------------------- 2. rules a format cannot say
def r_flowchart(d, rep, where):
    ids = [n["id"] for n in d["nodes"]]
    N = {n["id"]: n for n in d["nodes"]}
    groups = {g["id"] for g in d.get("groups", [])}
    if len(set(ids)) != len(ids):
        rep.err(where, "two boxes share an id")
    for n in d["nodes"]:
        kind = n.get("type", "step")
        w = f"{where}.nodes[{n['id']}]"
        links = [k for k in ("next", "yes", "no") if k in n]
        if kind == "decision" and (set(links) != {"yes", "no"}):
            rep.err(w, "a decision needs 'yes' and 'no' (and no 'next')")
        if kind == "end" and links:
            rep.err(w, "an end box has no arrows out")
        if kind in ("step", "start") and ("yes" in n or "no" in n):
            rep.err(w, "only a decision has 'yes'/'no'")
        if kind in ("step", "start") and "next" not in n and n is not d["nodes"][-1]:
            rep.err(w, "a box in the middle needs 'next' (or make it type 'end')")
        for k in links:
            if n[k] not in N:
                rep.err(w, f"'{k}' points at '{n[k]}', which is not a box")
        if "group" in n and n["group"] not in groups:
            rep.err(w, f"group '{n['group']}' is not in 'groups'")
    if d["nodes"][0].get("type") == "end":
        rep.err(where, "the first box cannot be an end")
    seen, todo = set(), [ids[0]]
    while todo:
        i = todo.pop()
        if i in seen or i not in N:
            continue
        seen.add(i)
        todo += [N[i][k] for k in ("next", "yes", "no") if k in N[i]]
    lost = [i for i in ids if i not in seen]
    if lost:
        rep.err(where, f"no arrow leads to {lost}")


def r_compare(d, rep, where):
    for i, r in enumerate(d["rows"]):
        if len(r["values"]) != len(d["columns"]):
            rep.err(f"{where}.rows[{i}]", f"{len(r['values'])} values for {len(d['columns'])} columns")


TOOL_RULES = {"flowchart": r_flowchart, "compare": r_compare}


def check_block(b, tools, rep, where, node_items):
    t = tools.get(b["tool"])
    if not t:
        rep.err(f"{where}.tool", f"no tool called '{b['tool']}'. Tools: {', '.join(sorted(tools))}. "
                "A new one needs explain_tools/<name>.json and a renderer in tools.js")
        return
    n = len(rep.errors)
    validate(b["data"], t["schema"], t["schema"], f"{where}.data", rep)
    if len(rep.errors) > n:
        return
    if b["tool"] in TOOL_RULES:
        TOOL_RULES[b["tool"]](b["data"], rep, f"{where}.data")
    if b["tool"] == "reaction":
        node_items.append({"where": f"{where}.data.equation", "kind": "equation", "equation": b["data"]["equation"]})
    if b["tool"] == "maths":
        node_items.append({"where": f"{where}.data", "kind": "maths", "spec": b["data"]})


def bare_tex(v):
    return str(v).strip().strip("$")


def tex_parts(line):
    """the $...$ parts of a line"""
    return str(line).split("$")[1::2]


def has_number(text, tok):
    """tok in text, a whole number never inside a longer one (96 is not in 1960)"""
    if not tok.isdigit():
        return tok in text
    return re.search(rf"(?<!\d){re.escape(tok)}(?!\d)", text) is not None


def check_maths_links(spec, rep):
    """A linked maths block (in / out) must find its two places, as the page does (player.js link()): the answer
    exactly as written in a $...$ part of a text line of the same step before it; the number in such a line, else in
    the Asked line, else in the question."""
    for i, st in enumerate(spec["steps"]):
        for j, b in enumerate(st["blocks"]):
            if b["tool"] != "maths" or ("in" not in b["data"] and "out" not in b["data"]):
                continue
            where = f"steps[{i}].blocks[{j}].data"
            lines = [ln for x in st["blocks"][:j] if x["tool"] == "text" for ln in x["data"]["lines"]]
            d = b["data"]
            if "out" in d and not any(bare_tex(d["out"]) in part for ln in lines for part in tex_parts(ln)):
                rep.err(f"{where}.out", f"'{d['out']}' is not written exactly so inside $...$ in a text line of this step "
                        "before the maths block: write the line first, with the answer in it")
            if "in" in d:
                tok = bare_tex(d["in"])
                pool = lines + [spec.get("ask", "")] + list(spec["question"].get("stem", []))
                if not any(has_number(t, tok) for t in pool):
                    rep.err(f"{where}.in", f"'{d['in']}' is written neither in a text line of this step before the block, "
                            "nor in the Asked line, nor in the question")


def check_node(items, rep, texts=None):
    """Figures and equations, judged by the page's own JavaScript (tools/check_node.js). Returns each drawn figure's parts;
    texts, if given, gets the words written on each drawn figure."""
    if not items:
        return {}
    try:
        out = subprocess.run(["node", os.path.join(HERE, "check_node.js")], input=json.dumps(items),
                             capture_output=True, text=True, timeout=120)
    except FileNotFoundError:
        rep.err("figures", "node is not installed; it is needed to check figures and equations")
        return {}
    if out.returncode:
        rep.err("figures", f"tools/check_node.js failed: {out.stderr.strip()[-300:]}")
        return {}
    res = json.loads(out.stdout)
    for e in res["errors"]:
        rep.err(e["where"], e["error"])
    if texts is not None:
        texts.update(res.get("texts", {}))
    return res["parts"]


def figure_leaks(question, words):
    """What the question's own figure gives away: the words of the keyed option that are written on the figure and
    not already in the stem (e.g. 'chloroplast' on an identify-the-part figure: draw it with label_mode 'numbers')."""
    t, key, opts = question.get("type"), question.get("answer"), question.get("options") or []
    if t not in OPTION_TYPES or not isinstance(key, int) or isinstance(key, bool) or not 1 <= key <= len(opts):
        return []
    simple = lambda x: re.sub(r"[^a-z0-9]+", " ", str(x).lower()).strip()
    on_fig = " | ".join(f" {simple(w)} " for w in words)   # "Pileus (cap)" shows "pileus"
    stem = " " + simple(" ".join(question.get("stem", []))) + " "
    # the option's pieces without their numbering: "1 chloroplast", "(a) Skeletal - Triceps", "A-III"
    pieces = re.split(r"[,;]| and | - | – |(?<=[A-Za-z])-(?=[IVX]+\b)", opts[key - 1]["text"])
    terms = [simple(re.sub(r"^\s*\(?(?:[0-9]{1,2}|[a-hA-H]|[ivxIVX]{1,4})(?:[.)]\s*|\s+|\s*[-:]\s*)", "", p)) for p in pieces]
    roman = re.compile(r"^[ivx]+$")
    return [w for w in dict.fromkeys(terms)
            if sum(c.isalpha() for c in w) >= 3 and not roman.match(w) and f" {w} " in on_fig and f" {w} " not in stem]

LINK = re.compile(r"\[\[([a-z0-9_-]+)(?:\|[^\]]+)?\]\]")


def check_links(spec, parts, rep):
    """Every [[part]] names a part of the pinned figure (at any of its steps)."""
    have = set().union(*parts.values()) if parts else set()
    found = [(w, m) for w, s in strings(spec, "") for m in LINK.findall(s)]
    if found and "fig" not in spec.get("figure", {}):
        rep.err(found[0][0], "[[...]] links need a pinned figure of the library (spec.figure.fig); a picture has no parts")
        return
    for w, m in found:
        if parts and m not in have:
            rep.err(w, f"[[{m}]]: the figure has no part '{m}' (parts: {', '.join(sorted(have))})")
    if found:
        rep.note(f"{len(found)} word links to the figure's parts")


# ---------------------------------------------------------------- 3. answer
def check_answer(spec, rep):
    q, a = spec["question"], spec["answer"]
    t, key = q["type"], q["answer"]
    opts = q.get("options")
    if t in OPTION_TYPES:
        if not opts:
            rep.err("question.options", f"a '{t}' question needs its options")
            return
        if not isinstance(key, int) or isinstance(key, bool) or not 1 <= key <= len(opts):
            rep.err("question.answer", f"must be the keyed option number, 1 to {len(opts)}")
            return
        if a.get("option") != key:
            rep.err("answer.option", f"says {a.get('option')}, the key is option {key}")
        if opts[key - 1].get("why_wrong"):
            rep.err(f"question.options[{key}]", "the keyed option cannot have 'why_wrong'")
        if t == "match" and "columns" not in q:
            rep.err("question.columns", "a match question needs its two columns")
    elif t == "true_false":
        if not isinstance(key, bool):
            rep.err("question.answer", "must be true or false")
        elif a.get("value") != ("True" if key else "False"):
            rep.err("answer.value", f"must be '{'True' if key else 'False'}' (the key)")
    elif t == "open":
        if not a.get("model"):
            rep.err("answer.model", "a written answer needs a model answer (its sentences)")
    else:   # one_word, fill_blank
        if not isinstance(key, str) or norm(a.get("value", "")) != norm(key):
            rep.err("answer.value", f"must be the key {key!r}")
    if t not in OPTION_TYPES and "option" in a:
        rep.err("answer.option", f"a '{t}' question has no options")
    if opts and t not in OPTION_TYPES and t != "true_false":
        rep.err("question.options", f"a '{t}' question has no options")


# ---------------------------------------------------------------- 4. tex
def tex_braces(s, where, rep):
    depth = 0
    for ch in re.sub(r"\\[{}]", "", s):
        depth += ch == "{"
        depth -= ch == "}"
        if depth < 0:
            break
    if depth != 0:
        rep.err(where, f"unbalanced braces in {s!r}")


def strings(x, path):
    if isinstance(x, str):
        yield path, x
    elif isinstance(x, dict):
        for k, v in x.items():
            if k not in ("computed", "source", "params"):   # figure params are the figure library's business
                yield from strings(v, f"{path}.{k}" if path else k)
    elif isinstance(x, list):
        for i, v in enumerate(x):
            yield from strings(v, f"{path}[{i}]")


def tex_lint(x, rep, path=""):
    for where, s in strings(x, path):
        if "TODO" in s:
            rep.err(where, "still says TODO: write it (intake.py stub leaves these for the author)")
        if s.count("$") % 2:
            rep.err(where, f"unpaired $ in {s!r}")
        else:
            for m in s.split("$")[1::2]:
                tex_braces(m, where, rep)


# ---------------------------------------------------------------- driver
def tool_map():
    return {t["name"]: t for t in catalog()}


def run_checks(spec, name):
    rep = Report(name)
    with open(SCHEMA) as fh:
        schema = json.load(fh)
    validate(spec, schema, schema, "", rep)
    if rep.errors:
        return rep, None
    rep.note("schema qx-solution 3.2")
    tools = tool_map()
    used, node_items = [], []
    for i, st in enumerate(spec["steps"]):
        for j, b in enumerate(st["blocks"]):
            check_block(b, tools, rep, f"steps[{i}].blocks[{j}]", node_items)
            used.append(b["tool"])
    qf = spec["question"].get("figure")
    if qf:
        node_items.append({"where": "question.figure", "kind": "figure", "fig": qf["fig"], "params": qf.get("params", {})})
    f = spec.get("figure")
    stage = []
    if f and ("fig" in f) == ("image" in f):
        rep.err("figure", "pin either a figure of the library ('fig' + 'params') or a picture ('image' + 'alt'), not both or neither")
    elif f and "image" in f:   # a picture (e.g. the paper's own diagram): pinned the same way, but it has no parts to link
        if "alt" not in f:
            rep.err("figure.alt", "a pinned picture needs 'alt' (what it shows, for screen readers)")
        if any("figure" in st for st in spec["steps"]):
            rep.err("steps", "a step can change a library figure's params, not a picture")
        f = None
    elif f:   # the pinned figure as it is at the start and at every step that changes it
        stage.append({"where": "figure", "kind": "figure", "fig": f["fig"], "params": f.get("params", {})})
        for i, st in enumerate(spec["steps"]):
            if "figure" in st:
                stage.append({"where": f"steps[{i}].figure", "kind": "figure", "fig": f["fig"],
                              "params": {**f.get("params", {}), **st["figure"].get("params", {})}})
    elif "figure" not in spec and any("figure" in st for st in spec["steps"]):
        rep.err("steps", "a step changes the figure, but the spec pins none (spec.figure)")
    texts = {}
    parts = check_node(node_items + stage, rep, texts)
    leaks = figure_leaks(spec["question"], texts.get("question.figure", []))
    if leaks:
        rep.err("question.figure", f"the question's figure shows the answer ({', '.join(leaks)}): label its parts with "
                "numbers or letters (e.g. label_mode 'numbers') or leave them blank")
    check_links(spec, {k: v for k, v in parts.items() if k == "figure" or k.endswith(".figure") and k != "question.figure"}, rep)
    check_answer(spec, rep)
    check_maths_links(spec, rep)
    tex_lint(spec, rep)
    rep.note(f"tools: {', '.join(dict.fromkeys(used))}")
    computed = {"built_by": BUILD_VERSION, "source_hash": spec_hash(spec), "quantities": {}, "tools": sorted(set(used))}
    return rep, computed


def check_catalog():
    """Each tool file is complete, and every example passes its own format and rules."""
    rep = Report("explain_tools")
    names, node_items = set(), []
    for t in catalog():
        w = t.get("name", "?")
        for k in ("name", "label", "group", "what", "use_when", "beats", "schema", "examples"):
            if k not in t:
                rep.err(w, f"missing '{k}'")
        if t["group"] not in GROUPS:
            rep.err(w, f"group must be one of {GROUPS}")
        names.add(t["name"])
        for i, e in enumerate(t["examples"]):
            for k in ("class", "subject", "topic", "data"):
                if k not in e:
                    rep.err(f"{w}.examples[{i}]", f"missing '{k}'")
            check_block({"tool": t["name"], "data": e["data"]}, {t["name"]: t}, rep, f"{w}.examples[{i}]", node_items)
            tex_lint(e["data"], rep, f"{w}.examples[{i}]")
    check_node(node_items, rep)
    rep.note(f"{len(names)} tools, {sum(len(t['examples']) for t in catalog())} examples")
    return rep


def write_catalog():
    rep = check_catalog()
    if not rep.errors:
        out = [{k: t[k] for k in ("name", "label", "group", "what", "use_when", "beats", "examples")} for t in catalog()]
        with open(os.path.join(PAGE, "data", "tools.json"), "w") as fh:
            json.dump({"groups": GROUPS, "tools": out}, fh, indent=1, ensure_ascii=False)
        rep.note("wrote frontend/solution/data/tools.json")
    rep.print()
    return not rep.errors


if __name__ == "__main__":
    if sys.argv[1:] == ["catalog"]:
        sys.exit(0 if write_catalog() else 1)
    sys.exit(__doc__)
