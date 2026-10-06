"""
Run the Terra textbook path for chapters from the terminal (same code as POST /api/embedding/textbook/terra/start).

python scripts/terra_textbook.py <chapter_id> [<chapter_id> ...] [--no-figures] [--no-embed]
python scripts/terra_textbook.py --embed <chapter_id>     # only fill missing embeddings of the latest run

Each chapter costs about 7-9k Terra tokens per page (free offer) plus a few cents of OpenAI embeddings; pages are
cached in backend/data/terra/<chapter_id>/pages/, so a rerun after a failure does not pay Terra again.
"""
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

if __name__ == "__main__":
    from dotenv import load_dotenv
    load_dotenv(os.path.join(ROOT, "backend", ".env"))
    from backend.services.terra_textbook import embed_stored_run, run_chapter
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    if not args:
        raise SystemExit(__doc__)
    for chapter_id in args:
        if "--embed" in sys.argv:
            print(embed_stored_run(chapter_id))
            continue
        report = run_chapter(chapter_id, figures="--no-figures" not in sys.argv, embed="--no-embed" not in sys.argv,
                             progress=lambda p: print(f"  [{p['progress']:3d}%] {p['message']}", flush=True))
        print(json.dumps({k: report[k] for k in ("chapter", "run_id", "pages", "pages_flagged", "tokens", "chunks",
                                                 "chunks_without_subtopic", "subtopics_without_text", "figures", "seconds")},
                         ensure_ascii=False, indent=1))
