"""Load reviewed single-answer PYQs into the production `questions` table.

    python load_pyq.py <chapter-pyq-dir> <selection.json> <explanations.json> <figure_urls.json>            # dry run
    python load_pyq.py ... --insert          # insert, link subtopics, write <chapter-pyq-dir>/loaded_manifest.json
    python load_pyq.py <chapter-pyq-dir> --rollback   # delete exactly the rows listed in loaded_manifest.json

Rows follow the promotion path in backend/services/verification_batch_service.py (same columns, normalize_latex,
no extra backslash doubling). The question text starts with the exam, year and question number; batch is
pyq_<exam>_<year>. Answers without an official final key, and any record with a review flag that is not just a note,
get verified = false and verification_data.needs_human_review = true. Uses SUPABASE_SERVICE_ROLE_KEY.
"""
import json
import os
import re
import sys
from datetime import datetime, timezone

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
sys.path.insert(0, ROOT)
L = "ABCD"
NOTE_FLAGS = {"convention_or_method_note", "paper_from_third_party_archive", "figure_cropped_from_official_paper"}


def ref(s):
    if s["exam"] == "JEE Main":
        d = datetime.strptime(s["date"], "%d %b %Y")
        return f"JEE Main {s['year']} ({d.day} {d:%b}, Shift {s['shift']}), Q.{s['question_number']}"
    if s["exam"].startswith("NEET"):
        return f"NEET (UG) {s['year']}, Q.{s['question_number']}"
    return f"{s['exam']} {s['year']}, Paper {s['paper']}, Q.{s['question_number']}"


def batch(s):
    ex = {"JEE Main": "jee_main", "JEE Advanced": "jee_advanced", "IIT-JEE": "iit_jee", "NEET (UG)": "neet"}[s["exam"]]
    return f"pyq_{ex}_{s['year']}"


def clean(text):
    text = re.sub(r"(?<=\d)·(?=\d)", ".", text)               # NEET booklets use a raised decimal point
    return text.replace("\\n", "\n").strip()


def build(pyq_dir, sel_path, expl_path, fig_path, overrides):
    from backend.services.verification_batch_service import normalize_latex
    P = {r["id"]: r for r in json.load(open(os.path.join(pyq_dir, "pyq.json")))}
    sel = json.load(open(sel_path))
    ex = {e["id"]: e for e in json.load(open(expl_path))}
    figs = json.load(open(fig_path)) if fig_path and os.path.exists(fig_path) else {}
    bench = {}
    bpath = os.path.join(pyq_dir, "..", "benchmark", "results.json")
    if os.path.exists(bpath):
        bench = {q["src_id"]: q for q in json.load(open(bpath))["questions"]}
    now = datetime.now(timezone.utc).isoformat()
    rows = []
    for item in sel:
        r = P[item["id"]]
        s = r["source"]
        idx = item["correct_index"]
        e = ex[item["id"]]
        flags = [f.split(":")[0] for f in r["review"]["flags"]]
        blocking = [f for f in flags if f not in NOTE_FLAGS]
        ov = overrides.get(item["id"], {})
        status = r["answer"]["status"]
        needs_review = bool(blocking) or status != "official" or bool(ov.get("needs_review"))
        b = bench.get(item["id"])
        diff = int(round(b["est_difficulty"])) if b and b.get("est_difficulty") else 3
        options = [clean(o) for o in r["options"]]
        remarks = ov.get("remarks") or ("Official answer key; answer reproduced by independent solves." if not needs_review
                                        else "Needs human review: " + ", ".join(sorted(set(blocking + ([f"answer {status}"] if status != "official" else [])))))
        fig = figs.get(item["id"])
        sources = [{"type": "past_paper", "title": ref(s), "url": s["paper_url"]}]
        if s.get("key_url"):
            sources.append({"type": "answer_key", "title": f"{ref(s)}: answer key", "url": s["key_url"]})
        row = {
            "question_text": normalize_latex(f"[{ref(s)}] {clean(r['stem'])}"),
            "question_type": "mcq",
            "correct_answer": normalize_latex(options[idx]),
            "question_data": normalize_latex({"options": options, "correct_answer": options[idx], "correct_option_index": idx}),
            "subtopic_id": r["subtopic"]["id"],
            "batch": batch(s),
            "media_url": fig["url"] if fig else None,
            "is_ai_generated": False,
            "is_simulation_only": False,
            "explanation": normalize_latex(e["explanation"]),
            "verified": not needs_review,
            "verification_data": {
                "status": "passed" if not needs_review else "needs_review",
                "history": [{"source": "pyq_pipeline", "status": "passed" if not needs_review else "needs_review",
                             "remarks": remarks, "timestamp": now}],
                "remarks": remarks,
                "source_kind": "pyq",
                "needs_human_review": needs_review,
                "regeneration_attempts": 0,
                "pyq": {"id": r["id"], "source": s, "answer_status": status,
                        "official_source": r["answer"].get("official_source"), "review_flags": r["review"]["flags"],
                        "answer_override": ov.get("answer_override")},
                "figure": {k: v for k, v in (fig or {}).items() if k != "url"} or None,
                "benchmark": {"quality": b["quality"], "est_difficulty": b["est_difficulty"]} if b else None,
                "explanation_check": {"verdict": e.get("verdict"), "changes": e.get("changes")},
            },
            "sources": sources,
            "required_keywords": e["required_keywords"],
            "difficulty_level": max(1, min(5, diff)),
            "section_label": "Section A",          # table default used by most rows; section_index is NOT NULL
            "section_index": 0,
        }
        rows.append(row)
    return rows


def main():
    a = sys.argv
    pyq_dir = a[1]
    man = os.path.join(pyq_dir, "loaded_manifest.json")
    from dotenv import load_dotenv
    for env in (os.path.join(ROOT, "backend", ".env"), os.path.join(ROOT, ".env")):
        load_dotenv(env)
    if "--rollback" in a:
        from supabase import create_client
        sb = create_client(os.environ["SUPABASE_URL"], os.environ["SUPABASE_SERVICE_ROLE_KEY"])
        ids = [x["id"] for x in json.load(open(man))["rows"]]
        sb.table("question_subtopics").delete().in_("question_id", ids).execute()
        sb.table("questions").delete().in_("id", ids).execute()
        print("deleted", len(ids))
        return
    overrides = json.load(open(os.path.join(pyq_dir, "load_overrides.json"))) if os.path.exists(os.path.join(pyq_dir, "load_overrides.json")) else {}
    rows = build(pyq_dir, a[2], a[3], a[4] if len(a) > 4 and not a[4].startswith("--") else None, overrides)
    if "--insert" not in a:
        json.dump(rows, open(os.path.join(pyq_dir, "load_preview.json"), "w"), indent=1, ensure_ascii=False)
        from collections import Counter
        print(len(rows), "rows (dry run)")
        print("batches:", dict(Counter(r["batch"] for r in rows)))
        print("verified:", dict(Counter(r["verified"] for r in rows)), "with figure:", sum(bool(r["media_url"]) for r in rows))
        return
    from supabase import create_client
    sb = create_client(os.environ["SUPABASE_URL"], os.environ["SUPABASE_SERVICE_ROLE_KEY"])
    res = sb.table("questions").insert(rows).execute()
    out = [{"id": d["id"], "pyq_id": d["verification_data"]["pyq"]["id"], "batch": d["batch"], "subtopic_id": d["subtopic_id"]}
           for d in res.data]
    sb.table("question_subtopics").upsert([{"question_id": x["id"], "subtopic_id": x["subtopic_id"]} for x in out]).execute()
    json.dump({"inserted_at": datetime.now(timezone.utc).isoformat(), "rows": out}, open(man, "w"), indent=1)
    print("inserted", len(out), "rows; manifest:", man)


if __name__ == "__main__":
    main()
