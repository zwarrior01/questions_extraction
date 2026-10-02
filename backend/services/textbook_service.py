"""
Textbook Service for Q-Extract AI.
Handles downloading NCERT / reference physics textbooks (e.g. from Google Drive),
parsing PDF content, chunking into semantic sections, embedding with text-embedding-3-small,
caching vectors in SQLite (textbook_chunk_embeddings), and cross-referencing unmatched
video stretches to propose new syllabus topic definitions.
"""

import os
import re
import json
import urllib.request
import http.cookiejar
from typing import List, Dict, Any, Optional, Tuple

from backend.services.embedding_service import (
    embed_texts,
    cosine_similarity,
    EMBEDDING_MODEL_NAME,
)
from backend.services.extractor import get_llm_client
from backend.services.pdf_text import PdfTextQualityError, extract_pages, text_quality
from backend.services.chunk_verification import embedding_text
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
    chunks = []
    chunk_idx = 0
    current_section = "General / Introduction"

    # Section heading pattern in NCERT / standard physics textbooks
    section_pattern = re.compile(
        r"(?:^|\n)(5\.\d+(?:\.\d+)?\s+[A-Z][A-Za-z0-9\s,\-–—\(\)]+)",
        re.MULTILINE
    )

    # column-aware reading order, symbol-font pages (e.g. Gravitation) repaired; refuse to chunk text that is
    # still unreadable rather than storing and embedding it
    raw_pages, _ = extract_pages(pdf_bytes)
    num_pages = len(raw_pages)
    quality = text_quality(raw_pages)
    if not quality["ok"]:
        raise PdfTextQualityError(quality)

    for p_idx in range(num_pages):
        page_num = p_idx + 1
        page_text = re.sub(r"\s+", " ", raw_pages[p_idx]).strip()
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
    text-embedding-3-small, and persists to SQLite.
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
    model_name: str = "muse-spark-1.3-contributor",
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


# =========================================================================
# TOPIC / SUBTOPIC ATTRIBUTION VIA SECTION HEADERS
# =========================================================================

HEADER_SECTION_REGEX = re.compile(
    r'(?:^|\n|\.\s+)(\d+\.\d+(?:\.\d+)?)\s+([A-Z][A-Za-z0-9\s,\-–—\(\)\'\"]{3,})'
)


def _clean_str(s: str) -> str:
    """Normalize string by keeping only alphanumeric characters in lowercase."""
    return re.sub(r'[^a-z0-9]', '', s.lower())


def _normalize_words(s: str) -> List[str]:
    """Tokenize string into lowercase alphanumeric words longer than 2 chars."""
    return [w for w in re.split(r'[^a-z0-9]+', s.lower()) if len(w) > 2]


def _is_toc_summary_context(text: str) -> bool:
    """
    Heuristic: Multiple section-number patterns appearing close together
    in the same chunk indicates a Table of Contents / chapter overview block,
    not a genuine section start.
    """
    matches = list(HEADER_SECTION_REGEX.finditer(text[:400]))
    valid_sec_nums = []
    for m in matches:
        start_idx = m.start()
        prefix = text[max(0, start_idx - 15):start_idx].lower()
        if 'example' not in prefix and 'table' not in prefix and 'fig' not in prefix:
            valid_sec_nums.append(m.group(1))
    return len(valid_sec_nums) >= 3


def _resolve_header_to_curriculum(
    h_num: str,
    h_title: str,
    topics: List[Dict[str, Any]],
    subtopics: List[Dict[str, Any]]
) -> Tuple[Optional[str], Optional[str], Optional[str], Optional[str]]:
    """
    Matches extracted section number and title against curriculum topics & subtopics.
    Differentiates top-level topics (e.g. '1.2', '1.3') from subtopics (e.g. '1.3.1', '1.6.1')
    based on section number numbering depth.
    Returns (topic_id, subtopic_id, matched_name, match_type).
    """
    num_parts = h_num.strip().split('.')
    is_subtopic = (len(num_parts) >= 3)

    clean_h_num = _clean_str(h_num)
    clean_title = _clean_str(h_title)

    if is_subtopic:
        for s in subtopics:
            s_name = s.get("name", "")
            clean_s = _clean_str(s_name)
            if clean_s.startswith(clean_h_num):
                return s.get("topic_id"), s.get("id"), s_name, "subtopic"
            clean_s_title = re.sub(r'^\d+', '', clean_s)
            prefix_len = min(20, len(clean_s_title))
            if (clean_s_title[:prefix_len] in clean_title) or (clean_title[:prefix_len] in clean_s_title):
                return s.get("topic_id"), s.get("id"), s_name, "subtopic"
    else:
        for t in topics:
            t_name = t.get("name", "")
            clean_t = _clean_str(t_name)
            if clean_t.startswith(clean_h_num):
                return t.get("id"), None, t_name, "topic"
            clean_t_title = re.sub(r'^\d+', '', clean_t)
            prefix_len = min(15, len(clean_t_title))
            if (clean_t_title[:prefix_len] in clean_title) or (clean_title[:prefix_len] in clean_t_title):
                return t.get("id"), None, t_name, "topic"

    return None, None, None, None


def attribute_textbook_chunks_by_section_header(
    chapter_id: str,
    commit_to_db: bool = True,
    chunks_data: Optional[List[Dict[str, Any]]] = None
) -> Dict[str, Any]:
    """
    Attribution state machine:
    1. Fetches all textbook chunks for chapter in document order (by page_start then id/created_at)
       or takes in-memory chunks_data.
    2. Performs a forward-sweep state machine tracking (current_topic_id, current_subtopic_id).
    3. Handles guards:
       a. TOC lists: ignores multi-header summary blocks.
       b. Example/Table/Fig: discards matches with 'Example', 'Table', 'Fig' prefixes.
       c. Exercises/Summary freeze: once 'EXERCISES', 'SUMMARY', or 'POINTS TO PONDER'
          are reached, leaves remaining chunks as chapter-level (topic_id=None, subtopic_id=None).
    4. Updates DB rows when commit_to_db is True.
    """
    if not chapter_id or not str(chapter_id).strip():
        raise ValueError("chapter_id is required.")

    from backend.services.supabase_service import get_supabase_client
    client = get_supabase_client()
    clean_chapter_id = str(chapter_id).strip()

    # Fetch curriculum topics and subtopics for this chapter
    topics_res = client.table("topics").select("id, name").eq("chapter_id", clean_chapter_id).execute()
    topics = topics_res.data or []
    topic_ids = [t["id"] for t in topics]

    subtopics = []
    if topic_ids:
        sub_res = client.table("subtopics").select("id, topic_id, name").in_("topic_id", topic_ids).execute()
        subtopics = sub_res.data or []

    # Get chunks either from parameter or database
    if chunks_data is not None:
        chunks = chunks_data
    else:
        chunks_res = client.table("textbook_chunks")\
            .select("id, page_start, page_end, chunk_text")\
            .eq("chapter_id", clean_chapter_id)\
            .order("page_start")\
            .execute()
        raw_chunks = chunks_res.data or []

        # Sort chunks sequentially within each page using sliding text overlap chaining
        pages: Dict[int, List[Dict[str, Any]]] = {}
        for c in raw_chunks:
            p_num = int(c.get("page_start", 1))
            pages.setdefault(p_num, []).append(c)

        chunks = []
        for p in sorted(pages.keys()):
            p_chunks = pages[p]
            if len(p_chunks) <= 1:
                chunks.extend(p_chunks)
                continue

            def _find_best_chain(remaining: List[Dict[str, Any]], current_chain: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
                if not remaining:
                    return current_chain
                last_txt = current_chain[-1].get("chunk_text") or ""
                best_cand = None
                best_cand_idx = -1
                max_overlap = -1
                for idx_c, cand in enumerate(remaining):
                    cand_txt = cand.get("chunk_text") or ""
                    overlap_len = 0
                    for l in range(15, min(200, len(last_txt), len(cand_txt))):
                        if last_txt[-l:] in cand_txt[:200]:
                            overlap_len = l
                    if overlap_len > max_overlap:
                        max_overlap = overlap_len
                        best_cand = cand
                        best_cand_idx = idx_c
                if best_cand and max_overlap >= 15:
                    return _find_best_chain(remaining[:best_cand_idx] + remaining[best_cand_idx+1:], current_chain + [best_cand])
                return current_chain + remaining

            first_cand_idx = 0
            min_incoming = 999
            for i, c in enumerate(p_chunks):
                c_start = (c.get("chunk_text") or "")[:80]
                incoming = sum(1 for j, other in enumerate(p_chunks) if i != j and c_start in (other.get("chunk_text") or ""))
                if incoming < min_incoming:
                    min_incoming = incoming
                    first_cand_idx = i

            start_c = p_chunks[first_cand_idx]
            rem = p_chunks[:first_cand_idx] + p_chunks[first_cand_idx+1:]
            chunks.extend(_find_best_chain(rem, [start_c]))

    # Default to first topic for early introductory chunks before explicit section headers
    current_topic_id: Optional[str] = topics[0]["id"] if topics else None
    current_subtopic_id: Optional[str] = None
    current_label: str = topics[0]["name"] if topics else "None"
    frozen: bool = False

    unmatched_headers: List[Dict[str, Any]] = []
    breakdown_counts: Dict[str, int] = {}
    topic_chunks_count = 0
    subtopic_chunks_count = 0
    chapter_level_count = 0

    for idx, c in enumerate(chunks):
        txt = c.get("chunk_text") or c.get("text") or ""
        p_start = c.get("page_start") or c.get("page_number", 1)

        # Guard C: Exercises / Summary / Points to Ponder freeze
        if not frozen:
            start_lower = txt[:150].lower()
            if re.search(r'\b(exercises?|summary|points to ponder)\b', start_lower):
                frozen = True
                current_topic_id = None
                current_subtopic_id = None
                current_label = "Chapter-level Exercises/Summary"

        # Check for section headers if not frozen and not inside a TOC summary block
        if not frozen:
            if not _is_toc_summary_context(txt):
                matches = list(HEADER_SECTION_REGEX.finditer(txt[:350]))
                for m in matches:
                    start_idx = m.start()
                    prefix = txt[max(0, start_idx - 15):start_idx].lower()
                    # Guard B: Skip worked examples, tables, figures
                    if 'example' in prefix or 'table' in prefix or 'fig' in prefix:
                        continue

                    num_str = m.group(1)
                    title_str = m.group(2).strip()
                    t_id, s_id, matched_name, m_type = _resolve_header_to_curriculum(
                        num_str, title_str, topics, subtopics
                    )

                    if t_id:
                        # Guard: If this is a repeat of current parent topic header (e.g. running header at top of page)
                        # while already inside a subtopic of that same topic, do not reset the active subtopic
                        if m_type == "topic" and t_id == current_topic_id and current_subtopic_id is not None:
                            continue
                        current_topic_id = t_id
                        current_subtopic_id = s_id
                        current_label = f"{num_str} {matched_name}"
                        break
                    else:
                        unmatched_headers.append({
                            "chunk_index": idx,
                            "page": p_start,
                            "section_num": num_str,
                            "header_text": title_str
                        })

        # Apply resolved attribution
        c["topic_id"] = current_topic_id
        c["subtopic_id"] = current_subtopic_id

        # Update database if requested and chunk has an existing record id
        if commit_to_db and c.get("id"):
            try:
                client.table("textbook_chunks").update({
                    "topic_id": current_topic_id,
                    "subtopic_id": current_subtopic_id
                }).eq("id", c["id"]).execute()
            except Exception as upd_err:
                print(f"[Textbook Attribution Update Warning] Chunk {c['id']}: {upd_err}")

        # Tally counts
        if current_subtopic_id:
            subtopic_chunks_count += 1
            breakdown_counts[current_label] = breakdown_counts.get(current_label, 0) + 1
        elif current_topic_id:
            topic_chunks_count += 1
            breakdown_counts[current_label] = breakdown_counts.get(current_label, 0) + 1
        else:
            chapter_level_count += 1

    return {
        "status": "success",
        "chapter_id": clean_chapter_id,
        "total_chunks": len(chunks),
        "topic_chunks_count": topic_chunks_count,
        "subtopic_chunks_count": subtopic_chunks_count,
        "chapter_level_count": chapter_level_count,
        "unmatched_headers": unmatched_headers,
        "breakdown": breakdown_counts
    }


# =========================================================================
# SUPABASE PGVECTOR TEXTBOOK CHUNKS INGESTION (Phase 1)
# =========================================================================

ENRICHMENT_FIELDS = ("section_number", "check_status", "repaired_by", "formulas", "key_terms", "summary", "figures",
                     "enriched_by")


def _has_enrichment_columns(client) -> bool:
    """True once migration 20260930_textbook_first.sql has added the enrichment columns to textbook_chunks."""
    try:
        client.table("textbook_chunks").select("formulas").limit(1).execute()
        return True
    except Exception:
        return False


def _enrichment_fields(chunk: Dict[str, Any]) -> Dict[str, Any]:
    return {k: chunk.get(k) for k in ENRICHMENT_FIELDS}


def chunk_textbook_for_chapter(chapter_id: str, pdf_bytes: bytes, verify: bool = True,
                               allow_heading_fallback: bool = False) -> Tuple[List[Dict[str, Any]], Dict[str, Any]]:
    """
    Chunks for textbook_chunks, with topic_id assigned by position inside the chapter's outline (textbook-first):
    every chunk lies inside one section, so its topic is known, not guessed from a heading near its start.
    verify: code + Jev + Muse (fallback GPT-6 Luna batch) check the chunks first (chunk_verification); the report is
    saved to data/chunk_reports/<chapter_id>.json.
    Raises PdfTextQualityError when the text is not readable, and ChapterNeedsReview when the outline fails its
    completeness check or the chunk review leaves open questions, so nothing untrusted gets embedded.
    allow_heading_fallback: the old heading-based attribution for books without a usable outline (known to miss
    most sections; only when explicitly asked).
    """
    from backend.services.chapter_sources import get_chapter_record
    from backend.services.chunk_verification import ChapterNeedsReview, save_report, verify_chapter_chunks
    from backend.services.supabase_service import get_chapter_taxonomy
    from backend.services.textbook_outline import build_outline, completeness, outline_chunks, reconcile

    pages, _ = extract_pages(pdf_bytes)
    quality = text_quality(pages)
    if not quality["ok"]:
        raise PdfTextQualityError(quality)
    chapter = get_chapter_record(chapter_id) or {}
    seq = chapter.get("sequence_order")
    outline = build_outline("\n\n".join(pages), seq if str(seq or "").isdigit() else None)
    check = completeness(outline, quality)
    if not check["complete"]:
        if not allow_heading_fallback:
            report = {"chapter": chapter.get("name"), "status": "needs-review", "stage": "outline",
                      "reasons": [f"outline: {b}" for b in check["blockers"]], "warnings": check["warnings"]}
            save_report(chapter_id, report)
            raise ChapterNeedsReview(report)
        chunks = extract_and_chunk_textbook_pdf(pdf_bytes)
        try:
            attribute_textbook_chunks_by_section_header(chapter_id=chapter_id, commit_to_db=False, chunks_data=chunks)
        except Exception as attr_err:
            print(f"[Textbook Chunk Attribution Warning]: {attr_err}")
        return chunks, {"method": "by nearby headings (outline incomplete)", "blockers": check["blockers"]}
    taxonomy = get_chapter_taxonomy(chapter_id)
    rows = reconcile(outline, taxonomy)["rows"]
    chunks = outline_chunks(pages, outline, rows)
    if verify and chunks:
        # the same passages with bold (vector) letters marked as **r**, so the check writes vector formulas
        from backend.services.pdf_text import marked_slices
        marked, _ = extract_pages(pdf_bytes, mark_vectors=True)
        for c, m in zip(chunks, marked_slices([c["chunk_text"] for c in chunks], marked)):
            if m:
                c["marked_text"] = m
    by_id = {t["id"]: t for t in taxonomy}
    subtopics_by_section = {r["number"]: by_id[r["db_topic"]["id"]].get("subtopics") or []
                            for r in rows if r["status"] == "matched" and r["db_topic"]["id"] in by_id}
    info = {"method": "by textbook section", "sections": len([s for s in outline["sections"] if s["start"] is not None]),
            "sections_without_db_topic": [r["number"] for r in rows if r["status"] == "book-only"],
            "warnings": check["warnings"]}
    if verify and chunks:
        chunks, report = verify_chapter_chunks(chapter.get("name") or chapter_id, outline, chunks, subtopics_by_section)
        report.update(stage="chunks", outline_warnings=check["warnings"])
        info.update(verification=report["status"], report=save_report(chapter_id, report),
                    counts=report["counts"], usd=report["cost"].get("total_usd"))
        if report["status"] != "ok":
            raise ChapterNeedsReview(report)
    return chunks, info


def embed_and_store_textbook_chunks_supabase(
    chapter_id: str,
    textbook_url: str,
    force_reembed: bool = False,
    api_key: Optional[str] = None,
    progress_callback: Optional[Any] = None
) -> Dict[str, Any]:
    """
    Downloads/loads PDF from textbook_url, splits text into semantic chunks via
    extract_and_chunk_textbook_pdf(), computes 1536-dim embeddings with OpenAI
    text-embedding-3-small, and stores chunks into Supabase public.textbook_chunks.

    Key guarantees:
    1. Incremental persistence on initial/fresh runs: chunks are inserted into Supabase
       batch-by-batch as they are embedded so partial progress is not lost on network/quota drops.
    2. Safe deletion on force_reembed=True: all new chunk embeddings are computed and
       verified in memory BEFORE deleting old rows, guaranteeing a failed re-embed never
       leaves a chapter with zero chunks.
    3. Respects existing chunks: if chunks exist and force_reembed=False, returns 'already_exists'.
    4. Assigns topic_id by position in the textbook outline (chunk_textbook_for_chapter); falls back to
       section-header parsing only when the outline fails its completeness check.
    5. Refuses to store chunks built from unreadable PDF text (PdfTextQualityError).
    """
    if not chapter_id or not str(chapter_id).strip():
        raise ValueError("chapter_id is required.")
    if not textbook_url or not str(textbook_url).strip():
        raise ValueError("textbook_url is required.")

    from backend.services.supabase_service import get_supabase_client
    from backend.services.embedding_service import embed_texts_openai, OPENAI_EMBEDDING_MODEL

    client = get_supabase_client()
    clean_chapter_id = str(chapter_id).strip()
    clean_url = str(textbook_url).strip()

    # 1. Check existing rows in public.textbook_chunks
    try:
        existing_res = client.table("textbook_chunks") \
            .select("id", count="exact") \
            .eq("chapter_id", clean_chapter_id) \
            .execute()
        existing_count = existing_res.count if existing_res.count is not None else len(existing_res.data or [])
    except Exception as check_err:
        print(f"[Textbook Supabase Check Warning]: {check_err}")
        existing_count = 0

    if existing_count > 0 and not force_reembed:
        if progress_callback:
            progress_callback({
                "stage": "already_exists",
                "progress": 100,
                "chunk_count": existing_count,
                "message": f"Textbook chunks already exist for chapter ({existing_count} chunks). Use force_reembed to replace."
            })
        return {
            "status": "already_exists",
            "chapter_id": clean_chapter_id,
            "chunk_count": existing_count,
            "message": f"Textbook chunks already exist for this chapter ({existing_count} chunks). Set force_reembed=True to re-process."
        }

    # 2. Download / Load PDF
    if progress_callback:
        progress_callback({
            "stage": "downloading",
            "progress": 10,
            "message": "Downloading and caching textbook PDF..."
        })

    pdf_bytes = download_or_load_pdf(clean_url)
    if not pdf_bytes:
        raise RuntimeError(f"Could not load PDF content from URL '{clean_url}'.")

    # 3. Extract & Chunk PDF
    if progress_callback:
        progress_callback({
            "stage": "checking",
            "progress": 15,
            "message": "Reading the textbook, checking its topics against the contents list, and having Muse review "
                       "and enrich every section (usually 2-5 minutes; reruns reuse saved answers)..."
        })

    from backend.services.chunk_verification import ChapterNeedsReview
    try:
        chunks, attribution = chunk_textbook_for_chapter(clean_chapter_id, pdf_bytes)
    except ChapterNeedsReview as needs:
        # nothing was deleted or embedded: say exactly what to look at
        raise RuntimeError("Not embedded, needs review: " + "; ".join(needs.report.get("reasons") or [])
                           + f". Details: backend/data/chunk_reports/{clean_chapter_id}.json") from None
    if not chunks:
        raise RuntimeError(f"Textbook parsed from '{clean_url}' contained 0 text chunks.")
    if progress_callback:
        progress_callback({"stage": "chunking", "progress": 25, "attribution": attribution,
                           "message": f"{len(chunks)} chunks; topics assigned {attribution['method']}"})

    total_chunks = len(chunks)
    batch_size = 50
    enriched_columns = _has_enrichment_columns(client)

    # 4. Ingestion Execution
    if force_reembed and existing_count > 0:
        # ---------------------------------------------------------------------
        # Case A (force_reembed): Generate all embeddings first to confirm success
        # before touching old database rows.
        # ---------------------------------------------------------------------
        all_embeddings: List[List[float]] = []
        for i in range(0, total_chunks, batch_size):
            batch_chunks = chunks[i:i + batch_size]
            batch_texts = [embedding_text(c) for c in batch_chunks]
            batch_embs = embed_texts_openai(batch_texts, api_key=api_key, batch_size=batch_size)
            all_embeddings.extend(batch_embs)
            pct = 25 + int(50 * (len(all_embeddings) / total_chunks))
            if progress_callback:
                progress_callback({
                    "stage": "embedding",
                    "progress": pct,
                    "embedded_count": len(all_embeddings),
                    "total_chunks": total_chunks,
                    "message": f"Generated OpenAI embeddings for {len(all_embeddings)}/{total_chunks} chunks..."
                })

        if len(all_embeddings) != total_chunks:
            raise RuntimeError(f"Embedding count mismatch: {len(all_embeddings)} generated for {total_chunks} chunks.")

        # Delete old rows safely after new embeddings are confirmed ready
        if progress_callback:
            progress_callback({
                "stage": "replacing",
                "progress": 78,
                "message": "Removing previous chunks in Supabase..."
            })
        client.table("textbook_chunks").delete().eq("chapter_id", clean_chapter_id).execute()

        # Insert new rows in batches
        inserted_count = 0
        for i in range(0, total_chunks, batch_size):
            batch_chunks = chunks[i:i + batch_size]
            batch_embs = all_embeddings[i:i + batch_size]
            payload_batch = []
            for c, emb in zip(batch_chunks, batch_embs):
                p_num = int(c.get("page_number", 1))
                payload_batch.append({
                    "chapter_id": clean_chapter_id,
                    "page_start": p_num,
                    "page_end": int(c.get("page_end", p_num)),
                    "chunk_text": c.get("chunk_text", ""),
                    "embedding": emb,
                    "topic_id": c.get("topic_id"),
                    "subtopic_id": c.get("subtopic_id"),
                    **(_enrichment_fields(c) if enriched_columns else {})
                })

            ins_res = client.table("textbook_chunks").insert(payload_batch).execute()
            batch_count = len(ins_res.data) if (ins_res and isinstance(ins_res.data, list) and len(ins_res.data) > 0) else len(payload_batch)
            inserted_count += batch_count
            pct = 78 + int(20 * (inserted_count / total_chunks))
            if progress_callback:
                progress_callback({
                    "stage": "storing",
                    "progress": pct,
                    "inserted_count": inserted_count,
                    "total_chunks": total_chunks,
                    "message": f"Stored {inserted_count}/{total_chunks} chunks in Supabase pgvector..."
                })

    else:
        # ---------------------------------------------------------------------
        # Case B (Fresh run): Incremental embedding and insertion per batch-of-50.
        # Partial progress is preserved if any failure occurs midway.
        # ---------------------------------------------------------------------
        inserted_count = 0
        for i in range(0, total_chunks, batch_size):
            batch_chunks = chunks[i:i + batch_size]
            batch_texts = [embedding_text(c) for c in batch_chunks]
            batch_embs = embed_texts_openai(batch_texts, api_key=api_key, batch_size=batch_size)

            payload_batch = []
            for c, emb in zip(batch_chunks, batch_embs):
                p_num = int(c.get("page_number", 1))
                payload_batch.append({
                    "chapter_id": clean_chapter_id,
                    "page_start": p_num,
                    "page_end": int(c.get("page_end", p_num)),
                    "chunk_text": c.get("chunk_text", ""),
                    "embedding": emb,
                    "topic_id": c.get("topic_id"),
                    "subtopic_id": c.get("subtopic_id"),
                    **(_enrichment_fields(c) if enriched_columns else {})
                })

            ins_res = client.table("textbook_chunks").insert(payload_batch).execute()
            batch_count = len(ins_res.data) if (ins_res and isinstance(ins_res.data, list) and len(ins_res.data) > 0) else len(payload_batch)
            inserted_count += batch_count
            pct = 25 + int(70 * (inserted_count / total_chunks))
            if progress_callback:
                progress_callback({
                    "stage": "embedding_and_storing",
                    "progress": pct,
                    "inserted_count": inserted_count,
                    "total_chunks": total_chunks,
                    "message": f"Embedded and stored {inserted_count}/{total_chunks} chunks in Supabase..."
                })

    if progress_callback:
        progress_callback({
            "stage": "completed",
            "progress": 100,
            "inserted_count": inserted_count,
            "total_chunks": total_chunks,
            "message": f"Successfully completed: {inserted_count} textbook chunks embedded into Supabase pgvector."
        })

    return {
        "status": "success",
        "chapter_id": clean_chapter_id,
        "chunk_count": inserted_count,
        "model_used": OPENAI_EMBEDDING_MODEL,
        "attribution": attribution,
        "message": f"Successfully embedded and stored {inserted_count} textbook chunks into Supabase pgvector "
                   f"(topics assigned {attribution['method']})."
    }
