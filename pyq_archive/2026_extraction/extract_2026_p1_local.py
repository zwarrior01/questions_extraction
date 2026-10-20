#!/usr/bin/env python3
"""Stage raw text and question-page crops from a locally provided JEE Advanced 2026 Paper 1 PDF.

Produces a CSV with raw extracted text and per-question PDF page refs. Crops (full
question bounding segment images) are LOCAL OUTPUTS; manual review mandatory.
Never edits source catalog, master paper tracker, Git refs or database.
"""
import argparse
import csv
from pathlib import Path
import re
import sys

try:
    import fitz
except ImportError:
    raise SystemExit("Install PyMuPDF (pip install pymupdf)")

FILENAME_PREFIX="jee_advanced_2026_p1"
PARTS=[("Mathematics",0,10),("Physics",10,24),("Chemistry",24,34)]
Q_RE=re.compile(r"^\\s*Q\\.\\s*(\\d{1,2})\\b", re.I)

def inspect_page(page):
    """Extract each Q.n start from ordered PDF text lines, retaining bounding boxes."""
    starts=[]
    for line in page.get_text("dict").get("blocks",[]):
        if line.get("type") != 0:
            continue
        for ln in line.get("lines",[]):
            txt="".join(s["text"] for s in ln.get("spans",[])).strip()
            m=Q_RE.match(txt)
            if m:
                starts.append((int(m.group(1)),float(ln["bbox"][1])))
    return sorted(starts,key=lambda x:x[1])

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("pdf",type=Path)
    parser.add_argument("--out",type=Path,required=True)
    parser.add_argument("--crops-dir",type=Path,required=True)
    a=parser.parse_args()
    if not a.pdf.is_file():
        parser.error("PDF does not exist")
    if a.out.exists():
        parser.error("Refusing to overwrite raw output")
    d=fitz.open(a.pdf)
    if len(d)!=34:
        parser.error(f"Expected 34-page official Paper 1 PDF; got {len(d)} pages")
    result=[]
    a.crops_dir.mkdir(parents=True,exist_ok=True)
    for subject,start,end in PARTS:
        locations=[]
        for p in range(start,end):
            for q,y in inspect_page(d[p]):
                if not 1<=q<=16:
                    continue
                locations.append((q,p,y))
        if sorted(q for q,p,y in locations)!=list(range(1,17)):
            parser.error(f"{subject}: expected question starts Q1..Q16, found {[q for q,p,y in locations]}; do not trust raw extraction")
        for i,(q,p,y) in enumerate(locations):
            next_page,next_y=(locations[i+1][1],locations[i+1][2]) if i+1<len(locations) else (end-1,d[end-1].rect.height-30)
            fragments=[]
            crops=[]
            for j in range(p,next_page+1):
                page=d[j]
                top=max(0,y-6) if j==p else 28
                bottom=min(page.rect.height,next_y-6) if j==next_page else page.rect.height-28
                if bottom<=top:
                    continue
                rectangle=fitz.Rect(25,top,page.rect.width-25,bottom)
                fragments.append(page.get_text("text",clip=rectangle).strip())
                image=page.get_pixmap(matrix=fitz.Matrix(1.6,1.6),clip=rectangle,alpha=False)
                fname=f"{FILENAME_PREFIX}_{subject[0].lower()}{q:02d}_page{j+1:02d}.png"
                image.save(a.crops_dir/fname)
                crops.append(fname)
            result.append({
                "question_id":f"JEEADV26P1-{subject[0].upper()}{q:02d}",
                "subject":subject,"subject_question_number":q,
                "pdf_page_start":p+1,"pdf_page_end":next_page+1,
                "raw_question_text":"\\n".join(fragments),
                "local_page_crop_files":";".join(crops),
                "review_status":"needs_manual_text_math_options_and_figure_review"
            })
    if len(result)!=48:
        parser.error("Unexpected question count")
    a.out.parent.mkdir(parents=True,exist_ok=True)
    with a.out.open("w",newline="",encoding="utf-8") as stream:
        writer=csv.DictWriter(stream,fieldnames=result[0].keys())
        writer.writeheader()
        writer.writerows(result)
    print(f"Wrote {len(result)} raw question segments to {a.out}; inspect all cropped pages before use")
if __name__=="__main__":
    main()
