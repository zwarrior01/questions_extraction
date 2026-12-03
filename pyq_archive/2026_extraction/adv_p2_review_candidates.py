#!/usr/bin/env python3
"""Prepare, never certify, remaining JEE Advanced 2026 Paper 2 text candidates.

Mathematics occupies PDF pages 1-9, Physics 10-19, Chemistry 20-29,
confirmed against the official page images. Maths formulae, chemical
structures, graphical options, and stacked fractions REQUIRE visual QA.
"""
import argparse,csv,json,re
from pathlib import Path
from urllib.request import Request,urlopen
import fitz

HEADING=re.compile(r"(?m)^\s*Q\.\s*(\d{1,2})\b")
OPTION=re.compile(r"(?<!\S)\(([ABCD])\)\s*")

def candidate_parts(raw):
    marks=list(OPTION.finditer(raw))
    for i in range(len(marks)):
        seq=marks[i:i+4]
        if len(seq)==4 and [x.group(1) for x in seq]==list("ABCD"):
            opts=[raw[x.end():(seq[j+1].start() if j<3 else len(raw))].strip() for j,x in enumerate(seq)]
            return raw[:seq[0].start()].strip(),opts,not all(opts)
    return raw.strip(),["","","",""],True

def main():
    ap=argparse.ArgumentParser();ap.add_argument("--output",required=True);ap.add_argument("--summary",required=True)
    args=ap.parse_args()
    with urlopen(Request("https://jeeadv.ac.in/documents/p2_english.pdf",headers={"User-Agent":"Mozilla/5.0"}),timeout=90) as source:
        raw=source.read(20_000_000)
    assert raw[:4]==b"%PDF"
    with fitz.open(stream=raw,filetype="pdf") as doc:
        assert len(doc)==29
        pages=[p.get_text("text",sort=True) for p in doc]
    all_rows=[];reports=[]
    for subject,first,last in [("Mathematics",0,9),("Physics",9,19),("Chemistry",19,29)]:
        hits=[]
        for idx in range(first,last):
            text=pages[idx]
            for m in HEADING.finditer(text):
                n=int(m.group(1))
                if 1<=n<=18:
                    hits.append((n,idx,m.start(),m.end()))
        grouped={}
        for n,idx,start,end in hits:
            if n not in grouped:grouped[n]=(idx,start,end)
        docs=[]
        for n in sorted(grouped):
            idx,start,end=grouped[n]
            following=[(a,b,c,d) for a,b,c,d in hits if (b,c)>(idx,start) and a>n]
            if following:
                _,next_idx,next_start,_=min(following,key=lambda x:(x[1],x[2]))
            else: next_idx,next_start=last-1,len(pages[last-1])
            piece=pages[idx][end:(next_start if idx==next_idx else len(pages[idx]))]
            if next_idx>idx:
                for ip in range(idx+1,next_idx):piece+="\n"+pages[ip]
                piece+="\n"+pages[next_idx][:next_start]
            stem,options,missing=candidate_parts(piece)
            flags=["needs_independent_visual_qa","math_science_formula_layout_unverified"]
            if missing:flags.append("options_incomplete_or_graphic")
            if len(stem)<12:flags.append("short_stem")
            docs.append({
                "paper_id":"JEEADV-2026-P2","subject_candidate":subject,
                "question_number":n,"source_pdf_page":idx+1,
                "question_text_candidate":stem,"option_candidates":options,
                "qa_flags":flags,"preview_only":True,
                "source_pdf_url":"https://jeeadv.ac.in/documents/p2_english.pdf",
            })
        missing_q=sorted(set(range(1,19))-set(grouped))
        reports.append({"subject":subject,"detected":len(docs),"expected":18,"missing":missing_q,"options_full":sum(all(x for x in d["option_candidates"]) for d in docs)})
        all_rows+=docs
        print(subject,len(docs),"/ 18",flush=True)
    # The first three Maths questions are already present in canonical questions.csv.
    remaining=[r for r in all_rows if not(r["subject_candidate"]=="Mathematics" and r["question_number"]<=3)]
    out=Path(args.output);out.parent.mkdir(parents=True,exist_ok=True)
    with out.open("w",encoding="utf-8") as f:
        for r in remaining:f.write(json.dumps(r,ensure_ascii=False)+"\n")
    Path(args.summary).write_text(json.dumps({"expected_new":51,"candidates":len(remaining),"reports":reports,"fully_verified":0,"warning":"Official PDF text layer candidates; NOT visually verified; 3 Maths rows already canonical"},indent=2),encoding="utf-8")
    print("Additional JEE Advanced P2 review candidates",len(remaining))
if __name__=="__main__":
    main()
