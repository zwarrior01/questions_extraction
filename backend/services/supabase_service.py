import os
from supabase import create_client, Client
from typing import List, Dict, Any, Optional
import uuid
from dotenv import load_dotenv

# Load env variables
env_path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), ".env")
load_dotenv(env_path)

def get_supabase_client() -> Client:
    url: str = os.getenv("SUPABASE_URL", "")
    key: str = os.getenv("SUPABASE_ANON_KEY", "")
    
    if not url or not key or url == "YOUR_SUPABASE_URL_HERE":
        raise Exception("Supabase credentials not configured in .env")
        
    return create_client(url, key)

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
    res = client.table("topics").select("id, name, subtopics(id, name)").eq("chapter_id", chapter_id).execute()
    return res.data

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

        # Apply extra escapes for LaTeX rendering in the frontend application
        question_text = add_extra_escapes(q.get("question_text", ""))
        if explanation is not None:
            explanation = add_extra_escapes(explanation)
        options = add_extra_escapes(q.get("options", []))
        correct_answer = add_extra_escapes(q.get("answer_key", ""))
        
        media_url = q.get("figure_url")
        subtopic_id = q.get("subtopic_id")
        if not subtopic_id or not str(subtopic_id).strip():
            subtopic_id = None
        
        # Determine specific JSON structures based on question type
        question_data = {}
        if question_type == "tof":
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
            correct_text = ""
            
            for opt in options:
                text = opt.get("text", "")
                options_list.append(text)
                # Check if this option matches the answer key (e.g. label "A" == "A")
                if opt.get("label", "").strip().upper() == correct_answer.strip().upper():
                    correct_text = text
                    
            question_data = {
                "options": options_list,
                "correct_answer": correct_text
            }
            
        row = {
            "question_text": question_text,
            "question_type": question_type,
            "correct_answer": correct_answer,
            "question_data": question_data,
            "subtopic_id": subtopic_id,
            "batch": batch_name,
            "media_url": media_url,
            "is_ai_generated": True,
            "explanation": explanation
        }
        db_rows.append(row)
        
    if db_rows:
        res = client.table("questions").insert(db_rows).execute()
        return len(res.data)
    
    return 0
