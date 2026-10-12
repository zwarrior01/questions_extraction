"""Build the adjudication packet: every evaluation item from both arms, shuffled, under neutral ids.

    python packet.py   -> eval/packet.json (what the reviewer reads) and eval/packet_key.json (id -> arm; opened only
                          after the labels in eval/labels_eval.json are complete)

Rule id and target level are shown because the rubric needs them (SKILL, DIFF). v2 items carry their assumptions list,
shown separately so the reviewer can judge the hidden and shown readings.
"""
import hashlib
import json
import random
from pathlib import Path

HERE = Path(__file__).parent
OUT = HERE.parent / "out"


def items():
    for tag in ("rep1", "rep2c", "rep3"):
        data = json.loads((OUT / f"UM.v2.{tag}.json").read_text())
        for rid, it in data["items"].items():
            d = it.get("draft")
            if not d:
                yield {"arm": "v2", "source": f"{tag}/{rid}", "parse_failed": True, "rule": rid}
                continue
            yield {"arm": "v2", "source": f"{tag}/{rid}", "rule": rid, "level": _v2_level(rid), "stem": d["stem"], "options": d["options"],
                   "key": "ABCD"[d["correct_index"]], "assumptions": d.get("assumptions", [])}
    data = json.loads((HERE / "runs" / "eval.json").read_text())
    for it in data["items"]:
        p = it.get("problem")
        if not p or not it.get("realized"):
            yield {"arm": "v3", "source": f"{it['model']}/{it['seed']}", "no_item": it.get("decision", {}).get("status", it.get("status"))}
            continue
        yield {"arm": "v3", "source": f"{it['model']}/{it['seed']}", "rule": p["rule_ids"][0], "level": p["level_target"], "stem": it["realized"]["stem"],
               "options": [o["text"] for o in p["options"]], "key": "ABCD"[p["key_index"]], "assumptions": []}


def _v2_level(rid):
    import sys
    sys.path.insert(0, str(HERE.parent))
    import v1_specs
    return v1_specs.RULE_LEVEL[rid]


def main():
    all_items = list(items())
    rng = random.Random(20261012)
    rng.shuffle(all_items)
    packet, key = [], {}
    for it in all_items:
        nid = "Q" + hashlib.sha256((it["arm"] + it["source"]).encode()).hexdigest()[:6]
        key[nid] = {"arm": it["arm"], "source": it["source"]}
        if it.get("parse_failed") or it.get("no_item"):
            continue
        packet.append({"id": nid, "rule": it["rule"], "target_level": it["level"], "stem": it["stem"], "options": it["options"], "key": it["key"],
                       "assumptions_list": it["assumptions"]})
    (HERE / "eval" / "packet.json").write_text(json.dumps(packet, indent=1, ensure_ascii=False))
    (HERE / "eval" / "packet_key.json").write_text(json.dumps(key, indent=1))
    missing = [k for k, v in key.items() if k not in {p["id"] for p in packet}]
    print(f"{len(packet)} items in packet; {len(missing)} generation failures recorded only in the key")


if __name__ == "__main__":
    main()
