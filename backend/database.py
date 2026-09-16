import sqlite3
import json
import os
from typing import List, Dict, Any, Optional
from dotenv import load_dotenv

# Load env variables
env_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".env")
load_dotenv(env_path)

DB_PATH = os.getenv("DB_PATH", os.path.join(os.path.dirname(os.path.abspath(__file__)), "questions.db"))

def get_db_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # Create Questions table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS questions (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        paper_title TEXT,
        question_number TEXT,
        question_type TEXT DEFAULT 'mcq',
        question_text TEXT NOT NULL,
        explanation TEXT,
        answer_key TEXT,
        source_page TEXT,
        has_figure INTEGER DEFAULT 0,
        figure_url TEXT,
        figure_box TEXT,
        subject TEXT DEFAULT 'General',
        subtopic_id TEXT,
        session_id TEXT,
        page_number TEXT,
        export_status TEXT DEFAULT 'pending',
        export_error TEXT DEFAULT NULL,
        export_batch TEXT DEFAULT NULL,
        is_incomplete INTEGER DEFAULT 0,
        is_continuation INTEGER DEFAULT 0,
        predicted_answer TEXT DEFAULT NULL,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    );
    """)

    # Migration check for columns in existing DBs
    try:
        cursor.execute("PRAGMA table_info(questions);")
        columns = [column[1] for column in cursor.fetchall()]
        if "question_type" not in columns:
            cursor.execute("ALTER TABLE questions ADD COLUMN question_type TEXT DEFAULT 'mcq';")
            print("Migrated database: added question_type column.")
        if "subtopic_id" not in columns:
            cursor.execute("ALTER TABLE questions ADD COLUMN subtopic_id TEXT;")
            print("Migrated database: added subtopic_id column.")
        if "session_id" not in columns:
            cursor.execute("ALTER TABLE questions ADD COLUMN session_id TEXT;")
            print("Migrated database: added session_id column.")
        if "page_number" not in columns:
            cursor.execute("ALTER TABLE questions ADD COLUMN page_number TEXT;")
            print("Migrated database: added page_number column.")
        if "export_status" not in columns:
            cursor.execute("ALTER TABLE questions ADD COLUMN export_status TEXT DEFAULT 'pending';")
            print("Migrated database: added export_status column.")
        if "export_error" not in columns:
            cursor.execute("ALTER TABLE questions ADD COLUMN export_error TEXT DEFAULT NULL;")
            print("Migrated database: added export_error column.")
        if "export_batch" not in columns:
            cursor.execute("ALTER TABLE questions ADD COLUMN export_batch TEXT DEFAULT NULL;")
            print("Migrated database: added export_batch column.")
        if "is_incomplete" not in columns:
            cursor.execute("ALTER TABLE questions ADD COLUMN is_incomplete INTEGER DEFAULT 0;")
            print("Migrated database: added is_incomplete column.")
        if "is_continuation" not in columns:
            cursor.execute("ALTER TABLE questions ADD COLUMN is_continuation INTEGER DEFAULT 0;")
            print("Migrated database: added is_continuation column.")
        if "predicted_answer" not in columns:
            cursor.execute("ALTER TABLE questions ADD COLUMN predicted_answer TEXT DEFAULT NULL;")
            print("Migrated database: added predicted_answer column.")
    except Exception as e:
        print(f"Database migration check info: {e}")

    # Create Options table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS options (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        question_id INTEGER NOT NULL,
        option_label TEXT NOT NULL,
        option_text TEXT NOT NULL,
        FOREIGN KEY (question_id) REFERENCES questions (id) ON DELETE CASCADE
    );
    """)

    # Create Extractions log table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS extractions (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        paper_title TEXT,
        status TEXT,
        question_count INTEGER,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    );
    """)

    # Create Token Usage log table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS token_usage (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        timestamp TEXT,
        action TEXT,
        model_name TEXT,
        items_count INTEGER,
        prompt_tokens INTEGER,
        output_tokens INTEGER,
        total_tokens INTEGER,
        cached_tokens INTEGER DEFAULT 0,
        cache_write_tokens INTEGER DEFAULT NULL
    );
    """)

    # Migration check for token_usage columns in existing DBs
    try:
        cursor.execute("PRAGMA table_info(token_usage);")
        tu_columns = [column[1] for column in cursor.fetchall()]
        if "cached_tokens" not in tu_columns:
            cursor.execute("ALTER TABLE token_usage ADD COLUMN cached_tokens INTEGER DEFAULT 0;")
            print("Migrated database: added token_usage.cached_tokens column.")
        if "cache_write_tokens" not in tu_columns:
            cursor.execute("ALTER TABLE token_usage ADD COLUMN cache_write_tokens INTEGER DEFAULT NULL;")
            print("Migrated database: added token_usage.cache_write_tokens column.")
    except Exception as e:
        print(f"Database migration check info (token_usage): {e}")

    # Create Extraction Sessions table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS extraction_sessions (
        session_id TEXT PRIMARY KEY,
        paper_title TEXT,
        model_name TEXT,
        answer_mode TEXT,
        page_order TEXT,
        confirmed_key_map TEXT,
        sections TEXT,
        current_page_idx INTEGER DEFAULT 0,
        batch_size INTEGER DEFAULT 1,
        is_automatic INTEGER DEFAULT 0,
        page_files TEXT DEFAULT NULL,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    );
    """)

    # Create YouTube Video Transcripts table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS video_transcripts (
        video_id TEXT PRIMARY KEY,
        video_url TEXT,
        total_segments INTEGER,
        total_duration_seconds REAL,
        total_duration_formatted TEXT,
        snippets TEXT NOT NULL,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    );
    """)

    # Create YouTube Video Chunk Embeddings Cache table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS video_chunk_embeddings (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        video_id TEXT NOT NULL,
        embedding_model_version TEXT NOT NULL,
        chunk_duration_seconds INTEGER NOT NULL,
        chunk_index INTEGER NOT NULL,
        start_seconds REAL NOT NULL,
        end_seconds REAL NOT NULL,
        chunk_text TEXT NOT NULL,
        embedding TEXT NOT NULL,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    );
    """)

    cursor.execute("""
    CREATE INDEX IF NOT EXISTS idx_vce_lookup 
    ON video_chunk_embeddings(video_id, embedding_model_version, chunk_duration_seconds, chunk_index);
    """)

    cursor.execute("""
    CREATE INDEX IF NOT EXISTS idx_vce_video 
    ON video_chunk_embeddings(video_id);
    """)

    # Create Textbook Chunk Embeddings Cache table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS textbook_chunk_embeddings (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        source_id TEXT NOT NULL,
        embedding_model_version TEXT NOT NULL,
        chunk_index INTEGER NOT NULL,
        section_title TEXT,
        page_number INTEGER,
        chunk_text TEXT NOT NULL,
        embedding TEXT NOT NULL,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    );
    """)

    cursor.execute("""
    CREATE INDEX IF NOT EXISTS idx_tce_lookup 
    ON textbook_chunk_embeddings(source_id, embedding_model_version, chunk_index);
    """)

    cursor.execute("""
    CREATE INDEX IF NOT EXISTS idx_tce_source 
    ON textbook_chunk_embeddings(source_id);
    """)

    # Create Chapter Topic Embeddings Cache table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS chapter_topic_embeddings (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        chapter_id TEXT NOT NULL,
        topic_id TEXT NOT NULL,
        embedding_model_version TEXT NOT NULL,
        topic_text TEXT,
        embedding TEXT NOT NULL,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    );
    """)

    cursor.execute("""
    CREATE INDEX IF NOT EXISTS idx_cte_lookup 
    ON chapter_topic_embeddings(chapter_id, embedding_model_version);
    """)

    # Create Topic Subtopic Embeddings Cache table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS topic_subtopic_embeddings (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        topic_id TEXT NOT NULL,
        subtopic_id TEXT NOT NULL,
        embedding_model_version TEXT NOT NULL,
        subtopic_text TEXT,
        embedding TEXT NOT NULL,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    );
    """)

    cursor.execute("""
    CREATE INDEX IF NOT EXISTS idx_tse_lookup 
    ON topic_subtopic_embeddings(topic_id, embedding_model_version);
    """)

    conn.commit()
    conn.close()
    print("Database initialized successfully.")


def save_question_to_db(question_data: Dict[str, Any]) -> int:
    conn = get_db_connection()
    cursor = conn.cursor()

    figure_box_str = json.dumps(question_data.get("figure_box")) if question_data.get("figure_box") else None
    q_type = question_data.get("question_type", "mcq")

    explanation_val = question_data.get("explanation", "")
    if isinstance(explanation_val, (dict, list)):
        explanation_val = json.dumps(explanation_val)

    cursor.execute("""
    INSERT INTO questions (
        paper_title, question_number, question_type, question_text, explanation, answer_key,
        source_page, has_figure, figure_url, figure_box, subject, subtopic_id,
        session_id, page_number, export_status, export_error, export_batch,
        is_incomplete, is_continuation, predicted_answer
    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        question_data.get("paper_title", "Untitled Test"),
        str(question_data.get("question_number", "")),
        q_type,
        question_data.get("question_text", ""),
        explanation_val,
        question_data.get("answer_key", ""),
        question_data.get("source_page", ""),
        1 if question_data.get("has_figure") else 0,
        question_data.get("figure_url", ""),
        figure_box_str,
        question_data.get("subject", "General"),
        question_data.get("subtopic_id"),
        question_data.get("session_id"),
        str(question_data.get("page_number", "")),
        question_data.get("export_status", "pending"),
        question_data.get("export_error"),
        question_data.get("export_batch"),
        1 if question_data.get("is_incomplete") in (True, 1, "true") else 0,
        1 if question_data.get("is_continuation") in (True, 1, "true") else 0,
        question_data.get("predicted_answer")
    ))

    question_id = cursor.lastrowid

    # Insert options
    options = question_data.get("options", [])
    for opt in options:
        label = opt.get("label", "")
        text = opt.get("text", "")
        if label or text:
            cursor.execute("""
            INSERT INTO options (question_id, option_label, option_text)
            VALUES (?, ?, ?)
            """, (question_id, label, text))

    conn.commit()
    conn.close()

    # Synchronize to Supabase staged_questions
    try:
        from backend.services.supabase_service import get_supabase_client
        client = get_supabase_client()
        q_data = dict(question_data)
        q_data["id"] = question_id
        client.table("staged_questions").insert({
            "session_id": question_data.get("session_id"),
            "question_number": str(question_data.get("question_number", "")),
            "page_number": str(question_data.get("page_number", "")),
            "question_data": q_data,
            "verified": question_data.get("verified"),
            "verification_data": question_data.get("verification_data") or {
                "remarks": None,
                "regeneration_attempts": 0,
                "needs_human_review": False,
                "history": []
            },
            "sources": question_data.get("sources") or []
        }).execute()
    except Exception as e:
        print(f"[Supabase Draft] Failed to save question to Supabase: {e}")

    return question_id

def update_question_in_db(question_id: int, question_data: Dict[str, Any]) -> bool:
    conn = get_db_connection()
    cursor = conn.cursor()

    figure_box_str = json.dumps(question_data.get("figure_box")) if question_data.get("figure_box") else None
    q_type = question_data.get("question_type", "mcq")

    explanation_val = question_data.get("explanation", "")
    if isinstance(explanation_val, (dict, list)):
        explanation_val = json.dumps(explanation_val)

    cursor.execute("""
    UPDATE questions SET
        paper_title = ?,
        question_number = ?,
        question_type = ?,
        question_text = ?,
        explanation = ?,
        answer_key = ?,
        source_page = ?,
        has_figure = ?,
        figure_url = ?,
        figure_box = ?,
        subject = ?,
        subtopic_id = ?,
        session_id = ?,
        page_number = ?,
        export_status = ?,
        export_error = ?,
        export_batch = ?,
        is_incomplete = ?,
        is_continuation = ?,
        predicted_answer = ?
    WHERE id = ?
    """, (
        question_data.get("paper_title", "Untitled Test"),
        str(question_data.get("question_number", "")),
        q_type,
        question_data.get("question_text", ""),
        explanation_val,
        question_data.get("answer_key", ""),
        question_data.get("source_page", ""),
        1 if question_data.get("has_figure") else 0,
        question_data.get("figure_url", ""),
        figure_box_str,
        question_data.get("subject", "General"),
        question_data.get("subtopic_id"),
        question_data.get("session_id"),
        str(question_data.get("page_number", "")),
        question_data.get("export_status", "pending"),
        question_data.get("export_error"),
        question_data.get("export_batch"),
        1 if question_data.get("is_incomplete") in (True, 1, "true") else 0,
        1 if question_data.get("is_continuation") in (True, 1, "true") else 0,
        question_data.get("predicted_answer"),
        question_id
    ))

    # Re-insert options
    cursor.execute("DELETE FROM options WHERE question_id = ?", (question_id,))
    options = question_data.get("options", [])
    for opt in options:
        label = opt.get("label", "")
        text = opt.get("text", "")
        if label or text:
            cursor.execute("""
            INSERT INTO options (question_id, option_label, option_text)
            VALUES (?, ?, ?)
            """, (question_id, label, text))

    conn.commit()
    updated = cursor.rowcount > 0
    conn.close()

    # Synchronize update to Supabase staged_questions
    try:
        from backend.services.supabase_service import get_supabase_client
        client = get_supabase_client()
        q_data = dict(question_data)
        q_data["id"] = question_id
        
        # Check if the question already exists in staged_questions
        res = client.table("staged_questions") \
            .select("id") \
            .eq("session_id", question_data.get("session_id")) \
            .filter("question_data->>id", "eq", str(question_id)) \
            .execute()
            
        if res.data and len(res.data) > 0:
            row_uuid = res.data[0]["id"]
            update_payload = {
                "question_number": str(question_data.get("question_number", "")),
                "page_number": str(question_data.get("page_number", "")),
                "question_data": q_data
            }
            if "verified" in question_data:
                update_payload["verified"] = question_data.get("verified")
            if "verification_data" in question_data and question_data.get("verification_data") is not None:
                update_payload["verification_data"] = question_data.get("verification_data")
            if "sources" in question_data and question_data.get("sources") is not None:
                update_payload["sources"] = question_data.get("sources")

            client.table("staged_questions").update(update_payload).eq("id", row_uuid).execute()
        else:
            # If not found, insert it
            client.table("staged_questions").insert({
                "session_id": question_data.get("session_id"),
                "question_number": str(question_data.get("question_number", "")),
                "page_number": str(question_data.get("page_number", "")),
                "question_data": q_data,
                "verified": question_data.get("verified"),
                "verification_data": question_data.get("verification_data") or {
                    "remarks": None,
                    "regeneration_attempts": 0,
                    "needs_human_review": False,
                    "history": []
                },
                "sources": question_data.get("sources") or []
            }).execute()
    except Exception as e:
        print(f"[Supabase Draft] Failed to update question in Supabase: {e}")

    return updated

def get_questions_by_session(session_id: str) -> List[Dict[str, Any]]:
    # Try querying from Supabase first
    try:
        from backend.services.supabase_service import get_supabase_client
        client = get_supabase_client()
        res = client.table("staged_questions") \
            .select("question_data") \
            .eq("session_id", session_id) \
            .order("created_at") \
            .execute()
        if res.data:
            return [row["question_data"] for row in res.data]
    except Exception as e:
        print(f"[Supabase Draft] Failed to get questions from Supabase, falling back to SQLite: {e}")

    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM questions WHERE session_id = ? ORDER BY id ASC", (session_id,))
    rows = cursor.fetchall()

    questions = []
    for row in rows:
        q_dict = dict(row)
        cursor.execute("SELECT option_label as label, option_text as text FROM options WHERE question_id = ? ORDER BY id ASC", (q_dict["id"],))
        q_dict["options"] = [dict(opt) for opt in cursor.fetchall()]
        if q_dict.get("figure_box"):
            try:
                q_dict["figure_box"] = json.loads(q_dict["figure_box"])
            except Exception:
                pass
        if q_dict.get("explanation"):
            try:
                q_dict["explanation"] = json.loads(q_dict["explanation"])
            except Exception:
                pass
        questions.append(q_dict)

    conn.close()
    return questions

def get_all_questions() -> List[Dict[str, Any]]:
    # Sync from Supabase if SQLite is empty
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT COUNT(*) FROM questions")
        count = cursor.fetchone()[0]
        conn.close()
        if count == 0:
            sync_from_supabase_to_sqlite()
    except Exception as e:
        print(f"[Sync] Failed checking questions count for sync: {e}")

    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM questions ORDER BY id DESC")
    rows = cursor.fetchall()

    questions = []
    for row in rows:
        q_dict = dict(row)
        cursor.execute("SELECT option_label as label, option_text as text FROM options WHERE question_id = ? ORDER BY id ASC", (q_dict["id"],))
        q_dict["options"] = [dict(opt) for opt in cursor.fetchall()]
        if q_dict.get("figure_box"):
            try:
                q_dict["figure_box"] = json.loads(q_dict["figure_box"])
            except Exception:
                pass
        if q_dict.get("explanation"):
            try:
                q_dict["explanation"] = json.loads(q_dict["explanation"])
            except Exception:
                pass
        questions.append(q_dict)

    conn.close()
    return questions

def delete_question_from_db(question_id: int) -> bool:
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM questions WHERE id = ?", (question_id,))
    conn.commit()
    deleted = cursor.rowcount > 0
    conn.close()

    # Delete from Supabase staged_questions
    try:
        from backend.services.supabase_service import get_supabase_client
        client = get_supabase_client()
        client.table("staged_questions") \
            .delete() \
            .filter("question_data->>id", "eq", str(question_id)) \
            .execute()
    except Exception as e:
        print(f"[Supabase Draft] Failed to delete question from Supabase: {e}")

    return deleted

def clear_all_questions_db() -> bool:
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM questions")
    cursor.execute("DELETE FROM options")
    cursor.execute("DELETE FROM extraction_sessions")
    conn.commit()
    conn.close()

    # Clear staging tables in Supabase as well
    try:
        from backend.services.supabase_service import get_supabase_client
        client = get_supabase_client()
        # Delete all records using filter condition (session_id not equal to empty string)
        client.table("staged_questions").delete().neq("session_id", "").execute()
        client.table("staged_sessions").delete().neq("session_id", "").execute()
    except Exception as e:
        print(f"[Supabase Draft] Failed to clear staged tables in Supabase: {e}")

    return True

def log_token_usage_to_db(timestamp: str, action: str, model_name: str, items_count: int, prompt_tokens: int, output_tokens: int, total_tokens: int, cached_tokens: int = 0, cache_write_tokens: Optional[int] = None):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("""
    INSERT INTO token_usage (timestamp, action, model_name, items_count, prompt_tokens, output_tokens, total_tokens, cached_tokens, cache_write_tokens)
    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (timestamp, action, model_name, items_count, prompt_tokens, output_tokens, total_tokens, cached_tokens, cache_write_tokens))
    conn.commit()
    conn.close()

def get_all_token_usage_from_db() -> List[Dict[str, Any]]:
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM token_usage ORDER BY id DESC")
    rows = [dict(row) for row in cursor.fetchall()]
    conn.close()
    return rows

def save_extraction_session(session_data: Dict[str, Any]):
    conn = get_db_connection()
    cursor = conn.cursor()
    
    page_files_val = session_data.get("page_files", [])
    if isinstance(page_files_val, list):
        page_files_str = json.dumps(page_files_val)
    else:
        page_files_str = str(page_files_val) if page_files_val else None

    cursor.execute("""
    INSERT OR REPLACE INTO extraction_sessions (
        session_id, paper_title, model_name, answer_mode, page_order, 
        confirmed_key_map, sections, current_page_idx, batch_size, is_automatic, page_files
    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        session_data.get("session_id"),
        session_data.get("paper_title"),
        session_data.get("model_name"),
        session_data.get("answer_mode"),
        json.dumps(session_data.get("page_order", [])),
        json.dumps(session_data.get("confirmed_key_map", {})),
        json.dumps(session_data.get("sections", [])),
        int(session_data.get("current_page_idx", 0)),
        int(session_data.get("batch_size", 1)),
        1 if session_data.get("is_automatic") in (True, 1, "true") else 0,
        page_files_str
    ))
    
    conn.commit()
    conn.close()

    # Synchronize to Supabase staged_sessions
    try:
        from backend.services.supabase_service import get_supabase_client
        client = get_supabase_client()
        client.table("staged_sessions").upsert({
            "session_id": session_data.get("session_id"),
            "session_data": session_data
        }).execute()
    except Exception as e:
        print(f"[Supabase Draft] Failed to save session to Supabase: {e}")

def get_extraction_session(session_id: str) -> Optional[Dict[str, Any]]:
    # Try querying from Supabase first
    try:
        from backend.services.supabase_service import get_supabase_client
        client = get_supabase_client()
        res = client.table("staged_sessions").select("session_data").eq("session_id", session_id).execute()
        if res.data and len(res.data) > 0:
            return res.data[0]["session_data"]
    except Exception as e:
        print(f"[Supabase Draft] Failed to get session from Supabase, falling back to SQLite: {e}")

    conn = get_db_connection()
    cursor = conn.cursor()
    
    cursor.execute("SELECT * FROM extraction_sessions WHERE session_id = ?", (session_id,))
    row = cursor.fetchone()
    if not row:
        conn.close()
        return None
        
    s_dict = dict(row)
    for field in ("page_order", "confirmed_key_map", "sections", "page_files"):
        if s_dict.get(field):
            try:
                s_dict[field] = json.loads(s_dict[field])
            except Exception:
                pass
    conn.close()
    return s_dict

def get_all_extraction_sessions() -> List[Dict[str, Any]]:
    # Sync from Supabase if SQLite is empty
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT COUNT(*) FROM extraction_sessions")
        count = cursor.fetchone()[0]
        conn.close()
        if count == 0:
            sync_from_supabase_to_sqlite()
    except Exception as e:
        print(f"[Sync] Failed checking sessions count for sync: {e}")

    conn = get_db_connection()
    cursor = conn.cursor()
    
    cursor.execute("SELECT * FROM extraction_sessions ORDER BY created_at DESC")
    rows = cursor.fetchall()
    
    sessions = []
    for row in rows:
        s_dict = dict(row)
        for field in ("page_order", "confirmed_key_map", "sections", "page_files"):
            if s_dict.get(field):
                try:
                    s_dict[field] = json.loads(s_dict[field])
                except Exception:
                    pass
        sessions.append(s_dict)
        
    conn.close()
    return sessions

def delete_extraction_session(session_id: str) -> bool:
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM extraction_sessions WHERE session_id = ?", (session_id,))
    cursor.execute("DELETE FROM questions WHERE session_id = ?", (session_id,))
    conn.commit()
    deleted = cursor.rowcount > 0
    conn.close()

    # Delete from Supabase staged_sessions and staged_questions
    try:
        from backend.services.supabase_service import get_supabase_client
        client = get_supabase_client()
        client.table("staged_sessions").delete().eq("session_id", session_id).execute()
        client.table("staged_questions").delete().eq("session_id", session_id).execute()
    except Exception as e:
        print(f"[Supabase Draft] Failed to delete session from Supabase: {e}")

    return deleted

def update_question_export_status(question_id: int, status: str, error: Optional[str] = None, batch: Optional[str] = None) -> bool:
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("""
    UPDATE questions SET
        export_status = ?,
        export_error = ?,
        export_batch = ?
    WHERE id = ?
    """, (status, error, batch, question_id))
    conn.commit()
    updated = cursor.rowcount > 0
    conn.close()
    return updated

def sync_from_supabase_to_sqlite():
    """Synchronize staged sessions and questions from Supabase to SQLite."""
    try:
        from backend.services.supabase_service import get_supabase_client
        client = get_supabase_client()
    except Exception as e:
        print(f"[Sync] Supabase client not available: {e}")
        return

    print("[Sync] Synchronizing from Supabase to SQLite...")
    
    # 1. Sync Sessions
    try:
        res_sessions = client.table("staged_sessions").select("*").execute()
        if res_sessions.data:
            conn = get_db_connection()
            cursor = conn.cursor()
            for row in res_sessions.data:
                session_id = row.get("session_id")
                session_data = row.get("session_data") or {}
                
                # Check if session exists in SQLite
                cursor.execute("SELECT 1 FROM extraction_sessions WHERE session_id = ?", (session_id,))
                exists = cursor.fetchone()
                
                page_files_val = session_data.get("page_files", [])
                if isinstance(page_files_val, list):
                    page_files_str = json.dumps(page_files_val)
                else:
                    page_files_str = str(page_files_val) if page_files_val else None

                if exists:
                    # Update it
                    cursor.execute("""
                    UPDATE extraction_sessions SET
                        paper_title = ?, model_name = ?, answer_mode = ?, page_order = ?,
                        confirmed_key_map = ?, sections = ?, current_page_idx = ?, batch_size = ?,
                        is_automatic = ?, page_files = ?
                    WHERE session_id = ?
                    """, (
                        session_data.get("paper_title"),
                        session_data.get("model_name"),
                        session_data.get("answer_mode"),
                        json.dumps(session_data.get("page_order", [])),
                        json.dumps(session_data.get("confirmed_key_map", {})),
                        json.dumps(session_data.get("sections", [])),
                        int(session_data.get("current_page_idx", 0)),
                        int(session_data.get("batch_size", 1)),
                        1 if session_data.get("is_automatic") in (True, 1, "true") else 0,
                        page_files_str,
                        session_id
                    ))
                else:
                    # Insert it
                    cursor.execute("""
                    INSERT INTO extraction_sessions (
                        session_id, paper_title, model_name, answer_mode, page_order,
                        confirmed_key_map, sections, current_page_idx, batch_size, is_automatic, page_files
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """, (
                        session_id,
                        session_data.get("paper_title"),
                        session_data.get("model_name"),
                        session_data.get("answer_mode"),
                        json.dumps(session_data.get("page_order", [])),
                        json.dumps(session_data.get("confirmed_key_map", {})),
                        json.dumps(session_data.get("sections", [])),
                        int(session_data.get("current_page_idx", 0)),
                        int(session_data.get("batch_size", 1)),
                        1 if session_data.get("is_automatic") in (True, 1, "true") else 0,
                        page_files_str
                    ))
            conn.commit()
            conn.close()
            print(f"[Sync] Synced {len(res_sessions.data)} sessions from Supabase to SQLite.")
    except Exception as e:
        print(f"[Sync] Failed to sync sessions: {e}")

    # 2. Sync Questions
    try:
        res_questions = client.table("staged_questions").select("*").execute()
        if res_questions.data:
            conn = get_db_connection()
            cursor = conn.cursor()
            synced_count = 0
            for row in res_questions.data:
                q_data = row.get("question_data") or {}
                session_id = row.get("session_id")
                q_id = q_data.get("id")
                
                if not q_id:
                    continue

                # Check if question exists in SQLite
                cursor.execute("SELECT 1 FROM questions WHERE id = ?", (q_id,))
                exists = cursor.fetchone()

                figure_box_str = json.dumps(q_data.get("figure_box")) if q_data.get("figure_box") else None
                q_type = q_data.get("question_type", "mcq")
                explanation_val = q_data.get("explanation", "")
                if isinstance(explanation_val, (dict, list)):
                    explanation_val = json.dumps(explanation_val)

                if exists:
                    cursor.execute("""
                    UPDATE questions SET
                        paper_title = ?, question_number = ?, question_type = ?, question_text = ?,
                        explanation = ?, answer_key = ?, source_page = ?, has_figure = ?,
                        figure_url = ?, figure_box = ?, subject = ?, subtopic_id = ?,
                        session_id = ?, page_number = ?, export_status = ?, export_error = ?,
                        export_batch = ?, is_incomplete = ?, is_continuation = ?, predicted_answer = ?
                    WHERE id = ?
                    """, (
                        q_data.get("paper_title", "Untitled Test"),
                        str(q_data.get("question_number", "")),
                        q_type,
                        q_data.get("question_text", ""),
                        explanation_val,
                        q_data.get("answer_key", ""),
                        q_data.get("source_page", ""),
                        1 if q_data.get("has_figure") else 0,
                        q_data.get("figure_url", ""),
                        figure_box_str,
                        q_data.get("subject", "General"),
                        q_data.get("subtopic_id"),
                        session_id,
                        str(q_data.get("page_number", "")),
                        q_data.get("export_status", "pending"),
                        q_data.get("export_error"),
                        q_data.get("export_batch"),
                        1 if q_data.get("is_incomplete") in (True, 1, "true") else 0,
                        1 if q_data.get("is_continuation") in (True, 1, "true") else 0,
                        q_data.get("predicted_answer"),
                        q_id
                    ))
                else:
                    cursor.execute("""
                    INSERT INTO questions (
                        id, paper_title, question_number, question_type, question_text, explanation,
                        answer_key, source_page, has_figure, figure_url, figure_box, subject,
                        subtopic_id, session_id, page_number, export_status, export_error,
                        export_batch, is_incomplete, is_continuation, predicted_answer
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """, (
                        q_id,
                        q_data.get("paper_title", "Untitled Test"),
                        str(q_data.get("question_number", "")),
                        q_type,
                        q_data.get("question_text", ""),
                        explanation_val,
                        q_data.get("answer_key", ""),
                        q_data.get("source_page", ""),
                        1 if q_data.get("has_figure") else 0,
                        q_data.get("figure_url", ""),
                        figure_box_str,
                        q_data.get("subject", "General"),
                        q_data.get("subtopic_id"),
                        session_id,
                        str(q_data.get("page_number", "")),
                        q_data.get("export_status", "pending"),
                        q_data.get("export_error"),
                        q_data.get("export_batch"),
                        1 if q_data.get("is_incomplete") in (True, 1, "true") else 0,
                        1 if q_data.get("is_continuation") in (True, 1, "true") else 0,
                        q_data.get("predicted_answer")
                    ))
                
                # Sync options
                cursor.execute("DELETE FROM options WHERE question_id = ?", (q_id,))
                options = q_data.get("options", [])
                for opt in options:
                    label = opt.get("label", "")
                    text = opt.get("text", "")
                    if label or text:
                        cursor.execute("""
                        INSERT INTO options (question_id, option_label, option_text)
                        VALUES (?, ?, ?)
                        """, (q_id, label, text))
                synced_count += 1
            
            conn.commit()
            conn.close()
            print(f"[Sync] Synced {synced_count} questions from Supabase to SQLite.")
    except Exception as e:
        print(f"[Sync] Failed to sync questions: {e}")


# =========================================================================
# YOUTUBE TRANSCRIPT & CHUNK EMBEDDING CACHING
# =========================================================================

def save_video_transcript(video_id: str, transcript_data: Dict[str, Any]) -> None:
    """Persists raw YouTube transcript (snippets and metadata) into SQLite."""
    if not video_id or not transcript_data:
        return
    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        snippets = transcript_data.get("snippets", [])
        snippets_json = json.dumps(snippets)
        cursor.execute("""
        INSERT INTO video_transcripts (
            video_id, video_url, total_segments, total_duration_seconds,
            total_duration_formatted, snippets, updated_at
        ) VALUES (?, ?, ?, ?, ?, ?, CURRENT_TIMESTAMP)
        ON CONFLICT(video_id) DO UPDATE SET
            video_url = excluded.video_url,
            total_segments = excluded.total_segments,
            total_duration_seconds = excluded.total_duration_seconds,
            total_duration_formatted = excluded.total_duration_formatted,
            snippets = excluded.snippets,
            updated_at = CURRENT_TIMESTAMP;
        """, (
            video_id,
            transcript_data.get("video_url", f"https://www.youtube.com/watch?v={video_id}"),
            transcript_data.get("total_segments", len(snippets)),
            float(transcript_data.get("total_duration_seconds", 0.0)),
            transcript_data.get("total_duration_formatted", ""),
            snippets_json
        ))
        conn.commit()
    except Exception as e:
        print(f"[SQLite Transcript] Failed to save transcript for '{video_id}': {e}")
    finally:
        conn.close()


def get_saved_video_transcript(video_id: str) -> Optional[Dict[str, Any]]:
    """Retrieves saved raw YouTube transcript from SQLite."""
    if not video_id:
        return None
    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        cursor.execute("SELECT * FROM video_transcripts WHERE video_id = ?", (video_id,))
        row = cursor.fetchone()
        if not row:
            return None
        data = dict(row)
        if data.get("snippets"):
            data["snippets"] = json.loads(data["snippets"])
        return data
    except Exception as e:
        print(f"[SQLite Transcript] Failed to load transcript for '{video_id}': {e}")
        return None
    finally:
        conn.close()


def get_video_chunk_embeddings_from_cache(
    video_id: str,
    embedding_model_version: str,
    chunk_duration_seconds: int
) -> Optional[List[Dict[str, Any]]]:
    """
    Retrieves cached chunk embeddings from SQLite for (video_id, model, chunk_duration).
    Returns list of chunk dicts ordered by chunk_index, or None if cache miss.
    """
    if not video_id or not embedding_model_version:
        return None
    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        cursor.execute("""
        SELECT chunk_index, start_seconds, end_seconds, chunk_text, embedding
        FROM video_chunk_embeddings
        WHERE video_id = ? AND embedding_model_version = ? AND chunk_duration_seconds = ?
        ORDER BY chunk_index ASC
        """, (video_id, embedding_model_version, chunk_duration_seconds))
        rows = cursor.fetchall()
        if not rows:
            return None
        
        results = []
        for r in rows:
            emb_list = json.loads(r["embedding"]) if isinstance(r["embedding"], str) else r["embedding"]
            results.append({
                "chunk_index": r["chunk_index"],
                "start_seconds": r["start_seconds"],
                "end_seconds": r["end_seconds"],
                "chunk_text": r["chunk_text"],
                "embedding": emb_list
            })
        return results
    except Exception as e:
        print(f"[SQLite Chunk Cache] Error reading cache for '{video_id}': {e}")
        return None
    finally:
        conn.close()


def save_video_chunk_embeddings_to_cache(
    video_id: str,
    embedding_model_version: str,
    chunk_duration_seconds: int,
    chunks: List[Dict[str, Any]],
    embeddings: List[List[float]]
) -> None:
    """
    Saves computed chunk embeddings into SQLite cache table.
    Overwrites previous entries for this exact (video_id, model, chunk_duration) tuple.
    """
    if not video_id or not chunks or not embeddings or len(chunks) != len(embeddings):
        return
    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        # Atomic clear of prior entries for this key
        cursor.execute("""
        DELETE FROM video_chunk_embeddings
        WHERE video_id = ? AND embedding_model_version = ? AND chunk_duration_seconds = ?
        """, (video_id, embedding_model_version, chunk_duration_seconds))

        for idx, (c, emb) in enumerate(zip(chunks, embeddings)):
            start_s = float(c.get("start_time", c.get("start", 0.0)))
            end_s = float(c.get("end_time", c.get("end", 0.0)))
            text = c.get("text", "")
            emb_json = json.dumps(emb)

            cursor.execute("""
            INSERT INTO video_chunk_embeddings (
                video_id, embedding_model_version, chunk_duration_seconds,
                chunk_index, start_seconds, end_seconds, chunk_text, embedding
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                video_id,
                embedding_model_version,
                chunk_duration_seconds,
                idx,
                start_s,
                end_s,
                text,
                emb_json
            ))
        conn.commit()
    except Exception as e:
        print(f"[SQLite Chunk Cache] Failed to save chunk embeddings for '{video_id}': {e}")
    finally:
        conn.close()


def clear_video_chunk_embeddings_cache(video_id: Optional[str] = None) -> int:
    """Clears chunk embeddings cache for a specific video or all videos."""
    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        if video_id:
            cursor.execute("DELETE FROM video_chunk_embeddings WHERE video_id = ?", (video_id,))
        else:
            cursor.execute("DELETE FROM video_chunk_embeddings")
        count = cursor.rowcount
        conn.commit()
        return count
    except Exception as e:
        print(f"[SQLite Chunk Cache] Error clearing cache: {e}")
        return 0
    finally:
        conn.close()


def get_all_video_transcripts_for_sync() -> List[Dict[str, Any]]:
    """Returns all raw transcript rows for Supabase promotion."""
    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        cursor.execute("SELECT * FROM video_transcripts ORDER BY created_at ASC")
        rows = cursor.fetchall()
        return [dict(r) for r in rows]
    except Exception as e:
        print(f"[SQLite Transcript] Error fetching all transcripts: {e}")
        return []
    finally:
        conn.close()


def get_all_video_chunk_embeddings_for_sync() -> List[Dict[str, Any]]:
    """Returns all chunk embedding rows for Supabase promotion."""
    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        cursor.execute("SELECT * FROM video_chunk_embeddings ORDER BY video_id, chunk_index ASC")
        rows = cursor.fetchall()
        return [dict(r) for r in rows]
    except Exception as e:
        print(f"[SQLite Chunk Cache] Error fetching all embeddings: {e}")
        return []
    finally:
        conn.close()


def get_textbook_chunk_embeddings_from_cache(
    source_id: str,
    embedding_model_version: str
) -> Optional[List[Dict[str, Any]]]:
    """
    Retrieves cached textbook chunk embeddings for a specific source_id and model.
    """
    if not source_id or not embedding_model_version:
        return None
    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        cursor.execute("""
        SELECT chunk_index, section_title, page_number, chunk_text, embedding
        FROM textbook_chunk_embeddings
        WHERE source_id = ? AND embedding_model_version = ?
        ORDER BY chunk_index ASC
        """, (source_id, embedding_model_version))
        rows = cursor.fetchall()
        if not rows:
            return None
        results = []
        for r in rows:
            emb_list = json.loads(r["embedding"]) if isinstance(r["embedding"], str) else r["embedding"]
            results.append({
                "chunk_index": r["chunk_index"],
                "section_title": r["section_title"],
                "page_number": r["page_number"],
                "chunk_text": r["chunk_text"],
                "embedding": emb_list
            })
        return results
    except Exception as e:
        print(f"[SQLite Textbook Cache] Error reading cache for '{source_id}': {e}")
        return None
    finally:
        conn.close()


def save_textbook_chunk_embeddings_to_cache(
    source_id: str,
    embedding_model_version: str,
    chunks: List[Dict[str, Any]],
    embeddings: List[List[float]]
) -> None:
    """
    Saves computed textbook chunk embeddings into SQLite cache table.
    """
    if not source_id or not chunks or not embeddings or len(chunks) != len(embeddings):
        return
    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        cursor.execute("""
        DELETE FROM textbook_chunk_embeddings
        WHERE source_id = ? AND embedding_model_version = ?
        """, (source_id, embedding_model_version))

        for idx, (c, emb) in enumerate(zip(chunks, embeddings)):
            title = c.get("section_title", "")
            page = c.get("page_number", 0)
            text = c.get("chunk_text", c.get("text", ""))
            emb_json = json.dumps(emb)

            cursor.execute("""
            INSERT INTO textbook_chunk_embeddings (
                source_id, embedding_model_version, chunk_index,
                section_title, page_number, chunk_text, embedding
            ) VALUES (?, ?, ?, ?, ?, ?, ?)
            """, (
                source_id,
                embedding_model_version,
                idx,
                title,
                page,
                text,
                emb_json
            ))
        conn.commit()
    except Exception as e:
        print(f"[SQLite Textbook Cache] Failed to save embeddings for '{source_id}': {e}")
    finally:
        conn.close()


def clear_textbook_chunk_embeddings_cache(source_id: Optional[str] = None) -> int:
    """Clears textbook embeddings cache for a specific source or all."""
    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        if source_id:
            cursor.execute("DELETE FROM textbook_chunk_embeddings WHERE source_id = ?", (source_id,))
        else:
            cursor.execute("DELETE FROM textbook_chunk_embeddings")
        count = cursor.rowcount
        conn.commit()
        return count
    except Exception as e:
        print(f"[SQLite Textbook Cache] Error clearing cache: {e}")
        return 0
    finally:
        conn.close()


def get_chapter_topic_embeddings_from_cache(
    chapter_id: str,
    embedding_model_version: str
) -> Optional[Dict[str, List[float]]]:
    """Retrieves cached chapter topic embeddings from SQLite."""
    if not chapter_id or not embedding_model_version:
        return None
    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        cursor.execute("""
        SELECT topic_id, embedding
        FROM chapter_topic_embeddings
        WHERE chapter_id = ? AND embedding_model_version = ?
        """, (chapter_id, embedding_model_version))
        rows = cursor.fetchall()
        if not rows:
            return None
        res = {}
        for r in rows:
            emb = json.loads(r["embedding"]) if isinstance(r["embedding"], str) else r["embedding"]
            res[r["topic_id"]] = emb
        return res
    except Exception as e:
        print(f"[SQLite Chapter Topic Cache] Error reading cache for '{chapter_id}': {e}")
        return None
    finally:
        conn.close()


def save_chapter_topic_embeddings_to_cache(
    chapter_id: str,
    embedding_model_version: str,
    topic_embeddings: Dict[str, List[float]]
) -> None:
    """Saves chapter topic embeddings to SQLite cache."""
    if not chapter_id or not topic_embeddings:
        return
    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        for tid, emb in topic_embeddings.items():
            emb_json = json.dumps(emb)
            cursor.execute("""
            INSERT OR REPLACE INTO chapter_topic_embeddings (
                chapter_id, topic_id, embedding_model_version, embedding
            ) VALUES (?, ?, ?, ?)
            """, (chapter_id, tid, embedding_model_version, emb_json))
        conn.commit()
    except Exception as e:
        print(f"[SQLite Chapter Topic Cache] Failed saving for '{chapter_id}': {e}")
    finally:
        conn.close()


def get_topic_subtopic_embeddings_from_cache(
    topic_id: str,
    embedding_model_version: str
) -> Optional[Dict[str, List[float]]]:
    """Retrieves cached topic subtopic embeddings from SQLite."""
    if not topic_id or not embedding_model_version:
        return None
    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        cursor.execute("""
        CREATE TABLE IF NOT EXISTS topic_subtopic_embeddings (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            topic_id TEXT NOT NULL,
            subtopic_id TEXT NOT NULL,
            embedding_model_version TEXT NOT NULL,
            subtopic_text TEXT,
            embedding TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            UNIQUE(topic_id, subtopic_id, embedding_model_version)
        )
        """)
        cursor.execute("""
        SELECT subtopic_id, embedding
        FROM topic_subtopic_embeddings
        WHERE topic_id = ? AND embedding_model_version = ?
        """, (topic_id, embedding_model_version))
        rows = cursor.fetchall()
        if not rows:
            return None
        res = {}
        for r in rows:
            emb = json.loads(r["embedding"]) if isinstance(r["embedding"], str) else r["embedding"]
            res[r["subtopic_id"]] = emb
        return res
    except Exception as e:
        print(f"[SQLite Subtopic Cache] Error reading cache for topic '{topic_id}': {e}")
        return None
    finally:
        conn.close()


def save_topic_subtopic_embeddings_to_cache(
    topic_id: str,
    embedding_model_version: str,
    subtopic_embeddings: Dict[str, List[float]],
    subtopic_texts: Optional[Dict[str, str]] = None
) -> None:
    """Saves topic subtopic embeddings to SQLite cache."""
    if not topic_id or not subtopic_embeddings:
        return
    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        cursor.execute("""
        CREATE TABLE IF NOT EXISTS topic_subtopic_embeddings (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            topic_id TEXT NOT NULL,
            subtopic_id TEXT NOT NULL,
            embedding_model_version TEXT NOT NULL,
            subtopic_text TEXT,
            embedding TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            UNIQUE(topic_id, subtopic_id, embedding_model_version)
        )
        """)
        for sid, emb in subtopic_embeddings.items():
            emb_json = json.dumps(emb)
            txt = subtopic_texts.get(sid, "") if subtopic_texts else ""
            cursor.execute("""
            INSERT OR REPLACE INTO topic_subtopic_embeddings (
                topic_id, subtopic_id, embedding_model_version, subtopic_text, embedding
            ) VALUES (?, ?, ?, ?, ?)
            """, (topic_id, sid, embedding_model_version, txt, emb_json))
        conn.commit()
    except Exception as e:
        print(f"[SQLite Subtopic Cache] Failed saving for topic '{topic_id}': {e}")
    finally:
        conn.close()
