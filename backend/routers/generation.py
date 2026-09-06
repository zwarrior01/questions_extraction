import os
import uuid
from typing import List, Dict, Any, Optional
from fastapi import APIRouter, HTTPException, Query, Body
from pydantic import BaseModel, Field

from backend.services.llm_generation_service import (
    generate_questions,
    DEFAULT_GENERATION_MODEL
)
from backend.services.verification_batch_service import (
    submit_verification_batch,
    poll_and_process_batches,
    process_corrections,
    DEFAULT_VERIFIER_MODEL
)
from backend.services.supabase_service import get_supabase_client

router = APIRouter(prefix="/api/generation", tags=["Question Generation & Verification Pipeline"])

# ==============================================================================
# Request & Response Pydantic Schemas
# ==============================================================================

class GenerateQuestionsRequest(BaseModel):
    subtopic_id: str = Field(..., description="Target subtopic ID / UUID")
    topic_name: Optional[str] = Field("", description="Main chapter or topic name")
    subtopic_name: Optional[str] = Field("", description="Target subtopic name")
    num_questions: Optional[int] = Field(5, ge=1, le=50, description="Number of questions to generate")
    question_type: Optional[str] = Field("mcq", description="Question type: mcq, theory, tof, mtf")
    difficulty_level: Optional[int] = Field(3, ge=1, le=5, description="Difficulty level 1 (Easy) to 5 (Hard)")
    section_label: Optional[str] = Field(None, description="Adaptive test section label (e.g. 'Section A')")
    section_index: Optional[int] = Field(None, description="Adaptive test section index (e.g. 0, 1, 2)")
    session_id: Optional[str] = Field(None, description="Staging session ID; generated automatically if omitted")
    sources: Optional[List[Dict[str, Any]]] = Field(None, description="3-Tier source references")
    model_name: Optional[str] = Field(DEFAULT_GENERATION_MODEL, description="Meta model string")
    api_key: Optional[str] = Field(None, description="Optional Meta API key override")

class SubmitBatchRequest(BaseModel):
    model_name: Optional[str] = Field(DEFAULT_VERIFIER_MODEL, description="Gemini verifier model")
    api_key: Optional[str] = Field(None, description="Optional Gemini API key override")

class ProcessCorrectionsRequest(BaseModel):
    model_name: Optional[str] = Field(DEFAULT_GENERATION_MODEL, description="Meta model string for corrections")
    meta_api_key: Optional[str] = Field(None, description="Optional Meta API key override")

# ==============================================================================
# 1. INITIAL GENERATION TRIGGER
# ==============================================================================

@router.post("/generate")
async def api_generate_questions(payload: GenerateQuestionsRequest):
    """
    Triggers question generation using Meta's Model API with 3-Tier Source caching,
    strict question type blueprints, diagnostic keywords, and automatic staging in Supabase.
    """
    session_id = payload.session_id or f"gen_session_{uuid.uuid4().hex[:10]}"

    try:
        questions = generate_questions(
            subtopic_id=payload.subtopic_id,
            topic_name=payload.topic_name or "",
            subtopic_name=payload.subtopic_name or "",
            direct_sources=payload.sources,
            num_questions=payload.num_questions or 5,
            question_type=payload.question_type or "mcq",
            difficulty_level=payload.difficulty_level or 3,
            section_label=payload.section_label,
            section_index=payload.section_index,
            model_name=payload.model_name or DEFAULT_GENERATION_MODEL,
            api_key=payload.api_key,
            session_id=session_id,
            auto_stage_supabase=True
        )

        return {
            "status": "success",
            "message": f"Successfully generated {len(questions)} question(s) and staged in Supabase.",
            "session_id": session_id,
            "count": len(questions),
            "questions": questions
        }

    except Exception as e:
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=f"Question generation failed: {str(e)}")

# ==============================================================================
# 2. BATCH VERIFICATION STATE MACHINE (FOR CRON TRIGGERS)
# ==============================================================================

@router.post("/submit-batch")
async def api_submit_verification_batch(payload: Optional[SubmitBatchRequest] = None):
    """
    Submits all pending, unverified staged questions to Google GenAI Batch API for 50% cost-saving
    verification. Sets verification_batch_id locks in Supabase and starts polling state.
    """
    model_name = payload.model_name if payload and payload.model_name else DEFAULT_VERIFIER_MODEL
    api_key = payload.api_key if payload else None

    try:
        result = submit_verification_batch(model_name=model_name, api_key=api_key)
        batch_status = result.pop("status", "submitted")
        return {
            "status": "success",
            "batch_status": batch_status,
            **result
        }
    except Exception as e:
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=f"Failed to submit verification batch: {str(e)}")

@router.get("/poll-batches")
async def api_poll_verification_batches(api_key: Optional[str] = Query(None)):
    """
    Polls active verification batches from Google GenAI Batch API.
    Parses completed results, applies the verification verdict, updates question history,
    and flags items needing human review. (Triggered by external cron services).
    """
    try:
        results = poll_and_process_batches(api_key=api_key)
        return {
            "status": "success",
            "processed_batches_count": len(results),
            "batches": results
        }
    except Exception as e:
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=f"Failed to poll verification batches: {str(e)}")

@router.post("/process-corrections")
async def api_process_corrections(payload: Optional[ProcessCorrectionsRequest] = None):
    """
    Finds failed questions (verified=False and needs_human_review=False), injects the verifier's
    critique as strict correction constraints, and triggers Meta's Model API to re-generate fixed versions.
    """
    model_name = payload.model_name if payload and payload.model_name else DEFAULT_GENERATION_MODEL
    meta_api_key = payload.meta_api_key if payload else None

    try:
        corrected = process_corrections(model_name=model_name, meta_api_key=meta_api_key)
        return {
            "status": "success",
            "corrected_count": len(corrected),
            "questions": corrected
        }
    except Exception as e:
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=f"Failed to process corrections: {str(e)}")

# ==============================================================================
# 3. HUMAN REVIEW ENDPOINT (FOR FLUTTERFLOW FRONTEND UI)
# ==============================================================================

@router.get("/manual-review")
async def api_get_manual_review_queue():
    """
    Retrieves all questions from Supabase staged_questions that have failed automated verification
    multiple times (needs_human_review = True), returning the full verification history and remarks
    for human review and approval in the FlutterFlow frontend.
    """
    try:
        client_sb = get_supabase_client()
        res = client_sb.table("staged_questions").select("*").execute()
        rows = res.data or []

        review_queue = []
        for r in rows:
            vdata = r.get("verification_data") or {}
            if vdata.get("needs_human_review") is True:
                review_queue.append({
                    "id": r.get("id"),
                    "session_id": r.get("session_id"),
                    "question_number": r.get("question_number"),
                    "page_number": r.get("page_number"),
                    "verified": r.get("verified"),
                    "verification_data": vdata,
                    "sources": r.get("sources"),
                    "question_data": r.get("question_data"),
                    "created_at": r.get("created_at")
                })

        return {
            "status": "success",
            "count": len(review_queue),
            "questions": review_queue
        }

    except Exception as e:
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=f"Failed to fetch manual review queue: {str(e)}")
