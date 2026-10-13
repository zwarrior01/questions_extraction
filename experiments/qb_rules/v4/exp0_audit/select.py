"""Exp 0: choose the owner's blind audit items, seeded, before anyone sees results.

    python select.py  -> audit_items.json (what the sheet shows: new neutral ids, no labels, no pipeline)
                         audit_key.json   (new id -> evaluation packet id and arm; the owner should not open it)

Selection (fixed here, seed 20261013):
  v3: 3 items from each of the 7 item models (21). Both v3 items the agent labelled unusable (two dim_power ORIG) are
      forced in, because with v3 alone ~95% of the agent's labels are "usable" and agreement on what is BAD could not
      be measured otherwise.
  v2: 5 calibration items from the six shared rules, 2 the agent labelled usable and 3 unusable, so the sheet is not
      all one pipeline and agreement is measured on both kinds of verdict.
Items are shown as a student sees them (stem and options; v2's separate assumptions list is not shown, which is the
'assumptions hidden' reading used for the primary measure).
"""
import hashlib
import json
import random
from pathlib import Path

HERE = Path(__file__).parent
V3 = HERE.parents[1] / "v3"
SHARED_V2 = {"PHY-UM-02", "PHY-UM-03", "PHY-UM-05", "PHY-UM-09", "PHY-UM-10", "PHY-UM-16"}
USABLE = {"accept", "minor edit"}
SEED = 20261013


def main():
    packet = {p["id"]: p for p in json.loads((V3 / "eval/packet.json").read_text())}
    key = json.loads((V3 / "eval/packet_key.json").read_text())
    labels = json.loads((V3 / "eval/labels_eval.json").read_text())["items"]
    rng = random.Random(SEED)
    chosen = []
    by_model = {}
    for pid in sorted(labels):
        k = key[pid]
        if k["arm"] == "v3":
            by_model.setdefault(k["source"].split("/")[0], []).append(pid)
    for model, pids in sorted(by_model.items()):
        forced = [p for p in pids if labels[p]["verdict_hidden"] not in USABLE]
        rest = [p for p in pids if p not in forced]
        rng.shuffle(rest)
        chosen += forced + rest[:3 - len(forced)]
    v2_ok = sorted(p for p in labels if key[p]["arm"] == "v2" and key[p]["source"].split("/")[1] in SHARED_V2 and labels[p]["verdict_hidden"] in USABLE)
    v2_bad = sorted(p for p in labels if key[p]["arm"] == "v2" and key[p]["source"].split("/")[1] in SHARED_V2 and labels[p]["verdict_hidden"] not in USABLE)
    chosen += rng.sample(v2_ok, 2) + rng.sample(v2_bad, 3)
    rng.shuffle(chosen)
    items, akey = [], {}
    for n, pid in enumerate(chosen, 1):
        aid = "A" + hashlib.sha256(f"exp0{SEED}{pid}".encode()).hexdigest()[:5]
        p = packet[pid]
        items.append({"id": aid, "n": n, "rule": p["rule"], "target_level": p["target_level"], "stem": p["stem"], "options": p["options"], "key": p["key"]})
        akey[aid] = {"packet_id": pid, **key[pid]}
    (HERE / "audit_items.json").write_text(json.dumps(items, indent=1, ensure_ascii=False))
    (HERE / "audit_key.json").write_text(json.dumps(akey, indent=1))
    from collections import Counter
    print(len(items), Counter(v["arm"] for v in akey.values()))


if __name__ == "__main__":
    main()
