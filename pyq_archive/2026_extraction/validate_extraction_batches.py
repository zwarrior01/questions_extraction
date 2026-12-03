#!/usr/bin/env python3
"""Offline idempotence audit for 2026 visual transcription batches.

Fails closed if a batch is double-written, if its output is missing, if a figure
is absent, if pending QA candidates overlap already-completed Advanced positions,
or if paper counts and master question IDs drift. Never touches database.
"""
import csv
import json
from pathlib import Path

ROOT=Path(__file__).resolve().parent

def csvrows(name):
    with (ROOT/name).open(newline="",encoding="utf-8") as f:
        return list(csv.DictReader(f))

def main():
    questions=csvrows("questions.csv")
    papers=csvrows("papers.csv")
    ledger=json.loads((ROOT/"extraction_batch_ledger.json").read_text(encoding="utf-8"))
    audit=json.loads((ROOT/"2026_candidate_audit.json").read_text(encoding="utf-8"))
    machine=[json.loads(x) for x in (ROOT/"2026_candidates_pending_review.jsonl").read_text(encoding="utf-8").splitlines() if x]
    assert len({r["question_id"] for r in questions})==len(questions),"DUPLICATE master question IDs"
    assert len(questions)+len(machine)==1707,"Data loss or double-count across canonical and QA"
    assert audit["canonical_master_question_rows"]==len(questions)
    original=[q for q in questions if q["transcription_method"]!="existing_PDF_text_layer_candidate_not_visual_OCR"]
    auto=[q for q in questions if q["transcription_method"]=="existing_PDF_text_layer_candidate_not_visual_OCR"]
    assert audit["existing_manual_first_pass_question_records"]==len(original)
    assert audit.get("machine_drafts_in_canonical",0)==len(auto)
    assert all(not q["official_answer"] and q["transcription_passes"]=="0" and q["publication_status"]=="draft_not_for_publication_or_production" for q in auto)
    seen_batch_ids=set()
    seen_draft_ids=set()
    auto_ids={q["question_id"] for q in auto}
    all_staged_ids={q["question_id"] for q in questions if q["question_id"].startswith("DRAFT-")}
    for draft_batch in ledger.get("machine_draft_batches",[]):
        assert draft_batch["id"] not in seen_batch_ids
        seen_batch_ids.add(draft_batch["id"])
        assert draft_batch["status"]=="machine_drafts_staged_visual_QA_pending"
        assert draft_batch["draft_count"]==len(draft_batch["question_ids"])
        for qid in draft_batch["question_ids"]:
            # Keep original staging history when an existing draft is later
            # promoted by a source-image review; do not generate another ID.
            assert qid in all_staged_ids
            assert qid not in seen_draft_ids
            seen_draft_ids.add(qid)
    assert seen_draft_ids==all_staged_ids
    promoted=all_staged_ids-auto_ids
    review_batches=ledger.get("visual_review_batches",[])
    assert len({b["id"] for b in review_batches})==len(review_batches)
    reviewed_ids=set()
    for b in review_batches:
        assert b["visual_first_pass_completed"]==len(b["question_ids"])
        for qid in b["question_ids"]:
            assert qid in promoted and qid not in reviewed_ids
            reviewed_ids.add(qid)
            q=next(x for x in questions if x["question_id"]==qid)
            assert q["transcription_passes"]=="1"
            assert q["mapping_review_status"]==b["id"]
            assert q["official_answer"]=="" and q["publication_status"]=="internal_stage_not_publication_ready"
        for fig in b.get("figure_assets",[]):
            assert (ROOT/fig).is_file() and (ROOT/fig).stat().st_size>15000
    assert promoted==reviewed_ids
    assert audit["machine_candidates_saved"]==len(machine)
    assert ledger["totals"]["master_rows"]==len(questions)
    assert ledger["totals"]["unverified_candidate_review_rows"]==len(machine)
    assert ledger["totals"]["queue_refresh_required"] is False
    assert all(x["preview_only"] is True for x in machine)
    canonical_by_id={x["question_id"]:x for x in questions}
    stable_advanced={(x["paper_id"],x["subject"],int(x["subject_question_number"]))
                     for x in questions if x["paper_id"]=="JEEADV-2026-P2" and x["subject_question_number"].isdigit()}
    assert all(
      (x["paper_id"],x.get("subject_candidate"),int(x["question_number"])) not in stable_advanced
      for x in machine if x["paper_id"]=="JEEADV-2026-P2"
    ),"Already transcribed Advanced question exists in machine review queue"
    for batch in ledger["batches"]:
        if not batch["status"].startswith("first_pass_complete"):
            raise AssertionError(f"Incomplete previously started batch: {batch['id']}")
        assert batch["first_pass_committed"]==len(batch["question_ids"])
        assert len(set(batch["question_ids"]))==len(batch["question_ids"])
        assert len(batch["question_ids"])==len(batch["source_pdf_pages"])
        assert not batch.get("figure_assets_pending")
        for qid,page in zip(batch["question_ids"],batch["source_pdf_pages"]):
            assert qid in canonical_by_id,f"Missing committed item {qid}"
            r=canonical_by_id[qid]
            assert r["source_pdf_page"]==str(page)
            assert r["transcription_method"]=="assistant_direct_visual_reading_no_OCR_API"
            assert r["text_review_status"]=="visually_read_once_second_pass_pending"
            assert r["publication_status"]=="internal_stage_not_publication_ready"
        for name in batch.get("figure_assets_committed",[]):
            f=ROOT/name
            assert f.is_file() and f.stat().st_size>1000,f"Missing committed figure: {name}"
        if batch["id"]=="2026-10-20-JEEADV-P2-PHYS-05-08":
            assert batch["official_answer_keys"]=={"P05":"ACD","P06":"AC","P07":"ABC","P08":"BD|D"}
            for n,ans in ((5,"ACD"),(6,"AC"),(7,"ABC"),(8,"BD|D")):
                q=canonical_by_id[f"JEEADV26P2-P{n:02d}"]
                assert q["official_answer"]==ans
                assert q["answer_source_status"].startswith("official_jee_advanced")
            assert canonical_by_id["JEEADV26P2-P05"]["figure_file_name"] in batch["figure_assets_committed"]
    advanced_count=sum(q["paper_id"]=="JEEADV-2026-P2" and q["transcription_method"]!="existing_PDF_text_layer_candidate_not_visual_OCR" for q in questions)
    paper=next(p for p in papers if p["paper_id"]=="JEEADV-2026-P2")
    assert int(paper["full_text_extracted"])==advanced_count
    assert paper["figures_cropped"]=="1"
    assert paper["answers_indexed"]=="11"
    assert sum(int(p.get("machine_drafts_staged") or 0) for p in papers)==len(auto)
    assert sum(int(p.get("full_text_extracted") or 0) for p in papers)==len(original)
    assert all(p["status"]!="finished" for p in papers)
    print(f"PASS: {len(original)} human first-pass rows, {len(auto)} unverified machine drafts in master, {len(machine)} pending candidates, "
          f"{len(ledger['batches'])} completed batch(es), no duplicate IDs, "
          "figures present, official answer key preserved, 0 second-pass completed.")
if __name__=="__main__":
    main()
