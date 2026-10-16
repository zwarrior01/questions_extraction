"""Aggregate the blind benchmark: answer verification, scores by group, controlled comparisons, agreement.

    python analyze.py <bench-dir>      # bench-dir holds private/key_and_origin.json and reviews/{A,B}*.json

Writes results.json (everything the report quotes) next to this script and prints a summary. Scores are model
judgements (two blind reviewers); answers are verified by comparing each reviewer's own solution with the key.
"""
import glob
import json
import math
import os
import statistics as st
import sys
from collections import Counter, defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
CRIT = [f"C{i}" for i in range(1, 11)]
QUALITY = ["C1", "C2", "C5", "C6", "C7", "C8", "C10"]      # composite: depth, reasoning, novelty, distractors,
                                                              # correctness, authenticity, diagnostic value
GROUPS = ["original", "JEE Main", "JEE Advanced", "NEET"]


def num(x):
    try:
        return float(x)
    except (TypeError, ValueError):
        return None


def mean(xs):
    xs = [x for x in xs if x is not None]
    return round(st.mean(xs), 2) if xs else None


def answer_ok(own, key):
    if key["kind"] == "set":
        if isinstance(own, str):
            own = [c for c in own.replace(",", " ").split() if c in "ABCDE"] or list(own.strip())
        own = sorted({str(o).strip().upper() for o in (own or []) if str(o).strip()})
        return own == key["value"]
    v = own[0] if isinstance(own, list) and own else own
    v = num(str(v).split()[0]) if v is not None and str(v).strip() else None
    if v is None:
        return False
    if key.get("ranges"):
        return any(lo - 1e-9 <= v <= hi + 1e-9 for lo, hi in key["ranges"])
    return abs(v - key["value"]) <= max(key["tol"], 1e-9) + 1e-6


def wkappa(a, b, k=5):
    """Quadratic-weighted kappa for two raters on a 1..k scale."""
    pairs = [(int(x) - 1, int(y) - 1) for x, y in zip(a, b) if x is not None and y is not None]
    if len(pairs) < 5:
        return None
    n = len(pairs)
    O = [[0] * k for _ in range(k)]
    for x, y in pairs:
        O[x][y] += 1
    ra = [sum(O[i]) for i in range(k)]
    rb = [sum(O[i][j] for i in range(k)) for j in range(k)]
    num_ = den = 0.0
    for i in range(k):
        for j in range(k):
            w = (i - j) ** 2 / (k - 1) ** 2
            num_ += w * O[i][j]
            den += w * ra[i] * rb[j] / n
    return round(1 - num_ / den, 2) if den else None


def group_of(it):
    return "original" if it["origin"] == "original" else it["exam"]


def main():
    bench = sys.argv[1]
    items = {it["bid"]: it for it in json.load(open(os.path.join(bench, "private", "key_and_origin.json")))}
    rev = {"A": {}, "B": {}}
    for f in glob.glob(os.path.join(bench, "reviews", "[AB][0-9].json")):
        for r in json.load(open(f)):
            rev[os.path.basename(f)[0]][r["bid"]] = r
    missing = {k: sorted(set(items) - set(v)) for k, v in rev.items()}

    per_q = []
    for bid, it in sorted(items.items()):
        row = {"bid": bid, "src_id": it["src_id"], "group": group_of(it), "topic": it.get("topic"),
               "type": it["type"], "answer_status": it.get("answer_status", "key (original)"),
               "flags": it.get("flags", []), "reviews": {}}
        for k in "AB":
            r = rev[k].get(bid)
            if not r:
                continue
            sc = {c: num(r.get("scores", {}).get(c)) for c in CRIT}
            row["reviews"][k] = {
                "scores": sc, "evidence": r.get("evidence", {}), "est_difficulty": num(r.get("est_difficulty")),
                "exam_fit": r.get("exam_fit", {}), "category": r.get("category"), "issues": r.get("issues", []),
                "concepts": r.get("concepts", []), "steps": r.get("steps", []),
                "own_answer": r.get("own_answer"), "answer_ok": answer_ok(r.get("own_answer"), it["key"]),
                "answer_confidence": r.get("answer_confidence"), "eval_confidence": r.get("eval_confidence"),
                "origin_guess": r.get("origin_guess"), "origin_reason": r.get("origin_reason"),
                "quality": mean([sc[c] for c in QUALITY])}
        rs = row["reviews"].values()
        row["mean"] = {c: mean([r["scores"][c] for r in rs]) for c in CRIT}
        row["quality"] = mean([r["quality"] for r in rs])
        row["est_difficulty"] = mean([r["est_difficulty"] for r in rs])
        row["both_answers_ok"] = all(r["answer_ok"] for r in rs) if rs else None
        row["any_answer_mismatch"] = any(not r["answer_ok"] for r in rs)
        row["issue_count"] = sum(len(r["issues"]) for r in rs)
        per_q.append(row)

    def agg(rows):
        out = {"n": len(rows)}
        for c in CRIT + ["quality", "est_difficulty"]:
            vals = [r["mean"][c] if c in CRIT else r[c] for r in rows]
            vals = [v for v in vals if v is not None]
            out[c] = {"mean": mean(vals), "sd": round(st.pstdev(vals), 2) if len(vals) > 1 else None}
        cats = Counter(r2["category"] for r in rows for r2 in r["reviews"].values())
        out["category"] = dict(cats)
        out["difficulty_hist"] = dict(sorted(Counter(round(r["est_difficulty"]) for r in rows
                                                     if r["est_difficulty"] is not None).items()))
        fit = defaultdict(Counter)
        for r in rows:
            for r2 in r["reviews"].values():
                for ex, v in (r2["exam_fit"] or {}).items():
                    fit[ex][v] += 1
        out["exam_fit"] = {k: dict(v) for k, v in fit.items()}
        out["answer_mismatch_questions"] = sum(r["any_answer_mismatch"] for r in rows)
        out["issues_per_question"] = mean([r["issue_count"] / max(1, len(r["reviews"])) for r in rows])
        return out

    by_group = {g: agg([r for r in per_q if r["group"] == g]) for g in GROUPS}
    by_group["all PYQ"] = agg([r for r in per_q if r["group"] != "original"])

    # controlled: same topic, same broad type
    def broad(t):
        return {"single": "single", "assertion_reason": "single", "statements": "single", "match_list": "single"}.get(t, t)
    controlled = {}
    for t in sorted({r["topic"] for r in per_q if r["topic"]}):
        for bt in ("single", "multi", "numerical"):
            cell = {g: [r for r in per_q if r["topic"] == t and broad(r["type"]) == bt and r["group"] == g] for g in GROUPS}
            if cell["original"] and any(cell[g] for g in GROUPS[1:]):
                controlled[f"{t}/{bt}"] = {g: {"n": len(v), "quality": mean([r["quality"] for r in v]),
                                               "difficulty": mean([r["est_difficulty"] for r in v]),
                                               "C1": mean([r["mean"]["C1"] for r in v]), "C2": mean([r["mean"]["C2"] for r in v]),
                                               "C8": mean([r["mean"]["C8"] for r in v])} for g, v in cell.items() if v}

    # agreement between reviewers
    both = [r for r in per_q if len(r["reviews"]) == 2]
    agreement = {}
    for c in CRIT + ["est_difficulty"]:
        a = [r["reviews"]["A"]["scores"][c] if c in CRIT else r["reviews"]["A"]["est_difficulty"] for r in both]
        b = [r["reviews"]["B"]["scores"][c] if c in CRIT else r["reviews"]["B"]["est_difficulty"] for r in both]
        d = [abs(x - y) for x, y in zip(a, b) if x is not None and y is not None]
        agreement[c] = {"mean_abs_diff": mean(d), "within_1": round(sum(x <= 1 for x in d) / len(d), 2) if d else None,
                        "weighted_kappa": wkappa(a, b), "mean_A": mean(a), "mean_B": mean(b)}

    # blinding check
    blind = {}
    for k in "AB":
        g = [(r["group"] == "original", r["reviews"][k]["origin_guess"]) for r in per_q if k in r["reviews"]]
        decided = [(o, x) for o, x in g if x in ("generated", "past_exam")]
        blind[k] = {"decided": len(decided), "unsure": len(g) - len(decided),
                    "correct": sum((x == "generated") == o for o, x in decided),
                    "originals_called_past_exam": sum(o and x == "past_exam" for o, x in decided),
                    "pyq_called_generated": sum((not o) and x == "generated" for o, x in decided)}

    res = {"missing_reviews": missing, "by_group": by_group, "controlled": controlled, "agreement": agreement,
           "blinding": blind, "questions": per_q}
    json.dump(res, open(os.path.join(HERE, "results.json"), "w"), indent=1, ensure_ascii=False)
    print("missing:", {k: len(v) for k, v in missing.items()})
    for g, v in by_group.items():
        print(f"{g:13} n={v['n']:3} quality={v['quality']['mean']} diff={v['est_difficulty']['mean']} "
              f"C1={v['C1']['mean']} C2={v['C2']['mean']} C5={v['C5']['mean']} C6={v['C6']['mean']} C7={v['C7']['mean']} "
              f"C8={v['C8']['mean']} C10={v['C10']['mean']} mismatch={v['answer_mismatch_questions']}")
    print("agreement:", {c: (v["mean_abs_diff"], v["weighted_kappa"]) for c, v in agreement.items()})
    print("blinding:", blind)


if __name__ == "__main__":
    main()
