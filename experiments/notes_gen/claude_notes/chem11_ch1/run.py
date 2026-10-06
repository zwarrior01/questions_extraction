"""Claude's Chemistry 11 Ch 1 notes (the §1.9 reference) through the production finish and checks. Run from the repo root:

    python experiments/notes_gen/claude_notes/chem11_ch1/run.py [--no-jev]

Writes frontend/notes/data/chapters/<chapter>/<n>.note.json (local file; publishing is a separate, approved step)."""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join("experiments", "notes_gen"))
sys.stdout.reconfigure(encoding="utf-8")

import notes_core as core  # noqa: E402
import chapter_notes as cn  # noqa: E402
import t19  # noqa: E402

CHAPTER = "63b0bfb0-3056-4f6a-99e3-8899694055ee"
AUTHOR = {"kind": "claude", "model": "claude-opus-5-5", "mode": "hand-written", "spec": core.SPEC}
NOTES = {"1.9": t19.BODY}

chapter, cfgs, _ = cn.topic_configs(CHAPTER, set(NOTES), propose=False)
for cfg in cfgs:
    num = cfg["topic"]["number"]
    body = NOTES[num]
    note = core.finish(body, cfg, AUTHOR)
    if body.get("intro_title"):
        note["intro_title"] = body["intro_title"]
    path = cfg["out_path"]
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as fh:
        json.dump(note, fh, ensure_ascii=False, indent=1)
    if "--no-jev" in sys.argv:
        probs = (core.structural_problems(note, cfg) + core.figure_problems(path) + core.math_problems(note)
                 + core.v2_problems(note, cfg.get("figures") or []) + core.completeness_problems(note, cfg) + core.depth_problems(note, cfg))
    else:
        probs = core.check(note, path, cfg)
    print(f"{num} {cfg['topic']['name']}: {len(probs)} problems")
    for p in probs:
        print("   -", p)
print("manifest:", cn.write_manifest(chapter, cfgs, [], {}))
