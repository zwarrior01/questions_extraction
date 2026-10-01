"""Write the six notes and the chapter manifest, then run the pipeline's code checks. Run from the repo root."""
import json
import os
import re
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join("experiments", "notes_gen"))
sys.stdout.reconfigure(encoding="utf-8")

import build  # noqa: E402
import t21, t22, t23, t24_26  # noqa: E402,E401
import notes_core as core  # noqa: E402

notes = [t21.NOTE, t22.NOTE, t23.NOTE, t24_26.NOTE_24, t24_26.NOTE_25, t24_26.NOTE_26]
os.makedirs(build.OUT, exist_ok=True)


def walk_strings(x):
    if isinstance(x, dict):
        for v in x.values():
            yield from walk_strings(v)
    elif isinstance(x, list):
        for v in x:
            yield from walk_strings(v)
    elif isinstance(x, str):
        yield x


total = 0
notes = [core.autolink(n) for n in notes]   # link part names in the text to the figures (same as the pipeline)
for n in notes:
    path = os.path.join(build.OUT, f"{n['topic']['number']}.note.json")
    with open(path, "w", encoding="utf-8") as fh:
        json.dump(n, fh, ensure_ascii=False, indent=1)
    cfg = {"subtopics": [{"key": s["key"]} for s in n["subtopics"]], "concepts": None}
    probs = core.structural_problems(n, cfg) + core.figure_problems(path) + core.math_problems(n)
    blocks = n["intro"] + [b for s in n["subtopics"] for b in s["blocks"]]
    ids = {b["id"] for b in blocks}
    # figure links must point at a figure on this page
    figs = {b["fig_id"] for b in blocks if b["type"] == "figure"}
    for s in walk_strings(n):
        for fig, part in re.findall(r"\{\{([\w-]+)\.([\w-]+)\|", s):
            if fig not in figs and not any(fig.startswith(f + "-") for f in figs):   # panels: <fig>-a, -b
                probs.append(f"link to missing figure {fig}.{part}")
        if "***" in s:
            probs.append(f"bold-italic markup: {s[:60]}")
    answers = [q["answer"] for b in blocks if b["type"] == "check" for q in b["questions"]]
    words = sum(len(re.sub(r"[$*_=]", "", s).split()) for s in walk_strings({"i": n["intro"], "s": n["subtopics"]}))
    total += words
    print(f"{n['topic']['number']} {n['topic']['name']}: {len(n['subtopics'])} subtopics, {len(blocks)} blocks, "
          f"{len(figs)} figures, {len(answers)} MCQs (answer positions {sorted(set(answers))}), ~{words} words, "
          f"problems: {probs or 'none'}")

manifest = {"schema": "qx-notes-chapter/v1", "chapter": build.CHAPTER, "updated": time.strftime("%Y-%m-%d %H:%M"),
            "topics": [{"id": n["topic"]["id"], "number": n["topic"]["number"], "name": n["topic"]["name"],
                        "file": f"{n['topic']['number']}.note.json", "status": "ready",
                        "subtopics": [{"id": s["id"], "key": s["key"], "name": s["name"]} for s in n["subtopics"]],
                        "model": build.AUTHOR["model"], "mode": build.AUTHOR["mode"], "generated_on": n["generated_on"]}
                       for n in notes]}
for t in manifest["topics"]:   # keep the Jev NCERT coverage summary from verify/<n>.verify.json
    vp = os.path.join(build.OUT, "verify", f"{t['number']}.verify.json")
    if os.path.exists(vp):
        vs = [c["verdict"] for c in json.load(open(vp, encoding="utf-8"))["coverage"].values()]
        t["jev"] = {k: vs.count(k) for k in ("covered", "partly", "missing", "contradicted")}
with open(os.path.join(build.OUT, "manifest.json"), "w", encoding="utf-8") as fh:
    json.dump(manifest, fh, ensure_ascii=False, indent=1)
print("total words", total)
