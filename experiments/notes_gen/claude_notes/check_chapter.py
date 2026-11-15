"""Check hand-written notes for one chapter with the pipeline's code checks only, and write the chapter manifest.
No model is called: the Jev coverage check (notes_core.coverage_problems, and notes_core.check which includes it) is
left out on purpose. Nothing is written to the DB.

    python experiments/notes_gen/claude_notes/check_chapter.py <chapter_id> [--fix] [--no-manifest]

Reads frontend/notes/data/chapters/<chapter_id>/<topic>.note.json and the sources dumped by dump_sources.py
(claude_notes/sources/<chapter_id>/<topic>.json). --fix applies the pipeline's safe rewrites first (spread MCQ answer
positions, link figure part names in the text) and saves the notes. Exit code 1 when any problem is left. Run from the repo root."""
import json
import os
import re
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
sys.stdout.reconfigure(encoding="utf-8")

from dotenv import load_dotenv  # noqa: E402
load_dotenv(os.environ.get("QE_ENV") or "/home/san/projects/questions_extraction/.env")
import notes_core as core  # noqa: E402

cid = sys.argv[1]
OUT = os.path.join("frontend", "notes", "data", "chapters", cid)
SRC = os.path.join(HERE, "sources", cid)


def strings(x):
    if isinstance(x, dict):
        for v in x.values():
            yield from strings(v)
    elif isinstance(x, list):
        for v in x:
            yield from strings(v)
    elif isinstance(x, str):
        yield x


def num_key(n):
    return [int(x) for x in re.findall(r"\d+", n)]


files = sorted((f for f in os.listdir(OUT) if f.endswith(".note.json")), key=num_key)
bad, notes = 0, []
for f in files:
    path = os.path.join(OUT, f)
    n = json.load(open(path, encoding="utf-8"))
    num = n["topic"]["number"]
    src = os.path.join(SRC, f"{num}.json")
    cfg = json.load(open(src, encoding="utf-8")) if os.path.exists(src) else {}
    cfg.setdefault("subtopics", [{"key": s["key"]} for s in n["subtopics"]])
    cfg["concepts"] = None
    if "--fix" in sys.argv:
        n = core.autolink(core.balance_answers(n))
        with open(path, "w", encoding="utf-8") as fh:
            json.dump(n, fh, ensure_ascii=False, indent=1)
    figs = cfg.get("figures") or []
    probs = (core.structural_problems(n, cfg) + core.figure_problems(path) + core.math_problems(n)
             + core.see_problems(n, cfg.get("source_text", "")) + core.v2_problems(n, figs))
    if cfg.get("source_text"):
        probs += core.completeness_problems(n, cfg) + core.depth_problems(n, cfg)
    else:
        probs.append(f"no sources/{num}.json: run dump_sources.py first (completeness and depth not checked)")
    blocks = n.get("intro", []) + [b for s in n["subtopics"] for b in s["blocks"]]
    placed = {b["fig_id"] for b in blocks if b["type"] == "figure"}
    # a contrast block draws its own shared scene (spec v3): its fig_id can be linked too
    placed |= {(b.get("figure") or {}).get("fig_id") for b in blocks if b["type"] == "contrast"} - {None}
    for fg in figs:   # every textbook figure of the section must be on the page
        if fg.get("book_ref") and fg["fig_id"] not in placed:
            probs.append(f"textbook figure not placed: {fg['fig_id']} ({fg['book_ref']})")
    for s in strings(n):
        for fig, part in re.findall(r"\{\{([\w-]+)\.([\w-]+)\|", s):
            if fig not in placed and not any(fig.startswith(p + "-") for p in placed):
                probs.append(f"link to a figure not on the page: {fig}.{part}")
    answers = [q["answer"] for b in blocks if b["type"] == "check" for q in b["questions"]]
    print(f"{num} {n['topic']['name']}: {len(n['subtopics'])} subtopics, {len(blocks)} blocks, {len(placed)} figures, "
          f"{len(answers)} MCQs, problems: {len(probs) or 'none'}")
    for p in probs:
        print("   -", p)
    bad += len(probs)
    notes.append(n)

if notes and "--no-manifest" not in sys.argv:
    ch = notes[0]["chapter"]
    manifest = {"schema": "qx-notes-chapter/v1", "chapter": ch, "updated": time.strftime("%Y-%m-%d %H:%M"),
                "topics": [{"id": n["topic"]["id"], "number": n["topic"]["number"], "name": n["topic"]["name"],
                            "file": f"{n['topic']['number']}.note.json", "status": "ready",
                            "subtopics": [{"id": s["id"], "key": s["key"], "name": s["name"]} for s in n["subtopics"]],
                            "model": n["author"]["model"], "mode": n["author"]["mode"], "generated_on": n["generated_on"]} for n in notes]}
    with open(os.path.join(OUT, "manifest.json"), "w", encoding="utf-8") as fh:
        json.dump(manifest, fh, ensure_ascii=False, indent=1)
print(f"{len(notes)} notes, {bad} problems")
sys.exit(1 if bad else 0)
