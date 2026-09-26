"""
Subtopic resolution shared by every pipeline that writes questions
(AI generation, blueprint execution, NCERT Exemplar import, HITL wizard export,
promotion to production).

Why this exists
---------------
Questions were frequently left unlinked (or silently linked to the chapter's
*first* subtopic) because:
  * the LLM was asked to echo full 36-char UUIDs, which it truncates or invents;
  * any unknown value fell back to ``available_subtopics[0]``;
  * the HITL export never sent a chapter/subtopic at all.

The fix is a single catalog of short keys ("S1", "S2", ...) that prompts use
instead of UUIDs (fewer tokens, no hallucinated IDs), plus a deterministic
resolver that accepts keys, UUIDs, UUID prefixes, names or fuzzy names, and a
lexical/LLM classifier for questions that arrive with no subtopic at all.
"""

import re
from difflib import SequenceMatcher
from typing import Any, Dict, Iterable, List, Optional

UUID_RE = re.compile(r"^[0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{12}$")
KEY_RE = re.compile(r"^\s*\[?S(\d{1,3})\]?\s*$", re.IGNORECASE)

_STOPWORDS = {
    "the", "and", "for", "with", "from", "into", "that", "this", "which", "what", "when", "where",
    "are", "is", "of", "in", "on", "to", "a", "an", "by", "as", "at", "or", "its", "their", "be",
    "find", "calculate", "determine", "following", "given", "shown", "value", "will", "if", "then",
    "correct", "statement", "statements", "option", "options", "true", "false", "match", "column",
}


def is_uuid(value: Any) -> bool:
    return bool(value) and bool(UUID_RE.match(str(value).strip()))


def _norm(text: str) -> str:
    return re.sub(r"[^a-z0-9]+", " ", str(text or "").lower()).strip()


def _tokens(text: str) -> List[str]:
    return [t for t in _norm(text).split() if len(t) > 2 and t not in _STOPWORDS]


def _stem(token: str) -> str:
    for suffix in ("ations", "ation", "ing", "ies", "es", "s"):
        if token.endswith(suffix) and len(token) - len(suffix) >= 4:
            return token[: -len(suffix)]
    return token


# ---------------------------------------------------------------------------
# Catalog
# ---------------------------------------------------------------------------

def build_subtopic_catalog(taxonomy: Optional[List[Dict[str, Any]]]) -> List[Dict[str, Any]]:
    """
    Flattens ``get_chapter_taxonomy()`` output ([{id, name, subtopics:[{id, name}]}])
    into an ordered catalog with stable short keys.
    """
    catalog: List[Dict[str, Any]] = []
    for topic in taxonomy or []:
        t_name = str(topic.get("name") or "").strip()
        for sub in topic.get("subtopics") or []:
            s_id = str(sub.get("id") or "").strip()
            s_name = str(sub.get("name") or "").strip()
            if not s_id or not s_name:
                continue
            catalog.append({
                "key": f"S{len(catalog) + 1}",
                "id": s_id,
                "name": s_name,
                "topic_id": str(topic.get("id") or ""),
                "topic_name": t_name,
                "focus_concepts": list(sub.get("focus_concepts") or []),
            })
    return catalog


def catalog_from_available_subtopics(available: Optional[List[Dict[str, Any]]]) -> List[Dict[str, Any]]:
    """Adapts the legacy ``[{id, name: 'Topic - Sub'}]`` lists into a catalog."""
    catalog: List[Dict[str, Any]] = []
    for s in available or []:
        s_id = str(s.get("id") or "").strip()
        if not s_id:
            continue
        full = str(s.get("name") or "")
        topic_name = s.get("topic_name") or ""
        sub_name = s.get("subtopic_name") or ""
        if not sub_name:
            if " - " in full and not topic_name:
                topic_name, sub_name = [p.strip() for p in full.split(" - ", 1)]
            else:
                sub_name = full
        catalog.append({
            "key": f"S{len(catalog) + 1}",
            "id": s_id,
            "name": sub_name,
            "topic_id": str(s.get("topic_id") or ""),
            "topic_name": topic_name,
            "focus_concepts": list(s.get("focus_concepts") or []),
        })
    return catalog


def load_chapter_catalog(chapter_id: Optional[str]) -> List[Dict[str, Any]]:
    """Fetches a chapter's taxonomy from Supabase and returns its catalog ([] on failure)."""
    if not chapter_id or not is_uuid(chapter_id):
        return []
    try:
        from backend.services.supabase_service import get_chapter_taxonomy
        return build_subtopic_catalog(get_chapter_taxonomy(chapter_id) or [])
    except Exception as e:
        print(f"[Taxonomy Resolver] Could not load taxonomy for chapter {chapter_id}: {e}")
        return []


def format_catalog_for_prompt(catalog: List[Dict[str, Any]]) -> str:
    """Compact prompt block: one line per subtopic, grouped by topic. ~8 tokens/line."""
    lines: List[str] = []
    current_topic = None
    for entry in catalog:
        if entry["topic_name"] != current_topic:
            current_topic = entry["topic_name"]
            lines.append(f"# {current_topic or 'General'}")
        lines.append(f"{entry['key']}: {entry['name']}")
    return "\n".join(lines)


# ---------------------------------------------------------------------------
# Resolution
# ---------------------------------------------------------------------------

def resolve_subtopic_id(value: Any, catalog: List[Dict[str, Any]], min_fuzzy: float = 0.82) -> Optional[str]:
    """
    Maps a raw LLM/user value onto a real subtopic UUID from ``catalog``.
    Accepts: short key ("S3"), exact UUID, UUID prefix (>= 8 chars), subtopic
    name, "Topic - Subtopic", or a close fuzzy name. Returns None when unsure --
    never a silent default.
    """
    if value is None or not catalog:
        return None
    raw = str(value).strip()
    if not raw:
        return None

    m = KEY_RE.match(raw)
    if m:
        idx = int(m.group(1)) - 1
        if 0 <= idx < len(catalog):
            return catalog[idx]["id"]

    lowered = raw.lower()
    for entry in catalog:
        if entry["id"].lower() == lowered:
            return entry["id"]

    if re.fullmatch(r"[0-9a-fA-F-]{8,35}", raw):
        prefix_hits = [e for e in catalog if e["id"].lower().startswith(lowered)]
        if len(prefix_hits) == 1:
            return prefix_hits[0]["id"]

    candidates = [raw]
    if " - " in raw:
        candidates.append(raw.split(" - ", 1)[1])
    for cand in candidates:
        n = _norm(cand)
        if not n:
            continue
        for entry in catalog:
            if _norm(entry["name"]) == n:
                return entry["id"]

    best_id, best_score = None, 0.0
    for cand in candidates:
        n = _norm(cand)
        if len(n) < 4:
            continue
        for entry in catalog:
            score = SequenceMatcher(None, n, _norm(entry["name"])).ratio()
            if score > best_score:
                best_id, best_score = entry["id"], score
    if best_score >= min_fuzzy:
        return best_id
    return None


def catalog_entry(subtopic_id: Optional[str], catalog: List[Dict[str, Any]]) -> Optional[Dict[str, Any]]:
    if not subtopic_id:
        return None
    for entry in catalog:
        if entry["id"] == subtopic_id:
            return entry
    return None


# ---------------------------------------------------------------------------
# Classification (for questions that arrive with no usable subtopic)
# ---------------------------------------------------------------------------

def question_text_for_matching(q: Dict[str, Any]) -> str:
    qd = q.get("question_data") if isinstance(q.get("question_data"), dict) else {}
    parts = [str(q.get("question_text") or "")]
    kw = q.get("required_keywords") or qd.get("required_keywords") or []
    if isinstance(kw, list):
        parts.append(" ".join(str(k).replace("_", " ") for k in kw))
    expl = q.get("explanation")
    if isinstance(expl, dict):
        parts.append(str(expl.get("summary") or ""))
        parts.append(str(expl.get("definition") or ""))
    return " ".join(parts)


def lexical_classify(text: str, catalog: List[Dict[str, Any]], min_score: float = 0.12) -> Optional[str]:
    """
    Zero-cost fallback: weighted token overlap between the question and each
    subtopic's name, focus concepts and parent topic. Returns None when no
    subtopic clears ``min_score``.
    """
    if not catalog:
        return None
    q_tokens = {_stem(t) for t in _tokens(text)}
    if not q_tokens:
        return None
    best_id, best_score = None, 0.0
    for entry in catalog:
        name_tokens = {_stem(t) for t in _tokens(entry["name"])}
        focus_tokens = {_stem(t) for t in _tokens(" ".join(str(f).replace("_", " ") for f in entry.get("focus_concepts") or []))}
        topic_tokens = {_stem(t) for t in _tokens(entry.get("topic_name") or "")}
        if not name_tokens:
            continue
        score = (
            1.0 * len(q_tokens & name_tokens) / len(name_tokens)
            + 0.5 * (len(q_tokens & focus_tokens) / len(focus_tokens) if focus_tokens else 0.0)
            + 0.25 * (len(q_tokens & topic_tokens) / len(topic_tokens) if topic_tokens else 0.0)
        )
        if score > best_score:
            best_id, best_score = entry["id"], score
    return best_id if best_score >= min_score else None


def build_classifier_prompt(catalog: List[Dict[str, Any]], questions: List[Dict[str, Any]]) -> str:
    q_lines = []
    for i, q in enumerate(questions, 1):
        text = re.sub(r"\s+", " ", question_text_for_matching(q))[:360]
        q_lines.append(f"Q{i}: {text}")
    return (
        "Assign each question to the ONE subtopic it primarily tests. Optionally list up to 2 "
        "secondary subtopics it also genuinely tests.\n\n"
        f"SUBTOPICS:\n{format_catalog_for_prompt(catalog)}\n\n"
        f"QUESTIONS:\n" + "\n".join(q_lines) + "\n\n"
        'Return ONLY JSON: [{"q":"Q1","s":"S3","also":["S5"]}, ...]. Use only keys listed above.'
    )


def classify_questions(
    questions: List[Dict[str, Any]],
    catalog: List[Dict[str, Any]],
    use_llm: bool = True,
    model_name: Optional[str] = None,
    api_key: Optional[str] = None,
    chunk_size: int = 25,
) -> List[Dict[str, Any]]:
    """
    Returns one ``{"subtopic_id", "secondary_subtopic_ids", "method"}`` per input
    question. Uses a compact Meta LLM call per ``chunk_size`` questions (short
    keys only, ~15 output tokens per question) and falls back to lexical
    matching per question when the LLM is unavailable or returns junk.
    """
    results: List[Dict[str, Any]] = [
        {"subtopic_id": None, "secondary_subtopic_ids": [], "method": None} for _ in questions
    ]
    if not catalog or not questions:
        return results

    if len(catalog) == 1:
        for r in results:
            r.update(subtopic_id=catalog[0]["id"], method="single_subtopic")
        return results

    if use_llm:
        try:
            import json_repair
            from backend.services.llm_generation_service import (
                get_meta_client, clean_json_text,
            )
            from backend.services.model_registry import get_task_model, get_task_fallback
            from backend.services.token_logger import log_token_usage

            client = get_meta_client(api_key)
            model = get_task_model("classification", model_name)
            fallback = get_task_fallback("classification") or model
            for start in range(0, len(questions), chunk_size):
                chunk = questions[start:start + chunk_size]
                messages = [
                    {"role": "system", "content": "You are an NCERT syllabus classifier. Output strict JSON only."},
                    {"role": "user", "content": build_classifier_prompt(catalog, chunk)},
                ]
                try:
                    resp = client.chat.completions.create(model=model, messages=messages, temperature=0)
                    used = model
                except Exception:
                    resp = client.chat.completions.create(model=fallback, messages=messages, temperature=0)
                    used = fallback
                log_token_usage(action="Subtopic Classification", model_name=used, items_count=len(chunk), response_obj=resp)
                parsed = json_repair.repair_json(clean_json_text(resp.choices[0].message.content or ""), return_objects=True)
                if isinstance(parsed, dict):
                    parsed = parsed.get("results") or parsed.get("items") or [parsed]
                for item in parsed if isinstance(parsed, list) else []:
                    if not isinstance(item, dict):
                        continue
                    m = re.search(r"(\d+)", str(item.get("q") or ""))
                    if not m:
                        continue
                    local_idx = int(m.group(1)) - 1
                    if not 0 <= local_idx < len(chunk):
                        continue
                    primary = resolve_subtopic_id(item.get("s"), catalog)
                    if not primary:
                        continue
                    secondary = []
                    for extra in item.get("also") or []:
                        sid = resolve_subtopic_id(extra, catalog)
                        if sid and sid != primary and sid not in secondary:
                            secondary.append(sid)
                    results[start + local_idx] = {
                        "subtopic_id": primary,
                        "secondary_subtopic_ids": secondary[:2],
                        "method": "llm",
                    }
        except Exception as e:
            print(f"[Taxonomy Resolver] LLM classification unavailable, using lexical fallback: {e}")

    for q, r in zip(questions, results):
        if not r["subtopic_id"]:
            sid = lexical_classify(question_text_for_matching(q), catalog)
            if sid:
                r.update(subtopic_id=sid, method="lexical")
    return results


def dedupe_ids(ids: Iterable[Optional[str]]) -> List[str]:
    out: List[str] = []
    for i in ids:
        if i and is_uuid(i) and i not in out:
            out.append(i)
    return out

