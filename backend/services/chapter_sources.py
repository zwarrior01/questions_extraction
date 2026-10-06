"""
Automatic source resolution from the ``chapters`` table.

Every chapter row already carries ``textbook_url``, ``exemplar_questions`` and
``exemplar_answers`` (usually Google Drive share links). Instead of asking the
user to paste textbook text for each generation, pipelines call
``build_chapter_sources()`` which:

  * downloads the PDF once (Drive links handled via textbook_service, cached on disk),
  * extracts per-page text once (cached as JSON next to the PDF),
  * selects only the textbook sections relevant to the requested subtopics
    (or an evenly spread slice of every section for chapter-level work),
    keeping prompts small and covering the WHOLE chapter instead of its first
    8,000 characters.
"""

import hashlib
import json
import os
import re
from typing import Any, Dict, List, Optional, Tuple

from backend.services.pdf_text import extract_pages, text_quality

DATA_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data")
TEXT_CACHE_DIR = os.path.join(DATA_DIR, "text_cache")
TEXTBOOK_CONTEXT_CHARS = int(os.getenv("TEXTBOOK_CONTEXT_CHARS", "24000"))

_page_cache: Dict[str, List[str]] = {}
_repaired_chars: Dict[str, int] = {}   # symbol-font characters fixed per PDF (reported by chapter checks)

# NCERT-style numbered headings, e.g. "3.4 Addition and Subtraction of Vectors"
SECTION_HEADING_RE = re.compile(r"(?m)^[ \t]*(\d{1,2}\.\d{1,2}(?:\.\d{1,2})?)[ \t]+([A-Z][^\n]{2,90})$")


def is_drive_url(url: str) -> bool:
    return bool(url) and ("drive.google.com" in url or "docs.google.com" in url)


def _cache_key(url: str) -> str:
    from backend.services.textbook_service import extract_gdrive_id
    return extract_gdrive_id(url) or hashlib.sha256(url.encode("utf-8")).hexdigest()[:24]


def load_pdf_bytes(url: str) -> bytes:
    """Downloads (or loads the cached copy of) a PDF from a Drive link, URL or local path."""
    from backend.services.textbook_service import download_or_load_pdf
    return download_or_load_pdf(url)


def load_pdf_pages(url: str) -> List[str]:
    """Returns per-page extracted text, cached in memory and on disk."""
    url = (url or "").strip()
    if not url:
        return []
    key = _cache_key(url)
    if key in _page_cache:
        return _page_cache[key]

    # v2: column-aware reading order + symbol-font repair (v1 caches hold pypdf text and are ignored)
    cache_path = os.path.join(TEXT_CACHE_DIR, f"{key}.v2.json")
    if os.path.exists(cache_path):
        try:
            with open(cache_path, "r", encoding="utf-8") as f:
                cached = json.load(f)
            pages, _repaired_chars[key] = cached["pages"], cached.get("repaired_chars", 0)
            _page_cache[key] = pages
            return pages
        except Exception:
            pass

    pages, _repaired_chars[key] = extract_pages(load_pdf_bytes(url))
    _page_cache[key] = pages
    try:
        os.makedirs(TEXT_CACHE_DIR, exist_ok=True)
        with open(cache_path, "w", encoding="utf-8") as f:
            json.dump({"reader": "pdfium-columns", "repaired_chars": _repaired_chars[key], "pages": pages}, f)
    except Exception as e:
        print(f"[Chapter Sources] Could not write text cache: {e}")
    return pages


def load_document_text(url: str) -> str:
    return "\n\n".join(load_pdf_pages(url))


# ---------------------------------------------------------------------------
# Chapter records
# ---------------------------------------------------------------------------

def get_chapter_record(chapter_id: str) -> Optional[Dict[str, Any]]:
    from backend.services.supabase_service import get_supabase_client
    res = get_supabase_client().table("chapters").select("*").eq("id", chapter_id).execute()
    return (res.data or [None])[0]


def get_subject_chapters(subject_id: str) -> List[Dict[str, Any]]:
    from backend.services.supabase_service import get_supabase_client
    res = get_supabase_client().table("chapters").select("*").eq("subject_id", subject_id).order("sequence_order").execute()
    return res.data or []


def _textbook_text_from_chunks(chapter_id: str) -> str:
    """Fallback: reassemble text from already-embedded textbook_chunks."""
    from backend.services.supabase_service import get_supabase_client
    res = get_supabase_client().table("textbook_chunks").select("page_start, chunk_text") \
        .eq("chapter_id", chapter_id).order("page_start").execute()
    return "\n".join(r.get("chunk_text") or "" for r in res.data or [])


def get_chapter_textbook_text(chapter_id: str, chapter: Optional[Dict[str, Any]] = None) -> Tuple[str, Dict[str, Any]]:
    """Returns (full_text, info). Tries the chapter's Terra transcription first (exact text and LaTeX formulas,
    see terra_textbook.py), then the PDF text layer, then embedded textbook_chunks."""
    chapter = chapter or get_chapter_record(chapter_id) or {}
    url = (chapter.get("textbook_url") or "").strip()
    info: Dict[str, Any] = {"url": url, "origin": None, "error": None}
    if os.getenv("TEXTBOOK_TEXT_SOURCE", "terra") != "pdf":   # set TEXTBOOK_TEXT_SOURCE=pdf to force the classic text
        try:
            from backend.services.terra_textbook import chapter_pages_text
            pages = chapter_pages_text(chapter_id)
            if pages and len("".join(pages).strip()) >= 200:
                info.update(origin="terra", quality=text_quality(pages), repaired_chars=0, pages=len(pages))
                return "\n\n".join(pages), info
        except Exception as e:
            info["terra_error"] = str(e)[:200]
    if url:
        try:
            text = load_document_text(url)
            if len(text.strip()) >= 200:
                info["origin"] = "pdf"
                # callers decide whether unreadable text is acceptable
                info["quality"] = text_quality(_page_cache.get(_cache_key(url)) or [text])
                info["repaired_chars"] = _repaired_chars.get(_cache_key(url), 0)
                return text, info
            info["error"] = "PDF contained no extractable text"
        except Exception as e:
            info["error"] = str(e)
    try:
        text = _textbook_text_from_chunks(chapter_id)
        if text.strip():
            info["origin"] = "textbook_chunks"
            return text, info
    except Exception as e:
        info["error"] = info["error"] or str(e)
    return "", info


# ---------------------------------------------------------------------------
# Relevant-section selection
# ---------------------------------------------------------------------------

def split_into_sections(text: str) -> List[Dict[str, str]]:
    """Splits textbook text on NCERT numbered headings. Text before the first heading is 'Introduction'."""
    matches = list(SECTION_HEADING_RE.finditer(text or ""))
    if not matches:
        return [{"heading": "Chapter", "body": text or ""}]
    sections = []
    if matches[0].start() > 0 and text[:matches[0].start()].strip():
        sections.append({"heading": "Introduction", "body": text[:matches[0].start()]})
    for i, m in enumerate(matches):
        end = matches[i + 1].start() if i + 1 < len(matches) else len(text)
        sections.append({"heading": f"{m.group(1)} {m.group(2).strip()}", "body": text[m.start():end]})
    return sections


def _terms(text: str) -> set:
    return {w for w in re.findall(r"[a-z]{4,}", (text or "").lower())}


def select_relevant_context(text: str, focus_terms: Optional[List[str]] = None,
                            budget_chars: int = TEXTBOOK_CONTEXT_CHARS) -> str:
    """
    Keeps prompts within ``budget_chars`` while preserving what matters:
      * with focus terms (subtopic names / keywords): the best-matching sections,
        in document order;
      * without focus terms: an even share of EVERY section, so later sections
        of the chapter are never silently dropped.
    """
    text = text or ""
    if len(text) <= budget_chars:
        return text
    sections = split_into_sections(text)
    focus = _terms(" ".join(focus_terms or []))

    if focus:
        scored = []
        for idx, sec in enumerate(sections):
            head_terms = _terms(sec["heading"])
            body_terms = _terms(sec["body"][:4000])
            score = 3 * len(focus & head_terms) + len(focus & body_terms)
            scored.append((score, idx))
        chosen, used = set(), 0
        for score, idx in sorted(scored, reverse=True):
            if score <= 0:
                break
            size = len(sections[idx]["body"])
            if used + size > budget_chars and chosen:
                continue
            chosen.add(idx)
            used += min(size, budget_chars)
        if chosen:
            out = "\n".join(sections[i]["body"] for i in sorted(chosen))
            return out[:budget_chars]

    share = max(400, budget_chars // max(1, len(sections)))
    return "\n".join(sec["body"][:share] for sec in sections)[:budget_chars]


# ---------------------------------------------------------------------------
# Public helpers used by routers / services
# ---------------------------------------------------------------------------

def has_textbook_source(sources: Optional[List[Dict[str, Any]]]) -> bool:
    for s in sources or []:
        if (s.get("type") or "textbook") == "textbook" and ((s.get("content") or "").strip() or (s.get("url") or "").strip()):
            return True
    return False


def build_chapter_sources(
    chapter_id: Optional[str],
    provided_sources: Optional[List[Dict[str, Any]]] = None,
    focus_terms: Optional[List[str]] = None,
    budget_chars: int = TEXTBOOK_CONTEXT_CHARS,
) -> List[Dict[str, Any]]:
    """
    Returns ``provided_sources`` plus the chapter's textbook (from chapters.textbook_url)
    when the caller did not supply one. Never raises: on any failure the provided
    sources are returned unchanged.
    """
    sources = [dict(s) for s in (provided_sources or []) if s]
    # Blank placeholder sources from the UI carry no information.
    sources = [s for s in sources if (s.get("content") or "").strip() or (s.get("url") or "").strip()]
    if not chapter_id or has_textbook_source(sources):
        return sources
    try:
        chapter = get_chapter_record(chapter_id) or {}
        text, info = get_chapter_textbook_text(chapter_id, chapter)
        if not text.strip():
            print(f"[Chapter Sources] No textbook text for chapter {chapter_id}: {info.get('error')}")
            return sources
        selected = select_relevant_context(text, focus_terms, budget_chars)
        sources.insert(0, {
            "type": "textbook",
            "title": f"NCERT Textbook - {chapter.get('name') or 'Chapter'}",
            "url": info.get("url") or "",
            "content": selected,
        })
        print(f"[Chapter Sources] Auto-attached textbook for '{chapter.get('name')}' "
              f"({len(selected)}/{len(text)} chars, origin={info['origin']}).")
    except Exception as e:
        print(f"[Chapter Sources] Auto textbook attach failed for {chapter_id}: {e}")
    return sources


def chapter_sources_status(chapter_id: str) -> Dict[str, Any]:
    """Summary for the UI: which sources exist for a chapter and what is already processed."""
    from backend.services.supabase_service import get_supabase_client, get_chapter_taxonomy
    client = get_supabase_client()
    chapter = get_chapter_record(chapter_id)
    if not chapter:
        raise ValueError("Chapter not found.")

    def _count(table: str, column: str, value: str) -> int:
        try:
            res = client.table(table).select("id", count="exact").eq(column, value).limit(1).execute()
            return int(res.count or 0)
        except Exception:
            return 0

    taxonomy = get_chapter_taxonomy(chapter_id) or []
    return {
        "chapter_id": chapter_id,
        "chapter_name": chapter.get("name"),
        "sequence_order": chapter.get("sequence_order"),
        "subject_id": chapter.get("subject_id"),
        "textbook_url": chapter.get("textbook_url") or "",
        "exemplar_questions_url": chapter.get("exemplar_questions") or "",
        "exemplar_answers_url": chapter.get("exemplar_answers") or "",
        "has_textbook": bool((chapter.get("textbook_url") or "").strip()),
        "has_exemplar": bool((chapter.get("exemplar_questions") or "").strip()),
        "has_exemplar_answers": bool((chapter.get("exemplar_answers") or "").strip()),
        "exemplar_answers_inline": bool((chapter.get("exemplar_answers") or "").strip())
            and _cache_key((chapter.get("exemplar_answers") or "").strip()) == _cache_key((chapter.get("exemplar_questions") or "").strip()),
        "textbook_chunks_count": _count("textbook_chunks", "chapter_id", chapter_id),
        "topics_count": len(taxonomy),
        "subtopics_count": sum(len(t.get("subtopics") or []) for t in taxonomy),
        "exemplar_staged_count": _count("staged_questions", "session_id", exemplar_session_id(chapter_id)),
    }


def set_exemplar_answers(chapter_id: str, url: str = "", same_as_questions: bool = False) -> Dict[str, Any]:
    """Fills chapters.exemplar_answers. same_as_questions: the questions PDF prints the answers too."""
    from backend.services.supabase_service import get_supabase_client
    chapter = get_chapter_record(chapter_id)
    if not chapter:
        raise ValueError("Chapter not found.")
    q_url = (chapter.get("exemplar_questions") or "").strip()
    value = q_url if same_as_questions else (url or "").strip()
    if not value:
        raise ValueError("Give an answers URL, or choose to use the questions PDF for answers too.")
    if not re.match(r"^(https?://|[A-Za-z]:\\|/)", value):
        raise ValueError("The answers link must be a URL (e.g. a Google Drive share link).")
    get_supabase_client().table("chapters").update({"exemplar_answers": value}).eq("id", chapter_id).execute()
    return chapter_sources_status(chapter_id)


def exemplar_session_id(chapter_id: str) -> str:
    return f"exemplar_{str(chapter_id).replace('-', '')[:12]}"
