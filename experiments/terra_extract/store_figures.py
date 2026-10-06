"""
Store a chapter's checked figure crops: upload to the public bucket "textbook-figures" (<chapter_id>/<file>.png),
upsert one textbook_figures row per figure (on chapter_id + label; nothing is deleted), and write the JSON manifest
backend/data/textbook_figures/<chapter_id>.json for the notes / SVG pipelines.

python experiments/terra_extract/store_figures.py gravitation [--review p04_Fig_7_4=reason ...]
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from run import CHAPTERS, ROOT  # noqa: E402
from terra_page import FIGS, MODEL, TDIR  # noqa: E402

BUCKET = "textbook-figures"


def ensure_bucket(sb):
    if not any(b.name == BUCKET for b in sb.storage.list_buckets()):
        sb.storage.create_bucket(BUCKET, options={"public": True})


if __name__ == "__main__":
    from dotenv import load_dotenv
    load_dotenv(os.path.join(ROOT, "backend", ".env"))
    sys.path.insert(0, ROOT)
    from backend.services.supabase_service import get_supabase_client
    ch = next(c for c in CHAPTERS if c["key"] == sys.argv[1])
    review = dict(a.split("=", 1) for a in sys.argv[2:] if "=" in a)   # file stem -> why it needs review
    figs = [f for f in json.load(open(os.path.join(TDIR, f"{ch['key']}_figures.json"), encoding="utf-8")) if f.get("file")]
    sb = get_supabase_client()
    ensure_bucket(sb)
    topics = {t["section_number"]: t["id"] for t in sb.table("topics").select("id,section_number")
              .eq("chapter_id", ch["id"]).execute().data or [] if t.get("section_number")}
    manifest = []
    for f in figs:
        path = f"{ch['id']}/{f['file']}"
        with open(os.path.join(FIGS, ch["key"], f["file"]), "rb") as fh:
            sb.storage.from_(BUCKET).upload(path, fh.read(), {"content-type": "image/png", "upsert": "true"})
        url = sb.storage.from_(BUCKET).get_public_url(path).rstrip("?")   # the client appends a bare "?"
        why = review.get(f["file"][:-4])
        row = {"chapter_id": ch["id"], "page": f["page"], "section_number": f.get("section_number"),
               "topic_id": topics.get(f.get("section_number")), "label": f["label"], "caption": f.get("caption"),
               "inner_labels": f.get("inner_labels") or [], "box": f.get("box"),
               "crop_box": {"px": f["px"], "page_px": f["page_px"]}, "storage_path": path, "image_url": url,
               "source_model": MODEL, "check_status": "needs-review" if why else "ok", "check_notes": why}
        sb.table("textbook_figures").upsert(row, on_conflict="chapter_id,label").execute()
        manifest.append({k: row[k] for k in ("label", "caption", "inner_labels", "page", "section_number", "topic_id",
                                             "image_url", "check_status", "check_notes")})
    out = os.path.join(ROOT, "backend", "data", "textbook_figures")
    os.makedirs(out, exist_ok=True)
    json.dump({"chapter_id": ch["id"], "chapter": ch["key"], "figures": manifest},
              open(os.path.join(out, f"{ch['id']}.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"stored {len(manifest)} figures; needs-review: {[m['label'] for m in manifest if m['check_status'] != 'ok']}")
    print("manifest:", os.path.join(out, f"{ch['id']}.json"))
