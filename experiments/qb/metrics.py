"""Question-bank pilot measures, from exported browser records and the review and authoring logs (stdlib only).

    python3 experiments/qb/metrics.py qb-pilot-attempts.json [more exports ...]
    python3 experiments/qb/metrics.py --json qb-pilot-attempts.json

Inputs: one or more files exported from qb-pilot.html ("Export attempts"), plus experiments/qb/review_log.json and
experiments/qb/authoring_log.json. Unlike quantities are reported apart and never added together:
  authoring        model tokens and human minutes spent writing each template (authoring_log.json)
  runtime          model calls and tokens per attempt (from the records; 0 in this pilot, which calls no model)
  review           human review minutes and decisions (review_log.json)
  content checks   automatic and independent-reference results (from the pools)
  learning         guided outcomes, hint dependence, close-not-exact answers (practice tolerance, own line), fresh-question
                   first-attempt success (separately from assisted
                   completion), and fresh-question success after each kind of guided attempt
  mistake coverage wrong entries that matched a recognised mistake vs entries nothing recognised (where a model might
                   help later)
These are descriptive counts from a small local pilot. They do not show mastery, exam readiness or a causal effect.
"""
import json
import statistics
import sys
from collections import Counter, defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
POOLS = HERE.parents[1] / "frontend" / "notes" / "data" / "qb" / "instances"


def load(paths):
    recs = {}
    for p in paths:
        for r in json.loads(Path(p).read_text(encoding="utf-8")).get("records", []):
            recs[r["record_id"]] = r          # the same record exported twice counts once
    return list(recs.values())


def rate(k, n):
    return {"count": k, "of": n, "share": round(k / n, 3) if n else None}


def report(records):
    out = {}
    # authoring: per template, model tokens and human minutes in their own fields
    auth = json.loads((HERE / "authoring_log.json").read_text(encoding="utf-8"))
    out["authoring"] = auth["entries"]
    # runtime: per attempt
    calls = [r.get("llm_calls", 0) for r in records]
    toks = [r.get("llm_tokens", 0) for r in records]
    out["runtime"] = {"attempts": len(records), "model_calls_total": sum(calls), "model_tokens_total": sum(toks),
                      "model_tokens_per_attempt_mean": round(statistics.mean(toks), 2) if toks else None}
    # review: minutes and decisions
    rev = json.loads((HERE / "review_log.json").read_text(encoding="utf-8"))
    done = [e for e in rev["instances"] if e.get("decision")]
    out["review"] = {"instances_reviewed": len(done), "instances_total": len(rev["instances"]),
                     "decisions": dict(Counter(e["decision"] for e in done)),
                     "minutes_total": sum(e.get("minutes") or 0 for e in done) if done else None,
                     "minutes_per_reviewed_instance": round(sum(e.get("minutes") or 0 for e in done) / len(done), 1) if done else None}
    # content checks, from the pools
    checks = {}
    for f in sorted(POOLS.glob("phys11.*.json")):
        pool = json.loads(f.read_text(encoding="utf-8"))
        insts = pool["instances"]
        checks[f"{pool['template_id']}@{pool['template_version']}"] = {
            "instances": len(insts), "all_checks_pass": sum(all(c["ok"] for c in i["checks"]) for i in insts),
            "seeds_rejected_by_checks": pool["rejected_seeds"], "hand_cases_agree": all(h["ok"] for h in pool["hand_reference_cases"])}
    out["content_checks"] = checks
    # learning
    guided = [r for r in records if r["kind"] == "guided" and r["status"] == "completed"]
    check = [r for r in records if r["kind"] == "check"]
    attempted = [r for r in check if r.get("first_attempt_correct") is not None]
    parts = [p for r in guided for p in r["parts"].values()]
    out["guided"] = {"completed": len(guided), "outcomes": dict(Counter(r["outcome"] for r in guided)),
                     "hints_per_part_mean": round(statistics.mean(p.get("hints", 0) for p in parts), 2) if parts else None,
                     "parts_with_worked_step": rate(sum(1 for p in parts if p.get("worked")), len(parts)),
                     "parts_right_first_try": rate(sum(1 for p in parts if p.get("first_try") is True), len(parts)),
                     # practice tolerance: close answers are counted on their own, beside help use, never as correct
                     "parts_close_not_exact": rate(sum(1 for p in parts if p.get("close")), len(parts)),
                     "close_reasons": dict(Counter(p.get("close_reason") for p in parts if p.get("close"))),
                     "exact_independent_success": rate(sum(1 for r in guided if r.get("exact_independent_success")), len(guided))}
    out["fresh_checks"] = {
        "started": len(check), "completed": sum(1 for r in check if r["status"] == "completed"),
        "first_attempt_success": rate(sum(1 for r in attempted if r["first_attempt_correct"]), len(attempted)),
        "help_before_any_attempt": sum(1 for r in check if r.get("first_attempt_correct") is None and r.get("help_requested")),
        "outcomes": dict(Counter(r["outcome"] for r in check if r.get("outcome"))),
    }
    by_id = {r["record_id"]: r for r in records}
    after = defaultdict(lambda: [0, 0])
    for r in attempted:
        g = by_id.get(r.get("from_record") or "")
        if g and g["kind"] == "guided":
            k = g.get("outcome") or "unfinished"
            after[k][1] += 1
            after[k][0] += 1 if r["first_attempt_correct"] else 0
    out["fresh_after_guided"] = {k: rate(v[0], v[1]) for k, v in after.items()}
    # by variant/skill
    by_var = defaultdict(lambda: [0, 0])
    for r in attempted:
        by_var[f"{r['template_id']}:{r['variant']}"][1] += 1
        by_var[f"{r['template_id']}:{r['variant']}"][0] += 1 if r["first_attempt_correct"] else 0
    out["fresh_first_attempt_by_variant"] = {k: rate(*v) for k, v in by_var.items()}
    # mistake coverage
    slips = sum(len(p.get("slips", [])) for r in records for p in r["parts"].values())
    unknown = sum(len(p.get("unrecognised", [])) for r in records for p in r["parts"].values())
    out["mistake_coverage"] = {"wrong_entries_matched_to_a_known_mistake": slips, "wrong_entries_not_recognised": unknown,
                               "recognised_share": round(slips / (slips + unknown), 3) if slips + unknown else None,
                               "most_common_slips": Counter(s for r in records for p in r["parts"].values() for s in p.get("slips", [])).most_common(8)}
    return out


if __name__ == "__main__":
    files = [a for a in sys.argv[1:] if not a.startswith("--")]
    rep = report(load(files) if files else [])
    if "--json" in sys.argv:
        print(json.dumps(rep, indent=1))
    else:
        for k, v in rep.items():
            print(f"\n## {k}\n{json.dumps(v, indent=1)}")
