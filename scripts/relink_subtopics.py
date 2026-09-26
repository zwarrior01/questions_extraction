"""
Re-link staged questions to real subtopics with the LLM classifier (Settings -> Subtopic linking).

    python scripts/relink_subtopics.py            # classify and show what would change
    python scripts/relink_subtopics.py --apply    # write subtopic_id / chapter_id (old id kept as old_subtopic_id)

Targets staged rows whose subtopic_id is not a real subtopic, or that carry no chapter_id. The
chapter is inferred from the stored id (topic ids were stored by older generations) or the topic
name, and the question is classified against that chapter's full subtopic list.
"""

import argparse
import collections
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.stdout.reconfigure(encoding="utf-8")

from backend.services.supabase_service import get_supabase_client  # noqa: E402
from backend.services.taxonomy_resolver import classify_questions, load_chapter_catalog  # noqa: E402
from backend.services.verification_batch_service import _taxonomy_index  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--apply", action="store_true")
    args = ap.parse_args()

    sb = get_supabase_client()
    rows = sb.table("staged_questions").select("id,question_data,verification_batch_id").execute().data or []
    ref = _taxonomy_index({})

    by_chapter = collections.defaultdict(list)
    skipped = 0
    for r in rows:
        q = r.get("question_data") or {}
        raw = str(q.get("subtopic_id") or "")
        if r.get("verification_batch_id") or (raw in ref["subtopics"] and q.get("chapter_id")):
            continue
        chapter = q.get("chapter_id")
        topic = None
        if raw in ref["subtopics"]:
            topic = ref["subtopics"][raw]
        elif raw in ref["topic_chapter"]:
            topic = raw
        else:
            for name in (q.get("topic_name"), q.get("subject"), q.get("topic")):
                topic = ref["topic_by_name"].get(str(name or "").strip().lower()) or topic
        chapter = chapter or (ref["topic_chapter"].get(topic) if topic else None)
        if not chapter:
            skipped += 1
            continue
        by_chapter[chapter].append(r)

    print(f"{sum(len(v) for v in by_chapter.values())} staged question(s) to relink across {len(by_chapter)} chapter(s); "
          f"{skipped} with no inferable chapter")
    names = {}
    changes = []
    for chapter, items in by_chapter.items():
        catalog = load_chapter_catalog(chapter)
        names.update({c["id"]: f"{c['topic_name']} > {c['name']}" for c in catalog})
        results = classify_questions([i["question_data"] for i in items], catalog)
        methods = collections.Counter(res["method"] for res in results)
        print(f"  chapter {chapter[:8]}: {len(items)} questions, {len(catalog)} subtopics, methods {dict(methods)}")
        for item, res in zip(items, results):
            if res["subtopic_id"]:
                changes.append((item, chapter, res))

    for item, _, res in changes[:12]:
        print(f"   {names.get(res['subtopic_id'], '?')[:55]:55s} | {str(item['question_data'].get('question_text'))[:60]}")
    print(f"\n{len(changes)} question(s) get a real subtopic" + ("" if args.apply else "  [DRY RUN -- nothing written]"))

    if args.apply:
        for item, chapter, res in changes:
            q = dict(item["question_data"])
            q["old_subtopic_id"] = q.get("subtopic_id")
            q.update(subtopic_id=res["subtopic_id"], secondary_subtopic_ids=res["secondary_subtopic_ids"],
                     chapter_id=chapter, subtopic_link=f"relink_{res['method']}")
            sb.table("staged_questions").update({"question_data": q}).eq("id", item["id"]).execute()
        print("applied.")


if __name__ == "__main__":
    main()
