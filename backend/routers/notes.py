"""
Published study notes from the database, at the same paths the notes page used for files:

- GET /api/notes/chapters/{chapter_id}/manifest.json
- GET /api/notes/chapters/{chapter_id}/{section}.note.json
- GET /api/notes/chapters/{chapter_id}/verify/{section}.verify.json

Read-only and published notes only (row-level security on chapter_notes), so no login is needed.
"""

from fastapi import APIRouter, HTTPException

from backend.services import notes_store

router = APIRouter(prefix="/api/notes/chapters", tags=["Study notes"])


@router.get("/{chapter_id}/manifest.json")
def get_manifest(chapter_id: str):
    m = notes_store.published_manifest(chapter_id)
    if not m:
        raise HTTPException(status_code=404, detail="No published notes for this chapter")
    return m


@router.get("/{chapter_id}/verify/{section}.verify.json")
def get_verification(chapter_id: str, section: str):
    v = notes_store.published_verification(chapter_id, section)
    if not v:
        raise HTTPException(status_code=404, detail="No verification stored for this topic")
    return v


@router.get("/{chapter_id}/{section}.note.json")
def get_note(chapter_id: str, section: str):
    n = notes_store.published_note(chapter_id, section)
    if not n:
        raise HTTPException(status_code=404, detail="No published note for this topic")
    return n
