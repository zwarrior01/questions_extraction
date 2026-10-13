"""Exp 2 analysis: recall / false-positive rate per check and model, with Wilson 95% intervals, errors counted apart.

    python analyze.py dev|test  -> runs/<split>.analysis.json and a printed table
"""
import json
import math
import sys
from pathlib import Path

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE.parent))
import measure  # noqa: E402


def wilson(k, n, z=1.96):
    if not n:
        return (None, None)
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return (round(c - h, 2), round(c + h, 2))


def rate(k, n):
    return {"k": k, "n": n, "rate": round(k / n, 2) if n else None, "ci": wilson(k, n)}


def flag_of(r, variant):
    if r.get("status") != "ok":
        return None
    if variant == "grounded":
        return r.get("flag_grounded", r.get("grounded") if r.get("flag") else False)
    return r["flag"]


def main(tag):
    split = tag.split("_")[0]
    rows = {r["uid"]: r for r in json.loads((HERE / "corpus.json").read_text()) if r["split"] == split}
    res = json.loads((HERE / "runs" / f"{tag}.json").read_text())["results"]
    groups = {
        "real leaks, hidden reading": lambda r: r["reading"] == "hidden" and r["leak"],
        "real leaks, shown reading": lambda r: r["reading"] == "shown" and r["leak"],
        "paraphrased leaks": lambda r: r["reading"] == "para",
        "clean, hidden reading": lambda r: r["reading"] == "hidden" and not r["leak"],
        "clean, shown reading": lambda r: r["reading"] == "shown" and not r["leak"],
    }
    table = {}
    for check in ("critic", "extract", "primed"):
        models = sorted({m for u in res.values() for m in u.get(check, {})})
        for m in models:
            for variant in (("raw", "grounded") if check != "primed" else ("raw",)):
                key = f"{check}|{m}|{variant}"
                t = table[key] = {}
                for g, sel in groups.items():
                    uids = [u for u, r in rows.items() if sel(r) and check in res.get(u, {}) and m in res[u][check]]
                    flags = [flag_of(res[u][check][m], variant) for u in uids]
                    ok = [f for f in flags if f is not None]
                    t[g] = {**rate(sum(ok), len(ok)), "errors": len(flags) - len(ok)}
    # key check: blind solve on the original and the key-swapped copy (hidden readings only)
    for m in sorted({m for u in res.values() for m in u.get("solve_orig", {})}):
        t = table[f"solve|{m}|raw"] = {}
        for which, g in (("solve_swap", "swapped key flagged"), ("solve_orig", "correct key flagged (false)")):
            for arm in ("v2", "v3"):
                flags = [res[u][which][m] for u, r in rows.items() if r["arm"] == arm and which in res.get(u, {}) and m in res[u][which]]
                ok = [f["flag"] for f in flags if f.get("status") == "ok"]
                t[f"{g}, {arm}"] = {**rate(sum(ok), len(ok)), "errors": len(flags) - len(ok)}
    # combination: flag if EITHER cheap solver disagrees
    cheap = ["muse-spark-1.3-contributor", "deepseek-v4-flash"]
    if any("solve_orig" in u for u in res.values()):
        t = table["solve|either cheap|raw"] = {}
        for which, g in (("solve_swap", "swapped key flagged"), ("solve_orig", "correct key flagged (false)")):
            for arm in ("v2", "v3"):
                vals = []
                for u, r in rows.items():
                    if r["arm"] != arm or which not in res.get(u, {}):
                        continue
                    fs = [res[u][which].get(m, {}) for m in cheap]
                    if any(f.get("status") != "ok" for f in fs):
                        vals.append(True)  # fail closed: an error means a human looks
                    else:
                        vals.append(any(f["flag"] for f in fs))
                t[f"{g}, {arm}"] = rate(sum(vals), len(vals))
    # cost per 100 readings per check and model, from the ledger rows of this split
    cost = {}
    for r in measure.rows():
        if r["kind"] == "ai_call" and r["experiment"] == "exp2" and r["phase"] == tag:
            check = r["tag"].split(":")[1]
            c = cost.setdefault(f"{check}|{r['model']}", {"calls": 0, "usd": 0.0, "in": 0, "out": 0, "seconds": 0.0})
            c["calls"] += 1; c["usd"] += r["usd"] or 0; c["in"] += r["in"]; c["out"] += r["out"]; c["seconds"] += r["seconds"]
    for c in cost.values():
        c["usd_per_100_calls"] = round(100 * c["usd"] / c["calls"], 4)
        c["mean_seconds"] = round(c["seconds"] / c["calls"], 1)
    out = {"run": tag, "table": table, "cost": cost}
    (HERE / "runs" / f"{tag}.analysis.json").write_text(json.dumps(out, indent=1))
    for k, t in table.items():
        print(k)
        for g, v in t.items():
            print(f"   {g:34s} {v['k']}/{v['n']} = {v['rate']}  CI {v['ci']}" + (f"  errors {v['errors']}" if v.get("errors") else ""))
    print(json.dumps(cost, indent=1))


if __name__ == "__main__":
    main(sys.argv[1])
