import sqlite3
import json
import os
from typing import List, Dict, Any, Optional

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
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    );
    """)

    # Migration check for question_type and subtopic_id columns in existing DBs
    try:
        cursor.execute("PRAGMA table_info(questions);")
        columns = [column[1] for column in cursor.fetchall()]
        if "question_type" not in columns:
            cursor.execute("ALTER TABLE questions ADD COLUMN question_type TEXT DEFAULT 'mcq';")
            print("Migrated database: added question_type column.")
        if "subtopic_id" not in columns:
            cursor.execute("ALTER TABLE questions ADD COLUMN subtopic_id TEXT;")
            print("Migrated database: added subtopic_id column.")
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
        source_page, has_figure, figure_url, figure_box, subject, subtopic_id
    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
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
        question_data.get("subtopic_id")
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
    return question_id

def get_all_questions() -> List[Dict[str, Any]]:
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
    return deleted

def clear_all_questions_db() -> bool:
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM questions")
    cursor.execute("DELETE FROM options")
    conn.commit()
    conn.close()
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
