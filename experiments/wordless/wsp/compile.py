"""Compile a solved plan (solve.solve_plan model) into the spec the wordless player runs.

The spec is the player's language: question + marks, quantities with colours, Given chips, a figure with slot
bindings, and steps (each a pictogram + actions). Nothing here is model-written: every line, flight, fold and
chip update comes from the solver's trees.
"""
import re

import sympy as sp

from . import expr as X
from .colors import ChapterColors
from .units import unit_tex

HOLD = {"read": 900, "given": 1200, "plan": 1400, "convert": 1200, "formula": 1500, "rearrange": 1700, "substitute": 1700,
        "compute": 1700, "answer": 1500, "check": 1800}


def plain(t):
    """LaTeX with marks -> plain LaTeX (for tab titles)"""
    t = re.sub(r"\[\[(\w+):(.*?)\]\]", r"\2", t)
    t = re.sub(r"\(\((\w+):(.*?)\)\)", r"\2", t)
    for _ in range(4):
        t = re.sub(r"\{\{\w+:(.*?)\}\}", r"\1", t)
        t = re.sub(r"<<\w+:(.*?)>>", r"\1", t)
    return t


def compile_spec(model, manifest=None, colors_dir=None):
    plan, Q, steps = model["plan"], model["Q"], model["steps"]
    chapter = plan.get("chapter") or plan.get("subject") or "default"
    cc = ChapterColors(chapter, colors_dir) if colors_dir else None
    order = list(Q.values())
    cols = cc.assign([(q["id"], q["symbol"], q["u"], q["role"]) for q in order]) if cc else {q["id"]: "#58c4dd" for q in order}
    if cc:
        cc.save()
    vars_ = {}
    for q in order:
        vars_[q["id"]] = {"tex": q["symbol"], "color": cols[q["id"]], "unit": unit_tex(q["unit"]), "part": q["part"]}
    given = {}
    for q in order:
        if q["role"] in ("given", "constant"):
            given[q["id"]] = [q["given_tex"], unit_tex(q["unit"])]
    marks = [[q["quote"], q["id"]] for q in order if q.get("quote")]
    marks.sort(key=lambda m: -len(m[0]))                       # longer quotes first (they may contain shorter ones)

    # figure
    figure = None
    slots = {}
    if plan.get("figure") and manifest and plan["figure"]["tool"] in manifest.get("tools", {}):
        tool = manifest["tools"][plan["figure"]["tool"]]
        slots = tool["slots"]
        figure = {"type": plan["figure"]["tool"], "bind": dict(plan["figure"]["bind"]), "state": dict(tool.get("state", {}))}
    bound = {qid: slot for slot, qid in (figure or {}).get("bind", {}).items()}

    def fig_vals(ids, extra=None):
        st = {}
        for i in ids:
            if i in bound:
                q = Q[i]
                if q["role"] in ("given", "constant"):
                    st["val_" + i] = q["given_tex"]
        st.update(extra or {})
        return st

    def show_slots(ids):
        """figure parts that appear when their quantity first comes into play"""
        st = {}
        for i in ids:
            s = bound.get(i)
            if s and slots.get(s, {}).get("show") == "on_use":
                st["show_" + s] = 1
                st.update(slots[s].get("on_use_state", {}))
        return st

    out_steps = []
    # 1 read
    if marks:
        out_steps.append({"icon": "read", "hold": HOLD["read"], "acts": [{"marks": 1}]})
    # 2 given
    chip_ids = [q["id"] for q in order if q["role"] in ("given", "constant")] + [q["id"] for q in order if q["role"] == "find"]
    acts = [{"chips": chip_ids}]
    if figure:
        st = {"show": 1, "labels": 1}
        for s, meta in slots.items():
            if meta.get("show", "always") == "always" and s in figure["bind"]:
                st["show_" + s] = 1
        st.update(fig_vals([q["id"] for q in order if q["role"] in ("given", "constant")]))
        for q in order:
            if q["role"] == "find" and q["id"] in bound:
                st["ask_" + q["id"]] = 1
        given_ids = [q["id"] for q in order if q["role"] in ("given", "constant")]
        st.update(show_slots(given_ids))
        acts.append({"fig": st, "dur": 700})
    if plan.get("options"):
        acts.append({"options": [{"label": o["label"], "tex": _opt_tex(o)} for o in plan["options"]]})
    out_steps.append({"icon": "given", "hold": HOLD["given"], "acts": acts})
    # the plan map: the asked formula with its unknowns as holes, and under each hole the formula that fills it.
    # Built backwards (what is asked -> what it needs), numbered forwards (the solving order)
    plan_map = _plan_map(steps, Q)
    if plan_map["rows"]:
        out_steps.append({"icon": "plan", "hold": HOLD["plan"] + 250 * len(plan_map["rows"]), "acts": [{"plan": 1}]})
    # 3 conversions
    conv = [q for q in order if q.get("conv")]
    if conv:
        acts = []
        for q in conv:
            a = {"convert": q["id"], "value": q["conv"]["tex"], "unit": unit_tex(q["conv"]["unit"]), "badge": q["conv"]["badge"]}
            if q["id"] in bound:
                a["fig"] = {"val_" + q["id"]: q["conv"]["tex"], "unit_" + q["id"]: unit_tex(q["conv"]["unit"])}
            acts.append(a)
        out_steps.append({"icon": "convert", "hold": HOLD["convert"], "acts": acts})
    # 4 the steps
    for si, s in enumerate(steps):
        f = s["find"]
        q = Q[f]
        lhs = f"[[{f}]]"
        eq_ids = sorted(_ids(s["L"]) | _ids(s["R"]))
        acts = []
        st = show_slots(eq_ids)
        if st:
            acts.append({"fig": st, "dur": 700})
        if plan_map["rows"] or plan_map["cards"][si]["law"]:          # which law, and where its result goes
            acts.insert(0, {"purpose": si})
        acts.append({"line": X.tex(s["L"]) + " = " + X.tex(s["R"]), "from": "none"})
        out_steps.append({"icon": "formula", "hold": HOLD["formula"], "acts": acts})
        if s["form"] != "direct":
            out_steps.append({"icon": "rearrange", "hold": HOLD["rearrange"], "acts": [{"line": lhs + " = " + X.tex(s["node"]), "slow": 1}]})
        trees = s["trees"]
        chips = [u for u in s["uses"]]
        if len(trees) == 1:                       # the substitution already is the number
            out_steps.append({"icon": "substitute", "hold": HOLD["substitute"], "acts": [{"line": lhs + " = " + X.tex(trees[0]), "chips": chips, "slow": 1}]})
            last_key = None
        else:
            out_steps.append({"icon": "substitute", "hold": HOLD["substitute"], "acts": [{"line": lhs + " = " + X.tex(trees[0]), "chips": chips, "slow": 1}]})
            acts = []
            for t in trees[1:-1]:
                acts.append({"line": lhs + (r" \approx " if X.any_rounded(t) else " = ") + X.tex(t)})
            last = trees[-1]
            last_key = last.key
            wt = Q[f]["sub_tex"] if q.get("ans_conv") else s["tex"]     # converted next: keep 4 figures until the last unit
            eqs = r" \approx " if s["rounded"] or X.any_rounded(last) else " = "
            acts.append({"line": f"{lhs}{eqs}{{{{{last_key}:(({f}:{wt}))}}}}" + (r"\ " + unit_tex(q["work"]) if unit_tex(q["work"]) else ""),
                         "result": 1 if q["role"] == "find" else 0})
            kind = "answer" if q["role"] == "find" and not q.get("ans_conv") else "derive"
            d = {kind: f, "value": wt, "unit": unit_tex(q["work"]), "fromKey": last_key}
            if f in bound:
                d["fig"] = {"val_" + f: s["tex"], "unit_" + f: unit_tex(q["work"]), "ask_" + f: 0}
                d["fig"].update(show_slots([f]))
                fs = slots.get(bound[f], {}).get("found_state")
                if fs:
                    d["fig"].update(fs)
            acts.append(d)
            if q.get("ans_conv"):
                c = q["ans_conv"]
                acts.append({"line": f"{lhs} = (({f}:{wt}))" + (r"\ " + unit_tex(q["work"]) if unit_tex(q["work"]) else "") +
                             f" = (({f}:{c['tex']}))\\ " + unit_tex(c["unit"]), "result": 1, "op": c["badge"]})
                a = {"answer": f, "value": c["tex"], "unit": unit_tex(c["unit"])}
                if f in bound:
                    a["fig"] = {"val_" + f: c["tex"], "unit_" + f: unit_tex(c["unit"])}
                acts.append(a)
            out_steps.append({"icon": "compute", "hold": HOLD["compute"] + 300 * (len(trees) - 2), "acts": acts})
    # 5 check: the last equation of each find, with every value in place
    allvals = {k: (Q[k]["work_value"], Q[k]["work_tex"] if Q[k]["role"] in ("given", "constant") else Q[k]["sub_tex"]) for k in Q if Q[k].get("known")}
    checks = []
    for s in steps:
        if Q[s["find"]]["role"] != "find":
            continue
        L = X.substitute(s["L"], allvals)
        Rt = X.substitute(s["R"], allvals)
        ids = sorted(_ids(s["L"]) | _ids(s["R"]))
        rel = " = " if not any(Q[i].get("ans_rounded") for i in ids if Q[i]["role"] in ("find", "intermediate")) else r" \approx "
        checks.append({"line": X.tex(L) + rel + X.tex(Rt) + r"\ \ \checkmark", "from": "none", "chips": ids, "result": 1})
    if checks:
        out_steps.append({"icon": "check", "hold": HOLD["check"], "acts": checks})
    if model.get("chosen"):
        out_steps.append({"icon": "answer", "hold": HOLD["answer"], "acts": [{"choose": model["chosen"]}]})
    last = steps[-1]
    tab = plain(X.tex(last["L"]) + " = " + X.tex(last["R"]))
    for qid, v in vars_.items():
        tab = tab.replace(f"[[{qid}]]", v["tex"])
    return {"id": plan["id"], "subject": plan.get("subject", ""), "tabTex": _sym_plain(tab, vars_), "question": plan["question"],
            "marks": marks, "vars": vars_, "given": given, "figure": figure, "plan": plan_map, "steps": out_steps,
            "answers": {k: {"tex": a["tex"], "unit": unit_tex(a["unit"]), "symbol": a["symbol"], "part": a["part"]} for k, a in model["answers"].items()}}


def _plan_map(steps, Q):
    """cards (one per step, in solving order) and the rows of the backward plan (None when there is one formula:
    nothing to link, its card's name goes on the formula line)"""
    from .laws import need_tree
    rows, holes, feeds = need_tree(steps, Q)
    cards = []
    for j, s in enumerate(steps):
        law = s.get("law") or {}
        cards.append({"n": j + 1, "find": s["find"], "law": law.get("name"), "kind": law.get("kind"),
                      "tex": X.tex(s["L"]) + " = " + X.tex(s["R"]), "holes": holes[j], "feeds": [k + 1 for k in feeds[j]],
                      "goal": Q[s["find"]]["role"] == "find", "part": Q[s["find"]]["part"]})
    return {"cards": cards, "rows": rows if len(steps) >= 2 else None}


def _sym_plain(t, vars_):
    return re.sub(r"\[\[(\w+)\]\]", lambda m: vars_.get(m.group(1), {}).get("tex", m.group(1)), t)


def _ids(n):
    s = set()

    def walk(x):
        if x.kind == "sym":
            s.add(x.var)
        for a in x.args:
            walk(a)
    walk(n)
    return s


def _opt_tex(o):
    from .numfmt import parse_value
    try:
        _, _, t = parse_value(o["value"])
    except Exception:
        t = str(o["value"]).replace("√", "sqrt")
        t = re.sub(r"sqrt\s*\(([^)]*)\)", r"\\sqrt{\1}", t)
        t = re.sub(r"sqrt\s*(\d+(?:\.\d+)?)", r"\\sqrt{\1}", t)
    u = unit_tex(o.get("unit", ""))
    return t + (r"\ " + u if u else "")
