"""
Review of topic/subtopic proposals from the textbook-first pipeline (page: /review/subtopics.html).

- GET  /api/taxonomy/proposals                  -> proposals per book section, with current subtopics and decisions
- POST /api/taxonomy/decide                     -> {"chapter_id", "section", "name", "approve": bool, "new_name"?}
- POST /api/taxonomy/ensure-default-subtopics   -> every topic without a subtopic gets one named like the topic

These write to the live topics/subtopics tables, so they only answer requests from this machine.
"""

from fastapi import APIRouter, HTTPException, Request
from pydantic import BaseModel

from backend.services import taxonomy_service

router = APIRouter(prefix="/api/taxonomy", tags=["Taxonomy review"])


def _local_only(request: Request):
    if (request.client.host if request.client else "") not in ("127.0.0.1", "::1", "localhost"):
        raise HTTPException(status_code=403, detail="Local review only")


class Decision(BaseModel):
    chapter_id: str
    section: str
    name: str
    approve: bool
    new_name: str = ""


@router.get("/proposals")
def get_proposals(request: Request):
    _local_only(request)
    return {"sections": taxonomy_service.proposals()}


@router.post("/decide")
def post_decision(payload: Decision, request: Request):
    _local_only(request)
    try:
        return taxonomy_service.decide(payload.chapter_id, payload.section, payload.name, payload.approve, payload.new_name)
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))


@router.post("/ensure-default-subtopics")
def post_ensure_defaults(request: Request):
    _local_only(request)
    return {"added": taxonomy_service.ensure_default_subtopics()}
