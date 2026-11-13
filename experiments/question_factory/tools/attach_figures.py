"""Step F: give a figure to every question that asked for a drawing no tool could make, once figkit has made the tool.

The tool comes from the briefs (each brief names the questions it was made for, e.g. "Solids B3.3"); Luna writes
the params from the question text and the tool's documentation; code validates them with the figure library,
refuses a figure that writes the answer, and the item is checked again.

  python tools/attach_figures.py <slug>      -> items/<level>.json updated (figure set, figure_request kept as history)
then: finalize.py, render_figs.py, export.py
"""
import glob
import json
import os
import re
import sys

from common import REPO, ask_json, chapter_dir, dump, load
from generate import check_item, figures

BRIEFS = os.path.join(REPO, "experiments", "figkit", "briefs")
SYSTEM = """You set the params of a figure tool for one multiple-choice question. The figure must show exactly the
question's situation with the question's given values, and nothing the student is asked to find. Use only params
the tool documents.
- Never draw the outcome the question asks about (which one buckles, breaks, moves, is largest ...): every object
  is drawn in its starting state, and options that would draw the answer stay off.
- When the options ARE the objects (four columns, three wires ...), draw every option's object, named by its
  option number (1), (2), (3), (4), in proportion to what each option says.
- The caption names what is drawn, never what happens or what is true ("the four columns of the options", not
  "the long column buckles").
Answer with ONE JSON object: {"fig": "<tool>", "params": {...}, "caption": "<short caption>"}."""


def tool_for(variant, chapter_tag):
    """the brief whose situations name this question -> its tool (only promoted tools)"""
    for f in glob.glob(os.path.join(BRIEFS, "*.json")):
        b = json.load(open(f))
        if not str(b.get("status", "")).startswith("done"):
            continue
        if any(re.search(rf"\b{re.escape(chapter_tag)}\s+{re.escape(variant)}\b", s) for s in b.get("situations", [])):
            return b
    return None


def main(slug, chapter_tag="Solids"):
    d = chapter_dir(slug)
    cat = {t["tool"]: t for t in json.loads(os.popen(f"node {os.path.join(os.path.dirname(__file__), 'fig_catalog.js')}").read())}
    done = []
    for f in sorted(glob.glob(f"{d}/items/*.json")):
        lv = json.load(open(f))
        changed = False
        for r in lv["items"]:
            it = r.get("item") or {}
            if not it.get("figure_request") or it.get("figure"):
                continue
            b = tool_for(r["variant"], chapter_tag)
            if not b or b["tool"] not in cat:
                print(r["variant"], "no promoted tool yet")
                continue
            t = cat[b["tool"]]
            doc = {k: t[k] for k in ("tool", "title", "use_when", "params", "parts", "example")}
            doc["must_not_show"] = b.get("must_not_show", [])      # the brief's own list of give-aways
            user = (f"Question:\n{it['question']}\n\nOptions: " + " | ".join(it["options"]) + f"\n(The correct option is {it['answer']}: never show its value.)"
                    f"\n\nThe drawing asked for: {it['figure_request']}\n\nThe tool:\n{json.dumps(doc, ensure_ascii=False)}")
            for attempt in range(2):
                spec, raw, u = ask_json(SYSTEM, user, effort="medium", tag=f"figure {r['variant']}", ledger=f"{d}/usage.json")
                if not spec or spec.get("fig") != b["tool"]:
                    user += "\n\nAnswer with the JSON object for this tool."
                    continue
                trial = dict(it, figure={"fig": spec["fig"], "params": spec.get("params", {}), "caption": spec.get("caption", "")})
                P, _ = check_item(trial, r["variant"], figures({r["variant"]: trial}))
                fig_p = [p for p in P if p.startswith("figure")]
                if not fig_p:
                    it["figure"] = trial["figure"]
                    it["figure_made_by"] = f"{b['tool']} (figkit, promoted)"
                    r["problems"], r["solved"] = check_item(it, r["variant"], figures({r["variant"]: it}))
                    changed = True
                    done.append((r["variant"], b["tool"], spec.get("params")))
                    break
                user += "\n\nThe program refused that figure:\n- " + "\n- ".join(fig_p) + "\nFix the params."
            else:
                print(r["variant"], "figure refused twice:", fig_p if spec else "no JSON")
        if changed:
            dump(f, lv)
    for v, tool, params in done:
        print(v, tool, json.dumps(params, ensure_ascii=False)[:160])
    print(len(done), "figures attached")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else "Solids")
