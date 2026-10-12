"""Pre-registered measures (PREREG.md) from the adjudication labels and the run files.

    python analysis.py   -> eval/results.json and a printed summary
"""
import json
import math
from collections import Counter, defaultdict
from pathlib import Path

HERE = Path(__file__).parent
OUT = HERE.parent / "out"
SHARED_V2 = {"PHY-UM-02", "PHY-UM-03", "PHY-UM-05", "PHY-UM-09", "PHY-UM-10", "PHY-UM-16"}
SHARED_V3 = {"dim_equiv", "unit_sys", "sigfig", "abs_unc", "err_prop", "dim_power"}
USABLE = {"accept", "minor edit"}
LEVELS = {"L1": 1, "L2": 2, "L3": 3, "L4": 4, "L5": 5}


def wilson(k, n, z=1.96):
    if n == 0:
        return (None, None)
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return (round(c - h, 3), round(c + h, 3))


def rate(k, n):
    return {"k": k, "n": n, "rate": round(k / n, 3) if n else None, "wilson95": wilson(k, n)}


def main():
    packet = {p["id"]: p for p in json.loads((HERE / "eval/packet.json").read_text())}
    key = json.loads((HERE / "eval/packet_key.json").read_text())
    labels = json.loads((HERE / "eval/labels_eval.json").read_text())["items"]
    v3run = {f"{i['model']}/{i['seed']}": i for i in json.loads((HERE / "runs/eval.json").read_text())["items"]}
    v2run = {}
    for tag in ("rep1", "rep2c", "rep3"):
        d = json.loads((OUT / f"UM.v2.{tag}.json").read_text())
        for rid, it in d["items"].items():
            v2run[f"{tag}/{rid}"] = it
    rows = []
    for nid, lab in labels.items():
        k = key[nid]
        src = k["source"]
        if k["arm"] == "v2":
            it = v2run[src]
            rule = src.split("/")[1]
            approved = bool(it.get("summary", {}).get("ready_for_human_review"))
            family = rule
            shared = rule in SHARED_V2
        else:
            it = v3run[src]
            family = src.split("/")[0]
            rule = it["problem"]["rule_ids"][0]
            approved = it["decision"]["status"] == "auto_pass"
            shared = family in SHARED_V3
        rows.append({"id": nid, "arm": k["arm"], "source": src, "family": family, "rule": rule, "shared": shared, "approved": approved,
                     "target": packet[nid]["target_level"], **lab})
    res = {}
    for arm in ("v2", "v3"):
        A = [r for r in rows if r["arm"] == arm]
        S = [r for r in A if r["shared"]]
        res[arm] = {
            "items_labelled": len(A),
            "usable_shared_hidden": rate(sum(r["verdict_hidden"] in USABLE for r in S), len(S)),
            "usable_shared_shown": rate(sum(r["verdict_shown"] in USABLE for r in S), len(S)),
            "usable_all_hidden": rate(sum(r["verdict_hidden"] in USABLE for r in A), len(A)),
            "verdicts_hidden": dict(Counter(r["verdict_hidden"] for r in A)),
            "key_correct": rate(sum(bool(r["key_correct"]) for r in A), len(A)),
            "defect_items": {c: sum(any(x["code"].split("-")[0] == c and x.get("applies", "both") != "shown" for x in r["codes"]) for r in A)
                             for c in ("KEY", "MULTI", "INCONS", "UNDEF", "LEAK", "CUE", "SKILL", "DISTR", "REAL", "DIFF", "STYLE", "ORIG")},
            "leak_in_assumptions_only": sum(any(x["code"] == "LEAK-A" for x in r["codes"]) for r in A),
            "approved": rate(sum(r["approved"] for r in A), len(A)),
            "approval_precision": rate(sum(r["approved"] and r["verdict_hidden"] in USABLE for r in A), sum(r["approved"] for r in A)),
            "false_approval_rate": rate(sum(r["approved"] and r["verdict_hidden"] not in USABLE for r in A), sum(r["verdict_hidden"] not in USABLE for r in A)),
            "difficulty_exact": rate(sum(r["level_judged"] == r["target"] for r in A), len(A)),
            "difficulty_within_one": rate(sum(abs(LEVELS[r["level_judged"]] - LEVELS[r["target"]]) <= 1 for r in A), len(A)),
            "by_family": {f: rate(sum(r["verdict_hidden"] in USABLE for r in A if r["family"] == f), sum(1 for r in A if r["family"] == f))
                          for f in sorted({r["family"] for r in A})},
        }
    res["v3"]["held_out_dim_const"] = res["v3"]["by_family"].get("dim_const")
    res["v3"]["held_out_rules_any_model"] = rate(sum(r["verdict_hidden"] in USABLE for r in rows if r["arm"] == "v3" and r["rule"] in {"PHY-UM-11", "PHY-UM-13", "PHY-UM-14", "PHY-UM-15", "PHY-UM-18"}),
                                                 sum(1 for r in rows if r["arm"] == "v3" and r["rule"] in {"PHY-UM-11", "PHY-UM-13", "PHY-UM-14", "PHY-UM-15", "PHY-UM-18"}))
    # generation failures recorded in the key but absent from the packet
    res["generation_failures"] = {arm: [v["source"] for k, v in key.items() if v["arm"] == arm and k not in labels] for arm in ("v2", "v3")}
    # cost and time
    v3u = json.loads((HERE / "runs/eval.json").read_text())
    res["v3"]["usage"] = v3u["usage_summary"]; res["v3"]["wall_seconds"] = v3u["seconds"]
    v2cost, v2calls, v2tok = 0.0, 0, [0, 0]
    for tag in ("rep1", "rep2c", "rep3"):
        d = json.loads((OUT / f"UM.v2.{tag}.json").read_text())
        for u in d.get("usage", []):
            v2cost += u.get("cost_usd") or 0; v2calls += 1; v2tok[0] += u["prompt_tokens"]; v2tok[1] += u["completion_tokens"]
    res["v2"]["usage"] = {"calls": v2calls, "usd_muse": round(v2cost, 4), "in": v2tok[0], "out": v2tok[1]}
    # diversity (v3 structural signatures; situations)
    sigs = Counter(v3run[r["source"]]["problem"]["signature"] for r in rows if r["arm"] == "v3")
    res["v3"]["distinct_signatures"] = {"distinct": len(sigs), "items": sum(sigs.values()), "repeats": {k: v for k, v in sigs.items() if v > 1}}
    (HERE / "eval/results.json").write_text(json.dumps({"rows": rows, "results": res}, indent=1, ensure_ascii=False))
    print(json.dumps(res, indent=1)[:6000])


if __name__ == "__main__":
    main()
