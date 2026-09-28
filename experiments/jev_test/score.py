"""
Step 4: scoring.

    python experiments/jev_test/score.py           # score now (accuracy only if the ground-truth CSV is filled)
    python experiments/jev_test/score.py --watch   # keep running; re-scores automatically whenever the CSV changes

Without ground truth it reports only label-free facts: calls, cost, time, disagreement between runs, Jev confidence.
With ground truth (experiments/jev_test/ground_truth_template.csv, filled in by hand) it adds
topic/subtopic correctness, coverage, timestamp errors, wrong/missing segments and confidence calibration.
Results: out/scores.json and the block between the SCORES markers in report.md.
"""

import csv
import json
import os
import re
import sys
import time
from collections import Counter, defaultdict

from common import HERE, OUT, PRICES, load

RUNS = ["B", "B2", "J1", "J2", "J3"]
GT_PATH = os.path.join(HERE, "ground_truth_template.csv")  # you fill this file in place
REPORT = os.path.join(HERE, "report.md")
# Duplicate custom topics created by the older agent-ingest path -> the NCERT topic they duplicate.
# Same mapping as scripts/test_auto_ingest.py / scripts/video_verify_report.py (used only for "merge-aware" numbers).
MERGE = {
    "introduction and mechanics foundations": "2.1 introduction",
    "distance and displacement": "2.1 introduction",
    "acceleration and calculus basics": "2.3 acceleration",
    "graphical analysis of motion": "2.3 acceleration",
}
OFF = {"", "offtopic", "off-topic", "none", "-"}


def canon(t, merge=True):
    n = re.sub(r"\s+", " ", str(t or "")).strip().lower()
    if n in OFF:
        return None
    return MERGE.get(n, n) if merge else n


def to_sec(s):
    s = str(s or "").strip()
    if not s:
        return None
    if re.fullmatch(r"\d+(\.\d+)?", s):
        return int(float(s))
    p = [int(float(x)) for x in s.split(":")]
    return p[0] * 3600 + p[1] * 60 + p[2] if len(p) == 3 else p[0] * 60 + p[1]


# ---------------------------------------------------------------------------
# timelines
# ---------------------------------------------------------------------------

def run_timeline(run, dur, staged=False):
    """Per-second (topic, subtopic) from the run's rows. staged=True: only each row's main range, as production stages it."""
    rows = load(f"runs/{run}/rows.json")
    topic = [None] * dur
    sub = [None] * dur
    for r in rows:
        if staged:
            for t in range(max(0, r["start"]), min(dur, r["end"])):
                topic[t] = r["topic_name"]
            continue
        for s in r["segments"]:
            a, b = to_sec(s["start_timestamp"]), to_sec(s["end_timestamp"])
            for t in range(max(0, a), min(dur, b)):
                topic[t], sub[t] = r["topic_name"], s["label"]
    return topic, sub


def segments_of(labels, merge=True):
    segs, cur = [], None
    for t, lab in enumerate(labels):
        c = canon(lab, merge)
        if cur and cur["topic"] == c:
            cur["end"] = t + 1
        else:
            cur = {"topic": c, "start": t, "end": t + 1}
            segs.append(cur)
    return [s for s in segs if s["topic"]]


def load_gt(dur):
    if not os.path.exists(GT_PATH):
        return None
    rows = []
    with open(GT_PATH, encoding="utf-8-sig") as f:
        for r in csv.DictReader(f):
            a, b = to_sec(r.get("start")), to_sec(r.get("end"))
            if a is None or b is None or b <= a:
                continue
            rows.append({"topic": (r.get("topic") or "").strip(), "subtopic": (r.get("subtopic") or "").strip(), "start": a, "end": min(b, dur)})
    if not rows:
        return None
    topic, sub = [None] * dur, [None] * dur
    for r in rows:
        for t in range(r["start"], r["end"]):
            topic[t] = r["topic"] or None
            sub[t] = r["subtopic"] or None
    return {"rows": rows, "topic": topic, "sub": sub}


# ---------------------------------------------------------------------------
# metrics
# ---------------------------------------------------------------------------

def per_second_agreement(a, b, merge=True, mask=None):
    idx = [t for t in range(len(a)) if (mask is None or mask[t])]
    same = sum(canon(a[t], merge) == canon(b[t], merge) for t in idx)
    return same / max(1, len(idx))


def confidence_hist(values):
    bins = [(0, .5), (.5, .7), (.7, .8), (.8, .9), (.9, 1.01)]
    return {f"{lo:.1f}-{min(hi, 1):.1f}": sum(lo <= v < hi for v in values) for lo, hi in bins}


def gt_metrics(run, gt, dur, merge=True):
    topic, sub = run_timeline(run, dur)
    staged, _ = run_timeline(run, dur, staged=True)
    taught = [canon(x, merge) is not None for x in gt["topic"]]
    off = [not x for x in taught]
    m = {
        "topic_accuracy_taught_seconds": per_second_agreement(topic, gt["topic"], merge, taught),
        "topic_accuracy_all_seconds": per_second_agreement(topic, gt["topic"], merge),
        "topic_accuracy_as_staged_main_range_only": per_second_agreement(staged, gt["topic"], merge, taught),
        "coverage_of_taught_seconds": sum(1 for t in range(dur) if taught[t] and topic[t]) / max(1, sum(taught)),
        "labelled_offtopic_seconds_given_a_topic": sum(1 for t in range(dur) if off[t] and topic[t]) / max(1, sum(off)),
    }
    subs_mask = [bool(s) for s in gt["sub"]]
    if any(subs_mask):
        m["subtopic_accuracy_where_labelled"] = sum(
            1 for t in range(dur) if subs_mask[t] and str(sub[t] or "").strip().lower() == gt["sub"][t].strip().lower()) / sum(subs_mask)
    gsegs, psegs = segments_of(gt["topic"], merge), segments_of(topic, merge)
    starts, ends, matched, missing = [], [], 0, []
    for g in gsegs:
        same = [p for p in psegs if p["topic"] == g["topic"]]
        best, iou = None, 0.0
        for p in same:
            ov = max(0, min(g["end"], p["end"]) - max(g["start"], p["start"]))
            u = max(g["end"], p["end"]) - min(g["start"], p["start"])
            if ov and ov / u > iou:
                best, iou = p, ov / u
        if best and iou >= 0.5:
            matched += 1
            starts.append(abs(best["start"] - g["start"]))
            ends.append(abs(best["end"] - g["end"]))
        else:
            missing.append({"topic": g["topic"], "start": g["start"], "end": g["end"], "best_iou": round(iou, 3)})
    wrong = []
    for p in psegs:
        ok = sum(1 for t in range(p["start"], p["end"]) if canon(gt["topic"][t], merge) == p["topic"])
        if ok < 0.5 * (p["end"] - p["start"]):
            wrong.append({"topic": p["topic"], "start": p["start"], "end": p["end"], "overlap_with_same_topic": ok})
    med = lambda v: sorted(v)[len(v) // 2] if v else None  # noqa: E731
    m.update({"gt_segments": len(gsegs), "pred_segments": len(psegs), "matched_segments_iou50": matched,
              "missing_segments": len(missing), "wrong_segments": len(wrong),
              "start_error_sec_median": med(starts), "end_error_sec_median": med(ends),
              "start_error_sec_mean": sum(starts) / len(starts) if starts else None,
              "end_error_sec_mean": sum(ends) / len(ends) if ends else None,
              "missing": missing, "wrong": wrong})
    # calibration: unit correct if its final topic equals the ground-truth majority topic over the unit
    units = load(f"runs/{run}/units.json")
    cal = defaultdict(lambda: [0, 0])
    unit_rows = []
    for u in units:
        span = [canon(gt["topic"][t], merge) for t in range(u["start"], min(u["end"], dur))]
        if not span:
            continue
        maj = Counter(span).most_common(1)[0][0]
        correct = canon(u["final_topic"], merge) == maj
        unit_rows.append({"unit": u["unit"], "correct": correct, "decider": u["decider"],
                          "jev_conf": (u.get("jev") or {}).get("confidence"), "score": u.get("score")})
        c = (u.get("jev") or {}).get("confidence")
        if c is not None:
            b = "high (>=0.8)" if c >= 0.8 else ("mid (0.5-0.8)" if c >= 0.5 else "low (<0.5)")
            cal[b][0] += correct
            cal[b][1] += 1
    m["unit_accuracy"] = sum(r["correct"] for r in unit_rows) / max(1, len(unit_rows))
    m["unit_accuracy_by_decider"] = {d: f"{sum(r['correct'] for r in unit_rows if r['decider'] == d)}/{sum(1 for r in unit_rows if r['decider'] == d)}"
                                     for d in sorted({r["decider"] or "none" for r in unit_rows})}
    m["jev_calibration"] = {b: f"{v[0]}/{v[1]} correct" for b, v in sorted(cal.items())}
    return m


def decision_cost(run):
    """Cost of only the step under test: Muse 'adjudicate' calls (B, B2) or the Jev decision calls (J1-J3)."""
    c = load(f"runs/{run}/calls.json")
    muse = sum(x["in"] / 1e6 * PRICES["muse"][0] + x["out"] / 1e6 * PRICES["muse"][1] for x in c["muse"] if x["stage"] == "adjudicate")
    jev = sum(x["in"] / 1e6 * PRICES["jev"][0] for x in c["jev"])
    return muse + jev


def label_free(dur):
    out = {"runs": {}, "disagreement_vs_B": {}, "unit_disagreement_vs_B": {}, "jev_confidence": {}}
    ledger = json.load(open(os.path.join(OUT, "ledger.json"), encoding="utf-8"))
    by_run = defaultdict(lambda: {"usd": 0.0, "muse_usd": 0.0, "jev_usd": 0.0, "embed_usd": 0.0})
    for e in ledger:
        r = by_run[e["run"] or "?"]
        r["usd"] += e["usd"]
        r[f"{e['kind']}_usd"] += e["usd"]
    out["spend_by_stage_group"] = {k: {x: round(y, 5) for x, y in v.items()} for k, v in by_run.items()}
    out["spend_total_usd"] = round(sum(e["usd"] for e in ledger), 5)
    tb, _ = run_timeline("B", dur)
    ub = {u["unit"]: u for u in load("runs/B/units.json")}
    for r in RUNS:
        s = load(f"runs/{r}/summary.json")
        t, _ = run_timeline(r, dur)
        out["runs"][r] = {**{k: s[k] for k in ("seconds_total", "seconds_by_stage", "muse_calls", "muse_in", "muse_out",
                                              "jev_calls", "jev_questions", "jev_in", "deciders", "rows", "proposals")},
                          "boundaries": s.get("boundaries"),
                          "usd": round(s["muse_in"] / 1e6 * PRICES["muse"][0] + s["muse_out"] / 1e6 * PRICES["muse"][1]
                                       + s["jev_in"] / 1e6 * PRICES["jev"][0], 5),
                          "decision_usd": round(decision_cost(r), 5),
                          "video_seconds_with_a_topic": round(sum(1 for x in t if x) / dur, 3),
                          "topic_segments": len(segments_of(t))}
        if r != "B":
            out["disagreement_vs_B"][r] = {"raw": round(1 - per_second_agreement(t, tb, merge=False), 3),
                                           "merge_aware": round(1 - per_second_agreement(t, tb, merge=True), 3)}
            ur = load(f"runs/{r}/units.json")
            diff = [u for u in ur if (u["final_subtopic"] or None) != (ub[u["unit"]]["final_subtopic"] or None)]
            out["unit_disagreement_vs_B"][r] = {"units": len(diff), "of": len(ur),
                                                "examples": [{"unit": u["unit"], "time": f"{u['start_hms']}-{u['end_hms']}",
                                                              "summary": u["summary"][:140],
                                                              "B": ub[u["unit"]]["final_subtopic"], "B_by": ub[u["unit"]]["decider"],
                                                              r: u["final_subtopic"], f"{r}_by": u["decider"],
                                                              "jev_conf": (u.get("jev") or {}).get("confidence")} for u in diff]}
        confs = [u["jev"]["confidence"] for u in load(f"runs/{r}/units.json") if u.get("jev")]
        if confs:
            out["jev_confidence"][r] = {"n": len(confs), "hist": confidence_hist(confs),
                                        "median": sorted(confs)[len(confs) // 2]}
    bm = load("runs/J3/calls.json").get("boundary_moves") or []
    out["jev_confidence"]["J3_boundaries"] = {"n": len(bm), "hist": confidence_hist([m["confidence"] for m in bm])}
    gate = load("gate.json")
    out["gate"] = {"synthetic_hindi": f"{gate['synthetic']['hindi']['correct']}/12",
                   "synthetic_english": f"{gate['synthetic']['english']['correct']}/12",
                   "real_units_english_vs_hindi_agreement": round(gate["real"]["agreement"], 3)}
    return out


def fmt(res):
    L = ["<!-- SCORES:START (written by score.py; do not edit by hand) -->", "",
         f"_Scored {time.strftime('%Y-%m-%d %H:%M')}. Ground truth: "
         + ("**present**" if res.get("ground_truth") else "**not filled yet: accuracy numbers are withheld**") + "._", ""]
    lf = res["label_free"]
    L += ["#### Calls, cost, time per run [VERIFIED: out/ledger.json, out/runs/*/summary.json]", "",
          "| Run | What decides | Muse calls (in/out tok) | Jev calls (questions, in tok) | Decision-stage time | Decision-stage cost | Whole run (after shared prep) | Cost of the run (Muse+Jev) | Video seconds with a topic | Topic segments |",
          "|---|---|---|---|---|---|---|---|---|---|"]
    what = {"B": "embeddings + Muse adjudicator", "B2": "same as B (repeat)", "J1": "embeddings + Jev adjudicator",
            "J2": "Jev over all 22 subtopics", "J3": "B + Jev boundary refinement"}
    for r, v in lf["runs"].items():
        st = v["seconds_by_stage"]
        dec = st.get("decide", st.get("boundary", 0))
        L.append(f"| {r} | {what[r]} | {v['muse_calls']} ({v['muse_in']:,}/{v['muse_out']:,}) | {v['jev_calls']} ({v['jev_questions']}, {v['jev_in']:,}) | "
                 f"{dec:.1f} s | ${v['decision_usd']:.5f} | {v['seconds_total']:.1f} s | ${v['usd']:.4f} | {v['video_seconds_with_a_topic']:.0%} | {v['topic_segments']} |")
    L += ["", f"Total spent so far, every paid call in out/ledger.json (shared prep, gate, runs, and two discarded attempts): **${lf['spend_total_usd']:.4f}**. "
          "Embeddings are under $0.0001 per run and are left out of the per-run columns.", "",
          "#### How much each run disagrees with the baseline B (per second of video; no ground truth needed)", "",
          "| Run | Raw topic names | Merge-aware | Units whose subtopic differs from B |", "|---|---|---|---|"]
    for r, v in lf["disagreement_vs_B"].items():
        u = lf["unit_disagreement_vs_B"][r]
        L.append(f"| {r} | {v['raw']:.1%} | {v['merge_aware']:.1%} | {u['units']} / {u['of']} |")
    L += ["", "B2 is the same pipeline run again, so its row is Muse's own run-to-run noise.", "",
          "#### Jev confidence distribution", "", "| Run | n | <0.5 | 0.5-0.7 | 0.7-0.8 | 0.8-0.9 | >=0.9 |", "|---|---|---|---|---|---|---|"]
    for r, v in lf["jev_confidence"].items():
        h = list(v["hist"].values())
        L.append(f"| {r} | {v['n']} | " + " | ".join(str(x) for x in h) + " |")
    if res.get("ground_truth"):
        for mode in ("merge_aware", "raw"):
            L += ["", f"#### Accuracy against your ground truth ({mode.replace('_', '-')} topic names) [VERIFIED once CSV exists]", "",
                  "| Run | Topic acc. (taught s) | Topic acc. (all s) | As staged (main range only) | Coverage | Off-topic given a topic | Subtopic acc. | Unit acc. | Matched / GT segs | Missing | Wrong | Start err median (s) | End err median (s) |",
                  "|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
            for r, m in res["ground_truth"][mode].items():
                sa = m.get("subtopic_accuracy_where_labelled")
                L.append(f"| {r} | {m['topic_accuracy_taught_seconds']:.1%} | {m['topic_accuracy_all_seconds']:.1%} | {m['topic_accuracy_as_staged_main_range_only']:.1%} | "
                         f"{m['coverage_of_taught_seconds']:.1%} | {m['labelled_offtopic_seconds_given_a_topic']:.1%} | {'' if sa is None else f'{sa:.1%}'} | "
                         f"{m['unit_accuracy']:.1%} | {m['matched_segments_iou50']}/{m['gt_segments']} | {m['missing_segments']} | {m['wrong_segments']} | "
                         f"{m['start_error_sec_median']} | {m['end_error_sec_median']} |")
            L += ["", "Jev confidence vs correctness (units):", ""]
            for r, m in res["ground_truth"][mode].items():
                if m["jev_calibration"]:
                    L.append(f"- {r}: " + "; ".join(f"{k}: {v}" for k, v in m["jev_calibration"].items()))
            L += ["", "Unit accuracy by decider:", ""]
            for r, m in res["ground_truth"][mode].items():
                L.append(f"- {r}: " + "; ".join(f"{k}: {v}" for k, v in m["unit_accuracy_by_decider"].items()))
    L += ["", "<!-- SCORES:END -->"]
    return "\n".join(L)


def score_once():
    meta = load("snapshot/meta.json")
    dur = meta["duration_sec"]
    res = {"label_free": label_free(dur)}
    gt = load_gt(dur)
    if gt:
        res["ground_truth"] = {mode: {r: gt_metrics(r, gt, dur, merge=(mode == "merge_aware")) for r in RUNS}
                               for mode in ("merge_aware", "raw")}
    json.dump(res, open(os.path.join(OUT, "scores.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    block = fmt(res)
    if os.path.exists(REPORT):
        text = open(REPORT, encoding="utf-8").read()
        new = re.sub(r"<!-- SCORES:START.*?<!-- SCORES:END -->", lambda _: block, text, flags=re.S)
        open(REPORT, "w", encoding="utf-8").write(new)
    print(block)
    return bool(gt)


def main():
    if "--watch" not in sys.argv:
        score_once()
        return
    last = None
    print(f"watching {GT_PATH} (Ctrl+C to stop)")
    while True:
        m = os.path.getmtime(GT_PATH) if os.path.exists(GT_PATH) else None
        if m and m != last:
            last = m
            if score_once():
                print(f"scored with ground truth at {time.strftime('%H:%M:%S')}")
        time.sleep(15)


if __name__ == "__main__":
    main()
