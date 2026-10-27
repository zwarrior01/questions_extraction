"""Draft a solution spec from a pipeline2 question dict (q1b_a.py / q1b_b.py / q1b_c.py).

    python3 tools/import_q1b.py q1b_a SECA_Q003 > questions/SECA_Q003.draft.json

The draft carries every piece of text across unchanged (so the narration clips still match by md5) and leaves the
parts a person or model must add listed in source.todo: the math block, the 'equal'/'holds' checks, the figure
quantities and the option values. Manim and the figure modules are stubbed, so any Python 3 runs this.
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
    beats = []
    if q.get("say_var"):
        beats.append({"id": "intro", "kind": "intro", "say": q["say_var"]})
    beats.append({"id": "question", "kind": "question", "say": q["say_q"]})
    beats.append({"id": "gate", "kind": "gate"})
    plan = {"id": "plan", "kind": "plan", "say": q["say_plan"]}
    if q.get("tool"):
        plan["tex"] = q["tool"]
    beats.append(plan)
    for key, say in q.get("givens", []):
        b = {"id": "given_" + key.lower(), "kind": "given", "say": say}
        if key:
            b["fig"] = {"state": key}
        beats.append(b)
    if q.get("say_unknown"):
        beats.append({"id": "unknown", "kind": "unknown", "say": q["say_unknown"], "tex": q["unknown"], "tex_role": "unknown"})
    pr = q.get("predict")
    if pr:
        beats.append({"id": "predict", "kind": "predict", "say": pr["say_ask"], "text": pr["ask"].replace("\n", " "),
                      "reveal": {"text": pr["reveal"], "say": pr["say_reveal"]}})
    for i, st in enumerate(q["steps"], 1):
        b = {"id": f"step{i}", "kind": "step", "say": st["say"]}
        if st.get("tex"):
            b["tex"] = st["tex"]
        if st.get("text"):
            b["text"] = st["text"]
        if st.get("note"):
            b["note"] = st["note"]
        if st.get("color") == "C_Y":
            b["tex_role"] = "answer"
            b["reveals_answer"] = True
        f = stage_to_fig(st.get("stage"))
        if f:
            b["fig"] = f
        beats.append(b)
    ck = q.get("check")
    if ck:
        b = {"id": "check", "kind": "check", "say": ck["say"], "tex": ck["tex"], "tex_role": "check"}
        if ck.get("note"):
            b["note"] = ck["note"]
        beats.append(b)
    beats.append({"id": "answer", "kind": "answer", "say": q["say_ans"]})
    tp = q.get("trap")
    if tp:
        beats.append({"id": "trap", "kind": "trap", "say": tp["say"], "voice": "alt", "text": tp["text"]})
    beats.append({"id": "takeaway", "kind": "takeaway", "say": q["say_take"], "text": q["takeaway"]})
    concept = None
    if q.get("concept"):
        label, at = q["concept"]
        concept = {"label": label, "video": "CH09-M1", "at": at}
        if q.get("say_next"):
            beats.append({"id": "concept", "kind": "concept", "say": q["say_next"]})
    beats.append({"id": "summary", "kind": "summary"})

    chip = q.get("chip", "")
    spec = {
        "schema": "qx-solution", "schema_version": "1.0", "question_id": qid,
        "source": {"pipeline": "~/manim-test/pipeline2", "module": module, "key": qid,
                   "figure": q.get("fig", [None])[0],
                   "manim_figure_args": q.get("fig", [None, None])[1],
                   "todo": ["math.symbols / math.quantities / math.answer",
                            "question.options[].value and why_wrong",
                            "figure (wires -> quantity names, states)",
                            "equal / holds on every step and the check beat",
                            "reveals_answer on exactly one beat"]},
        "meta": {"title": chip.split("·")[-1].strip() if chip else qid, "chip": chip,
                 "chapter": "CH09", "model": "Model 1", "variation": ns.get("VAR", "")},
        "question": {"stem": q["stem"], "options": [{"tex": o.strip("$"), "value": "TODO"} for o in q["options"]],
                     "answer": q["answer"]},
        "math": {"symbols": {}, "quantities": {}, "answer": {"expr": "TODO"}},
        "gate": {"seconds": 8, "text": "Try it yourself first. Work it out on paper, then check the working."},
        "beats": beats,
    }
    if concept:
        spec["concept"] = concept
    return spec


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    print(json.dumps(draft(sys.argv[1], sys.argv[2]), indent=2, ensure_ascii=False, default=list))
