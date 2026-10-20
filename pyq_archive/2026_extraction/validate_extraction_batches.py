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
    assert audit["existing_manual_first_pass_question_records"]==len(questions)
    assert audit["machine_candidates_saved"]==len(machine)
    assert ledger["totals"]["master_rows"]==len(questions)
    assert ledger["totals"]["unverified_candidate_review_rows"]==len(machine)
    assert ledger["totals"]["queue_refresh_required"] is False
    assert all(x["preview_only"] is True for x in machine)
    canonical_by_id={x["question_id"]:x for x in questions}
    stable_advanced={(x["paper_id"],x["subject"],int(x["subject_question_number"]))
                     for x in questions if x["paper_id"]=="JEEADV-2026-P2"}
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
    advanced_count=sum(q["paper_id"]=="JEEADV-2026-P2" for q in questions)
    paper=next(p for p in papers if p["paper_id"]=="JEEADV-2026-P2")
    assert int(paper["full_text_extracted"])==advanced_count
    assert paper["figures_cropped"]=="1"
    assert paper["answers_indexed"]=="11"
    assert all(p["status"]!="finished" for p in papers)
    print(f"PASS: {len(questions)} canonical first-pass rows, {len(machine)} pending candidates, "
          f"{len(ledger['batches'])} completed batch(es), no duplicate IDs, "
          "figures present, official answer key preserved, 0 second-pass completed.")
if __name__=="__main__":
    main()
