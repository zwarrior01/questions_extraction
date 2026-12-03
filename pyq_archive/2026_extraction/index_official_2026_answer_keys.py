#!/usr/bin/env python3
"""Index official NTA answer-key identifiers, NEVER infer option letters.

JEE Main PDFs publish question IDs and correct OPTION IDs. These option IDs must
later be matched against the exact official question-paper option IDs; applying
them by the position of a reconstructed PDF would be unsafe. NEET answers are
booklet-code-specific. No canonical questions.csv or Supabase writes.
"""
import json,re,urllib.request
from pathlib import Path
import fitz

KEYS={
 "jee_main_january":"https://cdnbbsr.s3waas.gov.in/s3f8e59f4b2fe7c5705bf878bbd494ccdf/uploads/2026/02/202602161216637872.pdf",
 "jee_main_april":"https://cdnbbsr.s3waas.gov.in/s3f8e59f4b2fe7c5705bf878bbd494ccdf/uploads/2026/04/20260420409057044.pdf",
 "neet_june":"https://cdnbbsr.s3waas.gov.in/s37bc1ec1d9c3426357e69acd5bf320061/uploads/2026/07/20260716131467523.pdf",
}
DATE_SHIFT=re.compile(r"Exam Date\s*:\s*(\d{2})\.(\d{2})\.(\d{4})\s+Exam Shift\s*:\s*(First|Second)",re.I)
KEYPAIR=re.compile(r"(?<!\d)(\d{7,12})\s+(\d{7,12})(?!\d)")
CODE=re.compile(r"Test Booklet Code\s*:\s*(\d{1,3})",re.I)
NEETPAIR=re.compile(r"(?<!\d)(\d{1,3})\s+([1-4])(?!\d)")

def source_pdf(url):
    with urllib.request.urlopen(urllib.request.Request(url,headers={"User-Agent":"Mozilla/5.0"}),timeout=100) as r:
        buf=r.read(30_000_000)
    assert buf[:4]==b"%PDF"
    with fitz.open(stream=buf,filetype="pdf") as doc:
        return [p.get_text("text",sort=True) for p in doc]

def main():
    results={"source_urls":KEYS,"jee_main":{},"neet_booklets":{},"audit":[],"guard":"Official key IDs only: DO NOT derive option letters or import into questions.csv without identifying official paper option IDs"}
    for session in ("jee_main_january","jee_main_april"):
        pages=source_pdf(KEYS[session])
        current=None
        for idx,text in enumerate(pages):
            m=DATE_SHIFT.search(text)
            if m:
                dd,mm,yyyy,shift=m.groups()
                current=f"{yyyy}-{mm}-{dd}-shift-{1 if shift.lower()=='first' else 2}"
            if not current:
                raise RuntimeError(f"Unlabeled {session} key page {idx+1}")
            target=results["jee_main"].setdefault(current,{"source":session,"question_to_correct_option_id":{},"pages":[]})
            target["pages"].append(idx+1)
            for line in text.splitlines():
                for qid,optid in KEYPAIR.findall(line):
                    old=target["question_to_correct_option_id"].get(qid)
                    if old and old!=optid:
                        raise RuntimeError(f"Conflicting official key for {current} {qid}")
                    target["question_to_correct_option_id"][qid]=optid
        results["audit"].append({"source":session,"pages":len(pages),"shift_groups":len({v["source"]+":"+k for k,v in results["jee_main"].items() if v["source"]==session}),"mcq_option_id_pairs":sum(len(v["question_to_correct_option_id"]) for v in results["jee_main"].values() if v["source"]==session)})
    for idx,text in enumerate(source_pdf(KEYS["neet_june"])):
        m=CODE.search(text)
        if not m:raise RuntimeError(f"NEET key page {idx+1} does not identify booklet code")
        code=m.group(1)
        target=results["neet_booklets"].setdefault(code,{})
        for line in text.splitlines():
            pairs=NEETPAIR.findall(line)
            if len(pairs) < 3:continue
            for q,a in pairs:
                num=int(q)
                if 1<=num<=180:
                    previous=target.get(q)
                    if previous and previous!=a:raise RuntimeError(f"Conflicting NEET answer for code {code} Q{q}")
                    target[q]=a
    results["audit"].append({"source":"neet_june","codes":{k:len(v) for k,v in results["neet_booklets"].items()}})
    # Known official Maths item omitted from third-party April 4 Shift 2 reconstruction.
    shift=results["jee_main"].get("2026-04-04-shift-2",{})
    key=shift.get("question_to_correct_option_id",{}).get("695278387","")
    results["audit"].append({"missing_reconstruction_question_id":"695278387","official_correct_option_id":key,"known_option_ids":{"A":"6952781320","B":"6952781321","C":"6952781322","D":"6952781323"},"mapped_option_letter":"B" if key=="6952781321" else "PENDING_OFFICIAL_KEY_MATCH"})
    path=Path("pyq_archive/2026_extraction/2026_official_answer_key_ids.json")
    path.write_text(json.dumps(results,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print(json.dumps(results["audit"],indent=2))
    assert len(results["jee_main"])>=19,"Expected 19 JEE Main shifts"
    assert sum(len(v["question_to_correct_option_id"]) for v in results["jee_main"].values())>900,"Implausibly few option keys"
    assert len(results["neet_booklets"])>=1,"No NEET booklet key"
if __name__=="__main__":
    main()
