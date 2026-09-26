"""
Model settings: which model runs each task.

- GET  /api/settings/models         -> catalog + effective model per task
- PUT  /api/settings/models         -> {"tasks": {"generation": {"model": "...", "fallback": "..."}}}
- POST /api/settings/models/reset   -> back to built-in defaults
"""

from typing import Dict

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field

from backend.services import model_registry

router = APIRouter(prefix="/api/settings", tags=["Settings"])


class ModelSettingsUpdate(BaseModel):
    tasks: Dict[str, Dict[str, str]] = Field(default_factory=dict)


@router.get("/models")
async def get_model_settings():
    return model_registry.get_settings()


@router.put("/models")
async def put_model_settings(payload: ModelSettingsUpdate):
    try:
        return model_registry.update_settings(payload.tasks)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.post("/models/reset")
async def reset_model_settings():
    return model_registry.reset_settings()
