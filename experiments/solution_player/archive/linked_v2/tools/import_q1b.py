"""Draft a solution spec from a pipeline2 question dict (q1b_a.py / q1b_b.py / q1b_c.py).

    python3 tools/import_q1b.py q1b_a SECA_Q003 > questions/SECA_Q003.draft.json

The draft (schema 2.0) carries the stem, options, step formulas, trap and takeaway across, keeps the video's
narration in source.narration as a reference for writing the short 'why' lines, and lists in source.todo what a
person or model must add: the math block, the eq chains, the figure quantities and the option values. Manim and the figure modules are stubbed, so any Python 3 runs this.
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
    said = {}                                     # the video's narration, per beat: reference for the written 'why' lines
    beats = [{"id": "question", "kind": "question"}, {"id": "gate", "kind": "gate"}]
    said["question"] = q["say_q"]
    beats.append({"id": "plan", "kind": "plan", "text": "TODO: one written sentence, the plan"})
    said["plan"] = q["say_plan"]
    for key, say in q.get("givens", []):
        bid = "given_" + key.lower()
        b = {"id": bid, "kind": "given", "title": "TODO", "lines": [{"eq": ["TODO", "v(TODO)"], "why": "TODO"}]}
        if key:
            b["fig"] = {"state": key}
        beats.append(b)
        said[bid] = say
    if q.get("say_unknown"):
        beats.append({"id": "find", "kind": "unknown", "title": "Find",
                      "lines": [{"tex": q["unknown"], "role": "unknown", "why": "TODO"}]})
        said["find"] = q["say_unknown"]
    pr = q.get("predict")
    if pr:
        beats.append({"id": "predict", "kind": "predict", "text": pr["ask"].replace("\n", " "),
                      "compare": ["TODO", "TODO"], "options": ["TODO first larger", "TODO second larger", "The same"],
                      "reveal": pr["reveal"]})
        said["predict"] = pr["say_ask"] + " / " + pr["say_reveal"]
    for i, st in enumerate(q["steps"], 1):
        b = {"id": f"step{i}", "kind": "step", "title": "TODO",
             "lines": [{"tex": st.get("tex") or st.get("text") or "TODO", "why": "TODO"}]}
        if st.get("color") == "C_Y":
            b["lines"][0]["role"] = "answer"
            b["reveals_answer"] = True
        f = stage_to_fig(st.get("stage"))
        if f:
            b["fig"] = f
        beats.append(b)
        said[f"step{i}"] = st["say"]
    ck = q.get("check")
    if ck:
        beats.append({"id": "check", "kind": "check", "title": "Check another way",
                      "lines": [{"tex": ck["tex"], "why": "TODO"}]})
        said["check"] = ck["say"]
    beats.append({"id": "answer", "kind": "answer"})
    said["answer"] = q["say_ans"]
    tp = q.get("trap")
    if tp:
        beats.append({"id": "trap", "kind": "trap", "text": tp["text"]})
    beats.append({"id": "takeaway", "kind": "takeaway", "text": q["takeaway"]})
    concept = None
    if q.get("concept"):
        label, at = q["concept"]
        concept = {"label": label, "video": "CH09-M1", "at": at}
        beats.append({"id": "concept", "kind": "concept", "text": "If this still feels shaky, rewatch this part of the model video."})
    beats.append({"id": "summary", "kind": "summary"})

    chip = q.get("chip", "")
    spec = {
        "schema": "qx-solution", "schema_version": "2.0", "question_id": qid,
        "source": {"pipeline": "~/manim-test/pipeline2", "module": module, "key": qid,
                   "figure": q.get("fig", [None])[0],
                   "manim_figure_args": q.get("fig", [None, None])[1],
                   "narration": said,
                   "todo": ["math.symbols / math.quantities (expr, sym, role, label) / math.answer (expr, tex, phrases)",
                            "question.options[].value and why_wrong",
                            "figure (wires -> quantity names, labels, states)",
                            "every given/step/check line: an 'eq' chain (preferred) or hand 'tex' with 'holds'",
                            "a short written 'why' on each line (source.narration is the video's wording, for reference)",
                            "reveals_answer on exactly one beat",
                            "delete source.manim_figure_args and source.narration's TODO markers when done"]},
        "meta": {"title": chip.split("·")[-1].strip() if chip else qid, "chip": chip,
                 "chapter": "CH09", "model": "Model 1", "variation": ns.get("VAR", "")},
        "question": {"stem": q["stem"], "options": [{"tex": o.strip("$"), "value": "TODO"} for o in q["options"]],
                     "answer": q["answer"]},
        "math": {"symbols": {}, "quantities": {}, "answer": {"expr": "TODO", "tex": "TODO"}},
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
