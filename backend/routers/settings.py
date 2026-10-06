"""
Model settings: which model runs each task.

- GET  /api/settings/models         -> catalog + effective model per task
- PUT  /api/settings/models         -> {"tasks": {"generation": {"model": "...", "fallback": "..."}},
                                        "fallback_mode": "realtime" | "batch"}
- POST /api/settings/models/reset   -> back to built-in defaults
"""

from typing import Dict, Optional

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field

from backend.services import model_registry

router = APIRouter(prefix="/api/settings", tags=["Settings"])


class ModelSettingsUpdate(BaseModel):
    tasks: Dict[str, Dict[str, str]] = Field(default_factory=dict)
    fallback_mode: Optional[str] = None   # "realtime" (default) | "batch" (OpenAI Batch API, half price, slow)


@router.get("/models")
def get_model_settings():
    return model_registry.get_settings()


@router.put("/models")
def put_model_settings(payload: ModelSettingsUpdate):
    try:
        if payload.fallback_mode:
            model_registry.set_fallback_mode(payload.fallback_mode)
        return model_registry.update_settings(payload.tasks)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.post("/models/reset")
def reset_model_settings():
    return model_registry.reset_settings()


# ---------------------------------------------------------------------------
# Overview (home dashboard): pipeline counts + recent token spend. Every part is
# best-effort so the home page renders even when Supabase is unreachable.
# ---------------------------------------------------------------------------

overview_router = APIRouter(prefix="/api", tags=["Overview"])


def _count(query) -> int:
    return int(query.execute().count or 0)


@overview_router.get("/overview")
def get_overview():
    from datetime import datetime, timedelta

    pipeline = {"staged": None, "pending": None, "failed": None, "needs_review": None,
                "verified": None, "production": None}
    try:
        from backend.services.supabase_service import get_supabase_client
        sb = get_supabase_client()
        staged = lambda: sb.table("staged_questions").select("id", count="exact", head=True)  # noqa: E731
        pipeline["staged"] = _count(staged())
        pipeline["pending"] = _count(staged().is_("verified", "null"))
        pipeline["failed"] = _count(staged().eq("verified", False))
        pipeline["verified"] = _count(staged().eq("verified", True))
        pipeline["needs_review"] = _count(staged().eq("verification_data->>needs_human_review", "true"))
        pipeline["production"] = _count(sb.table("questions").select("id", count="exact", head=True))
        pipeline_error = None
    except Exception as e:
        pipeline_error = str(e)[:200]

    tokens = {"days": 7, "prompt": 0, "output": 0, "calls": 0, "by_action": {}}
    try:
        from backend.database import get_all_token_usage_from_db
        since = datetime.utcnow() - timedelta(days=7)
        for r in get_all_token_usage_from_db():
            try:
                ts = datetime.fromisoformat(str(r.get("timestamp", "")).replace("Z", "")[:19])
            except ValueError:
                continue
            if ts < since:
                continue
            p, o = int(r.get("prompt_tokens") or 0), int(r.get("output_tokens") or 0)
            tokens["prompt"] += p
            tokens["output"] += o
            tokens["calls"] += 1
            action = str(r.get("action") or "Other").split(" (")[0]
            tokens["by_action"][action] = tokens["by_action"].get(action, 0) + p + o
    except Exception:
        pass

    return {"pipeline": pipeline, "pipeline_error": pipeline_error, "tokens": tokens,
            "models": model_registry.get_settings()["tasks"]}
