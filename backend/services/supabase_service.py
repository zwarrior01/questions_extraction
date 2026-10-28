import os
import threading
from supabase import create_client, Client
from typing import List, Dict, Any, Optional
import uuid
from dotenv import load_dotenv

# Load env variables
env_path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), ".env")
load_dotenv(env_path)

_clients: Dict[tuple, Client] = {}
_clients_lock = threading.Lock()


def get_supabase_client(fresh: bool = False) -> Client:
    """The shared Supabase client. Creating one costs seconds (connection set-up: 3-7 s plus ~3.5 s for its first
    query, measured 2026-10-05) while queries on a live client take ~0.07 s, so every caller reuses one client per
    URL/key. fresh=True returns a new, unshared client (for code that must change auth or headers on it)."""
    url: str = os.getenv("SUPABASE_URL", "")
    # The pipeline writes question tables, which public (anon) clients may not write once
    # SadhanaPath migration 20261020090000 is applied: it needs the server key.
    key: str = os.getenv("SUPABASE_SERVICE_ROLE_KEY", "") or os.getenv("SUPABASE_ANON_KEY", "")

    if not url or not key or url == "YOUR_SUPABASE_URL_HERE":
        raise Exception("Supabase credentials not configured in .env")

    if fresh:
        return create_client(url, key)
    client = _clients.get((url, key))
    if client is None:
        with _clients_lock:   # one creation even when several requests arrive at once
            client = _clients.get((url, key))
            if client is None:
                client = _clients[(url, key)] = create_client(url, key)
    return client

def get_boards() -> List[Dict[str, Any]]:
    client = get_supabase_client()
    res = client.table("boards").select("*").execute()
    return res.data

def get_classes() -> List[Dict[str, Any]]:
    client = get_supabase_client()
    res = client.table("classes").select("*").execute()
    return res.data

def get_subjects(board_id: Optional[str] = None, class_id: Optional[str] = None) -> List[Dict[str, Any]]:
    client = get_supabase_client()
    query = client.table("subjects").select("*")
    if board_id:
        query = query.eq("board_id", board_id)
    if class_id:
        query = query.eq("class_id", class_id)
    res = query.execute()
    return res.data

def get_chapters(subject_id: str) -> List[Dict[str, Any]]:
    client = get_supabase_client()
    res = client.table("chapters").select("*").eq("subject_id", subject_id).order("sequence_order").execute()
    return res.data

def get_topics(chapter_id: str) -> List[Dict[str, Any]]:
    client = get_supabase_client()
    res = client.table("topics").select("id, name, chapter_id").eq("chapter_id", chapter_id).execute()
    return res.data

def get_subtopics(topic_id: str) -> List[Dict[str, Any]]:
    client = get_supabase_client()
    res = client.table("subtopics").select("id, name, topic_id").eq("topic_id", topic_id).execute()
    return res.data

def upload_figure(file_path: str) -> str:
    """Upload a local image file to Supabase Storage and return its public URL."""
    client = get_supabase_client()
    bucket_name = os.getenv("SUPABASE_STORAGE_BUCKET", "question-media")
    
    if not os.path.exists(file_path):
        return None
        
    filename = os.path.basename(file_path)
    # Give it a unique name to avoid collisions
    unique_filename = f"{uuid.uuid4().hex}_{filename}"
    
    with open(file_path, "rb") as f:
        file_bytes = f.read()
    
    try:
        res = client.storage.from_(bucket_name).upload(
            path=unique_filename,
            file=file_bytes,
            file_options={"content-type": "image/jpeg"} 
        )
    except Exception as e:
        print(f"Error uploading to Supabase: {e}")
        return None
        
    # Get public URL
    public_url = client.storage.from_(bucket_name).get_public_url(unique_filename)
    return public_url

def add_extra_escapes(val: Any) -> Any:
    """Recursively replaces single backslashes with double backslashes to support frontend math renderers."""
    if isinstance(val, str):
        return val.replace('\\', '\\\\')
    elif isinstance(val, list):
        return [add_extra_escapes(item) for item in val]
    elif isinstance(val, dict):
        return {k: add_extra_escapes(v) for k, v in val.items()}
    return val

def get_chapter_taxonomy(chapter_id: str) -> List[Dict[str, Any]]:
    client = get_supabase_client()
    res = client.table("topics").select("id, name, section_number, subtopics(id, name, section_number)").eq("chapter_id", chapter_id).execute()
    return res.data

def save_staged_question(
    session_id: str,
    question_data: Dict[str, Any],
    question_number: str = "",
    page_number: str = "",
    verified: Optional[bool] = None,
    verification_data: Optional[Dict[str, Any]] = None,
    sources: Optional[List[Dict[str, Any]]] = None
) -> Dict[str, Any]:
    """Insert a question into public.staged_questions with verification and source metadata."""
    client = get_supabase_client()
    payload = {
        "session_id": session_id,
        "question_number": str(question_number or question_data.get("question_number", "")),
        "page_number": str(page_number or question_data.get("page_number", "")),
        "question_data": question_data,
        "verified": verified if verified is not None else question_data.get("verified"),
        "verification_data": verification_data or question_data.get("verification_data") or {
            "remarks": None,
            "regeneration_attempts": 0,
            "needs_human_review": False,
            "history": []
        },
        "sources": sources if sources is not None else (question_data.get("sources") or [])
    }
    res = client.table("staged_questions").insert(payload).execute()
    return res.data[0] if res.data else {}

def update_staged_question(
    staged_id: str,
    question_data: Optional[Dict[str, Any]] = None,
    question_number: Optional[str] = None,
    page_number: Optional[str] = None,
    verified: Optional[bool] = None,
    verification_data: Optional[Dict[str, Any]] = None,
    sources: Optional[List[Dict[str, Any]]] = None
) -> bool:
    """Update a specific row in public.staged_questions."""
    client = get_supabase_client()
    payload = {}
    if question_data is not None:
        payload["question_data"] = question_data
    if question_number is not None:
        payload["question_number"] = str(question_number)
    if page_number is not None:
        payload["page_number"] = str(page_number)
    if verified is not None:
        payload["verified"] = verified
    if verification_data is not None:
        payload["verification_data"] = verification_data
    if sources is not None:
        payload["sources"] = sources

    if not payload:
        return True

    res = client.table("staged_questions").update(payload).eq("id", staged_id).execute()
    return bool(res.data)

def get_staged_questions(session_id: str) -> List[Dict[str, Any]]:
    """Fetch all staged questions for a given session."""
    client = get_supabase_client()
    res = client.table("staged_questions").select("*").eq("session_id", session_id).order("created_at").execute()
    return res.data or []

def delete_staged_questions(session_id: str) -> bool:
    """Delete all staged questions for a session."""
    client = get_supabase_client()
    res = client.table("staged_questions").delete().eq("session_id", session_id).execute()
    return True

def insert_questions(questions: List[Dict[str, Any]], batch_name: str) -> int:
    client = get_supabase_client()
    import json
    
    db_rows = []
    for q in questions:
        question_type = q.get("question_type", "mcq")
        
        # Standardize explanation format: must be a dict conforming to the schema or None
        explanation = q.get("explanation", "")
        if isinstance(explanation, str) and explanation.strip():
            try:
                explanation = json.loads(explanation)
            except Exception:
                # Wrap plain text in standard schema
                explanation = {
                    "summary": explanation,
                    "definition": "",
                    "steps": [],
                    "common_mistake": ""
                }
        elif isinstance(explanation, dict):
            pass
        else:
            explanation = None

        # LaTeX is stored as written, as promotion does: doubling backslashes here produced the
        # double-escaped options in the legacy bank, which render as literal text.
        question_text = q.get("question_text", "")
        options = q.get("options", [])
        correct_answer = str(q.get("answer_key") or "")
        
        media_url = q.get("figure_url")
        subtopic_id = q.get("subtopic_id")
        if not subtopic_id or not str(subtopic_id).strip():
            subtopic_id = None
        
        # Determine specific JSON structures based on question type
        question_data = {}
        if question_type == "tof":
            correct_answer = {"true": "True", "t": "True", "false": "False", "f": "False"}.get(correct_answer.strip().lower(), correct_answer)
            question_data = {
                "correct_answer": correct_answer
            }
        elif question_type == "fib":
            pass # Skipping FIB as requested
        elif question_type == "mtf":
            # Pass through whatever JSON options we collected for MTF
            question_data = {"options": options}
        else:
            # Default MCQ - Flatten options and resolve correct answer text
            options_list = []
            matches = []

            for opt in options:
                text = opt.get("text", "")
                options_list.append(text)
                # The answer key names an option by its label ("A") or by its text.
                if opt.get("label", "").strip().upper() == correct_answer.strip().upper() or \
                        " ".join(text.split()) == " ".join(correct_answer.split()):
                    matches.append(text)
            if len(set(matches)) != 1:
                raise ValueError(f"answer key {correct_answer!r} does not name exactly one option")

            # One key: the option text, at both levels, declared as text (never a letter beside it).
            correct_answer = matches[0]
            question_data = {
                "options": options_list,
                "correct_answer": correct_answer,
                "correct_answer_format": "text",
                "top_level_correct_answer_format": "text",
            }

        # Preserve micro-diagnostic keywords and metadata inside question_data JSONB
        req_kw = q.get("required_keywords") or q.get("focus_concepts") or (q.get("question_data") or {}).get("required_keywords") or (q.get("question_data") or {}).get("focus_concepts") or []
        if req_kw:
            question_data["required_keywords"] = req_kw
            question_data["focus_concepts"] = req_kw

        if q.get("difficulty_level"):
            question_data["difficulty_level"] = q.get("difficulty_level")
        if q.get("section_label"):
            question_data["section_label"] = q.get("section_label")
        if q.get("section_index") is not None:
            question_data["section_index"] = q.get("section_index")
            
        verified = q.get("verified")
        verification_data = q.get("verification_data") or {
            "remarks": None,
            "regeneration_attempts": 0,
            "needs_human_review": False,
            "history": []
        }
        sources = q.get("sources")
        if sources is None:
            sources = []

        row = {
            "question_text": question_text,
            "question_type": question_type,
            "correct_answer": correct_answer,
            "question_data": question_data,
            "subtopic_id": subtopic_id,
            "batch": batch_name,
            "media_url": media_url,
            "is_ai_generated": True,
            # Explanations no longer go to questions.explanation: a question's explanation is its published solution
            # in question_solutions (experiments/solution_player). The pipeline's draft stays as reference only.
            "explanation": None,
            "verified": verified,
            "verification_data": {**verification_data, "draft_explanation": explanation} if explanation else verification_data,
            "sources": sources
        }
        db_rows.append(row)
        
    if db_rows:
        res = client.table("questions").insert(db_rows).execute()
        links = [
            {"question_id": r.get("id"), "subtopic_id": r.get("subtopic_id")}
            for r in (res.data or []) if r.get("id") and r.get("subtopic_id")
        ]
        if links:
            try:
                client.table("question_subtopics").upsert(links).execute()
            except Exception as e:
                print(f"[Supabase Export] question_subtopics link skipped: {e}")
        return len(res.data)
    
    return 0


def save_chapter_taxonomy(chapter_id: str, topics_data: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """
    Persists an approved list of topics and nested subtopics into Supabase tables `topics` and `subtopics`.
    topics_data: [
        {
            "name": "Topic Name",
            "subtopics": [
                {"name": "Subtopic Name 1"},
                {"name": "Subtopic Name 2"}
            ]
        }
    ]
    Returns the refreshed taxonomy with generated UUIDs.
    """
    client = get_supabase_client()
    created_topics = []

    for top in topics_data:
        top_name = (top.get("name") or "").strip()
        if not top_name:
            continue
            
        # Insert topic
        topic_res = client.table("topics").insert({
            "chapter_id": chapter_id,
            "name": top_name
        }).execute()
        
        if not topic_res.data:
            continue
            
        new_topic = topic_res.data[0]
        topic_id = new_topic.get("id")
        
        # Insert subtopics
        sub_items = top.get("subtopics") or []
        created_subtopics = []
        
        for sub in sub_items:
            sub_name = sub.get("name") if isinstance(sub, dict) else str(sub)
            sub_name = (sub_name or "").strip()
            if not sub_name:
                continue
                
            sub_res = client.table("subtopics").insert({
                "topic_id": topic_id,
                "name": sub_name
            }).execute()
            
            if sub_res.data:
                sub_dict = dict(sub_res.data[0])
                if isinstance(sub, dict) and "focus_concepts" in sub:
                    sub_dict["focus_concepts"] = sub["focus_concepts"]
                created_subtopics.append(sub_dict)
                
        created_topics.append({
            "id": topic_id,
            "name": top_name,
            "chapter_id": chapter_id,
            "subtopics": created_subtopics
        })
        
    return created_topics


def promote_youtube_cache_to_supabase() -> Dict[str, Any]:
    """
    On-demand admin promotion: copies local SQLite video_transcripts and
    video_chunk_embeddings rows into Supabase.
    Stores embeddings as native pgvector float arrays in Supabase.
    Safe to re-run multiple times (upsert on conflict key).
    """
    import json
    from backend.database import (
        get_all_video_transcripts_for_sync,
        get_all_video_chunk_embeddings_for_sync
    )

    client = get_supabase_client()
    
    local_transcripts = get_all_video_transcripts_for_sync()
    local_embeddings = get_all_video_chunk_embeddings_for_sync()

    transcripts_promoted = 0
    transcripts_errors = []
    embeddings_promoted = 0
    embeddings_errors = []

    # 1. Promote Transcripts
    if local_transcripts:
        batch_size = 20
        for i in range(0, len(local_transcripts), batch_size):
            chunk = local_transcripts[i:i + batch_size]
            payload_batch = []
            for row in chunk:
                snippets_val = row.get("snippets")
                if isinstance(snippets_val, str):
                    try:
                        snippets_val = json.loads(snippets_val)
                    except Exception:
                        pass

                payload_batch.append({
                    "video_id": row["video_id"],
                    "video_url": row.get("video_url"),
                    "total_segments": row.get("total_segments"),
                    "total_duration_seconds": row.get("total_duration_seconds"),
                    "total_duration_formatted": row.get("total_duration_formatted"),
                    "snippets": snippets_val
                })

            try:
                res = client.table("video_transcripts").upsert(
                    payload_batch,
                    on_conflict="video_id"
                ).execute()
                if res.data:
                    transcripts_promoted += len(res.data)
                else:
                    transcripts_promoted += len(payload_batch)
            except Exception as e:
                err_msg = f"Batch [{i}:{i+len(chunk)}] failed: {str(e)}"
                print(f"[Supabase Promote] Error promoting transcripts: {err_msg}")
                transcripts_errors.append(err_msg)

    # 2. Promote Chunk Embeddings (pgvector array)
    if local_embeddings:
        batch_size = 50
        for i in range(0, len(local_embeddings), batch_size):
            chunk = local_embeddings[i:i + batch_size]
            payload_batch = []
            for row in chunk:
                emb_val = row.get("embedding")
                if isinstance(emb_val, str):
                    try:
                        emb_val = json.loads(emb_val)
                    except Exception:
                        pass

                payload_batch.append({
                    "video_id": row["video_id"],
                    "embedding_model_version": row["embedding_model_version"],
                    "chunk_duration_seconds": row["chunk_duration_seconds"],
                    "chunk_index": row["chunk_index"],
                    "start_seconds": row["start_seconds"],
                    "end_seconds": row["end_seconds"],
                    "chunk_text": row["chunk_text"],
                    "embedding": emb_val
                })

            try:
                res = client.table("video_chunk_embeddings").upsert(
                    payload_batch,
                    on_conflict="video_id,embedding_model_version,chunk_duration_seconds,chunk_index"
                ).execute()
                if res.data:
                    embeddings_promoted += len(res.data)
                else:
                    embeddings_promoted += len(payload_batch)
            except Exception as e:
                err_msg = f"Batch [{i}:{i+len(chunk)}] failed: {str(e)}"
                print(f"[Supabase Promote] Error promoting embeddings: {err_msg}")
                embeddings_errors.append(err_msg)

    status = "success" if (not transcripts_errors and not embeddings_errors) else (
        "partial_success" if (transcripts_promoted > 0 or embeddings_promoted > 0) else "error"
    )

    return {
        "status": status,
        "transcripts_total_local": len(local_transcripts),
        "transcripts_promoted": transcripts_promoted,
        "transcripts_errors": transcripts_errors,
        "embeddings_total_local": len(local_embeddings),
        "embeddings_promoted": embeddings_promoted,
        "embeddings_errors": embeddings_errors,
        "message": (
            f"Promoted {transcripts_promoted}/{len(local_transcripts)} transcripts and "
            f"{embeddings_promoted}/{len(local_embeddings)} chunk embeddings to Supabase."
        )
    }

