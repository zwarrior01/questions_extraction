"""Step G: a reviewed chapter into Supabase, through the owner's own loader (experiments/solution_player/tools/intake.py).

  ./qf.sh load <slug> --batch <name> --prefix ABCD            dry run: what would be loaded, what is held back and why
  ./qf.sh load <slug> --batch <name> --prefix ABCD --commit   load it

Only rows of export/questions.verified.csv with verdict "ok" are loaded, and only if the question is exactly the one
exported (fingerprints.json: nobody edited it after the checks) and its figure's tool is reviewed and promoted (not
waiting in figures-lab.js). Then, with --commit, in this order:
  1. intake patterns export/patterns.csv           the chapter's models > levels > variants into problem_patterns
  2. intake import <owner csv> <sheet>             the questions into intake's work sheet (solution ids <PREFIX>_Qnnn)
  3. intake figure --render                        each figure's PNG into the question-media bucket
  4. intake check, stub                            the solution files, with the question exactly as intake writes it
  5. the factory's solution merged into each      (steps, why each wrong option is wrong, mistake, remember)
  6. intake check, then INTAKE_GENERATED=1 intake load   questions + published solutions + pattern links
Needs the database: run it where the repository's .env has the Supabase keys (the owner's machine or the VPS).
"""
import csv
import glob
import json
import os
import subprocess
import sys

from common import REPO, chapter_dir, load
from export import lab_tools
from export_intake import fingerprint
import solution32

SP = os.path.join(REPO, "experiments", "solution_player")
INTAKE = os.path.join(SP, "tools", "intake.py")
OWNER = ["id", "question_type", "subject", "class", "chapter", "subtopic", "subtopic_id", "question", "option_1", "option_2",
         "option_3", "option_4", "column_a", "column_b", "answer", "explanation", "pattern", "other_patterns", "difficulty",
         "image_url", "figure", "exam", "year", "notes"]


def db_python():
    for p in (os.environ.get("QF_DB_PY"), os.path.join(REPO, ".venv", "bin", "python"),
              os.path.expanduser("~/projects/questions_extraction/.venv/bin/python")):
        if p and os.path.exists(p):
            return p
    sys.exit("no Python with the database client: set QF_DB_PY to the project's .venv python")


def run(args, env=None):
    print("  $ intake " + " ".join(args[2:] if args[1] == INTAKE else args[1:]))
    r = subprocess.run(args, cwd=REPO, env=dict(os.environ, **(env or {})), capture_output=True, text=True)
    tail = (r.stdout + r.stderr).strip().splitlines()[-8:]
    print("    " + "\n    ".join(tail))
    if r.returncode:
        sys.exit("intake stopped: fix the above and run load again (finished steps are not repeated)")
    return r.stdout


def accepted(path):
    """ids the owner accepted in the review sheet (exported as CSV): an Accept column saying yes, y, ok, 1 or true"""
    rows = list(csv.DictReader(open(path, newline="", encoding="utf-8-sig")))
    col = next((c for c in (rows[0] if rows else {}) if c.strip().lower().startswith("accept")), None)
    idc = next((c for c in (rows[0] if rows else {}) if c.strip().lower() in ("id", "question id")), None)
    if not col or not idc:
        sys.exit(f"{path}: needs an Accept column and an ID column")
    return {r[idc].strip() for r in rows if (r.get(col) or "").strip().lower() in ("yes", "y", "ok", "1", "true", "accept", "accepted")}


def main(slug, batch, prefix, commit, accept=None):
    d = chapter_dir(slug)
    out = os.path.join(d, "export")
    ver = os.path.join(out, "questions.verified.csv")
    if not os.path.exists(ver):
        sys.exit("no export/questions.verified.csv: the review comes first (export/REVIEW_PACK.md)")
    rows = list(csv.DictReader(open(ver, newline="", encoding="utf-8-sig")))
    prints = load(os.path.join(out, "fingerprints.json"), {})
    bank = {b["id"]: b for b in load(f"{d}/bank.json")}
    lab = lab_tools()
    # a question already loaded (by any earlier batch: the first set, before more sets were added) is never loaded again
    loaded = {s["key"].rsplit(":", 1)[-1] for f in glob.glob(os.path.join(SP, "intake", "*.csv"))
              for s in csv.DictReader(open(f, newline="", encoding="utf-8")) if s.get("status") == "loaded" and s.get("key", "").startswith("csv:")}
    keep, held = [], []
    for r in rows:
        if r["id"] in loaded:
            continue
        if accept is not None and r["id"] not in accept:
            held.append((r["id"], "not accepted", "the owner did not mark it yes in the review sheet"))
            continue
        v = (r.get("verdict") or "").strip().lower()
        if v != "ok":
            held.append((r["id"], v or "no verdict", (r.get("feedback") or "")[:120]))
            continue
        opts = [r.get(f"option_{i}", "") for i in range(1, 5)]
        if r["id"] not in prints or fingerprint(r["question"], opts, r["answer"]) != prints[r["id"]]:
            held.append((r["id"], "changed after export", "the question, options or key differ from the checked export: fix it in the factory"))
            continue
        fig = json.loads(r["figure"]) if r.get("figure") else None
        if fig and fig["fig"] in lab:
            held.append((r["id"], "figure tool not reviewed", f"{fig['fig']} is still in figures-lab.js: review and promote it first"))
            continue
        sp = load(os.path.join(out, "solutions", r["id"] + ".json"))
        P = solution32.check(sp) if sp else ["no solution file"]
        if P:
            held.append((r["id"], "solution does not build", "; ".join(P)[:120]))
            continue
        keep.append(r)
    print(f"{len(keep)} rows to load, {len(held)} held back" + (f", {sum(1 for r in rows if r['id'] in loaded)} already loaded" if loaded else ""))
    for h in held:
        print(f"  held: {h[0]}  [{h[1]}]  {h[2]}")
    # the bank's format: Unicode maths becomes LaTeX between $...$ (tools/latex.py checks every string with KaTeX and a round trip)
    import latex
    TEXT = ["question", "option_1", "option_2", "option_3", "option_4"]
    conv = latex.convert_all([r[k] for r in keep for k in TEXT if r.get(k)])
    kept_uni = sorted({t for t, (c, why) in conv.items() if why})
    print(f"LaTeX: {sum(1 for t, (c, w) in conv.items() if c != t)} of {len(conv)} texts converted"
          + (f"; {len(kept_uni)} kept in Unicode (check failed):" if kept_uni else ""))
    for t in kept_uni:
        print(f"  {conv[t][1]}  |  {t[:100]}")
    owner_csv = os.path.join(out, f"intake_{batch}.csv")
    with open(owner_csv, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=OWNER, extrasaction="ignore")
        w.writeheader()
        for r in keep:
            row = dict({k: r.get(k, "") for k in OWNER}, notes=f"question factory {slug} {r['pattern']} ({r.get('role', '')})")
            row.update({k: conv[r[k]][0] for k in TEXT if r.get(k)})
            w.writerow(row)
    py = db_python()
    print(f"\n1. patterns ({'write' if commit else 'dry run'})")
    run([py, INTAKE, "patterns", os.path.join(out, "patterns.csv")] + ([] if commit else ["--dry-run"]))
    if not commit:
        print(f"\nDry run: {owner_csv} is ready ({len(keep)} rows). Run again with --commit to load them.")
        return
    sheet = os.path.join(SP, "intake", f"{batch}.csv")
    print("\n2. import"); run([py, INTAKE, "import", owner_csv, sheet, "--batch", batch, "--prefix", prefix])
    # figures before the solution stubs: intake stubs only a question whose figure already has its PNG
    print("\n3. figures"); run([py, INTAKE, "check", sheet])
    # read the sheet whole first: each `intake figure` rewrites it, and a reader still open on it would drift
    for s in list(csv.DictReader(open(sheet, newline="", encoding="utf-8"))):
        if s["figure"] and not s["image_url"] and s["status"] != "loaded":
            run([py, INTAKE, "figure", sheet, s["solution_id"], "--render"])
    print("\n4. check, stub"); run([py, INTAKE, "check", sheet]); run([py, INTAKE, "stub", sheet])
    print("\n5. the factory's solutions")
    srows = list(csv.DictReader(open(sheet, newline="", encoding="utf-8")))
    name = os.path.splitext(os.path.basename(owner_csv))[0]
    for s in srows:
        fid = s["key"].split(":", 2)[-1] if s["key"].startswith(f"csv:{name}:") else None
        p = os.path.join(SP, "questions", s["solution_id"] + ".json")
        if not fid or not os.path.exists(p) or s["status"] == "loaded":
            continue
        stub, ours = json.load(open(p)), load(os.path.join(out, "solutions", fid + ".json"))
        merged = dict(ours, question_id=stub["question_id"], question=dict(stub["question"]),
                      source=dict(stub.get("source", {}), **ours.get("source", {})))
        for o_new, o_ours in zip(merged["question"].get("options", []), ours["question"].get("options", [])):
            if o_ours.get("why_wrong"):
                o_new["why_wrong"] = o_ours["why_wrong"]
        with open(p, "w", encoding="utf-8") as fh:
            json.dump(merged, fh, indent=1, ensure_ascii=False)
            fh.write("\n")
    print(f"  {len(srows)} solution files written")
    print("\n6. check, load"); run([py, INTAKE, "check", sheet])
    run([py, INTAKE, "load", sheet], env={"INTAKE_GENERATED": "1"})
    print(f"\nLoaded. The work sheet is {os.path.relpath(sheet, REPO)}: commit it with the solution files.")
