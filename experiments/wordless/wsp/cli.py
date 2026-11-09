"""wsp command line.

  python -m wsp.cli check plan.json [--key key.json]     solve + check one plan, print the report (exit 1 on errors)
  python -m wsp.cli build out_dir plan.json ...           compile plans into a player in out_dir (problems.js + app)
"""
import json
import os
import shutil
import sys

from .compile import compile_spec
from .solve import solve_plan

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MANIFEST = json.load(open(os.path.join(ROOT, "figtools.json")))


def check(plan, key=None):
    try:
        return solve_plan(plan, key=key, manifest=MANIFEST)
    except Exception as e:                      # a checker bug must never stop a batch: report it for a human
        import traceback
        from .solve import Result
        R = Result()
        R.err("INTERNAL", "checker", f"the checker crashed ({type(e).__name__}: {e}); this is a program bug, not a plan error.",
              traceback.format_exc(limit=3).strip().splitlines()[-3])
        return R


def compile_plans(paths, colors_dir=None, keys=None):
    specs, reports = [], []
    for p in paths:
        plan = json.load(open(p))
        R = check(plan, (keys or {}).get(plan.get("id")))
        reports.append({"file": p, "id": plan.get("id"), **R.report()})
        if R.ok:
            specs.append(compile_spec(R.model, MANIFEST, colors_dir or os.path.join(ROOT, "chapters")))
    return specs, reports


def build(out, paths, keys=None):
    specs, reports = compile_plans(paths, keys=keys)
    os.makedirs(out, exist_ok=True)
    with open(os.path.join(out, "problems.js"), "w") as fh:
        fh.write("// compiled by wsp (do not edit): wordless solution specs\nconst PROBLEMS = " + json.dumps(specs, ensure_ascii=False) + ";\n")
    for f in ("engine.js", "figtools.js", "index.html"):
        shutil.copy2(os.path.join(ROOT, f), out)
    import build as B          # KaTeX + test pages
    B.vendor(out)
    return specs, reports


if __name__ == "__main__":
    cmd = sys.argv[1]
    if cmd == "check":
        plan = json.load(open(sys.argv[2]))
        key = json.load(open(sys.argv[sys.argv.index("--key") + 1])) if "--key" in sys.argv else None
        R = check(plan, key)
        print(json.dumps(R.report(), indent=1, ensure_ascii=False, default=str))
        sys.exit(0 if R.ok else 1)
    if cmd == "build":
        sys.path.insert(0, ROOT)
        specs, reports = build(sys.argv[2], sys.argv[3:])
        for r in reports:
            print(("OK  " if r["ok"] else "ERR ") + str(r["id"]), "" if r["ok"] else json.dumps(r["errors"])[:400])
        print(f"{len(specs)} of {len(reports)} compiled")
