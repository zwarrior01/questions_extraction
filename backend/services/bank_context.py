"""
Question-bank context for generation: style anchors + already-covered concepts.

* Style anchors: a few official NCERT Exemplar items of the same chapter (the
  hardest relevant ones). Showing the model real exam-grade items is the
  cheapest, most reliable way to stop it drifting to easy, generic questions.
* Covered concepts: the most frequent ``required_keywords`` already in the
  chapter's bank, so new items test other ideas instead of repeating them.

One Supabase read per chapter, cached in-process; budget ~400 prompt tokens.
Failures degrade silently to "no context" -- generation never depends on it.
"""

import os
import re
import time
from collections import Counter
from typing import Any, Dict, List, Optional, Tuple

ANCHOR_COUNT = int(os.getenv("BANK_ANCHORS", "3"))
COVERED_LIMIT = int(os.getenv("BANK_COVERED_CONCEPTS", "40"))
ANCHOR_CHARS = 280
_TTL = 600
_cache: Dict[str, Tuple[float, List[Dict[str, Any]]]] = {}


def _load_chapter_rows(chapter_id: str) -> List[Dict[str, Any]]:
    hit = _cache.get(chapter_id)
    if hit and time.time() - hit[0] < _TTL:
        return hit[1]
    from backend.services.supabase_service import get_supabase_client
    rows = get_supabase_client().table("staged_questions").select("question_data") \
        .eq("question_data->>chapter_id", chapter_id).limit(1500).execute().data or []
    data = [r.get("question_data") or {} for r in rows]
    _cache[chapter_id] = (time.time(), data)
    return data


def load_reference_questions(chapter_id: Optional[str], subtopic_ids: List[str]) -> List[Dict[str, Any]]:
    """
    Existing questions a new item must not duplicate: the chapter's staged rows plus production rows of
    its subtopics (promoted rows leave staging, so staging alone misses most of the bank). Cached.
    """
    out: List[Dict[str, Any]] = list(_load_chapter_rows(chapter_id)) if chapter_id else []
    ids = sorted({str(s) for s in subtopic_ids if s})
    if not ids:
        return out
    key = "prod:" + ",".join(ids)
    hit = _cache.get(key)
    if hit and time.time() - hit[0] < _TTL:
        return out + hit[1]
    from backend.services.supabase_service import get_supabase_client
    sb = get_supabase_client()
    prod: List[Dict[str, Any]] = []
    for i in range(0, len(ids), 50):
        prod += sb.table("questions").select("question_text,question_type,question_data") \
            .in_("subtopic_id", ids[i:i + 50]).limit(2000).execute().data or []
    _cache[key] = (time.time(), prod)
    return out + prod


def _terms(text: str) -> set:
    return {w for w in re.findall(r"[a-z]{4,}", (text or "").lower())}


def _compact(q: Dict[str, Any]) -> str:
    stem = re.sub(r"\s+", " ", str(q.get("question_text") or "")).strip()
    opts = (q.get("question_data") or {}).get("options") if isinstance(q.get("question_data"), dict) else None
    if isinstance(opts, list) and opts:
        stem += " | options: " + " / ".join(str(o.get("text", "") if isinstance(o, dict) else o)[:50] for o in opts[:4])
    return stem[:ANCHOR_CHARS]


def select_anchors(rows: List[Dict[str, Any]], focus: List[str], question_type: Optional[str],
                   k: int = ANCHOR_COUNT) -> List[str]:
    """Pick the k most relevant, most demanding exemplar items (deterministic)."""
    focus_terms = set().union(*[_terms(f) for f in focus]) if focus else set()
    want_type = str(question_type or "").lower()
    scored = []
    for q in rows:
        if not str(q.get("source_kind") or "").startswith("ncert_exemplar"):
            continue
        text = str(q.get("question_text") or "")
        if len(text) < 40:
            continue
        overlap = len(focus_terms & _terms(text + " " + " ".join(q.get("required_keywords") or [])))
        try:
            diff = int(q.get("difficulty_level") or 3)
        except (TypeError, ValueError):
            diff = 3
        type_bonus = 1 if want_type in ("", "mixed") or q.get("question_type") == want_type else 0
        scored.append((overlap * 3 + diff + type_bonus * 2 + min(len(text), 400) / 200, text, q))
    scored.sort(key=lambda t: (-t[0], t[1]))
    return [_compact(q) for _, _, q in scored[:k]]


def covered_concepts(rows: List[Dict[str, Any]], limit: int = COVERED_LIMIT) -> List[str]:
    """Most frequent diagnostic keywords already in the bank (appearing >= 2 times)."""
    counts: Counter = Counter()
    for q in rows:
        for kw in q.get("required_keywords") or []:
            if isinstance(kw, str) and kw.strip():
                counts[kw.strip().lower().replace(" ", "_")] += 1
    return [k for k, n in counts.most_common(limit) if n >= 2]


def get_bank_context(chapter_id: str, focus: List[str], question_type: Optional[str]) -> Tuple[List[str], List[str]]:
    try:
        rows = _load_chapter_rows(chapter_id)
    except Exception as e:
        print(f"[Bank Context] Skipped (could not read bank): {e}")
        return [], []
    return select_anchors(rows, focus, question_type), covered_concepts(rows)
