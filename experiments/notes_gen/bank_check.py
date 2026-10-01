"""
Does the base note teach everything its practice questions need? (question bank -> note completeness check)

    python experiments/notes_gen/bank_check.py <chapter_id>                 # every topic in the chapter manifest
    python experiments/notes_gen/bank_check.py <chapter_id> --topics 2.4
    python experiments/notes_gen/bank_check.py <chapter_id> --plan          # free: question counts and stale subtopics only

NCERT coverage (Jev) only proves the note matches the book. This check works from the other side: for every DB
subtopic, the questions tagged to it are shown to the model next to the note, and it lists each formula, result,
definition or method a student needs to solve them, with the note blocks that teach it (taught / partly / missing).
It also flags questions that look wrong. Code then checks every question id and block id the model cites.

One model call per subtopic (registry task "notes"), cached by prompt hash in bank_checks/cache. Reads Supabase
and the local note files; writes only bank_checks/<chapter_id>.json. Questions are an add-on layer: as PYQs,
exemplar and student-mistake questions are added to the bank, re-running this shows what the base note must gain.
"""

import hashlib
import json
import os
import re
import sys
import time
from concurrent.futures import ThreadPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, ROOT)
sys.path.insert(0, HERE)
import notes_core as core  # noqa: E402  (loads backend/.env)
import generate_notes as g  # noqa: E402
import verify_notes as v  # noqa: E402
from backend.services.model_registry import get_task_model  # noqa: E402
from backend.services.supabase_service import get_chapter_taxonomy, get_supabase_client  # noqa: E402

NOTES = os.path.join(ROOT, "frontend", "notes", "data", "chapters")
OUT = os.path.join(HERE, "bank_checks")
CACHE = os.path.join(OUT, "cache")
MAX_PER_CALL = 60
PARALLEL = 4
STATUSES = ("taught", "partly", "missing")


# ---------------------------------------------------------------------------- data
def questions_for(subtopic_ids: list) -> dict:
    """{subtopic_id: [question rows]} from questions.subtopic_id plus question_subtopics links."""
    sb, out = get_supabase_client(), {s: [] for s in subtopic_ids}
    cols = "id,question_text,question_type,options,correct_answer,correct_option_index,explanation,question_data,subtopic_id"
    for sid in subtopic_ids:
        start = 0
        while True:
            rows = sb.table("questions").select(cols).eq("subtopic_id", sid).range(start, start + 999).execute().data or []
            out[sid] += rows
            if len(rows) < 1000:
                break
            start += 1000
    try:
        links = sb.table("question_subtopics").select("question_id,subtopic_id").in_("subtopic_id", subtopic_ids).execute().data or []
    except Exception:
        links = []
    have = {q["id"] for qs in out.values() for q in qs}
    extra = [link for link in links if link["question_id"] not in have]
    for i in range(0, len(extra), 200):
        part = extra[i:i + 200]
        rows = {r["id"]: r for r in sb.table("questions").select(cols).in_("id", [x["question_id"] for x in part]).execute().data or []}
        for link in part:
            if link["question_id"] in rows:
                out[link["subtopic_id"]].append(rows[link["question_id"]])
    return out


def _data(q: dict) -> dict:
    d = q.get("question_data") or {}
    if isinstance(d, str):
        try:
            d = json.loads(d)
        except ValueError:
            d = {"data": d}
    return d if isinstance(d, dict) else {"data": d}


def answer_of(q: dict):
    """The answer text. question_data.correct_answer is the option text the bank was verified with; the
    correct_answer column holds a letter that can be stale after options were reordered (see letter_mismatch)."""
    d, opts = _data(q), q.get("options") or _data(q).get("options")
    if d.get("correct_answer") not in (None, ""):
        return d["correct_answer"]
    if q.get("correct_option_index") is not None and opts:
        return opts[q["correct_option_index"]]
    return q.get("correct_answer")


def letter_mismatch(q: dict) -> bool:
    """True when the correct_answer column's letter points at a different option than the answer text."""
    d = _data(q)
    opts, letter = d.get("options"), str(q.get("correct_answer") or "").strip().upper()
    if not opts or not d.get("correct_answer") or not re.fullmatch(r"[A-D]|[1-4]", letter):
        return False
    i = "ABCD".index(letter) if letter.isalpha() else int(letter) - 1
    return i >= len(opts) or opts[i] != d["correct_answer"]


def question_text(q: dict) -> str:
    d = _data(q)
    opts = q.get("options") or d.get("options")
    ans = answer_of(q)
    parts = [f"({q.get('question_type')}) {q.get('question_text') or ''}"]
    if opts:
        parts.append("Options: " + " | ".join(map(str, opts)))
    rest = {k: x for k, x in d.items() if k not in ("options", "correct_answer")}
    if rest and not opts:
        parts.append("Data: " + json.dumps(rest, ensure_ascii=False)[:400])
    if ans is not None:
        parts.append(f"Answer: {ans}")
    if q.get("explanation"):
        parts.append(f"Solution: {str(q['explanation'])[:400]}")
    return "\n".join(parts)


def note_text(note: dict) -> dict:
    """{block id: student-visible text}; check blocks are practice, not teaching, so they are left out."""
    out = {b["id"]: v.flatten(b) for _, b in v.blocks_of(note) if b.get("id") and b.get("type") != "check"}
    if note.get("recap"):
        out["recap"] = " / ".join(note["recap"])
    return out


# ---------------------------------------------------------------------------- model
def prompt_for(chapter: dict, topic: dict, sub: dict, blocks: dict, qs: list) -> str:
    note = "\n".join(f"[{k}] {t}" for k, t in blocks.items())
    ques = "\n\n".join(f"[q{i + 1}]\n{question_text(q)}" for i, q in enumerate(qs))
    return f"""You audit a study note against the practice questions a student will answer right after reading it.
{chapter['subject']} Class {chapter['class']}, chapter "{chapter['name']}", topic {topic['number']} {topic['name']}, subtopic "{sub['name']}".

List every distinct piece of subject knowledge a student needs to solve these questions: formulas, standard results,
definitions, facts, graph-reading rules, methods and unit conversions. Merge duplicates into one need and cite every
question that uses it. Skip general school maths (arithmetic, rearranging, solving a quadratic) and plain reading.
For each need, decide whether the note teaches it:
- "taught": a note block states it (or it follows in one obvious step). Cite the block ids.
- "partly": the note has the idea but not in the form the questions use (e.g. only the special case). Cite blocks.
- "missing": a student who read only this note could not know it.
For "partly" and "missing", write `add`: one line saying exactly what the note should add (with the formula in LaTeX).
Also report questions that look faulty: wrong answer, ambiguous, or not about this subtopic. Be sure before you do.

Return ONLY JSON:
{{"needs": [{{"need": "short name", "kind": "formula|result|definition|fact|graph|method|unit", "latex": "optional",
  "questions": ["q1", "q4"], "status": "taught|partly|missing", "blocks": ["block-id"], "add": "for partly/missing"}}],
 "faulty_questions": [{{"q": "q3", "problem": "one line"}}]}}

## The note (block id, then text)
{note}

## The questions
{ques}
"""


def ask(model: str, prompt: str) -> tuple:
    os.makedirs(CACHE, exist_ok=True)
    path = os.path.join(CACHE, hashlib.sha256((model + prompt).encode("utf-8")).hexdigest()[:32] + ".json")
    if os.path.exists(path):
        hit = json.load(open(path, encoding="utf-8"))
        return hit["body"], {**hit["info"], "usd": 0, "cached": True}
    raw, info = core.realtime(model, prompt)
    body = g.parse_json(raw) if raw.strip() else {}
    if not isinstance(body, dict):
        body = {}
    with open(path, "w", encoding="utf-8") as fh:
        json.dump({"body": body, "info": info}, fh, ensure_ascii=False)
    return body, info


def validate(body: dict, qs: list, blocks: dict) -> tuple:
    """Keep only needs backed by real questions; a 'taught' claim needs a real block, else it drops to 'partly'."""
    qmap = {f"q{i + 1}": q["id"] for i, q in enumerate(qs)}
    needs, dropped = [], 0
    for n in body.get("needs") or []:
        if not isinstance(n, dict) or not n.get("need"):
            continue
        qids = [qmap[x] for x in dict.fromkeys(str(x).strip() for x in n.get("questions") or []) if x in qmap]
        if not qids:
            dropped += 1
            continue
        status = n.get("status") if n.get("status") in STATUSES else "missing"
        cited = [b for b in n.get("blocks") or [] if b in blocks]
        flag = None
        if status == "taught" and not cited:
            status, flag = "partly", "model said taught but cited no real block"
        needs.append({"need": n["need"], "kind": n.get("kind"), "latex": n.get("latex") or None, "status": status,
                      "blocks": cited, "add": n.get("add") if status != "taught" else None,
                      "questions": qids, **({"flag": flag} if flag else {})})
    faulty = [{"question_id": qmap[f["q"]], "problem": f.get("problem")} for f in body.get("faulty_questions") or []
              if isinstance(f, dict) and f.get("q") in qmap]
    return needs, faulty, dropped


# ---------------------------------------------------------------------------- run
def chapter_units(chapter_id: str, only: set = None) -> tuple:
    manifest = json.load(open(os.path.join(NOTES, chapter_id, "manifest.json"), encoding="utf-8"))
    tax = get_chapter_taxonomy(chapter_id)
    by_num = {t.get("section_number"): t for t in tax if t.get("section_number")}
    topics = []
    for t in manifest["topics"]:
        num = t["number"]
        if only and num not in only:
            continue
        db = by_num.get(num) or next((x for x in tax if x["id"] == t.get("id")), None)
        note = None
        if t.get("status") == "ready" and t.get("file"):
            note = json.load(open(os.path.join(NOTES, chapter_id, t["file"]), encoding="utf-8"))
        in_note = {s.get("id") for s in (note or {}).get("subtopics") or []}
        db_subs = (db or {}).get("subtopics") or []
        topics.append({"number": num, "name": t["name"], "note": note, "db_subtopics": db_subs,
                       "stale": [s["name"] for s in db_subs if note and s["id"] not in in_note]})
    return manifest["chapter"], topics


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    args = sys.argv[1:]
    chapter_id = args[0]
    only = set(args[args.index("--topics") + 1].split(",")) if "--topics" in args else None
    plan = "--plan" in args
    chapter, topics = chapter_units(chapter_id, only)
    model = get_task_model("notes")
    qs_by_sub = questions_for([s["id"] for t in topics for s in t["db_subtopics"]])

    jobs = []
    for t in topics:
        n = sum(len(qs_by_sub.get(s["id"]) or []) for s in t["db_subtopics"])
        print(f"{t['number']:5} {t['name'][:48]:48} note={'yes' if t['note'] else 'NO '} questions={n:4}"
              + (f"  subtopics missing from the note: {t['stale']}" if t["stale"] else ""), flush=True)
        if not t["note"]:
            continue
        blocks = note_text(t["note"])
        for s in t["db_subtopics"]:
            qs = qs_by_sub.get(s["id"]) or []
            for part in range(0, len(qs), MAX_PER_CALL):
                jobs.append((t, s, blocks, qs[part:part + MAX_PER_CALL]))
    if plan:
        print(f"{len(jobs)} model calls would run")
        return

    def run(job):
        t, s, blocks, qs = job
        try:
            body, info = ask(model, prompt_for(chapter, t, s, blocks, qs))
        except Exception as e:
            return t, s, qs, [], [], 0, {"error": f"{type(e).__name__}: {e}", "usd": 0}
        needs, faulty, dropped = validate(body, qs, blocks)
        return t, s, qs, needs, faulty, dropped, info

    with ThreadPoolExecutor(max_workers=PARALLEL) as pool:
        results = list(pool.map(run, jobs))

    report = {"chapter": chapter, "generated": time.strftime("%Y-%m-%d %H:%M"), "model": model,
              "usd": round(sum(r[6].get("usd") or 0 for r in results), 6), "topics": []}
    for t in topics:
        subs = []
        for s in t["db_subtopics"]:
            rs = [r for r in results if r[0] is t and r[1] is s]
            subs.append({"id": s["id"], "name": s["name"], "in_note": s["name"] not in t["stale"],
                         "questions": sum(len(r[2]) for r in rs), "needs": [n for r in rs for n in r[3]],
                         "faulty_questions": [f for r in rs for f in r[4]],
                         "answer_letter_mismatch": [q["id"] for q in qs_by_sub.get(s["id"]) or [] if letter_mismatch(q)], "unsupported_needs_dropped": sum(r[5] for r in rs),
                         "errors": [r[6]["error"] for r in rs if r[6].get("error")]})
        report["topics"].append({"number": t["number"], "name": t["name"], "has_note": bool(t["note"]),
                                 "stale_subtopics": t["stale"], "subtopics": subs})
    os.makedirs(OUT, exist_ok=True)
    path = os.path.join(OUT, f"{chapter_id}.json")
    with open(path, "w", encoding="utf-8") as fh:
        json.dump(report, fh, ensure_ascii=False, indent=1)

    print(f"\n{len(jobs)} calls, ${report['usd']}  ->  {path}")
    for t in report["topics"]:
        needs = [n for s in t["subtopics"] for n in s["needs"]]
        if not t["has_note"]:
            continue
        c = {k: sum(n["status"] == k for n in needs) for k in STATUSES}
        print(f"\n{t['number']} {t['name']}: taught {c['taught']}, partly {c['partly']}, missing {c['missing']}, "
              f"faulty questions {sum(len(s['faulty_questions']) for s in t['subtopics'])}, "
              f"answer letter != answer text {sum(len(s['answer_letter_mismatch']) for s in t['subtopics'])}")
        gaps = sorted((n for n in needs if n["status"] != "taught"), key=lambda n: -len(n["questions"]))
        for n in gaps:
            print(f"   {n['status']:7} ({len(n['questions']):2} q) {n['need']}  ->  {n.get('add') or ''}"[:220])


if __name__ == "__main__":
    main()
