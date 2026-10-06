"""
Side-by-side notes comparison: the same chapter written by several models from the production prompt (notes_core).

    python experiments/notes_gen/compare_models.py <chapter_id> [--models muse-spark-1.3-contributor,gpt-6-luna] [--topics 14.1,14.2]

Every model gets the production prompt per topic (notes_core.build_prompt: spec v2, the style example, the topic's DB
subtopics, the chapter's figure-bank figures with part ids, the NCERT text) and the production checks and code fixes.
Real-time calls only, so timings compare. Each model: write → checks → one repair round → checks.
Notes go to frontend/notes/data/chapters/cmp-<chapter8>-<tag>/ (view with notes/compare.html); run stats (tokens, $,
seconds, problems, Jev coverage) to experiments/notes_gen/compare_runs.json and data/compare_summary.json.
"""

import json
import os
import re
import sys
import time
from concurrent.futures import ThreadPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, ROOT)
sys.path.insert(0, HERE)
import notes_core as core  # noqa: E402  (loads backend/.env)
import generate_notes as g  # noqa: E402
import chapter_notes as cn  # noqa: E402

DATA = os.path.join(ROOT, "frontend", "notes", "data", "chapters")
RUNS = os.path.join(HERE, "compare_runs.json")
SUMMARY = os.path.join(ROOT, "frontend", "notes", "data", "compare_summary.json")
TAGS = {"muse-spark-1.3-contributor": "muse", "gpt-6-luna": "luna", "gpt-5.6-terra": "terra"}


def run_one(model: str, cfg: dict, folder: str) -> dict:
    tag, num = TAGS.get(model, model), cfg["topic"]["number"]
    path = os.path.join(DATA, folder, f"{num}.note.json")
    os.makedirs(os.path.dirname(path), exist_ok=True)
    author = {"kind": "llm", "model": model, "mode": "realtime", "spec": core.SPEC,
              "settings": core.SETTINGS[core.provider_for_model(model)]}
    steps, t0 = [], time.perf_counter()

    def save(body):
        note = core.finish(body, cfg, author)
        note["chapter"] = {**cfg["chapter"], "id": folder}
        with open(path, "w", encoding="utf-8") as fh:
            json.dump(note, fh, ensure_ascii=False, indent=1)
        return note

    first, problems, err = [], [], None
    try:
        raw, info = core.realtime(model, core.build_prompt(cfg))
        steps.append({"step": "write", **info})
        body = g.parse_json(raw) if raw.strip() else {}
        if not isinstance(body, dict) or not body.get("subtopics"):
            raise ValueError("no usable note JSON")
        note = save(body)
        first = problems = core.check(note, path, cfg)
        steps.append({"step": "check", "problems": first})
        if first:
            raw2, info2 = core.realtime(model, core.repair_prompt(body, first))
            steps.append({"step": "repair", **info2})
            body2 = g.parse_json(raw2) if raw2.strip() else {}
            if isinstance(body2, dict) and body2.get("subtopics"):
                note = save(body2)
                problems = core.check(note, path, cfg)
                steps.append({"step": "check after repair", "problems": problems})
    except Exception as e:
        err = f"{type(e).__name__}: {e}"
    total = {k: round(sum(s.get(k) or 0 for s in steps), 6) for k in ("input_tokens", "output_tokens", "reasoning_tokens", "usd")}
    secs = round(time.perf_counter() - t0, 1)
    print(f"   {tag} {num}: ${total['usd']} in={total['input_tokens']} out={total['output_tokens']} {secs}s, "
          f"first-draft problems {len(first)}, left {len(problems)} {err or ''}", flush=True)
    return {"model": model, "topic": num, "folder": folder, "total": total, "seconds": secs,
            "first_problems": first, "remaining_problems": problems, "error": err, "steps": steps}


def write_manifest(folder: str, chapter: dict, cfgs: list, model: str, jev: dict):
    """Merge into the folder's manifest: a run of some topics keeps the others listed."""
    mp = os.path.join(DATA, folder, "manifest.json")
    done = {c["topic"]["number"] for c in cfgs}
    topics = [t for t in (json.load(open(mp, encoding="utf-8")).get("topics", []) if os.path.exists(mp) else [])
              if t["number"] not in done]
    for c in cfgs:
        p = os.path.join(DATA, folder, f"{c['topic']['number']}.note.json")
        if not os.path.exists(p):
            continue
        n = json.load(open(p, encoding="utf-8"))
        topics.append({**c["topic"], "file": os.path.basename(p), "status": "ready", "model": model, "mode": "realtime",
                       "subtopics": [{"id": s.get("id"), "key": s.get("key"), "name": s.get("name")} for s in n["subtopics"]],
                       "generated_on": n.get("generated_on"), **({"jev": jev[c["topic"]["number"]]} if c["topic"]["number"] in jev else {})})
    topics.sort(key=lambda t: [int(x) for x in t["number"].split(".")])
    with open(mp, "w", encoding="utf-8") as fh:
        json.dump({"schema": "qx-notes-chapter/v1", "chapter": {**chapter, "id": folder}, "updated": time.strftime("%Y-%m-%d %H:%M"),
                   "topics": topics}, fh, ensure_ascii=False, indent=1)


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    args = sys.argv[1:]
    chapter_id = args[0]
    models = (args[args.index("--models") + 1] if "--models" in args else "muse-spark-1.3-contributor,gpt-6-luna").split(",")
    only = set(args[args.index("--topics") + 1].split(",")) if "--topics" in args else None
    chapter, cfgs, _ = cn.topic_configs(chapter_id, only, propose=False)
    jobs = [(m, c, f"cmp-{chapter_id[:8]}-{TAGS.get(m, m)}") for m in models for c in cfgs]
    print(f"{len(jobs)} topic runs: {models} x {[c['topic']['number'] for c in cfgs]}", flush=True)
    with ThreadPoolExecutor(max_workers=6) as pool:
        results = list(pool.map(lambda j: run_one(*j), jobs))
    summary, page = {}, json.load(open(SUMMARY, encoding="utf-8")) if os.path.exists(SUMMARY) else {}
    for m in models:
        folder = f"cmp-{chapter_id[:8]}-{TAGS.get(m, m)}"
        jev = {}
        for c in cfgs:   # final Jev coverage of what was saved
            p = os.path.join(DATA, folder, f"{c['topic']['number']}.note.json")
            if os.path.exists(p):
                try:
                    jev[c["topic"]["number"]] = cn.verify_topic({**c, "out_path": p})
                except Exception as e:
                    print(f"   Jev {folder} {c['topic']['number']} skipped: {e}", flush=True)
        write_manifest(folder, chapter, cfgs, m, jev)
        rs = [r for r in results if r["model"] == m]
        summary[m] = {"usd": round(sum(r["total"]["usd"] for r in rs), 6),
                      "input_tokens": sum(r["total"]["input_tokens"] for r in rs),
                      "output_tokens": sum(r["total"]["output_tokens"] for r in rs),
                      "seconds_max_topic": max((r["seconds"] for r in rs), default=0),
                      "first_draft_problems": sum(len(r["first_problems"]) for r in rs),
                      "remaining_problems": sum(len(r["remaining_problems"]) for r in rs),
                      "repairs": sum(any(s["step"] == "repair" for s in r["steps"]) for r in rs),
                      "errors": [r["error"] for r in rs if r["error"]],
                      "jev": {k: sum(v.get(k, 0) for v in jev.values()) for k in ("covered", "partly", "missing", "contradicted")}}
        page.setdefault(folder, {"model": m, "topics": {}})["topics"].update(
            {r["topic"]: {"usd": r["total"]["usd"], "seconds": r["seconds"]} for r in rs})
    with open(SUMMARY, "w", encoding="utf-8") as fh:
        json.dump(page, fh, indent=1)
    old = json.load(open(RUNS, encoding="utf-8")) if os.path.exists(RUNS) else []
    with open(RUNS, "w", encoding="utf-8") as fh:
        json.dump(old + [{"chapter": chapter_id, "date": time.strftime("%Y-%m-%d %H:%M"), "summary": summary, "runs": results}],
                  fh, ensure_ascii=False, indent=1)
    print(json.dumps(summary, indent=1, ensure_ascii=False))


if __name__ == "__main__":
    main()
