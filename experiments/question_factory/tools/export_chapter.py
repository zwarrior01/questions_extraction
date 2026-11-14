"""One chapter into db/chapters/<slug>.json, even without textbook chunks (export_db.py skips those): its topics and
subtopics, and whatever chunks exist. The writer then works from the syllabus, the owner's references and standard
NCERT content (qf auto's writing prompt says so).

  python tools/export_chapter.py <slug>        (run where the repository's .env has the Supabase keys)
"""
import csv
import os
import sys

from common import db, dump

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def main(slug):
    rows = list(csv.DictReader(open(os.path.join(HERE, "db", "chapters.csv"))))
    r = next((x for x in rows if x["slug"] == slug), None) or sys.exit(f"no {slug} in db/chapters.csv")
    sb = db()
    ch = sb.table("chapters").select("*").eq("id", r["chapter_id"]).execute().data[0]
    topics = sb.table("topics").select("id, name, section_number, subtopics(id, name, section_number)").eq("chapter_id", ch["id"]).execute().data
    chunks = sb.table("textbook_chunks").select("id, subtopic_id, topic_id, section_number, chunk_text, formulas, key_terms, summary, figures") \
        .eq("chapter_id", ch["id"]).execute().data
    order = lambda x: [(0, int(p), "") if p.isdigit() else (1, 0, p) for p in (x.get("section_number") or "99").split(".")]
    topics.sort(key=order)
    for t in topics:
        t["subtopics"].sort(key=order)
    dump(os.path.join(HERE, "db", "chapters", slug + ".json"),
         {"chapter_id": ch["id"], "chapter": ch["name"].strip(), "subject": r["subject"], "topics": topics, "chunks": chunks,
          **({} if chunks else {"no_chunks": True})})
    for x in rows:
        if x["slug"] == slug:
            x["ready"] = "yes" if chunks else "yes (no textbook chunks: syllabus + references)"
    with open(os.path.join(HERE, "db", "chapters.csv"), "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    print(f"{slug}: {len(topics)} topics, {sum(len(t['subtopics']) for t in topics)} subtopics, {len(chunks)} chunks")


if __name__ == "__main__":
    main(sys.argv[1])
