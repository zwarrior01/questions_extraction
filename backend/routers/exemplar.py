"""
Chapter sources & NCERT Exemplar import endpoints.

- GET  /api/chapters/{chapter_id}/sources   -> which textbook/exemplar links a chapter has
- POST /api/exemplar/import                 -> background exemplar import job
- GET  /api/exemplar/status/{job_id}        -> job progress/result
"""

import threading
import time
import uuid
from typing import Any, Dict, Optional

from fastapi import APIRouter, BackgroundTasks, HTTPException
from pydantic import BaseModel, Field

from backend.services.chapter_sources import chapter_sources_status, set_exemplar_answers
from backend.services.exemplar_service import import_chapter_exemplar

router = APIRouter(tags=["Chapter Sources & NCERT Exemplar"])

_jobs: Dict[str, Dict[str, Any]] = {}
_jobs_lock = threading.Lock()
_running_chapters: set = set()


class ExemplarImportRequest(BaseModel):
    chapter_id: str = Field(..., description="Chapter UUID (exemplar links are read from the chapters table)")
    replace_existing: bool = Field(False, description="Delete this chapter's previously staged exemplar questions first")
    enrich: bool = Field(True, description="Write explanations, difficulty, keywords and subtopic links with the Meta model")
    convert_subjective: bool = Field(True, description="Convert numericals / long answers into mcq, theory, tof or mtf items")
    gemini_model: Optional[str] = Field(None, description="Gemini model for PDF reading (default EXEMPLAR_MODEL)")
    gemini_api_key: Optional[str] = None
    meta_model: Optional[str] = None
    meta_api_key: Optional[str] = None


class ExemplarAnswersRequest(BaseModel):
    url: str = Field("", description="Answers PDF link (Drive share link or URL)")
    same_as_questions: bool = Field(False, description="The questions PDF prints the answers too: use it for both")


def _update_job(job_id: str, **fields: Any) -> None:
    with _jobs_lock:
        job = _jobs.get(job_id)
        if not job:
            return
        msg = fields.get("message")
        if msg:
            job["logs"].append(f"[{time.strftime('%H:%M:%S')}] {msg}")
            job["logs"] = job["logs"][-60:]
        job.update(fields)
        job["updated_at"] = time.time()


def _run_import(job_id: str, payload: ExemplarImportRequest) -> None:
    try:
        result = import_chapter_exemplar(
            chapter_id=payload.chapter_id,
            replace_existing=payload.replace_existing,
            enrich=payload.enrich,
            convert_subjective=payload.convert_subjective,
            gemini_model=payload.gemini_model,
            gemini_api_key=payload.gemini_api_key,
            meta_model=payload.meta_model,
            meta_api_key=payload.meta_api_key,
            progress=lambda info: _update_job(job_id, **info),
        )
        _update_job(job_id, status="completed", progress=100, result=result, message=result.get("message"))
    except Exception as e:
        import traceback
        traceback.print_exc()
        _update_job(job_id, status="failed", error=str(e), message=f"Import failed: {e}")
    finally:
        _running_chapters.discard(payload.chapter_id)


@router.get("/api/chapters/{chapter_id}/sources")
async def api_chapter_sources(chapter_id: str):
    try:
        return {"status": "success", **chapter_sources_status(chapter_id)}
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to read chapter sources: {e}")


@router.put("/api/chapters/{chapter_id}/exemplar-answers")
async def api_set_exemplar_answers(chapter_id: str, payload: ExemplarAnswersRequest):
    try:
        return {"status": "success", **set_exemplar_answers(chapter_id, payload.url, payload.same_as_questions)}
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to save the answers link: {e}")


@router.post("/api/exemplar/import")
async def api_start_exemplar_import(payload: ExemplarImportRequest, background_tasks: BackgroundTasks):
    if payload.chapter_id in _running_chapters:
        raise HTTPException(status_code=409, detail="An exemplar import for this chapter is already running.")
    job_id = f"exm_{uuid.uuid4().hex[:10]}"
    with _jobs_lock:
        _jobs[job_id] = {
            "job_id": job_id, "chapter_id": payload.chapter_id, "status": "running", "progress": 0,
            "message": "Queued...", "logs": [], "result": None, "error": None,
            "created_at": time.time(), "updated_at": time.time(),
        }
    _running_chapters.add(payload.chapter_id)
    background_tasks.add_task(_run_import, job_id, payload)
    return {"status": "processing", "job_id": job_id}


@router.get("/api/exemplar/status/{job_id}")
async def api_exemplar_status(job_id: str):
    with _jobs_lock:
        job = _jobs.get(job_id)
        if not job:
            raise HTTPException(status_code=404, detail="Job not found (the server may have restarted).")
        return dict(job)
