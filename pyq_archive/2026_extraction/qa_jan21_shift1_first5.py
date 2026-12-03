#!/usr/bin/env python3
"""Native visual-reading correction batch: JEE Main 2026 Jan 21 shift 1 Chemistry Q1-5.

Five questions were read against actual rendered source page images (pages 2-3).
This script merely applies those human-vision-reviewed transcriptions, crops
Q4's image-only molecular structures, and records a durable QA checkpoint.
It NEVER uses OCR, guesses official NTA question IDs, changes official answers,
accesses Supabase or marks an independent second-pass QA as complete.

Idempotence: if all five target records already have this review batch ID,
the program validates and exits without rewriting. Mixed states fail closed.
"""
import csv
import hashlib
import json
import os
from pathlib import Path
import fitz

ROOT=Path(__file__).resolve().parent
MASTER=ROOT/"questions.csv"
PAPERS=ROOT/"papers.csv"
LEDGER=ROOT/"extraction_batch_ledger.json"
AUDIT=ROOT/"2026_candidate_audit.json"
PAPER="JEEMAIN-2026-S1-2026-01-21-shift-1"
BATCH="2026-10-20-JAN21-SHIFT1-CHEM-VISION-Q01-Q05"
FIGURE="jee_main_2026_jan21_shift1_chem_q04_structures.png"
STEMS=[
    r"""Consider the following reactions.
\(\mathrm{PbCl_2+K_2CrO_4\longrightarrow A+2KCl}\).
(Hot solution) \(\mathrm{A+NaOH\longrightarrow B+Na_2CrO_4}\).
\(\mathrm{PbSO_4+4CH_3COONH_4\longrightarrow (NH_4)_2SO_4+X}\).
In the above reactions, A, B and X are respectively.""",
    r"""Given below are two statements:
Statement I: Among \([\mathrm{Cu(NH_3)_4}]^{2+}\), \([\mathrm{Ni(en)_3}]^{2+}\), \([\mathrm{Ni(NH_3)_6}]^{2+}\) and \([\mathrm{Mn(H_2O)_6}]^{2+}\), \([\mathrm{Mn(H_2O)_6}]^{2+}\) has the maximum number of unpaired electrons.
Statement II: The number of pairs among \(\{[\mathrm{NiCl_4}]^{2-},[\mathrm{Ni(CO)_4}]\}\), \(\{[\mathrm{NiCl_4}]^{2-},[\mathrm{Ni(CN)_4}]^{2-}\}\) and \(\{[\mathrm{Ni(CO)_4}],[\mathrm{Ni(CN)_4}]^{2-}\}\) that contain only diamagnetic species is two.
In the light of the above statements, choose the correct answer from the options given below.""",
    r"""An organic compound (P) on treatment with aqueous ammonia under hot condition forms compound (Q), which on heating with \(\mathrm{Br_2}\) and KOH forms compound (R) having molecular formula \(\mathrm{C_6H_7N}\). Names of P, Q and R respectively are.""",
    "From the following, the least stable structure is: [Options A–D are four molecular resonance/charge structures in the attached source figure.]",
    r"""Identify the correct statements.
A. Arginine and Tryptophan are essential amino acids.
B. Histidine does not contain a heterocyclic ring in its structure.
C. Proline is a six-membered cyclic ring amino acid.
D. Glycine does not have a chiral centre.
E. Cysteine has characteristic feature of side chain as \(\mathrm{MeS-CH_2-CH_2-}\).
Choose the correct answer from the options given below.""",
]
OPTIONS=[
[
r"\(\mathrm{Na_2[Pb(OH)_2]}\), \(\mathrm{PbCrO_4}\) and \(\mathrm{[Pb(NH_3)_4]SO_4}\)",
r"\(\mathrm{Na_2[Pb(OH)_2]}\), \(\mathrm{PbCrO_4}\) and \(\mathrm{(NH_4)_2[Pb(CH_3COO)_4]}\)",
r"\(\mathrm{PbCrO_4}\), \(\mathrm{Na_2[Pb(OH)_4]}\) and \(\mathrm{(NH_4)_2[Pb(CH_3COO)_4]}\)",
r"\(\mathrm{PbCrO_4}\), \(\mathrm{Na_2[Pb(OH)_4]}\) and \(\mathrm{[Pb(NH_3)_4]SO_4}\)",
],
[
"Statement I is false but Statement II is true",
"Both Statement I and Statement II are false",
"Both Statement I and Statement II are true",
"Statement I is true but Statement II is false",
],
[
"Toluic acid, methylbenzamide, 2-methylaniline",
"Benzoic acid, benzamide, aniline",
"Benzoic acid, 4-methylbenzamide, 4-methylaniline",
"Phenylethanoic acid, phenylethanamide, benzamine",
],
["Refer to attached figure: molecular structure A","Refer to attached figure: molecular structure B","Refer to attached figure: molecular structure C","Refer to attached figure: molecular structure D"],
[
"C and D only",
"A and D only",
"C and E only",
"B and E only",
],
]
PROVISIONAL=["C","D","B","","B"]
PAGES=[2,2,2,3,3]

def read_csv(p):
    with p.open(newline="",encoding="utf-8") as f:
        r=csv.DictReader(f)
        return r.fieldnames,list(r)
def write_csv(p,h,rows):
    with p.open("w",newline="",encoding="utf-8") as f:
        writer=csv.DictWriter(f,fieldnames=h)
        writer.writeheader()
        writer.writerows(rows)

def main():
    h,rows=read_csv(MASTER)
    ph,papers=read_csv(PAPERS)
    ledger=json.loads(LEDGER.read_text(encoding="utf-8"))
    audit=json.loads(AUDIT.read_text(encoding="utf-8"))
    idmap={r["question_id"]:r for r in rows}
    assert len(idmap)==len(rows)==1707
    ids=[f"DRAFT-{PAPER}-CHEMISTRY-SRCQ{n:03d}" for n in range(1,6)]
    assert all(qid in idmap for qid in ids)
    done=[idmap[qid].get("mapping_review_status","")==BATCH for qid in ids]
    if all(done):
        assert all(idmap[x]["transcription_passes"]=="1" for x in ids)
        assert (ROOT/FIGURE).is_file()
        print("ALREADY_COMPLETED",BATCH,"five corrected IDs; no reprocessing")
        return
    if any(done):
        raise RuntimeError("Partial prior batch detected: reconcile ledger instead of overwriting")
    assert all(idmap[x]["transcription_method"]=="existing_PDF_text_layer_candidate_not_visual_OCR" and idmap[x]["transcription_passes"]=="0" for x in ids)
    qa_batches=ledger.setdefault("visual_review_batches",[])
    assert BATCH not in {b["id"] for b in qa_batches}

    paper=next(p for p in papers if p["paper_id"]==PAPER)
    source=Path(os.environ["RUNNER_TEMP"])/"source.pdf"
    assert source.is_file()
    assert source.read_bytes()[:4]==b"%PDF"
    expected=paper["source_pdf_sha256"]
    actual=hashlib.sha256(source.read_bytes()).hexdigest()
    assert len(expected)==64 and expected==actual,(expected,actual)
    with fitz.open(source) as doc:
        assert len(doc)==24
        # Original full-page visualization was 1.3x; crop directly from the
        # same physical page region at 2.0x for higher-resolution structure QA.
        box=fitz.Rect(30,103,369,572)
        pix=doc[2].get_pixmap(matrix=fitz.Matrix(2,2),clip=box,alpha=False)
        out=ROOT/FIGURE
        if not out.exists():
            pix.save(out)
    assert (ROOT/FIGURE).stat().st_size>15000

    for n,qid in enumerate(ids,1):
        q=idmap[qid]
        opt=OPTIONS[n-1]
        q["question_text"]=STEMS[n-1]
        for letter,value in zip("abcd",opt):
            q["option_"+letter]=value
        q["verbatim_question_status"]="visual_first_pass_transcribed_second_pass_pending"
        q["options_status"]="visually_read_source_image_first_pass_image_option_linked" if n==4 else "visually_read_source_image_first_pass"
        q["text_review_status"]="native_vision_visual_first_pass_second_pass_pending"
        q["transcription_method"]="assistant_direct_visual_reading_no_OCR_API"
        q["transcription_passes"]="1"
        q["mapping_review_status"]=BATCH
        q["publication_status"]="internal_stage_not_publication_ready"
        q["source_pdf_page"]=str(PAGES[n-1])
        q["extraction_qa"]="source_image_visual_first_pass_second_pass_and_official_NTA_ID_match_pending"
        q["answer_type"]="single_option"
        q["question_type"]="single_correct"
        q["answer_source_status"]="NTA_official_correct_option_ID_not_matched_to_reconstructed_question"
        q["official_answer"]="" # NEVER infer official letter from reconstruct!
        q["solution_verification_status"]="independently_reasoned_provisional_"+PROVISIONAL[n-1] if PROVISIONAL[n-1] else "not_independently_solved"
        q["extraction_issue"]="second_independent_visual_QA_pending;exact_NTA_question_option_ID_match_pending"+(";molecular_structure_image_required" if n==4 else "")
        q["reviewer_notes"]="Native vision source image page "+str(PAGES[n-1])+". "+(
            f"Independent preliminary reasoning suggests choice {PROVISIONAL[n-1]}, NOT official-key verified."
            if PROVISIONAL[n-1] else "No provisional answer assigned; molecular-structure options image-dependent."
        )
        if n==4:
            q["figure_file_name"]=FIGURE
            q["figure_page"]="3"
            q["figure_status"]="image_options_cropped_pending_independent_figure_QA"
            q["figure_review_status"]="native_vision_first_pass_crop_committed_second_pass_pending"
            q["figure_crop_bbox"]="page3 PDF points 30,103,369,572 at 2x"
        else:
            q["figure_status"]="no_separate_diagram_required_first_pass"
            q["figure_review_status"]="not_applicable"
    assert int(paper["full_text_extracted"])==0
    assert int(paper["machine_drafts_staged"])==75
    paper["full_text_extracted"]="5"
    paper["machine_drafts_staged"]="70"
    paper["figures_cropped"]="1"
    paper["status"]="5_visual_first_pass_70_raw_drafts_official_ID_mapping_second_QA_pending"
    qa_batches.append({
        "id":BATCH,"paper_id":PAPER,"question_ids":ids,"source_pdf_pages":PAGES,
        "status":"5_visual_first_pass_source_images_reviewed_second_pass_pending",
        "visual_first_pass_completed":5,"independent_second_pass_completed":0,
        "official_nta_answer_ids_confirmed":0,"figure_assets":[FIGURE],
        "source_sha256":expected,
        "provisional_reasoned_option_letters":dict(zip(ids,PROVISIONAL)),
        "do_not_publish":True,
    })
    ledger["totals"]["master_rows"]=1707
    ledger["totals"]["manual_first_pass_transcriptions"]=65
    ledger["totals"]["machine_drafts_in_master"]=1642
    ledger["totals"]["independent_second_pass_completed"]=0
    audit["existing_manual_first_pass_question_records"]=65
    audit["machine_drafts_in_canonical"]=1642
    audit["canonical_master_question_rows"]=1707
    audit["fully_verified_new_questions"]=0
    qa_path=ROOT/"2026_first_paper_qa_report.json"
    report={
        "paper_id":PAPER,"status":"PARTIAL_VISUAL_QA_IN_PROGRESS",
        "source":"third_party_examgoal_reconstruction_not_NTA_original",
        "source_sha256":expected,
        "total_question_positions":75,"visual_first_pass_completed":5,"raw_machine_drafts_remaining":70,
        "independent_second_pass_verified":0,"official_NTA_question_option_ID_mappings_verified":0,
        "molecular_structure_image_q4":FIGURE,
        "initial_machine_option_sets_with_four_nonempty_text_fields":31,
        "initial_question_positions_with_incomplete_option_text":44,
        "known_source_issues":["reactions and chemical formulae missing from raw Q1 draft","coordination complexes and charge notation missing from raw Q2","chemical labels and formula missing from raw Q3","Q4 molecular structures entirely image-based","Q5 sulphur-containing side chain missing from text"],
        "next_visual_QA":list(range(6,26)),
        "answer_policy":"do not copy provisional letters into official_answer before matching official NTA question IDs and option IDs",
        "production_data_modified":False,
    }
    write_csv(MASTER,h,rows)
    write_csv(PAPERS,ph,papers)
    LEDGER.write_text(json.dumps(ledger,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    AUDIT.write_text(json.dumps(audit,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    qa_path.write_text(json.dumps(report,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print(json.dumps({"batch":BATCH,"visually_transcribed":5,"prior_manual_first_pass":60,"new_manual_first_pass":65,"remaining_machine_drafts":1642,"independent_second_pass_verified":0,"paper_unreviewed":70,"figure":FIGURE},ensure_ascii=False))

if __name__=="__main__":
    main()
