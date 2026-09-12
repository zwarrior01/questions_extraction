"""
Embeddings service for Q-Extract AI YouTube ingestion (Layer 1 & Layer 2).
Uses Google GenAI models/gemini-embedding-2 (8192 token input context, 3072 dimensions).
Implements per-chapter topic embedding caching, subtopic caching, exponential backoff on 429,
and cosine similarity matrix math.
"""

import os
import time
import math
from typing import List, Dict, Any, Optional
from dotenv import load_dotenv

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
