"""Build a self-contained, timed review sheet (one HTML file, opened locally in a browser).

    python sheets/build_sheet.py <items.json> <out.html> <sheet_name> <title>

The page shows one item at a time, never any pipeline or agent label. It records, per item: the reviewer's own answer
(optional, before the key is shown), key correctness, verdict, defect codes, judged level, a note, and ACTIVE seconds
(counted only while that item is on screen, the tab is visible and there was input in the last 2 minutes).
Progress autosaves in the browser; "Download results" saves <sheet_name>.results.json for measure.py and analysis.

Items may carry "kind": "item" (default; a question to judge) or "template" (a wording template to judge; the page
then shows the template text and its slots instead of options). Optional "context" text is shown above the item.
"""
import json
import sys
from pathlib import Path

RULES = {r["rule_id"]: r for r in json.loads((Path(__file__).resolve().parents[2] / "rules/physics_rules.json").read_text())["rules"]}

PAGE = r"""<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>__TITLE__</title>
<link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/katex@0.16.9/dist/katex.min.css">
<script defer src="https://cdn.jsdelivr.net/npm/katex@0.16.9/dist/katex.min.js"></script>
<script defer src="https://cdn.jsdelivr.net/npm/katex@0.16.9/dist/contrib/auto-render.min.js"></script>
<style>
:root{--bg:#fbfbf8;--fg:#1d1d1b;--muted:#6b6b66;--card:#fff;--line:#e3e2dc;--accent:#2f5d8a;--ok:#2e7d4f;--warn:#a05a00;--chip:#eef2f6}
@media (prefers-color-scheme:dark){:root:not([data-theme="light"]){--bg:#171716;--fg:#ecebe6;--muted:#a3a29b;--card:#1f1f1d;--line:#34332f;--accent:#8fb6dd;--ok:#7cc59a;--warn:#e0a35a;--chip:#2a2f35}}
:root[data-theme="dark"]{--bg:#171716;--fg:#ecebe6;--muted:#a3a29b;--card:#1f1f1d;--line:#34332f;--accent:#8fb6dd;--ok:#7cc59a;--warn:#e0a35a;--chip:#2a2f35}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--fg);font:16px/1.55 system-ui,sans-serif}
main{max-width:860px;margin:0 auto;padding:20px 16px 80px}
h1{font-size:1.35rem;margin:0 0 6px} .muted{color:var(--muted)} .small{font-size:.86rem}
.card{background:var(--card);border:1px solid var(--line);border-radius:10px;padding:16px;margin:0 0 14px}
.bar{display:flex;gap:8px;align-items:center;flex-wrap:wrap;margin:10px 0}
button{font:inherit;padding:7px 12px;border-radius:8px;border:1px solid var(--line);background:var(--card);color:var(--fg);cursor:pointer}
button.primary{background:var(--accent);color:#fff;border-color:var(--accent)}
.opt{display:block;width:100%;text-align:left;margin:6px 0;padding:9px 12px}
.opt.sel{outline:2px solid var(--accent)} .opt.key{border-color:var(--ok);box-shadow:inset 4px 0 0 var(--ok)}
.chip{display:inline-block;background:var(--chip);border-radius:6px;padding:1px 8px;margin:2px 4px 2px 0;font-size:.85rem}
fieldset{border:1px solid var(--line);border-radius:8px;margin:10px 0;padding:8px 12px} legend{font-weight:600;font-size:.92rem}
label.r{display:inline-flex;gap:5px;align-items:center;margin:3px 14px 3px 0}
label.c{display:flex;gap:8px;align-items:flex-start;margin:4px 0} label.c span b{font-family:ui-monospace,monospace}
textarea{width:100%;min-height:64px;font:inherit;padding:8px;border-radius:8px;border:1px solid var(--line);background:var(--bg);color:var(--fg)}
.dots{display:flex;flex-wrap:wrap;gap:4px;margin:8px 0}.dot{width:26px;height:26px;border-radius:6px;border:1px solid var(--line);font-size:.75rem;display:flex;align-items:center;justify-content:center;cursor:pointer;background:var(--card)}
.dot.done{background:var(--ok);color:#fff;border-color:var(--ok)}.dot.cur{outline:2px solid var(--accent)}
pre.tpl{white-space:pre-wrap;font:inherit;background:var(--bg);border:1px dashed var(--line);border-radius:8px;padding:10px;margin:8px 0}
details summary{cursor:pointer;color:var(--accent)}
table{border-collapse:collapse;font-size:.88rem} td,th{border-bottom:1px solid var(--line);padding:4px 8px;text-align:left;vertical-align:top}
</style></head><body><main>
<h1>__TITLE__</h1>
<div class="card small">__INTRO__
<details><summary>Codes and verdicts (one-page rubric)</summary>
<table><tr><th>Code</th><th>Meaning</th><th>Severity</th></tr>
<tr><td>KEY</td><td>The keyed answer is wrong.</td><td>blocking</td></tr>
<tr><td>MULTI</td><td>More than one option is defensible, or none is.</td><td>blocking</td></tr>
<tr><td>INCONS</td><td>The text contradicts itself, its instrument or its stated precision.</td><td>blocking</td></tr>
<tr><td>UNDEF</td><td>A term or convention the answer depends on is undefined or ambiguous.</td><td>blocking</td></tr>
<tr><td>LEAK</td><td>The text states the rule, fact or procedure the item is meant to test.</td><td>blocking</td></tr>
<tr><td>CUE</td><td>A test-taking trick finds the key without the skill (odd one out, longest option, majority pattern).</td><td>blocking / major</td></tr>
<tr><td>SKILL</td><td>Does not require the intended skill for another reason (pure recall, trivial, checking options is much easier than solving).</td><td>major</td></tr>
<tr><td>DISTR</td><td>A wrong option matches no believable mistake, or the main misconception is missing.</td><td>major</td></tr>
<tr><td>REAL</td><td>A value or situation is physically impossible or implausible.</td><td>major</td></tr>
<tr><td>DIFF</td><td>Actual difficulty differs from the target level by one level or more.</td><td>minor (label fix)</td></tr>
<tr><td>STYLE</td><td>Wording or typesetting issue that does not change the answer.</td><td>minor</td></tr>
<tr><td>ORIG</td><td>Same situation, numbers or structure as another item here or a known source.</td><td>major</td></tr>
</table>
<p><b>accept</b>: no codes or STYLE only. <b>minor edit</b>: only minor codes, fixable in one or two text edits. <b>major edit</b>: a major code, no blocking code. <b>reject</b>: any blocking code.
Levels: L1 recall; L2 one concept, one step; L3 two linked steps or an interpretation; L4 several constraints or a non-obvious insight; L5 transfer to an unfamiliar model.</p>
</details></div>
<div class="dots" id="dots"></div>
<div id="item"></div>
<div class="bar"><button id="prev">&larr; Previous</button><button id="next" class="primary">Next &rarr;</button>
<span class="muted small" id="status"></span><span style="flex:1"></span><button id="dl">Download results</button></div>
</main>
<script>
const ITEMS = __ITEMS__;
const SHEET = "__SHEET__";
const STORE = "qbsheet:" + SHEET;
const CODES = __CODES__;
const VERDICTS = __VERDICTS__;
let st = {started: new Date().toISOString(), cur: 0, r: {}};
try { const s = localStorage.getItem(STORE); if (s) st = JSON.parse(s); } catch (e) {}
function save(){ try { localStorage.setItem(STORE, JSON.stringify(st)); } catch (e) {} }
function rec(id){ return st.r[id] || (st.r[id] = {active_seconds: 0, chosen: null, key_shown: false, codes: []}); }
let lastInput = Date.now();
["mousemove","keydown","click","scroll","touchstart"].forEach(e => addEventListener(e, () => lastInput = Date.now(), {passive:true}));
setInterval(() => { if (document.visibilityState === "visible" && Date.now() - lastInput < 120000) { rec(ITEMS[st.cur].id).active_seconds += 1; if (Date.now() % 10000 < 1000) save(); } }, 1000);
const esc = s => String(s).replace(/[&<>"]/g, c => ({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"}[c]));
function complete(it){ const r = st.r[it.id]; return r && r.verdict && (it.kind === "template" || it.kind === "card" || r.key_correct); }
function dots(){ document.getElementById("dots").innerHTML = ITEMS.map((it,i) => `<div class="dot ${complete(it)?'done':''} ${i===st.cur?'cur':''}" onclick="go(${i})">${i+1}</div>`).join(""); }
function radio(name, vals, cur){ return vals.map(v => `<label class="r"><input type="radio" name="${name}" value="${esc(v)}" ${cur===v?'checked':''}> ${esc(v)}</label>`).join(""); }
function render(){
  const it = ITEMS[st.cur], r = rec(it.id);
  let body = `<div class="card"><div class="muted small">Item ${st.cur+1} of ${ITEMS.length} &middot; <span class="chip">${esc(it.id)}</span>
    ${it.rule?`<span class="chip">${esc(it.rule)}</span>`:""}${it.target_level?`<span class="chip">target ${esc(it.target_level)}</span>`:""}</div>
    ${it.skill?`<p class="small"><b>Intended skill:</b> ${esc(it.skill)}</p>`:""}${it.context?`<p class="small">${esc(it.context)}</p>`:""}`;
  if (it.kind === "card") {
    body += `<table>${it.fields.map(f => `<tr><th>${esc(f[0])}</th><td>${Array.isArray(f[1]) ? f[1].map(x => esc(x)).join("<br>") : esc(f[1])}</td></tr>`).join("")}</table></div>`;
  } else if (it.kind === "template") {
    body += `<pre class="tpl">${esc(it.template)}</pre>${it.slots?`<p class="small muted">Slots filled by code: ${it.slots.map(s=>`<span class="chip">{${esc(s)}}</span>`).join("")}</p>`:""}
      ${it.examples?`<p class="small"><b>Filled examples</b></p>`+it.examples.map(e=>`<p>${esc(e)}</p>`).join(""):""}</div>`;
  } else {
    body += `<p>${esc(it.stem)}</p>` + it.options.map((o,i) => {
      const L = "ABCD"[i]; return `<button class="opt ${r.chosen===L?'sel':''} ${r.key_shown&&it.key===L?'key':''}" onclick="choose('${L}')"><b>${L}.</b> ${esc(o)}</button>`; }).join("")
      + `<div class="bar">${r.key_shown?`<span>Key: <b>${esc(it.key)}</b>${r.chosen?` &middot; your answer: <b>${r.chosen}</b>`:""}</span>`:`<button onclick="showKey()">Show key</button><span class="muted small">Optional: pick your own answer first.</span>`}</div></div>`;
  }
  const plain = it.kind === "template" || it.kind === "card";
  body += `<div class="card">` + (plain ? "" : `<fieldset><legend>Is the key correct?</legend>${radio("key_correct", ["yes","no","unsure"], r.key_correct)}</fieldset>`)
    + `<fieldset><legend>Verdict</legend>${radio("verdict", VERDICTS, r.verdict)}</fieldset>
    <fieldset><legend>Defects (tick all that apply)</legend>${CODES.map(c => `<label class="c"><input type="checkbox" value="${c[0]}" ${r.codes.includes(c[0])?'checked':''}><span><b>${c[0]}</b> ${esc(c[1])}</span></label>`).join("")}</fieldset>`
    + (plain ? "" : `<fieldset><legend>Level you judge</legend>${radio("level", ["L1","L2","L3","L4","L5"], r.level)}</fieldset>`)
    + `<fieldset><legend>Note (what is wrong, or what you would change)</legend><textarea id="note">${esc(r.note||"")}</textarea></fieldset></div>`;
  document.getElementById("item").innerHTML = body;
  document.querySelectorAll("#item input[type=radio]").forEach(e => e.onchange = () => { rec(it.id)[e.name] = e.value; save(); dots(); status(); });
  document.querySelectorAll("#item input[type=checkbox]").forEach(e => e.onchange = () => { const r = rec(it.id); r.codes = [...document.querySelectorAll("#item input[type=checkbox]:checked")].map(x => x.value); save(); });
  document.getElementById("note").oninput = e => { rec(it.id).note = e.target.value; save(); };
  if (window.renderMathInElement) renderMathInElement(document.getElementById("item"), {delimiters:[{left:"$",right:"$",display:false}], throwOnError:false});
  dots(); status(); save();
}
function status(){ const n = ITEMS.filter(complete).length; document.getElementById("status").textContent = `${n} of ${ITEMS.length} complete (autosaved in this browser)`; }
function choose(L){ const r = rec(ITEMS[st.cur].id); if (!r.key_shown) { r.chosen = L; save(); render(); } }
function showKey(){ rec(ITEMS[st.cur].id).key_shown = true; save(); render(); }
function go(i){ st.cur = Math.max(0, Math.min(ITEMS.length-1, i)); save(); render(); scrollTo(0,0); }
document.getElementById("prev").onclick = () => go(st.cur-1);
document.getElementById("next").onclick = () => go(st.cur+1);
document.getElementById("dl").onclick = () => {
  const out = {sheet: SHEET, reviewer: "owner", started: st.started, saved: new Date().toISOString(),
    items: ITEMS.map(it => ({id: it.id, ...(st.r[it.id] || {active_seconds: 0})}))};
  const a = document.createElement("a"); a.href = URL.createObjectURL(new Blob([JSON.stringify(out, null, 1)], {type: "application/json"}));
  a.download = SHEET + ".results.json"; a.click();
};
addEventListener("load", render);
</script></body></html>"""

CODES = [["KEY", "keyed answer wrong"], ["MULTI", "more than one / no defensible answer"], ["INCONS", "self-contradictory"],
         ["UNDEF", "answer depends on something undefined"], ["LEAK", "states the knowledge it should test"],
         ["CUE", "test-taking trick finds the key"], ["SKILL", "does not need the intended skill"], ["DISTR", "a wrong option is not a believable mistake"],
         ["REAL", "physically implausible"], ["DIFF", "level wrong by one or more"], ["STYLE", "wording/typesetting only"],
         ["ORIG", "repeats another item or a known source"]]


def skill_of(rule):
    r = RULES.get(rule)
    return f"{r['topic']}: {r['micro_skill']} (main misconception: {r['misconception']})" if r else ""


def build(items, out, sheet, title, intro, codes=None, verdicts=None):
    for it in items:
        if it.get("rule") and not it.get("skill"):
            it["skill"] = skill_of(it["rule"])
    page = (PAGE.replace("__TITLE__", title).replace("__SHEET__", sheet).replace("__INTRO__", intro)
            .replace("__CODES__", json.dumps(codes or CODES)).replace("__VERDICTS__", json.dumps(verdicts or ["accept", "minor edit", "major edit", "reject"])).replace("__ITEMS__", json.dumps(items, ensure_ascii=False).replace("</", "<\\/")))
    Path(out).write_text(page)


if __name__ == "__main__":
    src, out, sheet, title = sys.argv[1:5]
    intro = sys.argv[5] if len(sys.argv) > 5 else ""
    build(json.loads(Path(src).read_text()), out, sheet, title, intro)
    print("wrote", out)
