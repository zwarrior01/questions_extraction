"""
YouTube ingestion router for Q-Extract AI.
Provides endpoints for:
- Stage 0: Transcript fetching and URL parsing.
- Layer 1: Embedding-based topic localization with hysteresis and recursive zoom-in.
"""

from typing import List, Optional, Dict, Any
from fastapi import APIRouter, HTTPException, Query
from pydantic import BaseModel
from backend.services.youtube_service import (
    fetch_youtube_transcript,
    extract_video_id,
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
from backend.services.supabase_service import get_topics, promote_youtube_cache_to_supabase
from backend.services.review_queue_service import list_review_queue_items, apply_review_decision
from backend.database import clear_video_chunk_embeddings_cache, get_saved_video_transcript

router = APIRouter(prefix="/api/youtube", tags=["YouTube Ingestion"])


# =========================================================================
# SCHEMAS
# =========================================================================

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
    boundary_model_name: Optional[str] = "muse-spark-1.2-contributor"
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
    boundary_model_name: Optional[str] = "muse-spark-1.2-contributor"
    textbook_url: Optional[str] = None
    api_key: Optional[str] = None


class ReviewQueueDecisionRequest(BaseModel):
    decision: str  # "approve" | "reject"
    proposed_name: Optional[str] = None
    target_topic_id: Optional[str] = None
    target_subtopic_id: Optional[str] = None
    start_seconds: Optional[int] = None
    end_seconds: Optional[int] = None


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
            boundary_model_name=payload.boundary_model_name or "muse-spark-1.2-contributor",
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
            boundary_model_name=payload.boundary_model_name or "muse-spark-1.2-contributor",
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
            target_topic_id=payload.target_topic_id,
            target_subtopic_id=payload.target_subtopic_id,
            start_seconds=payload.start_seconds,
            end_seconds=payload.end_seconds
        )
        return {"status": "success", "item": updated}
    except ValueError as ve:
        raise HTTPException(status_code=400, detail=str(ve))
    except Exception as e:
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=f"Failed to apply review decision: {str(e)}")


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


