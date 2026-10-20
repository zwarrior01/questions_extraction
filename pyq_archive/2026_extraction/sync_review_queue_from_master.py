#!/usr/bin/env python3
"""Fast, idempotent 2026 QA queue reconciliation; NO PDF/OCR re-extraction.

Only removes stale JEE Advanced candidate positions that have stable official
subject/question numbers AND were already directly transcribed into questions.csv.
A reconstructed JEE Main/NEET question number is never presumed to equal the
official NTA question ID. Reads existing JSONL rather than redoing PDF parsing.
"""
import csv
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent
MASTER=ROOT/"questions.csv"
QUEUE=ROOT/"2026_candidates_pending_review.jsonl"
AUDIT=ROOT/"2026_candidate_audit.json"
LEDGER=ROOT/"extraction_batch_ledger.json"

def main():
    with MASTER.open(newline="",encoding="utf-8") as f:
        master=list(csv.DictReader(f))
    ids=[r["question_id"] for r in master]
    assert len(ids)==len(set(ids)), "Duplicate canonical question_id"
    assert len(master)<=1707
    known_advanced={(r["paper_id"],r["subject"],int(r["subject_question_number"]))
                    for r in master if r["paper_id"]=="JEEADV-2026-P2" and r["subject_question_number"].isdigit()}
    queue=[json.loads(s) for s in QUEUE.read_text(encoding="utf-8").splitlines() if s.strip()]
    still_pending=[]
    removed=[]
    for r in queue:
        # Only JEE Advanced uses a source numbering proven to match official PDF.
        # Do NOT match third-party JEE Main numbers to official IDs.
        key=(r["paper_id"],r.get("subject_candidate"),int(r["question_number"]))
        if r["paper_id"]=="JEEADV-2026-P2" and key in known_advanced:
            removed.append(key)
        else:
            assert r["preview_only"] is True
            assert "needs_independent_visual_qa" in r["qa_flags"]
            still_pending.append(r)
    identifiers=[(x["paper_id"],x.get("subject_candidate"),x["question_number"]) for x in still_pending]
    assert len(identifiers)==len(set(identifiers)), "Duplicate draft candidate"
    assert len(master)+len(still_pending)==1707, (
        f"Master {len(master)} + remaining {len(still_pending)} != 1707; "
        "manual reconciliation needed. Never delete unexplained candidate."
    )
    ledger=json.loads(LEDGER.read_text(encoding="utf-8"))
    for batch in ledger["batches"]:
        if batch["status"].startswith("first_pass"):
            assert all(ids.count(qid)==1 for qid in batch["question_ids"]), (
                f"Completed batch contains missing/duplicate ID: {batch['id']}"
            )
    audit=json.loads(AUDIT.read_text(encoding="utf-8"))
    audit["existing_manual_first_pass_question_records"]=sum(x["transcription_method"]!="existing_PDF_text_layer_candidate_not_visual_OCR" for x in master)
    audit["machine_drafts_in_canonical"]=len(master)-audit["existing_manual_first_pass_question_records"]
    audit["canonical_master_question_rows"]=len(master)
    audit["machine_candidates_saved"]=len(still_pending)
    audit["expected_remaining_positions"]=len(still_pending)
    audit["total_accounted_positions"]=len(master)+len(still_pending)
    audit["remaining_position_gaps"]=0
    audit["fully_verified_new_questions"]=0
    audit["queue_last_reconciled_utc_date"]="2026-10-20"
    audit["queue_reconciliation_method"]="removed only previously transcribed JEE Advanced stable source indices; no OCR or PDF re-extraction"
    audit["review_queue_removed_completed_indices"]=[
        {"paper_id":pid,"subject":subject,"question_number":num}
        for pid,subject,num in removed
    ]
    ledger["totals"].update({
        "master_rows":len(master),
        "unverified_candidate_review_rows":len(still_pending),
        "total_positions":1707,
        "independent_second_pass_completed":0,
        "queue_refresh_required":False,
    })
    QUEUE.write_text("".join(json.dumps(x,ensure_ascii=False)+"\n" for x in still_pending),encoding="utf-8")
    AUDIT.write_text(json.dumps(audit,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    LEDGER.write_text(json.dumps(ledger,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print(f"Reconciled {len(master)} canonical first-pass records + "
          f"{len(still_pending)} unverified queued candidates; "
          f"removed {len(removed)} already-transcribed Advanced positions. "
          "No PDF rerun or duplicate question creation.")
if __name__=="__main__":
    main()
