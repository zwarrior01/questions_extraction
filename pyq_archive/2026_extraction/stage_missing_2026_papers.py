#!/usr/bin/env python3
"""Fetch public, unverified third-party 2026 papers for visual QA only.

Reads 10 January JEE Main shift targets and the NEET June re-exam from papers.csv.
Finds paper links in ExamGOAL's site index; verifies HTTPS PDF bytes and page
counts; generates full-page PNGs for human review. Never extracts question text
or changes questions.csv / papers.csv / database. Downloads stay in runner temp,
with a 7-day visual review artifact and a small JSON manifest.
"""
import csv
import hashlib
from html.parser import HTMLParser
import json
import os
from pathlib import Path
import re
import shutil
import sys
import urllib.parse
import urllib.request

import fitz

HOST = "pdf.questions.examgoal.com"
INDEX = "https://pdf.questions.examgoal.com/past-years/year-wise/jee/jee-main"
NEET = "https://pdf.questions.examgoal.com/past-years/year-wise/medical/neet/re-neet-2026"
HERE = Path(__file__).resolve().parent
OUT = Path(os.environ["RUNNER_TEMP"]) / "2026_source_staging"
OUT.mkdir(parents=True, exist_ok=True)
HEADERS = {"User-Agent": "Mozilla/5.0 (compatible; public-source-paper-review/1.0)"}

class AnchorParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.anchors = []
        self.last = None
    def handle_starttag(self, tag, attrs):
        if tag == "a":
            d = dict(attrs)
            self.last = {"href": d.get("href",""), "label": ""}
            self.anchors.append(self.last)
    def handle_data(self, data):
        if self.last:
            self.last["label"] += data[:80]
    def handle_endtag(self, tag):
        if tag == "a":
            self.last = None

def get(url, max_bytes=2_000_000):
    p=urllib.parse.urlparse(url)
    if p.scheme!="https" or p.hostname!=HOST:
        raise ValueError(f"Untrusted source host: {url}")
    req = urllib.request.Request(url, headers=HEADERS)
    with urllib.request.urlopen(req, timeout=50) as resp:
        final=resp.geturl()
        if urllib.parse.urlparse(final).hostname!=HOST:
            raise ValueError("Redirected outside expected host")
        body=resp.read(max_bytes+1)
        if len(body)>max_bytes:
            raise ValueError("Unexpectedly large response")
    return body

def anchors(url):
    p=AnchorParser()
    p.feed(get(url).decode("utf-8","replace"))
    return [(urllib.parse.urljoin(url, a["href"]), a["label"].strip()) for a in p.anchors if a["href"]]

def find_january(index_links, paper):
    day=int(paper["date"][-2:])
    ordinal={21:"21st",22:"22nd",23:"23rd",24:"24th",28:"28th"}[day]
    period="morning" if paper["shift"]=="shift-1" else "evening"
    substring=f"jee-main-2026-online-{ordinal}-january-{period}-shift"
    matches=[url for url,_ in index_links if substring in url and "/past-years/year-wise/jee/jee-main/" in url]
    matches=list(dict.fromkeys(matches))
    if len(matches)!=1:
        raise ValueError(f"Expected one {substring} landing URL, found {len(matches)}")
    return matches[0]

def find_english_pdf(landing):
    candidates=[url for url,label in anchors(landing) if url.startswith("https://"+HOST+"/download/paper/") and url.split("?")[0].endswith("/en.pdf")]
    matches=list(dict.fromkeys(candidates))
    if len(matches)!=1:
        raise ValueError(f"Expected one English PDF download, found {len(matches)}")
    return matches[0]

def stage_pdf(paper, landing):
    source=find_english_pdf(landing)
    req=urllib.request.Request(source, headers=HEADERS)
    path=OUT/(paper["paper_id"]+".pdf")
    size=0
    sha=hashlib.sha256()
    with urllib.request.urlopen(req, timeout=100) as response, path.open("wb") as dst:
        if urllib.parse.urlparse(response.geturl()).hostname not in (HOST,"pdf-cdn.examgoal.net"):
            raise ValueError("PDF URL redirected to: "+str(urllib.parse.urlparse(response.geturl()).hostname))
        while True:
            part=response.read(256*1024)
            if not part:break
            size+=len(part)
            if size>35_000_000:
                raise ValueError("PDF exceeds size limit")
            sha.update(part)
            dst.write(part)
    if size<10_000 or path.open("rb").read(4)!=b"%PDF":
        raise ValueError("Not a valid PDF stream")
    pages=OUT/"pages"/paper["paper_id"]
    pages.mkdir(parents=True,exist_ok=True)
    with fitz.open(path) as doc:
        count=len(doc)
        if not 12<=count<=100:
            raise ValueError(f"Unexpected source page count {count}")
        for i,page in enumerate(doc):
            pix=page.get_pixmap(matrix=fitz.Matrix(1.3,1.3),alpha=False)
            pix.save(pages/f"{paper['paper_id']}_page{i+1:03d}.png")
    path.unlink(missing_ok=True)
    return {"status":"pdf_downloaded_rendered_secondary_requires_visual_and_NTA_key_QA","source_pdf_url":source,"landing_url":landing,"pdf_page_count":count,"pdf_bytes":size,"sha256":sha.hexdigest(),"rendered_png_count":count}

def main():
    with (HERE/"papers.csv").open(newline="",encoding="utf-8") as f:
        papers=list(csv.DictReader(f))
    targets=[p for p in papers if p["year"]=="2026" and p["question_pdf_status"] in ("secondary_landing_verified_direct_pdf_unconfirmed","secondary_paper_landing_found_pdf_not_retrieved")]
    assert len(targets)==11,f"Expected 10 January+1 NEET target, found {len(targets)}"
    index_links=anchors(INDEX)
    print("ExamGOAL index anchors:",len(index_links),flush=True)
    results=[]
    for paper in targets:
        record={"paper_id":paper["paper_id"],"status":"pending"}
        try:
            landing=NEET if paper["exam"]=="neet_ug" else find_january(index_links,paper)
            record.update(stage_pdf(paper,landing))
            print(paper["paper_id"],record["pdf_page_count"],"pages",flush=True)
        except Exception as exc:
            record.update({"status":"source_error","error":str(exc)[:260]})
            print(paper["paper_id"],"ERROR",record["error"],flush=True)
        results.append(record)
    manifest=OUT/"source_manifest.json"
    manifest.write_text(json.dumps({"date":"2026-10-20","quality_notice":"THIRD-PARTY SOURCES; NOT NTA OFFICIAL PDFs; MUST VERIFY DATE, SHIFT, QUESTIONS AND OFFICIAL KEY BEFORE ACCEPTING","results":results},indent=2)+"\n",encoding="utf-8")
    print("PASS",sum(r["status"].startswith("pdf_downloaded") for r in results),"/",len(results),flush=True)

if __name__=="__main__":
    main()
