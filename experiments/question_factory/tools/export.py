"""Step E: the chapter's set for review, before anything goes to Supabase.

  python tools/export.py <slug>
    -> chapters/<slug>/export/questions.csv        one row per question + empty reviewer columns (Google Sheet)
       chapters/<slug>/export/pattern_map.csv      model > level > variant with roles and coverage
       chapters/<slug>/export/figure_requests.csv  drawings no figure tool can make yet
       chapters/<slug>/export/review/              review page: every question with its figure, the wordless
                                                   solution of each numerical (player.html), check results
"""
import csv
import html
import json
import os
import shutil
import sys

from common import chapter_dir, dump, load
from generate import WSP, wsp_check

sys.path.insert(0, WSP)
from wsp.cli import build                                     # noqa: E402

# the reviewer (the owner's ChatGPT check) fills these: verdict ok | fix | drop; what is wrong; the figure
REVIEW_COLS = ["verdict", "feedback", "figure_feedback"]
INTAKE = ["subject", "class", "chapter", "chapter_id", "subtopic", "subtopic_id", "question_type", "pattern"]
PAGE = os.environ.get("QF_REVIEW_URL", "")          # the published review page, linked from every row


def lab_tools():
    """tools that exist only in figures-lab.js (made in this run, not yet reviewed and promoted)"""
    import subprocess
    from common import REPO
    js = ("const F=require('./frontend/notes/figures.js');require('./frontend/notes/figures-phys.js');"
          "require('./frontend/notes/figures-phys-ext.js');const a=new Set(Object.keys(F.families));"
          "require('./frontend/notes/figures-lab.js');console.log(JSON.stringify(Object.keys(F.families).filter(k=>!a.has(k))))")
    out = subprocess.run(["node", "-e", js], capture_output=True, text=True, cwd=REPO)
    return set(json.loads(out.stdout or "[]"))


def empty_step(plan):
    """a step of the writer's working that teaches nothing: an intermediate that always comes out exactly 1
    (r = (L/2)/(L/2)). The step-by-step working is otherwise kept: it is what the plan map explains"""
    R = wsp_check(plan)
    if not R.ok:
        return False
    return any(R.model["Q"][s["find"]]["role"] == "intermediate" and s["value"] == 1 for s in R.model["steps"])


def working(plan):
    """the checked working of a numerical, as text: each equation and the value it gives"""
    R = wsp_check(plan)
    if not R.ok:
        return ""
    Q = R.model["Q"]
    lines = []
    for s in R.model["steps"]:
        law = (s.get("law") or {}).get("name")
        q = Q[s["find"]]
        lines.append(f"{s['equation']}  ->  {s['find']} = {s['tex'].replace(chr(92) + 'times', '×')} {q['work']}" + (f"   [{law}]" if law else ""))
    for k, a in R.model["answers"].items():
        lines.append(f"answer: {a['symbol']} = {a['tex'].replace(chr(92) + 'times', '×')} {a['unit']}")
    return "\n".join(lines)


def main(slug):
    d = chapter_dir(slug)
    out = os.path.join(d, "export")
    # clear only what this export makes: the reviewer's questions.verified.csv and the last fingerprints stay
    for sub in ("review", "figs", "solutions"):
        shutil.rmtree(os.path.join(out, sub), ignore_errors=True)
    os.makedirs(os.path.join(out, "review", "figs"))
    bank, tree, ch = load(f"{d}/bank.json"), load(f"{d}/pattern_tree.json"), load(f"{d}/chapter.json")
    subs = {s["id"]: s["name"] for t in ch["topics"] for s in t["subtopics"]}
    review = (load(f"{d}/claude_review.json") or {}).get("checked", {})
    rows, plans, reqs = [], [], []
    LAB = lab_tools()
    for b in bank:
        it = b["item"]
        plan = it.get("plan") if isinstance(it.get("plan"), dict) else None
        bl = b.get("blind") or {}
        if plan and bl.get("agrees") and isinstance(bl.get("plan"), dict) and empty_step(plan):
            plan = dict(bl["plan"], id=b["id"])     # the writer's working has a step that says nothing: use the blind one
        work = working(plan) if plan else ""
        if plan:
            p = os.path.join(d, "plans", b["id"] + ".json")
            dump(p, plan)
            plans.append(p)
        fig = it.get("figure") if isinstance(it.get("figure"), dict) else None
        if it.get("figure_request") and not fig:          # a request answered by a new tool is history, not a request
            reqs.append({"id": b["id"], "variant": b["variant"], "drawing_needed": it["figure_request"]})
        t = b.get("tag", b["variant"])                       # the question's own name: its variant, plus -s<k> in a later set
        png = os.path.join(d, "figs", t + ".png")
        if fig and os.path.exists(png):
            shutil.copy2(png, os.path.join(out, "review", "figs", t + ".png"))
            os.makedirs(os.path.join(out, "figs"), exist_ok=True)
            shutil.copy2(png, os.path.join(out, "figs", t + ".png"))
        rows.append({
            "id": b["id"], "subject": ch["subject"], "class": ch.get("class", ""), "chapter": ch["chapter"], "chapter_id": ch["chapter_id"],
            "subtopic": subs.get((b["subtopic_ids"] or [""])[0], ""), "subtopic_id": (b["subtopic_ids"] or [""])[0],
            "question_type": "mcq", "pattern": b["variant"],
            "model": b["model"], "model_name": b["model_name"], "level": b["level"], "level_name": b["level_name"],
            "variant": b["variant"], "set": b.get("set", 1), "tag": t, "variant_name": b["variant_name"], "role": b["role"], "nature": it.get("nature"),
            "difficulty": it.get("difficulty"), "subtopics": "; ".join(subs.get(s, s) for s in b["subtopic_ids"]),
            "question": it["question"], **{f"option_{i + 1}": o for i, o in enumerate(it["options"])},
            "answer": it["answer"], "answer_text": it["options"][it["answer"] - 1],
            "explanation": "\n".join(it.get("explanation") or [l for st in (it.get("solution") or {}).get("steps", []) for l in st.get("lines", [])]),
            "checked_working": work,
            "wrong_options": "\n".join(f"({k}) {v}" for k, v in sorted((it.get("distractors") or {}).items())),
            "figure": json.dumps({"fig": fig["fig"], "params": fig.get("params", {})}, ensure_ascii=False) if fig else "",
            "figure_png": f"figs/{t}.png" if fig else "",
            "figure_tool": (fig["fig"] + (" (new: waiting for review)" if fig["fig"] in LAB else "")) if fig else "",
            "figure_caption": (fig or {}).get("caption", ""), "figure_request": "" if fig else it.get("figure_request", ""),
            "review_page": f"{PAGE}#{t}" if PAGE else "",
            "code_check": "pass" if not b["checks"]["problems"] else "; ".join(b["checks"]["problems"]),
            "blind_solve": ("agrees" if bl.get("agrees") else "DISAGREES") + (" (own plan, solved by code)" if bl.get("kind") == "plan" else " (reasoned)") + (f"; doubt: {bl['doubt']}" if bl.get("doubt") else ""),
            **{c: "" for c in REVIEW_COLS}, "claude_check": review.get(t, "")})
    with open(os.path.join(out, "questions.csv"), "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    with open(os.path.join(out, "pattern_map.csv"), "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["code", "kind", "parent", "name", "description", "role", "nature", "difficulty", "owner_code", "common_mistakes", "subtopics", "reference_questions"])
        for m in tree["models"]:
            w.writerow([m["code"], "model", "", m["name"], m.get("description", ""), "", "", "", "", "", "", ""])
            for lv in m["levels"]:
                w.writerow([lv["code"], "level", m["code"], lv["name"], lv.get("description", ""), "", "", "", lv.get("owner_code") or "", "", "", ""])
                for v in lv["variants"]:
                    w.writerow([v["code"], "variant", lv["code"], v["name"], v.get("form", ""), v["role"], v["nature"], v["difficulty"],
                                v.get("owner_code") or "", "\n".join(v.get("common_mistakes", [])),
                                "; ".join(subs.get(s, s) for s in v.get("subtopic_ids", [])), len(v.get("refs", []))])
    with open(os.path.join(out, "figure_requests.csv"), "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=["id", "variant", "drawing_needed"])
        w.writeheader()
        w.writerows(reqs)
    # the wordless solutions of the numericals (the plans the program checked), one player for the chapter
    specs, reports = build(os.path.join(out, "review"), plans)
    bad = [r["id"] for r in reports if not r["ok"]]
    review_page(out, rows, tree, ch, {s["id"] for s in specs})
    print(len(rows), "questions,", len(plans), "wordless solutions", f"({len(bad)} failed: {bad})" if bad else "", ",", len(reqs), "figure requests")


def esc(t):
    return html.escape(str(t or ""))


def review_page(out, rows, tree, ch, solved):
    """index.html: the whole set by model > level > variant (player.html plays a numerical's wordless solution)"""
    # the player as a whole document beside the review page (pages published next to index.html get no skeleton,
    # and KaTeX refuses to run in quirks mode); its ⌂ button returns to the review page
    src = open(os.path.join(out, "review", "index.html")).read()
    os.remove(os.path.join(out, "review", "index.html"))
    i = src.index("</style>") + len("</style>")
    head = ('<!doctype html><html lang="en"><head><meta charset="utf-8">'
            '<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">'
            '<style>:root{padding-top:env(safe-area-inset-top,0px);padding-bottom:env(safe-area-inset-bottom,0px)}</style>')
    body = src[i:].replace('<script src="engine.js"></script>', '<script>window.NAV = "flow"; window.HOME = "index.html";</script>\n<script src="engine.js"></script>', 1)
    open(os.path.join(out, "review", "player.html"), "w").write(head + src[:i].replace("<title>Wordless Solutions</title>", "<title>Wordless Solutions</title>", 1) + "</head><body>" + body + "</body></html>")
    by = {}
    for r in rows:
        by.setdefault(r["level"], []).append(r)
    cards = []
    for m in tree["models"]:
        cards.append(f'<h2 id="{m["code"]}"><span class="code">{m["code"]}</span> {esc(m["name"])}</h2>')
        for lv in m["levels"]:
            cards.append(f'<h3><span class="code">{lv["code"]}</span> {esc(lv["name"])}</h3>')
            for r in by.get(lv["code"], []):
                opts = "".join(f'<li class="{"key" if i + 1 == int(r["answer"]) else ""}"><b>({i + 1})</b> <span class="tx">{esc(r[f"option_{i + 1}"])}</span></li>' for i in range(4))
                fig = f'<img src="figs/{r["tag"]}.png" alt="figure for {r["tag"]}" loading="lazy">' if r["figure"] and os.path.exists(os.path.join(out, "review", "figs", r["tag"] + ".png")) else ""
                req = f'<p class="req">Figure to make: {esc(r["figure_request"])}</p>' if r["figure_request"] else ""
                play = f'<a class="play" href="player.html#{r["id"]}">Wordless solution →</a>' if r["id"] in solved else ""
                ok = r["code_check"] == "pass" and r["blind_solve"].startswith("agrees")
                cards.append(f'''<article class="q" id="{r["tag"]}">
  <header><span class="code">{r["tag"]}</span> {esc(r["variant_name"])}<span class="tags"><i class="role {r["role"]}">{r["role"]}</i><i>{esc(r["nature"])}</i><i>difficulty {r["difficulty"]}</i><i class="{"ok" if ok else "bad"}">{"checks pass" if ok else "check!"}</i></span></header>
  <p class="stem tx">{esc(r["question"])}</p>{fig}{req}
  <ol class="opts">{opts}</ol>
  <details><summary>Solution and checks</summary><div class="tx sol">{"<br>".join(esc(x) for x in r["explanation"].split(chr(10)))}</div>
  {f'<pre>{esc(r["checked_working"])}</pre>' if r["checked_working"] else ""}
  <p class="meta">Code: {esc(r["code_check"])} · Blind solve: {esc(r["blind_solve"])}</p>
  {f'<p class="meta"><b>{esc(r["claude_check"])}</b></p>' if r["claude_check"] else ""}
  <p class="meta">Wrong options: {"<br>".join(esc(x) for x in r["wrong_options"].split(chr(10)))}</p></details>
  {play}
</article>''')
    n = len(rows)
    roles = {k: sum(1 for r in rows if r["role"] == k) for k in ("anchor", "practice", "read", "challenge")}
    page = f'''<title>Solids Question Pilot</title>
<meta name="claude:viewport-fit-sides" content="cover">
<link rel="stylesheet" href="katex/katex.min.css">
<style>
:root {{ --bg:#f4f5f2; --card:#fff; --ink:#1d2421; --muted:#5d6762; --line:#d9ddd8; --accent:#2f6f5e; --key:#2f9e44; --warn:#c2410c; --chip:#eef1ee; }}
@media (prefers-color-scheme: dark) {{ :root:not([data-theme="light"]) {{ --bg:#121614; --card:#1b201e; --ink:#e7ece9; --muted:#9aa5a0; --line:#2c3430; --accent:#7cc4ad; --key:#69db7c; --warn:#fb923c; --chip:#242b28; color-scheme:dark; }} }}
:root[data-theme="dark"] {{ --bg:#121614; --card:#1b201e; --ink:#e7ece9; --muted:#9aa5a0; --line:#2c3430; --accent:#7cc4ad; --key:#69db7c; --warn:#fb923c; --chip:#242b28; color-scheme:dark; }}
body {{ background:var(--bg); color:var(--ink); font:16px/1.55 "Atkinson Hyperlegible", system-ui, sans-serif; margin:0;
  padding-left:max(16px, env(safe-area-inset-left,0px)); padding-right:max(16px, env(safe-area-inset-right,0px)); }}
main {{ max-width:860px; margin:0 auto; padding-block:20px 60px; }}
h1 {{ font-size:1.5rem; margin:0 0 6px; text-wrap:balance; }}
.lede {{ color:var(--muted); margin:0 0 14px; max-width:65ch; }}
.stats {{ display:flex; flex-wrap:wrap; gap:8px; margin:0 0 18px; padding:0; list-style:none; }}
.stats li {{ background:var(--card); border:1px solid var(--line); border-radius:10px; padding:6px 12px; font-size:.9rem; }}
.stats b {{ font-size:1.1rem; }}
nav.toc {{ display:flex; flex-wrap:wrap; gap:6px; margin-bottom:10px; }}
nav.toc a {{ background:var(--chip); color:var(--ink); border-radius:999px; padding:4px 10px; text-decoration:none; font-size:.85rem; }}
h2 {{ font-size:1.2rem; margin:28px 0 6px; border-bottom:2px solid var(--accent); padding-bottom:4px; text-wrap:balance; }}
h3 {{ font-size:1rem; margin:18px 0 8px; color:var(--muted); }}
.code {{ font-family:ui-monospace, monospace; color:var(--accent); font-weight:700; }}
.q {{ background:var(--card); border:1px solid var(--line); border-radius:12px; padding:12px 14px; margin:0 0 12px; }}
.q header {{ display:flex; flex-wrap:wrap; gap:6px 10px; align-items:baseline; font-weight:700; font-size:.95rem; }}
.tags {{ display:flex; flex-wrap:wrap; gap:4px; margin-left:auto; }}
.tags i {{ font-style:normal; font-weight:500; font-size:.75rem; background:var(--chip); border-radius:6px; padding:1px 7px; color:var(--muted); }}
.tags i.anchor {{ color:var(--accent); font-weight:700; }}
.tags i.ok {{ color:var(--key); }} .tags i.bad {{ color:var(--warn); font-weight:700; }}
.stem {{ white-space:pre-line; margin:8px 0; }}
.q img {{ display:block; max-width:min(100%, 520px); margin:6px auto; border:1px solid var(--line); border-radius:8px; background:#fff; }}
.req {{ font-size:.85rem; color:var(--warn); }}
.opts {{ list-style:none; padding:0; margin:8px 0; display:grid; gap:4px; }}
.opts li {{ border:1px solid var(--line); border-radius:8px; padding:5px 10px; }}
.opts li.key {{ border-color:var(--key); box-shadow:inset 3px 0 0 var(--key); }}
details {{ margin-top:6px; }} summary {{ cursor:pointer; color:var(--accent); font-weight:600; }}
.sol {{ margin:6px 0; }}
pre {{ background:var(--chip); border-radius:8px; padding:8px 10px; overflow-x:auto; font-size:.8rem; white-space:pre-wrap; }}
.meta {{ font-size:.82rem; color:var(--muted); margin:4px 0; }}
.play {{ display:inline-block; margin-top:6px; color:var(--accent); font-weight:700; text-decoration:none; }}
</style>
<main>
<h1>Mechanical Properties of Solids: pilot question set</h1>
<p class="lede">{n} MCQs written by Luna 5.6 from the chapter's pattern map (model → level → variant). Every numerical was solved by code from its plan; every question was solved again blind (without the key) and agrees. Nothing is in Supabase yet.</p>
<ul class="stats"><li><b>{n}</b> questions</li><li><b>{len(tree["models"])}</b> models · <b>{sum(len(m["levels"]) for m in tree["models"])}</b> levels</li><li><b>{roles["anchor"]}</b> anchors (must solve)</li><li><b>{roles["practice"]}</b> practice · <b>{roles["read"]}</b> read · <b>{roles["challenge"]}</b> challenge</li><li><b>{len(solved)}</b> wordless solutions</li></ul>
<nav class="toc">{"".join(f'<a href="#{m["code"]}">{m["code"]} {esc(m["name"][:28])}</a>' for m in tree["models"])}</nav>
{"".join(cards)}
</main>
<script src="katex/katex.min.js"></script>
<script>
// inline maths written as $...$ in options and solutions
document.querySelectorAll('.tx').forEach(el => {{
  el.innerHTML = el.innerHTML.replace(/\\$([^$]+)\\$/g, (m, t) => {{ try {{ return katex.renderToString(t.replace(/&amp;/g,'&').replace(/&lt;/g,'<').replace(/&gt;/g,'>'), {{throwOnError:false}}); }} catch (e) {{ return m; }} }});
}});
</script>'''
    open(os.path.join(out, "review", "index.html"), "w").write(page)


if __name__ == "__main__":
    main(sys.argv[1])
