"""
Data for the process page: per chapter, the run's report + its stored chunks, proposals and figures (thumbnails
embedded, because the page cannot load images from other hosts). Writes out/page/chapters_data.json.

python experiments/terra_extract/page_data.py gravitation rotation   # one page, a tab per chapter
"""
import base64
import io
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from run import CHAPTERS, OUT, ROOT  # noqa: E402

# what was checked about the text, per chapter (from the checks run when the chapter was tested)
ACCURACY = {
    "gravitation": {"judge": {"equations": 170, "terra1": 169, "terra4": 160, "old": 125},
                    "note": "Compared word by word with the checked transcript, every page is at least 97.9% identical. "
                            "The differences are LaTeX spelling (\\frac or \\dfrac, cos 30 or cos30); one word, “foci”, "
                            "was dropped at a column break on page 2."},
    "rotation": {"judge": None,
                 "note": "Not judged by Muse again: the method was validated on Gravitation. Compared with the earlier "
                         "four-pages-per-call transcription of this chapter, no paragraph is missing; pages that score "
                         "lower hold the same sentences in a different order, mostly where a figure caption sits."},
}


def chapter_data(sb, ch):
    from PIL import Image
    rep = json.load(open(os.path.join(OUT, "marked", f"{ch['key']}_report.json"), encoding="utf-8"))
    run = rep["run_id"]
    chunks = sb.table("textbook_chunks_terra").select("chunk_index,section_number,subtopic_key,subtopic_id,page_start,page_end,"
                                                       "chunk_text,formulas,key_terms,figures").eq("chapter_id", ch["id"]) \
        .eq("run_id", run).order("chunk_index").execute().data
    topics = sb.table("topics").select("id,name,section_number,subtopics(id,name,source)").eq("chapter_id", ch["id"]).execute().data
    props = sb.table("textbook_taxonomy_proposals").select("*").eq("run_id", run).execute().data
    figs = sb.table("textbook_figures").select("label,page,section_number,caption,inner_labels,storage_path") \
        .eq("chapter_id", ch["id"]).order("page").execute().data
    for f in figs:
        im = Image.open(os.path.join(OUT, "terra1", "figs", ch["key"], os.path.basename(f["storage_path"]))).convert("RGB")
        im.thumbnail((360, 300))
        buf = io.BytesIO()
        im.save(buf, "JPEG", quality=78)
        f["thumb"] = "data:image/jpeg;base64," + base64.b64encode(buf.getvalue()).decode()
    filled = {k for sec in (rep.get("fill_missing") or {}).values() for k, v in sec["result"].items() if v.startswith("split")}
    fill_path = os.path.join(OUT, "marked", f"{ch['key']}_fill.json")
    fill = json.load(open(fill_path, encoding="utf-8")) if os.path.exists(fill_path) else {}
    return {"key": ch["key"], "accuracy": ACCURACY.get(ch["key"], {"judge": None, "note": ""}), "chapter": rep["chapter"],
            "run_id": run, "pages": rep["pages"], "fill_tokens": sum(v.get("tokens") or 0 for v in fill.values()),
            "filled_keys": sorted(filled), "proposals": props, "topics": topics, "chunks": chunks, "figures": figs}


if __name__ == "__main__":
    from dotenv import load_dotenv
    load_dotenv(os.path.join(ROOT, "backend", ".env"))
    sys.path.insert(0, ROOT)
    from backend.services.supabase_service import get_supabase_client
    sb = get_supabase_client()
    out = [chapter_data(sb, next(c for c in CHAPTERS if c["key"] == key)) for key in sys.argv[1:]]
    os.makedirs(os.path.join(OUT, "page"), exist_ok=True)
    path = os.path.join(OUT, "page", "chapters_data.json")
    json.dump({"chapters": out}, open(path, "w", encoding="utf-8"), ensure_ascii=False)
    print(path, os.path.getsize(path) // 1024, "KB")
