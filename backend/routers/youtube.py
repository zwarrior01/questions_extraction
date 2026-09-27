"""
YouTube ingestion router for Q-Extract AI.
Provides endpoints for:
- Stage 0: Transcript fetching and URL parsing.
- Layer 1: Embedding-based topic localization with hysteresis and recursive zoom-in.
"""

from typing import List, Optional, Dict, Any
from fastapi import APIRouter, HTTPException, Query
from pydantic import BaseModel, Field
from backend.services.youtube_service import (
    fetch_youtube_transcript,
    extract_video_id,
    format_timestamp,
    localize_topics_layer1,
    localize_subtopics_layer2,
    chunk_transcript,
    detect_topic_windows_with_argmax,
    get_or_compute_video_chunk_embeddings,
    DEFAULT_CHUNK_DURATION_SECONDS,
    DEFAULT_SUBTOPIC_CHUNK_DURATION_SECONDS,
    DEFAULT_MIN_RUN_LENGTH,
    DEFAULT_LOW_MARGIN_THRESHOLD,
    DEFAULT_STANDALONE_MARGIN_THRESHOLD,
    DEFAULT_OSCILLATION_MARGIN_THRESHOLD,
    DEFAULT_UNMATCHED_Z_SCORE,
)
from backend.services.embedding_service import (
    embed_texts,
    get_or_compute_chapter_topic_embeddings,
    compute_similarity_matrix,
    EMBEDDING_MODEL_NAME,
)
import math
from backend.services.supabase_service import get_supabase_client, get_topics, promote_youtube_cache_to_supabase
from backend.services.review_queue_service import list_review_queue_items, apply_review_decision, bulk_apply_decisions
from backend.services.llm_generation_service import (
    generate_questions,
    DEFAULT_GENERATION_MODEL,
    MetaCacheManager,
    TIER_TEXTBOOK,
    build_generation_system_prompt,
    build_shared_batch_context,
    get_transcript_chunk,
    truncate_chunk_transcript,
)
from backend.database import clear_video_chunk_embeddings_cache, get_saved_video_transcript

router = APIRouter(prefix="/api/youtube", tags=["YouTube Ingestion"])


# =========================================================================
# SCHEMAS
# =========================================================================

class BulkReviewDecisionRequest(BaseModel):
    item_ids: List[str]
    decision: str  # approve | reject

class GenerateQuestionsFromReviewItemRequest(BaseModel):
    item_id: str = Field(..., description="Review queue item UUID in subtopic_match_candidates")
    textbook_url: Optional[str] = Field(None, description="Optional textbook / NCERT source URL or reference text")
    num_questions: Optional[int] = Field(5, ge=1, le=20, description="Total questions to generate")
    model_name: Optional[str] = Field(None, description="Meta LLM model for generation (default: Settings -> Models)")
    approve_first: Optional[bool] = Field(True, description="Automatically approve the review queue item if pending")

class BatchGenerateQuestionsRequest(BaseModel):
    item_ids: List[str] = Field(..., description="List of review queue item UUIDs to generate questions for")
    textbook_url: Optional[str] = Field(None, description="Shared textbook / NCERT source URL or reference")
    total_questions: Optional[int] = Field(100, ge=1, le=500, description="Total questions to distribute across selected topics")
    model_name: Optional[str] = Field(None, description="Meta LLM model for generation (default: Settings -> Models)")

class YouTubeTranscriptRequest(BaseModel):
    url_or_id: str
    languages: Optional[List[str]] = None


class TranscriptSnippetItem(BaseModel):
    start: float
    duration: float
    formatted_start: str
    text: str


class YouTubeTranscriptResponse(BaseModel):
    video_id: str
    video_url: str
    total_segments: int
    total_duration_seconds: float
    total_duration_formatted: str
    snippets: List[TranscriptSnippetItem]


class LocalizedTopicWindowItem(BaseModel):
    window_index: int
    start_seconds: float
    end_seconds: float
    formatted_start: str
    formatted_end: str
    duration_seconds: float
    duration_formatted: str
    max_similarity: float
    mean_margin: Optional[float] = 0.0
    is_seed_confident: bool
    low_confidence: Optional[bool] = False
    low_confidence_reason: Optional[str] = None


class LocalizedTopicItem(BaseModel):
    topic_id: str
    topic_name: str
    description: Optional[str] = ""
    occurrences_count: int
    is_non_contiguous: bool
    windows: List[LocalizedTopicWindowItem]


class UnmatchedStretchItem(BaseModel):
    start_seconds: float
    end_seconds: float
    formatted_start: str
    formatted_end: str
    duration_seconds: float
    duration_formatted: str
    sample_text: str
    reason: str
    proposed_topic_name: Optional[str] = None
    matched_concept: Optional[str] = None
    textbook_matches: Optional[List[Dict[str, Any]]] = None
    reconciliation: Optional[Dict[str, Any]] = None


class YouTubeLocalizeTopicsRequest(BaseModel):
    video_id: str
    chapter_id: str
    transcript_snippets: List[TranscriptSnippetItem]
    chunk_duration_sec: Optional[int] = DEFAULT_CHUNK_DURATION_SECONDS
    min_run_length: Optional[int] = DEFAULT_MIN_RUN_LENGTH
    low_margin_threshold: Optional[float] = DEFAULT_LOW_MARGIN_THRESHOLD
    standalone_margin_threshold: Optional[float] = DEFAULT_STANDALONE_MARGIN_THRESHOLD
    oscillation_margin_threshold: Optional[float] = DEFAULT_OSCILLATION_MARGIN_THRESHOLD
    unmatched_z_score: Optional[float] = DEFAULT_UNMATCHED_Z_SCORE
    boundary_model_name: Optional[str] = "muse-spark-1.3-contributor"
    textbook_url: Optional[str] = None
    api_key: Optional[str] = None


class YouTubeLocalizeTopicsResponse(BaseModel):
    video_id: str
    chapter_id: str
    total_known_topics: int
    detected_topics_count: int
    non_contiguous_count: int
    unmatched_stretches_count: int
    embedding_model_used: str
    boundary_model_used: str
    chunk_embeddings_from_cache: Optional[bool] = False
    token_usage: Optional[Dict[str, int]] = None
    cost_estimate_usd: Optional[Dict[str, float]] = None
    topics: List[LocalizedTopicItem]
    unmatched_stretches: List[UnmatchedStretchItem]


class YouTubeLocalizeSubtopicsRequest(BaseModel):
    video_id: str
    chapter_id: str
    transcript_snippets: List[TranscriptSnippetItem]
    topics_layer1_result: List[Dict[str, Any]]
    target_topic_id: Optional[str] = None
    subtopic_chunk_duration_sec: Optional[int] = DEFAULT_SUBTOPIC_CHUNK_DURATION_SECONDS
    boundary_model_name: Optional[str] = "muse-spark-1.3-contributor"
    textbook_url: Optional[str] = None
    api_key: Optional[str] = None


class ReviewQueueDecisionRequest(BaseModel):
    decision: str  # "approve" | "reject"
    proposed_name: Optional[str] = None
    proposed_subtopic_name: Optional[str] = None
    target_topic_id: Optional[str] = None
    target_subtopic_id: Optional[str] = None
    start_seconds: Optional[int] = None
    end_seconds: Optional[int] = None
    allow_similar_name: bool = False  # create even if the name means the same as an existing topic/subtopic


# =========================================================================
# ENDPOINTS
# =========================================================================

@router.post("/transcript", response_model=YouTubeTranscriptResponse)
async def api_fetch_youtube_transcript(payload: YouTubeTranscriptRequest):
    """
    Fetch timestamped transcript for a YouTube video URL or ID (Stage 0).
    """
    if not payload.url_or_id or not payload.url_or_id.strip():
        raise HTTPException(status_code=400, detail="YouTube video URL or Video ID is required.")

    try:
        data = fetch_youtube_transcript(
            url_or_id=payload.url_or_id,
            languages=payload.languages
        )
        return data
    except ValueError as ve:
        raise HTTPException(status_code=400, detail=str(ve))
    except RuntimeError as re:
        raise HTTPException(status_code=422, detail=str(re))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Unexpected error fetching transcript: {str(e)}")


@router.post("/localize-topics", response_model=YouTubeLocalizeTopicsResponse)
async def api_localize_topics_layer1(payload: YouTubeLocalizeTopicsRequest):
    """
    Executes Layer 1 embedding-based topic localization against chapter taxonomy
    using argmax topic assignment, confidence-aware smoothing, oscillation detection,
    and textbook cross-referencing.
    """
    if not payload.chapter_id or not payload.chapter_id.strip():
        raise HTTPException(status_code=400, detail="chapter_id is required to fetch taxonomy topics.")
    if not payload.transcript_snippets:
        raise HTTPException(status_code=400, detail="transcript_snippets cannot be empty.")

    try:
        # 1. Fetch chapter topics from database/Supabase
        known_topics = get_topics(payload.chapter_id)
        if not known_topics:
            raise HTTPException(
                status_code=404,
                detail=f"No topics found in database for chapter_id '{payload.chapter_id}'. Please select a chapter with syllabus topics."
            )

        # Convert pydantic snippets to dicts
        snippets_dicts = [s.dict() for s in payload.transcript_snippets]

        # 2. Run Layer 1 localization pipeline
        result = localize_topics_layer1(
            video_id=payload.video_id,
            chapter_id=payload.chapter_id,
            snippets=snippets_dicts,
            topics=known_topics,
            chunk_duration_sec=payload.chunk_duration_sec or DEFAULT_CHUNK_DURATION_SECONDS,
            min_run_length=payload.min_run_length or DEFAULT_MIN_RUN_LENGTH,
            low_margin_threshold=payload.low_margin_threshold or DEFAULT_LOW_MARGIN_THRESHOLD,
            standalone_margin_threshold=payload.standalone_margin_threshold or DEFAULT_STANDALONE_MARGIN_THRESHOLD,
            oscillation_margin_threshold=payload.oscillation_margin_threshold or DEFAULT_OSCILLATION_MARGIN_THRESHOLD,
            unmatched_z_score=payload.unmatched_z_score or DEFAULT_UNMATCHED_Z_SCORE,
            boundary_model_name=payload.boundary_model_name or "muse-spark-1.3-contributor",
            textbook_url=payload.textbook_url,
            api_key=payload.api_key
        )
        return result

    except HTTPException:
        raise
    except KeyError as ke:
        import traceback
        traceback.print_exc()
        msg = ke.args[0] if ke.args else str(ke)
        raise HTTPException(status_code=500, detail=f"Topic embedding mapping error: {msg}")
    except ValueError as ve:
        raise HTTPException(status_code=400, detail=str(ve))
    except RuntimeError as re:
        raise HTTPException(status_code=422, detail=str(re))
    except Exception as e:
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=f"Layer 1 topic localization failed ({type(e).__name__}): {str(e)}")


@router.post("/localize-subtopics")
async def api_localize_subtopics_layer2(payload: YouTubeLocalizeSubtopicsRequest):
    """
    Executes Layer 2 embedding-based subtopic localization, scoped inside each
    already-detected Layer 1 topic window (or a single target_topic_id).
    Response is intentionally untyped (Dict) — Layer 2's output shape varies per-topic
    (SKIPPED_NO_SUBTOPICS / NOT_DETECTED_IN_LAYER_1 / LOCALIZED) and a strict
    response_model previously caused low_confidence/reconciliation fields to be
    silently stripped from Layer 1's response; avoid repeating that here.
    """
    if not payload.chapter_id or not payload.chapter_id.strip():
        raise HTTPException(status_code=400, detail="chapter_id is required.")
    if not payload.transcript_snippets:
        raise HTTPException(status_code=400, detail="transcript_snippets cannot be empty.")
    if not payload.topics_layer1_result:
        raise HTTPException(status_code=400, detail="topics_layer1_result (Layer 1 output) cannot be empty.")

    try:
        snippets_dicts = [s.dict() for s in payload.transcript_snippets]

        result = localize_subtopics_layer2(
            video_id=payload.video_id,
            chapter_id=payload.chapter_id,
            snippets=snippets_dicts,
            topics_layer1_result=payload.topics_layer1_result,
            target_topic_id=payload.target_topic_id,
            subtopic_chunk_duration_sec=payload.subtopic_chunk_duration_sec or DEFAULT_SUBTOPIC_CHUNK_DURATION_SECONDS,
            boundary_model_name=payload.boundary_model_name or "muse-spark-1.3-contributor",
            textbook_url=payload.textbook_url,
            api_key=payload.api_key
        )
        return result

    except HTTPException:
        raise
    except ValueError as ve:
        raise HTTPException(status_code=400, detail=str(ve))
    except Exception as e:
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=f"Layer 2 subtopic localization failed ({type(e).__name__}): {str(e)}")


@router.get("/review-queue")
async def api_list_review_queue(
    video_id: Optional[str] = Query(None, description="YouTube video ID (11-char), filters to that video"),
    chapter_id: Optional[str] = Query(None, description="Chapter UUID, filters to that chapter"),
    status: Optional[str] = Query("pending", description="pending | approved | rejected | merged"),
    kind: Optional[str] = Query(None, description="confident_match | proposal")
):
    """
    Lists review queue items (confidently-matched windows and unmatched-stretch
    proposals) awaiting human review, joined with matched/parent topic-subtopic names.
    """
    try:
        items = list_review_queue_items(
            youtube_video_id=video_id,
            chapter_id=chapter_id,
            status=status,
            kind=kind
        )
        return {"status": "success", "count": len(items), "items": items}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to list review queue: {str(e)}")


@router.post("/review-queue/{item_id}/decision")
async def api_apply_review_decision(item_id: str, payload: ReviewQueueDecisionRequest):
    """
    Applies a human reviewer's decision to a single review queue item.
    Only on 'approve' does anything write to topics/subtopics or video_subtopic_segments —
    'reject' discards the proposal with no other side effects. No bulk actions by design.
    """
    try:
        updated = apply_review_decision(
            item_id=item_id,
            decision=payload.decision,
            proposed_name=payload.proposed_name,
            proposed_subtopic_name=payload.proposed_subtopic_name,
            target_topic_id=payload.target_topic_id,
            target_subtopic_id=payload.target_subtopic_id,
            start_seconds=payload.start_seconds,
            end_seconds=payload.end_seconds,
            allow_similar_name=payload.allow_similar_name,
        )
        return {"status": "success", "item": updated}
    except ValueError as ve:
        raise HTTPException(status_code=400, detail=str(ve))
    except Exception as e:
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=f"Failed to apply review decision: {str(e)}")


@router.post("/review-queue/bulk-decide")
async def api_bulk_apply_review_decision(payload: BulkReviewDecisionRequest):
    """
    Applies a review decision (approve or reject) across multiple review queue IDs in one call.
    """
    try:
        summary = bulk_apply_decisions(
            item_ids=payload.item_ids,
            decision=payload.decision
        )
        return {"status": "success", "data": summary}
    except ValueError as ve:
        raise HTTPException(status_code=400, detail=str(ve))
    except Exception as e:
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=f"Failed to bulk apply review decisions: {str(e)}")


@router.post("/review-queue/generate-questions")
async def api_generate_questions_from_review_item(payload: GenerateQuestionsFromReviewItemRequest):
    """
    Approves a video topic segment (if still pending) and immediately triggers question generation
    using the existing llm_generation_service.py pipeline.
    
    1. Fetches full video transcript (from local SQLite cache or YouTube).
    2. Slices transcript between start_seconds and end_seconds.
    3. Caches textbook reference URL (if provided) & transcript slice as direct sources.
    4. Derives structured distribution_targets (MCQ, Theory, TOF, MTF) across available segment types.
    5. Calls generate_questions() with session_id = f"{video_id}_{topic_id}" and auto_stage_supabase=True.
    6. All questions staged into public.staged_questions with batch = "{video_id}_{topic_id}".
    """
    client = get_supabase_client()
    try:
        # 1. Fetch review queue item
        try:
            res = client.table("subtopic_match_candidates").select("*").eq("id", payload.item_id).limit(1).execute()
        except Exception:
            raise HTTPException(status_code=404, detail=f"Review queue item '{payload.item_id}' not found.")
        if not res.data:
            raise HTTPException(status_code=404, detail=f"Review queue item '{payload.item_id}' not found.")
        item = res.data[0]

        # 2. Approve first if pending
        if payload.approve_first and item.get("status") == "pending":
            item = apply_review_decision(item_id=payload.item_id, decision="approve")

        # 3. Resolve video ID
        source_video_id = item.get("source_video_id")
        youtube_video_id = None
        if source_video_id:
            vr = client.table("video_resources").select("youtube_video_id").eq("id", source_video_id).limit(1).execute()
            if vr.data:
                youtube_video_id = vr.data[0].get("youtube_video_id")
        if not youtube_video_id:
            agent_payload = item.get("agent_ingest_payload") or {}
            yt_url = agent_payload.get("youtube_url")
            if yt_url:
                try:
                    youtube_video_id = extract_video_id(yt_url)
                except Exception:
                    pass
        if not youtube_video_id:
            youtube_video_id = str(source_video_id or payload.item_id)[:11]

        derived_video_url = f"https://www.youtube.com/watch?v={youtube_video_id}"

        # 4. Resolve topic ID and display name
        topic_id = item.get("resolved_entity_id") or item.get("matched_topic_id") or item.get("parent_topic_id")
        topic_name = item.get("new_subtopic_label") or "Syllabus Topic"
        if topic_id:
            top_res = client.table("topics").select("name").eq("id", topic_id).limit(1).execute()
            if top_res.data and top_res.data[0].get("name"):
                topic_name = top_res.data[0]["name"]

        # 5. Fetch and slice transcript
        start_s = float(item.get("start_seconds") or 0.0)
        end_s = float(item.get("end_seconds") or 0.0)
        transcript_text = ""
        try:
            transcript_data = fetch_youtube_transcript(youtube_video_id)
            snippets = transcript_data.get("snippets") or []
            matching_snippets = [
                s.get("text", "") for s in snippets
                if (s.get("start", 0) + s.get("duration", 0)) >= start_s and s.get("start", 0) <= end_s
            ]
            transcript_text = " ".join(matching_snippets).strip()
        except Exception as t_err:
            print(f"[Generate From Segment] Warning: Could not fetch transcript for {youtube_video_id}: {t_err}")
            transcript_text = item.get("sample_text") or f"Topic covering {topic_name}"

        # 6. Prepare direct sources
        direct_sources = []
        if payload.textbook_url and payload.textbook_url.strip():
            direct_sources.append({
                "type": "textbook",
                "url": payload.textbook_url.strip(),
                "title": f"Textbook Truth: {topic_name}"
            })
        if transcript_text:
            direct_sources.append({
                "type": "open_source_qa",
                "content": transcript_text,
                "title": f"Video Lecture Transcript ({format_timestamp(start_s)} - {format_timestamp(end_s)}): {topic_name}"
            })

        # 7. Derive structured distribution_targets (MCQ, Theory, TOF, MTF)
        num_q = max(1, min(payload.num_questions or 5, 20))
        mcq_count = max(1, int(round(num_q * 0.5)))
        theory_count = max(1, int(round(num_q * 0.2))) if num_q >= 4 else 1
        tof_count = 1 if num_q >= 3 else 0
        mtf_count = max(0, num_q - (mcq_count + theory_count + tof_count))
        if (mcq_count + theory_count + tof_count + mtf_count) < num_q:
            mcq_count += num_q - (mcq_count + theory_count + tof_count + mtf_count)

        distribution_targets = [
            {"topic": topic_name, "question_type": "mcq", "count": mcq_count, "difficulty": 3, "section_label": "Section B", "section_index": 1},
            {"topic": topic_name, "question_type": "theory", "count": theory_count, "difficulty": 3, "section_label": "Section A", "section_index": 0},
        ]
        if tof_count > 0:
            distribution_targets.append({"topic": topic_name, "question_type": "tof", "count": tof_count, "difficulty": 2, "section_label": "Section C", "section_index": 2})
        if mtf_count > 0:
            distribution_targets.append({"topic": topic_name, "question_type": "mtf", "count": mtf_count, "difficulty": 4, "section_label": "Section C", "section_index": 2})

        # 8. Generate and auto-stage questions into staged_questions with batch = "{video_id}_{topic_id}"
        session_id = f"{youtube_video_id}_{topic_id or 'topic'}"
        key_concepts_summary = item.get("sample_text") or (item.get("agent_ingest_payload") or {}).get("key_concepts_summary") or ""
        subtopic_display = key_concepts_summary or topic_name

        questions = generate_questions(
            subtopic_id=str(topic_id or ""),
            topic_name=topic_name,
            subtopic_name=subtopic_display,
            chapter_id=item.get("chapter_id"),
            direct_sources=direct_sources,
            num_questions=num_q,
            question_type="mixed",
            difficulty_level=3,
            distribution_targets=distribution_targets,
            model_name=payload.model_name,
            session_id=session_id,
            auto_stage_supabase=True
        )

        return {
            "status": "success",
            "message": f"Successfully generated {len(questions)} question(s) from video topic segment '{topic_name}'.",
            "session_id": session_id,
            "batch": session_id,
            "count": len(questions),
            "topic_name": topic_name,
            "questions": questions
        }
    except HTTPException:
        raise
    except Exception as e:
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=f"Question generation from segment failed: {str(e)}")


@router.post("/review-queue/batch-generate-questions")
async def api_batch_generate_questions_from_review_items(payload: BatchGenerateQuestionsRequest):
    """
    Batch question generation across multiple approved topics from the YouTube Agent Ingest flow.

    1. Fetches all selected review queue items from subtopic_match_candidates.
    2. Resolves Chapter and Subject name (Physics, Chemistry, Biology, etc.) from Supabase.
    3. Pre-caches textbook URL once via MetaCacheManager (hard dependency -- required=True).
    4. Auto-distributes total_questions across selected topics, weighted by duration and distinct subtopics.
    4.5. Builds ONE shared batch context per distinct youtube_video_id in this batch: just the
         full textbook text (primary/authoritative). Computed once per video (not once per
         topic, not once per whole batch) and reused verbatim as part of the system prompt
         across every topic call for that video, so the provider's own prompt caching can
         engage on it. The video's transcript is also chunked by topic here (chunk_id = review
         item's own id) but is deliberately NOT part of this shared block -- only the relevant
         topic's own chunk gets embedded per-request (see step 5), since a real-data check
         showed every topic's request was otherwise receiving every OTHER topic's full
         transcript too (~77-91% wasted per call).
    5. Calls generate_questions() once per topic with a SMALL per-topic user prompt (topic
       metadata + DB summary + that topic's own transcript chunk, resolved via
       get_transcript_chunk() and embedded directly) -- the textbook is never re-embedded per
       topic, and no other topic's transcript is ever included in a given call.
    6. Guarantees at least 1 Theory question per distinct subtopic label found in topic_segments_detail.
    7. Staged into public.staged_questions under session_id = batch = f"{video_id}_{topic_id}".
    """
    if not payload.item_ids:
        raise HTTPException(status_code=400, detail="No item_ids provided for batch question generation.")

    client = get_supabase_client()
    try:
        # 1. Fetch all requested review items
        try:
            res = client.table("subtopic_match_candidates").select("*").in_("id", payload.item_ids).execute()
        except Exception as e:
            raise HTTPException(status_code=400, detail=f"Failed to query review queue items: {str(e)}")

        raw_items = res.data or []
        if not raw_items:
            raise HTTPException(status_code=404, detail="No matching review queue items found.")

        # Preserve ordering from payload
        items_map = {item["id"]: item for item in raw_items}
        items = [items_map[iid] for iid in payload.item_ids if iid in items_map]

        # Auto-approve any pending items in batch
        for it in items:
            if it.get("status") == "pending":
                try:
                    apply_review_decision(item_id=it["id"], decision="approve")
                except Exception as ap_err:
                    print(f"[Batch Generate] Auto-approve warning for {it.get('id')}: {ap_err}")

        # 2. Resolve Chapter and Subject Name
        subject_name = None
        chapter_id = items[0].get("chapter_id")
        if chapter_id:
            try:
                ch_res = client.table("chapters").select("name, subject_id, subjects(name)").eq("id", chapter_id).limit(1).execute()
                if ch_res.data:
                    ch_data = ch_res.data[0]
                    subj = ch_data.get("subjects")
                    if isinstance(subj, dict) and subj.get("name"):
                        subject_name = subj["name"]
                    elif ch_data.get("subject_id"):
                        s_res = client.table("subjects").select("name").eq("id", ch_data["subject_id"]).limit(1).execute()
                        if s_res.data:
                            subject_name = s_res.data[0].get("name")
            except Exception as s_err:
                print(f"[Batch Generate] Warning: Failed to resolve subject name: {s_err}")

        # 3. Pre-cache Textbook URL once via MetaCacheManager.
        # Hard dependency: the textbook is our only source of truth for this batch, so a
        # failed fetch (after retries) must stop the whole batch before any topic's
        # generation starts -- never fall back to a placeholder and generate anyway.
        textbook_cache_id = None
        if payload.textbook_url and payload.textbook_url.strip():
            try:
                textbook_cache_id = MetaCacheManager.upload_and_cache_source(
                    url_or_path=payload.textbook_url.strip(),
                    source_type=TIER_TEXTBOOK,
                    title=f"Textbook Ground Truth ({subject_name or 'Curriculum Standards'})",
                    required=True
                )
                print(f"[Batch Generate] Pre-cached shared textbook URL as '{textbook_cache_id}'")
            except Exception as c_err:
                raise HTTPException(
                    status_code=502,
                    detail=(
                        f"Could not fetch the textbook from '{payload.textbook_url.strip()}' after retries: {c_err}. "
                        "No questions were generated for this batch -- we have no source of truth without the "
                        "textbook. Please check the URL and try again."
                    )
                )

        # 4. Compute weighted question count distribution across topics
        topic_infos = []
        total_questions = max(1, min(payload.total_questions or 100, 500))

        for it in items:
            start_s = float(it.get("start_seconds") or 0.0)
            end_s = float(it.get("end_seconds") or 0.0)
            duration_s = max(30.0, end_s - start_s)

            # Extract distinct subtopic labels
            payload_data = it.get("agent_ingest_payload") or {}
            segments = payload_data.get("segments") or it.get("topic_segments_detail") or []
            distinct_subtopics = []
            for s in segments:
                if isinstance(s, dict):
                    lbl = (s.get("label") or "").strip()
                    if lbl and lbl not in distinct_subtopics:
                        distinct_subtopics.append(lbl)

            subtopic_count = max(1, len(distinct_subtopics))
            # Weight formula: sqrt(duration) * (1 + 0.5 * subtopic_count)
            weight = math.sqrt(duration_s) * (1.0 + 0.5 * subtopic_count)

            topic_infos.append({
                "item": it,
                "start_seconds": start_s,
                "end_seconds": end_s,
                "duration_seconds": duration_s,
                "distinct_subtopics": distinct_subtopics,
                "subtopic_count": subtopic_count,
                "weight": weight
            })

        sum_weights = sum(t["weight"] for t in topic_infos) or 1.0

        # Allocate initial counts proportionally, guaranteeing at least subtopic_count questions
        allocated_counts = []
        for t in topic_infos:
            prop_count = max(t["subtopic_count"], int(round(total_questions * (t["weight"] / sum_weights))))
            allocated_counts.append(prop_count)

        # Rebalance sum to match total_questions exactly
        diff = total_questions - sum(allocated_counts)
        if diff != 0:
            # Adjust topic with highest weight
            max_idx = max(range(len(topic_infos)), key=lambda i: topic_infos[i]["weight"])
            allocated_counts[max_idx] = max(topic_infos[max_idx]["subtopic_count"], allocated_counts[max_idx] + diff)

        # 4.5. Resolve video/topic identity for every topic upfront, then build ONE shared
        # batch context (textbook + full transcript-chunks JSON) per distinct youtube_video_id.
        # A single batch-generate call can span multiple videos, so this is keyed per video,
        # not built once for the whole batch. Each video's full transcript is fetched exactly
        # once here (not once per topic), and the resulting shared context string is reused
        # verbatim across every topic call for that video so the provider's own prompt caching
        # can engage on it.
        for t in topic_infos:
            item = t["item"]
            source_video_id = item.get("source_video_id")
            youtube_video_id = None
            if source_video_id:
                try:
                    vr = client.table("video_resources").select("youtube_video_id").eq("id", source_video_id).limit(1).execute()
                    if vr.data:
                        youtube_video_id = vr.data[0].get("youtube_video_id")
                except Exception:
                    pass
            if not youtube_video_id:
                agent_payload = item.get("agent_ingest_payload") or {}
                yt_url = agent_payload.get("youtube_url")
                if yt_url:
                    try:
                        youtube_video_id = extract_video_id(yt_url)
                    except Exception:
                        pass
            if not youtube_video_id:
                youtube_video_id = str(source_video_id or item.get("id"))[:11]

            topic_id = item.get("resolved_entity_id") or item.get("matched_topic_id") or item.get("parent_topic_id")
            topic_name = item.get("new_subtopic_label") or "Syllabus Topic"
            if topic_id:
                try:
                    top_res = client.table("topics").select("name").eq("id", topic_id).limit(1).execute()
                    if top_res.data and top_res.data[0].get("name"):
                        topic_name = top_res.data[0]["name"]
                except Exception:
                    pass

            t["youtube_video_id"] = youtube_video_id
            t["topic_id"] = topic_id
            t["topic_name"] = topic_name

        textbook_text = ""
        if textbook_cache_id:
            cached_entry = MetaCacheManager.get_cached_source(textbook_cache_id)
            textbook_text = (cached_entry or {}).get("content", "")

        video_ids_in_batch = sorted({t["youtube_video_id"] for t in topic_infos})
        shared_context_by_video: Dict[str, str] = {}
        chunks_by_video: Dict[str, List[Dict[str, Any]]] = {}

        for vid in video_ids_in_batch:
            video_topics = [t for t in topic_infos if t["youtube_video_id"] == vid]
            try:
                transcript_data = fetch_youtube_transcript(vid)
                snippets = transcript_data.get("snippets") or []
            except Exception as t_err:
                print(f"[Batch Generate] Warning: Could not fetch transcript for {vid}: {t_err}")
                snippets = []

            chunks = []
            for t in video_topics:
                item = t["item"]
                start_s, end_s = t["start_seconds"], t["end_seconds"]
                matching_snippets = [
                    s.get("text", "") for s in snippets
                    if (s.get("start", 0) + s.get("duration", 0)) >= start_s and s.get("start", 0) <= end_s
                ]
                transcript_text = " ".join(matching_snippets).strip()
                if not transcript_text:
                    transcript_text = item.get("sample_text") or f"Topic covering {t['topic_name']}"
                chunks.append({
                    "chunk_id": item["id"],
                    "topic_id": t["topic_id"],
                    "topic": t["topic_name"],
                    "start": start_s,
                    "end": end_s,
                    "transcript": transcript_text
                })

            chunks_by_video[vid] = chunks
            shared_context, _ = build_shared_batch_context(textbook_text)

            shared_context_by_video[vid] = (
                build_generation_system_prompt(subject=subject_name) + "\n\n" + shared_context
            )
            print(f"[Batch Generate] Built shared batch context for video {vid}: {len(video_topics)} topic(s), {len(shared_context_by_video[vid])} chars (textbook only -- reused verbatim across this video's topic calls; each topic's own chunk is embedded separately in its small per-topic request).")

        # 5. Process each topic sequentially with generate_questions()
        topic_results = []
        total_generated = 0

        for idx, t in enumerate(topic_infos):
            item = t["item"]
            allocated_q = max(1, allocated_counts[idx])
            start_s = t["start_seconds"]
            end_s = t["end_seconds"]
            distinct_subtopics = t["distinct_subtopics"]
            youtube_video_id = t["youtube_video_id"]
            topic_id = t["topic_id"]
            topic_name = t["topic_name"]

            # Deterministic chunk lookup by stable chunk_id (the review item's own id) --
            # never assume topic ordering corresponds to chunk ordering. Only THIS topic's
            # own chunk text is embedded in its request -- other topics' chunks are never sent.
            chunk = get_transcript_chunk(chunks_by_video[youtube_video_id], item["id"])
            chunk_reference = None
            if chunk:
                chunk = truncate_chunk_transcript(chunk)
                chunk_reference = {"chunk_id": item["id"], "topic": topic_name, "transcript": chunk.get("transcript", "")}

            # Construct distribution targets
            # Step 6: Guarantee at least 1 Theory question per distinct subtopic label
            distribution_targets = []
            for st_label in distinct_subtopics:
                distribution_targets.append({
                    "topic": topic_name,
                    "subtopic": st_label,
                    "question_type": "theory",
                    "count": 1,
                    "difficulty": 3,
                    "section_label": "Section A",
                    "section_index": 0
                })

            # Allocate remaining questions across MCQ, TOF, MTF, and extra Theory
            guaranteed_theory_count = len(distinct_subtopics)
            remaining_q = max(0, allocated_q - guaranteed_theory_count)

            if remaining_q > 0:
                mcq_count = max(1, int(round(remaining_q * 0.55)))
                tof_count = 1 if remaining_q >= 4 else (1 if remaining_q >= 2 else 0)
                mtf_count = 1 if remaining_q >= 5 else 0
                extra_theory = max(0, remaining_q - (mcq_count + tof_count + mtf_count))

                if (mcq_count + tof_count + mtf_count + extra_theory) < remaining_q:
                    mcq_count += remaining_q - (mcq_count + tof_count + mtf_count + extra_theory)

                if mcq_count > 0:
                    distribution_targets.append({
                        "topic": topic_name,
                        "question_type": "mcq",
                        "count": mcq_count,
                        "difficulty": 3,
                        "section_label": "Section B",
                        "section_index": 1
                    })
                if tof_count > 0:
                    distribution_targets.append({
                        "topic": topic_name,
                        "question_type": "tof",
                        "count": tof_count,
                        "difficulty": 2,
                        "section_label": "Section C",
                        "section_index": 2
                    })
                if mtf_count > 0:
                    distribution_targets.append({
                        "topic": topic_name,
                        "question_type": "mtf",
                        "count": mtf_count,
                        "difficulty": 4,
                        "section_label": "Section C",
                        "section_index": 2
                    })
                if extra_theory > 0:
                    distribution_targets.append({
                        "topic": topic_name,
                        "question_type": "theory",
                        "count": extra_theory,
                        "difficulty": 4,
                        "section_label": "Section A",
                        "section_index": 0
                    })
            elif not distribution_targets:
                # If no subtopic labels and 0 remaining, generate at least 1 mixed question
                distribution_targets = [
                    {"topic": topic_name, "question_type": "mcq", "count": 1, "difficulty": 3, "section_label": "Section B", "section_index": 1}
                ]

            session_id = f"{youtube_video_id}_{topic_id or 'topic'}"
            key_concepts_summary = item.get("sample_text") or (item.get("agent_ingest_payload") or {}).get("key_concepts_summary") or ""
            subtopic_display = key_concepts_summary or topic_name

            print(f"[Batch Generate] [{idx+1}/{len(topic_infos)}] Generating {allocated_q} questions for '{topic_name}' (session_id: {session_id})...")

            try:
                questions = generate_questions(
                    subtopic_id=str(topic_id or ""),
                    topic_name=topic_name,
                    subtopic_name=subtopic_display,
                    chapter_id=item.get("chapter_id"),
                    subject=subject_name,
                    num_questions=allocated_q,
                    question_type="mixed",
                    difficulty_level=3,
                    distribution_targets=distribution_targets,
                    model_name=payload.model_name,
                    session_id=session_id,
                    auto_stage_supabase=True,
                    prebuilt_system_prompt=shared_context_by_video[youtube_video_id],
                    chunk_reference=chunk_reference
                )

                q_count = len(questions)
                total_generated += q_count
                topic_results.append({
                    "item_id": item.get("id"),
                    "topic_name": topic_name,
                    "session_id": session_id,
                    "batch": session_id,
                    "allocated_questions": allocated_q,
                    "generated_count": q_count,
                    "status": "success"
                })
            except Exception as gen_err:
                print(f"[Batch Generate] Error generating for topic '{topic_name}': {gen_err}")
                topic_results.append({
                    "item_id": item.get("id"),
                    "topic_name": topic_name,
                    "session_id": session_id,
                    "batch": session_id,
                    "allocated_questions": allocated_q,
                    "generated_count": 0,
                    "status": "error",
                    "error": str(gen_err)
                })

        return {
            "status": "success",
            "message": f"Successfully generated {total_generated} question(s) across {len(topic_results)} topic(s).",
            "total_generated": total_generated,
            "topics_processed": len(topic_results),
            "subject": subject_name,
            "batches": [r["batch"] for r in topic_results],
            "topic_results": topic_results
        }
    except HTTPException:
        raise
    except Exception as e:
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=f"Batch question generation failed: {str(e)}")


@router.get("/parse-id")
async def api_parse_video_id(url_or_id: str = Query(..., description="YouTube URL or video ID")):
    """
    Helper endpoint to extract and validate an 11-char video ID from any URL.
    """
    try:
        vid = extract_video_id(url_or_id)
        return {"status": "success", "video_id": vid, "url": f"https://www.youtube.com/watch?v={vid}"}
    except ValueError as ve:
        raise HTTPException(status_code=400, detail=str(ve))


@router.get("/diagnostics")
async def api_layer1_diagnostics(
    video_id: str = Query("mE8w2uxm6XY", description="YouTube video ID"),
    chapter_id: str = Query("70e43fcc-4ea1-4294-8d81-b6a797b5ca8a", description="Chapter ID"),
    chunk_duration_sec: int = Query(DEFAULT_CHUNK_DURATION_SECONDS, description="Chunk duration in seconds"),
    high_threshold: float = Query(0.78, description="High threshold for seed chunks"),
    low_threshold: float = Query(0.75, description="Low threshold for expansion"),
    api_key: Optional[str] = Query(None, description="Optional Gemini API key")
):
    """
    Diagnostic endpoint that computes and returns:
    1. Full Chunk x Topic cosine similarity matrix.
    2. Per-topic score distribution (min, max, mean, std_dev, seed count, ext count).
    3. Global score distribution across all cells.
    4. Step-by-step hysteresis expansion trace for each topic.
    """
    try:
        topics = get_topics(chapter_id)
        if not topics:
            raise HTTPException(status_code=404, detail=f"No topics found for chapter {chapter_id}")

        trans_data = fetch_youtube_transcript(video_id)
        snippets = trans_data["snippets"]
        chunks = chunk_transcript(snippets, chunk_duration_sec=chunk_duration_sec)
        
        chunk_embeddings, chunk_from_cache = get_or_compute_video_chunk_embeddings(
            video_id=video_id,
            chunks=chunks,
            chunk_duration_sec=chunk_duration_sec,
            embedding_model_name=EMBEDDING_MODEL_NAME,
            api_key=api_key
        )
        
        topic_embeddings_dict = get_or_compute_chapter_topic_embeddings(chapter_id, topics, api_key=api_key)
        topic_embeddings = [topic_embeddings_dict[str(t["id"])] for t in topics]
        
        matrix = compute_similarity_matrix(chunk_embeddings, topic_embeddings)
        num_chunks = len(chunks)
        num_topics = len(topics)

        # 1. Topic definitions
        topics_info = [
            {"index": i, "id": str(t["id"]), "name": t.get("name", "")}
            for i, t in enumerate(topics)
        ]

        # 2. Per-topic distributions
        topic_stats = []
        all_scores_flat = []
        for t_i, t in enumerate(topics):
            scores = [matrix[c_i][t_i] for c_i in range(num_chunks)]
            all_scores_flat.extend(scores)
            s_min = min(scores)
            s_max = max(scores)
            s_mean = sum(scores) / len(scores)
            variance = sum((x - s_mean) ** 2 for x in scores) / len(scores)
            s_std = variance ** 0.5
            seed_indices = [c_i for c_i, s in enumerate(scores) if s >= high_threshold]
            ext_indices = [c_i for c_i, s in enumerate(scores) if s >= low_threshold]

            topic_stats.append({
                "topic_index": t_i,
                "topic_id": str(t["id"]),
                "topic_name": t.get("name", ""),
                "min": round(s_min, 4),
                "max": round(s_max, 4),
                "mean": round(s_mean, 4),
                "std_dev": round(s_std, 4),
                "seed_chunks_count": len(seed_indices),
                "seed_chunks_pct": round(len(seed_indices) / num_chunks * 100, 1),
                "ext_chunks_count": len(ext_indices),
                "ext_chunks_pct": round(len(ext_indices) / num_chunks * 100, 1),
                "seed_chunk_indices": seed_indices
            })

        # 3. Global statistics
        g_min = min(all_scores_flat)
        g_max = max(all_scores_flat)
        g_mean = sum(all_scores_flat) / len(all_scores_flat)
        g_var = sum((x - g_mean) ** 2 for x in all_scores_flat) / len(all_scores_flat)
        g_std = g_var ** 0.5
        global_stats = {
            "total_matrix_cells": len(all_scores_flat),
            "num_chunks": num_chunks,
            "num_topics": num_topics,
            "chunk_duration_sec": chunk_duration_sec,
            "video_duration_formatted": trans_data.get("total_duration_formatted", ""),
            "min": round(g_min, 4),
            "max": round(g_max, 4),
            "mean": round(g_mean, 4),
            "std_dev": round(g_std, 4)
        }

        # 4. Hysteresis trace per topic
        hysteresis_traces = []
        for t_i, t in enumerate(topics):
            seed_chunks = [c_idx for c_idx in range(num_chunks) if matrix[c_idx][t_i] >= high_threshold]
            trace_steps = []

            if not seed_chunks:
                hysteresis_traces.append({
                    "topic_index": t_i,
                    "topic_name": t.get("name", ""),
                    "seed_chunks": [],
                    "expansion_steps": ["No seed chunks >= high_threshold found."],
                    "final_runs": []
                })
                continue

            expanded = set(seed_chunks)
            for s_idx in sorted(seed_chunks):
                # Backward expansion
                curr = s_idx - 1
                while curr >= 0 and curr not in expanded:
                    score = matrix[curr][t_i]
                    top_t = max(range(num_topics), key=lambda k: matrix[curr][k])
                    is_top = (top_t == t_i)
                    if score >= low_threshold and is_top:
                        expanded.add(curr)
                        trace_steps.append(f"Seed C{s_idx:02d} <- Ext C{curr:02d} (score={score:.4f} >= {low_threshold}, top=T{top_t})")
                        curr -= 1
                    else:
                        reason = f"score={score:.4f} < {low_threshold}" if score < low_threshold else f"top topic is T{top_t} ({topics[top_t]['name'][:12]}: {matrix[curr][top_t]:.4f} > {score:.4f})"
                        trace_steps.append(f"Seed C{s_idx:02d} <- Stopped at C{curr:02d} ({reason})")
                        break

                # Forward expansion
                curr = s_idx + 1
                while curr < num_chunks and curr not in expanded:
                    score = matrix[curr][t_i]
                    top_t = max(range(num_topics), key=lambda k: matrix[curr][k])
                    is_top = (top_t == t_i)
                    if score >= low_threshold and is_top:
                        expanded.add(curr)
                        trace_steps.append(f"Seed C{s_idx:02d} -> Ext C{curr:02d} (score={score:.4f} >= {low_threshold}, top=T{top_t})")
                        curr += 1
                    else:
                        reason = f"score={score:.4f} < {low_threshold}" if score < low_threshold else f"top topic is T{top_t} ({topics[top_t]['name'][:12]}: {matrix[curr][top_t]:.4f} > {score:.4f})"
                        trace_steps.append(f"Seed C{s_idx:02d} -> Stopped at C{curr:02d} ({reason})")
                        break

            # Group into contiguous runs
            sorted_exp = sorted(expanded)
            runs = []
            cur_run = []
            for idx in sorted_exp:
                if not cur_run or idx == cur_run[-1] + 1:
                    cur_run.append(idx)
                else:
                    runs.append(cur_run)
                    cur_run = [idx]
            if cur_run:
                runs.append(cur_run)

            formatted_runs = []
            for r in runs:
                fc = chunks[r[0]]
                lc = chunks[r[-1]]
                formatted_runs.append({
                    "chunk_indices": r,
                    "start_formatted": fc["formatted_start"],
                    "end_formatted": lc["formatted_end"],
                    "chunk_count": len(r)
                })

            hysteresis_traces.append({
                "topic_index": t_i,
                "topic_name": t.get("name", ""),
                "seed_chunks": seed_chunks,
                "expansion_steps": trace_steps,
                "final_runs": formatted_runs
            })

        # 5. Full matrix rows
        matrix_rows = []
        for c_i, row in enumerate(matrix):
            top_t = max(range(num_topics), key=lambda k: row[k])
            matrix_rows.append({
                "chunk_index": c_i,
                "start": chunks[c_i]["formatted_start"],
                "end": chunks[c_i]["formatted_end"],
                "scores": [round(s, 4) for s in row],
                "top_topic_index": top_t,
                "top_topic_name": topics[top_t].get("name", ""),
                "top_score": round(row[top_t], 4)
            })

        return {
            "video_id": video_id,
            "chapter_id": chapter_id,
            "global_stats": global_stats,
            "topics": topics_info,
            "topic_stats": topic_stats,
            "hysteresis_traces": hysteresis_traces,
            "matrix_rows": matrix_rows
        }

    except Exception as e:
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=f"Diagnostics failed: {str(e)}")


@router.post("/promote-cache-to-supabase")
async def api_promote_cache_to_supabase():
    """
    On-demand administrative promotion: Copies local SQLite video_transcripts
    and video_chunk_embeddings cache rows into Supabase (with pgvector embeddings).
    """
    try:
        result = promote_youtube_cache_to_supabase()
        return result
    except Exception as e:
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=f"Failed to promote cache to Supabase: {str(e)}")


@router.delete("/cache")
async def api_clear_chunk_cache(video_id: Optional[str] = Query(None, description="Optional video ID to clear")):
    """
    Clears local SQLite chunk embeddings cache for a specific video or all videos.
    """
    try:
        count = clear_video_chunk_embeddings_cache(video_id)
        return {
            "status": "success",
            "message": f"Cleared {count} chunk embedding cache entries" + (f" for video '{video_id}'" if video_id else " across all videos.")
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to clear cache: {str(e)}")


