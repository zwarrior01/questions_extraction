"""
Embeddings service for Q-Extract AI YouTube ingestion (Layer 1 & Layer 2).
Uses Google GenAI models/gemini-embedding-2 (8192 token input context, 3072 dimensions).
Implements per-chapter topic embedding caching, subtopic caching, exponential backoff on 429,
and cosine similarity matrix math.
"""

import os
import time
import math
from typing import List, Dict, Any, Optional, Callable, Tuple
from dotenv import load_dotenv

from backend.services.supabase_service import get_supabase_client

# Load env variables
env_path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), ".env")
load_dotenv(env_path)

# Default embedding model as specified: gemini-embedding-2
EMBEDDING_MODEL_NAME = "models/gemini-embedding-2"

# In-memory caches:
# {chapter_id: {topic_id: [float, ...]}}
_CHAPTER_TOPIC_EMBEDDING_CACHE: Dict[str, Dict[str, List[float]]] = {}
# {topic_id: {subtopic_id: [float, ...]}}
_TOPIC_SUBTOPIC_EMBEDDING_CACHE: Dict[str, Dict[str, List[float]]] = {}


def get_gemini_client(api_key: Optional[str] = None):
    """Initializes Google GenAI Client."""
    from google import genai
    key = api_key or os.getenv("GEMINI_API_KEY")
    if not key:
        raise ValueError("GEMINI_API_KEY is not configured in environment or request.")
    key = key.strip("'\" ")
    return genai.Client(api_key=key)


def format_embedding_prompt(content: str) -> str:
    """
    Format prompt for gemini-embedding-2 classification matching.
    gemini-embedding-2 does not use task_type parameter; task prefix is embedded directly in text.
    """
    clean_text = (content or "").strip()
    return f"task: classification | query: {clean_text}"


def _build_content_object(text: str):
    """Wraps a single text string with classification task prompt inside its own types.Content object."""
    from google.genai import types
    formatted_prompt = format_embedding_prompt(text)
    return types.Content(parts=[types.Part.from_text(text=formatted_prompt)])


def _embed_with_retry(client, model: str, contents, max_retries: int = 6):
    """
    Executes embed_content with exponential backoff on 429 / RESOURCE_EXHAUSTED.
    """
    for attempt in range(max_retries):
        try:
            return client.models.embed_content(
                model=model,
                contents=contents
            )
        except Exception as e:
            err_str = str(e)
            if "429" in err_str or "RESOURCE_EXHAUSTED" in err_str or "Quota" in err_str:
                wait_sec = (2 ** attempt) * 2 + 3  # 5s, 7s, 11s, 19s, 35s, 67s
                print(f"[Embedding Rate Limit 429] Backing off for {wait_sec}s (attempt {attempt + 1}/{max_retries})...")
                time.sleep(wait_sec)
            elif attempt < max_retries - 1 and ("503" in err_str or "500" in err_str or "UNAVAILABLE" in err_str):
                time.sleep(2)
            else:
                raise
    raise RuntimeError(f"Failed to embed content after {max_retries} attempts due to persistent rate limiting.")


def embed_texts(
    texts: List[str],
    api_key: Optional[str] = None,
    batch_size: int = 16
) -> List[List[float]]:
    """
    Embeds a list of texts using models/gemini-embedding-2 with batched synchronous API calls.
    Wraps each input text in its own types.Content object to ensure the Gemini API returns
    one distinct 3072-dimensional embedding per Content item in exact input order in a single request.
    Batches up to `batch_size` (default 16) items per request for optimal throughput and quota safety.
    """
    if not texts:
        return []

    client = get_gemini_client(api_key=api_key)
    all_embeddings: List[List[float]] = []

    for i in range(0, len(texts), batch_size):
        chunk_texts = texts[i:i + batch_size]
        contents = [_build_content_object(t) for t in chunk_texts]

        try:
            res = _embed_with_retry(
                client=client,
                model=EMBEDDING_MODEL_NAME,
                contents=contents
            )

            # Extract embeddings list from response
            if hasattr(res, "embeddings") and res.embeddings:
                if len(res.embeddings) != len(chunk_texts):
                    raise RuntimeError(
                        f"Batch embedding returned {len(res.embeddings)} embeddings for {len(chunk_texts)} contents."
                    )
                for item in res.embeddings:
                    all_embeddings.append(list(item.values))
            elif hasattr(res, "embedding") and res.embedding and len(chunk_texts) == 1:
                all_embeddings.append(list(res.embedding.values))
            else:
                raise RuntimeError(f"Unexpected response structure for batch of {len(chunk_texts)} items: {res}")

        except Exception as batch_err:
            # Fallback to single-item Content calls with retry for this batch
            print(f"Batch embedding fallback for slice [{i}:{i+len(chunk_texts)}]: {batch_err}")
            for single_text in chunk_texts:
                single_content = _build_content_object(single_text)
                res_single = _embed_with_retry(
                    client=client,
                    model=EMBEDDING_MODEL_NAME,
                    contents=single_content
                )
                if hasattr(res_single, "embedding") and res_single.embedding and hasattr(res_single.embedding, "values"):
                    all_embeddings.append(list(res_single.embedding.values))
                elif hasattr(res_single, "embeddings") and res_single.embeddings and len(res_single.embeddings) > 0:
                    all_embeddings.append(list(res_single.embeddings[0].values))
                else:
                    raise RuntimeError(f"Failed single-item embedding fallback for '{single_text[:60]}...'") from batch_err
                time.sleep(0.2)

        # Brief delay between batches to respect API quota
        if i + batch_size < len(texts):
            time.sleep(0.4)

    # Strict length guarantee
    if len(all_embeddings) != len(texts):
        raise RuntimeError(f"Total embeddings generated ({len(all_embeddings)}) does not match input count ({len(texts)}).")

    return all_embeddings


def cosine_similarity(vec_a: List[float], vec_b: List[float]) -> float:
    """
    Computes cosine similarity between two float vectors.
    Returns a value in [-1.0, 1.0].
    """
    if len(vec_a) != len(vec_b):
        raise ValueError(f"Vector dimensions do not match: {len(vec_a)} vs {len(vec_b)}")

    dot_product = sum(a * b for a, b in zip(vec_a, vec_b))
    norm_a = math.sqrt(sum(a * a for a in vec_a))
    norm_b = math.sqrt(sum(b * b for b in vec_b))

    if norm_a == 0.0 or norm_b == 0.0:
        return 0.0

    sim = dot_product / (norm_a * norm_b)
    # Clamp due to floating point inaccuracies
    return max(-1.0, min(1.0, sim))


def compute_similarity_matrix(
    chunks_embeddings: List[List[float]],
    topics_embeddings: List[List[float]]
) -> List[List[float]]:
    """
    Computes pairwise cosine similarity between each chunk embedding and each topic/subtopic embedding.
    Returns an M x N matrix where M = len(chunks) and N = len(topics).
    matrix[i][j] = cosine_similarity(chunk[i], topic[j])
    """
    matrix: List[List[float]] = []
    for chunk_vec in chunks_embeddings:
        row: List[float] = []
        for topic_vec in topics_embeddings:
            row.append(cosine_similarity(chunk_vec, topic_vec))
        matrix.append(row)
    return matrix


def get_or_compute_chapter_topic_embeddings(
    chapter_id: str,
    topics: List[Dict[str, Any]],
    api_key: Optional[str] = None
) -> Dict[str, List[float]]:
    """
    Retrieves or computes topic embeddings for all topics in a chapter.
    Cached in-memory per chapter to avoid re-embedding known topics on repeated calls.
    Returns {topic_id: [float, ...]}.
    """
    global _CHAPTER_TOPIC_EMBEDDING_CACHE

    if chapter_id in _CHAPTER_TOPIC_EMBEDDING_CACHE:
        cached_dict = _CHAPTER_TOPIC_EMBEDDING_CACHE[chapter_id]
        # Verify all requested topics are in cache
        if all(str(t["id"]) in cached_dict for t in topics):
            return cached_dict

    topic_texts: List[str] = []
    topic_ids: List[str] = []

    for t in topics:
        tid = str(t["id"])
        name = t.get("name", "").strip()
        description = t.get("description", "") or ""
        text_repr = f"Topic: {name}. Description: {description.strip()}" if description.strip() else f"Topic: {name}."
        topic_texts.append(text_repr)
        topic_ids.append(tid)

    # Embed all topic descriptions in a single batch
    raw_embeddings = embed_texts(topic_texts, api_key=api_key)

    result_dict: Dict[str, List[float]] = {}
    for tid, emb in zip(topic_ids, raw_embeddings):
        result_dict[tid] = emb

    _CHAPTER_TOPIC_EMBEDDING_CACHE[chapter_id] = result_dict
    return result_dict


def get_or_compute_topic_subtopic_embeddings(
    topic_id: str,
    subtopics: List[Dict[str, Any]],
    api_key: Optional[str] = None
) -> Dict[str, List[float]]:
    """
    Dual-layer cached topic subtopic embeddings (in-memory + SQLite).
    Returns {subtopic_id: [float, ...]}.
    """
    global _TOPIC_SUBTOPIC_EMBEDDING_CACHE

    # 1. In-memory check
    if topic_id in _TOPIC_SUBTOPIC_EMBEDDING_CACHE:
        mem_cache = _TOPIC_SUBTOPIC_EMBEDDING_CACHE[topic_id]
        if all(str(s["id"]) in mem_cache for s in subtopics):
            return mem_cache

    # 2. SQLite check
    try:
        from backend.database import (
            get_topic_subtopic_embeddings_from_cache,
            save_topic_subtopic_embeddings_to_cache
        )
        sqlite_cached = get_topic_subtopic_embeddings_from_cache(topic_id, EMBEDDING_MODEL_NAME)
        if sqlite_cached and all(str(s["id"]) in sqlite_cached for s in subtopics):
            _TOPIC_SUBTOPIC_EMBEDDING_CACHE[topic_id] = sqlite_cached
            return sqlite_cached
    except Exception as sq_err:
        print(f"[Subtopic SQLite Cache Read Notice]: {sq_err}")

    # 3. Compute fresh embeddings
    sub_texts: List[str] = []
    sub_ids: List[str] = []
    sub_text_dict: Dict[str, str] = {}

    for s in subtopics:
        sid = str(s["id"])
        name = s.get("name", "").strip()
        description = s.get("description", "") or ""
        text_repr = f"Subtopic: {name}. Description: {description.strip()}" if description.strip() else f"Subtopic: {name}."
        sub_texts.append(text_repr)
        sub_ids.append(sid)
        sub_text_dict[sid] = text_repr

    raw_embeddings = embed_texts(sub_texts, api_key=api_key)
    res_dict: Dict[str, List[float]] = {}
    for sid, emb in zip(sub_ids, raw_embeddings):
        res_dict[sid] = emb

    # Save to SQLite & memory
    try:
        from backend.database import save_topic_subtopic_embeddings_to_cache
        save_topic_subtopic_embeddings_to_cache(
            topic_id=topic_id,
            embedding_model_version=EMBEDDING_MODEL_NAME,
            subtopic_embeddings=res_dict,
            subtopic_texts=sub_text_dict
        )
    except Exception as sq_save_err:
        print(f"[Subtopic SQLite Cache Save Notice]: {sq_save_err}")

    _TOPIC_SUBTOPIC_EMBEDDING_CACHE[topic_id] = res_dict
    return res_dict


# =========================================================================
# OPENAI EMBEDDING PROVIDER (Project-Wide Standard: text-embedding-3-small)
# =========================================================================

OPENAI_EMBEDDING_MODEL = "text-embedding-3-small"
OPENAI_EMBEDDING_DIMENSIONS = 1536


def get_openai_client(api_key: Optional[str] = None):
    """Initializes OpenAI Client for embedding generation."""
    from openai import OpenAI
    key = api_key or os.getenv("OPENAI_API_KEY")
    if not key:
        raise ValueError("OPENAI_API_KEY is not configured in environment or request.")
    key = key.strip("'\" ")
    return OpenAI(api_key=key)


def embed_texts_openai(
    texts: List[str],
    api_key: Optional[str] = None,
    model: str = OPENAI_EMBEDDING_MODEL,
    batch_size: int = 50,
    max_retries: int = 6
) -> List[List[float]]:
    """
    Embeds a list of texts using OpenAI text-embedding-3-small (1536-dim) with batched
    API calls and exponential backoff on rate limits / 429 errors.
    Returns list of 1536-dimensional float vectors in exact input order.
    """
    if not texts:
        return []

    client = get_openai_client(api_key=api_key)
    all_embeddings: List[List[float]] = []

    for i in range(0, len(texts), batch_size):
        chunk_texts = texts[i:i + batch_size]
        cleaned_chunk = [t.replace("\r\n", " ").replace("\n", " ").strip() or " " for t in chunk_texts]

        for attempt in range(max_retries):
            try:
                res = client.embeddings.create(
                    model=model,
                    input=cleaned_chunk
                )
                for item in res.data:
                    all_embeddings.append(item.embedding)
                break
            except Exception as e:
                err_str = str(e)
                if "429" in err_str or "rate" in err_str.lower() or "quota" in err_str.lower():
                    wait_sec = (2 ** attempt) * 1.5 + 2
                    print(f"[OpenAI Embedding 429 Rate Limit] Backing off for {wait_sec}s (attempt {attempt + 1}/{max_retries})...")
                    time.sleep(wait_sec)
                elif attempt < max_retries - 1:
                    time.sleep(2)
                else:
                    raise

        if i + batch_size < len(texts):
            time.sleep(0.1)

    if len(all_embeddings) != len(texts):
        raise RuntimeError(f"OpenAI embedding count ({len(all_embeddings)}) does not match input count ({len(texts)}).")

    return all_embeddings


# =========================================================================
# PHASE 2: QUESTIONS TABLE EMBEDDING BACKFILL
# =========================================================================

def format_question_for_embedding(q: Dict[str, Any]) -> str:
    """
    Constructs a rich semantic text representation of a question row for embedding.
    Folds in options, matching pairs, blanks hints, context explanations, and correct
    answers depending on question_type.

    Supported question types:
    - mcq: folds in options (A) ... | (B) ...
    - mtf: folds in Column A and Column B text
    - fib: folds in blank hints / word bank keywords
    - tof: folds in explanation context
    - theory / long_answer / subjective: folds in correct_answer if present
    - fallback (map, blank, unknown): question_text + correct_answer if present
    """
    if not isinstance(q, dict):
        return ""

    text = (q.get("question_text") or "").strip()
    q_type = (q.get("question_type") or "").strip().lower()
    qd = q.get("question_data") or {}
    if not isinstance(qd, dict):
        qd = {}

    parts = [text] if text else []

    if q_type == "mcq":
        options = qd.get("options") or q.get("options") or []
        if isinstance(options, list) and options:
            opts_str = " | ".join(
                f"({chr(65+i)}) {str(opt).strip()}"
                for i, opt in enumerate(options)
                if str(opt).strip()
            )
            if opts_str:
                parts.append(f"Options: {opts_str}")

    elif q_type == "mtf":
        col_a_items = qd.get("column_a") or []
        col_b_items = qd.get("column_b") or []
        col_a = [str(item.get("text", "")).strip() for item in col_a_items if isinstance(item, dict) and item.get("text")]
        col_b = [str(item.get("text", "")).strip() for item in col_b_items if isinstance(item, dict) and item.get("text")]
        mtf_parts = []
        if col_a:
            mtf_parts.append(f"Column A: {', '.join(col_a)}")
        if col_b:
            mtf_parts.append(f"Column B: {', '.join(col_b)}")
        if mtf_parts:
            parts.append(" | ".join(mtf_parts))

    elif q_type == "fib":
        blanks = qd.get("blanks") or []
        hints = []
        for b in blanks:
            if isinstance(b, dict):
                h = b.get("hint") or b.get("correct")
                if h and str(h).strip():
                    hints.append(str(h).strip())
        if hints:
            parts.append(f"Keywords: {', '.join(hints)}")

    elif q_type == "tof":
        explanation = qd.get("explanation")
        if explanation and str(explanation).strip():
            parts.append(f"Context: {str(explanation).strip()}")

    elif q_type in ("theory", "long_answer", "subjective"):
        ans = q.get("correct_answer")
        if ans and str(ans).strip():
            parts.append(f"Answer: {str(ans).strip()}")

    else:
        # Fallback for unhandled types (map, blank, or any future type)
        ans = q.get("correct_answer")
        if ans and str(ans).strip():
            parts.append(f"Answer: {str(ans).strip()}")

    result = "\n".join(parts).strip()
    return result or text or "Question"


def backfill_questions_embeddings_supabase(
    api_key: Optional[str] = None,
    batch_size: int = 50,
    max_workers: int = 10,
    progress_callback: Optional[Callable[[Dict[str, Any]], None]] = None
) -> Dict[str, Any]:
    """
    Queries all questions where embedding IS NULL, formats them with
    format_question_for_embedding(), computes 1536-dim embeddings with OpenAI
    text-embedding-3-small, and updates the rows in Supabase.

    Guarantees:
    - Paginated queries to handle >1000 rows.
    - Persists batch-by-batch (50 per batch): partial progress is safe on any interruption.
    - Concurrent row updates across worker threads for fast throughput.
    """
    from backend.services.supabase_service import get_supabase_client
    from concurrent.futures import ThreadPoolExecutor, as_completed

    start_time = time.time()
    client = get_supabase_client()

    if progress_callback:
        progress_callback({
            "stage": "querying",
            "progress": 5,
            "message": "Querying questions where embedding IS NULL from Supabase..."
        })

    # 1. Fetch all questions where embedding is null (paginated)
    unembedded_questions: List[Dict[str, Any]] = []
    page_size = 1000
    offset = 0

    while True:
        res = client.table("questions") \
            .select("id, question_type, question_text, question_data, correct_answer, options") \
            .is_("embedding", "null") \
            .range(offset, offset + page_size - 1) \
            .execute()
        batch_data = res.data or []
        unembedded_questions.extend(batch_data)
        if len(batch_data) < page_size:
            break
        offset += page_size

    total_count = len(unembedded_questions)
    if total_count == 0:
        if progress_callback:
            progress_callback({
                "stage": "completed",
                "progress": 100,
                "processed_count": 0,
                "total_count": 0,
                "message": "All questions in Supabase already have embeddings. Nothing to backfill."
            })
        return {
            "status": "already_completed",
            "total_processed": 0,
            "total_questions": 0,
            "failed_count": 0,
            "failed_rows": [],
            "elapsed_seconds": round(time.time() - start_time, 2),
            "message": "All questions already have embeddings."
        }

    if progress_callback:
        progress_callback({
            "stage": "starting",
            "progress": 10,
            "processed_count": 0,
            "total_count": total_count,
            "message": f"Found {total_count} questions requiring embeddings. Processing in batches of {batch_size}..."
        })

    processed_count = 0
    failed_rows: List[Dict[str, Any]] = []

    # 2. Process in batches of 50
    for i in range(0, total_count, batch_size):
        batch = unembedded_questions[i:i + batch_size]
        batch_texts = [format_question_for_embedding(q) for q in batch]

        # Generate OpenAI embeddings for the batch
        batch_embs = embed_texts_openai(
            texts=batch_texts,
            api_key=api_key,
            model=OPENAI_EMBEDDING_MODEL,
            batch_size=batch_size
        )

        # Update Supabase rows concurrently with automatic retry on transient socket drops
        def update_single_row(item: Tuple[Dict[str, Any], List[float]]):
            q_row, emb = item
            q_id = q_row.get("id")
            last_err = None
            for attempt in range(4):
                try:
                    c = get_supabase_client()
                    c.table("questions").update({"embedding": emb}).eq("id", q_id).execute()
                    return (q_id, True, None)
                except Exception as upd_err:
                    last_err = upd_err
                    if attempt < 3:
                        time.sleep(0.4 * (attempt + 1))
            return (q_id, False, str(last_err))

        items_to_update = list(zip(batch, batch_embs))
        with ThreadPoolExecutor(max_workers=max_workers) as executor:
            future_to_item = {executor.submit(update_single_row, item): item for item in items_to_update}
            for future in as_completed(future_to_item):
                q_id, success, error_msg = future.result()
                if success:
                    processed_count += 1
                else:
                    failed_rows.append({"id": q_id, "error": error_msg})

        # Calculate progress
        pct = 10 + int(88 * (min(i + batch_size, total_count) / total_count))
        if progress_callback:
            progress_callback({
                "stage": "embedding_and_updating",
                "progress": pct,
                "processed_count": processed_count,
                "failed_count": len(failed_rows),
                "total_count": total_count,
                "message": f"Embedded and updated {processed_count}/{total_count} questions ({pct}%)..."
            })

    elapsed = round(time.time() - start_time, 2)
    if progress_callback:
        progress_callback({
            "stage": "completed",
            "progress": 100,
            "processed_count": processed_count,
            "failed_count": len(failed_rows),
            "total_count": total_count,
            "elapsed_seconds": elapsed,
            "message": f"Successfully backfilled embeddings for {processed_count}/{total_count} questions in {elapsed}s."
        })

    return {
        "status": "success",
        "total_processed": processed_count,
        "total_questions": total_count,
        "failed_count": len(failed_rows),
        "failed_rows": failed_rows,
        "elapsed_seconds": elapsed,
        "message": f"Successfully embedded and updated {processed_count}/{total_count} questions in {elapsed}s."
    }


# =========================================================================
# PHASE 3: TOPIC & SUBTOPIC TAXONOMY EMBEDDING
# =========================================================================

def embed_and_store_topic_subtopic_taxonomy(
    chapter_id: Optional[str] = None,
    api_key: Optional[str] = None,
    batch_size: int = 50,
    progress_callback: Optional[Callable[[Dict[str, Any]], None]] = None
) -> Dict[str, Any]:
    """
    Backfills or updates OpenAI text-embedding-3-small (1536-dim) embeddings for topics
    and subtopics in Supabase table `topic_subtopic_embeddings`.

    Table schema:
    - topic row: topic_id = topic.id, subtopic_id = NULL, chapter_id = topic.chapter_id, name = topic.name
    - subtopic row: subtopic_id = subtopic.id, topic_id = subtopic.topic_id (parent), chapter_id = parent_topic.chapter_id, name = subtopic.name

    Idempotent: skips entities that already have an embedding row.
    """
    start_time = time.time()
    sb = get_supabase_client()

    # 1. Fetch Topics
    topics_query = sb.table("topics").select("id, chapter_id, name")
    if chapter_id:
        topics_query = topics_query.eq("chapter_id", chapter_id)
    topics = topics_query.execute().data or []

    topic_map = {t["id"]: t for t in topics}
    topic_ids = list(topic_map.keys())

    # 2. Fetch Subtopics
    subtopics = []
    if chapter_id:
        if topic_ids:
            # Query subtopics under these topics
            sub_res = sb.table("subtopics").select("id, topic_id, name").in_("topic_id", topic_ids).execute()
            subtopics = sub_res.data or []
    else:
        sub_res = sb.table("subtopics").select("id, topic_id, name").execute()
        subtopics = sub_res.data or []

    # Map parent topic_id -> chapter_id for all subtopics
    if not chapter_id:
        # We already have all topics in topic_map
        pass
    else:
        # All topics in topic_map have chapter_id = chapter_id
        pass

    # 3. Check Existing Rows in topic_subtopic_embeddings to ensure idempotency
    existing_query = sb.table("topic_subtopic_embeddings").select("id, topic_id, subtopic_id")
    if chapter_id:
        existing_query = existing_query.eq("chapter_id", chapter_id)
    existing_rows = existing_query.execute().data or []

    existing_topic_ids = {r["topic_id"] for r in existing_rows if r.get("topic_id") and not r.get("subtopic_id")}
    existing_subtopic_ids = {r["subtopic_id"] for r in existing_rows if r.get("subtopic_id")}

    # Filter unembedded
    unembedded_topics = [t for t in topics if t["id"] not in existing_topic_ids]
    unembedded_subtopics = [s for s in subtopics if s["id"] not in existing_subtopic_ids]

    total_to_embed = len(unembedded_topics) + len(unembedded_subtopics)

    if progress_callback:
        progress_callback({
            "stage": "starting",
            "progress": 5,
            "total_topics": len(topics),
            "unembedded_topics": len(unembedded_topics),
            "total_subtopics": len(subtopics),
            "unembedded_subtopics": len(unembedded_subtopics),
            "message": f"Found {len(unembedded_topics)} topics and {len(unembedded_subtopics)} subtopics to embed."
        })

    if total_to_embed == 0:
        elapsed = round(time.time() - start_time, 2)
        return {
            "status": "already_completed",
            "embedded_topics_count": 0,
            "embedded_subtopics_count": 0,
            "total_topics": len(topics),
            "total_subtopics": len(subtopics),
            "elapsed_seconds": elapsed,
            "message": "All topics and subtopics are already embedded in topic_subtopic_embeddings."
        }

    inserted_topics = 0
    inserted_subtopics = 0
    errors: List[str] = []

    # 4. Embed and Insert Topics
    if unembedded_topics:
        for i in range(0, len(unembedded_topics), batch_size):
            chunk = unembedded_topics[i:i + batch_size]
            names = [t.get("name", "").strip() or "Untitled Topic" for t in chunk]
            embs = embed_texts_openai(names, api_key=api_key, batch_size=batch_size)

            rows_to_insert = []
            for t, emb in zip(chunk, embs):
                rows_to_insert.append({
                    "topic_id": t["id"],
                    "subtopic_id": None,
                    "chapter_id": t["chapter_id"],
                    "name": t.get("name", "").strip(),
                    "embedding": emb
                })

            try:
                sb.table("topic_subtopic_embeddings").insert(rows_to_insert).execute()
                inserted_topics += len(rows_to_insert)
            except Exception as ins_err:
                # If batch fails (e.g. duplicate key), insert individually
                for r in rows_to_insert:
                    try:
                        sb.table("topic_subtopic_embeddings").insert(r).execute()
                        inserted_topics += 1
                    except Exception as single_err:
                        errors.append(f"Topic {r['topic_id']} error: {single_err}")

    # 5. Embed and Insert Subtopics
    if unembedded_subtopics:
        for i in range(0, len(unembedded_subtopics), batch_size):
            chunk = unembedded_subtopics[i:i + batch_size]
            names = [s.get("name", "").strip() or "Untitled Subtopic" for s in chunk]
            embs = embed_texts_openai(names, api_key=api_key, batch_size=batch_size)

            rows_to_insert = []
            for s, emb in zip(chunk, embs):
                parent_tid = s.get("topic_id")
                parent_topic = topic_map.get(parent_tid)
                c_id = parent_topic["chapter_id"] if parent_topic else chapter_id

                rows_to_insert.append({
                    "topic_id": None, # exactly one entity: subtopic_id is set, topic_id is NULL
                    "subtopic_id": s["id"],
                    "chapter_id": c_id,
                    "name": s.get("name", "").strip(),
                    "embedding": emb
                })

            try:
                sb.table("topic_subtopic_embeddings").insert(rows_to_insert).execute()
                inserted_subtopics += len(rows_to_insert)
            except Exception as ins_err:
                for r in rows_to_insert:
                    try:
                        sb.table("topic_subtopic_embeddings").insert(r).execute()
                        inserted_subtopics += 1
                    except Exception as single_err:
                        errors.append(f"Subtopic {r['subtopic_id']} error: {single_err}")

    elapsed = round(time.time() - start_time, 2)
    return {
        "status": "success",
        "embedded_topics_count": inserted_topics,
        "embedded_subtopics_count": inserted_subtopics,
        "total_topics": len(topics),
        "total_subtopics": len(subtopics),
        "errors": errors,
        "elapsed_seconds": elapsed,
        "message": f"Successfully embedded {inserted_topics} topics and {inserted_subtopics} subtopics in {elapsed}s."
    }


def embed_and_store_single_taxonomy_entity(
    entity_type: str,
    entity_id: str,
    name: str,
    chapter_id: Optional[str] = None,
    parent_topic_id: Optional[str] = None,
    api_key: Optional[str] = None
) -> Optional[Dict[str, Any]]:
    """
    Embeds a newly created topic or subtopic at creation time using OpenAI text-embedding-3-small (1536-dim)
    and stores it in `topic_subtopic_embeddings`.
    """
    if not entity_id or not name:
        return None

    clean_name = name.strip()
    if not clean_name:
        return None

    sb = get_supabase_client()

    # Generate OpenAI embedding
    embs = embed_texts_openai([clean_name], api_key=api_key)
    if not embs:
        return None
    emb = embs[0]

    if entity_type == "topic":
        row = {
            "topic_id": entity_id,
            "subtopic_id": None,
            "chapter_id": chapter_id,
            "name": clean_name,
            "embedding": emb
        }
    elif entity_type == "subtopic":
        c_id = chapter_id
        if not c_id and parent_topic_id:
            # Query parent topic's chapter_id
            t_res = sb.table("topics").select("chapter_id").eq("id", parent_topic_id).limit(1).execute()
            if t_res.data:
                c_id = t_res.data[0].get("chapter_id")

        row = {
            "topic_id": None,
            "subtopic_id": entity_id,
            "chapter_id": c_id,
            "name": clean_name,
            "embedding": emb
        }
    else:
        return None

    try:
        res = sb.table("topic_subtopic_embeddings").insert(row).execute()
        return res.data[0] if res.data else None
    except Exception as e:
        print(f"[Taxonomy Embed On-Creation Warning] Failed inserting {entity_type} {entity_id}: {e}")
        return None


def backfill_video_subtopic_segments_embeddings(
    api_key: Optional[str] = None,
    batch_size: int = 50,
    progress_callback: Optional[Callable[[Dict[str, Any]], None]] = None
) -> Dict[str, Any]:
    """
    Backfills OpenAI text-embedding-3-small (1536-dim) embeddings into `video_subtopic_segments.embedding`
    for rows where `embedding IS NULL`.

    - Fetches all video_subtopic_segments rows where embedding is null.
    - Embeds each row's description text via embed_texts_openai() in batches.
    - Updates each row's embedding column incrementally.
    - Skips rows with null or empty description gracefully, logging which were skipped.
    - Returns summary of processed, embedded, skipped, failed counts.
    """
    start_time = time.time()
    sb = get_supabase_client()

    # 1. Fetch rows where embedding is null
    query_res = sb.table("video_subtopic_segments").select("id, video_id, topic_id, subtopic_id, description, embedding").is_("embedding", "null").execute()
    rows = query_res.data or []

    total_rows = len(rows)
    if total_rows == 0:
        elapsed = round(time.time() - start_time, 2)
        return {
            "status": "already_completed",
            "total_processed": 0,
            "embedded_count": 0,
            "skipped_count": 0,
            "skipped_details": [],
            "errors": [],
            "elapsed_seconds": elapsed,
            "message": "All video_subtopic_segments rows already have embeddings."
        }

    # 2. Separate rows with valid descriptions vs empty descriptions
    to_embed_rows: List[Dict[str, Any]] = []
    skipped_details: List[Dict[str, Any]] = []

    for r in rows:
        desc = (r.get("description") or "").strip()
        if not desc:
            skipped_details.append({
                "id": r["id"],
                "video_id": r.get("video_id"),
                "reason": "Missing or empty description"
            })
        else:
            to_embed_rows.append(r)

    if progress_callback:
        progress_callback({
            "stage": "starting",
            "total_null_rows": total_rows,
            "to_embed_count": len(to_embed_rows),
            "skipped_count": len(skipped_details),
            "message": f"Found {total_rows} rows without embeddings. {len(to_embed_rows)} to embed, {len(skipped_details)} skipped (empty description)."
        })

    embedded_count = 0
    errors: List[str] = []

    # 3. Batch embed and update
    for i in range(0, len(to_embed_rows), batch_size):
        chunk = to_embed_rows[i:i + batch_size]
        texts = [r["description"].strip() for r in chunk]

        try:
            embs = embed_texts_openai(texts, api_key=api_key, batch_size=batch_size)
            for r, emb in zip(chunk, embs):
                try:
                    sb.table("video_subtopic_segments").update({"embedding": emb}).eq("id", r["id"]).execute()
                    embedded_count += 1
                except Exception as update_err:
                    err_msg = f"Failed to update segment id={r['id']}: {update_err}"
                    print(f"[Backfill Segment Embed Warning] {err_msg}")
                    errors.append(err_msg)
        except Exception as emb_batch_err:
            err_msg = f"Failed batch embedding for chunk {i}-{i+len(chunk)}: {emb_batch_err}"
            print(f"[Backfill Segment Embed Error] {err_msg}")
            errors.append(err_msg)

        if progress_callback:
            progress_callback({
                "stage": "progress",
                "processed": min(i + batch_size, len(to_embed_rows)),
                "total": len(to_embed_rows),
                "embedded_count": embedded_count
            })

    elapsed = round(time.time() - start_time, 2)
    return {
        "status": "success",
        "total_processed": total_rows,
        "embedded_count": embedded_count,
        "skipped_count": len(skipped_details),
        "skipped_details": skipped_details,
        "errors": errors,
        "elapsed_seconds": elapsed,
        "message": f"Successfully embedded {embedded_count} segments, skipped {len(skipped_details)}, errors: {len(errors)} in {elapsed}s."
    }


