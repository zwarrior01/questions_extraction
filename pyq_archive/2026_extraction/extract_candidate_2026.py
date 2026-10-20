#!/usr/bin/env python3
"""Extract review-only question candidates from selectable third-party 2026 PDFs.

This stage NEVER marks questions verified and NEVER edits questions.csv or
papers.csv. The source PDF may omit maths symbols, embedded figures and chemistry
structures from its text layer. Retain page provenance and flag every candidate.
"""
import argparse
import csv
import json
import re
from pathlib import Path
from urllib.parse import urlparse
from urllib.request import Request, urlopen
import fitz

ALLOW = {"pdf.questions.examgoal.com", "pdf-cdn.examgoal.net"}
HEAD = re.compile(r"(?m)^\s*Q\s*(\d{1,3})\s*[.):]\s*(?:\s*(MCQ|NUMERICAL|INTEGER|MATCH|MULTIPLE|NUMERIC)[^\n]*)?", re.I)
OPTION = re.compile(r"(?<!\S)\(([ABCD])\)\s*", re.I)
SECTION = re.compile(r"^\s*(Biology|Chemistry|Physics|Mathematics|Maths)\s+\d{2,3}\s+questions\s*$",re.I|re.M)
FOOTER = re.compile(r"^(?:ExamGOAL\s*$|P\s*Y\s*Q\s*P\s*D\s*F\s*$|Open solution\s*$|Keep practising on the ExamGOAL app|Chapter-wise PYQs|JEE Main 2026 \(Online\)|Solutions: questions\.examside\.com|Print it, or work through it|Free previous|GET IT ON|Google Play|NEET.*pdf\.questions\.examgoal\.com)",re.I)

def clean(s):
    return "\n".join(x.strip().replace("Open solution", "") for x in s.splitlines() if x.strip() and not FOOTER.search(x.strip()) and not SECTION.match(x.strip()))

def pdf_bytes(url):
    assert urlparse(url).scheme=="https" and urlparse(url).hostname in ALLOW
    with urlopen(Request(url,headers={"User-Agent":"Mozilla/5.0"}),timeout=120) as r:
        assert urlparse(r.geturl()).hostname in ALLOW, "Unrecognized download redirect"
        data=r.read(38_000_000)
    assert data[:4]==b"%PDF" and len(data)<38_000_000
    return data

def split_options(s):
    matches=list(OPTION.finditer(s))
    sequence=[]
    for i,m in enumerate(matches):
        if m.group(1).upper()=="A":
            trial=matches[i:i+4]
            if len(trial)==4 and [x.group(1).upper() for x in trial]==list("ABCD"):
                sequence=trial
    if not sequence:
        return s.strip(),["","","",""],"missing_or_ambiguous_ABCD_options"
    stem=s[:sequence[0].start()].strip()
    choices=[s[m.end():(sequence[i+1].start() if i<3 else len(s))].strip() for i,m in enumerate(sequence)]
    warnings=[]
    if any(len(x)<2 for x in choices):warnings.append("empty_option_or_image_only")
    if any(len(x)>600 for x in choices):warnings.append("long_option_probably_interleaved")
    return stem,choices,";".join(warnings)

def extract(paper,data):
    expected=int(paper["expected_questions"])
    pages=[]
    with fitz.open(stream=data,filetype="pdf") as doc:
        for page in doc:
            pages.append((page.number+1,page.get_text("text",sort=True),len(page.get_images(full=True))))
    contexts=[]; found=[]; current=""
    for number,text,images in pages:
        events=[]
        for m in SECTION.finditer(text):
            events.append((m.start(),"section",m))
        for m in HEAD.finditer(text):
            events.append((m.start(),"question",m))
        for _,kind,m in sorted(events,key=lambda x:x[0]):
            if kind=="section":
                current=m.group(1).title()
                if current=="Maths":current="Mathematics"
                contexts.append((number,current))
            else:
                n=int(m.group(1))
                if 1<=n<=expected:
                    found.append({"number":n,"page":number,"start":m.start(),"end":m.end(),"full_page":text,"subject":current,"images":images})
    ordered=[]; seen=set()
    for item in found:
        if item["number"] in seen or (ordered and item["number"]<=ordered[-1]["number"]):continue
        ordered.append(item);seen.add(item["number"])
    full_pages={x[0]:x[1] for x in pages}
    results=[]
    for i,item in enumerate(ordered):
        nxt=ordered[i+1] if i+1<len(ordered) else None
        if nxt and nxt["page"]==item["page"]:
            segment=item["full_page"][item["end"]:nxt["start"]]
        else:
            segment=item["full_page"][item["end"]:]
            if nxt:
                for p in range(item["page"]+1,nxt["page"]):segment+="\n"+full_pages[p]
                segment+="\n"+nxt["full_page"][:nxt["start"]]
        raw=clean(segment)
        stem,opts,issue=split_options(raw)
        flags=["needs_independent_visual_qa","secondary_question_index_requires_official_ID_matching"]
        if issue:flags.append(issue)
        if len(stem)<12:flags.append("short_or_missing_stem")
        if item["images"]>1:flags.append("source_page_contains_images")
        if not item["subject"]:flags.append("subject_not_detected")
        if "�" in raw or "□" in raw:flags.append("unreadable_glyph")
        if re.search(r"(in the (figure|diagram)|shown (below|above)|following (reaction|structure))",raw,re.I):flags.append("diagram_or_structure_possible")
        results.append({
            "paper_id":paper["paper_id"],"question_number":item["number"],
            "subject_candidate":item["subject"],"source_pdf_page":item["page"],
            "question_text_candidate":stem,"option_candidates":opts,
            "qa_flags":flags,"source_pdf_url":paper["question_pdf_url"],
            "preview_only":True,
        })
    missing=sorted(set(range(1,expected+1))-{x["question_number"] for x in results})
    report={
        "paper_id":paper["paper_id"],"expected":expected,
        "headers_detected":len(found),"unique_candidates":len(results),
        "missing_question_numbers":missing,
        "candidates_with_four_nonempty_options":sum(all(v.strip() for v in x["option_candidates"]) for x in results),
        "manual_qa_pending":len(results),"pdf_page_count":len(pages),
        "subject_headers":contexts,
    }
    return results,report

def main():
    arg=argparse.ArgumentParser()
    arg.add_argument("--papers",required=True)
    arg.add_argument("--output",required=True)
    arg.add_argument("--summary",required=True)
    arg.add_argument("--limit",type=int,default=0)
    a=arg.parse_args()
    with open(a.papers,newline="",encoding="utf-8") as stream:papers=list(csv.DictReader(stream))
    selected=[]
    for row in papers:
        if row["year"]!="2026" or row["status"]=="excluded":continue
        if row["source_origin"].startswith("third_party_") and row["question_pdf_url"]:
            selected.append(row)
        elif row["exam"]=="jee_main" and row.get("companion_question_pdf_url"):
            companion=dict(row)
            companion["question_pdf_url"]=row["companion_question_pdf_url"]
            companion["source_origin"]="third_party_companion_to_official_nta"
            selected.append(companion)
    selected.sort(key=lambda row:(row["exam"]!="jee_main",row["paper_id"]))
    if a.limit:selected=selected[:a.limit]
    assert selected,"No papers selected"
    reviews=[];reports=[]
    for paper in selected:
        records,summary=extract(paper,pdf_bytes(paper["question_pdf_url"]))
        reviews.extend(records);reports.append(summary)
        print(paper["paper_id"],summary["unique_candidates"],"/",summary["expected"],"option sets",summary["candidates_with_four_nonempty_options"],flush=True)
    target=Path(a.output);target.parent.mkdir(parents=True,exist_ok=True)
    with target.open("w",encoding="utf-8") as stream:
        for r in reviews:stream.write(json.dumps(r,ensure_ascii=False)+"\n")
    Path(a.summary).write_text(json.dumps({"total_candidates":len(reviews),"total_expected":sum(x["expected"] for x in reports),"fully_verified":0,"reports":reports,"warning":"SOURCE TEXT LAYER CANDIDATES ONLY, NOT VERIFIED QUESTION RECORDS"},indent=2),encoding="utf-8")
    print("Candidates",len(reviews),"all pending visual QA")
if __name__=="__main__":
    main()
