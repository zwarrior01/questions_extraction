"""
Queue for automatic video ingestion: many YouTube URLs for one chapter, processed one after another
in a background worker. Job state is kept in a small JSON file so a server reload does not lose it;
a job interrupted mid-run can be retried and resumes from the per-video describe cache.
"""

import json
import os
import threading
import time
import uuid
from typing import Any, Dict, List, Optional

_STATE_PATH = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "cache", "video_auto_jobs.json")
_lock = threading.RLock()
_jobs: Dict[str, Dict[str, Any]] = {}
_worker: Optional[threading.Thread] = None


def _save() -> None:
    os.makedirs(os.path.dirname(_STATE_PATH), exist_ok=True)
    tmp = _STATE_PATH + ".tmp"
    with open(tmp, "w", encoding="utf-8") as fh:
        json.dump(_jobs, fh, ensure_ascii=False, default=str)
    os.replace(tmp, _STATE_PATH)


def _load() -> None:
    try:
        with open(_STATE_PATH, "r", encoding="utf-8") as fh:
            data = json.load(fh)
    except (FileNotFoundError, json.JSONDecodeError):
        data = {}
    for j in data.values():  # the process that ran them is gone
        if j.get("status") in ("queued", "running"):
            j["status"], j["error"] = "interrupted", "Server restarted; press Retry to resume (finished parts are reused)."
    _jobs.update(data)


_load()


def _update(job_id: str, **fields) -> None:
    with _lock:
        _jobs[job_id].update(fields, updated_at=time.time())
        _save()


def existing_state(youtube_url: str, chapter_id: str) -> Dict[str, int]:
    """Review-queue counts for this video in this chapter (pending / approved / ...)."""
    from backend.services.supabase_service import get_supabase_client
    from backend.services.youtube_service import extract_video_id
    sb = get_supabase_client()
    vr = sb.table("video_resources").select("id").eq("youtube_video_id", extract_video_id(youtube_url)).limit(1).execute().data
    counts = {"pending": 0, "approved": 0, "merged": 0, "rejected": 0, "segments": 0}
    if not vr:
        return counts
    for r in sb.table("subtopic_match_candidates").select("status").eq("source_video_id", vr[0]["id"]) \
            .eq("chapter_id", chapter_id).execute().data or []:
        if r.get("status") in counts:
            counts[r["status"]] += 1
    counts["segments"] = sb.table("video_subtopic_segments").select("id", count="exact", head=True) \
        .eq("video_id", vr[0]["id"]).execute().count or 0
    return counts


def enqueue(chapter_id: str, urls: List[str], reprocess: bool = False, model: Optional[str] = None) -> List[Dict[str, Any]]:
    from backend.services.youtube_service import extract_video_id
    created = []
    with _lock:
        for raw in urls:
            url = (raw or "").strip()
            if not url:
                continue
            try:
                vid = extract_video_id(url)
            except Exception:
                created.append({"url": url, "status": "failed", "error": "Not a YouTube link or id."})
                continue
            if any(j["video_id"] == vid and j["chapter_id"] == chapter_id and j["status"] in ("queued", "running")
                   for j in _jobs.values()):
                created.append({"url": url, "video_id": vid, "status": "skipped", "error": "Already queued."})
                continue
            job = {"id": uuid.uuid4().hex[:12], "url": url, "video_id": vid, "chapter_id": chapter_id,
                   "reprocess": bool(reprocess), "model": model, "status": "queued", "stage": "queued",
                   "progress": 0.0, "created_at": time.time(), "updated_at": time.time()}
            _jobs[job["id"]] = job
            created.append(job)
        _save()
    _ensure_worker()
    return created


def retry(job_id: str) -> Dict[str, Any]:
    with _lock:
        job = _jobs.get(job_id)
        if not job:
            raise KeyError(job_id)
        if job["status"] in ("queued", "running"):
            return job
        job.update(status="queued", stage="queued", progress=0.0, error=None)
        _save()
    _ensure_worker()
    return job


def list_jobs(chapter_id: Optional[str] = None) -> List[Dict[str, Any]]:
    with _lock:
        jobs = [dict(j) for j in _jobs.values() if not chapter_id or j["chapter_id"] == chapter_id]
    return sorted(jobs, key=lambda j: j.get("created_at", 0), reverse=True)


def clear_finished() -> int:
    with _lock:
        drop = [k for k, j in _jobs.items() if j["status"] in ("done", "failed", "skipped")]
        for k in drop:
            _jobs.pop(k)
        _save()
    return len(drop)


def _ensure_worker() -> None:
    global _worker
    with _lock:
        if _worker and _worker.is_alive():
            return
        _worker = threading.Thread(target=_work, name="video-auto-ingest", daemon=True)
        _worker.start()


def _work() -> None:
    from backend.services import video_auto_ingest as vai
    index_cache: Dict[str, Any] = {}
    while True:
        with _lock:
            nxt = next((j for j in sorted(_jobs.values(), key=lambda j: j["created_at"]) if j["status"] == "queued"), None)
            if not nxt:
                return
            nxt.update(status="running", stage="checking", error=None)
            _save()
        jid = nxt["id"]
        try:
            state = existing_state(nxt["url"], nxt["chapter_id"])
            if state["pending"]:
                _update(jid, status="skipped", stage="skipped",
                        error=f"{state['pending']} item(s) of this video are already waiting in the review queue.")
                continue
            if (state["approved"] or state["merged"] or state["segments"]) and not nxt.get("reprocess"):
                _update(jid, status="skipped", stage="skipped",
                        error="Already ingested (approved segments exist). Tick 'reprocess' to run it again.")
                continue
            if nxt["chapter_id"] not in index_cache:
                index_cache[nxt["chapter_id"]] = vai.load_chapter_index(nxt["chapter_id"])

            def progress(stage: str, frac: float, _jid=jid) -> None:
                _update(_jid, stage=stage, progress=round(float(frac), 3))

            result = vai.run_video(nxt["url"], nxt["chapter_id"], model=nxt.get("model"), progress=progress,
                                   chapter_index=index_cache[nxt["chapter_id"]])
            _update(jid, stage="staging")
            staged = vai.stage_result(result)
            _update(jid, status="done", stage="ready for review", progress=1.0,
                    staged_count=staged.get("staged_count"), stats=result["stats"],
                    rows=[{"topic": r["topic_name"], "new_topic": r["is_new_topic"], "ranges": r["ranges"],
                           "segments": len(r["segments"])} for r in result["rows"]],
                    proposals=result["proposals"])
        except Exception as e:
            _update(jid, status="failed", stage="failed", error=str(e)[:400])
