#!/usr/bin/env python3
"""Inspect selectable PDF text layout for automated 2026 source triage.

This diagnostic does not write questions.csv, papers.csv or extract answers into
canonical records. The report is a temporary review artifact. Rendered source
images remain the authority for math, graph and chemistry structure fidelity.
"""
import argparse, json, re, pathlib, statistics
import fitz

def page_info(page):
    raw=page.get_text("text",sort=True)
    blocks=page.get_text("blocks",sort=True)
    images=page.get_images(full=True)
    chars=len(raw.strip())
    lines=[s.strip() for s in raw.splitlines() if s.strip()]
    return {
        "page":page.number+1,
        "characters":chars,
        "nonempty_lines":len(lines),
        "image_assets":len(images),
        "embedded_question_numbers":len(re.findall(r"Question\s*Number\s*:",raw,re.I)),
        "visible_q_headers":len(re.findall(r"(?m)^\s*Q\s*\d{1,3}[.)]\s*",raw)),
        "text_first_100_lines":lines[:100],
        "block_coordinates_first_14":[
            [round(b[0],1),round(b[1],1),round(b[2],1),round(b[3],1),
             str(b[4])[:700].replace("\n"," | ")] for b in blocks[:14] if len(b)>4
        ],
    }

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--pdf",required=True)
    p.add_argument("--paper",required=True)
    p.add_argument("--output",required=True)
    p.add_argument("--sample-pages",type=int,default=10)
    a=p.parse_args()
    with fitz.open(a.pdf) as doc:
        total=len(doc)
        indices=sorted({i for i in [0,1,2,3,4,5,6,7,8,9,total//2,total-2,total-1]
                        if 0<=i<total})[:a.sample_pages+3]
        result={
            "paper_id":a.paper,"pdf_page_count":total,
            "sampled_pages":[page_info(doc[i]) for i in indices],
            "manual_qa_warning":"MACHINE PDF TEXT IS NOT A VERIFIED TRANSCRIPTION; no canonical CSV records written",
        }
    pathlib.Path(a.output).write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding="utf-8")
    print(a.paper, "pages",total,"sample_chars",sum(x["characters"] for x in result["sampled_pages"]))
if __name__=="__main__":
    main()
