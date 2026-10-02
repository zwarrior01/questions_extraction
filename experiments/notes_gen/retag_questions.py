"""
Point questions that sit in a chapter's unnumbered custom topics at the NCERT subtopic whose note teaches them.

    python experiments/notes_gen/retag_questions.py <chapter_id>            # plan: retag_plans/<chapter_id>.json
    python experiments/notes_gen/retag_questions.py <chapter_id> --show     # every decision, numbered
    python experiments/notes_gen/retag_questions.py <chapter_id> --set 7=S5 --set 78=ADDON   # reviewer fixes
    python experiments/notes_gen/retag_questions.py <chapter_id> --apply    # backup + write questions.subtopic_id

Path 2 created custom topics (no section number) and put its questions there, so the notes (one per numbered
topic) never see them and bank_check cannot pair them. For every such question the model sees the chapter's notes
(subtopic by subtopic) and answers with the subtopic a student must read to solve it, or ADDON when it needs
material the NCERT chapter does not teach (those stay where they are: the add-on layer). Code checks every key.
The plan is saved, so --apply writes exactly what was reviewed. Only questions.subtopic_id changes; custom topics
are left in place.
"""

import json
import os
import sys
from datetime import datetime

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, ROOT)
sys.path.insert(0, HERE)
import bank_check as bc  # noqa: E402  (loads backend/.env)
from backend.services.model_registry import get_task_model  # noqa: E402
from backend.services.supabase_service import get_chapter_taxonomy, get_supabase_client  # noqa: E402

OUT = os.path.join(HERE, "retag_plans")
BATCH = 40
COLS = "id,question_text,question_type,options,correct_answer,correct_option_index,explanation,question_data,subtopic_id"


def note_subtopics(chapter_id: str) -> list:
    """[(key, topic number, subtopic id, title, note text)] for every subtopic of every ready note."""
    folder = os.path.join(bc.NOTES, chapter_id)
    manifest = json.load(open(os.path.join(folder, "manifest.json"), encoding="utf-8"))
    out = []
    for t in manifest["topics"]:
        if t.get("status") != "ready" or not t.get("file"):
            continue
        note = json.load(open(os.path.join(folder, t["file"]), encoding="utf-8"))
        for s in note["subtopics"]:
            text = " ".join(bc.v.flatten(b) for b in s.get("blocks") or [] if b.get("type") != "check")
            out.append((f"S{len(out) + 1}", t["number"], s["id"], s.get("title") or s.get("name"), text))
    return out


def custom_questions(chapter_id: str) -> tuple:
    tax = get_chapter_taxonomy(chapter_id)
    custom = [t for t in tax if not t.get("section_number")]
    where = {s["id"]: f"{t['name']} > {s['name']}" for t in custom for s in t.get("subtopics") or []}
    sb, qs = get_supabase_client(), []
    for sid in where:
        qs += sb.table("questions").select(COLS).eq("subtopic_id", sid).execute().data or []
    return qs, where


def prompt_for(subs: list, qs: list) -> str:
    notes = "\n\n".join(f"## {k} (topic {num}) {title}\n{text}" for k, num, _, title, text in subs)
    ques = "\n\n".join(f"[q{i + 1}]\n{bc.question_text(q)}" for i, q in enumerate(qs))
    return f"""A chapter's study notes are split into subtopics S1, S2, ... Each practice question below must be filed under
the ONE subtopic a student has to read to solve it: the one teaching its main idea (for a numerical, the law or
method it applies, not the story around it). If the question needs a law, method or result that these notes do not
teach at all (e.g. pseudo forces, spring force / Hooke's law, pulley or wedge constraints, Lami's theorem, conical
pendulum, angle of repose, apparent weight in a lift, unless a note below does teach it), answer "ADDON".
Judge by what the notes actually contain, not by what the chapter usually covers.

Return ONLY JSON: {{"items": [{{"q": "q1", "target": "S7" or "ADDON", "why": "<= 12 words"}}]}} with one item per question.

# NOTES
{notes}

# QUESTIONS
{ques}
"""


def plan(chapter_id: str) -> dict:
    subs = note_subtopics(chapter_id)
    keys = {k: (num, sid, title) for k, num, sid, title, _ in subs}
    qs, where = custom_questions(chapter_id)
    model = get_task_model("notes")
    rows, usd = [], 0.0
    for i in range(0, len(qs), BATCH):
        part = qs[i:i + BATCH]
        body, info = bc.ask(model, prompt_for(subs, part))
        usd += float(info.get("usd") or 0)
        got = {x.get("q"): x for x in body.get("items") or [] if isinstance(x, dict)}
        for j, q in enumerate(part):
            x = got.get(f"q{j + 1}") or {}
            tgt = str(x.get("target") or "").strip().upper()
            if tgt not in keys and tgt != "ADDON":
                tgt = "?"
            num, sid, title = keys.get(tgt, (None, None, None))
            rows.append({"id": q["id"], "from": q["subtopic_id"], "from_name": where[q["subtopic_id"]],
                         "to": sid, "to_topic": num, "to_name": title, "decision": tgt, "why": x.get("why", ""),
                         "text": (q.get("question_text") or "")[:160]})
    return {"chapter_id": chapter_id, "model": model, "usd": round(usd, 4), "questions": rows}


def show(p: dict):
    from collections import Counter
    rows = p["questions"]
    print(f"{len(rows)} questions, model {p['model']}, ${p['usd']}")
    by = Counter((r["to_topic"], r["to_name"]) if r["to"] else (r["decision"], "") for r in rows)
    for (a, b), n in sorted(by.items(), key=lambda kv: str(kv[0][0])):
        print(f"  {n:4d}  {a} {b}")


def apply(p: dict):
    sb = get_supabase_client()
    todo = [r for r in p["questions"] if r["to"]]
    backup = os.path.join(OUT, f"backup_{p['chapter_id']}_{datetime.now():%Y%m%d_%H%M%S}.json")
    json.dump([{"id": r["id"], "subtopic_id": r["from"]} for r in todo], open(backup, "w", encoding="utf-8"))
    for r in todo:
        sb.table("questions").update({"subtopic_id": r["to"]}).eq("id", r["id"]).eq("subtopic_id", r["from"]).execute()
    print(f"moved {len(todo)} questions; backup {backup}")


def override(p: dict, sets: list):
    """Reviewer corrections like "7=S5" or "78=ADDON" (row number as printed by --show), kept in the plan."""
    keys = {k: (num, sid, title) for k, num, sid, title, _ in note_subtopics(p["chapter_id"])}
    for s in sets:
        i, _, tgt = s.partition("=")
        tgt, r = tgt.strip().upper(), p["questions"][int(i)]
        assert tgt in keys or tgt == "ADDON", s
        num, sid, title = keys.get(tgt, (None, None, None))
        r.update(decision=tgt, to=sid, to_topic=num, to_name=title, why="reviewer: " + r["why"])


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    chapter_id = sys.argv[1]
    os.makedirs(OUT, exist_ok=True)
    path = os.path.join(OUT, f"{chapter_id}.json")
    sets = [sys.argv[i + 1] for i, a in enumerate(sys.argv) if a == "--set"]
    if sets or "--show" in sys.argv:
        p = json.load(open(path, encoding="utf-8"))
        override(p, sets)
        json.dump(p, open(path, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        if "--show" in sys.argv:
            for i, r in enumerate(p["questions"]):
                print(i, r["decision"], r["to_topic"] or "", "|", r["text"][:110].replace("\n", " "), "||", r["why"])
        show(p)
        return
    if "--apply" in sys.argv:
        p = json.load(open(path, encoding="utf-8"))
        show(p)
        apply(p)
        return
    p = plan(chapter_id)
    json.dump(p, open(path, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    show(p)
    print(f"plan: {path}  [nothing changed in the DB]")


if __name__ == "__main__":
    main()
