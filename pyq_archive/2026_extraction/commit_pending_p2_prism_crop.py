#!/usr/bin/env python3
"""Materialize the ONE verified crop reserved in the 2026-10-20 Physics Q5-8 batch.

Only renders/crops images and reconciles metadata. Never extracts question text,
changes answers, or touches any production database. Idempotent: skips if done.
"""
import csv
import io
import json
import os
from pathlib import Path
import re
import fitz
from PIL import Image

ROOT = Path(__file__).resolve().parent
QID = "JEEADV26P2-P05"
BID = "2026-10-20-JEEADV-P2-PHYS-05-08"
SOURCE = Path(os.environ["RUNNER_TEMP"]) / "jee_advanced_2026_p2.pdf"

def load_csv(path):
    with path.open(newline="", encoding="utf-8") as f:
        reader=csv.DictReader(f)
        return reader.fieldnames,list(reader)

def save_csv(path, fields, rows):
    with path.open("w",newline="",encoding="utf-8") as f:
        writer=csv.DictWriter(f,fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)

def main():
    qfields,rows=load_csv(ROOT/"questions.csv")
    pfields,papers=load_csv(ROOT/"papers.csv")
    ledger_path=ROOT/"extraction_batch_ledger.json"
    ledger=json.loads(ledger_path.read_text(encoding="utf-8"))
    batch=next(b for b in ledger["batches"] if b["id"]==BID)
    record=next(q for q in rows if q["question_id"]==QID)
    assert len([q for q in rows if q["question_id"]==QID])==1
    assert record["paper_id"]=="JEEADV-2026-P2" and record["source_pdf_page"]=="13"
    assert batch["first_pass_committed"]==4
    assert all(sum(q["question_id"]==x for q in rows)==1 for x in batch["question_ids"])
    out_name=record["figure_file_name"]
    assert out_name=="jee_advanced_2026_p2_p05_fig01.png"
    box=tuple(map(int,record["figure_crop_bbox"].split(",")))
    assert box==(340,185,745,492)
    output=ROOT/out_name
    if not output.exists():
        with fitz.open(SOURCE) as pdf:
            assert len(pdf)==29
            pix=pdf[int(record["source_pdf_page"])-1].get_pixmap(matrix=fitz.Matrix(1.6,1.6),alpha=False)
            im=Image.open(io.BytesIO(pix.tobytes("png")))
            assert im.width>=box[2] and im.height>=box[3]
            crop=im.crop(box)
            assert crop.size==(405,307)
            crop.save(output,optimize=True)
    with Image.open(output) as im:
        assert im.size==(405,307), "Unexpected figure dimensions"
    record["figure_status"]="cropped_pending_independent_second_pass"
    record["figure_review_status"]="visual_crop_passed_independent_figure_QA_pending"
    record["extraction_issue"]="official_final_answer_key_pending;second_visual_qa_pending"
    paper=next(p for p in papers if p["paper_id"]=="JEEADV-2026-P2")
    assert paper["full_text_extracted"]=="11"
    paper["figures_cropped"]="1"
    paper["status"]="11_of_54_first_pass_p2_math3_physics8_fig1_cropped_second_QA_pending"
    batch["status"]="first_pass_complete_independent_QA_pending"
    batch["figure_assets_pending"]=[]
    batch["figure_assets_committed"]=[out_name]
    batch["first_pass_committed"]=4
    ledger["totals"]["queue_refresh_required"]=True
    save_csv(ROOT/"questions.csv",qfields,rows)
    save_csv(ROOT/"papers.csv",pfields,papers)
    ledger_path.write_text(json.dumps(ledger,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print("SUCCESS: Q5 diagram crop saved; batch Q5-8 first pass complete; independently verified=0")
if __name__=="__main__":
    main()
