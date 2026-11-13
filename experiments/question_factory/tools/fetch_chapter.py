"""Step A: read one chapter from the database (read-only): its topics, subtopics and textbook chunks.

  python tools/fetch_chapter.py <chapter_id> <slug>      -> chapters/<slug>/chapter.json
"""
import sys

from common import chapter_dir, db, dump

cid, slug = sys.argv[1], sys.argv[2]
sb = db()
ch = sb.table("chapters").select("id, name, subject_id").eq("id", cid).single().execute().data
subj = sb.table("subjects").select("name").eq("id", ch["subject_id"]).single().execute().data["name"]
topics = sb.table("topics").select("id, name, section_number, subtopics(id, name, section_number)").eq("chapter_id", cid).execute().data
chunks = sb.table("textbook_chunks").select("id, subtopic_id, topic_id, section_number, chunk_text, formulas, key_terms, summary, figures") \
    .eq("chapter_id", cid).execute().data
topics.sort(key=lambda t: [int(x) if x.isdigit() else x for x in (t.get("section_number") or "99").split(".")])
for t in topics:
    t["subtopics"].sort(key=lambda s: [int(x) if x.isdigit() else x for x in (s.get("section_number") or "99").split(".")])
dump(f"{chapter_dir(slug)}/chapter.json", {"chapter_id": cid, "chapter": ch["name"], "subject": subj, "topics": topics, "chunks": chunks})
print(ch["name"], "|", subj, "|", len(topics), "topics,", sum(len(t["subtopics"]) for t in topics), "subtopics,", len(chunks), "chunks,",
      sum(1 for c in chunks if c.get("subtopic_id")), "linked to a subtopic")
for t in topics:
    print(" ", t.get("section_number"), t["name"], "|", "; ".join(f"{s.get('section_number')} {s['name']}" for s in t["subtopics"]))
