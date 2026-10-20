#!/usr/bin/env python3
"""Create a source-image QA work queue from existing master CSV, no OCR/DB writes.

Prioritize broken or image-only MCQs; distinguish likely numerical questions
from missing MCQ option text. Source question numbers in reconstructed JEE Main
are only heuristic for type and NEVER accepted as NTA question/option IDs.
Reviewed rows are excluded based on durable transcription status; no duplicates.
"""
import csv
import json
from collections import Counter, defaultdict
from pathlib import Path

ROOT=Path(__file__).resolve().parent
with (ROOT/"questions.csv").open(newline="",encoding="utf-8") as f:
    ROWS=list(csv.DictReader(f))
with (ROOT/"papers.csv").open(newline="",encoding="utf-8") as f:
    PAPERS={p["paper_id"]:p for p in csv.DictReader(f)}
LEDGER=json.loads((ROOT/"extraction_batch_ledger.json").read_text(encoding="utf-8"))
AUTO="existing_PDF_text_layer_candidate_not_visual_OCR"

def classify(r):
    page=int(r["source_pdf_page"] or 0)
    assert page>=1
    options=[r.get("option_"+c,"").strip() for c in "abcd"]
    num=int(r["global_index"] or 0)
    is_jee_main=r["exam"]=="jee_main"
    possible_numerical=(is_jee_main and num in set(range(21,26))|set(range(46,51))|set(range(71,76)))
    if r["exam"]=="jee_advanced" and 9<=num<=12:
        possible_numerical=True  # never definitive without source visual check
    problems=[]
    if not r["question_text"].strip():problems.append("missing_question_stem")
    if not all(options):
        problems.append("missing_MC_options_NEEDS_visual_QA" if not possible_numerical else "likely_numerical_answer_question_CHECK_type")
    if "source_page_contains_images" in r["extraction_issue"]:
        problems.append("page_contains_possible_formula_diagram_or_image_based_options")
    if any(x in r["extraction_issue"] for x in ("diagram_or_structure_possible","empty_option_or_image_only","missing_or_ambiguous_ABCD_options")):
        problems.append("source_parser_flagged_image_structure_or_option_mismatch")
    if len(r["question_text"].strip())<25:
        problems.append("short_or_garbled_stem")
    if "\\(" not in r["question_text"] and r["subject"] in ("Mathematics","Physics"):
        problems.append("math_LaTex_absent_check_original_not_necessarily_wrong")
    if r["exam"] in ("jee_main","neet_ug"):
        problems.append("official_NTA_question_ID_or_booklet_alignment_pending")
    pri=0 if "missing_question_stem" in problems or ("missing_MC_options_NEEDS_visual_QA" in problems) else 1 if ("short_or_garbled_stem" in problems or "source_parser_flagged_image_structure_or_option_mismatch" in problems) else 2
    return pri,problems,possible_numerical

def main():
    originals=[r for r in ROWS if r["transcription_method"]!=AUTO]
    pending=[r for r in ROWS if r["transcription_method"]==AUTO]
    assert len(ROWS)==1707 and len(originals)>=70 and len(originals)+len(pending)==1707
    ids=[r["question_id"] for r in pending]
    assert len(ids)==len(set(ids))
    assert set(ids).isdisjoint({r["question_id"] for r in originals})
    source_order=[p["paper_id"] for p in PAPERS.values() if p["year"]=="2026" and not p["status"].startswith("excluded")]
    lookup={pid:i for i,pid in enumerate(source_order)}
    data=[];issue_counts=Counter();by_paper=defaultdict(Counter)
    for r in pending:
        priority,issues,is_numeric=classify(r)
        entry={
            "question_id":r["question_id"],"paper_id":r["paper_id"],
            "source_question_number":int(r["global_index"]), # reconstructed position ONLY
            "source_pdf_page":int(r["source_pdf_page"]),
            "subject":r["subject"],"priority":priority,
            "possible_numerical":is_numeric,"issues":issues,
            "state":"RAW_MACHINE_DRAFT_NOT_VISUALLY_TRANSCRIBED",
        }
        data.append(entry)
        issue_counts.update(issues)
        by_paper[r["paper_id"]].update({f"priority_{priority}":1})
    # Keep contiguous subject/page groups within paper for efficient human visual
    # reading, while showing priority breakdown as metadata.
    data.sort(key=lambda x:(lookup.get(x["paper_id"],999),x["source_pdf_page"],x["source_question_number"],x["question_id"]))
    # Start actual active QA from the partly reviewed Jan21 paper rather than
    # repeating the already visually reviewed Chemistry Q1-5.
    active="JEEMAIN-2026-S1-2026-01-21-shift-1"
    active_entries=[e for e in data if e["paper_id"]==active]
    assert len(active_entries)==75-sum(r["paper_id"]==active and r["transcription_method"]!=AUTO for r in ROWS)
    assert min(e["source_question_number"] for e in active_entries)==11
    first_paper=next(p for p in PAPERS.values() if p["paper_id"]==active)
    assert int(first_paper["full_text_extracted"])==10
    result={
        "date":"2026-10-20",
        "master_source":"questions.csv",
        "independent_second_pass_verified_total":0,
        "manual_first_pass":len(originals),
        "machine_drafts_needing_visual_qa":len(pending),
        "no_database_writes":True,
        "active_paper":active,
        "next_review_range":"source Chemistry Q11-Q25, then Mathematics Q26-Q50, then Physics Q51-Q75",
        "caution":"This list prioritizes review. Heuristic numerical/source question numbering is not official NTA mapping. No answer keys have been assigned.",
        "issues":dict(issue_counts),
        "paper_priority_counts":{p:dict(n) for p,n in by_paper.items()},
        "active_paper_next_items":active_entries,
        "next_100_visual_QA_candidates":data[:100],
    }
    (ROOT/"2026_qa_priority_index.json").write_text(json.dumps(result,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print(json.dumps({
        "first_pass":len(originals),"pending":len(pending),"active_paper_pending":len(active_entries),
        "active_missing_mcq_options":sum("missing_MC_options_NEEDS_visual_QA" in e["issues"] for e in active_entries),
        "total_priority_zero":sum(e["priority"]==0 for e in data),
        "top_priority_issue_counts":dict(issue_counts)
    },ensure_ascii=False))
if __name__=="__main__":
    main()
