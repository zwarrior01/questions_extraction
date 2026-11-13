"""qf: the question factory with no API. The agent running it (Codex, or any assistant that can run commands)
is the writer and the solver; these commands give it its instructions and check everything it writes.
Read CODEX_FACTORY.md first. Run through ./qf.sh (it sets up the Python environment).

  ./qf.sh chapters [words]               the chapters that can be made (db/chapters.csv), and how far each is
  ./qf.sh start <slug>                   set up chapters/<slug>/ from db/chapters/<slug>.json
  ./qf.sh status <slug>                  what is done, and the next command
  ./qf.sh prompt map <slug>              -> prompts/map.md        you write chapters/<slug>/pattern_tree.json
  ./qf.sh check map <slug>               coverage and consistency of the pattern map
  ./qf.sh prompt level <slug> <level>    -> prompts/level_<L>.md  you write chapters/<slug>/drafts/<L>.json
  ./qf.sh check level <slug> <L|all>     every question checked (numericals solved by code, figures, solutions)
  ./qf.sh tool <name>                    one figure tool's documentation (params, parts, example)
  ./qf.sh figures <slug>                 questions waiting for a drawing no tool makes yet
  ./qf.sh finalize <slug>                options shuffled, bank.json
  ./qf.sh blind pack <slug>              -> blind/BLIND.md: a NEW session solves it without the keys
  ./qf.sh blind check <slug>             the blind answers against the keys
  ./qf.sh render <slug>                  every figure as a PNG (figs/)
  ./qf.sh export <slug>                  export/: the CSVs, solutions, figures and REVIEW_PACK.md (committed)
  ./qf.sh load <slug> --batch <b> --prefix ABCD [--commit]
                                         after the owner's review: into Supabase through intake.py (dry run unless --commit)
  ./qf.sh auto <slug> [--rounds 3] | --next | auto usage
                                         all of it unattended: Codex writes, blind-solves and fixes, Gemini reviews
                                         (tools/auto.py; its own worktree in ~/projects/qf_runs/<slug>)
"""
import csv
import glob
import json
import os
import re
import shutil
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
TOOLS = os.path.join(HERE, "tools")
sys.path.insert(0, TOOLS)
os.environ.setdefault("QF_STRICT", "1")              # questions must carry their worked solution
from common import REPO, chapter_dir, dump, load    # noqa: E402

DB = os.path.join(HERE, "db")


def die(msg):
    print(msg)
    sys.exit(1)


def chapters_index():
    return list(csv.DictReader(open(os.path.join(DB, "chapters.csv"))))


def tree_levels(tree):
    return [(m, lv) for m in tree["models"] for lv in m["levels"]]


# ---------------------------------------------------------------- where a chapter is
def stage(slug):
    d = os.path.join(HERE, "chapters", slug)
    s = {"started": os.path.exists(f"{d}/chapter.json"), "map": False, "levels": 0, "levels_pass": 0, "levels_total": 0,
         "bank": os.path.exists(f"{d}/bank.json"), "blind": 0, "figs_waiting": 0, "export": os.path.exists(f"{d}/export/questions.csv")}
    cov = load(f"{d}/coverage.json")
    tree = load(f"{d}/pattern_tree.json")
    s["map"] = bool(tree) and cov is not None and not cov.get("problems")
    if tree:
        levels = [lv["code"] for _, lv in tree_levels(tree)]
        s["levels_total"] = len(levels)
        for L in levels:
            it = load(f"{d}/items/{L}.json")
            if it:
                s["levels"] += 1
                s["levels_pass"] += all(r.get("item") and not r["problems"] for r in it["items"])
                s["figs_waiting"] += sum(1 for r in it["items"] if (r.get("item") or {}).get("figure_request") and not (r.get("item") or {}).get("figure"))
    if s["bank"]:
        b = load(f"{d}/bank.json")
        s["blind"] = sum(1 for x in b if (x.get("blind") or {}).get("agrees"))
        s["bank_n"] = len(b)
    return s


def next_step(slug, s):
    if not s["started"]:
        return f"./qf.sh start {slug}"
    if not s["map"]:
        return f"./qf.sh prompt map {slug}   (then write pattern_tree.json and ./qf.sh check map {slug})"
    if s["levels"] < s["levels_total"] or s["levels_pass"] < s["levels_total"]:
        return f"./qf.sh prompt level {slug} <next level>   (write drafts/<L>.json, then ./qf.sh check level {slug} <L>)"
    if s["figs_waiting"]:
        return f"./qf.sh figures {slug}   ({s['figs_waiting']} questions wait for a drawing: reuse a tool or make one with figkit)"
    if not s["bank"]:
        return f"./qf.sh finalize {slug}"
    if s["blind"] < s.get("bank_n", 0):
        return f"./qf.sh blind pack {slug}   (a NEW session solves blind/BLIND.md; then ./qf.sh blind check {slug})"
    if not s["export"]:
        return f"./qf.sh render {slug} && ./qf.sh export {slug}"
    return "done: commit, push, and tell the owner the export is ready for review"


def cmd_chapters(words):
    for r in chapters_index():
        if r["ready"] != "yes":
            continue
        if words and not all(w.lower() in (r["slug"] + " " + r["chapter"] + " " + r["subject"]).lower() for w in words):
            continue
        s = stage(r["slug"])
        where = "not started" if not s["started"] else ("exported" if s["export"] else f"map {'ok' if s['map'] else '…'}, levels {s['levels_pass']}/{s['levels_total']}")
        print(f"{r['slug']:55s} {r['subject'][:22]:22s} {r['chapter'][:40]:40s} {where}")


def cmd_start(slug, owner=None):
    src = os.path.join(DB, "chapters", slug + ".json")
    if not os.path.exists(src):
        die(f"no chapter '{slug}' in db/chapters/ (./qf.sh chapters lists them; a missing one needs tools/export_db.py, run by the owner)")
    d = chapter_dir(slug)
    shutil.copy2(src, f"{d}/chapter.json")
    import digest
    digest.make(slug, owner)
    os.makedirs(f"{d}/refs", exist_ok=True)
    if not os.path.exists(f"{d}/refs/sources.json"):
        dump(f"{d}/refs/sources.json", [])
    print(f"{slug}: started. Next: {next_step(slug, stage(slug))}")


def cmd_status(slug):
    s = stage(slug)
    print(json.dumps(s, indent=1))
    print("next:", next_step(slug, s))


# ---------------------------------------------------------------- the pattern map
def cmd_prompt_map(slug):
    import pattern_map
    d = chapter_dir(slug)
    dg = load(f"{d}/digest.json") or die("run start first")
    refs = load(f"{d}/refs/sources.json", [])
    text = ["# Pattern map for this chapter", "", "You are the planner described below. Read everything, then WRITE the JSON object to "
            f"`experiments/question_factory/chapters/{slug}/pattern_tree.json` and run `./qf.sh check map {slug}`; fix every problem it "
            "lists and check again until it says 0 problems.", "",
            f"Reference questions: {len(refs)} sources in refs/sources.json." + ("" if refs else " None yet: collect them first (CODEX_FACTORY.md, step 2): "
            "the map must place every reference question in a variant."), "", "## Instructions", "", pattern_map.SYSTEM, "", "## Inputs", "",
            pattern_map.build_user(dg, f"{d}/refs")]
    os.makedirs(f"{d}/prompts", exist_ok=True)
    open(f"{d}/prompts/map.md", "w").write("\n".join(text))
    print(f"wrote chapters/{slug}/prompts/map.md ({len(''.join(text)) // 1000} k characters)")


def cmd_check_map(slug):
    import pattern_map
    d = chapter_dir(slug)
    tree = load(f"{d}/pattern_tree.json") or die("no pattern_tree.json yet")
    dg = load(f"{d}/digest.json")
    fixed = pattern_map.fix_ids(tree, dg)
    P, stats = pattern_map.check(tree, dg)
    refs = load(f"{d}/refs/sources.json", [])
    if refs and not tree.get("reference_map"):
        P.append("reference_map is empty although refs/ has sources: place every reference question")
    dump(f"{d}/pattern_tree.json", tree)
    dump(f"{d}/coverage.json", {"problems": P, "stats": stats})
    if fixed:
        print("ids repaired:", fixed)
    print(json.dumps(stats))
    print(f"{len(P)} problems" + "".join(f"\n - {p}" for p in P))
    sys.exit(1 if P else 0)


# ---------------------------------------------------------------- writing the questions
def subject_tools(subject):
    cat = json.loads(subprocess.run(["node", os.path.join(TOOLS, "fig_catalog.js")], capture_output=True, text=True).stdout)
    out = [t for t in cat if not subject or subject in (t.get("subjects") or [subject]) or not t.get("subjects")]
    return [t for t in out if t["tool"] not in ("kit_demo", "lab_setup", "portrait")]


def cmd_prompt_level(slug, L):
    import generate
    d = chapter_dir(slug)
    tree, ch = load(f"{d}/pattern_tree.json"), load(f"{d}/chapter.json")
    hit = [(m, lv) for m, lv in tree_levels(tree) if lv["code"] == L] or die(f"no level {L} in the pattern map")
    m, lv = hit[0]
    tools = subject_tools(ch["subject"])
    compact = [{"tool": t["tool"], "title": t["title"]} for t in tools]
    user = generate.level_input(lv, m, ch, compact)
    text = ["# Write the questions of one level", "",
            f"You are the writer described below. WRITE `experiments/question_factory/chapters/{slug}/drafts/{L}.json` as "
            "{\"items\": [...]} (one item per variant), then run `./qf.sh check level " + slug + " " + L + "` and fix every problem "
            "it lists, until the level passes. Figure tools: the list below gives names and titles only; read a tool's "
            "params with `./qf.sh tool <name>` before you use it. Write numbers in Unicode, never compute an answer in your head: "
            "a numerical's plan is solved by the program.", "", "## Instructions", "", generate.SYSTEM, "",
            "# The plan format (numerical questions)", "", generate.PLAN_FORMAT, "", "## This level", "", user]
    os.makedirs(f"{d}/prompts", exist_ok=True)
    open(f"{d}/prompts/level_{L}.md", "w").write("\n".join(text))
    print(f"wrote chapters/{slug}/prompts/level_{L}.md ({len(''.join(text)) // 1000} k characters)")


def cmd_check_level(slug, which):
    import generate
    d = chapter_dir(slug)
    tree = load(f"{d}/pattern_tree.json")
    levels = [lv for _, lv in tree_levels(tree)] if which == "all" else [lv for _, lv in tree_levels(tree) if lv["code"] == which]
    bad = 0
    for lv in levels:
        dr = load(f"{d}/drafts/{lv['code']}.json")
        if not dr:
            if which != "all":
                die(f"no drafts/{lv['code']}.json")
            continue
        want = [v["code"] for v in lv["variants"]]
        items = {it.get("variant"): it for it in dr.get("items", []) if isinstance(it, dict)}
        verdict = generate.figures({k: items[k] for k in want if k in items})
        rows = []
        for v in want:
            it = items.get(v)
            if not it:
                rows.append({"variant": v, "item": None, "problems": ["no item for this variant"], "solved": None, "round": None})
                continue
            P, solved = generate.check_item(it, v, verdict)
            rows.append({"variant": v, "item": it, "problems": P, "solved": solved, "round": "codex"})
        model = next(m["code"] for m, l in tree_levels(tree) if l["code"] == lv["code"])
        dump(f"{d}/items/{lv['code']}.json", {"level": lv["code"], "model": model, "items": rows, "usage": []})
        for r in rows:
            if r["problems"]:
                bad += 1
                print(f"{r['variant']}: " + "; ".join(r["problems"]))
        print(f"{lv['code']}: {sum(1 for r in rows if not r['problems'])} of {len(rows)} pass")
    sys.exit(1 if bad else 0)


def cmd_tool(name):
    cat = {t["tool"]: t for t in json.loads(subprocess.run(["node", os.path.join(TOOLS, "fig_catalog.js")], capture_output=True, text=True).stdout)}
    t = cat.get(name) or die(f"no tool '{name}' (./qf.sh tool list: all names)" if name != "list" else "\n".join(sorted(cat)))
    print(json.dumps({k: t.get(k) for k in ("tool", "title", "use_when", "params", "parts", "example")}, ensure_ascii=False, indent=1))


def cmd_figures(slug):
    d = chapter_dir(slug)
    n = 0
    for f in sorted(glob.glob(f"{d}/items/*.json")):
        for r in load(f)["items"]:
            it = r.get("item") or {}
            if it.get("figure_request") and not it.get("figure"):
                n += 1
                print(f"{r['variant']}: {it['figure_request']}")
    print(f"{n} questions wait for a drawing." + ("" if not n else """
For each: if a tool (./qf.sh tool list) can draw it faithfully, put {"fig", "params"} in the item's "figure" in its
drafts file (and drop "needs_tool"), then ./qf.sh check level. If none can, make the tool with figkit
(experiments/figkit/FIGKIT.md): write a brief in experiments/figkit/briefs/ with this question in its "situations"
("<Chapter> <variant>"), make and check the tool in figures-lab.js, then attach it the same way. Group requests that
one general tool can serve."""))


# ---------------------------------------------------------------- blind solving (a second, separate session)
def numeric(opts):
    return all(re.match(r"\s*[-−]?\d", o) for o in opts)


def cmd_blind_pack(slug):
    d = chapter_dir(slug)
    bank = load(f"{d}/bank.json") or die("finalize first")
    os.makedirs(f"{d}/blind", exist_ok=True)
    # only questions without an agreeing blind solve: after a fix round, just the changed ones
    pack = [{"id": b["id"], "question": b["item"]["question"], "options": b["item"]["options"],
             "numeric": numeric(b["item"]["options"]),
             **({"figure": {"fig": b["item"]["figure"]["fig"], "params": b["item"]["figure"].get("params", {})}} if isinstance(b["item"].get("figure"), dict) else {})}
            for b in bank if not (b.get("blind") or {}).get("agrees")]
    if not pack:
        print("every question already has an agreeing blind solve: next, ./qf.sh render and export")
        return
    dump(f"{d}/blind/pack.json", pack)
    kit = os.path.relpath(os.path.join(REPO, "experiments", "wordless", "prompt", "SOLVER_PROMPT.md"), REPO)
    open(f"{d}/blind/BLIND.md", "w").write(f"""# Blind solve: {slug}

You are a careful teacher solving {len(pack)} multiple-choice questions you have never seen. This must be a NEW
session: do not open anything under chapters/{slug}/ except this folder (blind/): not items/, drafts/, bank.json,
export/ or prompts/ (they hold the keys). Your answers are compared with the keys afterwards.

The questions are in `chapters/{slug}/blind/pack.json` (a figure is given as the data it is drawn from).

Write `chapters/{slug}/blind/answers.json`: one entry per question id.
- "numeric": true (the options are numbers): {{"plan": {{...}}}}, a solution plan in the format of `{kit}` (read it
  first). Never calculate: the program solves your plan and picks the option. Copy the question text exactly into
  the plan's "question"; "options" lists the four options with labels "a"-"d" in order.
- otherwise: {{"answer": <1-4>, "reason": "<one sentence>", "doubt": "<empty, or what is ambiguous or wrong>"}}

Then run `./qf.sh blind check {slug}` (it reports only agree/disagree, never the keys) and stop.
""")
    print(f"wrote chapters/{slug}/blind/BLIND.md and pack.json ({len(pack)} questions). Start a NEW session for it.")


def cmd_blind_check(slug):
    import generate
    d = chapter_dir(slug)
    bank, ans = load(f"{d}/bank.json"), load(f"{d}/blind/answers.json") or die("no blind/answers.json")
    agree = dis = miss = 0
    for b in bank:
        a = ans.get(b["id"])
        it = b["item"]
        if not a:
            if not (b.get("blind") or {}).get("agrees"):
                miss += 1
            continue
        if numeric(it["options"]) and isinstance(a.get("plan"), dict):
            plan = dict(a["plan"], question=it["question"], id=b["id"], schema="wsp-1")
            plan.setdefault("subject", "physics")
            plan["figure"] = None
            R = generate.wsp_check(plan)
            rep = R.report()
            if not rep["ok"]:
                b["blind"] = {"kind": "plan", "ok": False, "why": "; ".join(e["code"] + ": " + e["message"] for e in rep["errors"])[:600], "plan": plan}
                print(f"{b['variant']}: blind plan does not solve: {b['blind']['why'][:200]}")
                dis += 1
                continue
            pick = "abcd".index(R.model["chosen"]) + 1 if R.model.get("chosen") else None
            b["blind"] = {"kind": "plan", "ok": True, "answer": pick, "agrees": pick == it["answer"], "plan": plan,
                          "values": {k: f"{x['tex']} {x['unit']}" for k, x in rep["answers"].items()}}
        else:
            pick = a.get("answer")
            b["blind"] = {"kind": "reason", "ok": isinstance(pick, int), "answer": pick, "agrees": pick == it["answer"],
                          "reason": a.get("reason", ""), "doubt": a.get("doubt", "")}
        if b["blind"].get("agrees"):
            agree += 1
        else:
            dis += 1
            print(f"{b['variant']}: DISAGREES" + (f" (doubt: {a.get('doubt')})" if a.get("doubt") else ""))
    dump(f"{d}/bank.json", bank)
    print(f"{agree} agree, {dis} disagree, {miss} not answered")
    sys.exit(1 if dis or miss else 0)


# ---------------------------------------------------------------- figures, export, load
def cmd_render(slug):
    """every figure, drawn by the library (with the lab's new tools) in the app's fonts, as figs/<variant>.png"""
    import functools
    import http.server
    import threading
    from playwright.sync_api import sync_playwright
    d = chapter_dir(slug)
    os.makedirs(f"{d}/figs", exist_ok=True)
    jobs = []
    for f in sorted(glob.glob(f"{d}/items/*.json")):
        for r in load(f)["items"]:
            it = r.get("item") or {}
            if isinstance(it.get("figure"), dict) and it["figure"].get("fig"):
                jobs.append((r["variant"], {"fig": it["figure"]["fig"], "params": it["figure"].get("params", {})}))

    class Q(http.server.SimpleHTTPRequestHandler):
        def log_message(self, *a):
            pass
    srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Q, directory=REPO))
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    try:
        with sync_playwright() as p:
            b = p.chromium.launch()
            page = b.new_page(viewport={"width": 700, "height": 1000}, device_scale_factor=2)
            page.goto(f"http://127.0.0.1:{srv.server_port}/experiments/figkit/harness.html")
            page.wait_for_selector("body[data-ready='1']", timeout=30000)
            for v, spec in jobs:
                res = page.evaluate("([s, w]) => FK.draw(s, w)", [spec, 640])
                if res.get("error"):
                    print(f"{v}: does not draw: {res['error']}")
                    continue
                page.locator("#host").screenshot(path=f"{d}/figs/{v}.png")
            b.close()
    finally:
        srv.shutdown()
    print(f"{len(jobs)} figures drawn into chapters/{slug}/figs/")


def cmd_export(slug):
    import export
    export.main(slug)
    import export_intake
    export_intake.main(slug)


def cmd_load(slug, batch, prefix, commit):
    import load_intake
    load_intake.main(slug, batch, prefix, commit)


if __name__ == "__main__":
    a = sys.argv[1:]
    if not a:
        sys.exit(__doc__)
    opt = lambda k: a[a.index(k) + 1] if k in a else None
    c = a[0]
    if c == "chapters":
        cmd_chapters(a[1:])
    elif c == "start":
        cmd_start(a[1], opt("--owner"))
    elif c == "status":
        cmd_status(a[1])
    elif c == "prompt" and a[1] == "map":
        cmd_prompt_map(a[2])
    elif c == "prompt" and a[1] == "level":
        cmd_prompt_level(a[2], a[3])
    elif c == "check" and a[1] == "map":
        cmd_check_map(a[2])
    elif c == "check" and a[1] == "level":
        cmd_check_level(a[2], a[3] if len(a) > 3 else "all")
    elif c == "tool":
        cmd_tool(a[1])
    elif c == "figures":
        cmd_figures(a[1])
    elif c == "finalize":
        import finalize
        finalize.run(a[1])
    elif c == "blind" and a[1] == "pack":
        cmd_blind_pack(a[2])
    elif c == "blind" and a[1] == "check":
        cmd_blind_check(a[2])
    elif c == "render":
        cmd_render(a[1])
    elif c == "export":
        cmd_export(a[1])
    elif c == "auto":
        import auto
        auto.main(a[1:])
    elif c == "load":
        cmd_load(a[1], opt("--batch") or die("--batch <name>"), opt("--prefix") or die("--prefix ABCD"), "--commit" in a)
    else:
        sys.exit(__doc__)
