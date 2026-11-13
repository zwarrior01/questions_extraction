"""Inputs for the pattern map, in a compact form: the syllabus (subtopics with their chunk summaries, formulas and key
terms) and the owner's existing grouping (structure only, never the source questions' text).

  python tools/digest.py <slug> [owner_grouping.csv]     -> chapters/<slug>/digest.json
"""
import collections
import csv
import json
import sys

from common import chapter_dir, dump, load

def make(slug, owner_csv=None):
    d = chapter_dir(slug)
    ch = load(f"{d}/chapter.json")
    by_sub = collections.defaultdict(list)
    for c in ch["chunks"]:
        by_sub[c.get("subtopic_id") or ("topic:" + (c.get("topic_id") or "?"))].append(c)
    syllabus = []
    for t in ch["topics"]:
        subs = []
        for s in t["subtopics"]:
            cs = by_sub.get(s["id"], [])
            subs.append({"subtopic_id": s["id"], "name": s["name"], "section": s.get("section_number"),
                         "chunks": [{"chunk_id": c["id"], "summary": c.get("summary") or c["chunk_text"][:400],
                                     "formulas": c.get("formulas") or [], "key_terms": c.get("key_terms") or []} for c in cs]})
        loose = by_sub.get("topic:" + t["id"], [])
        syllabus.append({"topic_id": t["id"], "topic": t["name"], "subtopics": subs,
                         "topic_chunks": [{"chunk_id": c["id"], "summary": c.get("summary") or c["chunk_text"][:400],
                                           "formulas": c.get("formulas") or []} for c in loose]})
    owner = None
    if owner_csv:
        rows = list(csv.DictReader(open(owner_csv)))
        tree = collections.OrderedDict()
        for r in rows:
            m = tree.setdefault(r["model_code"], {"code": r["model_code"], "name": r["model"], "variations": collections.OrderedDict()})
            v = m["variations"].setdefault(r["variation_code"], {"code": r["variation_code"], "name": r["variation"],
                                                                 "difficulty": collections.Counter(), "nature": collections.Counter(),
                                                                 "practice": collections.Counter(), "with_figure": 0})
            v["difficulty"][r["level"]] += 1
            v["nature"][r["question_nature"]] += 1
            v["practice"][r["practice_tag"]] += 1
            v["with_figure"] += r["has_figure"] == "True"
        owner = [{"code": m["code"], "name": m["name"], "variations": [dict(v, difficulty=dict(v["difficulty"]), nature=dict(v["nature"]),
                                                                         practice=dict(v["practice"])) for v in m["variations"].values()]}
                 for m in tree.values()]
    dump(f"{d}/digest.json", {"chapter": ch["chapter"], "subject": ch["subject"], "syllabus": syllabus, "owner_grouping": owner})
    print(len(json.dumps(syllabus)), "chars syllabus;", len(json.dumps(owner or [])), "chars owner grouping")


if __name__ == "__main__":
    make(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else None)
