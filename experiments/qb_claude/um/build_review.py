"""python build_review.py -> review.html: one card per item (figure, options, key, solution, blind solve), with
keep / fix / reject and a note per item. Choices stay in the browser (localStorage); "Copy decisions" puts them on the
clipboard as JSON to paste back into the session."""
import base64
import html
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
import glob

plan = json.load(open(os.path.join(HERE, "plan.json")))
first = json.load(open(os.path.join(HERE, "questions.json")))["items"]
items = first + [q for f in sorted(glob.glob(os.path.join(HERE, "items", "*.json"))) for q in json.load(open(f))]
blind = {}
for name in ("blind_solve.json", "blind_a.json", "blind_b.json"):
    path = os.path.join(HERE, name)
    if os.path.exists(path):
        blind.update({b["id"]: b for b in json.load(open(path))})
sim = {}
for name in ("similarity_report.json", "similarity_report_items.json"):
    sim.update(json.load(open(os.path.join(HERE, name)))["items"])
NUMERIC = ("integer", "numerical")
pyq_path = os.path.join(HERE, "pyq", "pyq.json")
pyqs = json.load(open(pyq_path)) if os.path.exists(pyq_path) else []


def esc(s):
    return html.escape(s).replace("\\n", "<br>")


def key_text(q):
    if q["type"] in NUMERIC:
        return str(q["answer"])
    return ", ".join("ABCDE"[i] for i in q["answer"])


def blind_text(q):
    b = blind.get(q["id"])
    if not b:
        return "<i>not run</i>"
    a = b["answer"]
    shown = str(a) if q["type"] in NUMERIC else ", ".join("ABCDE"[i] for i in (a if isinstance(a, list) else [a]))
    agree = (sorted(a) == sorted(q["answer"])) if isinstance(a, list) else abs(float(a) - float(q["answer"])) <= q.get("tolerance", 0) + 1e-9
    tag = '<b class="ok">agrees</b>' if agree else '<b class="bad">DISAGREES</b>'
    issues = b.get("issues", "none")
    return f"{shown} ({b.get('confidence', '?')}) {tag}" + ("" if issues.strip().lower() in ("none", "") else f'<div class="issue">Solver: {esc(issues)}</div>')


def card(n, q):
    fig = ""
    if q.get("figure"):
        png = base64.b64encode(open(os.path.join(HERE, "out", q["figure"] + ".png"), "rb").read()).decode()
        fig = f'<img alt="figure for {q["id"]}" src="data:image/png;base64,{png}">'
    opts = "".join(f'<li class="{"key" if q["type"] not in NUMERIC and i in q["answer"] else ""}">{esc(o)}</li>'
                   for i, o in enumerate(q["options"]))
    s = sim[q["id"]]
    simtxt = f'4-gram {s.get("gram4", {}).get("value", 0)}, chars {s.get("chars", {}).get("value", 0)} (closest Exemplar Q {s.get("chars", {}).get("closest", "-")})'
    rev = f'<div class="rev">{esc(q["revision"])}</div>' if q.get("revision") else ""
    oos = f'<p class="bad"><b>Marked out of syllabus:</b> {esc(q["status"].split(": ", 1)[-1])}</p>' if q.get("status", "").startswith("out_of") else ""
    return (f"""
<section class="card" data-id="{q['id']}">
 <header><span class="num">{n}</span> <b>{q['id']}</b> · {esc(q['skill'])} · {q['type']} · {q['level']}</header>
 {oos}<p class="stem">{esc(q['stem'])}</p>{fig}
 <ol type="A">{opts}</ol>
 <details><summary>Key, solution and checks</summary>
  <p><b>Key:</b> {key_text(q)}</p><p>{esc(q['solution'])}</p>
  <p class="meta"><b>Blind solve:</b> {blind_text(q)}<br><b>Similarity:</b> {simtxt}</p>{rev}
 </details>
 <div class="verdict">
  <label><input type="radio" name="v-{q['id']}" value="keep"> keep</label>
  <label><input type="radio" name="v-{q['id']}" value="fix"> fix</label>
  <label><input type="radio" name="v-{q['id']}" value="reject"> reject</label>
  <textarea placeholder="what is wrong / what to change" name="n-{q['id']}"></textarea>
 </div>
</section>""")


cards, n = [], 0
for t in plan["topics"] + [{"key": None, "db_topics": ["Out of syllabus"], "scope": ""}]:
    group = [q for q in items if q.get("topic") == t["key"]]
    if not group:
        continue
    cards.append(f'<h2 id="{t["key"] or "oos"}">{esc(" / ".join(t["db_topics"]))} <span class="count">{len(group)}</span></h2>')
    for q in group:
        n += 1
        cards.append(card(n, q))


def pyq_card(n, q):
    so = q["source"]
    if so["exam"] == "JEE Main":
        src = f"JEE Main {so['year']} ({so['date']}, shift {so['shift']}) Q.{so['question_number']}"
    elif so["exam"].startswith("NEET"):
        src = f"NEET (UG) {so['year']}, booklet {so['booklet_code']}, Q.{so['question_number']}"
    else:
        src = f"{so['exam']} {so['year']} Paper {so['paper']} Q.{so['question_number']}"
    fig = ""
    if q.get("figure"):
        png = base64.b64encode(open(os.path.join(HERE, "pyq", q["figure"]["file"]), "rb").read()).decode()
        fig = f'<img alt="figure for {src}" src="data:image/png;base64,{png}">'
    a = q["answer"]
    tag = {"official": '<b class="ok">official key</b>',
           "provisional": '<b class="bad">provisional key only</b>'}.get(a["status"], '<b class="bad">independently derived (needs expert review)</b>')
    flags = "".join(f'<div class="issue">Flag: {esc(f)}</div>' for f in q["review"]["flags"])
    conv = f'<div class="issue">Method note: {esc(a["convention_note"])}</div>' if a.get("convention_note") else ""
    opts = "".join(f"<li>{esc(o)}</li>" for o in q["options"])
    return f"""
<section class="card" data-id="{q['id']}">
 <header><span class="num">{n}</span> <b>{esc(src)}</b> · {esc(q['subtopic']['name'])} · {esc(q['qtype'])}</header>
 <p class="stem">{esc(q['stem'])}</p>{fig}
 <ol type="A">{opts}</ol>
 <details><summary>Answer, flags and source</summary>
  <p><b>Answer:</b> {esc(str(a['value']))} · {tag}</p>{flags}{conv}
  <p class="meta"><b>Source:</b> <a href="{so['paper_url']}">{'paper (third-party archive)' if 'third-party' in so['obtained_from'] else 'official paper'}</a> · review: {q['review']['status']} · publish: no</p>
 </details>
 <div class="verdict">
  <label><input type="radio" name="v-{q['id']}" value="keep"> show</label>
  <label><input type="radio" name="v-{q['id']}" value="fix"> fix</label>
  <label><input type="radio" name="v-{q['id']}" value="reject"> don't show</label>
  <textarea placeholder="what is wrong / what to change" name="n-{q['id']}"></textarea>
 </div>
</section>"""


if pyqs:
    cards.append('<h2 id="pyq">Past exam questions (JEE and NEET) <span class="count">%d</span></h2>' % len(pyqs))
    cards.append('<p class="lede">Transcribed from the official papers. Answers marked "official key" come from the examining body. Independently derived answers were solved twice, but that is a screen, not validation: each needs an expert check. Nothing here is published. Mark whether each one should be shown in the app.</p>')
    for t in plan["topics"]:
        group = [q for q in pyqs if q["topic"]["key"] == t["key"]]
        if group:
            cards.append(f'<h2>{esc(" / ".join(t["db_topics"]))}: past questions <span class="count">{len(group)}</span></h2>')
            for q in group:
                n += 1
                cards.append(pyq_card(n, q))
TOTAL = n

page = f"""<title>Units &amp; Measurement Review</title>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=IBM+Plex+Sans:wght@400;600&family=IBM+Plex+Mono:wght@400&family=Literata:opsz,wght@7..72,500&display=swap">
<script>window.MathJax={{tex:{{inlineMath:[['$','$']]}}}};</script>
<script defer src="https://cdn.jsdelivr.net/npm/mathjax@3.2.2/es5/tex-chtml.js"></script>
<style>
/* Layout: one reading column of question cards, like a printed worksheet; a sticky tally bar on top. */
:root{{--bg:#eef1f4;--card:#ffffff;--ink:#1b2430;--muted:#566173;--line:#d3d9e1;--accent:#2b59c3;--ok:#1e7b4e;--bad:#b3261e;--key:#e3efe8;
 --display:"Literata",Georgia,serif;--body:"IBM Plex Sans",system-ui,sans-serif;--mono:"IBM Plex Mono",ui-monospace,monospace}}
@media (prefers-color-scheme:dark){{:root:not([data-theme="light"]){{--bg:#14181e;--card:#1d232c;--ink:#e4e8ee;--muted:#9aa5b5;--line:#323b48;--accent:#7fa2f0;--ok:#5cc28f;--bad:#ff8a80;--key:#1c3a2a;color-scheme:dark}}}}
:root[data-theme="dark"]{{--bg:#14181e;--card:#1d232c;--ink:#e4e8ee;--muted:#9aa5b5;--line:#323b48;--accent:#7fa2f0;--ok:#5cc28f;--bad:#ff8a80;--key:#1c3a2a;color-scheme:dark}}
body{{background:var(--bg);color:var(--ink);font:16px/1.55 var(--body);padding:0 16px 32px}}
main{{max-width:46rem;margin:auto}} h1{{font:500 1.6rem/1.25 var(--display);text-wrap:balance;margin:24px 0 8px}} .lede{{color:var(--muted)}}
.card{{background:var(--card);border:1px solid var(--line);border-radius:8px;padding:16px;margin:16px 0}}
h2{{font:500 1.2rem/1.3 var(--display);margin:32px 0 0;text-wrap:balance}} .count{{font:.8rem var(--mono);color:var(--muted)}}
header{{color:var(--muted);font:.8rem/1.4 var(--mono)}} .num{{font-weight:600;color:var(--accent);margin-right:4px}}
.stem{{margin:10px 0}} img{{max-width:100%;background:#fff;border-radius:6px;margin:8px 0}}
ol{{padding-left:1.6em}} li{{padding:2px 6px}} li.key{{background:var(--key);border-radius:4px}}
details{{margin:8px 0}} summary{{cursor:pointer;color:var(--accent)}}
.meta{{font-size:.9rem}} .ok{{color:var(--ok)}} .bad{{color:var(--bad)}} .issue,.rev{{font-size:.88rem;color:var(--muted);margin-top:4px}}
.verdict{{display:flex;flex-wrap:wrap;gap:12px;align-items:center;border-top:1px solid var(--line);padding-top:10px}}
textarea{{flex:1 1 100%;min-height:2.4em;background:var(--bg);color:var(--ink);border:1px solid var(--line);border-radius:6px;padding:6px;font:inherit}}
.bar{{position:sticky;top:env(safe-area-inset-top,0px);background:var(--bg);padding-block:8px;display:flex;flex-wrap:wrap;gap:12px;align-items:center;z-index:1;border-bottom:1px solid var(--line);font-variant-numeric:tabular-nums}}
#out{{flex:1 1 100%;font:.8rem var(--mono)}}
button{{padding:6px 12px;border-radius:6px;border:1px solid var(--accent);background:var(--card);color:var(--accent);cursor:pointer;font:inherit}}
:focus-visible{{outline:2px solid var(--accent);outline-offset:2px}}
</style><main>
<h1>Units and Measurement: {TOTAL - len(pyqs)} original questions and {len(pyqs)} past exam questions</h1>
<p class="lede">Written by Claude, with each key recomputed by code (check.py), checked against NCERT Exemplar Ch. 2 for similarity, and solved blind by a separate agent. Try each question first, then open "Key, solution and checks". Mark each one keep, fix or reject, then press Copy decisions and paste the result into the session.</p>
<div class="bar"><span id="count">0/{TOTAL} marked</span><button id="copy">Copy decisions</button><textarea id="out" hidden readonly></textarea></div>
{''.join(cards)}
</main><script>
const K='um-review-v1';let st={{}};try{{st=JSON.parse(localStorage.getItem(K)||'{{}}')}}catch(e){{}}
const save=()=>{{try{{localStorage.setItem(K,JSON.stringify(st))}}catch(e){{}};document.getElementById('count').textContent=Object.values(st).filter(x=>x.v).length+'/{TOTAL} marked'}};
document.querySelectorAll('.card').forEach(c=>{{const id=c.dataset.id;st[id]=st[id]||{{}};
 c.querySelectorAll('input[type=radio]').forEach(r=>{{if(st[id].v===r.value)r.checked=true;r.onchange=()=>{{st[id].v=r.value;save()}}}});
 const t=c.querySelector('textarea');t.value=st[id].n||'';t.oninput=()=>{{st[id].n=t.value;save()}}}});
save();
document.getElementById('copy').onclick=async()=>{{const s=JSON.stringify(st);try{{await navigator.clipboard.writeText(s);document.getElementById('copy').textContent='Copied'}}catch(e){{const o=document.getElementById('out');o.hidden=false;o.value=s;o.select();document.getElementById('copy').textContent='Select all and copy'}}}};
</script>"""
open(os.path.join(HERE, "review.html"), "w", encoding="utf-8").write(page)
print("review.html", len(page) // 1024, "KB")
