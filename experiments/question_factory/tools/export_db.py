"""Put the chapters' data in git, so a session with no database (Codex, a ChatGPT upload) can run the factory.
Read-only: it never writes to Supabase. Run it again to refresh after the textbook pipeline adds chapters.

  python tools/export_db.py            -> db/chapters.csv (every chapter: ids, counts, slug, ready or not)
                                          db/chapters/<slug>.json (topics, subtopics, chunks) for every ready chapter
"""
import csv
import json
import os
import re
import sys
import unicodedata

from common import HERE, db, dump

OUT = os.path.join(HERE, "db")


def slugify(subject, name):
    s = unicodedata.normalize("NFKD", f"{subject} {name}").encode("ascii", "ignore").decode().lower()
    s = re.sub(r"^\s*\d+\s*[:.]\s*", "", s)
    return re.sub(r"[^a-z0-9]+", "_", s).strip("_")[:60]


def main():
    sb = db()
    subjects = {s["id"]: s for s in sb.table("subjects").select("*").execute().data}
    chapters = sb.table("chapters").select("*").execute().data
    rows, seen = [], set()
    for ch in sorted(chapters, key=lambda c: (subjects.get(c["subject_id"], {}).get("name", ""), c.get("sequence_order") or 0)):
        subj = subjects.get(ch["subject_id"], {})
        topics = sb.table("topics").select("id, name, section_number, subtopics(id, name, section_number)").eq("chapter_id", ch["id"]).execute().data
        nchunks = sb.table("textbook_chunks").select("id", count="exact").eq("chapter_id", ch["id"]).limit(1).execute().count or 0
        nsub = sum(len(t["subtopics"]) for t in topics)
        slug = slugify(subj.get("name", ""), ch["name"].strip())
        if slug in seen:
            slug = f"{slug}_{ch['id'][:4]}"
        seen.add(slug)
        ready = bool(topics) and nsub > 0 and nchunks > 0
        rows.append({"slug": slug, "chapter_id": ch["id"], "subject": subj.get("name", ""), "chapter": ch["name"].strip(),
                     "class": subj.get("class_level") or subj.get("class") or "", "topics": len(topics), "subtopics": nsub,
                     "chunks": nchunks, "ready": "yes" if ready else "no: " + ("no topics" if not topics else "no subtopics" if not nsub else "no textbook chunks")})
        if ready:
            chunks = sb.table("textbook_chunks").select("id, subtopic_id, topic_id, section_number, chunk_text, formulas, key_terms, summary, figures") \
                .eq("chapter_id", ch["id"]).execute().data
            order = lambda x: [(0, int(p), "") if p.isdigit() else (1, 0, p) for p in (x.get("section_number") or "99").split(".")]
            topics.sort(key=order)
            for t in topics:
                t["subtopics"].sort(key=order)
            dump(os.path.join(OUT, "chapters", slug + ".json"),
                 {"chapter_id": ch["id"], "chapter": ch["name"].strip(), "subject": subj.get("name", ""), "topics": topics, "chunks": chunks})
        print(f"{'READY' if ready else '     '} {slug}", file=sys.stderr)
    os.makedirs(OUT, exist_ok=True)
    with open(os.path.join(OUT, "chapters.csv"), "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    print(f"{len(rows)} chapters, {sum(r['ready'] == 'yes' for r in rows)} ready -> db/")


if __name__ == "__main__":
    main()
