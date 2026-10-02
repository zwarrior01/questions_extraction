"""Write the Ch 4 notes and the chapter manifest, then run the pipeline's code checks. Run from the repo root.
    python experiments/notes_gen/claude_notes/phy11_ch4/run.py [--math]   (--math lists every maths-outside-LaTeX field)"""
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
import importlib  # noqa: E402
MODULES = ["t41_44", "t45", "t46_48", "t49", "t410_411"]
import notes_core as core  # noqa: E402

notes = []
for name in MODULES:   # every NOTE_3x in each topic file, in order (files not written yet are skipped)
    if os.path.exists(os.path.join(HERE, name + ".py")):
        mod = importlib.import_module(name)
        notes += [getattr(mod, k) for k in dir(mod) if k.startswith("NOTE_")]
notes.sort(key=lambda n: [int(x) for x in n["topic"]["number"].split(".")])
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
# every part each bank figure (and each of its panels) really draws: links must point at one of them
_bp = json.loads(core.subprocess.run(["node", os.path.join("experiments", "notes_gen", "bankparts.js"), os.getcwd(), build.CH],
                                     capture_output=True, text=True, encoding="utf-8", check=True).stdout)
DRAWN = {f["fig_id"]: set(f["parts"]) for f in _bp}
DRAWN.update({f"{f['fig_id']}-{k}": set(v) for f in _bp for k, v in (f.get("panels") or {}).items()})
notes = [core.autolink(core.balance_answers(n)) for n in notes]   # spread answer positions, link part names to figures (as the pipeline does)
for n in notes:
    path = os.path.join(build.OUT, f"{n['topic']['number']}.note.json")
    with open(path, "w", encoding="utf-8") as fh:
        json.dump(n, fh, ensure_ascii=False, indent=1)
    cfg = {"subtopics": [{"key": s["key"]} for s in n["subtopics"]], "concepts": None}
    maths = core.math_problems(n)
    probs = core.structural_problems(n, cfg) + core.figure_problems(path) + ([] if "--math" in sys.argv else [f"{len(maths)} maths-style fields"] if maths else [])
    if "--math" in sys.argv:
        for m in maths:
            print("   ", m[:170])
    blocks = n["intro"] + [b for s in n["subtopics"] for b in s["blocks"]]
    ids = {b["id"] for b in blocks}
    # figure links must point at a figure on this page
    figs = {b["fig_id"] for b in blocks if b["type"] == "figure"}
    for s in walk_strings(n):
        for fig, part in re.findall(r"\{\{([\w-]+)\.([\w-]+)\|", s):
            if fig not in figs and not any(fig.startswith(f + "-") for f in figs):   # panels: <fig>-a, -b
                probs.append(f"link to missing figure {fig}.{part}")
            elif fig in DRAWN and part not in DRAWN[fig]:
                probs.append(f"link to a part the figure does not draw: {fig}.{part}")
        if "***" in s:
            probs.append(f"bold-italic markup: {s[:60]}")
    answers = [q["answer"] for b in blocks if b["type"] == "check" for q in b["questions"]]
    words = sum(len(re.sub(r"[$*_=]", "", s).split()) for s in walk_strings({"i": n["intro"], "s": n["subtopics"]}))
    total += words
    links = sum(len(re.findall(r"\{\{[\w-]+\.[\w-]+\|", s)) for s in walk_strings(n))
    print(f"{n['topic']['number']} {n['topic']['name']}: {len(n['subtopics'])} subtopics, {len(blocks)} blocks, {links} figure links, "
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
