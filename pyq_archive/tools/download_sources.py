#!/usr/bin/env python3
"""Optional local-only download helper. Never writes Supabase or Git."""
import argparse
import hashlib
import json
import pathlib
import sys
import urllib.parse
import urllib.request
from archive import records, EXAMS, ROOT

ALLOWED_HOSTS = {"jeeadv.ac.in", "www.jeeadv.ac.in", "cdnbbsr.s3waas.gov.in"}
MAX_BYTES = 100 * 1024 * 1024

def allowed(url):
    parsed = urllib.parse.urlparse(url)
    return parsed.scheme == "https" and parsed.hostname in ALLOWED_HOSTS

def download(exam, year, rec):
    url = rec["document_url"]
    if not allowed(url):
        raise ValueError("non-HTTPS or non-authority host")
    name = rec["id"]
    if not name or not all(ch.isalnum() or ch in "-_" for ch in name):
        raise ValueError("unsafe source ID")
    path = ROOT / "pdfs" / exam / str(year) / (name + ".pdf")
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.exists():
        print("SKIP existing", path)
        return
    tmp = path.with_suffix(".pdf.part")
    sha = hashlib.sha256()
    size = 0
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "SadhanaPath-PYQ-Research/1.0"})
        with urllib.request.urlopen(req, timeout=40) as response, tmp.open("wb") as f:
            if not allowed(response.geturl()):
                raise ValueError("unsafe redirect")
            header = response.read(5)
            if header != b"%PDF-":
                raise ValueError("response not a PDF")
            f.write(header)
            sha.update(header)
            size += 5
            while True:
                data = response.read(1024 * 1024)
                if not data:
                    break
                size += len(data)
                if size > MAX_BYTES:
                    raise ValueError("PDF too large")
                f.write(data)
                sha.update(data)
        tmp.replace(path)
        path.with_suffix(".receipt.json").write_text(
            json.dumps({"source_id": name, "source_url": url, "size": size, "sha256": sha.hexdigest(),
                        "pdf_checked": False}, indent=2) + "\n", encoding="utf-8")
        print("SAVED", path, size, sha.hexdigest())
    finally:
        tmp.unlink(missing_ok=True)

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--list", action="store_true")
    p.add_argument("--download", action="store_true")
    p.add_argument("--confirm-authorized-use", action="store_true")
    p.add_argument("--exam", choices=EXAMS)
    p.add_argument("--year", type=int)
    args = p.parse_args()
    if not args.list and not args.download:
        p.error("Use --list, or --download after permission review")
    if args.download and not args.confirm_authorized_use:
        p.error("--download requires --confirm-authorized-use")
    candidates = [(ex, year, rec) for ex, year, rec in records()
                  if rec["origin"] == "exam_authority" and rec["document_url"]
                  and (not args.exam or args.exam == ex) and (not args.year or args.year == year)]
    failed = 0
    for ex, year, rec in candidates:
        if args.download:
            try:
                download(ex, year, rec)
            except Exception as err:
                failed += 1
                print("ERROR", rec["id"], err, file=sys.stderr)
        else:
            print(ex, year, rec["role"], rec["id"], rec["document_url"])
    print("Candidates", len(candidates), "failed", failed)
    return int(bool(failed))

if __name__ == "__main__":
    raise SystemExit(main())
