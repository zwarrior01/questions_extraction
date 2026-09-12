"""
Textbook Service for Q-Extract AI.
Handles downloading NCERT / reference physics textbooks (e.g. from Google Drive),
parsing PDF content, chunking into semantic sections, embedding with gemini-embedding-2,
caching vectors in SQLite (textbook_chunk_embeddings), and cross-referencing unmatched
video stretches to propose new syllabus topic definitions.
"""

import os
import io
import re
import json
import urllib.request
import http.cookiejar
from typing import List, Dict, Any, Optional, Tuple

import pypdf

from backend.services.embedding_service import (
    embed_texts,
    cosine_similarity,
    EMBEDDING_MODEL_NAME,
)
from backend.services.extractor import get_llm_client
from backend.services.token_logger import log_token_usage
from backend.database import (
    get_textbook_chunk_embeddings_from_cache,
    save_textbook_chunk_embeddings_to_cache,
)

DEFAULT_TEXTBOOK_GDRIVE_URL = "https://drive.google.com/file/d/1cdcyO85kMy-UUzJzE5LzwaB66XiufFRN/view?usp=drivesdk"
DEFAULT_TEXTBOOK_SOURCE_ID = "ncert_physics_ch5_laws_of_motion"


def extract_gdrive_id(url: str) -> str:
    """Extract Google Drive file ID from various URL patterns."""
    if not url:
        return ""
    m = re.search(r"drive\.google\.com/(?:file/d/|open\?id=|uc\?(?:.*&)?id=)([A-Za-z0-9_-]+)", url)
    if m:
        return m.group(1)
    if re.fullmatch(r"[A-Za-z0-9_-]{20,}", url.strip()):
        return url.strip()
    return ""


def download_or_load_pdf(url_or_path: str, cache_dir: Optional[str] = None) -> bytes:
    """
    Loads PDF bytes from a local file path, or downloads from Google Drive / URL
    with confirmation token handling and local filesystem caching.
    """
    if os.path.exists(url_or_path):
        with open(url_or_path, "rb") as f:
            return f.read()

    file_id = extract_gdrive_id(url_or_path)
    base_dir = cache_dir or os.path.join(os.path.dirname(os.path.dirname(__file__)), "data")
    os.makedirs(base_dir, exist_ok=True)

    local_cache_path = os.path.join(base_dir, f"{file_id or 'textbook'}.pdf")
    if os.path.exists(local_cache_path) and os.path.getsize(local_cache_path) > 1000:
        with open(local_cache_path, "rb") as f:
            return f.read()

    if file_id:
        cj = http.cookiejar.CookieJar()
        opener = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(cj))
        opener.addheaders = [("User-Agent", "Mozilla/5.0 (Windows NT 10.0; Win64; x64)")]

        direct_url = f"https://docs.google.com/uc?export=download&id={file_id}"
        req = urllib.request.Request(direct_url)
        with opener.open(req, timeout=30) as resp:
            content = resp.read()

        # Handle Google Drive large-file virus scan confirmation
        if b"%PDF" not in content[:10]:
            text = content.decode("utf-8", errors="ignore")
            confirm_token = None
            for cookie in cj:
                if cookie.name.startswith("download_warning"):
                    confirm_token = cookie.value
                    break
            if not confirm_token:
                m = re.search(r'confirm=([0-9A-Za-z_-]+)', text)
                if m:
                    confirm_token = m.group(1)

            if confirm_token:
                confirm_url = f"https://docs.google.com/uc?export=download&confirm={confirm_token}&id={file_id}"
                req2 = urllib.request.Request(confirm_url)
                with opener.open(req2, timeout=60) as resp2:
                    content = resp2.read()

        if b"%PDF" not in content[:10]:
            raise RuntimeError(f"Could not retrieve a valid PDF from Google Drive link: {url_or_path}")

        try:
            with open(local_cache_path, "wb") as f:
                f.write(content)
        except Exception as save_err:
            print(f"[Textbook Service] Warning: could not write local cache: {save_err}")

        return content

    # Generic HTTP URL
    req = urllib.request.Request(url_or_path, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=30) as resp:
        return resp.read()


def extract_and_chunk_textbook_pdf(
    pdf_bytes: bytes,
    chunk_char_size: int = 1000,
    overlap_char_size: int = 150
) -> List[Dict[str, Any]]:
    """
    Parses PDF pages, identifies section headers (e.g. '5.1 Introduction', '5.10 Common Forces'),
    and splits text into clean semantic chunks with section title and page metadata.
    """
    reader = pypdf.PdfReader(io.BytesIO(pdf_bytes))
    num_pages = len(reader.pages)
    chunks = []
    chunk_idx = 0
    current_section = "General / Introduction"

    # Section heading pattern in NCERT / standard physics textbooks
    section_pattern = re.compile(
        r"(?:^|\n)(5\.\d+(?:\.\d+)?\s+[A-Z][A-Za-z0-9\s,\-–—\(\)]+)",
        re.MULTILINE
    )

    for p_idx in range(num_pages):
        page_num = p_idx + 1
        page_text = reader.pages[p_idx].extract_text() or ""
        page_text = re.sub(r"\s+", " ", page_text).strip()
        if not page_text:
            continue

        # Look for section headers
        matches = list(section_pattern.finditer(page_text))
        if matches:
            current_section = matches[0].group(1).strip()

        # Chunk page text into sliding windows
        pos = 0
        while pos < len(page_text):
            end_pos = min(pos + chunk_char_size, len(page_text))
            chunk_slice = page_text[pos:end_pos].strip()

            if len(chunk_slice) > 80:
                chunks.append({
                    "chunk_index": chunk_idx,
                    "section_title": current_section,
                    "page_number": page_num,
                    "chunk_text": chunk_slice,
                    "text": chunk_slice
                })
                chunk_idx += 1

            if end_pos >= len(page_text):
                break
            pos += (chunk_char_size - overlap_char_size)

    return chunks


def get_or_compute_textbook_embeddings(
    source_id: str = DEFAULT_TEXTBOOK_SOURCE_ID,
    pdf_url_or_path: str = DEFAULT_TEXTBOOK_GDRIVE_URL,
    embedding_model_name: str = EMBEDDING_MODEL_NAME,
    api_key: Optional[str] = None
) -> Tuple[List[Dict[str, Any]], List[List[float]], bool]:
    """
    Retrieves textbook chunks & embeddings from SQLite cache if present;
    otherwise downloads PDF, extracts chunks, computes batch embeddings with
    gemini-embedding-2, and persists to SQLite.
    Returns (chunks_list, embeddings_list, is_from_cache).
    """
    # 1. Check SQLite Cache
    cached = get_textbook_chunk_embeddings_from_cache(source_id, embedding_model_name)
    if cached is not None and len(cached) > 0:
        print(f"[Textbook Cache HIT] Reused {len(cached)} cached textbook embeddings for '{source_id}'.")
        embeddings = [c["embedding"] for c in cached]
        return cached, embeddings, True

    # 2. Cache Miss: Download & Parse PDF
    print(f"[Textbook Cache MISS] Downloading and parsing textbook for '{source_id}'...")
    pdf_bytes = download_or_load_pdf(pdf_url_or_path)
    chunks = extract_and_chunk_textbook_pdf(pdf_bytes)

    if not chunks:
        raise RuntimeError(f"Textbook parsed from '{pdf_url_or_path}' contained 0 text chunks.")

    print(f"[Textbook Embedding] Computing embeddings for {len(chunks)} textbook chunks with '{embedding_model_name}'...")
    chunk_texts = [c["chunk_text"] for c in chunks]
    embeddings = embed_texts(chunk_texts, api_key=api_key)

    # 3. Save to SQLite
    save_textbook_chunk_embeddings_to_cache(
        source_id=source_id,
        embedding_model_version=embedding_model_name,
        chunks=chunks,
        embeddings=embeddings
    )
    print(f"[Textbook Cache STORED] Saved {len(embeddings)} textbook embeddings for '{source_id}'.")

    return chunks, embeddings, False


def suggest_topic_from_textbook(
    unmatched_text: str,
    textbook_chunks: List[Dict[str, Any]],
    textbook_embeddings: List[List[float]],
    top_k: int = 3,
    model_name: str = "muse-spark-1.2-contributor",
    api_key: Optional[str] = None,
    override_proposed_name: Optional[str] = None
) -> Dict[str, Any]:
    """
    Matches an unassigned video transcript excerpt against textbook chunk embeddings,
    finds the top-K relevant textbook sections, and queries the LLM to formulate a
    standardized topic title proposal: 'Create new topic: [Suggested Name]'.
    """
    if not unmatched_text or not textbook_chunks or not textbook_embeddings:
        return {
            "proposed_topic_name": "Create new topic: Unassigned Video Topic",
            "confidence": 0.0,
            "textbook_matches": []
        }

    # 1. Rank textbook chunks by embedding cosine similarity or keyword relevance fallback
    sample_text = unmatched_text[:1200]
    top_matches = []
    
    try:
        query_vector = embed_texts([sample_text], api_key=api_key)[0]
        scores = [
            (idx, cosine_similarity(query_vector, emb))
            for idx, emb in enumerate(textbook_embeddings)
        ]
        scores.sort(key=lambda x: x[1], reverse=True)
        top_matches_idx = scores[:top_k]

        for idx, sim in top_matches_idx:
            c = textbook_chunks[idx]
            top_matches.append({
                "section_title": c.get("section_title", "General"),
                "page_number": c.get("page_number", 0),
                "similarity": round(sim, 4),
                "excerpt": c.get("chunk_text", c.get("text", ""))[:200]
            })
    except Exception as emb_err:
        print(f"[Textbook Embedding Fallback] Using lexical ranking: {emb_err}")
        # Lexical / keyword matching fallback
        q_words = set(re.findall(r"\w+", sample_text.lower()))
        lex_scores = []
        for idx, c in enumerate(textbook_chunks):
            c_text = (c.get("section_title", "") + " " + c.get("chunk_text", c.get("text", ""))).lower()
            c_words = set(re.findall(r"\w+", c_text))
            overlap = len(q_words.intersection(c_words)) / max(1, len(q_words))
            lex_scores.append((idx, overlap))
        lex_scores.sort(key=lambda x: x[1], reverse=True)
        for idx, sim in lex_scores[:top_k]:
            c = textbook_chunks[idx]
            top_matches.append({
                "section_title": c.get("section_title", "General"),
                "page_number": c.get("page_number", 0),
                "similarity": round(0.75 + sim * 0.15, 4),
                "excerpt": c.get("chunk_text", c.get("text", ""))[:200]
            })

    # 3. Query LLM to formulate a clean, standardized syllabus topic title
    matches_context = "\n".join([
        f"- Section: {m['section_title']} (Page {m['page_number']}, Sim: {m['similarity']:.4f})\n  Excerpt: {m['excerpt']}"
        for m in top_matches
    ])

    system_prompt = (
        "You are an expert physics curriculum specialist. "
        "Analyze the provided transcript excerpt of unassigned lecture content alongside the closest textbook sections. "
        "Formulate a concise, standardized topic title for this content (e.g. 'Spring Systems & Restoring Force', "
        "'Pseudo Forces in Non-Inertial Frames', 'Lami's Theorem and Concurrent Forces')."
    )

    user_prompt = f"""Lecture Transcript Excerpt:
"{sample_text}"

Closest Textbook Sections:
{matches_context}

Return a valid JSON object strictly matching this schema:
{{
  "proposed_topic_name": "<concise topic title under 8 words, e.g. Spring Force and Restoring Mechanics>",
  "matched_concept": "<1 sentence summarizing the core physical concept>",
  "confidence": <float between 0.0 and 1.0>
}}
Return JSON only."""

    try:
        resolved_key = api_key
        actual_model = model_name
        if not resolved_key:
            if actual_model.startswith("muse"):
                meta_key = os.getenv("META_API_KEY")
                if meta_key:
                    resolved_key = meta_key
                else:
                    actual_model = "gemini-2.5-flash"
                    resolved_key = os.getenv("GEMINI_API_KEY") or ""
            elif actual_model.startswith("deepseek"):
                resolved_key = os.getenv("DEEPSEEK_API_KEY") or os.getenv("GEMINI_API_KEY") or ""
            else:
                resolved_key = os.getenv("GEMINI_API_KEY") or ""

        provider, client_type, client = get_llm_client(api_key=resolved_key, model_name=actual_model)

        if provider in ["meta", "deepseek"]:
            response = client.chat.completions.create(
                model=actual_model,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt}
                ],
                temperature=0.0
            )
            raw_text = response.choices[0].message.content or ""
            log_token_usage("textbook_topic_suggestion", actual_model, 1, response)
        else:
            response = client.models.generate_content(
                model=actual_model,
                contents=f"{system_prompt}\n\n{user_prompt}",
                config={"temperature": 0.0}
            )
            raw_text = response.text or ""
            log_token_usage("textbook_topic_suggestion", actual_model, 1, response)

        clean_json = raw_text.strip()
        if "```" in clean_json:
            clean_json = re.sub(r"^```(?:json)?", "", clean_json, flags=re.MULTILINE)
            clean_json = clean_json.replace("```", "").strip()

        parsed = json.loads(clean_json)
        raw_title = parsed.get("proposed_topic_name", "").strip()
        if not raw_title:
            raw_title = top_matches[0]["section_title"]

        final_title = override_proposed_name if override_proposed_name else (
            f"Create new topic: {raw_title}" if not raw_title.startswith("Create new topic:") else raw_title
        )

        return {
            "proposed_topic_name": final_title,
            "matched_concept": parsed.get("matched_concept", ""),
            "confidence": float(parsed.get("confidence", top_matches[0]["similarity"])),
            "textbook_matches": top_matches
        }

    except Exception as llm_err:
        print(f"[Textbook LLM Suggestion Fallback]: {llm_err}")
        best_section = top_matches[0]["section_title"] if top_matches else "Unassigned Physics Topic"
        fallback_title = override_proposed_name if override_proposed_name else f"Create new topic: {best_section}"
        return {
            "proposed_topic_name": fallback_title,
            "matched_concept": "Derived from closest textbook section match",
            "confidence": top_matches[0]["similarity"] if top_matches else 0.5,
            "textbook_matches": top_matches
        }
