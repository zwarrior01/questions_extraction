#!/usr/bin/env python3
"""Move next 100 EXISTING 2026 machine drafts into ONE master CSV, without OCR reruns.

This is FAST DATA STAGING, *NOT verified transcription*. It consumes only the
existing source-linked JSONL review queue. All IDs are deterministic; any
question already in master is skipped or fails before writing. No remote API,
new PDF download, text extraction, Supabase, or figure generation is involved.

Invoke once per batch; the runner commits and pushes each batch atomically.
"""
import argparse
import csv
import hashlib
import io
import json
from pathlib import Path

ROOT=Path(__file__).resolve().parent
MASTER=ROOT/"questions.csv"
PAPERS=ROOT/"papers.csv"
PENDING=ROOT/"2026_candidates_pending_review.jsonl"
AUDIT=ROOT/"2026_candidate_audit.json"
LEDGER=ROOT/"extraction_batch_ledger.json"
TOTAL=1707

def load_csv(path):
    with path.open(newline="",encoding="utf-8") as f:
        r=csv.DictReader(f)
        return r.fieldnames,list(r)

def write_csv(path,header,rows):
    with path.open("w",newline="",encoding="utf-8") as f:
        w=csv.DictWriter(f,fieldnames=header)
        w.writeheader()
        w.writerows(rows)

def draft_id(row):
    paper=row["paper_id"]
    subject=row.get("subject_candidate","") or "UNKNOWN"
    num=int(row["question_number"])
    assert 1<=num<=180
    assert all(c.isalnum() or c in "-_" for c in paper)
    assert subject in ("Physics","Mathematics","Chemistry","Biology","UNKNOWN")
    return f"DRAFT-{paper}-{subject.upper()}-SRCQ{num:03d}"

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("--batch-size",type=int,default=100)
    args=ap.parse_args()
    assert 1<=args.batch_size<=100
    header,master=load_csv(MASTER)
    papercols,papers=load_csv(PAPERS)
    existing={r["question_id"] for r in master}
    assert len(master)==len(existing)
    queue=[json.loads(line) for line in PENDING.read_text(encoding="utf-8").splitlines() if line.strip()]
    assert len(master)+len(queue)==TOTAL,"Previously staged IDs or candidate queue inconsistent"
    ledger=json.loads(LEDGER.read_text(encoding="utf-8"))
    audit=json.loads(AUDIT.read_text(encoding="utf-8"))
    known_papers={p["paper_id"]:p for p in papers}
    if not queue:
        print("NO_PENDING_ROWS")
        return
    selected=queue[:args.batch_size]
    assert len(selected)==len({(c["paper_id"],c.get("subject_candidate"),c["question_number"]) for c in selected})
    drafted_ids=[draft_id(c) for c in selected]
    if any(i in existing for i in drafted_ids):
        raise ValueError("Already imported candidate in master; refuse to redo or overwrite")
    existing_batches=ledger.setdefault("machine_draft_batches",[])
    next_n=len(existing_batches)+1
    batch_id=f"2026-10-20-FAST-DRAFT-{next_n:04d}"
    assert all(x.get("id")!=batch_id for x in existing_batches)
    option_cols=("option_a","option_b","option_c","option_d")
    by_paper={}
    empty_stems=0
    complete_options=0
    for c,qid in zip(selected,drafted_ids):
        assert c.get("preview_only") is True
        assert "needs_independent_visual_qa" in c.get("qa_flags",[])
        p=known_papers[c["paper_id"]]
        assert p["year"]=="2026"
        assert p["status"]!="excluded_cancelled_original_exam_source_record_only"
        question=c.get("question_text_candidate","") or ""
        choices=c.get("option_candidates",[])
        assert isinstance(choices,list) and len(choices)==4
        flags=list(c.get("qa_flags",[]))
        if not question.strip():
            empty_stems+=1
            flags.append("blank_source_text_no_question_statement")
        if all(str(x).strip() for x in choices):
            complete_options+=1
        row={k:"" for k in header}
        subject=c.get("subject_candidate","") or ""
        src_number=int(c["question_number"])
        session="1" if p["paper_or_session"]=="btech-session-1" else "2" if p["paper_or_session"]=="btech-session-2" else ""
        row.update({
            "question_id":qid,
            "paper_id":c["paper_id"],
            "global_index":str(src_number),
            "subject":subject,
            "subject_question_number":"", # reconstruction numbering is NOT official NTA numbering
            "question_type":"unverified_mcq_candidate" if all(str(x).strip() for x in choices) else "unverified_question_type",
            "answer_type":"not_determined",
            "official_answer":"",
            "answer_source_status":"official_nta_option_id_or_booklet_mapping_pending",
            "solution_verification_status":"not_reviewed",
            "figure_status":"needs_source_page_visual_review",
            "pattern_status":"not_assessed",
            "verbatim_question_status":"machine_text_draft_NOT_transcribed_or_verified",
            "options_status":"unverified_raw_options_present" if all(str(x).strip() for x in choices) else "missing_or_ambiguous_image_options",
            "extraction_qa":"machine_draft_source_text_visual_QA_required",
            "source_question_pdf":c.get("source_pdf_url") or p.get("companion_question_pdf_url") or p.get("question_pdf_url") or "",
            "source_final_answer_key":p["final_key_pdf_url"],
            "publication_status":"draft_not_for_publication_or_production",
            "exam":p["exam"],"year":"2026","session":session,
            "shift":p["shift"],"paper":p["paper_or_session"],"exam_date":p["date"],
            "question_text":question,
            "option_a":str(choices[0]),"option_b":str(choices[1]),
            "option_c":str(choices[2]),"option_d":str(choices[3]),
            "text_review_status":"machine_unverified_visual_review_not_started",
            "figure_review_status":"pending",
            "mapping_review_status":"reconstructed_source_index_NOT_official_NTA_question_id",
            "copyright_status":p["copyright_status"],
            "reviewer_notes":"FAST DRAFT ONLY. Source reconstruction order/option labels may differ from NTA. Visual reading, math/chemical structure repair and correct official question/option ID matching required.",
            "source_pdf_page":str(c.get("source_pdf_page","")),
            "transcription_method":"existing_PDF_text_layer_candidate_not_visual_OCR",
            "transcription_passes":"0",
            "source_image_artifact_run":p.get("source_artifact_run",""),
            "extraction_issue":";".join(dict.fromkeys(flags)),
        })
        master.append(row)
        by_paper[c["paper_id"]]=by_paper.get(c["paper_id"],0)+1
    assert len(master)==len({r["question_id"] for r in master})
    new_queue=queue[len(selected):]
    assert len(master)+len(new_queue)==TOTAL
    if "machine_drafts_staged" not in papercols:
        papercols.append("machine_drafts_staged")
    for p in papers:
        if p["paper_id"] in by_paper:
            p["machine_drafts_staged"]=str(int(p.get("machine_drafts_staged","") or 0)+by_paper[p["paper_id"]])
            # Keep full_text_extracted separate: machine draft != completed transcription!
    prior_manual=int(audit.get("existing_manual_first_pass_question_records",0))
    assert prior_manual==60,"Known manual first-pass baseline changed; reconcile first"
    existing_batches.append({
        "id":batch_id,"status":"machine_drafts_staged_visual_QA_pending",
        "method":"move_existing_machine_candidates_to_master_no_PDF_or_OCR_rerun",
        "first_question_id":drafted_ids[0],"last_question_id":drafted_ids[-1],
        "question_ids":drafted_ids,"draft_count":len(drafted_ids),
        "source_papers":by_paper,
        "correct_answer_verified_count":0,
        "visual_transcription_verified_count":0,
        "source_candidates_with_four_nonempty_options":sum(all(str(x).strip() for x in c["option_candidates"]) for c in selected),
        "do_not_publish":True
    })
    ledger["totals"].update({
        "master_rows":len(master),"unverified_candidate_review_rows":len(new_queue),
        "total_positions":TOTAL,"queue_refresh_required":False,
        "machine_drafts_in_master":len(master)-prior_manual,
        "manual_first_pass_transcriptions":prior_manual,
        "independent_second_pass_completed":0
    })
    audit.update({
        "existing_manual_first_pass_question_records":prior_manual,
        "canonical_master_question_rows":len(master),
        "machine_drafts_in_canonical":len(master)-prior_manual,
        "machine_candidates_saved":len(new_queue),
        "expected_remaining_positions":len(new_queue),
        "total_accounted_positions":TOTAL,
        "remaining_position_gaps":0,
        "fully_verified_new_questions":0,
        "machine_batch_last_committed":batch_id,
        "machine_batch_last_size":len(selected),
        "machine_stage_status":"DRAFTS_ONLY_NOT_VISUALLY_VERIFIED",
        "qa_guard":"No official answers mapped; reconstructed question numbers and options require visual verification and NTA ID matches."
    })
    write_csv(MASTER,header,master)
    write_csv(PAPERS,papercols,papers)
    PENDING.write_text("".join(json.dumps(x,ensure_ascii=False)+"\n" for x in new_queue),encoding="utf-8")
    LEDGER.write_text(json.dumps(ledger,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    AUDIT.write_text(json.dumps(audit,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print(json.dumps({"batch":batch_id,"new_draft_rows":len(selected),"master_rows":len(master),"machine_drafts_in_master":len(master)-prior_manual,"manual_first_pass":prior_manual,"remaining_candidate_backlog":len(new_queue),"blank_source_stems_in_batch":empty_stems,"option_sets_present_in_batch":complete_options,"official_answers_mapped":0,"visual_QA_completed":0,"source_papers":by_paper},ensure_ascii=False))

if __name__=="__main__":
    main()
