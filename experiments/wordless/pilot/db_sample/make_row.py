"""One question from the database -> the row it would become in question_solutions (kind 'wordless').

  .venv/bin/python pilot/db_sample/make_row.py pilot/db_sample/<id>.plan.json [out_dir]

Writes <out_dir>/row.json (exactly what would be inserted) and builds a one-question player in <out_dir>/player.
"""
import hashlib
import json
import os
import subprocess
import sys

W = os.path.expanduser("~/manim-test/wordless")
sys.path.insert(0, W)
from wsp.cli import MANIFEST, build, check          # noqa: E402
from wsp.compile import compile_spec                  # noqa: E402


def sha(path):
    return hashlib.sha256(open(path, "rb").read()).hexdigest()[:12]


plan_path = sys.argv[1]
out = os.path.abspath(sys.argv[2] if len(sys.argv) > 2 else os.path.dirname(plan_path))
plan = json.load(open(plan_path))
R = check(plan)
assert R.ok, R.report()["errors"]
spec = compile_spec(R.model, MANIFEST, os.path.join(W, "chapters"))
rep = R.report()
row = {
    "source_key": plan["id"],                        # questions.id for questions that live in the DB
    "question_id": plan["id"],
    "short_id": plan["id"][:8],
    "kind": "wordless",
    "version": 1,
    "status": "draft",                               # a human publishes after looking at the page
    "schema_version": "wsp-1",
    "plan": plan,                                    # what the model wrote: the source of truth
    "spec": spec,                                    # what the page plays, compiled from the plan
    "report": {
        "ok": rep["ok"], "errors": rep["errors"], "warnings": rep["warnings"],
        "answers": rep["answers"], "chosen_option": R.model["chosen"],
        "laws": [{"step": s["find"], "law": (s.get("law") or {}).get("id")} for s in R.model["steps"]],
        "writer": {"model": "<API model id>", "prompt": "SOLVER_PROMPT " + sha(os.path.join(W, "prompt", "SOLVER_PROMPT.md")),
                   "repair_rounds": 0},
        "qa": None,                                  # filled by wsp.qa before publishing
    },
    "built_by": "wsp-1 engine " + sha(os.path.join(W, "engine.js")) + " laws " + sha(os.path.join(W, "laws", plan["subject"] + ".json")),
    "source_hash": hashlib.md5(json.dumps(plan, sort_keys=True, ensure_ascii=False).encode()).hexdigest(),
}
os.makedirs(out, exist_ok=True)
json.dump(row, open(os.path.join(out, "row.json"), "w"), ensure_ascii=False, indent=1)
build(os.path.join(out, "player"), [plan_path])
for k in ("plan", "spec", "report"):
    print(f"{k:7s} {len(json.dumps(row[k], ensure_ascii=False).encode()):6d} bytes")
print("chosen option:", R.model["chosen"], "| answers:", rep["answers"])
