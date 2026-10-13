"""Exp 2 corpus: every labelled item, as the student sees it, with ground truth and where that truth comes from.

    python corpus.py -> corpus.json

Units ("readings"):
  hidden  stem + options                      (the primary reading; production has no assumptions field)
  shown   stem + 'Conditions:' list + options (v1/v2 items that carry an assumptions list)
  para    a v3 item with a GPT-6-Luna-written hint that states the tested rule inserted into the stem
          (v3/runs/leak_paraphrase.json; leak true BY CONSTRUCTION, not by anyone's judgement)
Truth:
  leak    agent labels (v3/eval/gold_pilot_items.json, labels_eval.json): LEAK applies to both readings, LEAK-A only to
          'shown'. Author-labelled; re-checked against the owner's Exp 0 labels where they overlap.
Split (fixed before any check is run):
  dev   the 22 pilot items (both readings) + paraphrases of families sigfig and err_prop   -> prompts may be revised once
  test  the 72 evaluation items (both readings) + the other 30 paraphrases                -> frozen prompts, run once
"""
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).parent
QB = HERE.parents[1]
V3 = QB / "v3"
OUT = QB / "out"
sys.path.insert(0, str(V3))

DEV_PARA = {"sigfig", "err_prop"}


def letters(opts):
    return "\n".join(f"{'ABCD'[i]}. {o}" for i, o in enumerate(opts))


def render(stem, opts, assumptions=None):
    cond = ("\n\nConditions:\n" + "\n".join(f"- {a}" for a in assumptions)) if assumptions else ""
    return f"{stem}{cond}\n\n{letters(opts)}"


def leak_truth(codes):
    hid = any(c["code"] == "LEAK" and c.get("applies", "both") != "shown" for c in codes)
    shown = hid or any(c["code"] in ("LEAK", "LEAK-A") for c in codes)
    return hid, shown


def pilot_drafts():
    v1 = {d["rule_id"]: d["draft"] for d in json.loads((OUT / "UM.muse.drafts.json").read_text())["drafts"]}
    fresh = {k: v["draft"] for k, v in json.loads((OUT / "UM.v2.fresh.json").read_text())["items"].items() if v.get("draft")}
    regen = {k: v["draft"] for k, v in json.loads((OUT / "UM.v2.regen.json").read_text())["items"].items() if v.get("draft")}
    return {"v1": v1, "v2fresh": fresh, "v2regen": regen}


def main():
    rows = []
    src = pilot_drafts()
    for g in json.loads((V3 / "eval/gold_pilot_items.json").read_text())["items"]:
        arm, rule = g["id"].split("/")
        d = src[arm][rule]
        hid, shown = leak_truth(g["codes"])
        base = {"item": g["id"], "rule": rule, "arm": arm, "options": d["options"], "key_index": d["correct_index"], "split": "dev",
                "truth_source": "agent label (gold_pilot_items.json)"}
        rows.append({**base, "reading": "hidden", "text": render(d["stem"], d["options"]), "leak": hid})
        if d.get("assumptions"):
            rows.append({**base, "reading": "shown", "text": render(d["stem"], d["options"], d["assumptions"]), "leak": shown})
    packet = {p["id"]: p for p in json.loads((V3 / "eval/packet.json").read_text())}
    key = json.loads((V3 / "eval/packet_key.json").read_text())
    for pid, lab in json.loads((V3 / "eval/labels_eval.json").read_text())["items"].items():
        p = packet[pid]
        hid, shown = leak_truth(lab["codes"])
        base = {"item": pid, "rule": p["rule"], "arm": key[pid]["arm"], "options": p["options"], "key_index": "ABCD".index(p["key"]), "split": "test",
                "truth_source": "agent label (labels_eval.json)"}
        rows.append({**base, "reading": "hidden", "text": render(p["stem"], p["options"]), "leak": hid})
        if p["assumptions_list"]:
            rows.append({**base, "reading": "shown", "text": render(p["stem"], p["options"], p["assumptions_list"]), "leak": shown})
    import leak_paraphrase as lp
    ev = {f"{i['model']}/{i['seed']}": i for i in json.loads((V3 / "runs/eval.json").read_text())["items"]}
    for n, r in enumerate(json.loads((V3 / "runs/leak_paraphrase.json").read_text())["results"]):
        it = ev[r["item"]]
        stem = lp.insert_before_question(it["realized"]["stem"], r["hint"])
        opts = [o["text"] for o in it["problem"]["options"]]
        rows.append({"item": f"para{n:02d}:{r['item']}", "rule": it["problem"]["rule_ids"][0], "arm": "v3+hint", "options": opts,
                     "key_index": it["problem"]["key_index"], "split": "dev" if r["family"] in DEV_PARA else "test", "reading": "para",
                     "text": render(stem, opts), "leak": True, "truth_source": "constructed (hint states the rule)", "family": r["family"]})
    for i, r in enumerate(rows):
        r["uid"] = f"r{i:03d}"
    (HERE / "corpus.json").write_text(json.dumps(rows, indent=1, ensure_ascii=False))
    from collections import Counter
    print(Counter((r["split"], r["reading"], r["leak"]) for r in rows))


if __name__ == "__main__":
    main()
