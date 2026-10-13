"""Owner review material for Exp 1.

    python review_material.py templates -> review/templates_items.json + review/templates_sheet.html (+ key)
    python review_material.py items     -> review/items_items.json + review/items_sheet.html (+ key)

templates: every template that passed the deterministic checks, shuffled, each with two filled examples, no arm or
           agent labels. The owner's verdict on a template applies to every item made from it.
items:     a blind, shuffled sample of 16 items: 8 problems, each worded both ways (per-item Muse = A, template = B),
           drawn with a fixed seed from the 36 problems. Pipelines are not named.
"""
import hashlib
import json
import random
import sys
from pathlib import Path

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE)); sys.path.insert(0, str(HERE.parent / "sheets"))
import build_sheet  # noqa: E402

REVIEW = HERE / "review"


def templates_sheet():
    import templates as T
    by = T.pool()
    data = json.loads((HERE / "runs/templates.json").read_text())["templates"]
    items, key = [], {}
    for r in data:
        inst = dict(by[r["generator"]][r["signature"]])
        for j, t in enumerate(r["templates"]):
            if not t["passes_checks"]:
                continue
            p0 = inst[t["checked_on"][1]]
            p1 = inst[t["checked_on"][2]]
            ex = [T.check_template(t["text"], p)[0]["stem"] for p in (p0, p1)]
            tid = "T" + hashlib.sha256(f"{r['signature']}|{j}".encode()).hexdigest()[:5]
            skill = {"err_prop": "PHY-UM-10/11: propagate maximum errors through products and powers",
                     "unit_sys": "PHY-UM-03/18: convert a value between systems of units using its dimensions",
                     "sigfig": "PHY-UM-05/06: report a calculated result with correct significant figures or decimal places"}[r["generator"]]
            must_not = "; ".join(m["say"] for m in p0["must_not_state"])
            items.append({"id": tid, "kind": "template", "template": t["text"], "slots": sorted({f["slot"] for f in p0["facts"]}),
                          "examples": ex, "skill": skill, "context": f"Must not reveal: {must_not}. Slot values are filled by code and change from item to item."})
            key[tid] = {"generator": r["generator"], "signature": r["signature"], "index": j}
    random.Random(11).shuffle(items)
    for n, it in enumerate(items, 1):
        it["n"] = n
    REVIEW.mkdir(exist_ok=True)
    (REVIEW / "templates_items.json").write_text(json.dumps(items, indent=1, ensure_ascii=False))
    (REVIEW / "templates_key.json").write_text(json.dumps(key, indent=1))
    build_sheet.build(items, REVIEW / "templates_sheet.html", "exp1_templates", f"Wording templates: {len(items)} to review",
                      "<p><b>What this is.</b> Muse wrote these question-wording templates once; code then fills the slots (in {braces}) "
                      "with different numbers and objects for every question. If you accept a template, every question made from it uses "
                      "this wording, so you judge the wording once instead of judging every question.</p>"
                      "<p><b>Per template:</b> read the template and its two filled examples; give a verdict (accept / minor edit / major edit / "
                      "reject), tick defects (LEAK if it gives away the rule being tested; STYLE for awkward wording) and note any change. "
                      "The timer counts only active time.</p><p><b>When done:</b> <i>Download results</i> and save as "
                      "<code>experiments/qb_rules/v4/exp1_templates/review/exp1_templates.results.json</code>.</p>")
    print(len(items), "templates in sheet")


def items_sheet():
    data = json.loads((HERE / "runs/items.json").read_text())["items"]
    ok = [d for d in data if d["A"]["realized"] and d["B"]["realized"]]
    rng = random.Random(12)
    # 8 problems, stratified: 3 err_prop, 3 unit_sys, 2 sigfig
    pick = []
    for g, n in (("err_prop", 3), ("unit_sys", 3), ("sigfig", 2)):
        pool = [d for d in ok if d["generator"] == g]
        pick += rng.sample(pool, min(n, len(pool)))
    items, key = [], {}
    for d in pick:
        p = d["problem"].get("_original", d["problem"])
        for arm in ("A", "B"):
            iid = "I" + hashlib.sha256(f"{d['seed']}|{arm}".encode()).hexdigest()[:5]
            items.append({"id": iid, "rule": p["rule_ids"][0], "target_level": p["level_target"], "stem": d[arm]["realized"]["stem"],
                          "options": [o["text"] for o in p["options"]], "key": "ABCD"[p["key_index"]]})
            key[iid] = {"seed": d["seed"], "arm": arm, "generator": d["generator"], "signature": d["signature"]}
    rng.shuffle(items)
    for n, it in enumerate(items, 1):
        it["n"] = n
    REVIEW.mkdir(exist_ok=True)
    (REVIEW / "items_items.json").write_text(json.dumps(items, indent=1, ensure_ascii=False))
    (REVIEW / "items_key.json").write_text(json.dumps(key, indent=1))
    build_sheet.build(items, REVIEW / "items_sheet.html", "exp1_items", f"Wording comparison: {len(items)} questions",
                      "<p><b>What this is.</b> 16 questions in a shuffled order. Some pairs share the same numbers and options but were worded "
                      "in two different ways; which way is not shown. Judge each question on its own, as a student would see it.</p>"
                      "<p><b>When done:</b> <i>Download results</i> and save as <code>experiments/qb_rules/v4/exp1_templates/review/exp1_items.results.json</code>. "
                      "Please do not open the <code>*_key.json</code> files.</p>")
    print(len(items), "items in sheet")


if __name__ == "__main__":
    {"templates": templates_sheet, "items": items_sheet}[sys.argv[1]]()
