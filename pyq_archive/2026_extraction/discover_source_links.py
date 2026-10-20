#!/usr/bin/env python3
"""Read paper source landing pages and report discoverable PDF links, never extract questions.
No database, no GitHub writes, no downloadable source PDFs kept.
All discovered PDFs remain candidates pending identity, copyright and source checks.
"""
import csv
import json
import os
import re
import sys
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urljoin, urlparse
from urllib.request import Request, urlopen

BASE = Path(__file__).resolve().parent
ALLOWED = {"engineering.careers360.com", "pdf.questions.examgoal.com", "prepp.in", "neet.nta.nic.in", "jeemain.nta.nic.in"}

class Links(HTMLParser):
    def __init__(self):
        super().__init__()
        self.links = []
        self.current = None
    def handle_starttag(self, tag, attrs):
        d = dict(attrs)
        if tag in ("a", "iframe", "embed") and (d.get("href") or d.get("src")):
            self.current = {"href": d.get("href") or d.get("src"), "text": ""}
            self.links.append(self.current)
    def handle_data(self, data):
        if self.current:
            self.current["text"] = (self.current["text"] + " " + data.strip())[:150]
    def handle_endtag(self, tag):
        if tag == "a":
            self.current = None

def fetch_one(url):
    if urlparse(url).hostname not in ALLOWED:
        return {"status": "disallowed_host", "candidates": []}
    try:
        req = Request(url, headers={"User-Agent": "Mozilla/5.0 (compatible; PYQSourceAudit/1.0)", "Accept": "text/html"})
        with urlopen(req, timeout=30) as resp:
            final = resp.geturl()
            if urlparse(final).hostname not in ALLOWED:
                return {"status": "redirected_outside_source_allowlist", "candidates": []}
            body = resp.read(2_000_000)
            ctype = resp.headers.get("Content-Type", "")
            http_code = resp.status
        if "text/html" not in ctype and not body[:200].lstrip().startswith(b"<!") and b"<html" not in body[:500].lower():
            return {"status": "unexpected_content_type", "http": http_code, "content_type": ctype, "candidates": []}
        html = body.decode("utf-8", "replace")
        parser = Links()
        parser.feed(html)
        hits = []
        seen = set()
        for link in parser.links:
            href = urljoin(final, link["href"])
            if urlparse(href).scheme != "https":
                continue
            if re.search(r"\.pdf(?:[?#]|$)", href, re.I) or re.search(r"(question.?paper|download.*pdf|pdf.*download)", link["text"], re.I):
                if href not in seen:
                    hits.append({"url": href, "label": link["text"].strip(), "link_type": "pdf_url" if re.search(r"\.pdf(?:[?#]|$)", href, re.I) else "download_link_candidate"})
                    seen.add(href)
        for raw in re.findall(r"https?://[^\s<>\"'\\]+?\.pdf(?:\?[^\s<>\"']*)?", html, re.I)[:150]:
            if raw not in seen:
                hits.append({"url": raw, "label": "embedded PDF reference", "link_type": "embedded_reference"})
                seen.add(raw)
        return {"status": "html_fetched", "http": http_code, "content_type": ctype, "bytes": len(body), "candidates": hits[:50], "total_candidates": len(hits)}
    except Exception as exc:
        return {"status": "fetch_error", "error": str(exc)[:180], "candidates": []}

def main():
    with (BASE / "papers.csv").open(newline="", encoding="utf-8") as stream:
        papers = list(csv.DictReader(stream))
    targets = [p for p in papers if p["question_pdf_status"] in ("secondary_landing_verified_direct_pdf_unconfirmed","secondary_paper_landing_found_pdf_not_retrieved")]
    assert len(targets) == 11, f"Expected 10 January and 1 NEET paper, got {len(targets)}"
    result = []
    for p in targets:
        entry = {"paper_id": p["paper_id"], "source_index_url": p["source_index_url"]}
        entry.update(fetch_one(p["source_index_url"]))
        result.append(entry)
        print(p["paper_id"], entry["status"], "candidates", len(entry["candidates"]), flush=True)
    out = Path(os.environ.get("SOURCE_AUDIT_OUTPUT", "source_discovery_results.json"))
    out.write_text(json.dumps({"generated_date":"2026-10-20","warning":"Links are UNVERIFIED candidates, not authenticated question papers or approved reprints","results":result}, indent=2) + "\n", encoding="utf-8")
    print("Saved", out)

if __name__ == "__main__":
    main()
