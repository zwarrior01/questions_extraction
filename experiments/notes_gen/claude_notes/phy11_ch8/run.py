"""Write the six Ch 8 notes and the chapter manifest, then run the pipeline's code checks. Run from the repo root.
    python experiments/notes_gen/claude_notes/phy11_ch8/run.py [--math]   (--math lists every maths-outside-LaTeX field)"""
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
import t81_83, t84, t85, t86  # noqa: E402,E401
import notes_core as core  # noqa: E402

notes = [t81_83.NOTE_81, t81_83.NOTE_82, t81_83.NOTE_83, t84.NOTE_84, t85.NOTE_85, t86.NOTE_86]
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
notes = [core.autolink(core.balance_answers(n)) for n in notes]   # spread answer positions, link part names to figures (as the pipeline does)
# autolink matches words, not meaning: "its own weight" (of a bridge) is not the I-section's weight meter
KEEP_OUT = {"bm-p1": "isec.", "bm-p2": "isec."}


def unlink(x, prefix):
    return re.sub(r"\{\{" + re.escape(prefix) + r"[\w-]+\|([^}]*)\}\}", r"\1", x)


for n in notes:
    for s in n["subtopics"]:
        for b in s["blocks"]:
            if b["id"] in KEEP_OUT and "text" in b:
                b["text"] = unlink(b["text"], KEEP_OUT[b["id"]])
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
