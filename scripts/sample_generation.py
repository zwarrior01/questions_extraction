"""
Generate a small sample for one chapter and print it for a quality check (nothing is staged).

    python scripts/sample_generation.py "Motion in a Plane" --n 5 --difficulty 4 --exam jee_main
    python scripts/sample_generation.py "Laws of Motion" --type mcq --model muse-spark-1.3-contributor

Shows each item's design, rigor flags and key so you can judge depth at a glance.
"""

import argparse
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from backend.services.llm_generation_service import generate_questions  # noqa: E402
from backend.services.supabase_service import get_supabase_client  # noqa: E402
from backend.services.taxonomy_resolver import load_chapter_catalog  # noqa: E402


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("chapter", help="chapter name (case-insensitive substring)")
    ap.add_argument("--n", type=int, default=5)
    ap.add_argument("--type", default="mcq", choices=["mcq", "theory", "tof", "mtf", "mixed"])
    ap.add_argument("--difficulty", type=int, default=3)
    ap.add_argument("--exam", default="neet")
    ap.add_argument("--model", default=None, help="override the saved generation model for this run")
    args = ap.parse_args()

    rows = get_supabase_client().table("chapters").select("id,name").ilike("name", f"%{args.chapter}%").execute().data
    if not rows:
        sys.exit(f"No chapter matching '{args.chapter}'")
    chapter = rows[0]
    catalog = load_chapter_catalog(chapter["id"])
    subtopics = [{"id": c["id"], "name": c["name"]} for c in catalog]
    print(f"Chapter: {chapter['name']} ({len(subtopics)} subtopics)\n")

    qs = generate_questions(topic_name=chapter["name"], chapter_id=chapter["id"], subject="Physics",
                            available_subtopics=subtopics or None, num_questions=args.n,
                            question_type=args.type, difficulty_level=args.difficulty,
                            exam_target=args.exam, model_name=args.model)
    for i, q in enumerate(qs, 1):
        d = q.get("design") or {}
        print(f"--- Q{i}  [{q['question_type']}  L{q['difficulty_level']}]  {d.get('archetype', '-')}, {d.get('steps', '?')} steps")
        print(q["question_text"])
        for j, o in enumerate(q["question_data"].get("options") or []):
            print(f"   {chr(65 + j)}. {o}")
        print(f"   key: {q['question_data'].get('correct_answer')}")
        if d.get("traps"):
            print(f"   traps: {' | '.join(d['traps'])}")
        if q.get("quality_flags"):
            print(f"   FLAGS: {'; '.join(q['quality_flags'])}")
        print()


if __name__ == "__main__":
    main()
