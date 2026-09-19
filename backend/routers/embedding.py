"""
Router for pgvector Textbook Embeddings (Phase 1).
Provides endpoints for:
- Starting asynchronous background embedding jobs for textbooks via OpenAI text-embedding-3-small
- Polling background embedding job status and progress
- Querying chapter textbook chunk status and count
- Clearing/deleting chapter chunks
"""

import os
import time
import uuid
from datetime import datetime
from typing import Dict, Any, Optional
from fastapi import APIRouter, HTTPException, Query, BackgroundTasks
from pydantic import BaseModel, Field

from backend.services.supabase_service import get_supabase_client
from backend.services.textbook_service import (
    embed_and_store_textbook_chunks_supabase,
    DEFAULT_TEXTBOOK_GDRIVE_URL
)
from backend.services.embedding_service import backfill_questions_embeddings_supabase

router = APIRouter(prefix="/api/embedding", tags=["PgVector Embeddings"])

# In-memory background job tracking table: {job_id: {status, progress, stage, chunk_count, ...}}
active_embedding_jobs: Dict[str, Dict[str, Any]] = {}

# Concurrency lock for global question backfill
is_question_backfill_running: bool = False


# =========================================================================
# PYDANTIC SCHEMAS
# =========================================================================

class TextbookEmbedStartRequest(BaseModel):
    chapter_id: str = Field(..., description="UUID of the chapter")
    textbook_url: Optional[str] = Field(None, description="Optional override URL or Google Drive link for the textbook PDF")
    force_reembed: Optional[bool] = Field(False, description="If true, generates new embeddings and safely replaces existing chunks")
    api_key: Optional[str] = Field(None, description="Optional OpenAI API key override")


class QuestionsBackfillStartRequest(BaseModel):
    batch_size: Optional[int] = Field(50, description="Batch size for OpenAI embeddings and row updates")
    api_key: Optional[str] = Field(None, description="Optional OpenAI API key override")


# =========================================================================
# BACKGROUND TASK WORKER
# =========================================================================

def _run_textbook_embedding_job(
    job_id: str,
    chapter_id: str,
    textbook_url: str,
    force_reembed: bool,
    api_key: Optional[str]
):
    def _on_progress(info: Dict[str, Any]):
        if job_id in active_embedding_jobs:
            job = active_embedding_jobs[job_id]
            job.update(info)
            # Normalize progress percentage
            pct = info.get("progress", job.get("progress", 0))
            job["progress_pct"] = pct
            job["progress"] = pct
            if "message" in info:
                msg = info["message"]
                job["status_message"] = msg
                ts = time.strftime("%H:%M:%S")
                job.setdefault("logs", []).append(f"[{ts}] {msg}")
            job["updated_at"] = time.time()

    try:
        ts = time.strftime("%H:%M:%S")
        if job_id in active_embedding_jobs:
            active_embedding_jobs[job_id].setdefault("logs", []).append(f"[{ts}] Ingestion worker spawned. Connecting to Supabase...")

        res = embed_and_store_textbook_chunks_supabase(
            chapter_id=chapter_id,
            textbook_url=textbook_url,
            force_reembed=force_reembed,
            api_key=api_key,
            progress_callback=_on_progress
        )
        if job_id in active_embedding_jobs:
            job = active_embedding_jobs[job_id]
            job["status"] = "completed"
            job["stage"] = "completed"
            job["progress"] = 100
            job["progress_pct"] = 100
            count = res.get("chunk_count", 0)
            job["chunk_count"] = count
            job["chunks_count"] = count
            job["chunks_stored"] = count
            job["result"] = res
            msg = res.get("message", "Completed successfully.")
            job["status_message"] = msg
            job["message"] = msg
            ts = time.strftime("%H:%M:%S")
            job.setdefault("logs", []).append(f"[{ts}] COMPLETE: {msg}")
            job["updated_at"] = time.time()
    except Exception as e:
        print(f"[BG Embedding Job {job_id}] Failed: {e}")
        if job_id in active_embedding_jobs:
            job = active_embedding_jobs[job_id]
            job["status"] = "failed"
            job["stage"] = "failed"
            job["error"] = str(e)
            job["error_message"] = str(e)
            job["status_message"] = f"Job failed: {str(e)}"
            job["message"] = f"Job failed: {str(e)}"
            ts = time.strftime("%H:%M:%S")
            job.setdefault("logs", []).append(f"[{ts}] ERROR: {str(e)}")
            job["updated_at"] = time.time()


def _run_questions_backfill_job(
    job_id: str,
    api_key: Optional[str],
    batch_size: int
):
    global is_question_backfill_running
    is_question_backfill_running = True

    def _on_progress(info: Dict[str, Any]):
        if job_id in active_embedding_jobs:
            job = active_embedding_jobs[job_id]
            job.update(info)
            pct = info.get("progress", job.get("progress", 0))
            job["progress_pct"] = pct
            job["progress"] = pct
            if "message" in info:
                msg = info["message"]
                job["status_message"] = msg
                ts = time.strftime("%H:%M:%S")
                job.setdefault("logs", []).append(f"[{ts}] {msg}")
            job["updated_at"] = time.time()

    try:
        ts = time.strftime("%H:%M:%S")
        if job_id in active_embedding_jobs:
            active_embedding_jobs[job_id].setdefault("logs", []).append(f"[{ts}] Question backfill background worker spawned...")

        res = backfill_questions_embeddings_supabase(
            api_key=api_key,
            batch_size=batch_size,
            progress_callback=_on_progress
        )

        if job_id in active_embedding_jobs:
            job = active_embedding_jobs[job_id]
            job["status"] = "completed"
            job["stage"] = "completed"
            job["progress"] = 100
            job["progress_pct"] = 100
            job["result"] = res
            job["total_processed"] = res.get("total_processed", 0)
            job["processed_count"] = res.get("total_processed", 0)
            job["failed_count"] = res.get("failed_count", 0)
            msg = res.get("message", "Completed successfully.")
            job["status_message"] = msg
            job["message"] = msg
            ts = time.strftime("%H:%M:%S")
            job.setdefault("logs", []).append(f"[{ts}] COMPLETE: {msg}")
            job["updated_at"] = time.time()
    except Exception as e:
        print(f"[BG Question Backfill Job {job_id}] Failed: {e}")
        if job_id in active_embedding_jobs:
            job = active_embedding_jobs[job_id]
            job["status"] = "failed"
            job["stage"] = "failed"
            job["error"] = str(e)
            job["error_message"] = str(e)
            job["status_message"] = f"Job failed: {str(e)}"
            job["message"] = f"Job failed: {str(e)}"
            ts = time.strftime("%H:%M:%S")
            job.setdefault("logs", []).append(f"[{ts}] ERROR: {str(e)}")
            job["updated_at"] = time.time()
    finally:
        is_question_backfill_running = False


# =========================================================================
# ENDPOINTS
# =========================================================================

@router.post("/textbook/start")
async def api_start_textbook_embedding(
    payload: TextbookEmbedStartRequest,
    background_tasks: BackgroundTasks
):
    """
    Kicks off an asynchronous background embedding job for a chapter's textbook.
    Looks up textbook_url from chapters table if not provided in payload.
    """
    clean_chapter_id = payload.chapter_id.strip()
    if not clean_chapter_id:
        raise HTTPException(status_code=400, detail="chapter_id cannot be empty.")

    client = get_supabase_client()
    chapter_name = "Chapter"
    resolved_url = (payload.textbook_url or "").strip()

    # 1. Look up chapter in Supabase
    try:
        ch_res = client.table("chapters").select("*").eq("id", clean_chapter_id).limit(1).execute()
        if ch_res.data:
            ch_data = ch_res.data[0]
            chapter_name = ch_data.get("name", "Chapter")
            if not resolved_url:
                # Read textbook_url from chapter column if present
                resolved_url = ch_data.get("textbook_url") or ""
    except Exception as e:
        print(f"[Embedding Router] Warning reading chapter: {e}")

    if not resolved_url:
        raise HTTPException(
            status_code=400,
            detail=f"Chapter '{chapter_name}' has no textbook_url configured. Please provide a textbook URL or link."
        )

    # 2. Check existing chunks in Supabase
    try:
        existing_res = client.table("textbook_chunks") \
            .select("id", count="exact") \
            .eq("chapter_id", clean_chapter_id) \
            .execute()
        existing_count = existing_res.count if existing_res.count is not None else len(existing_res.data or [])
    except Exception as count_err:
        print(f"[Embedding Router] Warning checking existing chunks: {count_err}")
        existing_count = 0

    if existing_count > 0 and not payload.force_reembed:
        return {
            "status": "already_exists",
            "job_id": None,
            "chapter_id": clean_chapter_id,
            "chapter_name": chapter_name,
            "chunk_count": existing_count,
            "message": f"Textbook chunks already exist for chapter '{chapter_name}' ({existing_count} chunks). Set force_reembed=true to re-process."
        }

    # 3. Create background job
    job_id = f"job_tb_{uuid.uuid4().hex[:12]}"
    active_embedding_jobs[job_id] = {
        "job_id": job_id,
        "chapter_id": clean_chapter_id,
        "chapter_name": chapter_name,
        "textbook_url": resolved_url,
        "status": "in_progress",
        "stage": "starting",
        "progress": 5,
        "inserted_count": 0,
        "total_chunks": 0,
        "error": None,
        "message": f"Starting textbook ingestion for '{chapter_name}'...",
        "created_at": time.time(),
        "updated_at": time.time()
    }

    background_tasks.add_task(
        _run_textbook_embedding_job,
        job_id=job_id,
        chapter_id=clean_chapter_id,
        textbook_url=resolved_url,
        force_reembed=bool(payload.force_reembed),
        api_key=payload.api_key
    )

    return {
        "status": "started",
        "job_id": job_id,
        "chapter_id": clean_chapter_id,
        "chapter_name": chapter_name,
        "textbook_url": resolved_url,
        "message": f"Textbook embedding job started for '{chapter_name}'."
    }


@router.get("/textbook/status/{job_id}")
async def api_get_textbook_embedding_status(job_id: str):
    """
    Returns the real-time status and progress of a background textbook embedding job.
    """
    if job_id not in active_embedding_jobs:
        raise HTTPException(status_code=404, detail=f"Embedding job '{job_id}' not found.")
    return active_embedding_jobs[job_id]


@router.get("/textbook/chapter/{chapter_id}")
async def api_get_chapter_textbook_status(chapter_id: str):
    """
    Returns chapter metadata (including textbook_url) and the count of existing
    textbook chunks currently stored in Supabase pgvector.
    """
    clean_chapter_id = chapter_id.strip()
    client = get_supabase_client()

    chapter_name = "Chapter"
    textbook_url = ""

    try:
        ch_res = client.table("chapters").select("*").eq("id", clean_chapter_id).limit(1).execute()
        if ch_res.data:
            ch_data = ch_res.data[0]
            chapter_name = ch_data.get("name", "Chapter")
            textbook_url = ch_data.get("textbook_url") or ""
    except Exception as e:
        print(f"[Embedding Router] Chapter query error: {e}")

    chunk_count = 0
    try:
        chunks_res = client.table("textbook_chunks") \
            .select("id", count="exact") \
            .eq("chapter_id", clean_chapter_id) \
            .execute()
        chunk_count = chunks_res.count if chunks_res.count is not None else len(chunks_res.data or [])
    except Exception as count_err:
        print(f"[Embedding Router] Chunks count query error: {count_err}")

    return {
        "status": "success",
        "chapter_id": clean_chapter_id,
        "chapter_name": chapter_name,
        "textbook_url": textbook_url,
        "has_chunks": chunk_count > 0,
        "chunk_count": chunk_count,
        "chunks_count": chunk_count,
        "embedding_model": "text-embedding-3-small",
        "embedding_dimensions": 1536
    }


@router.delete("/textbook/chapter/{chapter_id}")
async def api_delete_chapter_textbook_chunks(chapter_id: str):
    """
    Deletes all textbook chunks stored for a chapter in Supabase.
    """
    clean_chapter_id = chapter_id.strip()
    client = get_supabase_client()
    try:
        res = client.table("textbook_chunks").delete().eq("chapter_id", clean_chapter_id).execute()
        deleted_count = len(res.data or [])
        return {
            "status": "success",
            "chapter_id": clean_chapter_id,
            "deleted_count": deleted_count,
            "message": f"Successfully deleted textbook chunks for chapter '{clean_chapter_id}'."
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to delete chunks: {str(e)}")


# =========================================================================
# PHASE 2: QUESTIONS TABLE BACKFILL ENDPOINTS
# =========================================================================

@router.get("/questions/stats")
async def api_get_questions_embedding_stats():
    """
    Returns total count of questions, questions with null embeddings,
    and questions with embeddings populated.
    """
    client = get_supabase_client()
    try:
        total_res = client.table("questions").select("id", count="exact").execute()
        total_count = total_res.count if total_res.count is not None else len(total_res.data or [])

        null_res = client.table("questions").select("id", count="exact").is_("embedding", "null").execute()
        null_count = null_res.count if null_res.count is not None else len(null_res.data or [])

        embedded_count = max(0, total_count - null_count)
        return {
            "status": "success",
            "total_questions": total_count,
            "null_embedding_count": null_count,
            "embedded_count": embedded_count,
            "is_backfill_running": is_question_backfill_running,
            "embedding_model": "text-embedding-3-small",
            "embedding_dimensions": 1536
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to fetch questions stats: {str(e)}")


@router.post("/questions/backfill/start")
async def api_start_questions_backfill(
    payload: QuestionsBackfillStartRequest,
    background_tasks: BackgroundTasks
):
    """
    Starts an asynchronous background job to backfill vector embeddings for all questions
    where embedding IS NULL using OpenAI text-embedding-3-small.
    Enforces concurrency lock to prevent duplicate concurrent runs.
    """
    global is_question_backfill_running
    if is_question_backfill_running:
        raise HTTPException(
            status_code=409,
            detail="Question embedding backfill is already running. Please wait for the current job to finish."
        )

    client = get_supabase_client()
    try:
        null_res = client.table("questions").select("id", count="exact").is_("embedding", "null").execute()
        null_count = null_res.count if null_res.count is not None else len(null_res.data or [])
    except Exception as count_err:
        print(f"[Question Backfill Router] Warning checking null embeddings: {count_err}")
        null_count = 0

    if null_count == 0:
        return {
            "status": "already_completed",
            "job_id": None,
            "null_count": 0,
            "message": "All questions in Supabase already have embeddings. Nothing to backfill."
        }

    job_id = f"job_q_{uuid.uuid4().hex[:12]}"
    active_embedding_jobs[job_id] = {
        "job_id": job_id,
        "job_type": "questions_backfill",
        "status": "in_progress",
        "stage": "starting",
        "progress": 5,
        "progress_pct": 5,
        "total_questions": null_count,
        "processed_count": 0,
        "failed_count": 0,
        "error": None,
        "status_message": f"Starting backfill for {null_count} questions...",
        "message": f"Starting backfill for {null_count} questions...",
        "logs": [f"[{time.strftime('%H:%M:%S')}] Initialized question embedding backfill for {null_count} questions."],
        "created_at": time.time(),
        "updated_at": time.time()
    }

    background_tasks.add_task(
        _run_questions_backfill_job,
        job_id=job_id,
        api_key=payload.api_key,
        batch_size=payload.batch_size or 50
    )

    return {
        "status": "started",
        "job_id": job_id,
        "total_to_process": null_count,
        "message": f"Question backfill job started in background for {null_count} questions."
    }


@router.get("/questions/backfill/status/{job_id}")
async def api_get_questions_backfill_status(job_id: str):
    """
    Returns the real-time progress and logs of a question backfill background job.
    """
    if job_id not in active_embedding_jobs:
        raise HTTPException(status_code=404, detail=f"Embedding job '{job_id}' not found.")
    return active_embedding_jobs[job_id]

