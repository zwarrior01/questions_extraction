"""
Published worked solutions for the "Check solution" page (frontend/solution/), from the database:

- GET /api/solutions/{key}.json      key = the question's DB id (uuid), its source key, or the spec's short id

Read-only and published solutions only (row-level security on question_solutions), so no login is needed, like the notes.
A 404 means there is no published solution: the app keeps showing questions.explanation.
"""

from fastapi import APIRouter, HTTPException

from backend.services import solutions_store

router = APIRouter(prefix="/api/solutions", tags=["Worked solutions"])


@router.get("/{key}.json")
def get_solution(key: str):
    if not (3 <= len(key) <= 80) or not all(c.isalnum() or c in "-_" for c in key):
        raise HTTPException(status_code=400, detail="Bad solution key")
    try:
        s = solutions_store.published_solution(key)
    except Exception as e:   # e.g. the table is not created yet: behave as "no solution", the app falls back
        print(f"solutions: lookup failed for {key}: {e}")
        s = None
    if not s:
        raise HTTPException(status_code=404, detail="No published solution for this question")
    return s
