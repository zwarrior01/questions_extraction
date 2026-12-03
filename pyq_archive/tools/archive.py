#!/usr/bin/env python3
"""Offline PYQ archive validator and reporter. No network, database, or Git mutations."""
import argparse
import csv
import json
import pathlib
import re
import sys
from collections import Counter, defaultdict

ROOT = pathlib.Path(__file__).resolve().parents[1]
EXAMS = ("neet-ug", "jee-main", "jee-advanced")
ROLES = {"question_paper", "final_answer_key", "final_answer_key_annotated"}
LINKS = {"candidate_pdf_unchecked", "direct_url_missing", "landing_page_unresolved",
         "excluded_not_pyq", "pdf_link_verified", "link_broken"}

def manifests(root=ROOT):
    for exam in EXAMS:
        for path in sorted((root / "exams" / exam).glob("*/sources.json")):
            yield path, json.loads(path.read_text(encoding="utf-8"))

def records(root=ROOT):
    for _, manifest in manifests(root):
        for source in manifest["sources"]:
            yield manifest["exam"], manifest["year"], source

def check(root=ROOT):
    errors = []
    found = set()
    counts = Counter()
    for path, manifest in manifests(root):
        components = path.relative_to(root / "exams").parts
        exam, year = components[0], components[1]
        if manifest.get("schema_version") != 1 or manifest.get("exam") != exam or str(manifest.get("year")) != year:
            errors.append(str(path) + ": exam/year/schema mismatch")
        if manifest.get("coverage") not in ("incomplete", "reviewed_complete"):
            errors.append(str(path) + ": invalid coverage status")
        if manifest.get("question_count") is not None:
            if type(manifest["question_count"]) is not int or manifest["question_count"] < 0:
                errors.append(str(path) + ": invalid question count")
        for rec in manifest.get("sources", []):
            ident = rec.get("id", "")
            if not isinstance(ident, str) or not re.fullmatch(r"[a-z0-9-]+", ident) or ident in found:
                errors.append(str(path) + ": invalid/duplicate source ID " + str(ident))
            found.add(ident)
            origin, role, status = rec.get("origin"), rec.get("role"), rec.get("link_status")
            if origin not in ("exam_authority", "education_provider") or status not in LINKS:
                errors.append(str(ident) + ": invalid origin or link status")
            if origin == "exam_authority" and role not in ROLES:
                errors.append(str(ident) + ": unknown authority document role")
            if origin == "education_provider" and rec.get("document_url") is not None:
                errors.append(str(ident) + ": provider landing page treated as PDF")
            if status == "candidate_pdf_unchecked" and not rec.get("document_url"):
                errors.append(str(ident) + ": candidate PDF needs document URL")
            if status == "direct_url_missing" and rec.get("document_url"):
                errors.append(str(ident) + ": unexpectedly present direct PDF URL")
            for k in ("document_url", "index_url"):
                url = rec.get(k)
                if url is not None and (not isinstance(url, str) or not url.startswith("https://")):
                    errors.append(str(ident) + ": non-HTTPS URL")
            qa = rec.get("qa", {})
            if qa.get("downloaded") and (not qa.get("sha256") or not qa.get("pdf_checked")):
                errors.append(str(ident) + ": downloaded without SHA and PDF QA")
            if qa.get("questions_extracted") is not None and not qa.get("pdf_checked"):
                errors.append(str(ident) + ": extracted count without PDF QA")
            prov = rec.get("provenance", {})
            if prov.get("file") not in ("SOURCES.csv", "SECONDARY_SOURCES.csv") or not isinstance(prov.get("row"), int):
                errors.append(str(ident) + ": provenance missing")
            counts[origin] += 1
    if not found:
        errors.append("No sources found")
    return errors, counts, len(found)

def statistics(root=ROOT):
    counts = Counter()
    by_exam = defaultdict(Counter)
    for exam, year, rec in records(root):
        origin = rec["origin"]
        counts["records"] += 1
        counts[origin] += 1
        by_exam[exam][origin] += 1
        if origin == "exam_authority":
            if rec["document_url"]:
                counts["authority_pdf_candidate_urls"] += 1
                if rec["role"] == "question_paper":
                    counts["authority_paper_url_entries"] += 1
                else:
                    counts["authority_key_url_entries"] += 1
            else:
                counts["authority_missing_pdf_urls"] += 1
        else:
            counts["provider_year_leads"] += 1
        if rec["qa"]["downloaded"]:
            counts["pdfs_downloaded"] += 1
        if rec["qa"]["questions_extracted"] is not None:
            counts["source_records_with_extracted_question_count"] += 1
    return counts, by_exam

def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("validate")
    commands.add_parser("stats")
    nxt = commands.add_parser("next")
    nxt.add_argument("--exam", choices=EXAMS)
    nxt.add_argument("--year", type=int)
    nxt.add_argument("--limit", type=int, default=40)
    ex = commands.add_parser("export")
    ex.add_argument("--output", required=True)
    args = parser.parse_args(argv)
    if args.command == "validate":
        errors, totals, n = check()
        if errors:
            for e in errors:
                print("ERROR:", e, file=sys.stderr)
            return 1
        print("OK:", n, "unique source records,", dict(totals))
        return 0
    if args.command == "stats":
        total, by_exam = statistics()
        print(json.dumps({"totals": dict(total), "by_exam": {k: dict(v) for k, v in by_exam.items()},
                          "year_manifests": len(list(manifests()))}, indent=2))
        return 0
    if args.command == "next":
        pending = [(exam, year, rec) for exam, year, rec in records()
                   if rec["link_status"] in ("candidate_pdf_unchecked", "direct_url_missing", "landing_page_unresolved")
                   and (not args.exam or args.exam == exam)
                   and (not args.year or args.year == year)]
        pending.sort(key=lambda row: (row[0], -row[1], row[2]["origin"] != "exam_authority", row[2]["id"]))
        for exam, year, rec in pending[:max(0, args.limit)]:
            print(exam, year, rec["link_status"], rec["id"], rec["document_url"] or rec["index_url"])
        print("Pending:", len(pending))
        return 0
    if args.command == "export":
        output = pathlib.Path(args.output)
        if output.exists():
            print("Refusing to replace existing file", file=sys.stderr)
            return 1
        keys = ("id", "exam", "year", "provider", "origin", "role", "document_url", "index_url", "link_status",
                "date", "session", "shift", "paper", "language", "booklet", "source_csv", "source_row")
        output.parent.mkdir(parents=True, exist_ok=True)
        with output.open("w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=keys)
            writer.writeheader()
            for exam, year, rec in records():
                row = {k: rec.get(k) for k in keys}
                row.update({"exam": exam, "year": year,
                            "source_csv": rec["provenance"]["file"], "source_row": rec["provenance"]["row"]})
                for k in ("date", "session", "shift", "paper", "language", "booklet"):
                    row[k] = rec["identity"][k]
                writer.writerow(row)
        print("Exported", sum(1 for _ in records()), "source leads to", output)
        return 0
    return 2

if __name__ == "__main__":
    raise SystemExit(main())
