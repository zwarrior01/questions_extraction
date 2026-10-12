"""Owner review sheet for the evaluation packet: eval/review_sheet.html (open in a browser) and eval/owner_labels.csv
(one row per item to fill in). Same shuffled order and neutral ids as eval/packet.json; no pipeline labels.
"""
import csv
import html
import json
from pathlib import Path

HERE = Path(__file__).parent

PAGE = """<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>UM Review Sheet</title>
<link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/katex@0.16.9/dist/katex.min.css">
<script defer src="https://cdn.jsdelivr.net/npm/katex@0.16.9/dist/katex.min.js"></script>
<script defer src="https://cdn.jsdelivr.net/npm/katex@0.16.9/dist/contrib/auto-render.min.js"
 onload="renderMathInElement(document.body,{delimiters:[{left:'$',right:'$',display:false}]})"></script>
<style>
:root{--bg:#fbfbf8;--fg:#1d1d1b;--muted:#6b6b66;--card:#fff;--line:#e3e2dc;--accent:#2f5d8a}
@media (prefers-color-scheme:dark){:root:not([data-theme="light"]){--bg:#171716;--fg:#ecebe6;--muted:#a3a29b;--card:#1f1f1d;--line:#34332f;--accent:#8fb6dd}}
:root[data-theme="dark"]{--bg:#171716;--fg:#ecebe6;--muted:#a3a29b;--card:#1f1f1d;--line:#34332f;--accent:#8fb6dd}
body{margin:0;background:var(--bg);color:var(--fg);font:16px/1.55 system-ui,sans-serif}
main{max-width:860px;margin:0 auto;padding:24px 16px 64px}
h1{font-size:1.4rem;margin:0 0 4px} p.lead{color:var(--muted);margin:0 0 24px}
.card{background:var(--card);border:1px solid var(--line);border-radius:10px;padding:16px 18px;margin:0 0 16px}
.meta{color:var(--muted);font-size:.85rem;margin-bottom:8px}
ol.opts{list-style:upper-alpha;padding-left:1.6em;margin:10px 0}
details{margin-top:8px} summary{cursor:pointer;color:var(--accent)}
.assume{font-size:.9rem;color:var(--muted);border-left:3px solid var(--line);padding-left:10px;margin-top:8px}
</style></head><body><main>
<h1>Units and Measurements: review sheet</h1>
<p class="lead">__N__ items in a fixed shuffled order. Try each one, then open the key. Record a verdict per item in
<code>owner_labels.csv</code> (accept / minor edit / major edit / reject) using the codes in RUBRIC.md. Items with
"conditions listed" came with a list of conditions; judge them twice: as if the list is hidden, and as if it is shown.</p>
__ITEMS__
</main></body></html>"""


def card(i, it):
    opts = "".join(f"<li>{html.escape(o)}</li>" for o in it["options"])
    assume = ""
    if it["assumptions_list"]:
        assume = "<div class='assume'><b>Conditions listed with this item:</b><ul>" + "".join(f"<li>{html.escape(a)}</li>" for a in it["assumptions_list"]) + "</ul></div>"
    return (f"<section class='card'><div class='meta'>{i}. {it['id']} &middot; rule {it['rule']} &middot; target {it['target_level']}</div>"
            f"<div>{html.escape(it['stem'])}</div><ol class='opts'>{opts}</ol>{assume}"
            f"<details><summary>Show key</summary><p>Key: <b>{it['key']}</b></p></details></section>")


def main():
    packet = json.loads((HERE / "eval" / "packet.json").read_text())
    body = "\n".join(card(i + 1, it) for i, it in enumerate(packet))
    (HERE / "eval" / "review_sheet.html").write_text(PAGE.replace("__N__", str(len(packet))).replace("__ITEMS__", body))
    with open(HERE / "eval" / "owner_labels.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["order", "id", "rule", "verdict_conditions_hidden", "verdict_conditions_shown", "codes", "notes"])
        for i, it in enumerate(packet):
            w.writerow([i + 1, it["id"], it["rule"], "", "" if it["assumptions_list"] else "n/a", "", ""])
    print("wrote eval/review_sheet.html and eval/owner_labels.csv")


if __name__ == "__main__":
    main()
