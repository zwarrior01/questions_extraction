"""Save everything needed to write a chapter's notes by hand: per topic the textbook text, the DB subtopics (ids, names,
in teaching order) and the textbook figures already drawn for that section. No model is called and nothing is written
to the DB: subtopics are never proposed here (a topic without DB subtopics is listed as skipped).

    python experiments/notes_gen/claude_notes/dump_sources.py <chapter_id> [--force | --chunks]

The textbook outline is tried first. When the chapter's book text has no usable headings (most Class 10 and 12 books),
or with --chunks, the text comes from the textbook_chunks rows instead, grouped by the topic each chunk is tagged with.

Writes experiments/notes_gen/claude_notes/sources/<chapter_id>/<topic>.json and _chapter.json. Run from the repo root."""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
sys.stdout.reconfigure(encoding="utf-8")

from dotenv import load_dotenv  # noqa: E402
# Supabase read credentials: backend/.env if present, else the main checkout's .env (or QE_ENV=<path>)
load_dotenv(os.environ.get("QE_ENV") or "/home/san/projects/questions_extraction/.env")
import chapter_notes as cn  # noqa: E402

import re  # noqa: E402
import notes_core as core  # noqa: E402
from backend.services.supabase_service import get_chapter_taxonomy, get_supabase_client  # noqa: E402


def sec_key(n):
    return [int(x) if x.isdigit() else 0 for x in re.split(r"[.]", n or "0")]


def from_chunks(cid):
    """Topics from the tagged textbook_chunks (read-only): each DB topic gets the text of its chunks in page order."""
    chapter = cn.chapter_meta(cid)
    rows = get_supabase_client().table("textbook_chunks").select("page_start, section_number, chunk_text, topic_id, subtopic_id, figures") \
        .eq("chapter_id", cid).execute().data
    rows.sort(key=lambda r: (sec_key(r.get("section_number")), int(r.get("page_start") or 0)))
    bank = core.bank_figures(cid)
    cfgs, loose = [], [r for r in rows if not r.get("topic_id")]
    for t in get_chapter_taxonomy(cid):
        mine = [r for r in rows if r.get("topic_id") == t["id"]]
        if not mine:
            continue
        secs = [".".join(r["section_number"].split(".")[:2]) for r in mine if r.get("section_number")]
        num = max(set(secs), key=secs.count) if secs else "?"
        text = "\n\n".join(r["chunk_text"] for r in mine)
        subs = [{"key": core.slug(x["name"]), "id": x["id"], "name": x["name"]} for x in cn.order_subtopics(t.get("subtopics") or [], text)]
        cfgs.append({"chapter": chapter, "topic": {"id": t["id"], "number": num, "name": re.sub(r"^\d{1,2}\.\d{1,2}\s+", "", t["name"])},
                     "source": f"NCERT {chapter['subject']} Class {chapter['class']}, Chapter {chapter['number']} ({chapter['name']}), Section {num}",
                     "source_text": text, "subtopics": subs, "figures": core.section_figures(bank, num),
                     "chunk_sections": sorted({r.get("section_number") for r in mine if r.get("section_number")}, key=sec_key),
                     "out_path": os.path.join(cn.DATA, cid, f"{num}.note.json")})
    cfgs.sort(key=lambda c: sec_key(c["topic"]["number"]))
    skipped = [{"number": r.get("section_number"), "name": (r["chunk_text"] or "")[:60], "status": "chunk-without-topic",
                "note": "Not tagged with a topic: place it in the intro of the nearest topic if it teaches anything."} for r in loose]
    return chapter, cfgs, skipped


cid = sys.argv[1]
mode = "outline"
try:
    if "--chunks" in sys.argv:
        raise SystemExit("--chunks")
    chapter, cfgs, skipped = cn.topic_configs(cid, propose=False, force="--force" in sys.argv)
except SystemExit as e:
    print(f"outline not usable ({str(e).splitlines()[0][:90]}); using textbook_chunks")
    chapter, cfgs, skipped = from_chunks(cid)
    mode = "chunks"
out = os.path.join(HERE, "sources", cid)
os.makedirs(out, exist_ok=True)
for c in cfgs:
    num = c["topic"]["number"]
    keep = {k: c[k] for k in ("chapter", "topic", "source", "source_text", "subtopics", "figures", "chunk_sections") if k in c}
    keep["out_path"] = c["out_path"].replace(os.sep, "/")
    with open(os.path.join(out, f"{num}.json"), "w", encoding="utf-8") as fh:
        json.dump(keep, fh, ensure_ascii=False, indent=1)
    print(f"{num} {c['topic']['name']}: {len(c['subtopics'])} subtopics, {len(c['figures'])} figures, {len(c['source_text'])} chars")
with open(os.path.join(out, "_chapter.json"), "w", encoding="utf-8") as fh:
    json.dump({"chapter": chapter, "mode": mode, "topics": [c["topic"] for c in cfgs], "skipped": skipped}, fh, ensure_ascii=False, indent=1)
for s in skipped:
    print(f"skipped {s['number']} {s['name']}: {s['status']}")
