"""
A question with its live figure, for the figure page (frontend/solution/figure.html) and the app:

- GET /api/solutions/figures/{question_id}.json   (under /api/solutions/ so the public notes host already serves it)
      {id, question_text, question_type, options, figure_spec, media_url}

figure_spec ({fig, params, caption?}, migration 20261028_question_figure_spec.sql) is drawn on the page by the notes'
figure library; media_url is the PNG of the same figure, for screens that cannot run it. The key is never sent.
Read-only, no login, like the solutions.
"""

import re

from fastapi import APIRouter, HTTPException

from backend.services import notes_store

router = APIRouter(prefix="/api/solutions/figures", tags=["Question figures"])

UUID = re.compile(r"^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$", re.I)
COLS = "id,question_text,question_type,question_data,media_url"


@router.get("/{question_id}.json")
def get_question_figure(question_id: str):
    if not UUID.match(question_id):
        raise HTTPException(status_code=400, detail="Bad question id")
    sb = notes_store._service_client()
    try:
        rows = sb.table("questions").select(COLS + ",figure_spec").eq("id", question_id).limit(1).execute().data
    except Exception as e:   # the column is not added yet: the question still shows, with its picture
        print(f"solutions/figures: figure_spec unavailable ({e}); falling back to media_url")
        rows = sb.table("questions").select(COLS).eq("id", question_id).limit(1).execute().data
    if not rows:
        raise HTTPException(status_code=404, detail="No such question")
    q = rows[0]
    qd = q.get("question_data") or {}
    return {"id": q["id"], "question_text": q.get("question_text") or "", "question_type": q.get("question_type"),
            "options": qd.get("options") or [], "figure_spec": q.get("figure_spec"), "media_url": q.get("media_url")}
