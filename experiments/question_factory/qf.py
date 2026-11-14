"""qf: the question factory with no API. The agent running it (Codex, or any assistant that can run commands)
is the writer and the solver; these commands give it its instructions and check everything it writes.
Read CODEX_FACTORY.md first. Run through ./qf.sh (it sets up the Python environment).

  ./qf.sh chapters [words]               the chapters that can be made (db/chapters.csv), and how far each is
  ./qf.sh start <slug>                   set up chapters/<slug>/ from db/chapters/<slug>.json
  ./qf.sh status <slug>                  what is done, and the next command
  ./qf.sh prompt map <slug>              -> prompts/map.md        you write chapters/<slug>/pattern_tree.json
  ./qf.sh check map <slug>               coverage and consistency of the pattern map
  ./qf.sh prompt level <slug> <level> [--set k]   -> prompts/level_<L>.md  you write chapters/<slug>/drafts/<L>.json
                                         (set k > 1: one more question per variant in drafts/<L>-s<k>.json, unlike earlier sets)
  ./qf.sh check level <slug> <L|all> [--set k]    every question checked (numericals solved by code, figures, solutions)
  ./qf.sh tool <name>                    one figure tool's documentation (params, parts, example)
  ./qf.sh figures <slug>                 questions waiting for a drawing no tool makes yet
  ./qf.sh finalize <slug>                options shuffled, bank.json
  ./qf.sh blind pack <slug>              -> blind/BLIND.md: a NEW session solves it without the keys
  ./qf.sh blind check <slug>             the blind answers against the keys
  ./qf.sh render <slug>                  every figure as a PNG (figs/)
  ./qf.sh export <slug>                  export/: the CSVs, solutions, figures and REVIEW_PACK.md (committed)
  ./qf.sh load <slug> --batch <b> --prefix ABCD [--accept <sheet.csv>] [--commit]
                                         after the owner's review: into Supabase through intake.py (dry run unless --commit)
  ./qf.sh queue <slug> [<slug> ...] [--sets N]   several chapters overnight (waits when an allowance is used up)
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


# ---------------------------------------------------------------- sets: more questions for the same pattern map
# Set 1 is a chapter's first question per variant (files <L>.json, ids <slug>-<variant>). Each later set k adds one
# more question per variant (files <L>-s<k>.json, tag and id <variant>-s<k>), checked, solved and reviewed the same way.
def setname(L, k):
    return L if k == 1 else f"{L}-s{k}"


def tag(variant, k):
    return variant if k == 1 else f"{variant}-s{k}"


def sets_of(d):
    ks = {1}
    for f in glob.glob(f"{d}/items/*-s*.json") + glob.glob(f"{d}/drafts/*-s*.json"):
        m = re.search(r"-s(\d+)\.json$", f)
        if m:
            ks.add(int(m.group(1)))
    return sorted(ks)


def earlier(d, L, k):
    """{variant: [questions of sets before k]}: what a new set must not repeat"""
    out = {}
    for j in range(1, k):
        for r in (load(f"{d}/items/{setname(L, j)}.json") or {}).get("items", []):
            if r.get("item"):
                out.setdefault(r["variant"], []).append(r["item"])
    return out


def repeats(it, before):
    """problems when a new set's question is too close to an earlier one of its variant"""
    import difflib
    P = []
    q = re.sub(r"\s+", " ", (it.get("question") or "").lower())
    nums = sorted(re.findall(r"\d+(?:\.\d+)?", q))
    for old in before:
        o = re.sub(r"\s+", " ", (old.get("question") or "").lower())
        if difflib.SequenceMatcher(None, q, o).ratio() > 0.75:
            P.append("too close to an earlier set's question of this variant: write a different situation, not a reworded copy")
            break
        if len(nums) >= 2 and nums == sorted(re.findall(r"\d+(?:\.\d+)?", o)):
            P.append("uses the same numbers as an earlier set's question of this variant: choose a different situation and numbers")
            break
    return P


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
        for k in sets_of(d)[1:]:
            n = p = fw = 0
            for L in levels:
                it = load(f"{d}/items/{setname(L, k)}.json")
                if it:
                    n += 1
                    p += all(r.get("item") and not r["problems"] for r in it["items"])
                    fw += sum(1 for r in it["items"] if (r.get("item") or {}).get("figure_request") and not (r.get("item") or {}).get("figure"))
            s["figs_waiting"] += fw
            s.setdefault("sets", {})[k] = {"levels": n, "levels_pass": p, "figs_waiting": fw}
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
        if not r["ready"].startswith("yes"):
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
    ch = load(src)
    from common import canonical_subject, refs_library
    ch["unit"], ch["subject"] = ch.get("subject", ""), canonical_subject(ch.get("subject", ""))
    dump(f"{d}/chapter.json", ch)
    lib = refs_library(slug)
    if lib:
        take_refs(d, lib)
    import digest
    digest.make(slug, owner)
    os.makedirs(f"{d}/refs", exist_ok=True)
    if not os.path.exists(f"{d}/refs/sources.json"):
        dump(f"{d}/refs/sources.json", [])
    if lib:
        print(f"references taken in from {lib}: refs/PROFILE.md says what this chapter's real questions look like")
    print(f"{slug}: started. Next: {next_step(slug, stage(slug))}")


def take_refs(d, lib):
    """the owner's reference questions (PYQ sheet tabs, Aakash) as compact texts in refs/, with the chapter's exam
    profile: what real questions look like. refs/ is git-ignored (the texts are copyrighted)"""
    os.makedirs(f"{d}/refs", exist_ok=True)
    srcs = []
    for f in sorted(os.listdir(lib)):
        if f in ("PROFILE.md", "profile.json"):
            shutil.copy2(os.path.join(lib, f), f"{d}/refs/{f}")
        elif f.endswith(".csv"):
            rows = list(csv.DictReader(open(os.path.join(lib, f), newline="", encoding="utf-8")))
            name = f[:-4]
            lines = []
            for i, r in enumerate(rows):
                if "guide" in name:                      # the owner's model guide: kept whole
                    lines.append(" | ".join(v for v in r.values() if v))
                    continue
                t = r.get("question_text") or r.get("Question Text") or r.get("Benchmark Question Text") or ""
                if not t.strip():
                    continue
                opts = [r.get(k, "") for k in ("option_1", "option_2", "option_3", "option_4", "Option A", "Option B", "Option C", "Option D") if r.get(k)]
                ex = r.get("Exam Details") or r.get("Provenance / Exam Year") or r.get("section") or ""
                lines.append(f"[{name}:{i + 1}] ({ex}) {t.strip()}" + (" || " + " | ".join(o for o in opts if o and o != "N/A") if opts else ""))
            open(f"{d}/refs/{name}.txt", "w").write("\n".join(lines) + "\n")
            what = ("the owner's model guide (models, principles, formulae, exam weightage)" if "guide" in name else
                    "Aakash study-package questions" if name == "aakash" else f"the owner's collected questions: {name[4:].replace('_', ' ')}")
            srcs.append({"file": f"{name}.txt", "label": name, "what": what, "url": "owner's Google Drive / Aakash extraction"})
    dump(f"{d}/refs/sources.json", srcs)
    print(f"refs: {len(srcs)} sources from {lib}")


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


def cmd_prompt_level(slug, L, k=1):
    import generate
    d = chapter_dir(slug)
    tree, ch = load(f"{d}/pattern_tree.json"), load(f"{d}/chapter.json")
    hit = [(m, lv) for m, lv in tree_levels(tree) if lv["code"] == L] or die(f"no level {L} in the pattern map")
    m, lv = hit[0]
    tools = subject_tools(ch["subject"])
    compact = [{"tool": t["tool"], "title": t["title"]} for t in tools]
    user = generate.level_input(lv, m, ch, compact)
    name, opt = setname(L, k), ("" if k == 1 else f" --set {k}")
    text = ["# Write the questions of one level" + ("" if k == 1 else f" (set {k})"), "",
            f"You are the writer described below. WRITE `experiments/question_factory/chapters/{slug}/drafts/{name}.json` as "
            "{\"items\": [...]} (one item per variant), then run `./qf.sh check level " + slug + " " + L + opt + "` and fix every problem "
            "it lists, until the level passes. Figure tools: the list below gives names and titles only; read a tool's "
            "params with `./qf.sh tool <name>` before you use it. Write numbers in Unicode, never compute an answer in your head: "
            "a numerical's plan is solved by the program.", "", "## Instructions", "", generate.SYSTEM, "",
            "# The plan format (numerical questions)", "", generate.PLAN_FORMAT, "", "## This level", "", user]
    if os.path.exists(f"{d}/refs/PROFILE.md"):
        text += ["", "## What this chapter's real exam questions look like", "", open(f"{d}/refs/PROFILE.md").read(),
                 "The real questions themselves are in `refs/` (the owner's PYQs and Aakash): read the ones of this level's "
                 "skills and write yours at their standard. Never copy their wording, situations or numbers."]
    if k > 1:
        before = earlier(d, L, k)
        text += ["", f"## Set {k}: questions already written for these variants", "",
                 "Each variant below already has the questions listed. Write ONE NEW question per variant, of the same form, "
                 "difficulty and role, that a student who solved the earlier ones still learns from: a different situation "
                 "(objects, context, what is given and what is asked within the variant's form), different numbers, and "
                 "wrong options built from different mistakes where the variant allows. Never reword an earlier question.", "",
                 json.dumps({v: [{"question": it["question"], "options": it["options"]} for it in its] for v, its in before.items()},
                            ensure_ascii=False, indent=1)]
    os.makedirs(f"{d}/prompts", exist_ok=True)
    open(f"{d}/prompts/level_{name}.md", "w").write("\n".join(text))
    print(f"wrote chapters/{slug}/prompts/level_{name}.md ({len(''.join(text)) // 1000} k characters)")


def chapter_context(slug):
    """the checks' chapter settings: the solver's subject, and the stem limit from the exam profile (when the chapter has one)"""
    import generate
    d = chapter_dir(slug)
    generate.SUBJECT = ((load(f"{d}/chapter.json") or {}).get("subject") or "physics").lower()
    prof = load(f"{d}/refs/profile.json")
    if prof and prof.get("stem_words"):
        sw = prof["stem_words"]
        generate.STEM_MAX = max(28, round(1.4 * sw["q3"]))
        generate.STEM_MEDIAN = sw["median"]


def cmd_check_level(slug, which, k=None):
    """k None: set 1 for one level; every set present for "all". New sets are also checked against earlier ones."""
    import generate
    chapter_context(slug)
    d = chapter_dir(slug)
    tree = load(f"{d}/pattern_tree.json")
    levels = [lv for _, lv in tree_levels(tree)] if which == "all" else [lv for _, lv in tree_levels(tree) if lv["code"] == which]
    ks = [k] if k else (sets_of(d) if which == "all" else [1])
    bad = 0
    for kk in ks:
        for lv in levels:
            name = setname(lv["code"], kk)
            dr = load(f"{d}/drafts/{name}.json")
            if not dr:
                if which != "all":
                    die(f"no drafts/{name}.json")
                continue
            want = [v["code"] for v in lv["variants"]]
            items = {it.get("variant"): it for it in dr.get("items", []) if isinstance(it, dict)}
            verdict = generate.figures({x: items[x] for x in want if x in items})
            before = earlier(d, lv["code"], kk) if kk > 1 else {}
            rows = []
            for v in want:
                it = items.get(v)
                if not it:
                    rows.append({"variant": v, "set": kk, "tag": tag(v, kk), "item": None, "problems": ["no item for this variant"],
                                 "solved": None, "round": None})
                    continue
                P, solved = generate.check_item(it, v, verdict)
                P += repeats(it, before.get(v, []))
                rows.append({"variant": v, "set": kk, "tag": tag(v, kk), "item": it, "problems": P, "solved": solved, "round": "codex"})
            model = next(m["code"] for m, l in tree_levels(tree) if l["code"] == lv["code"])
            dump(f"{d}/items/{name}.json", {"level": lv["code"], "set": kk, "model": model, "items": rows, "usage": []})
            for r in rows:
                if r["problems"]:
                    bad += 1
                    print(f"{r['tag']}: " + "; ".join(r["problems"]))
            print(f"{name}: {sum(1 for r in rows if not r['problems'])} of {len(rows)} pass")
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
                print(f"{r.get('tag', r['variant'])}: {it['figure_request']}")
    print(f"{n} questions wait for a drawing." + ("" if not n else """
For each: if a tool (./qf.sh tool list) can draw it faithfully, put {"fig", "params"} in the item's "figure" in its
drafts file (and drop "needs_tool"), then ./qf.sh check level. If none can, make the tool with figkit
(experiments/figkit/FIGKIT.md): write a brief in experiments/figkit/briefs/ with this question in its "situations"
("<Chapter> <variant>"), make and check the tool in figures-lab.js, then attach it the same way. Group requests that
one general tool can serve."""))


# ---------------------------------------------------------------- blind solving (a second, separate session)
def numeric(opts):
    import generate
    return generate.numeric_options(opts)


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
            plan.setdefault("subject", ((load(f"{d}/chapter.json") or {}).get("subject") or "physics").lower())
            plan["figure"] = None
            R = generate.wsp_check(plan)
            rep = R.report()
            if not rep["ok"]:
                b["blind"] = {"kind": "plan", "ok": False, "why": "; ".join(e["code"] + ": " + e["message"] for e in rep["errors"])[:600], "plan": plan}
                print(f"{b.get('tag', b['variant'])}: blind plan does not solve: {b['blind']['why'][:200]}")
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
            print(f"{b.get('tag', b['variant'])}: DISAGREES" + (f" (doubt: {a.get('doubt')})" if a.get("doubt") else ""))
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
                jobs.append((r.get("tag", r["variant"]), {"fig": it["figure"]["fig"], "params": it["figure"].get("params", {})}))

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
        cmd_prompt_level(a[2], a[3], int(opt("--set") or 1))
    elif c == "check" and a[1] == "map":
        cmd_check_map(a[2])
    elif c == "check" and a[1] == "level":
        cmd_check_level(a[2], a[3] if len(a) > 3 and not a[3].startswith("--") else "all", int(opt("--set")) if opt("--set") else None)
    elif c == "tool":
        cmd_tool(a[1])
    elif c == "figures":
        cmd_figures(a[1])
    elif c == "finalize":
        chapter_context(a[1])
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
    elif c == "queue":
        import qf_queue as _q
        _q.main(a[1:])
    elif c == "auto":
        import auto
        auto.main(a[1:])
    elif c == "load":
        import load_intake
        load_intake.main(a[1], opt("--batch") or die("--batch <name>"), opt("--prefix") or die("--prefix ABCD"), "--commit" in a,
                         load_intake.accepted(opt("--accept")) if opt("--accept") else None)
    else:
        sys.exit(__doc__)
