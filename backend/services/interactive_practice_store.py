"""Small REST store for supplied interactive questions. No LLM calls or question solving."""
import json
import os
import urllib.error
import urllib.parse
import urllib.request
from uuid import UUID

TABLE = 'interactive_practice_questions'


class PracticeStoreUnavailable(RuntimeError):
    pass


def request(table, *, params=None, body=None, service=False, prefer=None):
    # All callers choose fixed educational tables. Never a SQL/RPC execution endpoint.
    allowed = {TABLE, 'chapters', 'topics', 'subtopics', 'textbook_chunks'}
    if table not in allowed:
        raise ValueError('Unsupported practice-store table')
    url = os.getenv('SUPABASE_URL', '').rstrip('/')
    key = os.getenv('SUPABASE_SERVICE_ROLE_KEY' if service else 'SUPABASE_ANON_KEY', '')
    if not url or not key:
        raise PracticeStoreUnavailable('Supabase credentials are not configured on this server')
    query = urllib.parse.urlencode(params or {})
    headers = {'apikey': key, 'Authorization': 'Bearer ' + key, 'Accept': 'application/json'}
    if prefer:
        headers['Prefer'] = prefer
    if body is not None:
        if not service:
            raise ValueError('Practice writes require the server service role')
        headers['Content-Type'] = 'application/json'
    req = urllib.request.Request(
        url + '/rest/v1/' + table + ('?' + query if query else ''),
        headers=headers, data=None if body is None else json.dumps(body).encode(),
        method='GET' if body is None else 'POST',
    )
    try:
        with urllib.request.urlopen(req, timeout=30) as response:
            return json.loads(response.read() or b'[]')
    except urllib.error.HTTPError as error:
        if error.code == 404 and table == TABLE:
            raise PracticeStoreUnavailable(
                'Practice table is not installed. Apply backend/migrations/'
                '20261010_interactive_practice_questions.sql, then run the practice importer.'
            ) from None
        raise PracticeStoreUnavailable(f'Practice database request failed (HTTP {error.code})') from None
    except (urllib.error.URLError, TimeoutError):
        raise PracticeStoreUnavailable('Practice database connection is unavailable') from None


def rows(table, columns, *, filters=None, service=False):
    result = []
    while True:
        page = request(table, params={
            'select': columns, 'order': 'id.asc', 'limit': 500, 'offset': len(result),
            **(filters or {}),
        }, service=service)
        if not isinstance(page, list):
            raise PracticeStoreUnavailable('Unexpected practice database response')
        result.extend(page)
        if len(page) < 500:
            return result


def questions(chapter_id, subtopic_id=None, *, preview=False):
    chapter_id = str(UUID(str(chapter_id)))
    filters = {'chapter_id': 'eq.' + chapter_id, 'status': 'in.(in_review,approved)' if preview else 'eq.approved'}
    if subtopic_id is not None:
        filters['subtopic_id'] = 'eq.' + str(UUID(str(subtopic_id)))
    result = rows(TABLE, 'id,chapter_id,subtopic_id,blueprint_id,blueprint_version,case_id,variant_id,seed,title,kind,alignment,schema_version,status,payload,content_hash', filters=filters, service=preview)
    chapter_topics = rows('topics', 'id', filters={'chapter_id': 'eq.' + chapter_id})
    ids = ','.join(t['id'] for t in chapter_topics)
    labels = rows('subtopics', 'id,name', filters={'topic_id': 'in.(' + ids + ')'}) if ids else []
    # Keep the chapter's complete filter list when one skill is selected.
    available = rows(TABLE, 'subtopic_id', filters={k: v for k, v in filters.items() if k != 'subtopic_id'}, service=preview) if subtopic_id else result
    used = {r['subtopic_id'] for r in available}
    return {
        'schema': 'qx-interactive-practice/v1', 'chapter_id': chapter_id,
        'source': 'database', 'preview': preview, 'count': len(result), 'questions': result,
        'subtopics': [s for s in labels if s['id'] in used],
    }
