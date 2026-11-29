"""Replace a chapter's database chunks with the Luna chunks (~/projects/chunk_drive/<folder>/chunks.json), keeping the
database topics/subtopics. Each chunk goes to the deepest topic/subtopic whose section number prefixes its own; a chunk
with no section number takes the previous chunk's. The old file is kept as db/chapters/<slug>.db.json.
  python tools/swap_chunks.py <slug> <chunk_drive folder>"""
import json, os, shutil, sys
slug, folder = sys.argv[1], sys.argv[2]
p = f"db/chapters/{slug}.json"; bk = f"db/chapters/{slug}.db.json"
if not os.path.exists(bk): shutil.copy(p, bk)
d = json.load(open(bk)); src = json.load(open(os.path.expanduser(f"~/projects/chunk_drive/{folder}/chunks.json")))
pre = lambda a, b: bool(a) and bool(b) and (b == a or b.startswith(a + "."))
def place(sec):
    ts = [t for t in d["topics"] if pre(t["section_number"], sec)] or d["topics"][:1]
    t = ts[0]
    ss = sorted([s for s in t["subtopics"] if pre(s.get("section_number"), sec)], key=lambda s: -len(s["section_number"]))
    return t["id"], (ss or t["subtopics"])[0]["id"]
out, last = [], None
for c in src:
    sec = c.get("section_number") or last; last = sec
    t, s = place(sec)
    out.append({"id": c["id"], "subtopic_id": s, "topic_id": t, "section_number": sec, "chunk_text": c["chunk_text"]})
d["chunks"] = out; json.dump(d, open(p, "w"), ensure_ascii=False, indent=1)
print(f"{slug}: {len(out)} Luna chunks in place of the database's ({bk})")
