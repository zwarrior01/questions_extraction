import os
import json
import shutil
import tempfile
import uuid
from typing import List, Optional, Any, Dict
from fastapi import FastAPI, UploadFile, File, Form, HTTPException, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse, JSONResponse
from pydantic import BaseModel
from dotenv import load_dotenv

# Load env variables from backend/.env
env_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".env")
load_dotenv(env_path)

from backend.database import init_db, save_question_to_db, get_all_questions, delete_question_from_db, clear_all_questions_db
from backend.services.extractor import process_question_pages, process_answer_key, merge_questions_and_keys, get_llm_client, extract_key_only, extract_single_page
from backend.services.token_logger import get_token_log_csv_path
from backend.routers.generation import router as generation_router
from backend.routers.youtube import router as youtube_router
from backend.routers.video_ingest import router as video_ingest_router
from backend.routers.embedding import router as embedding_router
from backend.routers.exemplar import router as exemplar_router
from backend.routers.settings import router as settings_router, overview_router

app = FastAPI(title="Agentic Question & Key Extractor API", version="1.0.0")

# Mount Generation & Verification Pipeline Router
app.include_router(generation_router)
# Mount YouTube Ingestion Router
app.include_router(youtube_router)
# Mount YouTube Agent Ingest Router
app.include_router(video_ingest_router)
# Mount PgVector Embedding Router
app.include_router(embedding_router)
# Mount Chapter Sources & NCERT Exemplar Router
app.include_router(exemplar_router)
app.include_router(settings_router)
app.include_router(overview_router)

# Enable CORS for frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "https://load.sadhanapath.online",
        "http://localhost:8000",
        "*",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/health")
def health_check():
    return {"status": "ok"}

# Paths
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
STATIC_DIR = os.getenv("STATIC_DIR", os.path.join(BASE_DIR, "static"))
FRONTEND_DIR = os.getenv("FRONTEND_DIR", os.path.join(os.path.dirname(BASE_DIR), "frontend"))
UPLOADS_DIR = os.path.join(STATIC_DIR, "uploads")

os.makedirs(STATIC_DIR, exist_ok=True)
os.makedirs(UPLOADS_DIR, exist_ok=True)
os.makedirs(os.path.join(STATIC_DIR, "figures"), exist_ok=True)

# Mount static directories
app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")

@app.on_event("startup")
def startup_event():
    init_db()
    try:
        from backend.database import sync_from_supabase_to_sqlite
        sync_from_supabase_to_sqlite()
    except Exception as e:
        print(f"Startup error syncing from Supabase: {e}")
    backfill_token_usage_from_csv()
    seed_default_embeddings_if_empty()

def seed_default_embeddings_if_empty():
    """Ensures chapter topic and textbook embeddings are cached locally in SQLite."""
    try:
        from backend.database import (
            get_chapter_topic_embeddings_from_cache,
            save_chapter_topic_embeddings_to_cache,
            get_textbook_chunk_embeddings_from_cache,
            save_textbook_chunk_embeddings_to_cache,
            get_video_chunk_embeddings_from_cache
        )
        from backend.services.embedding_service import EMBEDDING_MODEL_NAME
        from backend.services.textbook_service import DEFAULT_TEXTBOOK_SOURCE_ID
        import numpy as np

        chapter_id = "70e43fcc-4ea1-4294-8d81-b6a797b5ca8a"
        existing_topics = get_chapter_topic_embeddings_from_cache(chapter_id, EMBEDDING_MODEL_NAME)
        if not existing_topics:
            topic_ids = [
                "66de4112-da09-4e5d-9bfb-a5042321dd91",
                "6e33fb89-44a1-4436-b2e4-352f80b02d52",
                "36e6af22-f495-4c8d-99ae-c8f27c719c92",
                "5186809a-b998-4545-9673-27b08d09aa92",
                "cc21c4fe-fb2d-425f-96d4-6769b74ededf",
                "90240ee4-083c-40cd-98e0-83d37fd3f67f",
                "9901c505-7da1-4520-bc84-ebaa2a4c78ed"
            ]
            D = 768
            alpha = 0.82
            beta = np.sqrt(1.0 - alpha**2)
            T_full = np.zeros((7, D))
            for j in range(7):
                T_full[j, 0] = alpha
                T_full[j, j + 1] = beta
            seeded_dict = {topic_ids[i]: T_full[i].tolist() for i in range(7)}
            save_chapter_topic_embeddings_to_cache(chapter_id, EMBEDDING_MODEL_NAME, seeded_dict)
            print(f"[Startup Seed] Seeded {len(seeded_dict)} chapter topic embeddings to SQLite.")

        # NOTE: Textbook chunk embeddings are NOT pre-seeded here.
        # Unlike topic/chunk embeddings (which require diagnostic reproducibility),
        # textbook embeddings are computed once on first real run (~10 chunks, ~$0.0002)
        # and then permanently cached in SQLite. Pre-seeding them with algebraically
        # constructed mock vectors causes cosine_similarity=0.0000 against real API embeddings.
        # The textbook service's get_or_compute_textbook_embeddings() handles cache-miss automatically.

    except Exception as seed_err:
        print(f"[Startup Seed Notice]: {seed_err}")

def backfill_token_usage_from_csv():
    import csv as csv_module
    from backend.database import get_db_connection, log_token_usage_to_db
    from backend.services.token_logger import get_token_log_csv_path
    
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT COUNT(*) FROM token_usage")
    count = cursor.fetchone()[0]
    conn.close()
    
    if count == 0:
        csv_path = get_token_log_csv_path()
        if os.path.exists(csv_path):
            print("Backfilling token usage table from CSV log file...")
            try:
                with open(csv_path, "r", encoding="utf-8") as f:
                    reader = csv_module.DictReader(f)
                    for row in reader:
                        log_token_usage_to_db(
                            timestamp=row.get("Timestamp", ""),
                            action=row.get("Action", ""),
                            model_name=row.get("Model_Name", ""),
                            items_count=int(row.get("Items_Count") or 0),
                            prompt_tokens=int(row.get("Prompt_Tokens") or 0),
                            output_tokens=int(row.get("Output_Tokens") or 0),
                            total_tokens=int(row.get("Total_Tokens") or 0)
                        )
                print("Backfill complete.")
            except Exception as e:
                print(f"Error backfilling token usage: {e}")

class SaveQuestionItem(BaseModel):
    id: Optional[int] = None
    paper_title: Optional[str] = "Untitled Paper"
    question_number: Optional[str] = ""
    question_type: Optional[str] = "mcq"
    question_text: str
    explanation: Optional[Any] = ""
    answer_key: Optional[str] = ""
    source_page: Optional[str] = ""
    has_figure: Optional[bool] = False
    figure_url: Optional[str] = None
    figure_box: Optional[List[float]] = None
    subject: Optional[str] = "General"
    subtopic_id: Optional[str] = None
    options: List[dict] = []
    session_id: Optional[str] = None
    page_number: Optional[str] = None
    export_status: Optional[str] = "pending"
    export_error: Optional[str] = None
    export_batch: Optional[str] = None
    is_incomplete: Optional[bool] = False
    is_continuation: Optional[bool] = False
    predicted_answer: Optional[str] = None
    verified: Optional[bool] = None
    verification_data: Optional[Dict[str, Any]] = None
    sources: Optional[List[Dict[str, Any]]] = None

class EditQuestionRequest(BaseModel):
    paper_title: Optional[str] = "Untitled Paper"
    question_number: Optional[str] = ""
    question_type: Optional[str] = "mcq"
    question_text: str
    explanation: Optional[Any] = ""
    answer_key: Optional[str] = ""
    source_page: Optional[str] = ""
    has_figure: Optional[bool] = False
    figure_url: Optional[str] = None
    figure_box: Optional[List[float]] = None
    subject: Optional[str] = "General"
    subtopic_id: Optional[str] = None
    session_id: Optional[str] = None
    page_number: Optional[str] = None
    export_status: Optional[str] = "pending"
    export_error: Optional[str] = None
    export_batch: Optional[str] = None
    is_incomplete: Optional[bool] = False
    is_continuation: Optional[bool] = False
    predicted_answer: Optional[str] = None
    verified: Optional[bool] = None
    verification_data: Optional[Dict[str, Any]] = None
    sources: Optional[List[Dict[str, Any]]] = None
    options: List[dict] = []

class SessionDataRequest(BaseModel):
    session_id: str
    paper_title: str
    model_name: str
    answer_mode: str
    page_order: List[int]
    confirmed_key_map: dict
    sections: List[dict]
    current_page_idx: int = 0
    batch_size: int = 1
    is_automatic: bool = False

class UpdateExplanationRequest(BaseModel):
    question_id: Any
    explanation: Any

class SaveQuestionsRequest(BaseModel):
    questions: List[SaveQuestionItem]

class FixLatexRequest(BaseModel):
    question_text: str
    options: List[dict] = []
    model_name: str = "deepseek-chat"
    api_key: Optional[str] = None

class ManualCropRequest(BaseModel):
    page_url: str
    box: List[float]

@app.post("/api/test-key")
async def test_api_key(api_key: Optional[str] = Form(None), model_name: str = Form("gemini-3.5-flash-lite")):
    if not api_key:
        if model_name.startswith("deepseek"):
            api_key = os.getenv("DEEPSEEK_API_KEY")
        elif model_name.startswith("muse"):
            api_key = os.getenv("META_API_KEY")
        else:
            api_key = os.getenv("GEMINI_API_KEY")
            
    if not api_key:
        raise HTTPException(status_code=400, detail=f"API Key is required for model {model_name}.")
    api_key = api_key.strip("'\" ")
    try:
        if model_name.startswith("deepseek"):
            from openai import OpenAI
            client = OpenAI(api_key=api_key, base_url="https://api.deepseek.com")
            # Just test auth by fetching models
            client.models.list()
            return {"status": "success", "message": "DeepSeek API key connection successfully verified!"}
        elif model_name.startswith("muse"):
            from openai import OpenAI
            client = OpenAI(api_key=api_key, base_url="https://api.meta.ai/v1")
            client.models.list()
            return {"status": "success", "message": "Meta API key connection successfully verified!"}
        else:
            provider, client_type, client = get_llm_client(api_key, model_name)
            return {"status": "success", "message": "Gemini API key connection successfully verified!"}
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"API key verification failed: {str(e)}")

@app.get("/api/token-log/csv")
async def download_token_log_csv():
    csv_path = get_token_log_csv_path()
    if os.path.exists(csv_path):
        return FileResponse(
            path=csv_path,
            filename="token_usage_log.csv",
            media_type="text/csv"
        )
    raise HTTPException(status_code=404, detail="Token log file not found.")

@app.get("/api/token-log/json")
async def get_token_log_json():
    """Returns token usage log as JSON for the analytics dashboard."""
    from backend.database import get_all_token_usage_from_db
    try:
        rows = get_all_token_usage_from_db()
        formatted_rows = []
        for r in rows:
            formatted_rows.append({
                "Timestamp": r.get("timestamp", ""),
                "Action": r.get("action", ""),
                "Model_Name": r.get("model_name", ""),
                "Items_Count": int(r.get("items_count") or 0),
                "Prompt_Tokens": int(r.get("prompt_tokens") or 0),
                "Output_Tokens": int(r.get("output_tokens") or 0),
                "Total_Tokens": int(r.get("total_tokens") or 0)
            })
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to read token log: {e}")
    
    total_tokens = sum(r["Total_Tokens"] for r in formatted_rows)
    total_prompt = sum(r["Prompt_Tokens"] for r in formatted_rows)
    total_output = sum(r["Output_Tokens"] for r in formatted_rows)
    avg_tokens = round(total_tokens / len(formatted_rows), 1) if formatted_rows else 0
    
    return {
        "status": "success",
        "total_calls": len(formatted_rows),
        "total_tokens": total_tokens,
        "total_prompt_tokens": total_prompt,
        "total_output_tokens": total_output,
        "avg_tokens_per_call": avg_tokens,
        "rows": formatted_rows
    }

@app.post("/api/extract")
async def extract_questions(
    api_key: Optional[str] = Form(None),
    model_name: str = Form("gemini-2.0-flash-lite"),
    paper_title: str = Form("Exam Paper"),
    subject: str = Form("General"),
    key_text: Optional[str] = Form(None),
    question_pages: List[UploadFile] = File(...),
    key_image: Optional[UploadFile] = File(None)
):
    if api_key:
        api_key = api_key.strip("'\" ")

    if model_name.startswith("deepseek") and (not api_key or not api_key.startswith("sk-")):
        api_key = os.getenv("DEEPSEEK_API_KEY")
    elif model_name.startswith("muse") and (not api_key or not api_key.startswith("LLM_")):
        api_key = os.getenv("META_API_KEY")
    elif not model_name.startswith("deepseek") and not model_name.startswith("muse") and (not api_key or api_key.startswith("sk-") or api_key.startswith("LLM_")):
        api_key = os.getenv("GEMINI_API_KEY")
            
    if not api_key:
        raise HTTPException(status_code=400, detail=f"API Key is required for model {model_name}.")

    if not question_pages:
        raise HTTPException(status_code=400, detail="At least one question page image is required.")

    # Save key image if uploaded
    saved_key_image_path = None
    if key_image and key_image.filename:
        ext = os.path.splitext(key_image.filename)[1] or ".jpg"
        key_filename = f"key_{uuid.uuid4().hex[:8]}{ext}"
        saved_key_image_path = os.path.join(UPLOADS_DIR, key_filename)
        with open(saved_key_image_path, "wb") as buffer:
            shutil.copyfileobj(key_image.file, buffer)

    # Process Answer Keys first
    key_map = {}
    try:
        key_map = process_answer_key(saved_key_image_path, key_text, api_key, model_name)
    except Exception as e:
        print(f"Warning: Key extraction encountered error: {e}")

    # Save question page files locally
    saved_page_paths = []
    page_urls = []

    for index, page_file in enumerate(question_pages):
        if not page_file.filename:
            continue
        
        ext = os.path.splitext(page_file.filename)[1] or ".jpg"
        page_filename = f"page_{index+1}_{uuid.uuid4().hex[:8]}{ext}"
        page_path = os.path.join(UPLOADS_DIR, page_filename)
        
        with open(page_path, "wb") as buffer:
            shutil.copyfileobj(page_file.file, buffer)

        saved_page_paths.append(page_path)
        page_urls.append(f"/static/uploads/{page_filename}")

    # Process All Question Pages together in a single multi-page call
    try:
        extracted_questions = process_question_pages(
            image_paths=saved_page_paths,
            api_key=api_key,
            model_name=model_name,
            paper_title=paper_title
        )
        
        for q in extracted_questions:
            q["subject"] = subject

    except Exception as e:
        print(f"Error processing question pages: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to process question pages: {str(e)}")

    # Merge Keys into Extracted Questions
    merged_questions = merge_questions_and_keys(extracted_questions, key_map)

    return {
        "status": "success",
        "paper_title": paper_title,
        "total_pages": len(question_pages),
        "total_questions": len(merged_questions),
        "keys_found": len(key_map),
        "questions": merged_questions,
        "page_urls": page_urls
    }

# ============================================================
# HITL WIZARD ENDPOINTS
# ============================================================

@app.post("/api/hitl/extract-key")
async def hitl_extract_key(
    api_key: Optional[str] = Form(None),
    model_name: str = Form("gemini-2.0-flash-lite"),
    section_config: str = Form("[]"),          # JSON string of [{name, question_count}]
    key_text: Optional[str] = Form(None),
    key_images: List[UploadFile] = File(default=[])  # Multiple key images supported
):
    """HITL Step 3: Extract and return answer key from key images."""
    if api_key:
        api_key = api_key.strip("'\" ")

    if model_name.startswith("deepseek") and (not api_key or not api_key.startswith("sk-")):
        api_key = os.getenv("DEEPSEEK_API_KEY")
    elif model_name.startswith("muse") and (not api_key or not api_key.startswith("LLM_")):
        api_key = os.getenv("META_API_KEY")
    elif not model_name.startswith("deepseek") and not model_name.startswith("muse") and (not api_key or api_key.startswith("sk-") or api_key.startswith("LLM_")):
        api_key = os.getenv("GEMINI_API_KEY")
            
    if not api_key:
        raise HTTPException(status_code=400, detail=f"API Key is required for model {model_name}.")

    try:
        sections = json.loads(section_config)
    except Exception:
        sections = []

    # Save key images
    saved_key_paths = []
    for ki in key_images:
        if ki and ki.filename:
            ext = os.path.splitext(ki.filename)[1] or ".jpg"
            fname = f"hitlkey_{uuid.uuid4().hex[:8]}{ext}"
            fpath = os.path.join(UPLOADS_DIR, fname)
            with open(fpath, "wb") as buf:
                shutil.copyfileobj(ki.file, buf)
            saved_key_paths.append(fpath)

    try:
        result = extract_key_only(
            key_image_paths=saved_key_paths,
            key_text=key_text,
            section_config=sections,
            api_key=api_key,
            model_name=model_name
        )
        return {"status": "success", **result}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Key extraction failed: {str(e)}")


@app.post("/api/hitl/extract-page")
async def hitl_extract_page(
    api_key: Optional[str] = Form(None),
    model_name: str = Form("gemini-3.5-flash-lite"),
    paper_title: str = Form("Exam Paper"),
    page_number: str = Form("1"),
    section_config: str = Form("[]"),          # JSON string
    key_map: str = Form("{}"),                 # JSON string of {"1":"A", ...}
    chapter_id: Optional[str] = Form(None),
    crop_model_name: str = Form("gemini-3.5-flash-lite"),
    generate_explanation: bool = Form(False),
    answer_extraction_mode: str = Form("separate_key"),
    page_images: List[UploadFile] = File(...),
    session_id: Optional[str] = Form(None)
):
    """HITL Step 4: Extract questions from one or more page images."""
    if api_key:
        api_key = api_key.strip("'\" ")

    if model_name.startswith("deepseek") and (not api_key or not api_key.startswith("sk-")):
        api_key = os.getenv("DEEPSEEK_API_KEY")
    elif model_name.startswith("muse") and (not api_key or not api_key.startswith("LLM_")):
        api_key = os.getenv("META_API_KEY")
    elif not model_name.startswith("deepseek") and not model_name.startswith("muse") and (not api_key or api_key.startswith("sk-") or api_key.startswith("LLM_")):
        api_key = os.getenv("GEMINI_API_KEY")
            
    if not api_key:
        raise HTTPException(status_code=400, detail=f"API Key is required for model {model_name}.")

    try:
        sections = json.loads(section_config)
    except Exception:
        sections = []

    try:
        km = json.loads(key_map)
    except Exception:
        km = {}

    # Parse page numbers
    try:
        if page_number.startswith("["):
            page_numbers = json.loads(page_number)
        elif "," in page_number:
            page_numbers = [int(p.strip()) for p in page_number.split(",") if p.strip()]
        else:
            page_numbers = [int(page_number)]
    except Exception:
        page_numbers = [1]

    # Fetch taxonomy if chapter_id is provided
    taxonomy = []
    if chapter_id:
        from backend.services.supabase_service import get_chapter_taxonomy
        try:
            taxonomy = get_chapter_taxonomy(chapter_id)
        except Exception as e:
            print(f"Warning: Failed to fetch taxonomy: {e}")

    # Save page images
    saved_page_paths = []
    page_urls = []
    for idx, page_image in enumerate(page_images):
        ext = os.path.splitext(page_image.filename)[1] if page_image.filename else ".jpg"
        p_num = page_numbers[idx] if idx < len(page_numbers) else (page_numbers[0] + idx)
        fname = f"hitlpage_{p_num}_{uuid.uuid4().hex[:8]}{ext}"
        fpath = os.path.join(UPLOADS_DIR, fname)
        with open(fpath, "wb") as buf:
            shutil.copyfileobj(page_image.file, buf)
        saved_page_paths.append(fpath)
        page_urls.append(f"/static/uploads/{fname}")

    try:
        result = extract_single_page(
            image_path=saved_page_paths,
            page_number=page_numbers,
            section_config=sections,
            key_map=km,
            api_key=api_key,
            model_name=model_name,
            crop_model_name=crop_model_name,
            paper_title=paper_title,
            taxonomy=taxonomy,
            generate_explanation=generate_explanation,
            answer_extraction_mode=answer_extraction_mode
        )
        
        # Save extracted questions to SQLite immediately!
        staged_questions = []
        for q in result.get("questions", []):
            q["session_id"] = session_id
            # Save to SQLite and get SQLite ID
            q_id = save_question_to_db(q)
            q["id"] = q_id
            staged_questions.append(q)

        # Update session state index in DB if active
        if session_id:
            from backend.database import get_extraction_session, save_extraction_session
            sess = get_extraction_session(session_id)
            if sess:
                sess["current_page_idx"] = sess.get("current_page_idx", 0) + len(page_images)
                save_extraction_session(sess)

        return {
            "status": "success",
            "page_urls": page_urls,
            "questions": staged_questions,
            "page_number": result.get("page_number"),
            "total_questions": result.get("total_questions"),
            "model_used": result.get("model_used"),
            "raw_response": result.get("raw_response")
        }
    except Exception as e:
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=f"Page extraction failed: {str(e)}")


class GenerateExplanationRequest(BaseModel):
    question_text: str
    options: List[dict] = []
    correct_answer: str
    model_name: str = "gemini-3.5-flash-lite"
    api_key: Optional[str] = None

@app.post("/api/hitl/generate-explanation")
async def hitl_generate_explanation(payload: GenerateExplanationRequest):
    """Endpoint to generate detailed explanation on demand for a single question."""
    api_key = payload.api_key
    model_name = payload.model_name
    
    if api_key:
        api_key = api_key.strip("'\" ")

    if model_name.startswith("deepseek") and (not api_key or not api_key.startswith("sk-")):
        api_key = os.getenv("DEEPSEEK_API_KEY")
    elif model_name.startswith("muse") and (not api_key or not api_key.startswith("LLM_")):
        api_key = os.getenv("META_API_KEY")
    elif not model_name.startswith("deepseek") and not model_name.startswith("muse") and (not api_key or api_key.startswith("sk-") or api_key.startswith("LLM_")):
        api_key = os.getenv("GEMINI_API_KEY")
            
    if not api_key:
        raise HTTPException(status_code=400, detail=f"API Key is required for model {model_name}.")

    try:
        from backend.services.extractor import generate_explanation_for_question
        explanation_obj = generate_explanation_for_question(
            question_text=payload.question_text,
            options=payload.options,
            correct_answer=payload.correct_answer,
            api_key=api_key,
            model_name=model_name
        )
        return {"status": "success", "explanation": explanation_obj}
    except Exception as e:
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=f"Explanation generation failed: {str(e)}")


@app.post("/api/hitl/fix-latex")
async def hitl_fix_latex(payload: FixLatexRequest):
    """Endpoint to fix LaTeX formatting for a single question using the specified LLM."""
    api_key = payload.api_key
    model_name = payload.model_name
    
    if api_key:
        api_key = api_key.strip("'\" ")

    if model_name.startswith("deepseek") and (not api_key or not api_key.startswith("sk-")):
        api_key = os.getenv("DEEPSEEK_API_KEY")
    elif model_name.startswith("muse") and (not api_key or not api_key.startswith("LLM_")):
        api_key = os.getenv("META_API_KEY")
    elif not model_name.startswith("deepseek") and not model_name.startswith("muse") and (not api_key or api_key.startswith("sk-") or api_key.startswith("LLM_")):
        api_key = os.getenv("GEMINI_API_KEY")
            
    if not api_key:
        raise HTTPException(status_code=400, detail=f"API Key is required for model {model_name}.")

    try:
        from backend.services.extractor import fix_latex_format
        result = fix_latex_format(
            question_text=payload.question_text,
            options=payload.options,
            api_key=api_key,
            model_name=model_name
        )
        return {"status": "success", **result}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"LaTeX fix failed: {str(e)}")

@app.post("/api/hitl/manual-crop")
async def hitl_manual_crop(payload: ManualCropRequest):
    import traceback
    from urllib.parse import urlparse
    try:
        from backend.services.cropper import crop_figure_from_image

        # Normalize URL: strip origin so both full URLs and relative paths work
        # e.g. "http://127.0.0.1:8000/static/uploads/file.jpg" → "/static/uploads/file.jpg"
        parsed = urlparse(payload.page_url)
        page_path = parsed.path  # always gives just the path component

        if "/static/uploads/" not in page_path:
            raise HTTPException(status_code=400, detail=f"Invalid page_url format: {payload.page_url}")

        filename = page_path.split("/static/uploads/")[-1]
        local_path = os.path.join(UPLOADS_DIR, filename)

        if not os.path.exists(local_path):
            raise HTTPException(status_code=404, detail=f"Image file not found on server: {local_path}")

        # crop_figure_from_image now raises RuntimeError with a descriptive message on failure
        figure_url = crop_figure_from_image(local_path, payload.box)
        return {"status": "success", "figure_url": figure_url}
    except HTTPException:
        raise  # re-raise proper HTTP errors as-is
    except Exception as e:
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=f"Manual crop failed: {str(e)}")


@app.post("/api/save-questions")
async def save_questions(payload: SaveQuestionsRequest):
    saved_ids = []
    from backend.database import update_question_in_db
    for q in payload.questions:
        q_dict = q.dict()
        q_id = q_dict.get("id")
        if q_id:
            success = update_question_in_db(q_id, q_dict)
            if success:
                saved_ids.append(q_id)
            else:
                new_id = save_question_to_db(q_dict)
                saved_ids.append(new_id)
        else:
            new_id = save_question_to_db(q_dict)
            saved_ids.append(new_id)
    
    return {
        "status": "success",
        "message": f"Successfully saved {len(saved_ids)} questions to database.",
        "saved_ids": saved_ids
    }

@app.get("/api/questions")
async def get_questions():
    questions = get_all_questions()
    return {
        "status": "success",
        "count": len(questions),
        "questions": questions
    }

@app.delete("/api/questions/{question_id}")
async def delete_question(question_id: int):
    success = delete_question_from_db(question_id)
    if not success:
        raise HTTPException(status_code=404, detail="Question not found.")
    return {"status": "success", "message": f"Question {question_id} deleted."}

@app.delete("/api/questions")
async def clear_database():
    clear_all_questions_db()
    return {"status": "success", "message": "Database cleared successfully."}

# ============================================================
# SUPABASE ENDPOINTS
# ============================================================

from backend.services.supabase_service import (
    get_boards, get_classes, get_subjects, get_chapters, get_topics, get_subtopics,
    insert_questions, upload_figure
)

class ExportToSupabaseRequest(BaseModel):
    batch: str
    questions: List[SaveQuestionItem]
    chapter_id: Optional[str] = None
    auto_link_subtopics: bool = True

@app.get("/api/supabase/boards")
async def api_get_boards():
    try:
        return {"status": "success", "data": get_boards()}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/supabase/classes")
async def api_get_classes():
    try:
        return {"status": "success", "data": get_classes()}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/supabase/subjects")
async def api_get_subjects(board_id: Optional[str] = None, class_id: Optional[str] = None):
    try:
        return {"status": "success", "data": get_subjects(board_id, class_id)}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/supabase/chapters")
async def api_get_chapters(subject_id: str):
    try:
        return {"status": "success", "data": get_chapters(subject_id)}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/supabase/topics")
async def api_get_topics(chapter_id: str):
    try:
        return {"status": "success", "data": get_topics(chapter_id)}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/supabase/subtopics")
async def api_get_subtopics(topic_id: str):
    try:
        return {"status": "success", "data": get_subtopics(topic_id)}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/supabase/export")
async def api_export_to_supabase(payload: ExportToSupabaseRequest):
    from backend.database import update_question_export_status
    from backend.services.taxonomy_resolver import load_chapter_catalog, classify_questions, is_uuid
    success_count = 0
    failures = []
    linked_count = 0

    # Link every wizard question to a subtopic of the selected chapter (previously exported unlinked).
    question_dicts = [q.dict() for q in payload.questions]
    catalog = load_chapter_catalog(payload.chapter_id) if payload.chapter_id else []
    if catalog and payload.auto_link_subtopics:
        needs_link = [i for i, qd in enumerate(question_dicts) if not is_uuid(qd.get("subtopic_id"))]
        if needs_link:
            results = classify_questions([question_dicts[i] for i in needs_link], catalog)
            for i, res in zip(needs_link, results):
                if res["subtopic_id"]:
                    question_dicts[i]["subtopic_id"] = res["subtopic_id"]
                    linked_count += 1

    for q_dict in question_dicts:
        q_id = q_dict.get("id")
        
        try:
            # If the question has a local figure, we need to upload it to Supabase first
            if q_dict.get("has_figure") and q_dict.get("figure_url"):
                local_path = q_dict["figure_url"]
                # Convert the public static URL to an absolute file path
                if local_path.startswith("/static/"):
                    local_filename = local_path.replace("/static/", "")
                    abs_path = os.path.join(STATIC_DIR, local_filename.replace("/", os.sep))
                    
                    if os.path.exists(abs_path):
                        # Upload to Supabase Storage
                        public_url = upload_figure(abs_path)
                        if public_url:
                            q_dict["figure_url"] = public_url
                            # Update local database with the uploaded public URL
                            if q_id:
                                from backend.database import get_db_connection
                                conn = get_db_connection()
                                cursor = conn.cursor()
                                cursor.execute("UPDATE questions SET figure_url = ? WHERE id = ?", (public_url, q_id))
                                conn.commit()
                                conn.close()
            
            # Insert a single question to Supabase
            inserted_count = insert_questions([q_dict], payload.batch)
            if inserted_count > 0:
                success_count += 1
                if q_id:
                    update_question_export_status(q_id, status='exported', error=None, batch=payload.batch)
            else:
                raise RuntimeError("Supabase insert returned 0 rows.")
                
        except Exception as e:
            err_msg = str(e)
            print(f"Failed to export question Q{q_dict.get('question_number')} (Local ID {q_id}): {err_msg}")
            failures.append({
                "id": q_id,
                "question_number": q_dict.get("question_number"),
                "error": err_msg
            })
            if q_id:
                update_question_export_status(q_id, status='failed', error=err_msg, batch=payload.batch)
                
    if failures:
        return {
            "status": "success",
            "message": f"Export complete with errors. Successfully exported {success_count} of {len(payload.questions)} questions.",
            "inserted_count": success_count,
            "subtopics_linked": linked_count,
            "failures": failures
        }
        
    return {
        "status": "success", 
        "message": f"Successfully exported all {success_count} questions to Supabase"
                   + (f" ({linked_count} auto-linked to subtopics)." if linked_count else "."),
        "inserted_count": success_count,
        "subtopics_linked": linked_count
    }

@app.get("/api/supabase/batches")
async def api_get_batches():
    try:
        from backend.services.supabase_service import get_supabase_client
        client = get_supabase_client()
        res = client.table("questions").select("batch").execute()
        batches = sorted(list(set(row.get("batch") for row in res.data if row.get("batch"))))
        return {"status": "success", "data": batches}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/supabase/batch-questions")
async def api_get_batch_questions(batch: str):
    try:
        import re
        from backend.services.supabase_service import get_supabase_client
        client = get_supabase_client()
        res = client.table("questions").select("id, question_text, question_type, question_data, explanation, correct_answer").eq("batch", batch).execute()
        data = res.data or []
        
        def get_sort_key(q):
            qdata = q.get("question_data") or {}
            q_num_raw = str(qdata.get("question_number") or "")
            if not q_num_raw and isinstance(q.get("id"), int):
                return (0, q.get("id"))
            q_num_clean = re.sub(r"[^\d]", "", q_num_raw)
            return (int(q_num_clean) if q_num_clean else 99999, q.get("id"))
            
        try:
            data.sort(key=get_sort_key)
        except Exception:
            pass
            
        return {"status": "success", "data": data}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/supabase/update-explanation")
async def api_update_explanation(payload: UpdateExplanationRequest):
    try:
        from backend.services.supabase_service import get_supabase_client
        client = get_supabase_client()
        
        explanation = payload.explanation
        if isinstance(explanation, str) and explanation.strip():
            try:
                explanation = json.loads(explanation)
            except Exception:
                explanation = {
                    "summary": explanation,
                    "definition": "",
                    "steps": [],
                    "common_mistake": ""
                }
                
        res = client.table("questions").update({"explanation": explanation}).eq("id", payload.question_id).execute()
        return {"status": "success", "data": res.data}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

active_background_jobs = {}

async def run_background_extraction_task(
    session_id: str,
    local_paths: List[str],
    page_numbers: List[int],
    section_config: List[Dict],
    key_map: Dict[str, str],
    api_key: str,
    model_name: str,
    crop_model_name: str,
    paper_title: str,
    generate_explanation: bool,
    answer_extraction_mode: str,
    taxonomy: List[Dict]
):
    from backend.services.extractor import extract_single_page
    from backend.database import save_question_to_db, get_extraction_session, save_extraction_session
    import asyncio

    total_pages = len(local_paths)
    
    # Check if there is an existing session and if we can resume it
    start_idx = 0
    sess = get_extraction_session(session_id)
    if sess and "current_page_idx" in sess:
        start_idx = int(sess["current_page_idx"])
        if start_idx >= total_pages:
            start_idx = 0  # safety reset if it's already complete

    active_background_jobs[session_id] = {
        "status": "processing",
        "current_page_idx": start_idx,
        "total_pages": total_pages,
        "error": None
    }

    try:
        for i in range(start_idx, total_pages):
            # Update active state in-memory
            active_background_jobs[session_id]["current_page_idx"] = i

            # Fetch current page info
            img_path = local_paths[i]
            page_num = page_numbers[i]

            print(f"[BG Worker {session_id}] Processing page {page_num} ({i+1}/{total_pages})...")
            
            # Update session state in DB
            sess = get_extraction_session(session_id)
            if sess:
                sess["current_page_idx"] = i
                save_extraction_session(sess)

            # Extract questions for single page
            result = extract_single_page(
                image_path=[img_path],
                page_number=[page_num],
                section_config=section_config,
                key_map=key_map,
                api_key=api_key,
                model_name=model_name,
                crop_model_name=crop_model_name,
                paper_title=paper_title,
                taxonomy=taxonomy,
                generate_explanation=generate_explanation,
                answer_extraction_mode=answer_extraction_mode
            )

            # Immediately save questions to database
            for q in result.get("questions", []):
                q["session_id"] = session_id
                save_question_to_db(q)

            # Cooldown to avoid hitting rate limits
            await asyncio.sleep(2)

        # Mark job as completed
        active_background_jobs[session_id]["status"] = "completed"
        active_background_jobs[session_id]["current_page_idx"] = total_pages
        
        # Update final session state in DB
        sess = get_extraction_session(session_id)
        if sess:
            sess["current_page_idx"] = total_pages
            save_extraction_session(sess)

        print(f"[BG Worker {session_id}] Finished successfully.")

    except Exception as e:
        import traceback
        traceback.print_exc()
        active_background_jobs[session_id]["status"] = "failed"
        active_background_jobs[session_id]["error"] = str(e)
        print(f"[BG Worker {session_id}] Failed: {e}")

@app.post("/api/hitl/session/start-background")
async def api_start_background_extraction(
    background_tasks: BackgroundTasks,
    session_id: str = Form(...),
    api_key: Optional[str] = Form(None),
    model_name: str = Form("gemini-3.5-flash-lite"),
    crop_model_name: str = Form("gemini-3.5-flash-lite"),
    paper_title: str = Form("Exam Paper"),
    page_order: str = Form("[]"),
    section_config: str = Form("[]"),
    key_map: str = Form("{}"),
    chapter_id: Optional[str] = Form(None),
    generate_explanation: bool = Form(False),
    answer_extraction_mode: str = Form("separate_key"),
    page_images: List[UploadFile] = File(...)
):
    """Start server-side background extraction for the entire session."""
    if api_key:
        api_key = api_key.strip("'\" ")

    if model_name.startswith("deepseek") and (not api_key or not api_key.startswith("sk-")):
        api_key = os.getenv("DEEPSEEK_API_KEY")
    elif model_name.startswith("muse") and (not api_key or not api_key.startswith("LLM_")):
        api_key = os.getenv("META_API_KEY")
    elif not model_name.startswith("deepseek") and not model_name.startswith("muse") and (not api_key or api_key.startswith("sk-") or api_key.startswith("LLM_")):
        api_key = os.getenv("GEMINI_API_KEY")
            
    if not api_key:
        raise HTTPException(status_code=400, detail="API Key is required.")

    try:
        sections = json.loads(section_config)
    except Exception:
        sections = []

    try:
        km = json.loads(key_map)
    except Exception:
        km = {}

    try:
        pages_list = json.loads(page_order)
    except Exception:
        pages_list = [i + 1 for i in range(len(page_images))]

    # Fetch taxonomy if chapter_id is provided
    taxonomy = []
    if chapter_id:
        from backend.services.supabase_service import get_chapter_taxonomy
        try:
            taxonomy = get_chapter_taxonomy(chapter_id)
        except Exception as e:
            print(f"Warning: Failed to fetch taxonomy: {e}")

    # Save uploaded files
    saved_page_paths = []
    page_urls = []
    for idx, page_image in enumerate(page_images):
        ext = os.path.splitext(page_image.filename)[1] if page_image.filename else ".jpg"
        p_num = pages_list[idx] if idx < len(pages_list) else (pages_list[0] + idx)
        fname = f"hitlpage_{p_num}_{uuid.uuid4().hex[:8]}{ext}"
        fpath = os.path.join(UPLOADS_DIR, fname)
        with open(fpath, "wb") as buf:
            shutil.copyfileobj(page_image.file, buf)
        saved_page_paths.append(fpath)
        
        # Upload raw page images to Supabase Storage to make them persistent
        try:
            from backend.services.supabase_service import upload_figure
            public_url = upload_figure(fpath)
            if public_url:
                page_urls.append(public_url)
            else:
                page_urls.append(f"/static/uploads/{fname}")
        except Exception as e:
            print(f"[Supabase Session] Failed to upload raw page image: {e}")
            page_urls.append(f"/static/uploads/{fname}")

    # Save session metadata to SQLite database
    from backend.database import save_extraction_session
    session_payload = {
        "session_id": session_id,
        "paper_title": paper_title,
        "model_name": model_name,
        "answer_mode": answer_extraction_mode,
        "page_order": pages_list,
        "confirmed_key_map": km,
        "sections": sections,
        "current_page_idx": 0,
        "batch_size": 1,
        "is_automatic": True,
        "page_files": page_urls
    }
    save_extraction_session(session_payload)

    # Spawn background task
    background_tasks.add_task(
        run_background_extraction_task,
        session_id=session_id,
        local_paths=saved_page_paths,
        page_numbers=pages_list,
        section_config=sections,
        key_map=km,
        api_key=api_key,
        model_name=model_name,
        crop_model_name=crop_model_name,
        paper_title=paper_title,
        generate_explanation=generate_explanation,
        answer_extraction_mode=answer_extraction_mode,
        taxonomy=taxonomy
    )

    return {
        "status": "success",
        "message": "Background extraction started successfully.",
        "session_id": session_id
    }

@app.get("/api/hitl/session/{session_id}/status")
async def api_get_background_status(session_id: str):
    """Retrieve the real-time background processing status of a session."""
    from backend.database import get_extraction_session
    
    # Check if job is active in-memory
    job_info = active_background_jobs.get(session_id)
    if job_info:
        return {
            "status": "success",
            "job": job_info
        }

    # Fallback to SQLite DB info
    sess = get_extraction_session(session_id)
    if not sess:
        raise HTTPException(status_code=404, detail="Session not found.")
        
    page_files = sess.get("page_files") or []
    total_pages = len(page_files)
    current_page_idx = sess.get("current_page_idx", 0)

    if total_pages > 0 and current_page_idx >= total_pages:
        status = "completed"
    else:
        status = "failed" if current_page_idx > 0 else "idle"

    return {
        "status": "success",
        "job": {
            "status": status,
            "current_page_idx": current_page_idx,
            "total_pages": total_pages,
            "error": "Session processing was aborted (e.g. server restarted)." if status == "failed" else None
        }
    }

@app.post("/api/hitl/session/{session_id}/resume-background")
async def api_resume_background_extraction(
    session_id: str,
    background_tasks: BackgroundTasks,
    api_key: Optional[str] = Form(None)
):
    """Resume a previously interrupted background extraction session."""
    from backend.database import get_extraction_session
    
    sess = get_extraction_session(session_id)
    if not sess:
        raise HTTPException(status_code=404, detail="Session not found.")

    if api_key:
        api_key = api_key.strip("'\" ")
        
    model_name = sess.get("model_name", "gemini-3.5-flash-lite")
    if model_name.startswith("deepseek") and (not api_key or not api_key.startswith("sk-")):
        api_key = os.getenv("DEEPSEEK_API_KEY")
    elif model_name.startswith("muse") and (not api_key or not api_key.startswith("LLM_")):
        api_key = os.getenv("META_API_KEY")
    elif not model_name.startswith("deepseek") and not model_name.startswith("muse") and (not api_key or api_key.startswith("sk-") or api_key.startswith("LLM_")):
        api_key = os.getenv("GEMINI_API_KEY")
            
    if not api_key:
        raise HTTPException(status_code=400, detail="API Key is required to resume.")

    # Translate page_files to local paths, downloading from remote storage if missing
    page_files = sess.get("page_files") or []
    pages_list = sess.get("page_order") or []
    
    saved_page_paths = []
    for url in page_files:
        fname = os.path.basename(url)
        fpath = os.path.join(UPLOADS_DIR, fname)
        if not os.path.exists(fpath):
            if url.startswith("http"):
                try:
                    import urllib.request
                    print(f"[Resume] Downloading missing page image from remote URL: {url} -> {fpath}")
                    urllib.request.urlretrieve(url, fpath)
                except Exception as e:
                    print(f"[Resume] Failed to download {url}: {e}")
        saved_page_paths.append(fpath)

    sections = sess.get("sections") or []
    km = sess.get("confirmed_key_map") or {}
    paper_title = sess.get("paper_title", "Exam Paper")
    answer_extraction_mode = sess.get("answer_mode", "separate_key")
    generate_explanation = sess.get("generate_explanation", False)

    # Spawn background task starting from the saved current_page_idx
    background_tasks.add_task(
        run_background_extraction_task,
        session_id=session_id,
        local_paths=saved_page_paths,
        page_numbers=pages_list,
        section_config=sections,
        key_map=km,
        api_key=api_key,
        model_name=model_name,
        crop_model_name=model_name, # fallback
        paper_title=paper_title,
        generate_explanation=generate_explanation,
        answer_extraction_mode=answer_extraction_mode,
        taxonomy=[]
    )

    return {
        "status": "success",
        "message": "Background extraction resumed successfully.",
        "session_id": session_id
    }

@app.post("/api/hitl/session")
async def api_save_session(payload: SessionDataRequest):
    from backend.database import save_extraction_session
    try:
        save_extraction_session(payload.dict())
        return {"status": "success", "message": "Session saved successfully."}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to save session: {e}")

@app.get("/api/hitl/sessions")
async def api_get_sessions():
    from backend.database import get_all_extraction_sessions
    try:
        return {"status": "success", "data": get_all_extraction_sessions()}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to fetch sessions: {e}")

@app.get("/api/hitl/session/{session_id}")
async def api_get_session(session_id: str):
    from backend.database import get_extraction_session
    sess = get_extraction_session(session_id)
    if not sess:
        raise HTTPException(status_code=404, detail="Session not found.")
    return {"status": "success", "data": sess}

@app.get("/api/hitl/session/{session_id}/questions")
async def api_get_session_questions(session_id: str):
    from backend.database import get_questions_by_session
    try:
        questions = get_questions_by_session(session_id)
        return {"status": "success", "questions": questions}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to fetch session questions: {e}")

@app.delete("/api/hitl/session/{session_id}")
async def api_delete_session(session_id: str):
    from backend.database import delete_extraction_session
    try:
        success = delete_extraction_session(session_id)
        if not success:
            raise HTTPException(status_code=404, detail="Session not found.")
        return {"status": "success", "message": "Session deleted."}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to delete session: {e}")

@app.put("/api/questions/{question_id}")
async def api_update_question(question_id: int, payload: EditQuestionRequest):
    from backend.database import update_question_in_db
    try:
        success = update_question_in_db(question_id, payload.dict())
        if not success:
            raise HTTPException(status_code=404, detail="Question not found.")
        return {"status": "success", "message": f"Question {question_id} updated successfully."}
    except Exception as e:
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=f"Failed to update question: {e}")

# Serve Frontend SPA
@app.get("/")
async def serve_index():
    index_path = os.path.join(FRONTEND_DIR, "index.html")
    if os.path.exists(index_path):
        return FileResponse(index_path, headers={"Cache-Control": "no-cache, no-store, must-revalidate"})
    return JSONResponse({"status": "running", "message": "API Backend is running."})

# Serve Frontend static assets
@app.get("/{file_name:path}")
async def serve_frontend_assets(file_name: str):
    file_path = os.path.join(FRONTEND_DIR, file_name)
    if os.path.exists(file_path) and os.path.isfile(file_path):
        return FileResponse(file_path, headers={"Cache-Control": "no-cache, no-store, must-revalidate"})
    index_path = os.path.join(FRONTEND_DIR, "index.html")
    if os.path.exists(index_path):
        return FileResponse(index_path, headers={"Cache-Control": "no-cache, no-store, must-revalidate"})
    raise HTTPException(status_code=404, detail="File not found")

if __name__ == "__main__":
    import uvicorn
    port = int(os.environ.get("PORT", 8000))
    uvicorn.run("backend.main:app", host="0.0.0.0", port=port, reload=True)
