"""
Topic / subtopic changes that come out of the textbook-first pipeline. Nothing here runs on its own: a person
approves each proposal on /review/subtopics.html.

Rules:
- Every topic has at least one subtopic, because questions link to subtopics. A topic without one gets a subtopic
  with the topic's own name (the existing convention, e.g. "1.2 The international system of units").
- A book section with no DB topic gets one when its first subtopic is approved: "<number> <book title>",
  section_number set, source "textbook", plus the default subtopic.
- Approving a proposed subtopic inserts it (anchor_text = the words it starts with, source "model-approved") and links
  the stored chunks that teach it (matched by md5 of their text, from the chunk report).
- Nothing is deleted. Decisions are kept in data/taxonomy_decisions.json.
"""

import json
import os
import re
import time
from typing import Any, Dict, List, Optional

DATA_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data")
REPORTS_DIR = os.path.join(DATA_DIR, "chunk_reports")
DECISIONS_PATH = os.path.join(DATA_DIR, "taxonomy_decisions.json")


def _client():
    from backend.services.supabase_service import get_supabase_client
    return get_supabase_client()


def _key(chapter_id: str, section: str, name: str) -> str:
    return f"{chapter_id}|{section}|{name.strip().lower()}"


def load_decisions() -> Dict[str, Any]:
    try:
        return json.load(open(DECISIONS_PATH, encoding="utf-8"))
    except (OSError, ValueError):
        return {}


def _save_decision(key: str, value: Dict[str, Any]) -> None:
    d = load_decisions()
    d[key] = {**value, "at": time.strftime("%Y-%m-%d %H:%M")}
    os.makedirs(DATA_DIR, exist_ok=True)
    with open(DECISIONS_PATH, "w", encoding="utf-8") as fh:
        json.dump(d, fh, ensure_ascii=False, indent=1)


def ensure_default_subtopics(topic_ids: Optional[List[str]] = None) -> List[Dict[str, Any]]:
    """Give every topic (or the given ones) that has no subtopic a subtopic named like the topic. Returns the rows added."""
    sb = _client()
    q = sb.table("topics").select("id,name")
    topics = (q.in_("id", topic_ids) if topic_ids else q).execute().data or []
    if not topics:
        return []
    have = {r["topic_id"] for r in sb.table("subtopics").select("topic_id").in_("topic_id", [t["id"] for t in topics]).execute().data or []}
    rows = [{"topic_id": t["id"], "name": t["name"], "source": "default"} for t in topics if t["id"] not in have]
    return (sb.table("subtopics").insert(rows).execute().data or []) if rows else []


def _topic_for_section(chapter_id: str, section: str, title: str) -> Dict[str, Any]:
    """The DB topic for a book section, created (with its default subtopic) when the book has it but the DB does not."""
    sb = _client()
    rows = sb.table("topics").select("id,name,section_number").eq("chapter_id", chapter_id).eq("section_number", section).execute().data
    if rows:
        return {**rows[0], "created": False}
    t = sb.table("topics").insert({"chapter_id": chapter_id, "name": f"{section} {title}".strip(), "section_number": section,
                                   "source": "textbook"}).execute().data[0]
    ensure_default_subtopics([t["id"]])
    sb.table("textbook_chunks").update({"topic_id": t["id"]}).eq("chapter_id", chapter_id).eq("section_number", section).execute()
    return {**t, "created": True}


def _taxonomies(chapter_ids: List[str]) -> Dict[str, List[Dict[str, Any]]]:
    """{chapter_id: [topic with "subtopics"]} in two queries (the per-chapter helper makes many small ones)."""
    if not chapter_ids:
        return {}
    sb = _client()
    topics = sb.table("topics").select("id,name,chapter_id").in_("chapter_id", chapter_ids).execute().data or []
    subs: Dict[str, List[Dict[str, Any]]] = {}
    ids = [t["id"] for t in topics]
    for i in range(0, len(ids), 100):
        for s in sb.table("subtopics").select("id,name,topic_id").in_("topic_id", ids[i:i + 100]).execute().data or []:
            subs.setdefault(s["topic_id"], []).append(s)
    out: Dict[str, List[Dict[str, Any]]] = {}
    for t in topics:
        out.setdefault(t["chapter_id"], []).append({**t, "subtopics": subs.get(t["id"], [])})
    return out


def proposals() -> List[Dict[str, Any]]:
    """Every subtopic proposal from the chunk reports, with the section's current subtopics and any decision."""
    decisions = load_decisions()
    reports = {}
    for fname in sorted(os.listdir(REPORTS_DIR)) if os.path.isdir(REPORTS_DIR) else []:
        if fname.endswith(".json"):
            rep = json.load(open(os.path.join(REPORTS_DIR, fname), encoding="utf-8"))
            if rep.get("sections"):
                reports[fname[:-5]] = rep
    taxonomy = _taxonomies(list(reports))
    chapters = _chapters(list(reports))
    out = []
    for chapter_id, rep in reports.items():
        ch = chapters.get(chapter_id, {})
        by_num = {}
        for t in taxonomy.get(chapter_id, []):
            m = re.match(r"(\d{1,2}\.\d{1,2})\s", t.get("name") or "")
            if m:
                by_num[m.group(1)] = t
        counts: Dict[tuple, int] = {}
        for c in rep.get("chunk_subtopics") or []:
            if c.get("subtopic_name"):
                k = (c["section"], c["subtopic_name"].strip().lower())
                counts[k] = counts.get(k, 0) + 1
        titles = {s: t for s, t in (rep.get("section_titles") or {}).items()}
        for sec, s in rep["sections"].items():
            if sec == "end" or not s.get("missing_subtopics"):
                continue
            topic = by_num.get(sec)
            out.append({
                "subject": ch.get("subject") or "Other", "unit": ch.get("unit") or "", "chapter_order": ch.get("order"),
                "chapter_id": chapter_id, "chapter": ch.get("name") or rep.get("chapter"), "section": sec,
                "section_title": titles.get(sec) or (topic or {}).get("name") or sec,
                "topic": {"id": topic["id"], "name": topic["name"]} if topic else None,
                "existing": [x["name"] for x in (topic or {}).get("subtopics") or []],
                "proposals": [{**p, "chunks": counts.get((sec, (p.get("name") or "").strip().lower()), 0),
                               "decision": decisions.get(_key(chapter_id, sec, p.get("name") or ""))}
                              for p in s["missing_subtopics"]],
            })
    num = lambda s: [int(x) for x in s.split(".")] if re.fullmatch(r"\d+(\.\d+)*", s or "") else [999]  # noqa: E731
    out.sort(key=lambda r: (r["subject"], r["chapter_order"] if r["chapter_order"] is not None else 999, r["chapter"], num(r["section"])))
    return out


def _chapters(chapter_ids: List[str]) -> Dict[str, Dict[str, Any]]:
    """{chapter_id: {name, order, subject}} for grouping the review page by subject, then chapter."""
    if not chapter_ids:
        return {}
    sb = _client()
    rows = sb.table("chapters").select("id,name,sequence_order,subject_id").in_("id", chapter_ids).execute().data or []
    sids = list({r["subject_id"] for r in rows if r.get("subject_id")})
    subjects = {s["id"]: s for s in (sb.table("subjects").select("id,name,category,class_id").in_("id", sids).execute().data or [])} if sids else {}
    cids = list({s["class_id"] for s in subjects.values() if s.get("class_id")})
    classes = {c["id"]: c["name"] for c in (sb.table("classes").select("id,name").in_("id", cids).execute().data or [])} if cids else {}
    nice = lambda s: (s or "").title() if (s or "").isupper() else (s or "")  # noqa: E731

    def label(s):
        """Physics rows are subjects ("Physics", category "Science"); biology rows are units ("CELL : STRUCTURE AND
        FUNCTIONS", category "Biology"). Group by the real subject and keep the unit as a sub-label."""
        s = s or {}
        cat, name = s.get("category") or "", nice(s.get("name")) or "Other"
        subject, unit = (cat, name) if cat and cat.lower() not in ("science", "general", "") else (name, "")
        cls = classes.get(s.get("class_id"))
        return (subject + (f" · {cls}" if cls else "")), unit
    out = {}
    for r in rows:
        subject, unit = label(subjects.get(r.get("subject_id")))
        out[r["id"]] = {"name": nice(r.get("name")), "order": r.get("sequence_order"), "subject": subject, "unit": unit}
    return out


def decide(chapter_id: str, section: str, name: str, approve: bool, new_name: str = "") -> Dict[str, Any]:
    """Approve (insert + link chunks) or reject one proposal."""
    rep = json.load(open(os.path.join(REPORTS_DIR, f"{chapter_id}.json"), encoding="utf-8"))
    sec = (rep.get("sections") or {}).get(section) or {}
    prop = next((p for p in sec.get("missing_subtopics") or [] if (p.get("name") or "").strip().lower() == name.strip().lower()), None)
    if not prop:
        raise ValueError(f"no proposal '{name}' in section {section}")
    key = _key(chapter_id, section, name)
    if not approve:
        _save_decision(key, {"decision": "rejected"})
        return {"decision": "rejected"}
    title = (rep.get("section_titles") or {}).get(section, "")
    title = re.sub(r"^\s*\d{1,2}\.\d{1,2}\s+", "", title)
    topic = _topic_for_section(chapter_id, section, title)
    final = (new_name or name).strip()
    sb = _client()
    existing = sb.table("subtopics").select("id,name").eq("topic_id", topic["id"]).execute().data or []
    same = next((s for s in existing if s["name"].strip().lower() == final.lower()), None)
    sub = same or sb.table("subtopics").insert({"topic_id": topic["id"], "name": final, "anchor_text": prop.get("starts_with"),
                                                "source": "model-approved"}).execute().data[0]
    hashes = [c["md5"] for c in rep.get("chunk_subtopics") or []
              if c.get("section") == section and (c.get("subtopic_name") or "").strip().lower() == name.strip().lower()]
    linked = _link_chunks(chapter_id, hashes, topic["id"], sub["id"])
    _save_decision(key, {"decision": "approved", "subtopic_id": sub["id"], "name": final, "topic_id": topic["id"],
                         "topic_created": topic.get("created", False), "chunks_linked": linked})
    return {"decision": "approved", "subtopic": sub, "topic": topic, "chunks_linked": linked}


def _link_chunks(chapter_id: str, hashes: List[str], topic_id: str, subtopic_id: str) -> int:
    """Set topic/subtopic on the stored chunks whose text md5 is in `hashes`."""
    if not hashes:
        return 0
    sb = _client()
    rows = sb.table("textbook_chunks").select("id,chunk_text").eq("chapter_id", chapter_id).execute().data or []
    import hashlib
    ids = [r["id"] for r in rows if hashlib.md5((r["chunk_text"] or "").encode("utf-8")).hexdigest() in set(hashes)]
    for i in range(0, len(ids), 100):
        sb.table("textbook_chunks").update({"topic_id": topic_id, "subtopic_id": subtopic_id}).in_("id", ids[i:i + 100]).execute()
    return len(ids)
