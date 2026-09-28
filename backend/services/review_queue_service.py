"""
Review queue service for the YouTube ingestion pipeline.

Persists Layer 1 (topic) / Layer 2 (subtopic) localization output — both
confidently-matched windows and unmatched-stretch "create new" / "merge existing"
proposals — into public.subtopic_match_candidates (extended into a general
video-segment review queue). Nothing lands in the real topics/subtopics/
video_subtopic_segments tables until a human reviewer approves each item
individually via apply_review_decision().
"""
import re
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional

from backend.services.supabase_service import get_supabase_client

_PROPOSAL_LABEL_PREFIX_RE = re.compile(
    r'^(create new|likely matches existing)\s+(topic|subtopic):\s*', re.IGNORECASE
)


def _clean_proposal_label(label: str) -> str:
    """Strips the LLM-generated 'Create new topic: ' / 'Likely matches existing subtopic: ' prefix,
    so it can be used as a clean entity name and doesn't end up double-wrapped in generated text."""
    return _PROPOSAL_LABEL_PREFIX_RE.sub('', label or '').strip()


def _now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


# Fraction of a Layer-1 topic window's duration that Layer 2's subtopic windows/proposals must
# account for before that window's topic-level confident_match item is considered redundant.
SUBTOPIC_COVERAGE_SUPERSEDE_THRESHOLD = 0.9


def maybe_supersede_topic_level_item(
    youtube_video_id: str,
    matched_topic_id: str,
    parent_window_start: float,
    parent_window_end: float,
    coverage_ratio: float,
    threshold: float = SUBTOPIC_COVERAGE_SUPERSEDE_THRESHOLD,
) -> Optional[Dict[str, Any]]:
    """
    If Layer 2 subtopic coverage for a given Layer-1 topic window is high enough, marks that
    window's topic-level confident_match queue item 'superseded_by_subtopics' so it can no longer
    be independently approved — approving both it and its subtopic-level windows would create a
    redundant, overlapping video_subtopic_segments row for the same stretch (a topic-only row
    alongside subtopic rows that already imply the same topic via subtopics.topic_id).

    Only ever touches a row still 'pending' (apply_review_decision already refuses to act on
    anything else), and only when coverage clears `threshold` — genuine topic-only fallback
    windows (no reliable subtopic coverage, e.g. marathon-lecture cases) are left untouched and
    stay independently approvable, matching the original spec's intent.
    """
    if coverage_ratio < threshold:
        return None

    client = get_supabase_client()
    vr = client.table("video_resources").select("id").eq("youtube_video_id", youtube_video_id).limit(1).execute()
    if not vr.data:
        return None
    source_video_id = vr.data[0]["id"]

    start_i = int(round(parent_window_start))
    end_i = int(round(parent_window_end))

    res = (
        client.table("subtopic_match_candidates")
        .select("id,start_seconds,end_seconds")
        .eq("source_video_id", source_video_id)
        .eq("entity_type", "topic")
        .eq("kind", "confident_match")
        .eq("matched_topic_id", matched_topic_id)
        .eq("status", "pending")
        .execute()
    )
    # Match by (start, end) with a small tolerance rather than an exact eq — Layer 1's own
    # boundary refinement and Layer 2's re-derivation of the same window can differ by a second
    # or two even when they're clearly the same window.
    target = next(
        (r for r in (res.data or []) if abs(r["start_seconds"] - start_i) <= 3 and abs(r["end_seconds"] - end_i) <= 3),
        None,
    )
    if not target:
        return None

    upd = (
        client.table("subtopic_match_candidates")
        .update({"status": "superseded_by_subtopics"})
        .eq("id", target["id"])
        .eq("status", "pending")
        .execute()
    )
    return upd.data[0] if upd.data else None


# Two windows count as the same committed segment if their boundaries overlap at all, or sit
# within this many seconds of each other — same rationale/value as the queue-side tolerance
# above (LLM boundary refinement drift observed up to ~33s across independent runs).
SEGMENT_DUPLICATE_TOLERANCE_SECONDS = 30


def _find_conflicting_segment(
    client,
    source_video_id: str,
    topic_id: Optional[str],
    subtopic_id: Optional[str],
    start: float,
    end: float,
    tolerance: int = SEGMENT_DUPLICATE_TOLERANCE_SECONDS,
) -> Optional[Dict[str, Any]]:
    """
    Looks for an already-committed video_subtopic_segments row for the same video and same
    topic/subtopic that overlaps this time range, or nearly matches it. Distinguishes a
    topic-only row (subtopic_id IS NULL) from a subtopic-level row under that same topic --
    they're different things and shouldn't collide with each other.
    """
    query = client.table("video_subtopic_segments").select("*").eq("video_id", source_video_id)
    if subtopic_id:
        query = query.eq("subtopic_id", subtopic_id)
    else:
        query = query.eq("topic_id", topic_id).is_("subtopic_id", "null")

    for seg in query.execute().data or []:
        s_start, s_end = seg["start_seconds"], seg["end_seconds"]
        overlaps = end > s_start and s_end > start
        near_identical = abs(start - s_start) <= tolerance and abs(end - s_end) <= tolerance
        if overlaps or near_identical:
            return seg
    return None


def find_or_create_video_resource(youtube_video_id: str, title: Optional[str] = None) -> Dict[str, Any]:
    """Looks up a video_resources row by youtube_video_id, creating one if it doesn't exist yet."""
    client = get_supabase_client()
    res = client.table("video_resources").select("*").eq("youtube_video_id", youtube_video_id).limit(1).execute()
    if res.data:
        return res.data[0]

    payload: Dict[str, Any] = {"youtube_video_id": youtube_video_id, "availability_status": "unchecked"}
    if title:
        payload["title"] = title
    ins = client.table("video_resources").insert(payload).execute()
    return ins.data[0]


# Two independent localization runs on the same video can re-derive the same real window with
# boundaries that differ by a few seconds up to ~30s -- LLM-based boundary refinement isn't
# perfectly deterministic run-to-run, and empirically observed drift on repeated real reruns of
# the same video topped out around 33s. 30s comfortably absorbs that normal drift while staying
# well below the duration of the shortest real subtopic windows seen in practice (~50-90s), so
# two genuinely distinct, closely-adjacent windows won't be mistaken for a single re-detected one.
DUPLICATE_WINDOW_TOLERANCE_SECONDS = 30


def _existing_pending_rows(client, source_video_id: str, entity_type: str, kind: str) -> List[Dict[str, Any]]:
    res = (
        client.table("subtopic_match_candidates")
        .select("start_seconds,end_seconds,matched_topic_id,matched_subtopic_id,parent_topic_id")
        .eq("source_video_id", source_video_id)
        .eq("entity_type", entity_type)
        .eq("kind", kind)
        .eq("status", "pending")
        .execute()
    )
    return res.data or []


def _is_duplicate_window(
    existing_rows: List[Dict[str, Any]],
    start_s: int,
    end_s: int,
    entity_type: str,
    matched_entity_id: Optional[str] = None,
    parent_topic_id: Optional[str] = None,
    tolerance: int = DUPLICATE_WINDOW_TOLERANCE_SECONDS,
) -> bool:
    """
    True if an existing pending row represents essentially the same window: same matched entity
    (when known — e.g. two different topics landing near each other in time must NOT collide),
    same parent topic scope (for subtopic-level rows), and start/end both within `tolerance`.
    """
    entity_col = "matched_topic_id" if entity_type == "topic" else "matched_subtopic_id"
    for row in existing_rows:
        if matched_entity_id is not None and row.get(entity_col) != matched_entity_id:
            continue
        if parent_topic_id is not None and row.get("parent_topic_id") != parent_topic_id:
            continue
        if abs(row["start_seconds"] - start_s) <= tolerance and abs(row["end_seconds"] - end_s) <= tolerance:
            return True
    return False


def persist_review_queue_items(
    youtube_video_id: str,
    chapter_id: str,
    entity_type: str,
    confident_windows: List[Dict[str, Any]],
    unmatched_stretches: List[Dict[str, Any]],
    parent_topic_id: Optional[str] = None,
    video_title: Optional[str] = None,
) -> Dict[str, int]:
    """
    Persists one localization run's output into the review queue.

    entity_type: 'topic' (Layer 1) or 'subtopic' (Layer 2, requires parent_topic_id).
    confident_windows: dicts with matched_id, matched_name, start_seconds, end_seconds,
        max_similarity, low_confidence.
    unmatched_stretches: raw items as returned by detect_unmatched_stretches (start_seconds,
        end_seconds, sample_text, proposed_topic_name, matched_concept, textbook_matches,
        optional 'reconciliation' dict with matched_id/matched_topic_name/similarity/margin).

    Idempotent: skips inserting a window if a pending row already covers essentially the same
    one (same source_video_id/entity_type/kind/matched entity/parent topic, boundaries within
    DUPLICATE_WINDOW_TOLERANCE_SECONDS of each other) — not just an exact boundary match, since
    two independent localization runs rarely land on identical LLM-refined boundaries.
    """
    client = get_supabase_client()
    video_resource = find_or_create_video_resource(youtube_video_id, video_title)
    source_video_id = video_resource["id"]

    confident_rows: List[Dict[str, Any]] = []
    proposal_rows: List[Dict[str, Any]] = []

    if confident_windows:
        existing = _existing_pending_rows(client, source_video_id, entity_type, "confident_match")
        for w in confident_windows:
            start_s = int(round(w["start_seconds"]))
            end_s = int(round(w["end_seconds"]))
            if _is_duplicate_window(existing, start_s, end_s, entity_type, matched_entity_id=w.get("matched_id"), parent_topic_id=parent_topic_id):
                continue
            row: Dict[str, Any] = {
                "entity_type": entity_type,
                "kind": "confident_match",
                "chapter_id": chapter_id,
                "parent_topic_id": parent_topic_id,
                "source_video_id": source_video_id,
                "start_seconds": start_s,
                "end_seconds": end_s,
                "confidence": w.get("max_similarity"),
                "low_confidence": bool(w.get("low_confidence", False)),
                "new_subtopic_label": w.get("matched_name") or "",
                "sample_text": w.get("sample_text") or "",
                "status": "pending",
            }
            if entity_type == "topic":
                row["matched_topic_id"] = w.get("matched_id")
            else:
                row["matched_subtopic_id"] = w.get("matched_id")
            confident_rows.append(row)

    if unmatched_stretches:
        existing = _existing_pending_rows(client, source_video_id, entity_type, "proposal")
        for stretch in unmatched_stretches:
            start_s = int(round(stretch["start_seconds"]))
            end_s = int(round(stretch["end_seconds"]))
            if _is_duplicate_window(existing, start_s, end_s, entity_type, parent_topic_id=parent_topic_id):
                continue
            reconciliation = stretch.get("reconciliation")
            row = {
                "entity_type": entity_type,
                "kind": "proposal",
                "chapter_id": chapter_id,
                "parent_topic_id": parent_topic_id,
                "source_video_id": source_video_id,
                "start_seconds": start_s,
                "end_seconds": end_s,
                "sample_text": stretch.get("sample_text"),
                "proposed_action": "merge_existing" if reconciliation else "create_new",
                "new_subtopic_label": stretch.get("proposed_topic_name") or "",
                "matched_concept": stretch.get("matched_concept"),
                "textbook_matches": stretch.get("textbook_matches") or [],
                "low_confidence": bool(stretch.get("low_confidence", False)),
                "status": "pending",
            }
            if reconciliation:
                row["reconciliation_similarity"] = reconciliation.get("similarity")
                row["reconciliation_margin"] = reconciliation.get("margin")
                matched_id = reconciliation.get("matched_id")
                if matched_id:
                    if entity_type == "topic":
                        row["matched_topic_id"] = matched_id
                    else:
                        row["matched_subtopic_id"] = matched_id
            proposal_rows.append(row)

    inserted = 0
    # Inserted as two separate batches (not one combined list): confident-match rows and
    # proposal rows carry different key sets, and PostgREST's multi-row insert derives its
    # column list from the union of keys across the whole batch — a key missing on some rows
    # gets an explicit NULL rather than falling back to the column's DEFAULT, which can trip
    # NOT NULL constraints and roll back the entire batch. Keeping each kind's rows uniform
    # avoids that failure mode entirely.
    if confident_rows:
        res = client.table("subtopic_match_candidates").insert(confident_rows).execute()
        inserted += len(res.data or [])
    if proposal_rows:
        res = client.table("subtopic_match_candidates").insert(proposal_rows).execute()
        inserted += len(res.data or [])

    skipped = len(confident_windows) + len(unmatched_stretches) - inserted
    return {"inserted": inserted, "skipped": skipped}


def list_review_queue_items(
    youtube_video_id: Optional[str] = None,
    chapter_id: Optional[str] = None,
    status: Optional[str] = "pending",
    kind: Optional[str] = None,
) -> List[Dict[str, Any]]:
    """Lists review queue rows, joined with matched/parent topic-subtopic names for display."""
    client = get_supabase_client()
    query = client.table("subtopic_match_candidates").select(
        "*, "
        "matched_topic:matched_topic_id(id,name), "
        "matched_subtopic:matched_subtopic_id(id,name), "
        "parent_topic:parent_topic_id(id,name)"
    )

    if youtube_video_id:
        vr = client.table("video_resources").select("id").eq("youtube_video_id", youtube_video_id).limit(1).execute()
        if not vr.data:
            return []
        query = query.eq("source_video_id", vr.data[0]["id"])
    if chapter_id:
        query = query.eq("chapter_id", chapter_id)
    if status:
        query = query.eq("status", status)
    if kind:
        query = query.eq("kind", kind)

    res = query.order("start_seconds").execute()
    return res.data or []


DUPLICATE_NAME_SIM = 0.86


def _guard_duplicate_name(client, chapter_id: Optional[str], name: str, kind: str) -> None:
    """
    Blocks creating a topic/subtopic whose name means the same as one the chapter already has -- the
    way Path 2 approvals once created a second, overlapping topic set. Raises ValueError naming the
    existing entity so the reviewer can pick it instead. Best effort: never blocks on lookup errors.
    """
    if not chapter_id or not (name or "").strip():
        return
    try:
        topics = client.table("topics").select("id,name").eq("chapter_id", chapter_id).execute().data or []
        subs = client.table("subtopics").select("id,name,topic_id").in_("topic_id", [t["id"] for t in topics]).execute().data \
            if topics else []
        existing = [("topic", t["name"]) for t in topics] + [("subtopic", s["name"]) for s in subs]
        if not existing:
            return
        clean = name.strip().lower()
        for ekind, ename in existing:
            if ename.strip().lower() == clean:
                raise ValueError(f"A {ekind} named '{ename}' already exists in this chapter; select it instead of creating a new {kind}.")
        import numpy as np
        from backend.services.embedding_service import embed_texts
        vecs = np.asarray(embed_texts([name] + [e for _, e in existing]), dtype=np.float32)
        vecs /= np.linalg.norm(vecs, axis=1, keepdims=True) + 1e-9
        sims = vecs[1:] @ vecs[0]
        j = int(sims.argmax())
        if sims[j] >= DUPLICATE_NAME_SIM:
            raise ValueError(f"'{name}' means the same as the existing {existing[j][0]} '{existing[j][1]}' "
                             f"(similarity {sims[j]:.2f}); select it instead of creating a duplicate {kind}.")
    except ValueError:
        raise
    except Exception as e:
        print(f"[Review Queue] duplicate-name check skipped: {e}")


def _resequence_video_segments(client, video_resource_id: str) -> None:
    """Re-ranks sequence_order for all of a video's segments by chronological start_seconds."""
    res = (
        client.table("video_subtopic_segments")
        .select("id,start_seconds")
        .eq("video_id", video_resource_id)
        .order("start_seconds")
        .execute()
    )
    for idx, row in enumerate(res.data or []):
        client.table("video_subtopic_segments").update({"sequence_order": idx}).eq("id", row["id"]).execute()


def apply_review_decision(
    item_id: str,
    decision: str,
    proposed_name: Optional[str] = None,
    proposed_subtopic_name: Optional[str] = None,
    target_topic_id: Optional[str] = None,
    target_subtopic_id: Optional[str] = None,
    start_seconds: Optional[int] = None,
    end_seconds: Optional[int] = None,
    allow_similar_name: bool = False,
) -> Dict[str, Any]:
    """
    Applies a human reviewer's decision to one review-queue item.
    ``allow_similar_name`` lets a reviewer deliberately create a topic/subtopic whose name is close to an
    existing one (otherwise such approvals are blocked to prevent duplicate taxonomy).

    decision='reject': marks rejected, writes nothing else.
    decision='approve', kind='confident_match': commits straight to video_subtopic_segments
        using the item's already-resolved matched topic/subtopic id.
    decision='approve', kind='agent_ingest', proposed_action='new_topic_candidate': creates a new
        topic (chapter-scoped) AND a subtopic under it -- using the same insert pattern as
        save_chapter_taxonomy() (plain {chapter_id, name} / {topic_id, name} inserts, no ordering
        column touched, matching that function's existing behavior) -- then commits the segment
        against both. proposed_name/proposed_subtopic_name let the reviewer override the LLM's
        suggested names; falling back to the stored suggestion, and finally to the topic label,
        if not given. Position is advisory-only (see new_topic_suggestion in agent_ingest_payload)
        and is never written anywhere -- topics has no ordering column, out of scope for this
        feature.
    decision='approve', kind='proposal', no target_*_id given: creates a new topic/subtopic
        (using proposed_name or the item's own proposed label) then commits the segment.
    decision='approve', kind='proposal', target_topic_id/target_subtopic_id given: merges into
        that existing entity — no taxonomy write, status becomes 'merged'.
    """
    client = get_supabase_client()
    item_res = client.table("subtopic_match_candidates").select("*").eq("id", item_id).limit(1).execute()
    if not item_res.data:
        raise ValueError(f"Review queue item '{item_id}' not found.")
    item = item_res.data[0]

    if item["status"] != "pending":
        raise ValueError(f"Review queue item '{item_id}' has already been reviewed (status='{item['status']}').")

    if decision == "reject":
        upd = client.table("subtopic_match_candidates").update({
            "status": "rejected",
            "reviewed_at": _now_iso(),
        }).eq("id", item_id).execute()
        return upd.data[0]

    if decision != "approve":
        raise ValueError(f"Unknown decision '{decision}'. Expected 'approve' or 'reject'.")

    final_start = start_seconds if start_seconds is not None else item["start_seconds"]
    final_end = end_seconds if end_seconds is not None else item["end_seconds"]
    entity_type = item["entity_type"]
    kind = item["kind"]

    resolved_topic_id = None
    resolved_subtopic_id = None
    new_status = "approved"

    if kind == "confident_match":
        if entity_type == "topic":
            resolved_topic_id = item.get("matched_topic_id")
        else:
            resolved_topic_id = item.get("parent_topic_id")
            resolved_subtopic_id = item.get("matched_subtopic_id")
        description = item.get("sample_text") or item.get("new_subtopic_label") or "Localized video segment"

    elif kind == "agent_ingest":
        agent_payload = item.get("agent_ingest_payload") or {}
        suggestion = agent_payload.get("new_topic_suggestion") or {}

        clean_prop_name = (proposed_name or "").strip()
        clean_prop_subtopic = (proposed_subtopic_name or "").strip()
        existing_topic_id = target_topic_id or item.get("matched_topic_id")

        # Case 1: New subtopic under an existing topic
        # Reviewer provided proposed_subtopic_name (or the auto pipeline flagged new_subtopic_candidate with a
        # suggested name), no proposed_name (or empty), and an existing topic is present
        flagged_new_subtopic = (item.get("proposed_action") == "new_subtopic_candidate"
                                or suggestion.get("kind") == "new_subtopic")
        if not clean_prop_subtopic and flagged_new_subtopic:
            clean_prop_subtopic = (suggestion.get("suggested_subtopic_name") or "").strip()
        is_new_subtopic_only = bool(clean_prop_subtopic) and not bool(clean_prop_name) and bool(existing_topic_id)

        # Case 2: New topic + subtopic
        # Reviewer provided proposed_name OR item was flagged as new_topic_candidate (and no target_topic_id override was selected)
        is_new_topic_and_subtopic = bool(clean_prop_name) or (
            item.get("proposed_action") == "new_topic_candidate" and not target_topic_id
        )

        if is_new_subtopic_only:
            resolved_topic_id = existing_topic_id
            final_subtopic_name = clean_prop_subtopic
            # Another video's approval may already have created this exact subtopic under this topic: attach to it
            # instead of failing the duplicate-name guard forever. Similar-but-different names are still blocked.
            siblings = client.table("subtopics").select("id,name").eq("topic_id", resolved_topic_id).execute().data or []
            same = next((s for s in siblings if (s.get("name") or "").strip().lower() == final_subtopic_name.lower()), None)
            if same:
                resolved_subtopic_id = same["id"]
            else:
                _guard_duplicate_name(client, None if allow_similar_name else item.get("chapter_id"), final_subtopic_name, "subtopic")

                new_subtopic = client.table("subtopics").insert({
                    "topic_id": resolved_topic_id,
                    "name": final_subtopic_name,
                }).execute().data[0]
                resolved_subtopic_id = new_subtopic["id"]

                # Embed newly created subtopic immediately
                try:
                    from backend.services.embedding_service import embed_and_store_single_taxonomy_entity
                    embed_and_store_single_taxonomy_entity(
                        entity_type="subtopic",
                        entity_id=resolved_subtopic_id,
                        name=final_subtopic_name,
                        chapter_id=item["chapter_id"],
                        parent_topic_id=resolved_topic_id,
                    )
                except Exception as emb_err:
                    print(f"[Review Queue Embed Warning] Failed to embed new subtopic {resolved_subtopic_id}: {emb_err}")

            description = (
                agent_payload.get("key_concepts_summary")
                or item.get("sample_text")
                or item.get("new_subtopic_label")
                or f"Newly created subtopic: {final_subtopic_name}"
            )

        elif is_new_topic_and_subtopic:
            final_topic_name = (
                clean_prop_name
                or (suggestion.get("suggested_topic_name") or "").strip()
                or (item.get("new_subtopic_label") or "").strip()
                or "Untitled Topic"
            )
            final_subtopic_name = (
                clean_prop_subtopic
                or (suggestion.get("suggested_subtopic_name") or "").strip()
                or final_topic_name
            )
            _guard_duplicate_name(client, None if allow_similar_name else item.get("chapter_id"), final_topic_name, "topic")

            # Same insert pattern as save_chapter_taxonomy() -- plain {chapter_id, name} / {topic_id,
            # name}, no ordering column touched (topics has none; out of scope for this feature).
            new_topic = client.table("topics").insert({
                "chapter_id": item["chapter_id"],
                "name": final_topic_name,
            }).execute().data[0]
            resolved_topic_id = new_topic["id"]

            # Embed newly created topic immediately
            try:
                from backend.services.embedding_service import embed_and_store_single_taxonomy_entity
                embed_and_store_single_taxonomy_entity(
                    entity_type="topic",
                    entity_id=resolved_topic_id,
                    name=final_topic_name,
                    chapter_id=item["chapter_id"],
                )
            except Exception as emb_err:
                print(f"[Review Queue Embed Warning] Failed to embed new topic {resolved_topic_id}: {emb_err}")

            new_subtopic = client.table("subtopics").insert({
                "topic_id": resolved_topic_id,
                "name": final_subtopic_name,
            }).execute().data[0]
            resolved_subtopic_id = new_subtopic["id"]

            # Embed newly created subtopic immediately
            try:
                from backend.services.embedding_service import embed_and_store_single_taxonomy_entity
                embed_and_store_single_taxonomy_entity(
                    entity_type="subtopic",
                    entity_id=resolved_subtopic_id,
                    name=final_subtopic_name,
                    chapter_id=item["chapter_id"],
                    parent_topic_id=resolved_topic_id,
                )
            except Exception as emb_err:
                print(f"[Review Queue Embed Warning] Failed to embed new subtopic {resolved_subtopic_id}: {emb_err}")

            description = (
                suggestion.get("rationale")
                or agent_payload.get("key_concepts_summary")
                or item.get("sample_text")
                or f"Newly created topic: {final_topic_name}"
            )

        else:
            resolved_topic_id = target_topic_id or item.get("matched_topic_id")
            resolved_subtopic_id = target_subtopic_id or item.get("matched_subtopic_id")

            if not resolved_topic_id:
                raise ValueError(
                    "Cannot approve unmatched video segment: no curriculum topic was matched or selected, "
                    "and no new topic name was provided. Please select an existing topic or create a new topic."
                )

            description = (
                agent_payload.get("key_concepts_summary")
                or item.get("sample_text")
                or item.get("new_subtopic_label")
                or "Agent ingested topic segment"
            )

    else:  # kind == "proposal"
        if target_topic_id or target_subtopic_id:
            resolved_topic_id = target_topic_id or item.get("parent_topic_id")
            resolved_subtopic_id = target_subtopic_id
            new_status = "merged"
            description = item.get("sample_text") or item.get("new_subtopic_label") or "Merged video segment"
        else:
            raw_name = proposed_name or item.get("new_subtopic_label") or "Untitled"
            name = _clean_proposal_label(raw_name) or "Untitled"
            _guard_duplicate_name(client, None if allow_similar_name else item.get("chapter_id"), name, entity_type)
            if entity_type == "topic":
                created = client.table("topics").insert({
                    "chapter_id": item["chapter_id"],
                    "name": name,
                }).execute().data[0]
                resolved_topic_id = created["id"]
                # every topic has at least one subtopic: a topic with no finer division gets its own name
                same_name = client.table("subtopics").insert({"topic_id": resolved_topic_id, "name": name}).execute().data[0]
                resolved_subtopic_id = same_name["id"]

                # Embed newly created topic immediately
                try:
                    from backend.services.embedding_service import embed_and_store_single_taxonomy_entity
                    embed_and_store_single_taxonomy_entity(
                        entity_type="topic",
                        entity_id=resolved_topic_id,
                        name=name,
                        chapter_id=item["chapter_id"]
                    )
                except Exception as emb_err:
                    print(f"[Review Queue Embed Warning] Failed to embed new proposal topic {resolved_topic_id}: {emb_err}")
            else:
                parent_topic_id = item.get("parent_topic_id")
                if not parent_topic_id:
                    raise ValueError("Cannot create a new subtopic: review queue item has no parent_topic_id.")
                created = client.table("subtopics").insert({
                    "topic_id": parent_topic_id,
                    "name": name,
                }).execute().data[0]
                resolved_subtopic_id = created["id"]
                resolved_topic_id = parent_topic_id

                # Embed newly created subtopic immediately
                try:
                    from backend.services.embedding_service import embed_and_store_single_taxonomy_entity
                    embed_and_store_single_taxonomy_entity(
                        entity_type="subtopic",
                        entity_id=resolved_subtopic_id,
                        name=name,
                        chapter_id=item.get("chapter_id"),
                        parent_topic_id=parent_topic_id
                    )
                except Exception as emb_err:
                    print(f"[Review Queue Embed Warning] Failed to embed new proposal subtopic {resolved_subtopic_id}: {emb_err}")
            # Prefer the real transcript excerpt over a generic label-based placeholder —
            # it's what Sadhana's description field is meant to give an LLM to judge relevance with.
            excerpt = item.get("sample_text")
            description = excerpt if excerpt else f"Newly created {entity_type}: {name}"

    # Second layer of duplicate protection (queue-side tolerance dedup is the first): block a
    # commit that would overlap or near-duplicate an already-committed segment for the same
    # video + topic/subtopic. Re-running localization on the same video is expected to keep
    # happening, and independent runs can each produce an approvable item for what's really the
    # same real-world window.
    conflict = _find_conflicting_segment(
        client, item["source_video_id"], resolved_topic_id, resolved_subtopic_id, final_start, final_end
    )
    if conflict:
        raise ValueError(
            f"Refusing to commit: an existing video_subtopic_segments row (id={conflict['id']}, "
            f"{conflict['start_seconds']}-{conflict['end_seconds']}s) already covers this same "
            f"{'subtopic' if resolved_subtopic_id else 'topic'} for this video, overlapping or "
            f"nearly matching this window ({final_start}-{final_end}s). Reject this item if it's "
            f"genuinely a duplicate, or adjust its timestamps first if it isn't."
        )

    # matched_concept is only ever populated for proposal rows (computed during textbook
    # reconciliation) — None for confident_match rows, which leaves the column null as before.
    segment_payload: Dict[str, Any] = {
        "video_id": item["source_video_id"],
        "topic_id": resolved_topic_id,
        "subtopic_id": resolved_subtopic_id,
        "start_seconds": final_start,
        "end_seconds": final_end,
        "description": description,
        "common_misconceptions": item.get("matched_concept"),
    }

    # Embed segment description (key_concepts_summary / rationale / excerpt) into embedding column
    if description and description.strip():
        try:
            from backend.services.embedding_service import embed_texts_openai
            desc_embs = embed_texts_openai([description.strip()])
            if desc_embs:
                segment_payload["embedding"] = desc_embs[0]
        except Exception as emb_err:
            print(f"[Review Queue Video Segment Embed Warning] Failed to embed segment description for item {item_id}: {emb_err}")

    if kind == "agent_ingest":
        agent_payload = item.get("agent_ingest_payload") or {}
        if agent_payload.get("segments"):
            segment_payload["topic_segments_detail"] = agent_payload["segments"]

    try:
        segment = client.table("video_subtopic_segments").insert(segment_payload).execute().data[0]
    except Exception as e:
        # If topic_segments_detail column does not exist yet in schema, retry without it
        if "topic_segments_detail" in segment_payload:
            segment_payload.pop("topic_segments_detail", None)
            segment = client.table("video_subtopic_segments").insert(segment_payload).execute().data[0]
        else:
            raise e

    _resequence_video_segments(client, item["source_video_id"])

    upd_dict = {
        "status": new_status,
        "reviewed": True,
        "reviewed_at": _now_iso(),
        "resolved_entity_id": resolved_subtopic_id or resolved_topic_id,
        "video_segment_id": segment["id"],
    }
    upd = client.table("subtopic_match_candidates").update(upd_dict).eq("id", item_id).execute()

    return upd.data[0]


def bulk_apply_decisions(item_ids: List[str], decision: str) -> Dict[str, Any]:
    """
    Applies a review decision (approve or reject) across multiple review queue IDs in one call.
    Continues processing even if an individual item fails, returning a detailed summary.
    """
    if not item_ids:
        return {"success_count": 0, "error_count": 0, "results": [], "errors": []}

    results: List[Dict[str, Any]] = []
    errors: List[Dict[str, Any]] = []

    for item_id in item_ids:
        try:
            res = apply_review_decision(item_id=item_id, decision=decision)
            results.append({"id": item_id, "status": "success", "data": res})
        except Exception as e:
            errors.append({"id": item_id, "status": "error", "error": str(e)})

    return {
        "success_count": len(results),
        "error_count": len(errors),
        "results": results,
        "errors": errors,
    }

