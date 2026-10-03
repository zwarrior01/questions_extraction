"""
NCERT Exemplar practice in a chapter's notes, and the facts the notes must teach for it.

    python experiments/notes_gen/exemplar_practice.py <chapter_id>            report only
    python experiments/notes_gen/exemplar_practice.py <chapter_id> --write    also write the practice blocks

1. Practice: every exemplar question of the chapter that is in the current NCERT (questions.batch = 'exemplar',
   verification_data.out_of_current_ncert not set) goes into a `practice` block of the subtopic it is filed under,
   placed just before that subtopic's check. MCQ / true-false items are answered like the check; written items are
   drafted and compared with the model answer. Each item keeps its questions.id (`qid`). Re-running replaces the blocks.
2. Coverage: Muse reads each subtopic's note text with its practice questions and lists the facts a question needs
   that the note does not teach. Those are for a person to add to the note (base notes are never edited by a model).
Then publish the notes as usual (chapter_notes.py <id> --store-only) after review.
"""
import json
import os
import re
import sys
from concurrent.futures import ThreadPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, ROOT)
from dotenv import load_dotenv  # noqa: E402

load_dotenv(os.path.join(ROOT, "backend", ".env"))
from backend.services.chapter_sources import exemplar_session_id  # noqa: E402
from backend.services.supabase_service import get_supabase_client  # noqa: E402

NOTES = os.path.join(ROOT, "frontend", "notes", "data", "chapters")
SECTION = {"MCQ": "MCQ", "MCQ II": "MCQ", "VSA": "Very short", "SA": "Short answer", "LA": "Long answer"}


def exemplar_rows(chapter_id: str) -> list:
    sid = exemplar_session_id(chapter_id)
    rows = get_supabase_client().table("questions").select(
        "id,question_type,question_text,question_data,explanation,subtopic_id,verification_data").eq("batch", "exemplar").execute().data
    return [r for r in rows or [] if (r.get("verification_data") or {}).get("source_session_id") == sid
            and not (r.get("verification_data") or {}).get("out_of_current_ncert")]


def _num(r: dict) -> str:
    return str((r.get("verification_data") or {}).get("source_question_number") or "")


def _order(r: dict):
    sec, _, num = _num(r).rpartition(" ")
    return (list(SECTION).index(sec) if sec in SECTION else 9, [int(x) for x in re.findall(r"\d+", num)])


def _src(r: dict) -> str:
    sec, _, num = _num(r).rpartition(" ")
    return f"Exemplar {SECTION.get(sec, sec)} {num.split('-')[0]}".strip()


def italiciser(notes: list):
    """Scientific names the notes print in *italics* are italicised in the questions too."""
    names = sorted({m for n in notes for m in re.findall(r"(?<!\*)\*([A-Z][a-z]+(?: [a-z]+)?)\*(?!\*)", json.dumps(n, ensure_ascii=False))},
                   key=len, reverse=True)

    def ital(s: str) -> str:
        for name in names:
            s = re.sub(r"(?<![*\w])" + re.escape(name) + r"(?![*\w])", f"*{name}*", s)
        return s
    return ital


def practice_items(rows: list, ital) -> dict:
    by_sub = {}
    for r in sorted(rows, key=_order):
        b = by_sub.setdefault(r["subtopic_id"], {"questions": [], "written": []})
        item = {"id": "exm-" + r["id"][:8], "qid": r["id"], "src": _src(r), "q": ital(r["question_text"])}
        qd, ex = r.get("question_data") or {}, r.get("explanation") or {}
        why = ital(" ".join([ex.get("summary") or ""] + [s.get("text") or "" for s in ex.get("steps") or []][:2]).strip())
        if r["question_type"] == "mcq" and qd.get("correct_answer") in (qd.get("options") or []):
            b["questions"].append({**item, "options": [ital(o) for o in qd["options"]],
                                   "answer": qd["options"].index(qd["correct_answer"]), "why": why})
        elif r["question_type"] == "tof":
            b["questions"].append({**item, "options": ["True", "False"], "answer": 0 if qd.get("correct_answer") == "True" else 1,
                                   "why": why})
        elif r["question_type"] == "mtf" and qd.get("correct_answer") in (qd.get("options") or []):
            cols = "; ".join(f"{c.get('id')}. {c.get('text')}" for c in qd.get("column_a") or qd.get("left_column") or [])
            cols2 = "; ".join(f"{c.get('id')}. {c.get('text')}" for c in qd.get("column_b") or qd.get("right_column") or [])
            b["questions"].append({**item, "q": item["q"] + f" Column I: {ital(cols)}. Column II: {ital(cols2)}.",
                                   "options": qd["options"], "answer": qd["options"].index(qd["correct_answer"]), "why": why})
        else:
            b["written"].append({**item, "answer": ital(str(qd.get("correct_answer") or ""))})
    return by_sub


def note_files(chapter_id: str) -> list:
    d = os.path.join(NOTES, chapter_id)
    return sorted(os.path.join(d, f) for f in os.listdir(d) if f.endswith(".note.json"))


def write_practice(chapter_id: str, by_sub: dict) -> dict:
    placed = {}
    for path in note_files(chapter_id):
        note = json.load(open(path, encoding="utf-8"))
        for s in note["subtopics"]:
            s["blocks"] = [b for b in s["blocks"] if b.get("type") != "practice"]
            p = by_sub.get(s["id"])
            if not p:
                continue
            blk = {"id": f"exm-{s['key'][:24]}", "type": "practice", "level": "more", "source": "NCERT Exemplar",
                   "questions": p["questions"], "written": p["written"]}
            i = next((k for k, b in enumerate(s["blocks"]) if b.get("type") == "check"), len(s["blocks"]))
            s["blocks"].insert(i, blk)
            placed[s["id"]] = len(p["questions"]) + len(p["written"])
        json.dump(note, open(path, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    return placed


COVERAGE_PROMPT = """Below is the study note for one topic, and practice questions with their answers. Students read ONLY this
note. For each question, decide whether the note teaches every fact needed to answer it correctly.

NOTE:
{note}

QUESTIONS:
{questions}

Return ONLY JSON: {{"items": [{{"id": "E1", "covered": true | false, "missing": "the exact fact the note must add" ("" if covered)}}]}}"""


def note_text(note: dict) -> str:
    """The whole topic's note: a student reads the topic, so a fact taught in another subtopic counts."""
    keep = ("text", "term", "items", "rows", "columns", "caption", "title")
    blocks = (note.get("intro") or []) + [b for s in note["subtopics"] for b in s["blocks"]]
    txt = " ".join(json.dumps({k: b.get(k) for k in keep if b.get(k)}, ensure_ascii=False)
                   for b in blocks if b.get("type") not in ("check", "practice"))
    return re.sub(r"\{\{[^|}]*\|([^}]*)\}\}", r"\1", txt)


def coverage(chapter_id: str, by_sub: dict, rows: list) -> list:
    from backend.services.exemplar_v2 import _muse
    by_id = {r["id"]: r for r in rows}
    jobs = []
    for path in note_files(chapter_id):
        note = json.load(open(path, encoding="utf-8"))
        for s in note["subtopics"]:
            p = by_sub.get(s["id"])
            if p:
                jobs.append((note, s, p["questions"] + p["written"]))

    def one(job):
        note, s, items = job
        qs = "\n".join(f"E{i} {it['q']}\n   Answer: {it['options'][it['answer']] if 'options' in it else it['answer']}"
                       for i, it in enumerate(items, 1))
        got = _muse([{"type": "text", "text": COVERAGE_PROMPT.format(note=note_text(note), questions=qs)}], "Exemplar coverage")
        res = got.get("items") if isinstance(got, dict) else got
        return [{"subtopic": s["name"], "src": items[int(re.sub(r"\D", "", str(x.get("id"))) or 0) - 1]["src"],
                 "missing": x.get("missing")} for x in res or []
                if isinstance(x, dict) and not x.get("covered") and 0 < int(re.sub(r"\D", "", str(x.get("id"))) or 0) <= len(items)]

    with ThreadPoolExecutor(4) as ex:
        return [g for gaps in ex.map(one, jobs) for g in gaps]


def main():
    chapter_id = sys.argv[1]
    rows = exemplar_rows(chapter_id)
    notes = [json.load(open(p, encoding="utf-8")) for p in note_files(chapter_id)]
    note_subs = {s["id"] for n in notes for s in n["subtopics"]}
    by_sub = practice_items(rows, italiciser(notes))
    orphans = [_num(r) for r in rows if r["subtopic_id"] not in note_subs]
    print(f"{len(rows)} in-syllabus exemplar questions in {len(by_sub)} subtopics")
    if orphans:
        print("  filed under a subtopic the notes do not have (re-file them):", ", ".join(orphans))
    if "--write" in sys.argv:
        placed = write_practice(chapter_id, by_sub)
        print("  practice blocks written:", placed)
    gaps = coverage(chapter_id, by_sub, rows)
    print(f"coverage: {len(gaps)} fact(s) the notes do not teach yet")
    for g in gaps:
        print(f"  [{g['subtopic']}] {g['src']}: {g['missing']}")


if __name__ == "__main__":
    main()
