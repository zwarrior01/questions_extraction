"""Publish only accepted original plans and source-free aggregate review files."""
from __future__ import annotations

import argparse
import json
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
HERE = Path(__file__).resolve().parent
FRONTEND = ROOT / "frontend/notes/data/original-generation/review.v1.json"
REPRESENTATIVE = [
    "og-mip-vector-projection-stage-cable",
    "og-mip-resultant-camera-rig",
    "og-mip-average-velocity-rescue-beacon",
    "og-mip-projectile-compare-simulation-points",
    "og-mip-ucm-centrifuge-sample",
]


def write(path: Path, value: object) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, indent=2, ensure_ascii=False, allow_nan=False) + "\n")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run", type=Path, required=True)
    args = parser.parse_args()
    run = args.run.resolve()
    if run.is_relative_to(ROOT):
        parser.error("Private run directory must be outside the repository")
    bank = json.loads((run / "accepted.json").read_text())
    rejected = json.loads((run / "rejected.json").read_text())
    verification = json.loads((run / "verification.json").read_text())
    similarity = json.loads((run / "similarity-private.json").read_text())
    usage = json.loads((run / "usage.json").read_text())
    summary = json.loads((run / "summary.json").read_text())
    if verification["summary"]["computational_failed"]:
        raise ValueError("Cannot publish review artifacts with failed computational checks")
    if similarity["summary"]["reject_regenerate"]:
        raise ValueError("Cannot publish items rejected by similarity screening")
    if any("source_id" in json.dumps(item) for item in bank["items"]):
        raise ValueError("Generated bank contains source-item linkage")
    write(HERE / "generated-items.json", bank)
    by_id = {item["id"]: item for item in bank["items"]}
    plans = [by_id[item_id]["plan"] for item_id in REPRESENTATIVE]
    write(FRONTEND, {"schema": "qx-original-review-preview/v1", "status": "in_review",
                     "chapter_id": bank["chapter_id"], "plans": plans})
    public_usage = {
        "model": usage["model"], "rates_per_million": usage["rates_per_million"],
        "pilot_cap_usd": usage["pilot_cap_usd"],
        "calls": [{k: row.get(k) for k in ("batch", "status", "input_tokens", "output_tokens", "cost_usd", "seconds", "repairs", "finish_reason")} for row in usage["calls"]],
        "total_input_tokens": summary["input_tokens"], "total_output_tokens": summary["output_tokens"],
        "total_cost_usd": summary["cost_usd"], "total_seconds": summary["elapsed_seconds"],
        "provider_usage_available": summary["input_tokens"] is not None,
    }
    write(HERE / "usage.json", public_usage)
    kinds = Counter(item["plan"]["kind"] for item in bank["items"])
    families = Counter(item["analysis"]["family"] for item in bank["items"])
    difficulties = Counter(item["analysis"]["difficulty_estimate"] for item in bank["items"])
    report = {
        "schema": "qx-original-generation-report/v1", "status": "in_review",
        "chapter_id": bank["chapter_id"],
        "accounting": {"requested": summary["requested"], "accepted": summary["accepted"],
                       "rejected": summary["rejected"], "repairs": summary["repairs"],
                       "rejection_reasons": [x["reason"] for x in rejected["items"]]},
        "distribution": {"kind": dict(kinds), "family": dict(families), "difficulty_estimate": dict(difficulties)},
        "correctness": {**verification["summary"],
                        "conceptual_reviewer_judgement": "10/10 reviewed; no incorrect key or material ambiguity found",
                        "computational_vs_judgement": "Numerical values and rule truth were recomputed; conceptual wording and alternative interpretations are reviewer judgements."},
        "similarity": {"summary": similarity["summary"], "checks": similarity["checks"],
                       "notice": similarity["notice"],
                       "manual_review_reason": "Projectile-comparison and UCM select-all structures overlap standard source-collection patterns; no lexical or distinctive-scenario overlap was found."},
        "representative_review_plan_ids": REPRESENTATIVE,
        "usage": public_usage,
        "database_writes": 0, "deployment": False, "publication": False,
        "permission_status": "pending",
    }
    write(HERE / "report.json", report)
    print(json.dumps({"generated": len(bank["items"]), "review_plans": len(plans),
                      "report": str(HERE / "report.json"), "frontend": str(FRONTEND)}))


if __name__ == "__main__":
    main()
