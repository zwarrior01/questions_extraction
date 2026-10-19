#!/usr/bin/env python3
"""Inspect or locally download official PYQ source PDFs. Never writes to Git or database.

Usage:
  python pyq_archive/tools/download_sources.py --list
  python pyq_archive/tools/download_sources.py --download --exam jee-advanced --year 2026

Downloading is an explicit action for authorized internal use only.
"""
import argparse
import hashlib
import json
import pathlib
import sys
import urllib.parse
import urllib.request

ROOT = pathlib.Path(__file__).resolve().parents[1]
EXAMS = ("jee-advanced", "jee-main", "neet-ug")
ALLOWED_HOSTS = ("jeeadv.ac.in", "www.jeeadv.ac.in", "cdnbbsr.s3waas.gov.in")
MAX_BYTES = 100 * 1024 * 1024

def iter_sources(exam_filter=None, year_filter=None):
    for exam in EXAMS:
        if exam_filter and exam != exam_filter:
            continue
        for file in sorted((ROOT / exam).glob("*.json")):
            item = json.loads(file.read_text(encoding="utf-8"))
            if year_filter and item["year"] != year_filter:
                continue
            for entry in item["sources"]:
                if entry.get("url"):
                    yield exam, item["year"], entry

def download_one(exam, year, entry):
    url = entry["url"]
    parsed = urllib.parse.urlparse(url)
    if parsed.scheme != "https" or parsed.hostname not in ALLOWED_HOSTS:
        raise ValueError("Non-official/non-HTTPS source refused")
    code = entry["code"]
    if not code or not all(c.isalnum() or c in "-_" for c in code):
        raise ValueError("Unsafe code in manifest")
    destination = ROOT / "pdfs" / exam / str(year) / (code + ".pdf")
    destination.parent.mkdir(parents=True, exist_ok=True)
    if destination.exists():
        print("SKIP already exists:", destination)
        return
    req = urllib.request.Request(url, headers={"User-Agent": "SadhanaPath-PYQ-Research/1.0"})
    temp = destination.with_suffix(".pdf.partial")
    digest = hashlib.sha256()
    total = 0
    try:
        with urllib.request.urlopen(req, timeout=30) as response, temp.open("wb") as out:
            redirected = urllib.parse.urlparse(response.geturl())
            if redirected.scheme != "https" or redirected.hostname not in ALLOWED_HOSTS:
                raise RuntimeError("Unexpected redirect host")
            first = response.read(5)
            if first != b"%PDF-":
                raise ValueError("Response is not a PDF")
            out.write(first)
            digest.update(first)
            total += len(first)
            while chunk := response.read(1024 * 1024):
                total += len(chunk)
                if total > MAX_BYTES:
                    raise ValueError("PDF too large")
                out.write(chunk)
                digest.update(chunk)
        temp.rename(destination)
        print(f"SAVED {destination} bytes={total} sha256={digest.hexdigest()}")
    finally:
        temp.unlink(missing_ok=True)

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--list", action="store_true", help="List links; no download")
    parser.add_argument("--download", action="store_true", help="Explicitly download PDFs for authorized local review")
    parser.add_argument("--exam", choices=EXAMS)
    parser.add_argument("--year", type=int)
    args = parser.parse_args()
    if not (args.download or args.list):
        parser.error("Pass --list or --download")
    sources = list(iter_sources(args.exam, args.year))
    for exam, year, item in sources:
        if args.download:
            try:
                download_one(exam, year, item)
            except Exception as error:
                print(f"ERROR: {exam}/{year}/{item['code']}: {error}", file=sys.stderr)
        else:
            print(f"{exam}/{year} {item['kind']} {item['code']} {item['url']}")
    print(f"Indexed {len(sources)} direct PDF links")

if __name__ == "__main__":
    main()
