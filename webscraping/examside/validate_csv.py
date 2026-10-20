#!/usr/bin/env python3
"""Audit an ExamSIDE CSV without using the network or any APIs."""
import argparse
from collections import Counter
import csv
import json
from pathlib import Path
import sys

# Real rendered SVG explanations can legitimately exceed csv's 128 KiB default.
csv.field_size_limit(sys.maxsize)


def audit(path):
    problems = []
    exams, answers, flags = Counter(), Counter(), Counter()
    languages, question_types = Counter(), Counter()
    missing_explanations = image_rows = 0
    ids = set()
    count = 0
    with path.open(encoding="utf-8-sig", newline="") as file:
        reader = csv.DictReader(file)
        required = {"record_id", "exam", "paper", "question_text", "question_html", "options_json", "answer_json", "answer_status", "source_urls_json", "quality_flags_json", "image_urls_json", "question_type"}
        missing = required - set(reader.fieldnames or [])
        if missing:
            return {"valid": False, "rows": 0, "errors": ["Missing columns: " + ", ".join(sorted(missing))]}
        for number, row in enumerate(reader, 2):
            count += 1
            prefix = f"CSV row {number}: "
            if None in row or any(v is None for v in row.values()):
                problems.append(prefix + "wrong column count")
                continue
            if not row["record_id"] or row["record_id"] in ids:
                problems.append(prefix + "missing/duplicate record_id")
            ids.add(row["record_id"])
            exams[row["exam"]] += 1
            answers[row["answer_status"]] += 1
            languages[row.get('language', '')] += 1
            question_types[row['question_type']] += 1
            if row.get('explanation_text', '').strip().lower() in ('', 'currently no explanation available'):
                missing_explanations += 1
            decoded = {}
            for field in row:
                if field.endswith("_json"):
                    try:
                        decoded[field] = json.loads(row[field])
                    except (json.JSONDecodeError, TypeError):
                        problems.append(prefix + "invalid JSON in " + field)
            options = decoded.get("options_json")
            if decoded.get('image_urls_json'):
                image_rows += 1
            quality = decoded.get("quality_flags_json")
            if isinstance(quality, list) and all(isinstance(f, str) for f in quality):
                flags.update(quality)
            else:
                problems.append(prefix + "quality_flags_json must be a list of strings")
            if not isinstance(options, list) or any(not isinstance(o, dict) or not {"label", "text", "html"} <= o.keys() for o in options):
                problems.append(prefix + "invalid options structure")
                continue
            labels = [o["label"] for o in options]
            if len(labels) != len(set(labels)):
                problems.append(prefix + "duplicate option labels")
            if not row["question_text"] and not row["question_html"]:
                problems.append(prefix + "empty question")
            if "MCQ" in row["question_type"].upper() and len(options) < 2:
                problems.append(prefix + "MCQ has fewer than two options")
            key = decoded.get("answer_json")
            if row["answer_status"] == "explicit" and key is None:
                problems.append(prefix + "explicit answer is null")
            if isinstance(key, list) and any(label not in labels for label in key):
                problems.append(prefix + "answer label missing from options")
            if not decoded.get("source_urls_json"):
                problems.append(prefix + "missing source provenance")
    if count == 0:
        problems.append("CSV contains zero questions; extraction has not succeeded")
    return {"valid": not problems, "rows": count, "exam_counts": dict(exams),
            "language_counts": dict(languages), "question_type_counts": dict(question_types),
            "missing_source_explanations": missing_explanations, "rows_with_image_urls": image_rows,
            "answer_status_counts": dict(answers), "quality_flags": dict(flags),
            "errors": problems}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv", nargs="?", type=Path, default=Path(__file__).resolve().parents[2] / "data/examside_questions.csv")
    parser.add_argument("--strict", action="store_true", help="Also fail on unresolved answers or missing metadata")
    parser.add_argument("--report", type=Path)
    args = parser.parse_args()
    try:
        report = audit(args.csv)
    except (OSError, UnicodeError, csv.Error) as exc:
        report = {"valid": False, "rows": 0, "errors": [str(exc)]}
    result = json.dumps(report, indent=2, ensure_ascii=False) + "\n"
    print(result, end="")
    if args.report:
        args.report.parent.mkdir(parents=True, exist_ok=True)
        args.report.write_text(result, encoding="utf-8")
    strict_failure = args.strict and (report.get("quality_flags") or any(k != "explicit" for k in report.get("answer_status_counts", {})))
    return 0 if report["valid"] and not strict_failure else 2


if __name__ == "__main__":
    sys.exit(main())
