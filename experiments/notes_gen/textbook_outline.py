"""
Textbook-first chapter outline: the book decides what a chapter contains, the database is checked against it.

    python experiments/notes_gen/textbook_outline.py <chapter_id>      # one chapter
    python experiments/notes_gen/textbook_outline.py --all             # every chapter with a textbook_url

The outline, completeness check and reconcile live in backend/services/textbook_outline.py (also used to assign
topics to textbook_chunks). This script adds the per-chapter report:
experiments/notes_gen/outlines/<chapter_id>.json plus a one-screen summary. Nothing is written to the DB.
"""

import json
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, ROOT)
sys.path.insert(0, HERE)
import notes_core  # noqa: E402,F401  (loads backend/.env)
from backend.services.chapter_sources import get_chapter_record, get_chapter_textbook_text  # noqa: E402
from backend.services.supabase_service import get_chapter_taxonomy, get_supabase_client  # noqa: E402
from backend.services.textbook_outline import (  # noqa: E402,F401  (re-exported for chapter_notes.py)
    NUMBERED, _heading_like, build_outline, completeness, contents_list, norm, reconcile, section_text, words)

OUT_DIR = os.path.join(HERE, "outlines")


def chapter_outline(chapter_id: str, save: bool = True) -> dict:
    ch = get_chapter_record(chapter_id) or {}
    text, info = get_chapter_textbook_text(chapter_id, ch)
    report = {"schema": "qx-outline/v1", "chapter": {"id": chapter_id, "name": ch.get("name"), "number": ch.get("sequence_order")},
              "source": {"origin": info.get("origin"), "url": info.get("url"), "error": info.get("error"), "chars": len(text)},
              "generated": time.strftime("%Y-%m-%d %H:%M")}
    if not text:
        report["problem"] = "no textbook text"
        outline, rec = {"sections": [], "_text": ""}, {"rows": [], "counts": {}}
    else:
        outline = build_outline(text, ch.get("sequence_order") if str(ch.get("sequence_order") or "").isdigit() else None)
        rec = reconcile(outline, get_chapter_taxonomy(chapter_id))
    report.update({k: v for k, v in outline.items() if not k.startswith("_") and k != "sections"})
    if info.get("repaired_chars"):
        report["repaired_chars"] = info["repaired_chars"]
    report["text_quality"] = info.get("quality")
    report["completeness"] = completeness(outline, info.get("quality")) if text else \
        {"complete": False, "confidence": "low", "blockers": ["no textbook text"], "warnings": [], "checks": {}}
    report["sections"] = outline["sections"]
    report.update(rec)
    report["problems"] = problems(report)
    if save:
        os.makedirs(OUT_DIR, exist_ok=True)
        with open(os.path.join(OUT_DIR, f"{chapter_id}.json"), "w", encoding="utf-8") as fh:
            json.dump(report, fh, ensure_ascii=False, indent=1)
    report["_outline"] = outline
    return report


def problems(r: dict) -> list:
    out = [f"BLOCKER: {b}" for b in (r.get("completeness") or {}).get("blockers", [])]
    out += (r.get("completeness") or {}).get("warnings", [])
    if r.get("repaired_chars"):
        out.append(f"PDF text used a symbol font: {r['repaired_chars']} characters repaired; textbook_chunks stored "
                   "before the repair are garbled and need re-chunking")
    for row in r.get("rows", []):
        if row["status"] == "book-only":
            out.append(f"{row['number']} {row['title']}: in the book, no DB topic")
        elif row["status"] == "not-in-book":
            out.append(f"{row['number']} {row['db_topic']['name']}: DB topic, no body text in the book")
        elif row.get("db_topic", {}).get("title_mismatch"):
            out.append(f"{row['number']}: book says '{row['title']}', DB says '{row['db_topic']['name']}'")
    return out


def summary(r: dict) -> str:
    c, comp = r.get("counts", {}), r.get("completeness") or {}
    lines = [f"## {r['chapter']['name']} (ch {r['chapter']['number']})  text={r['source']['chars']} "
             f"contents-list={'yes' if r.get('contents_list') else 'no'}  repaired={r.get('repaired_chars', 0)}",
             f"   topics complete: {'YES' if comp.get('complete') else 'NO'} (confidence {comp.get('confidence')})",
             *[f"   BLOCKER  {b}" for b in comp.get("blockers", [])],
             *[f"   warning  {w}" for w in comp.get("warnings", [])],
             "   " + ", ".join(f"{k} {v}" for k, v in c.items() if v)]
    for row in r.get("rows", []):
        extra = (f" -> {row['resembles']}" if row["status"] == "custom" else "") + \
                (f"  [{len(row['book_subsections'])} book sub-sections]" if row.get("book_subsections") else "")
        lines.append(f"   {row['status']:12} {row['number'] or '-':6} {row['title'][:60]}{extra}")
    return "\n".join(lines)


if __name__ == "__main__":
    args = sys.argv[1:]
    if "--all" in args:
        ids = [c["id"] for c in get_supabase_client().table("chapters").select("id,textbook_url").execute().data
               if (c.get("textbook_url") or "").strip()]
    else:
        ids = args[:1]
    for cid in ids:
        print(summary(chapter_outline(cid)), flush=True)
