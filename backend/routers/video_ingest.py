

"""
Router for YouTube Agent Ingest Flow.

Provides endpoints for:
- Retrieving the external video agent prompt
- Fetching oEmbed metadata, duration, teacher name, creator matching
- Normalizing arbitrary agent outputs into structured JSON
- Deterministic coverage validation
- Gap prompt generation & merging
- Topic matching to curriculum taxonomy & staging into subtopic_match_candidates
"""

from typing import List, Dict, Any, Optional
from fastapi import APIRouter, HTTPException, Query, Body
from pydantic import BaseModel, Field

from backend.services.supabase_service import get_topics, get_supabase_client
from backend.services.video_ingest_service import (
    get_ingest_prompt,
    fetch_video_metadata,
    normalize_agent_output,
    validate_coverage,
    generate_gap_prompts,
    merge_gap_fills,
    match_topics_to_curriculum,
    find_topic_subtopic_candidates,
    reconcile_unmatched_segments,
    stage_for_review,
    extract_video_id,
)

router = APIRouter(prefix="/api/youtube/agent-ingest", tags=["YouTube Agent Ingest"])


# =========================================================================
# PYDANTIC REQUEST / RESPONSE MODELS
# =========================================================================

class MetadataRequest(BaseModel):
    youtube_url: str = Field(..., description="Full YouTube video URL or 11-char ID")


class NormalizeRequest(BaseModel):
    raw_agent_output: str = Field(..., description="Raw text, markdown, or JSON from video agent")


class ValidateRequest(BaseModel):
    normalized_json: Dict[str, Any] = Field(..., description="Normalized video breakdown JSON")


class MergeGapsRequest(BaseModel):
    normalized_json: Dict[str, Any] = Field(..., description="Current normalized breakdown JSON")
    gap_responses: List[Any] = Field(..., description="List of raw or parsed gap response objects")


class MatchAndStageRequest(BaseModel):
    validated_json: Dict[str, Any] = Field(..., description="Validated video breakdown JSON")
    chapter_id: str = Field(..., description="Supabase chapter UUID")
    youtube_url: str = Field(..., description="YouTube video URL")
    title: Optional[str] = Field(None, description="Video title")
    creator_id: Optional[str] = Field(None, description="Content creator UUID if matched")
    model_name: Optional[str] = Field("muse-spark-1.2-contributor", description="Meta LLM model for topic matching")


# =========================================================================
# ENDPOINTS
# =========================================================================

@router.get("/prompt")
def get_prompt():
    """
    Returns the video-watching agent prompt text live from prompt/youtube_prompt.md.txt.
    """
    try:
        text = get_ingest_prompt()
        return {"status": "success", "prompt_text": text}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to read agent prompt: {str(e)}")


@router.post("/metadata")
def get_metadata(req: MetadataRequest):
    """
    Fetches video title, channel name via oEmbed, checks public Data API duration,
    extracts teacher name, and checks against content_creators table.
    """
    try:
        metadata = fetch_video_metadata(req.youtube_url)
        return {"status": "success", "data": metadata}
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to fetch video metadata: {str(e)}")


@router.get("/check-existing")
def check_existing_data(
    youtube_url: str = Query(..., description="Full YouTube video URL or 11-char ID"),
    chapter_id: str = Query(..., description="Supabase chapter UUID to scope the check to")
):
    """
    Checks whether this video already has subtopic_match_candidates staged for the given
    chapter, before the user re-runs the external video-watching agent. Lets the frontend
    offer 'use existing data' vs 're-run from scratch' right after Step 2 (metadata fetch),
    before any of Steps 3-7 (paste output, normalize, validate, match & stage) run.
    """
    try:
        v_id = extract_video_id(youtube_url)
        sb = get_supabase_client()

        vr = sb.table("video_resources").select("id").eq("youtube_video_id", v_id).limit(1).execute()
        empty_counts = {"approved": 0, "merged": 0, "pending": 0, "rejected": 0}
        if not vr.data:
            return {"status": "success", "exists": False, "video_id": v_id, "counts": empty_counts}

        source_video_id = vr.data[0]["id"]
        res = sb.table("subtopic_match_candidates").select("status") \
            .eq("source_video_id", source_video_id) \
            .eq("chapter_id", chapter_id) \
            .execute()

        counts = dict(empty_counts)
        for row in (res.data or []):
            st = row.get("status")
            if st in counts:
                counts[st] += 1

        return {
            "status": "success",
            "exists": sum(counts.values()) > 0,
            "video_id": v_id,
            "counts": counts
        }
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to check existing video data: {str(e)}")


@router.post("/normalize")
def normalize_output(req: NormalizeRequest):
    """
    Normalizes arbitrary agent output into standardized JSON schema using Meta LLM.
    """
    try:
        normalized = normalize_agent_output(req.raw_agent_output)
        return {"status": "success", "data": normalized}
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Normalization failed: {str(e)}")


@router.post("/validate")
def validate_output(req: ValidateRequest):
    """
    Deterministically validates video coverage (zero gaps, contiguous topics and segments).
    Generates copy-able gap prompts if validation fails.
    """
    try:
        validation = validate_coverage(req.normalized_json)
        gap_prompts = []
        if not validation["valid"]:
            gap_prompts = generate_gap_prompts(validation)
        return {
            "status": "success",
            "data": {
                "valid": validation["valid"],
                "gaps": validation["gaps"],
                "gap_prompts": gap_prompts,
            }
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Validation failed: {str(e)}")


@router.post("/merge-gaps")
def merge_gaps(req: MergeGapsRequest):
    """
    Merges user-pasted gap fills into the normalized JSON by timestamp position,
    and re-runs deterministic validation.
    """
    try:
        merged = merge_gap_fills(req.normalized_json, req.gap_responses)
        validation = validate_coverage(merged)
        gap_prompts = []
        if not validation["valid"]:
            gap_prompts = generate_gap_prompts(validation)

        return {
            "status": "success",
            "data": {
                "normalized_json": merged,
                "valid": validation["valid"],
                "gaps": validation["gaps"],
                "gap_prompts": gap_prompts,
            }
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to merge gaps: {str(e)}")


@router.post("/match-and-stage")
def match_and_stage(req: MatchAndStageRequest):
    """
    Matches validated topics against curriculum topics for the chapter using Meta LLM,
    generates key concepts summary, and stages the candidates in subtopic_match_candidates.
    """
    try:
        # Pre-check: Duplicate Staging Guard before incurring LLM API token costs
        from backend.services.video_ingest_service import extract_video_id
        from backend.services.supabase_service import get_supabase_client
        
        v_id = extract_video_id(req.youtube_url)
        sb = get_supabase_client()
        vr_check = sb.table("video_resources").select("id").eq("youtube_video_id", v_id).limit(1).execute()
        if vr_check.data:
            existing_vr_id = vr_check.data[0]["id"]
            pending_res = sb.table("subtopic_match_candidates")\
                .select("id")\
                .eq("source_video_id", existing_vr_id)\
                .eq("status", "pending")\
                .execute()
            pending_cnt = len(pending_res.data or [])
            if pending_cnt > 0:
                raise HTTPException(
                    status_code=409,
                    detail=f"This video already has {pending_cnt} pending item{'s' if pending_cnt != 1 else ''} awaiting review in the review queue. Resolve those first (approve or reject) before staging again."
                )

        # 1. Fetch syllabus topics for this chapter from Supabase
        db_topics = get_topics(req.chapter_id)
        if not db_topics:
            raise HTTPException(
                status_code=404,
                detail=f"No curriculum topics found in database for chapter '{req.chapter_id}'."
            )

        # 2. Run Step 6 Topic Matching LLM calls with selected model
        topic_matches = match_topics_to_curriculum(
            validated_json=req.validated_json,
            db_topics=db_topics,
            chapter_id=req.chapter_id,
            model_name=req.model_name or "muse-spark-1.2-contributor",
        )

        # 2.5. Reconcile unmatched segments: Rule A absorption + Rule B new-topic gate.
        # Runs strictly after matching finishes, over its finalized results only -- does not
        # re-open or affect the guard/retry logic inside match_topics_to_curriculum.
        topic_matches = reconcile_unmatched_segments(topic_matches, db_topics)

        # 3. Run Step 7 Staging into subtopic_match_candidates
        staged_result = stage_for_review(
            youtube_url=req.youtube_url,
            chapter_id=req.chapter_id,
            validated_json=req.validated_json,
            topic_matches=topic_matches,
            title=req.title,
            creator_id=req.creator_id,
        )

        return {
            "status": "success",
            "data": staged_result,
        }
    except HTTPException:
        raise
    except ValueError as ve:
        raise HTTPException(status_code=409, detail=str(ve))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Topic matching and staging failed: {str(e)}")


@router.post("/review-queue/{item_id}/rematch")
def rematch_review_item(item_id: str):
    """
    On-demand rescue pass: takes a pending agent_ingest review queue item's LLM-generated summary
    (key_concepts_summary) and runs semantic similarity against topic_subtopic_embeddings to surface
    candidate topic and subtopic matches for human review. Read-only, does not commit to database.
    """
    try:
        sb = get_supabase_client()
        res = sb.table("subtopic_match_candidates").select("*").eq("id", item_id).limit(1).execute()
        if not res.data:
            raise HTTPException(status_code=404, detail=f"Review queue item '{item_id}' not found.")

        item = res.data[0]
        if item.get("kind") != "agent_ingest":
            raise HTTPException(status_code=400, detail="Only 'agent_ingest' review queue items can be re-matched via summary embedding.")

        if item.get("status") != "pending":
            raise HTTPException(
                status_code=400,
                detail=f"Item '{item_id}' is already {item.get('status')}. Only pending items can be re-matched."
            )

        chapter_id = item.get("chapter_id")
        if not chapter_id:
            raise HTTPException(status_code=400, detail=f"Item '{item_id}' has no associated chapter_id.")

        agent_payload = item.get("agent_ingest_payload") or {}
        summary_text = (
            agent_payload.get("key_concepts_summary")
            or item.get("sample_text")
            or agent_payload.get("concept_summary")
            or item.get("new_subtopic_label")
        )
        if not summary_text or not summary_text.strip():
            raise HTTPException(
                status_code=400,
                detail="No substantive concept summary found on this review queue item for embedding search."
            )

        candidates_res = find_topic_subtopic_candidates(
            query_text=summary_text.strip(),
            chapter_id=chapter_id,
            top_k_topics=5,
            top_k_subtopics=5
        )

        return {
            "status": "success",
            "item_id": item_id,
            "chapter_id": chapter_id,
            "query_text": summary_text.strip(),
            "candidates": candidates_res.get("topic_candidates", [])
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to re-match review item: {str(e)}")

