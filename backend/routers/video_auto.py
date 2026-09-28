"""
Automatic video ingestion (transcript -> topic/subtopic segments -> review queue).

- POST /api/video-auto/jobs            {"chapter_id", "urls": [...], "reprocess": false}
- GET  /api/video-auto/jobs?chapter_id  job list with stage / progress / result summary
- POST /api/video-auto/jobs/{id}/retry  resume a failed or interrupted job
- POST /api/video-auto/jobs/clear       drop finished jobs from the list
- GET  /api/video-auto/check?url&chapter_id  review-queue state of one video
"""

from typing import List, Optional

from fastapi import APIRouter, HTTPException, Query
from pydantic import BaseModel, Field

from backend.services import video_auto_jobs as jobs

router = APIRouter(prefix="/api/video-auto", tags=["Video Auto-Ingest"])


class EnqueueRequest(BaseModel):
    chapter_id: str
    urls: List[str] = Field(default_factory=list)
    reprocess: bool = False
    model: Optional[str] = None


@router.post("/jobs")
async def enqueue(payload: EnqueueRequest):
    urls = [u for u in payload.urls if u and u.strip()]
    if not payload.chapter_id or not urls:
        raise HTTPException(status_code=400, detail="chapter_id and at least one YouTube URL are required.")
    if len(urls) > 50:
        raise HTTPException(status_code=400, detail="At most 50 videos per request.")
    return {"status": "success", "jobs": jobs.enqueue(payload.chapter_id, urls, payload.reprocess, payload.model)}


@router.get("/jobs")
async def list_jobs(chapter_id: Optional[str] = Query(None)):
    listed = jobs.list_jobs(chapter_id)
    for j in listed:
        if j.get("status") == "done":  # staged earlier: show what the reviewer has done with it since
            try:
                j["review"] = jobs.existing_state(j["url"], j["chapter_id"])
            except Exception:
                pass
    return {"status": "success", "jobs": listed}


@router.post("/jobs/{job_id}/retry")
async def retry(job_id: str):
    try:
        return {"status": "success", "job": jobs.retry(job_id)}
    except KeyError:
        raise HTTPException(status_code=404, detail="Job not found.")


@router.post("/jobs/clear")
async def clear():
    return {"status": "success", "removed": jobs.clear_finished()}


@router.get("/check")
async def check(url: str = Query(...), chapter_id: str = Query(...)):
    try:
        return {"status": "success", "counts": jobs.existing_state(url, chapter_id)}
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))
