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
        total_tokens INTEGER
    );
    """)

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

    # Migration check for page_files in extraction_sessions table
    try:
        cursor.execute("PRAGMA table_info(extraction_sessions);")
        columns = [column[1] for column in cursor.fetchall()]
        if "page_files" not in columns:
            cursor.execute("ALTER TABLE extraction_sessions ADD COLUMN page_files TEXT DEFAULT NULL;")
            print("Migrated database: added page_files column to extraction_sessions.")
    except Exception as e:
        print(f"Extraction sessions migration check failed: {e}")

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

def log_token_usage_to_db(timestamp: str, action: str, model_name: str, items_count: int, prompt_tokens: int, output_tokens: int, total_tokens: int):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("""
    INSERT INTO token_usage (timestamp, action, model_name, items_count, prompt_tokens, output_tokens, total_tokens)
    VALUES (?, ?, ?, ?, ?, ?, ?)
    """, (timestamp, action, model_name, items_count, prompt_tokens, output_tokens, total_tokens))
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

