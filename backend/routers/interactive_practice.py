"""Approved practice is public. In-review content is opt-in, loopback-only owner preview."""
import os
from uuid import UUID
from fastapi import APIRouter, HTTPException, Request
from backend.services import interactive_practice_store as store

router = APIRouter(prefix='/api/interactive-practice', tags=['Interactive practice'])
LOCAL = {'localhost', '127.0.0.1', '::1'}


def allow_preview(request):
    enabled = getattr(request.app.state, 'practice_preview', False) or os.getenv('QX_PRACTICE_PREVIEW') == '1'
    if not enabled or not request.client or request.client.host not in LOCAL or request.url.hostname not in LOCAL:
        return False
    # CORS headers and forwarded headers never grant access to the service-role read.
    origin = request.headers.get('origin')
    if origin and origin != f'{request.url.scheme}://{request.headers.get("host", "")}':
        return False
    return True


@router.get('/chapters/{chapter_id}/questions')
def chapter_questions(request: Request, chapter_id: UUID, subtopic_id: UUID | None = None, preview: bool = False):
    if preview and not allow_preview(request):
        raise HTTPException(status_code=403, detail='In-review questions require the local owner preview')
    try:
        return store.questions(str(chapter_id), str(subtopic_id) if subtopic_id else None, preview=preview)
    except store.PracticeStoreUnavailable as error:
        raise HTTPException(status_code=503, detail=str(error)) from None
