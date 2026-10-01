"""
Study notes in the database (table chapter_notes, migration 20260930_chapter_notes.sql).

- Reading published notes uses the normal (anon) client: the table's row-level security lets anyone read
  status = 'published' rows and nothing else.
- Saving needs the service-role key (SUPABASE_SERVICE_ROLE_KEY in backend/.env), because students must not be able
  to write notes with the public key. Without it, save_note raises NotesStoreUnavailable and the pipeline keeps the
  JSON files only.
- A new generation is a new version; publishing it marks the previous published version "superseded". Nothing is
  deleted.

The read side returns the same shapes as the old files (manifest.json, <n>.note.json, verify/<n>.verify.json), so
the notes page and the Flutter app only change where they fetch from.
"""

import os
import re
import time
from typing import Any, Dict, List, Optional

_service = None
_anon_client = None


class NotesStoreUnavailable(RuntimeError):
    pass


def _anon():
    # one client for the process: creating one takes seconds, and a reused one keeps its connection open
    global _anon_client
    if _anon_client is None:
        from backend.services.supabase_service import get_supabase_client
        _anon_client = get_supabase_client()
    return _anon_client


def warm() -> None:
    """Create the read client and open its connection (called in the background at startup)."""
    try:
        _anon().table("chapter_notes").select("id").limit(1).execute()
    except Exception as e:
        print(f"notes: warm-up failed ({e}); the first request will connect instead")


def _service_client():
    global _service
    if _service is None:
        key = (os.getenv("SUPABASE_SERVICE_ROLE_KEY") or "").strip()
        url = (os.getenv("SUPABASE_URL") or "").strip()
        if not key or not url:
            raise NotesStoreUnavailable("SUPABASE_SERVICE_ROLE_KEY is not set in backend/.env: notes were saved to files only")
        from supabase import create_client
        _service = create_client(url, key)
    return _service


def _num_key(n: str) -> List[int]:
    return [int(x) for x in re.findall(r"\d+", n or "")] or [999]


# ---------------------------------------------------------------------------------------------------- write
def save_note(chapter_id: str, section: str, title: str, content: Dict[str, Any], *, topic_id: Optional[str] = None,
              subtopics: Optional[list] = None, verification: Optional[dict] = None, model: Optional[str] = None,
              cost_usd: Optional[float] = None, source_hash: Optional[str] = None, publish: bool = True) -> Dict[str, Any]:
    """Store a new version of a topic's note; with publish=True it becomes the one students see."""
    sb = _service_client()
    prev = sb.table("chapter_notes").select("version").eq("chapter_id", chapter_id).eq("section_number", section) \
        .order("version", desc=True).limit(1).execute().data
    version = (prev[0]["version"] + 1) if prev else 1
    now = time.strftime("%Y-%m-%dT%H:%M:%S%z")
    if publish:   # only one published row per topic (partial unique index): retire the old one first
        sb.table("chapter_notes").update({"status": "superseded"}).eq("chapter_id", chapter_id) \
            .eq("section_number", section).eq("status", "published").execute()
    row = {"chapter_id": chapter_id, "topic_id": topic_id, "section_number": section, "title": title, "version": version,
           "status": "published" if publish else "draft", "content": content, "subtopics": subtopics,
           "verification": verification, "model": model, "cost_usd": cost_usd, "source_hash": source_hash,
           "published_at": now if publish else None}
    return sb.table("chapter_notes").insert(row).execute().data[0]


# ---------------------------------------------------------------------------------------------------- read
def published_manifest(chapter_id: str) -> Optional[Dict[str, Any]]:
    """The chapter manifest the notes page expects, built from published notes (+ out-of-syllabus topics)."""
    sb = _anon()
    rows = sb.table("chapter_notes").select("section_number,title,topic_id,subtopics,jev:verification->jev,model,version,published_at") \
        .eq("chapter_id", chapter_id).eq("status", "published").execute().data or []
    if not rows:
        return None
    ch = (sb.table("chapters").select("id,name,sequence_order,subject_id").eq("id", chapter_id).limit(1).execute().data or [{}])[0]
    subject = ""
    if ch.get("subject_id"):
        s = sb.table("subjects").select("name,category").eq("id", ch["subject_id"]).limit(1).execute().data or [{}]
        cat, name = (s[0].get("category") or ""), (s[0].get("name") or "")
        subject = cat if cat and cat.lower() not in ("science", "general") else name
    topics = []
    for r in rows:
        topics.append({"id": r.get("topic_id"), "number": r["section_number"], "name": r["title"], "status": "ready",
                       "file": f"{r['section_number']}.note.json", "subtopics": r.get("subtopics") or [],
                       "model": r.get("model"), "version": r.get("version"), "generated_on": (r.get("published_at") or "")[:10],
                       **({"jev": r["jev"]} if r.get("jev") else {}), **({"unmapped": True} if not r.get("topic_id") else {})})
    done = {t["number"] for t in topics}
    for t in sb.table("topics").select("id,name,section_number").eq("chapter_id", chapter_id).eq("in_syllabus", False).execute().data or []:
        if t.get("section_number") and t["section_number"] not in done:
            topics.append({"id": t["id"], "number": t["section_number"], "status": "not-in-textbook",
                           "name": re.sub(r"^\s*\d{1,2}\.\d{1,2}\s+", "", t["name"]),
                           "note": "This section has no body text in the current NCERT book (rationalised syllabus)."})
    topics.sort(key=lambda t: _num_key(t["number"]))
    name = ch.get("name") or ""
    return {"schema": "qx-notes-chapter/v1", "source": "database",
            "chapter": {"id": chapter_id, "number": ch.get("sequence_order"), "name": name.title() if name.isupper() else name,
                        "subject": subject.title() if subject.isupper() else subject},
            "topics": topics}


def published_note(chapter_id: str, section: str) -> Optional[Dict[str, Any]]:
    rows = _anon().table("chapter_notes").select("content").eq("chapter_id", chapter_id).eq("section_number", section) \
        .eq("status", "published").limit(1).execute().data
    return rows[0]["content"] if rows else None


def published_verification(chapter_id: str, section: str) -> Optional[Dict[str, Any]]:
    rows = _anon().table("chapter_notes").select("verification").eq("chapter_id", chapter_id).eq("section_number", section) \
        .eq("status", "published").limit(1).execute().data
    v = (rows[0].get("verification") if rows else None) or {}
    return v.get("report") if v.get("report") else None
