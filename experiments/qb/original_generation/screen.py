"""Private similarity risk screen: generated plans against question-only sources.

Closest-source IDs and matched phrases are written only to the requested private
output. The checked-in report is produced separately without those details.
"""
from __future__ import annotations

import argparse
import json
import re
from difflib import SequenceMatcher
from pathlib import Path
from typing import Any

STOP = {"the", "a", "an", "of", "to", "in", "and", "or", "is", "are", "with", "at", "from", "for", "on", "its", "it", "that", "this", "which", "what", "then", "be"}


def norm(text: str, numbers: bool = False) -> str:
    text = text.lower().replace("\\text", " ")
    if numbers:
        text = re.sub(r"(?<![a-z])[-+]?\d+(?:\.\d+)?", " # ", text)
    return " ".join(re.findall(r"[a-z]+|#", text))


def grams(text: str, size: int = 5) -> set[str]:
    words = [x for x in norm(text).split() if x not in STOP]
    return {" ".join(words[k:k + size]) for k in range(max(0, len(words) - size + 1))}


def generated_text(item: dict[str, Any]) -> str:
    plan = item["plan"]
    options = plan.get("independent", {}).get("choices", []) if plan["kind"] == "numerical" else plan["steps"][0]["choices"]
    return " ".join([plan["question"].get("stem", ""), plan["question"].get("ask", ""), *options])


def source_text(item: dict[str, Any]) -> str:
    return " ".join([item.get("question_text", ""), *(item.get("options") or [])])


def screen(generated: dict[str, Any], source: dict[str, Any], decisions: dict[str, Any] | None = None) -> dict[str, Any]:
    manual = (decisions or {}).get("items", {})
    records = []
    for item in generated["items"]:
        mine = generated_text(item)
        best = None
        for original in source["questions"]:
            theirs = source_text(original)
            raw = SequenceMatcher(None, norm(mine), norm(theirs)).ratio()
            number_normalised = SequenceMatcher(None, norm(mine, True), norm(theirs, True)).ratio()
            shared = sorted(grams(mine) & grams(theirs), key=lambda x: (-len(x.split()), x))
            candidate = {"source_id": original["id"], "raw_ratio": round(raw, 4),
                         "number_normalised_ratio": round(number_normalised, 4),
                         "shared_distinctive_phrases": shared[:5]}
            if best is None or max(raw, number_normalised) > max(best["raw_ratio"], best["number_normalised_ratio"]):
                best = candidate
        exact = any(norm(mine) == norm(source_text(x)) for x in source["questions"])
        lexical_flag = exact or best["raw_ratio"] >= 0.72 or best["number_normalised_ratio"] >= 0.78 or bool(best["shared_distinctive_phrases"])
        decision = manual.get(item["id"])
        if decision:
            status = decision["status"]
            reasons = decision["reasons"]
            manual_review = "performed"
        else:
            status = "manual_review"
            reasons = (["lexical similarity threshold flagged"] if lexical_flag else []) + ["scenario, reasoning structure and option-pattern review pending"]
            manual_review = "pending"
        records.append({"generated_id": item["id"], "status": status, "reasons": reasons,
                        "exact_match": exact, "closest": best, "lexical_flag": lexical_flag,
                        "scenario_reasoning_option_review": manual_review})
    return {"schema": "qx-private-similarity-screen/v1", "notice": "Risk filter only; not proof of copyright clearance.",
            "checks": {"exact": "performed", "near_exact": "performed", "number_normalised": "performed",
                       "distinctive_phrases": "performed", "scenario_reasoning_option_pattern": "manual",
                       "semantic_embedding": "not_performed_no_existing_read_only_path_used"},
            "items": records,
            "summary": {key: sum(x["status"] == key for x in records) for key in ("pass", "manual_review", "reject_regenerate")}}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--generated", type=Path, required=True)
    parser.add_argument("--source", type=Path, required=True)
    parser.add_argument("--manual-decisions", type=Path)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    decisions = json.loads(args.manual_decisions.read_text()) if args.manual_decisions else None
    result = screen(json.loads(args.generated.read_text()), json.loads(args.source.read_text()), decisions)
    args.output.write_text(json.dumps(result, indent=2, ensure_ascii=False) + "\n")
    print(json.dumps(result["summary"]))


if __name__ == "__main__":
    main()
