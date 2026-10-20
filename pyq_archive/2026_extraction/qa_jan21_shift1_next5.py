#!/usr/bin/env python3
"""Source-page visual transcription JEE Main Jan21 shift1 Chemistry Q6-Q10.

Options in Q6/Q8 and Q9 are graphics, Q10 graph is a necessary attachment.
Does not infer official NTA answer IDs or use OCR/extraction tools for text.
"""
import csv,hashlib,json,os
from pathlib import Path
import fitz
ROOT=Path(__file__).resolve().parent
PAPER="JEEMAIN-2026-S1-2026-01-21-shift-1"
BATCH="2026-10-20-JAN21-SHIFT1-CHEM-VISION-Q06-Q10"
SOURCE=Path(os.environ["RUNNER_TEMP"])/"source.pdf"
DATA={
6:{
"page":4,
"stem":r"""A hydrocarbon P (\(\mathrm{C_4H_8}\)) on reaction with HCl gives an optically active compound Q (\(\mathrm{C_4H_9Cl}\)), which on reaction with one mole of ammonia gives compound R (\(\mathrm{C_4H_{11}N}\)). R on diazotization followed by hydrolysis gives S. Identify P, Q, R and S.""",
"options":[f"Refer to attached structural reaction option panel: choice {c}" for c in "ABCD"],
"crop":(3,(31,105,369,367)),
"provisional":""},
7:{
"page":4,
"stem":r"""Given below are two statements.
Statement I: The number of pairs among \(\{\mathrm{SiO_2,CO_2}\}\), \(\{\mathrm{SnO,SnO_2}\}\), \(\{\mathrm{PbO,PbO_2}\}\) and \(\{\mathrm{GeO,GeO_2}\}\), which contain oxides that are both amphoteric, is 2.
Statement II: \(\mathrm{BF_3}\) is an electron-deficient molecule, can act as a Lewis acid, forms an adduct with \(\mathrm{NH_3}\) and has trigonal planar geometry.
In the light of the above statements, choose the correct answer from the options given below.""",
"options":["Both Statement I and Statement II are false","Statement I is false but Statement II is true","Both Statement I and Statement II are true","Statement I is true but Statement II is false"],
"crop":None,"provisional":""},
8:{
"page":5,
"stem":r"""An organic compound P of molecular formula \(\mathrm{C_6H_{12}O_3}\) gives positive iodoform test but negative Tollens' test. When P is treated with dilute acid, it produces Q. Q gives positive Tollens' test and also iodoform test. The structure of P is:""",
"options":[f"Refer to attached molecular structure options: choice {c}" for c in "ABCD"],
"crop":(4,(31,127,379,600)),
"provisional":""},
9:{
"page":6,
"stem":r"""Which of the following graphs between pressure \(p\) versus volume \(V\) represents the maximum work done?""",
"options":[f"Refer to attached pressure-volume diagram: graph {c}" for c in "ABCD"],
"crop":(5,(31,113,244,588)),
"provisional":""},
10:{
"page":7,
"stem":r"""For the reaction \(\mathrm{N_2O_4\rightleftharpoons 2NO_2}\), the graph shown in the attached figure is plotted. Identify correct statements.
A. Standard free energy change for the reaction is \(-5.40\,\mathrm{kJ\,mol^{-1}}\).
B. As \(\Delta G^{\ominus}\) in the graph is positive, \(\mathrm{N_2O_4}\) will not dissociate into \(\mathrm{NO_2}\) at all.
C. Reverse reaction will go to completion.
D. When 1 mole of \(\mathrm{N_2O_4}\) changes into equilibrium mixture, value of \(\Delta G^{\ominus}=-0.84\,\mathrm{kJ\,mol^{-1}}\).
E. When 2 moles of \(\mathrm{NO_2}\) change into equilibrium mixture, \(\Delta G^{\ominus}\) for equilibrium mixture is \(-6.24\,\mathrm{kJ\,mol^{-1}}\).
Choose the correct answer from the options given below.""",
"options":["C and E only","D and E only","A and D only","B and C only"],
"crop":(6,(31,113,382,393)),
"provisional":""},
}
def csv_rows(path):
    with path.open(newline="",encoding="utf-8") as f:
        r=csv.DictReader(f);return r.fieldnames,list(r)
def write_csv(path,fields,rows):
    with path.open("w",newline="",encoding="utf-8") as f:
        w=csv.DictWriter(f,fieldnames=fields);w.writeheader();w.writerows(rows)
def main():
    master=ROOT/"questions.csv";paperspath=ROOT/"papers.csv";ld=ROOT/"extraction_batch_ledger.json";aud=ROOT/"2026_candidate_audit.json"
    fields,rows=csv_rows(master);pf,papers=csv_rows(paperspath)
    lookup={r["question_id"]:r for r in rows}
    assert len(rows)==1707==len(lookup)
    paper=next(p for p in papers if p["paper_id"]==PAPER)
    ledger=json.loads(ld.read_text(encoding="utf-8"))
    audit=json.loads(aud.read_text(encoding="utf-8"))
    ids=[f"DRAFT-{PAPER}-CHEMISTRY-SRCQ{n:03d}" for n in DATA]
    assert all(i in lookup for i in ids)
    prev=[lookup[x]["mapping_review_status"]==BATCH for x in ids]
    if all(prev):
        assert all(lookup[x]["transcription_passes"]=="1" for x in ids)
        print("ALREADY_DONE",BATCH);return
    assert not any(prev),"Partial previous batch; stop instead of redoing"
    assert all(lookup[x]["transcription_method"]=="existing_PDF_text_layer_candidate_not_visual_OCR" for x in ids)
    assert int(paper["full_text_extracted"])==5 and int(paper["machine_drafts_staged"])==70 and int(paper["figures_cropped"])==1
    assert int(audit["existing_manual_first_pass_question_records"])==65
    assert len(ledger.get("visual_review_batches",[]))==1
    expect=paper["source_pdf_sha256"];assert hashlib.sha256(SOURCE.read_bytes()).hexdigest()==expect
    figures=[]
    with fitz.open(SOURCE) as pdf:
        assert len(pdf)==24
        for n,data in DATA.items():
            if data["crop"]:
                idx,bounds=data["crop"]
                name=f"jee_main_2026_jan21_shift1_chem_q{n:02d}_visual.png"
                file=ROOT/name
                if not file.exists():
                    pix=pdf[idx].get_pixmap(matrix=fitz.Matrix(2.0,2.0),clip=fitz.Rect(*bounds),alpha=False)
                    pix.save(file)
                assert file.stat().st_size>11000
                figures.append(name)
    for n,data in DATA.items():
        rec=lookup[f"DRAFT-{PAPER}-CHEMISTRY-SRCQ{n:03d}"]
        rec.update({
            "question_text":data["stem"],"option_a":data["options"][0],"option_b":data["options"][1],
            "option_c":data["options"][2],"option_d":data["options"][3],
            "verbatim_question_status":"visual_first_pass_transcribed_second_pass_pending",
            "options_status":"image_option_attached_first_pass" if data["crop"] and n!=10 else "visually_read_source_image_first_pass",
            "text_review_status":"native_vision_visual_first_pass_second_pass_pending",
            "transcription_method":"assistant_direct_visual_reading_no_OCR_API",
            "transcription_passes":"1","mapping_review_status":BATCH,
            "publication_status":"internal_stage_not_publication_ready",
            "source_pdf_page":str(data["page"]),
            "extraction_qa":"source_image_visual_first_pass_second_pass_and_official_NTA_ID_match_pending",
            "answer_type":"single_option","question_type":"single_correct",
            "answer_source_status":"NTA_official_correct_option_ID_not_matched_to_reconstructed_question",
            "official_answer":"","solution_verification_status":"not_independently_solved",
            "extraction_issue":"second_independent_visual_QA_pending;exact_NTA_question_option_ID_match_pending"+(";attached_diagram_required" if data["crop"] else ""),
            "reviewer_notes":"Directly visually read reconstructed source page; NTA original option IDs/answer mapping not checked. "+
                ("Structural/graphical option details are in linked image; text labels are only pointers." if data["crop"] else "Written options transcribed."),
        })
        if data["crop"]:
            rec["figure_file_name"]=f"jee_main_2026_jan21_shift1_chem_q{n:02d}_visual.png"
            rec["figure_page"]=str(data["page"])
            rec["figure_status"]="cropped_visual_source_image_pending_second_QA"
            rec["figure_review_status"]="native_vision_first_pass_crop_committed"
            rec["figure_crop_bbox"]="PDF points "+",".join(map(str,data["crop"][1]))+"; render2x"
        else:
            rec["figure_status"]="no_separate_diagram_required_first_pass"
            rec["figure_review_status"]="not_applicable"
    paper["full_text_extracted"]="10";paper["machine_drafts_staged"]="65";paper["figures_cropped"]="5"
    paper["status"]="10_visual_first_pass_65_raw_drafts_NTA_option_ID_and_second_QA_pending"
    ledger["visual_review_batches"].append({
        "id":BATCH,"paper_id":PAPER,"question_ids":ids,
        "source_pdf_pages":[x["page"] for x in DATA.values()],
        "status":"5_visual_first_pass_source_images_reviewed_second_pass_pending",
        "visual_first_pass_completed":5,"independent_second_pass_completed":0,
        "official_nta_answer_ids_confirmed":0,"figure_assets":figures,
        "source_sha256":expect,"do_not_publish":True
    })
    ledger["totals"]["manual_first_pass_transcriptions"]=70
    ledger["totals"]["machine_drafts_in_master"]=1637
    audit["existing_manual_first_pass_question_records"]=70
    audit["machine_drafts_in_canonical"]=1637
    audit["canonical_master_question_rows"]=1707
    audit["fully_verified_new_questions"]=0
    report=ROOT/"2026_first_paper_qa_report.json"
    qa=json.loads(report.read_text(encoding="utf-8"))
    qa["visual_first_pass_completed"]=10;qa["raw_machine_drafts_remaining"]=65
    qa["figure_assets_added"]=[qa.get("molecular_structure_image_q4")]+figures
    qa["next_visual_QA"]=list(range(11,26))
    write_csv(master,fields,rows);write_csv(paperspath,pf,papers)
    ld.write_text(json.dumps(ledger,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    aud.write_text(json.dumps(audit,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    report.write_text(json.dumps(qa,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print("PASS: Chemistry Q6-10 source-image first-pass, 4 graphic crops, first-pass total 70, raw machine remaining 1637, officially verified 0")
if __name__=="__main__":
    main()
