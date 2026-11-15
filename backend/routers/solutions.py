"""
Published solutions for the solution pages (frontend/solution/), from the database:

- GET /api/solutions/{key}.json            the worked solution, for the "Check solution" page of assignment results
- GET /api/solutions/wordless/{key}.json   the wordless solution of a numerical, for practice (solution/wordless.html)

key = the question's DB id (uuid), its source key, or the spec's short id.
Read-only and published solutions only (row-level security on question_solutions), so no login is needed, like the notes.
A 404 means there is no published solution of that kind: the app keeps showing questions.explanation.
"""

from fastapi import APIRouter, HTTPException

from backend.services import solutions_store

router = APIRouter(prefix="/api/solutions", tags=["Solutions"])


def _published(key: str, kind: str):
    if not (3 <= len(key) <= 80) or not all(c.isalnum() or c in "-_" for c in key):
        raise HTTPException(status_code=400, detail="Bad solution key")
    try:
        s = solutions_store.published_solution(key, kind)
    except Exception as e:   # e.g. the table or column is not created yet: behave as "no solution", the app falls back
        print(f"solutions: {kind} lookup failed for {key}: {e}")
        s = None
    if not s:
        raise HTTPException(status_code=404, detail=f"No published {kind} solution for this question")
    return s


@router.get("/wordless/{key}.json")
def get_wordless_solution(key: str):
    return _published(key, "wordless")


@router.get("/{key}.json")
def get_solution(key: str):
    return _published(key, "worked")
