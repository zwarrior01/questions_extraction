"""
Chapter question coverage and gap computation.

Counts the questions that already exist for each subtopic and question type
(NCERT Exemplar imports, earlier AI generations, wizard exports, production),
and computes how many of each type still need to be GENERATED to reach a
per-subtopic target. The blueprint planner uses this in "auto count" mode, so
exemplar questions are never duplicated by generation.

Type policy (matches how students answer in the app):
  * mcq    -> numericals and applications (the bulk)
  * mtf    -> multi-quantity relations, incl. numerical value/expression matching
  * theory -> short conceptual answers (typed/spoken, no calculation)
  * tof    -> single conceptual facts / misconceptions
"""

import os
from typing import Any, Dict, List, Optional

from backend.services.taxonomy_resolver import load_chapter_catalog

QUESTION_TYPES = ("mcq", "theory", "tof", "mtf")


def _target_from_env() -> Dict[str, int]:
    """COVERAGE_TARGET, e.g. "mcq=5,theory=1,tof=1,mtf=1" questions per subtopic."""
    target = {"mcq": 5, "theory": 1, "tof": 1, "mtf": 1}
    for part in os.getenv("COVERAGE_TARGET", "").split(","):
        if "=" in part:
            k, v = part.split("=", 1)
            if k.strip() in target and v.strip().isdigit():
                target[k.strip()] = int(v.strip())
    return target


DEFAULT_TARGET_PER_SUBTOPIC = _target_from_env()


def _type_bucket(q_type: Any) -> Optional[str]:
    t = str(q_type or "").lower()
    if t in ("mcq", "mcq_multi"):
        return "mcq"
    if t in ("theory", "subjective"):
        return "theory"
    return t if t in QUESTION_TYPES else None


def compute_gaps(
    catalog: List[Dict[str, Any]],
    existing: Dict[str, Dict[str, int]],
    target: Optional[Dict[str, int]] = None,
) -> List[Dict[str, Any]]:
    """Pure function: per-subtopic, per-type counts still needed (only positive gaps returned)."""
    target = target or DEFAULT_TARGET_PER_SUBTOPIC
    gaps = []
    for entry in catalog:
        have = existing.get(entry["id"], {})
        for q_type in QUESTION_TYPES:
            need = max(0, int(target.get(q_type, 0)) - int(have.get(q_type, 0)))
            if need:
                gaps.append({
                    "subtopic_id": entry["id"], "subtopic_key": entry["key"], "subtopic_name": entry["name"],
                    "topic_name": entry.get("topic_name") or "", "question_type": q_type,
                    "existing": int(have.get(q_type, 0)), "count": need,
                })
    return gaps


def get_chapter_coverage(chapter_id: str, target: Optional[Dict[str, int]] = None) -> Dict[str, Any]:
    """Existing counts per subtopic/type for a chapter, plus the generation gaps."""
    from backend.services.supabase_service import get_supabase_client

    client = get_supabase_client()
    catalog = load_chapter_catalog(chapter_id)
    sub_ids = [c["id"] for c in catalog]
    existing: Dict[str, Dict[str, int]] = {sid: {} for sid in sub_ids}
    by_source = {"exemplar": 0, "generated": 0, "production_other": 0, "unlinked": 0}

    def add(sid: Optional[str], q_type: Any) -> bool:
        bucket = _type_bucket(q_type)
        if sid in existing and bucket:
            existing[sid][bucket] = existing[sid].get(bucket, 0) + 1
            return True
        return False

    # 1. Staged (not yet promoted) questions of this chapter -- exemplar and generated.
    staged = client.table("staged_questions").select("question_data, verification_data") \
        .eq("question_data->>chapter_id", chapter_id).execute().data or []
    for r in staged:
        qd = r.get("question_data") or {}
        if (r.get("verification_data") or {}).get("promoted_to_production"):
            continue  # counted from the production table below
        if add(qd.get("subtopic_id"), qd.get("question_type")):
            by_source["exemplar" if str(qd.get("source_kind") or "").startswith("ncert_exemplar") else "generated"] += 1
        else:
            by_source["unlinked"] += 1

    # 2. Production questions linked to this chapter's subtopics (any origin).
    for i in range(0, len(sub_ids), 100):
        rows = client.table("questions").select("subtopic_id, question_type") \
            .in_("subtopic_id", sub_ids[i:i + 100]).execute().data or []
        for r in rows:
            if add(r.get("subtopic_id"), r.get("question_type")):
                by_source["production_other"] += 1

    target = target or DEFAULT_TARGET_PER_SUBTOPIC
    gaps = compute_gaps(catalog, existing, target)
    totals = {t: sum(v.get(t, 0) for v in existing.values()) for t in QUESTION_TYPES}
    return {
        "chapter_id": chapter_id,
        "subtopics_count": len(catalog),
        "target_per_subtopic": target,
        "existing_totals": totals,
        "existing_by_source": by_source,
        "gaps": gaps,
        "to_generate_total": sum(g["count"] for g in gaps),
        "to_generate_by_type": {t: sum(g["count"] for g in gaps if g["question_type"] == t) for t in QUESTION_TYPES},
    }


# Difficulty mix per type when turning gaps into blueprint slots (cycled in order).
DIFFICULTY_CYCLE = {"mcq": [3, 2, 4, 3, 5], "mtf": [3, 4], "theory": [2, 3], "tof": [2, 1]}
SECTIONS = {"theory": ("Section A", 0), "mcq": ("Section B", 1), "tof": ("Section C", 2), "mtf": ("Section C", 2)}
TYPE_FOCUS_HINT = {
    "mcq": "numerical application / calculation",
    "mtf": "match related quantities, formulas or computed values",
    "theory": "one concept, answerable in 2-3 sentences (no calculation)",
    "tof": "one conceptual fact or common misconception",
}


def blueprint_from_gaps(gaps: List[Dict[str, Any]], catalog: Optional[List[Dict[str, Any]]] = None) -> List[Dict[str, Any]]:
    """Deterministic (0-token) blueprint: one slot per (subtopic, type, difficulty) filling exactly the gaps."""
    focus_by_id = {c["id"]: list(c.get("focus_concepts") or []) for c in catalog or []}
    slots: List[Dict[str, Any]] = []
    for g in gaps:
        counts: Dict[int, int] = {}
        cycle = DIFFICULTY_CYCLE[g["question_type"]]
        for i in range(g["count"]):
            d = cycle[i % len(cycle)]
            counts[d] = counts.get(d, 0) + 1
        label, index = SECTIONS[g["question_type"]]
        for diff, n in sorted(counts.items()):
            slots.append({
                "slot_index": len(slots) + 1,
                "topic_name": g["topic_name"],
                "subtopic_id": g["subtopic_id"],
                "subtopic_name": g["subtopic_name"],
                "question_type": g["question_type"],
                "section_label": label,
                "section_index": index,
                "difficulty_level": diff,
                "count": n,
                "focus_concepts": focus_by_id.get(g["subtopic_id"]) or [TYPE_FOCUS_HINT[g["question_type"]]],
                "is_hybrid": False,
            })
    return slots
