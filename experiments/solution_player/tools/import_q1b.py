"""Draft a solution spec from a pipeline2 question dict (q1b_a.py / q1b_b.py / q1b_c.py).

    python3 tools/import_q1b.py q1b_a SECA_Q003 > questions/SECA_Q003.draft.json

The draft (schema 3.0) carries the stem, options, mistake, remember and concept across, keeps the video's narration
and formulas in source.narration as a reference for writing the steps, and lists in source.todo what a person or
model must add: the math block, the eq chains with their 'why' lines, the option values and the figure. Manim and the figure modules are stubbed, so any Python 3 runs this.
"""
import json
import os
import sys
import types

PIPE = os.path.expanduser("~/manim-test/pipeline2")


def load(module, qid):
    for name, attrs in (("kit", "C_Y C_G C_X C_P C_K C_NOTE C_BAD INK"), ("figs_qa", "STEEL COPPER")):
        m = types.ModuleType(name)
        for a in attrs.split():
            setattr(m, a, a)          # colour constants become their own names, so C_Y survives as "C_Y"
        sys.modules[name] = m
    ns = {}
    with open(os.path.join(PIPE, module + ".py")) as fh:
        exec(compile(fh.read(), module, "exec"), ns)
    return ns["QS"][qid], ns


def stage_to_fig(stage):
    if not stage:
        return None
    st = stage if isinstance(stage, str) else stage[-1]
    return {"fx": "pulse"} if st.startswith("pulse") else {"state": st}


def draft(module, qid):
    q, ns = load(module, qid)
    # the video's narration, per part: reference only, for writing the short written 'why' lines and titles
    said = {"question": q["say_q"], "plan": q["say_plan"], "answer": q["say_ans"]}
    said.update({f"given {k}": v for k, v in q.get("givens", [])})
    steps = []
    for i, st in enumerate(q["steps"], 1):
        step = {"title": "TODO", "lines": [{"eq": ["TODO", "TODO"], "why": "TODO"}]}
        if st.get("color") == "C_Y":
            step["reveals_answer"] = True
        steps.append(step)
        said[f"step {i}"] = st["say"] + (f"   [video formula: {st['tex']}]" if st.get("tex") else "")
    ck = q.get("check")
    if ck:
        steps.append({"title": "Check another way", "kind": "check", "lines": [{"eq": ["TODO", "TODO"], "why": "TODO"}]})
        said["check"] = ck["say"] + f"   [video formula: {ck['tex']}]"
    spec = {
        "schema": "qx-solution", "schema_version": "3.0", "question_id": qid,
        "source": {"pipeline": "~/manim-test/pipeline2", "module": module, "key": qid,
                   "figure": q.get("fig", [None])[0],
                   "manim_figure_args": q.get("fig", [None, None])[1],
                   "narration": said,
                   "todo": ["math.symbols / math.quantities (expr, sym, role, label) / math.answer (expr, tex, phrases)",
                            "question.options[].value and why_wrong",
                            "steps: title + lines, each an 'eq' chain with a short written 'why'",
                            "reveals_answer on exactly one step; think.compare if the video has a predict beat",
                            "figure (wires -> quantity names and labels)",
                            "delete source.manim_figure_args, source.narration and this todo when done"]},
        "meta": {"title": (q.get("chip", "").split("·")[-1].strip() or qid), "chip": q.get("chip", ""),
                 "chapter": "CH09", "model": "Model 1", "variation": ns.get("VAR", "")},
        "question": {"stem": q["stem"], "options": [{"tex": o.strip("$"), "value": "TODO", "why_wrong": "TODO"} for o in q["options"]],
                     "answer": q["answer"]},
        "math": {"symbols": {}, "quantities": {}, "answer": {"expr": "TODO", "tex": "TODO", "phrases": []}},
        "gate": {"seconds": 8},
        "plan": "TODO: one sentence",
        "steps": steps,
    }
    pr = q.get("predict")
    if pr:
        spec["think"] = {"ask": pr["ask"].replace("\n", " "), "compare": ["TODO", "TODO"],
                         "options": ["TODO first larger", "TODO second larger", "The same"], "reveal": pr["reveal"]}
    if q.get("trap"):
        spec["mistake"] = q["trap"]["text"]
    spec["remember"] = q["takeaway"]
    if q.get("concept"):
        label, at = q["concept"]
        spec["concept"] = {"label": label, "video": "CH09-M1", "at": at}
    return spec


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    print(json.dumps(draft(sys.argv[1], sys.argv[2]), indent=2, ensure_ascii=False, default=list))
