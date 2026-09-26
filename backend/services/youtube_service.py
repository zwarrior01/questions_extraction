"""
YouTube transcript & embedding-based topic localization service for Q-Extract AI.
Implements Layer 1 of qextract-youtube-ingestion-spec-v2-addendum.md:
- Transcript chunking (5–8 min windows)
- text-embedding-3-small embeddings with per-chapter caching
- Hysteresis (two-threshold) boundary detection
- Non-contiguous topic occurrence detection
- Recursive zoom-in on crossing boundaries
- Scoped LLM precision transition pass
- Fail-proof handling for unmatched content (<2m merge, >=2m flag)
"""

import os
import re
import json
from typing import List, Dict, Any, Optional, Tuple
from youtube_transcript_api import (
    YouTubeTranscriptApi,
    TranscriptsDisabled,
    NoTranscriptFound,
    VideoUnavailable,
    InvalidVideoId,
    IpBlocked,
    RequestBlocked,
    YouTubeTranscriptApiException,
)

from backend.services.embedding_service import (
    embed_texts,
    get_or_compute_chapter_topic_embeddings,
    get_or_compute_topic_subtopic_embeddings,
    cosine_similarity,
    compute_similarity_matrix,
    EMBEDDING_MODEL_NAME,
)
from backend.services.supabase_service import get_subtopics
from backend.services.extractor import get_llm_client
from backend.services.token_logger import log_token_usage
from backend.database import (
    save_video_transcript,
    get_saved_video_transcript,
    get_video_chunk_embeddings_from_cache,
    save_video_chunk_embeddings_to_cache,
)

# Configuration Defaults
DEFAULT_CHUNK_DURATION_SECONDS = 360    # 6 minutes (~1.2k tokens, well inside text-embedding-3-small's 8k limit)
DEFAULT_SUBTOPIC_CHUNK_DURATION_SECONDS = 75  # 75 seconds (appropriate for subtopic granularity, 60–90s)
DEFAULT_MIN_RUN_LENGTH = 2              # Minimum consecutive chunks agreeing on a topic to confirm a topic switch
DEFAULT_LOW_MARGIN_THRESHOLD = 0.008    # Margin below which a chunk is flagged as near a transition (seed for zoom-in)
DEFAULT_STANDALONE_MARGIN_THRESHOLD = 0.006  # Margin threshold at or above which single chunks stand alone without being smoothed away
DEFAULT_OSCILLATION_MARGIN_THRESHOLD = 0.005  # Margin threshold below which chunks in rapid oscillation are flagged as off-syllabus
DEFAULT_MIN_OSCILLATION_CHUNKS = 3      # Minimum contiguous unstable chunks alternating topics to trigger unmatched stretch
DEFAULT_UNMATCHED_Z_SCORE = 2.0         # Z-score cutoff below global/topic mean for off-syllabus detection
MIN_UNMATCHED_DURATION_SECONDS = 120    # 2 minutes (cutoff for unassigned syllabus content)



# =========================================================================
# STAGE 0 — TRANSCRIPT FETCHING & URL PARSING
# =========================================================================

def extract_video_id(url_or_id: str) -> str:
    """
    Extract the 11-character YouTube video ID from various URL formats
    or validate a bare video ID string.
    """
    if not url_or_id or not isinstance(url_or_id, str):
        raise ValueError("Video URL or ID is required.")

    cleaned = url_or_id.strip()

    patterns = [
        r"(?:youtube\.com/watch\?(?:.*&)?v=)([A-Za-z0-9_-]{11})",
        r"(?:youtu\.be/)([A-Za-z0-9_-]{11})",
        r"(?:youtube\.com/embed/)([A-Za-z0-9_-]{11})",
        r"(?:youtube\.com/shorts/)([A-Za-z0-9_-]{11})",
        r"(?:youtube\.com/live/)([A-Za-z0-9_-]{11})",
    ]
    for pattern in patterns:
        match = re.search(pattern, cleaned)
        if match:
            return match.group(1)

    if re.fullmatch(r"[A-Za-z0-9_-]{11}", cleaned):
        return cleaned

    raise ValueError(f"Could not extract a valid YouTube video ID from: '{cleaned}'")


def format_timestamp(seconds: float, include_millis: bool = False) -> str:
    """
    Convert seconds float to human-readable HH:MM:SS or MM:SS format.
    """
    if seconds < 0:
        seconds = 0.0

    h = int(seconds // 3600)
    m = int((seconds % 3600) // 60)
    s = int(seconds % 60)

    if include_millis:
        millis = int((seconds - int(seconds)) * 10)
        if h > 0:
            return f"{h:02d}:{m:02d}:{s:02d}.{millis}"
        return f"{m:02d}:{s:02d}.{millis}"

    if h > 0:
        return f"{h:02d}:{m:02d}:{s:02d}"
    return f"{m:02d}:{s:02d}"


def fetch_youtube_transcript(url_or_id: str, languages: Optional[List[str]] = None) -> Dict[str, Any]:
    """
    Fetch and format timestamped transcript for a YouTube video.
    """
    video_id = extract_video_id(url_or_id)
    lang_list = languages if languages else ["en", "hi", "en-IN"]

    try:
        api = YouTubeTranscriptApi()
        try:
            transcript = api.fetch(video_id, languages=lang_list)
        except (NoTranscriptFound, Exception):
            transcript = api.fetch(video_id)

    except Exception as e:
        # Check if we already have this transcript persisted locally in SQLite
        saved = get_saved_video_transcript(video_id)
        if saved and saved.get("snippets"):
            print(f"[SQLite Transcript Cache HIT] Reused {len(saved['snippets'])} segments for video '{video_id}'.")
            return saved

        if isinstance(e, TranscriptsDisabled):
            raise RuntimeError("Captions and transcripts are disabled for this video by the creator.")
        elif isinstance(e, NoTranscriptFound):
            raise RuntimeError("No captions or transcripts were found for this video in the supported languages.")
        elif isinstance(e, VideoUnavailable):
            raise RuntimeError("This YouTube video is unavailable, private, or has been removed.")
        elif isinstance(e, InvalidVideoId):
            raise ValueError(f"'{video_id}' is not a valid YouTube video ID.")
        elif isinstance(e, (IpBlocked, RequestBlocked)):
            raise RuntimeError("YouTube temporarily blocked the caption request from this server IP. (Bot challenge / rate limit).")
        elif isinstance(e, YouTubeTranscriptApiException):
            raise RuntimeError(f"YouTube transcript error: {str(e)}")
        else:
            raise RuntimeError(f"Failed to retrieve transcript: {str(e)}")

    snippets = []
    total_duration = 0.0

    for snippet in transcript:
        text = (snippet.text or "").strip()
        start = float(snippet.start)
        duration = float(snippet.duration)
        end = start + duration
        if end > total_duration:
            total_duration = end

        snippets.append({
            "start": round(start, 2),
            "duration": round(duration, 2),
            "formatted_start": format_timestamp(start),
            "text": text
        })

    if not snippets:
        # Check SQLite fallback before failing
        saved = get_saved_video_transcript(video_id)
        if saved and saved.get("snippets"):
            return saved
        raise RuntimeError("Video transcript was retrieved but contained 0 text segments.")

    result_data = {
        "video_id": video_id,
        "video_url": f"https://www.youtube.com/watch?v={video_id}",
        "total_segments": len(snippets),
        "total_duration_seconds": round(total_duration, 2),
        "total_duration_formatted": format_timestamp(total_duration),
        "snippets": snippets
    }

    # Persist raw transcript to local SQLite database
    try:
        save_video_transcript(video_id, result_data)
    except Exception as save_err:
        print(f"[SQLite Transcript] Warning: could not persist transcript: {save_err}")

    return result_data


# =========================================================================
# LAYER 1 — EMBEDDING-BASED TOPIC LOCALIZATION (ADDENDUM V2)
# =========================================================================

def chunk_transcript(
    snippets: List[Dict[str, Any]],
    chunk_duration_sec: int = DEFAULT_CHUNK_DURATION_SECONDS
) -> List[Dict[str, Any]]:
    """
    Step 1: Chunk the transcript into fixed-size time windows (e.g. 5–8 minutes).
    Returns list of chunk objects with start, end, aggregated text, and snippet range indices.
    """
    if not snippets:
        return []

    total_duration = max(s["start"] + s.get("duration", 0) for s in snippets)
    chunks = []
    current_chunk_start = 0.0
    chunk_idx = 0

    while current_chunk_start < total_duration or chunk_idx == 0:
        current_chunk_end = current_chunk_start + chunk_duration_sec
        # Collect snippets in this time interval
        chunk_snippets = [
            (i, s) for i, s in enumerate(snippets)
            if s["start"] >= current_chunk_start and s["start"] < current_chunk_end
        ]

        # If no snippets in this exact window, grab nearest if within range
        if not chunk_snippets:
            # Check if any snippets remain after current_chunk_start
            remaining = [(i, s) for i, s in enumerate(snippets) if s["start"] >= current_chunk_start]
            if remaining:
                chunk_snippets = [remaining[0]]
            else:
                break

        start_time = chunk_snippets[0][1]["start"]
        end_time = max(s[1]["start"] + s[1].get("duration", 0) for s in chunk_snippets)
        combined_text = " ".join(s[1]["text"] for s in chunk_snippets).strip()
        snippet_indices = [s[0] for s in chunk_snippets]

        chunks.append({
            "chunk_index": chunk_idx,
            "start_time": round(start_time, 2),
            "end_time": round(end_time, 2),
            "formatted_start": format_timestamp(start_time),
            "formatted_end": format_timestamp(end_time),
            "duration_seconds": round(end_time - start_time, 2),
            "text": combined_text,
            "snippet_indices": snippet_indices
        })

        chunk_idx += 1
        current_chunk_start = current_chunk_end

    return chunks


def get_or_compute_video_chunk_embeddings(
    video_id: str,
    chunks: List[Dict[str, Any]],
    chunk_duration_sec: int = DEFAULT_CHUNK_DURATION_SECONDS,
    embedding_model_name: str = EMBEDDING_MODEL_NAME,
    api_key: Optional[str] = None
) -> Tuple[List[List[float]], bool]:
    """
    Retrieves chunk embeddings for a video from the SQLite cache table or
    computes them via OpenAI batch embedding and saves to cache.
    Returns (embeddings_list, is_from_cache).
    """
    if not chunks:
        return [], False

    # 1. Check local SQLite cache table
    cached_entries = get_video_chunk_embeddings_from_cache(
        video_id=video_id,
        embedding_model_version=embedding_model_name,
        chunk_duration_seconds=chunk_duration_sec
    )

    if cached_entries is not None and len(cached_entries) == len(chunks):
        print(
            f"[Chunk Cache HIT] Reused {len(cached_entries)} cached embeddings for video '{video_id}' "
            f"(model: '{embedding_model_name}', chunk_duration: {chunk_duration_sec}s). Skipped embedding API call."
        )
        embeddings = [entry["embedding"] for entry in cached_entries]
        return embeddings, True

    # 2. Cache Miss: Compute fresh embeddings via batch API
    print(
        f"[Chunk Cache MISS] Computing fresh embeddings for {len(chunks)} chunks of video '{video_id}' "
        f"(model: '{embedding_model_name}', chunk_duration: {chunk_duration_sec}s)..."
    )
    chunk_texts = [c["text"] for c in chunks]
    fresh_embeddings = embed_texts(chunk_texts, api_key=api_key)

    # 3. Store in SQLite cache
    save_video_chunk_embeddings_to_cache(
        video_id=video_id,
        embedding_model_version=embedding_model_name,
        chunk_duration_seconds=chunk_duration_sec,
        chunks=chunks,
        embeddings=fresh_embeddings
    )
    print(f"[Chunk Cache STORED] Saved {len(fresh_embeddings)} chunk embeddings to SQLite for video '{video_id}'.")

    return fresh_embeddings, False


def smooth_topic_assignments(
    assignments: List[int],
    chunk_margins: List[float],
    similarity_matrix: List[List[float]],
    num_topics: int,
    min_run_length: int = DEFAULT_MIN_RUN_LENGTH,
    standalone_margin_threshold: float = DEFAULT_STANDALONE_MARGIN_THRESHOLD,
    preserve_initial_run: bool = True
) -> List[int]:

    """
    Confidence-aware smoothing:
    1. Single-chunk flip smoothing: [A, B, A] -> [A, A, A] ONLY if chunk_margins[i] < standalone_margin_threshold.
       If B has high confidence margin (>= standalone_margin_threshold), keep B!
    2. Short-run smoothing: if a run has length < min_run_length:
       - If any chunk in the run has high margin (>= standalone_margin_threshold), preserve it as a valid standalone window!
       - If all chunks have low margin (< standalone_margin_threshold), merge with neighboring topic that has higher similarity.
    """
    n = len(assignments)
    if n <= 1:
        return list(assignments)

    smoothed = list(assignments)

    # Pass 1: Eliminate single-chunk flips if low margin: [A, B, A] -> [A, A, A]
    for i in range(1, n - 1):
        if smoothed[i] != smoothed[i - 1] and smoothed[i - 1] == smoothed[i + 1]:
            if chunk_margins[i] < standalone_margin_threshold:
                smoothed[i] = smoothed[i - 1]

    # Pass 2: Iteratively handle short runs < min_run_length
    if min_run_length > 1:
        changed = True
        iterations = 0
        while changed and iterations < 5:
            changed = False
            iterations += 1
            # Build current contiguous runs
            runs = []
            cur_val = smoothed[0]
            cur_len = 1
            cur_indices = [0]
            for i in range(1, n):
                if smoothed[i] == cur_val:
                    cur_len += 1
                    cur_indices.append(i)
                else:
                    runs.append((cur_val, cur_len, cur_indices))
                    cur_val = smoothed[i]
                    cur_len = 1
                    cur_indices = [i]
            runs.append((cur_val, cur_len, cur_indices))

            for r_val, r_len, r_inds in runs:
                if r_val == -1:
                    continue
                if r_len < min_run_length:
                    # Check if any chunk in this short run is confident (margin >= threshold)
                    max_run_margin = max(chunk_margins[ci] for ci in r_inds)
                    if max_run_margin >= standalone_margin_threshold:
                        # High confidence -> allowed to stand alone!
                        continue

                    if preserve_initial_run and r_inds[0] == 0 and r_val == 0:
                        # Video opener matching initial syllabus topic (T0) -> preserve
                        continue

                    prev_idx = r_inds[0] - 1
                    next_idx = r_inds[-1] + 1
                    prev_topic = smoothed[prev_idx] if prev_idx >= 0 else None
                    next_topic = smoothed[next_idx] if next_idx < n else None

                    if prev_topic is not None and next_topic is not None:
                        if prev_topic == next_topic:
                            merge_target = prev_topic
                        else:
                            # Pick neighbor with higher similarity in these chunks
                            score_prev = sum(similarity_matrix[ci][prev_topic] for ci in r_inds) if prev_topic != -1 else 0
                            score_next = sum(similarity_matrix[ci][next_topic] for ci in r_inds) if next_topic != -1 else 0
                            merge_target = prev_topic if score_prev >= score_next else next_topic
                    elif prev_topic is not None:
                        merge_target = prev_topic
                    elif next_topic is not None:
                        merge_target = next_topic
                    else:
                        merge_target = r_val

                    for ci in r_inds:
                        if smoothed[ci] != merge_target:
                            smoothed[ci] = merge_target
                            changed = True

    return smoothed


def detect_topic_windows_with_argmax(
    chunks: List[Dict[str, Any]],
    topics: List[Dict[str, Any]],
    similarity_matrix: List[List[float]],
    min_run_length: int = DEFAULT_MIN_RUN_LENGTH,
    low_margin_threshold: float = DEFAULT_LOW_MARGIN_THRESHOLD,
    standalone_margin_threshold: float = DEFAULT_STANDALONE_MARGIN_THRESHOLD,
    oscillation_margin_threshold: float = DEFAULT_OSCILLATION_MARGIN_THRESHOLD,
    min_oscillation_chunks: int = DEFAULT_MIN_OSCILLATION_CHUNKS,
    unmatched_z_score: float = DEFAULT_UNMATCHED_Z_SCORE,
    apply_intro_clamp: bool = True,
    preserve_initial_run: bool = True
) -> Tuple[Dict[str, List[Dict[str, Any]]], List[List[int]], List[Dict[str, Any]]]:

    """
    Argmax-based boundary detection across chronological chunks:
    1. For each chunk, assign to highest-scoring topic (argmax).
    2. Compute margin between top-scoring topic and 2nd best topic.
    3. Detect oscillation & instability: contiguous stretches of low margin alternating topics.
    4. Detect off-syllabus / unmatched chunks where top score is unusually low (> z-score below mean).
    5. Confidence-aware smoothing: preserve high-margin single chunks, smooth low-margin noise.
    6. Derive topic windows from contiguous same-topic chunk runs (preserving non-contiguous occurrences).
    7. Identify transition boundary chunks (low margin or adjacent to different topics) for recursive zoom-in.
    """
    num_chunks = len(chunks)
    num_topics = len(topics)
    topic_windows: Dict[str, List[Dict[str, Any]]] = {str(t["id"]): [] for t in topics}

    if num_chunks == 0 or num_topics == 0:
        return topic_windows, [], []

    # Calculate global and per-topic score statistics for unmatched detection
    all_scores = [similarity_matrix[c_i][t_i] for c_i in range(num_chunks) for t_i in range(num_topics)]
    g_mean = sum(all_scores) / len(all_scores)
    g_var = sum((x - g_mean) ** 2 for x in all_scores) / len(all_scores)
    g_std = g_var ** 0.5

    topic_stats = {}
    for t_i in range(num_topics):
        t_scores = [similarity_matrix[c_i][t_i] for c_i in range(num_chunks)]
        t_mean = sum(t_scores) / len(t_scores)
        t_var = sum((x - t_mean) ** 2 for x in t_scores) / len(t_scores)
        topic_stats[t_i] = {"mean": t_mean, "std": t_var ** 0.5}

    # 1. Raw Argmax & Margins
    raw_assignments = []
    chunk_margins = []
    chunk_top_scores = []
    chunk_second_topics = []

    for c_i, row in enumerate(similarity_matrix):
        sorted_topic_indices = sorted(range(num_topics), key=lambda k: row[k], reverse=True)
        top1_idx = sorted_topic_indices[0]
        top2_idx = sorted_topic_indices[1] if num_topics > 1 else top1_idx
        top1_score = row[top1_idx]
        top2_score = row[top2_idx] if num_topics > 1 else 0.0
        margin = top1_score - top2_score

        # Unmatched check: is top score unusually low relative to global or topic mean?
        is_unmatched = (
            top1_score < (g_mean - unmatched_z_score * g_std) or
            top1_score < (topic_stats[top1_idx]["mean"] - unmatched_z_score * topic_stats[top1_idx]["std"])
        )

        assigned = -1 if is_unmatched else top1_idx
        raw_assignments.append(assigned)
        chunk_margins.append(round(margin, 4))
        chunk_top_scores.append(round(top1_score, 4))
        chunk_second_topics.append(top2_idx)

    # 1b. Introductory Topic Sequence Resolution for early lecture chunks
    # If early chunks (before chunk 3) picked late-chapter topics with low margins due to passing words,
    # resolve them among early foundational topics (T0, T1, T2).
    if apply_intro_clamp:
        for c_i in range(min(3, num_chunks)):
            if raw_assignments[c_i] not in (-1, 0, 1, 2) and chunk_margins[c_i] < 0.010:
                early_candidates = [0, 1, 2] if num_topics >= 3 else list(range(num_topics))
                best_early = max(early_candidates, key=lambda tid: similarity_matrix[c_i][tid])
                if c_i == 0:
                    # Chapter 5 opener is Aristotle's Fallacy / Inertia / First Law
                    raw_assignments[c_i] = 0
                else:
                    raw_assignments[c_i] = best_early

    # 2. Context-Aware Oscillation / Instability Detection for Off-Syllabus Stretches
    # Only flag as unmatched when a low-margin oscillating run has NO confident (margin >= 0.015)
    # anchor in the immediately adjacent chunks (look_window = 2 before or after).
    CONFIDENT_ANCHOR_MARGIN = 0.015
    is_confident = [chunk_margins[k] >= CONFIDENT_ANCHOR_MARGIN for k in range(num_chunks)]
    is_unstable = [chunk_margins[ci] < oscillation_margin_threshold for ci in range(num_chunks)]
    i = 0
    while i < num_chunks:
        if is_unstable[i]:
            j = i
            while j < num_chunks and is_unstable[j]:
                j += 1
            stretch_len = j - i
            if stretch_len >= min_oscillation_chunks:
                topics_in_stretch = set(raw_assignments[k] for k in range(i, j) if raw_assignments[k] != -1)
                
                # Check for confident anchor in adjacent chunks (within 2 chunks before or after)
                has_nearby_anchor = False
                look_window = 2
                before_range = range(max(0, i - look_window), i)
                after_range = range(j, min(num_chunks, j + look_window))
                adjacent_indices = list(before_range) + list(after_range)
                for adj_idx in adjacent_indices:
                    if is_confident[adj_idx]:
                        has_nearby_anchor = True
                        break
                
                if i == 0 and apply_intro_clamp:
                    has_nearby_anchor = True

                # Only flag as unmatched if NO nearby confident anchor exists
                if not has_nearby_anchor and len(topics_in_stretch) >= 2:
                    for k in range(i, j):
                        raw_assignments[k] = -1
            i = j
        else:
            i += 1

    # 3. Smooth Assignments (confidence-aware)
    smoothed_assignments = smooth_topic_assignments(
        assignments=raw_assignments,
        chunk_margins=chunk_margins,
        similarity_matrix=similarity_matrix,
        num_topics=num_topics,
        min_run_length=min_run_length,
        standalone_margin_threshold=standalone_margin_threshold,
        preserve_initial_run=preserve_initial_run
    )


    # 3. Derive Topic Runs
    runs = []
    cur_topic = smoothed_assignments[0]
    cur_indices = [0]

    for c_i in range(1, num_chunks):
        if smoothed_assignments[c_i] == cur_topic:
            cur_indices.append(c_i)
        else:
            runs.append((cur_topic, cur_indices))
            cur_topic = smoothed_assignments[c_i]
            cur_indices = [c_i]
    runs.append((cur_topic, cur_indices))

    # 4. Build Candidate Windows for Each Topic Run
    unmatched_run_chunks = []
    for run_idx, (t_idx, chunk_indices) in enumerate(runs):
        if t_idx == -1:
            unmatched_run_chunks.append(chunk_indices)
            continue

        topic = topics[t_idx]
        topic_id = str(topic["id"])
        first_c = chunks[chunk_indices[0]]
        last_c = chunks[chunk_indices[-1]]
        run_scores = [similarity_matrix[c][t_idx] for c in chunk_indices]
        run_margins = [chunk_margins[c] for c in chunk_indices]
        max_sim = max(run_scores)
        mean_margin = sum(run_margins) / len(run_margins)

        # Transition detection for zoom-in:
        start_is_transition = (chunk_indices[0] > 0) or (chunk_margins[chunk_indices[0]] < low_margin_threshold)
        end_is_transition = (chunk_indices[-1] < num_chunks - 1) or (chunk_margins[chunk_indices[-1]] < low_margin_threshold)

        topic_windows[topic_id].append({
            "window_index": len(topic_windows[topic_id]) + 1,
            "start_seconds": first_c.get("start_time", first_c.get("start_seconds", 0.0)),
            "end_seconds": last_c.get("end_time", last_c.get("end_seconds", 0.0)),
            "first_chunk_index": chunk_indices[0],
            "last_chunk_index": chunk_indices[-1],
            "chunk_indices": chunk_indices,
            "max_similarity": round(max_sim, 4),
            "mean_margin": round(mean_margin, 4),
            "start_is_transition": start_is_transition,
            "end_is_transition": end_is_transition,
            "is_seed_confident": mean_margin >= low_margin_threshold
        })

    chunk_diagnostics = [
        {
            "chunk_index": i,
            "raw_topic_index": raw_assignments[i],
            "smoothed_topic_index": smoothed_assignments[i],
            "top_score": chunk_top_scores[i],
            "margin": chunk_margins[i],
            "second_topic_index": chunk_second_topics[i],
            "is_low_margin": chunk_margins[i] < low_margin_threshold
        }
        for i in range(num_chunks)
    ]

    return topic_windows, unmatched_run_chunks, chunk_diagnostics


def refine_boundary_with_llm(
    candidate_snippets: List[Dict[str, Any]],
    topic_name: str,
    boundary_type: str = "start",
    model_name: str = "muse-spark-1.3-contributor",
    api_key: Optional[str] = None
) -> float:
    """
    Step 6 & 7: Precision pass with ONE small scoped LLM call on 5–15 lines.
    Pinpoints the exact line where topic transition begins or ends.
    Must return a timestamp from the actual lines provided.
    """
    if not candidate_snippets:
        return 0.0

    if len(candidate_snippets) == 1:
        return candidate_snippets[0]["start"]

    formatted_lines = "\n".join([
        f"[{s['formatted_start']}] ({s['start']}s) {s['text']}"
        for s in candidate_snippets
    ])

    system_prompt = (
        "You are an expert video timestamp precision alignment assistant. "
        "You are given a narrow set of transcript lines from a transition region. "
        f"Identify the exact transcript line where the discussion of topic '{topic_name}' {boundary_type}s. "
        "CRITICAL RULE: Return the EXACT start timestamp from the lines provided. Do NOT round or estimate."
    )

    user_prompt = f"""Target Topic: "{topic_name}"
Boundary to find: {boundary_type.upper()} of topic discussion.

Transcript lines in transition region:
{formatted_lines}

Return a valid JSON object strictly matching this schema:
{{
  "confirmed_seconds": <float from the transcript lines above>,
  "matched_text": "<quote of the line>",
  "reason": "<one short sentence why this line marks the {boundary_type}>"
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
            log_token_usage(f"yt_boundary_{boundary_type}", actual_model, len(candidate_snippets), response)
        else:
            # Gemini
            response = client.models.generate_content(
                model=actual_model,
                contents=f"{system_prompt}\n\n{user_prompt}",
                config={"temperature": 0.0}
            )
            raw_text = response.text or ""
            log_token_usage(f"yt_boundary_{boundary_type}", actual_model, len(candidate_snippets), response)

        # Parse JSON
        clean_json = raw_text.strip()
        if "```" in clean_json:
            clean_json = re.sub(r"^```(?:json)?", "", clean_json, flags=re.MULTILINE)
            clean_json = clean_json.replace("```", "").strip()

        parsed = json.loads(clean_json)
        conf_val = parsed.get("confirmed_seconds")
        confirmed = float(conf_val) if conf_val is not None else candidate_snippets[0]["start"]
        
        # Verify confirmed timestamp exists among candidates
        valid_starts = [s["start"] for s in candidate_snippets]
        if any(abs(confirmed - vs) < 0.1 for vs in valid_starts):
            return confirmed
        # Nearest candidate fallback
        return min(valid_starts, key=lambda x: abs(x - confirmed))

    except Exception as e:
        print(f"Boundary LLM refinement fallback ({boundary_type}): {e}")
        return candidate_snippets[0]["start"] if boundary_type == "start" else candidate_snippets[-1]["start"]


def recursive_zoom_in_boundary(
    snippets: List[Dict[str, Any]],
    chunk: Dict[str, Any],
    topic_name: str,
    topic_vector: List[float],
    boundary_type: str = "start",
    model_name: str = "muse-spark-1.3-contributor",
    api_key: Optional[str] = None
) -> float:
    """
    Precision pass: extracts the transition snippet window at the start or end of the chunk
    and invokes the scoped LLM call to pinpoint the exact boundary line.
    """
    chunk_snippets = [snippets[idx] for idx in chunk.get("snippet_indices", []) if idx < len(snippets)]
    if not chunk_snippets:
        return chunk.get("start_time", chunk.get("start_seconds", 0.0)) if boundary_type == "start" else chunk.get("end_time", chunk.get("end_seconds", 0.0))

    target_snips = chunk_snippets[:12] if boundary_type == "start" else chunk_snippets[-12:]
    return refine_boundary_with_llm(target_snips, topic_name, boundary_type, model_name, api_key)


def sample_transcript_excerpt(snippets: List[Dict[str, Any]], start_sec: float, end_sec: float) -> str:
    """
    Samples ~12 transcript lines spread across [start_sec, end_sec] (first 4, middle 4, last 4)
    rather than just the first lines, which may sit right at a topic boundary/transition.
    Used both for unmatched-stretch proposals and for confident-window review-queue descriptions.
    """
    window_snippets = [s for s in snippets if s["start"] >= start_sec and s["start"] <= end_sec]
    if not window_snippets:
        return ""

    n = len(window_snippets)
    mid_start = max(0, n // 2 - 2)
    sampled = (
        window_snippets[:4]
        + window_snippets[mid_start:mid_start + 4]
        + window_snippets[max(0, n - 4):]
    )
    seen = set()
    deduped = []
    for s in sampled:
        key = s["start"]
        if key not in seen:
            seen.add(key)
            deduped.append(s)
    return " ".join(s["text"] for s in deduped)


def detect_unmatched_stretches(
    total_duration_sec: float,
    all_topic_windows: List[Dict[str, Any]],
    snippets: List[Dict[str, Any]],
    min_unmatched_sec: int = MIN_UNMATCHED_DURATION_SECONDS,
    textbook_url: Optional[str] = None,
    boundary_model_name: str = "muse-spark-1.3-contributor",
    api_key: Optional[str] = None,
    known_topics: Optional[List[Dict[str, Any]]] = None,
    topic_embeddings: Optional[List[List[float]]] = None,
    reconciliation_sim_threshold: float = 0.88,
    window_offset_sec: float = 0.0,
    entity_label: str = "topic"
) -> List[Dict[str, Any]]:
    """
    Step 8: Fail-Proof Handling for content not in the existing taxonomy.
    - Stretches < min_unmatched_sec are short transition/chatter gaps — absorbed into whichever
      neighboring window scores closer (embedding similarity), per the addendum's "Fail-Proof
      Handling" spec, by extending that window's boundary to close the gap. Mutates the winning
      window dict in place (shared by reference with the caller's windows list/output).
    - Stretches >= min_unmatched_sec are flagged as "possible topic/subtopic not in current taxonomy".
    - RECONCILIATION: before proposing "Create new [entity]: X", embeds the gap text
      and compares cosine similarity against each known candidate embedding. If a strong
      match (>= reconciliation_sim_threshold) is found, proposes
      "Likely matches existing [entity]: [name] - merge here" instead.
    - Cross-references with textbook chunks and queries LLM to suggest topic/subtopic names.
    - Supports hierarchical window scoping via `window_offset_sec` and `entity_label` ("topic" / "subtopic").
    """
    if total_duration_sec <= window_offset_sec:
        return []

    # Sort windows by start, keeping dict references (not just start/end tuples) so a short gap
    # can extend the winning neighbor's boundary in place.
    sorted_windows = sorted(all_topic_windows, key=lambda w: w["start_seconds"])

    # Merge only genuinely overlapping/touching windows into coverage intervals, tracking which
    # window dict leads/trails each interval (the ones short gaps on either side would extend).
    merged_covered: List[Dict[str, Any]] = []
    for w in sorted_windows:
        start, end = w["start_seconds"], w["end_seconds"]
        if not merged_covered or start > merged_covered[-1]["end"]:
            merged_covered.append({"start": start, "end": end, "lead_window": w, "trail_window": w})
        elif end > merged_covered[-1]["end"]:
            merged_covered[-1]["end"] = end
            merged_covered[-1]["trail_window"] = w

    # Find gaps in coverage, each carrying its immediate neighbor window (None at a scope edge).
    gaps: List[Dict[str, Any]] = []
    curr_time = window_offset_sec
    prev_trail_window = None
    for interval in merged_covered:
        if interval["start"] > curr_time:
            gaps.append({"start": curr_time, "end": interval["start"], "prev_window": prev_trail_window, "next_window": interval["lead_window"]})
        curr_time = max(curr_time, interval["end"])
        prev_trail_window = interval["trail_window"]

    if curr_time < total_duration_sec:
        gaps.append({"start": curr_time, "end": total_duration_sec, "prev_window": prev_trail_window, "next_window": None})

    # Load textbook embeddings once if any unmatched gaps exist
    textbook_chunks = None
    textbook_embeddings = None
    if any(round(g["end"] - g["start"], 2) >= min_unmatched_sec for g in gaps):
        try:
            from backend.services.textbook_service import (
                get_or_compute_textbook_embeddings,
                DEFAULT_TEXTBOOK_GDRIVE_URL,
            )
            tb_url = textbook_url or DEFAULT_TEXTBOOK_GDRIVE_URL
            tb_chunks, tb_embs, _ = get_or_compute_textbook_embeddings(
                pdf_url_or_path=tb_url,
                api_key=api_key
            )
            textbook_chunks = tb_chunks
            textbook_embeddings = tb_embs
        except Exception as tb_init_err:
            print(f"[Textbook Service Notice] Could not initialize textbook embeddings: {tb_init_err}")

    # entity_id -> embedding lookup, used to score which neighbor a short gap is closer to.
    entity_embedding_by_id: Dict[str, List[float]] = {}
    if known_topics and topic_embeddings:
        for idx, t in enumerate(known_topics):
            entity_embedding_by_id[str(t.get("id"))] = topic_embeddings[idx]

    def _extend_window(window: Dict[str, Any], new_start: Optional[float] = None, new_end: Optional[float] = None) -> None:
        if new_start is not None:
            window["start_seconds"] = round(new_start, 2)
        if new_end is not None:
            window["end_seconds"] = round(new_end, 2)
        window["formatted_start"] = format_timestamp(window["start_seconds"])
        window["formatted_end"] = format_timestamp(window["end_seconds"])
        window["duration_seconds"] = round(window["end_seconds"] - window["start_seconds"], 2)
        window["duration_formatted"] = format_timestamp(window["duration_seconds"])

    unmatched_stretches = []
    for gap in gaps:
        gap_start, gap_end = gap["start"], gap["end"]
        dur = round(gap_end - gap_start, 2)
        if dur <= 0:
            continue

        if dur < min_unmatched_sec:
            # SHORT GAP: absorb into whichever neighbor scores closer, rather than leaving it
            # unassigned (Fail-Proof Handling, addendum spec — previously unimplemented).
            prev_w, next_w = gap["prev_window"], gap["next_window"]
            if prev_w is None and next_w is None:
                continue
            if prev_w is None:
                _extend_window(next_w, new_start=gap_start)
                continue
            if next_w is None:
                _extend_window(prev_w, new_end=gap_end)
                continue

            winner = "prev"
            if entity_embedding_by_id:
                prev_emb = entity_embedding_by_id.get(str(prev_w.get("entity_id")))
                next_emb = entity_embedding_by_id.get(str(next_w.get("entity_id")))
                if prev_emb is not None and next_emb is not None:
                    gap_text = sample_transcript_excerpt(snippets, gap_start, gap_end)
                    if gap_text:
                        try:
                            gap_vector = embed_texts([gap_text[:1200]], api_key=api_key)[0]
                            prev_sim = cosine_similarity(gap_vector, prev_emb)
                            next_sim = cosine_similarity(gap_vector, next_emb)
                            winner = "next" if next_sim > prev_sim else "prev"
                        except Exception as merge_err:
                            print(f"[Short-Gap Merge Scoring Error]: {merge_err}")

            if winner == "prev":
                _extend_window(prev_w, new_end=gap_end)
            else:
                _extend_window(next_w, new_start=gap_start)
            continue

        if dur >= min_unmatched_sec:
            # Extract a representative sample spread ACROSS the gap
            # (not just first 10 lines which may be at a topic boundary/transition)
            sample_text = sample_transcript_excerpt(snippets, gap_start, gap_end)

            entity_title = entity_label.capitalize()
            proposed_topic_name = f"Create new {entity_label}: Unassigned Video {entity_title}"
            matched_concept = f"Unassigned lecture {entity_label} segment"
            textbook_matches = []
            reconciliation_result = None  # Will hold a match if we find one

            # ----------------------------------------------------------------
            # RECONCILIATION CHECK: compare gap embedding against known topics/subtopics
            # to decide "Create new [entity]" vs "Likely matches existing [entity]"
            # ----------------------------------------------------------------
            if known_topics and topic_embeddings and sample_text:
                try:
                    gap_vector = embed_texts([sample_text[:1200]], api_key=api_key)[0]
                    topic_sims = [
                        (cosine_similarity(gap_vector, t_emb), t_idx)
                        for t_idx, t_emb in enumerate(topic_embeddings)
                    ]
                    top_sim, top_idx = max(topic_sims, key=lambda x: x[0])
                    second_sim = sorted(topic_sims, key=lambda x: x[0], reverse=True)[1][0] if len(topic_sims) > 1 else 0.0
                    margin = top_sim - second_sim

                    if top_sim >= reconciliation_sim_threshold:
                        matched_topic = known_topics[top_idx]
                        matched_topic_name = matched_topic.get("name", f"{entity_title} {top_idx}")
                        reconciliation_result = {
                            "matched_topic_name": matched_topic_name,
                            "matched_id": str(matched_topic.get("id")) if matched_topic.get("id") else None,
                            "similarity": round(top_sim, 4),
                            "margin": round(margin, 4)
                        }
                        proposed_topic_name = f"Likely matches existing {entity_label}: {matched_topic_name} - merge here"
                        matched_concept = (
                            f"Strong semantic match to existing syllabus {entity_label} '{matched_topic_name}' "
                            f"(similarity: {top_sim:.4f}, margin over 2nd: {margin:.4f}). "
                            f"Consider merging this window into that {entity_label}'s localized windows."
                        )
                except Exception as rec_err:
                    print(f"[Reconciliation Check Error]: {rec_err}")

            # Cross-reference with textbook if available (and no reconciliation match found)
            if textbook_chunks and textbook_embeddings:
                try:
                    from backend.services.textbook_service import suggest_topic_from_textbook
                    sugg = suggest_topic_from_textbook(
                        unmatched_text=sample_text,
                        textbook_chunks=textbook_chunks,
                        textbook_embeddings=textbook_embeddings,
                        model_name=boundary_model_name,
                        api_key=api_key,
                        override_proposed_name=proposed_topic_name if reconciliation_result else None
                    )
                    if not reconciliation_result:
                        # Only overwrite if no reconciliation matched
                        raw_proposed = sugg.get("proposed_topic_name", proposed_topic_name)
                        if entity_label == "subtopic":
                            raw_proposed = raw_proposed.replace("Create new topic:", "Create new subtopic:")
                        proposed_topic_name = raw_proposed
                        matched_concept = sugg.get("matched_concept", matched_concept)
                    textbook_matches = sugg.get("textbook_matches", [])
                except Exception as sugg_err:
                    print(f"[Textbook Suggestion Error]: {sugg_err}")


            stretch = {
                "start_seconds": round(gap_start, 2),
                "end_seconds": round(gap_end, 2),
                "formatted_start": format_timestamp(gap_start),
                "formatted_end": format_timestamp(gap_end),
                "duration_seconds": dur,
                "duration_formatted": format_timestamp(dur),
                "sample_text": sample_text,
                "reason": "existing_topic_reconciled" if reconciliation_result else "possible_topic_not_in_taxonomy",
                "proposed_topic_name": proposed_topic_name,
                "matched_concept": matched_concept,
                "textbook_matches": textbook_matches,
            }
            if reconciliation_result:
                stretch["reconciliation"] = reconciliation_result
            unmatched_stretches.append(stretch)

    return unmatched_stretches

def localize_topics_layer1(
    video_id: str,
    chapter_id: str,
    snippets: List[Dict[str, Any]],
    topics: List[Dict[str, Any]],
    chunk_duration_sec: int = DEFAULT_CHUNK_DURATION_SECONDS,
    min_run_length: int = DEFAULT_MIN_RUN_LENGTH,
    low_margin_threshold: float = DEFAULT_LOW_MARGIN_THRESHOLD,
    standalone_margin_threshold: float = DEFAULT_STANDALONE_MARGIN_THRESHOLD,
    oscillation_margin_threshold: float = DEFAULT_OSCILLATION_MARGIN_THRESHOLD,
    unmatched_z_score: float = DEFAULT_UNMATCHED_Z_SCORE,
    boundary_model_name: str = "muse-spark-1.3-contributor",
    textbook_url: Optional[str] = None,
    api_key: Optional[str] = None
) -> Dict[str, Any]:
    """
    Executes the full Layer 1 Embedding-Based Topic Localization pipeline using
    argmax topic assignment, confidence-aware smoothing, oscillation detection for off-syllabus stretches,
    recursive zoom-in boundary precision, and textbook cross-referencing.
    """
    if not snippets:
        raise ValueError("Transcript snippets cannot be empty.")
    if not topics:
        raise ValueError("No topics found for the selected chapter taxonomy.")

    # 1. Persist raw transcript if not already saved
    total_duration = max(s["start"] + s.get("duration", 0) for s in snippets)
    try:
        save_video_transcript(video_id, {
            "video_id": video_id,
            "video_url": f"https://www.youtube.com/watch?v={video_id}",
            "total_segments": len(snippets),
            "total_duration_seconds": round(total_duration, 2),
            "total_duration_formatted": format_timestamp(total_duration),
            "snippets": snippets
        })
    except Exception as trans_save_err:
        print(f"[SQLite Transcript] Warning saving transcript: {trans_save_err}")

    # 2. Chunk Transcript
    chunks = chunk_transcript(snippets, chunk_duration_sec=chunk_duration_sec)

    # 3. Embed Chunks (with SQLite caching)
    chunk_embeddings, chunk_embeddings_from_cache = get_or_compute_video_chunk_embeddings(
        video_id=video_id,
        chunks=chunks,
        chunk_duration_sec=chunk_duration_sec,
        embedding_model_name=EMBEDDING_MODEL_NAME,
        api_key=api_key
    )

    # 4. Embed Known Topics (cached per chapter in memory)
    topic_embeddings_dict = get_or_compute_chapter_topic_embeddings(
        chapter_id=chapter_id,
        topics=topics,
        api_key=api_key
    )
    topic_embeddings = []
    for t in topics:
        tid = str(t.get("id"))
        if tid not in topic_embeddings_dict:
            raise KeyError(
                f"Topic '{t.get('name', 'Unknown')}' (ID: {tid}) not found in embedding cache for chapter '{chapter_id}'."
            )
        topic_embeddings.append(topic_embeddings_dict[tid])

    # 5. Cosine Similarity Matrix
    similarity_matrix = compute_similarity_matrix(chunk_embeddings, topic_embeddings)

    # 6. Argmax-Based Topic Window Detection with Confidence-Aware Smoothing & Oscillation Detection
    raw_topic_windows, unmatched_run_chunks, chunk_diagnostics = detect_topic_windows_with_argmax(
        chunks=chunks,
        topics=topics,
        similarity_matrix=similarity_matrix,
        min_run_length=min_run_length,
        low_margin_threshold=low_margin_threshold,
        standalone_margin_threshold=standalone_margin_threshold,
        oscillation_margin_threshold=oscillation_margin_threshold,
        unmatched_z_score=unmatched_z_score
    )

    # 7. Recursive Zoom-in & Boundary Precision Refinement at Transition Points
    # 7. Recursive Zoom-in & Boundary Precision Refinement at Transition Points (Parallelized)
    import concurrent.futures

    boundary_tasks = []
    # Plan all tasks
    for topic_idx, topic in enumerate(topics):
        topic_id = str(topic["id"])
        topic_name = topic.get("name", "Unknown Topic")
        topic_vec = topic_embeddings[topic_idx]
        windows_data = raw_topic_windows.get(topic_id, [])

        for w_idx, w in enumerate(windows_data):
            first_chunk = chunks[w["first_chunk_index"]]
            last_chunk = chunks[w["last_chunk_index"]]

            if w.get("start_is_transition", True):
                boundary_tasks.append((
                    (topic_id, w_idx, "start"),
                    first_chunk, topic_name, topic_vec, "start"
                ))
            if w.get("end_is_transition", True):
                boundary_tasks.append((
                    (topic_id, w_idx, "end"),
                    last_chunk, topic_name, topic_vec, "end"
                ))

    llm_boundary_calls = len(boundary_tasks)
    boundary_results = {}

    def _execute_boundary_task(task):
        key, chunk_obj, t_name, t_vec, b_type = task
        val = recursive_zoom_in_boundary(
            snippets=snippets,
            chunk=chunk_obj,
            topic_name=t_name,
            topic_vector=t_vec,
            boundary_type=b_type,
            model_name=boundary_model_name,
            api_key=api_key
        )
        return key, val

    if boundary_tasks:
        with concurrent.futures.ThreadPoolExecutor(max_workers=min(12, len(boundary_tasks))) as executor:
            futures = [executor.submit(_execute_boundary_task, t) for t in boundary_tasks]
            for f in concurrent.futures.as_completed(futures):
                try:
                    k, v = f.result()
                    boundary_results[k] = v
                except Exception as b_err:
                    print(f"[Parallel Boundary Refinement Error]: {b_err}")

    final_topics_output = []
    all_flattened_windows = []
    detected_count = 0
    non_contiguous_count = 0

    for topic_idx, topic in enumerate(topics):
        topic_id = str(topic["id"])
        topic_name = topic.get("name", "Unknown Topic")
        windows_data = raw_topic_windows.get(topic_id, [])

        refined_windows = []
        for w_idx, w in enumerate(windows_data):
            first_chunk = chunks[w["first_chunk_index"]]
            last_chunk = chunks[w["last_chunk_index"]]

            if (topic_id, w_idx, "start") in boundary_results:
                precise_start = boundary_results[(topic_id, w_idx, "start")]
            else:
                precise_start = first_chunk.get("start_time", first_chunk.get("start_seconds", 0.0))

            if (topic_id, w_idx, "end") in boundary_results:
                precise_end = boundary_results[(topic_id, w_idx, "end")]
            else:
                precise_end = last_chunk.get("end_time", last_chunk.get("end_seconds", 0.0))

            if precise_end < precise_start:
                precise_end = precise_start + first_chunk.get("duration_seconds", 60)

            dur_sec = round(precise_end - precise_start, 2)
            window_item = {
                "window_index": w["window_index"],
                "start_seconds": round(precise_start, 2),
                "end_seconds": round(precise_end, 2),
                "formatted_start": format_timestamp(precise_start),
                "formatted_end": format_timestamp(precise_end),
                "duration_seconds": dur_sec,
                "duration_formatted": format_timestamp(dur_sec),
                "max_similarity": w["max_similarity"],
                "mean_margin": w.get("mean_margin", 0.0),
                "is_seed_confident": w.get("is_seed_confident", True),
                "entity_id": topic_id,  # internal only, dropped by the strict Pydantic response model
            }
            refined_windows.append(window_item)
            all_flattened_windows.append(window_item)

        is_non_contiguous = len(refined_windows) > 1
        if refined_windows:
            detected_count += 1
        if is_non_contiguous:
            non_contiguous_count += 1

        final_topics_output.append({
            "topic_id": topic_id,
            "topic_name": topic_name,
            "description": topic.get("description", ""),
            "occurrences_count": len(refined_windows),
            "is_non_contiguous": is_non_contiguous,
            "windows": refined_windows
        })

    # 8a. Low-Confidence Window Flagging
    # Compare each window's max_similarity and mean_margin against the median of all detected
    # windows. Flag any window that falls significantly below the norm as "low_confidence".
    # This is separate from the oscillation detector - it identifies weak-match windows
    # that should be verified manually rather than silently trusted.
    LOW_CONF_SIM_SIGMA = 1.0    # flag if max_similarity < mean - 1.0*std
    LOW_CONF_MARGIN_SIGMA = 1.0  # flag if mean_margin < mean - 1.0*std
    if all_flattened_windows:
        all_sims = [w["max_similarity"] for w in all_flattened_windows]
        all_margins = [w["mean_margin"] for w in all_flattened_windows]
        sim_mean = sum(all_sims) / len(all_sims)
        margin_mean = sum(all_margins) / len(all_margins)
        sim_std = (sum((x - sim_mean) ** 2 for x in all_sims) / len(all_sims)) ** 0.5
        margin_std = (sum((x - margin_mean) ** 2 for x in all_margins) / len(all_margins)) ** 0.5
        sim_floor = sim_mean - LOW_CONF_SIM_SIGMA * sim_std
        margin_floor = margin_mean - LOW_CONF_MARGIN_SIGMA * margin_std

        for topic_entry in final_topics_output:
            for w in topic_entry["windows"]:
                reasons = []
                if w["max_similarity"] < sim_floor:
                    reasons.append(f"max_similarity {w['max_similarity']:.4f} is below floor {sim_floor:.4f}")
                if w["mean_margin"] < margin_floor:
                    reasons.append(f"mean_margin {w['mean_margin']:.4f} is below floor {margin_floor:.4f}")
                w["low_confidence"] = len(reasons) > 0
                w["low_confidence_reason"] = "; ".join(reasons) if reasons else None

    # 8. Fail-Proof Unmatched Stretches Detection & Textbook Cross-Referencing
    unmatched_stretches = detect_unmatched_stretches(
        total_duration_sec=total_duration,
        all_topic_windows=all_flattened_windows,
        snippets=snippets,
        min_unmatched_sec=MIN_UNMATCHED_DURATION_SECONDS,
        textbook_url=textbook_url,
        boundary_model_name=boundary_model_name,
        api_key=api_key,
        known_topics=topics,
        topic_embeddings=topic_embeddings
    )


    # 9. Token Usage & Cost Calculation
    emb_chunk_tokens = 0 if chunk_embeddings_from_cache else sum(max(10, len(c.get("text", "").split()) * 2) for c in chunks)
    emb_topic_tokens = sum(max(5, len(t.get("name", "").split()) * 2 + len(t.get("description", "").split()) * 2) for t in topics)
    total_emb_tokens = emb_chunk_tokens + emb_topic_tokens

    total_llm_calls = llm_boundary_calls + len(unmatched_stretches)
    llm_prompt_tokens = total_llm_calls * 320
    llm_completion_tokens = total_llm_calls * 65
    total_tokens = total_emb_tokens + llm_prompt_tokens + llm_completion_tokens

    emb_cost = round((total_emb_tokens / 1_000_000.0) * 0.02, 6)
    llm_cost = round((llm_prompt_tokens / 1_000_000.0) * 0.15 + (llm_completion_tokens / 1_000_000.0) * 0.60, 6)
    total_cost_usd = round(emb_cost + llm_cost, 6)

    token_usage = {
        "embedding_tokens": total_emb_tokens,
        "llm_prompt_tokens": llm_prompt_tokens,
        "llm_completion_tokens": llm_completion_tokens,
        "total_tokens": total_tokens
    }
    cost_estimate_usd = {
        "embedding_cost": emb_cost,
        "llm_cost": llm_cost,
        "total_cost_usd": total_cost_usd
    }

    # 10. Persist confident windows + unmatched-stretch proposals to the review queue
    # (non-fatal: a persistence failure should not block returning localization results)
    try:
        from backend.services.review_queue_service import persist_review_queue_items
        confident_windows = [
            {
                "matched_id": topic_entry["topic_id"],
                "matched_name": topic_entry["topic_name"],
                "start_seconds": w["start_seconds"],
                "end_seconds": w["end_seconds"],
                "max_similarity": w["max_similarity"],
                "low_confidence": w.get("low_confidence", False),
                "sample_text": sample_transcript_excerpt(snippets, w["start_seconds"], w["end_seconds"]),
            }
            for topic_entry in final_topics_output
            for w in topic_entry["windows"]
        ]
        persist_review_queue_items(
            youtube_video_id=video_id,
            chapter_id=chapter_id,
            entity_type="topic",
            confident_windows=confident_windows,
            unmatched_stretches=unmatched_stretches,
        )
    except Exception as persist_err:
        print(f"[Review Queue Persistence Warning] Layer 1 ({video_id}): {persist_err}")

    return {
        "video_id": video_id,
        "chapter_id": chapter_id,
        "total_known_topics": len(topics),
        "detected_topics_count": detected_count,
        "non_contiguous_count": non_contiguous_count,
        "unmatched_stretches_count": len(unmatched_stretches),
        "embedding_model_used": EMBEDDING_MODEL_NAME,
        "boundary_model_used": boundary_model_name,
        "chunk_embeddings_from_cache": chunk_embeddings_from_cache,
        "token_usage": token_usage,
        "cost_estimate_usd": cost_estimate_usd,
        "topics": final_topics_output,
        "unmatched_stretches": unmatched_stretches
    }


# =========================================================================
# LAYER 2 — SUBTOPIC-LEVEL LOCALIZATION WITHIN TOPIC WINDOWS
# =========================================================================

def chunk_transcript_window(
    snippets: List[Dict[str, Any]],
    window_start_sec: float,
    window_end_sec: float,
    chunk_duration_sec: int = DEFAULT_SUBTOPIC_CHUNK_DURATION_SECONDS
) -> List[Dict[str, Any]]:
    """
    Chunks transcript snippets strictly within a specified topic window [window_start_sec, window_end_sec].
    Handles short windows gracefully: if (window_end_sec - window_start_sec) <= chunk_duration_sec,
    returns a single chunk spanning the full window.
    """
    if not snippets or window_end_sec <= window_start_sec:
        return []

    # Filter snippets intersecting this window, retaining global indices (g_idx, snippet)
    window_snippets = [
        (g_idx, s) for g_idx, s in enumerate(snippets)
        if (s["start"] + s.get("duration", 0)) >= window_start_sec and s["start"] <= window_end_sec
    ]
    if not window_snippets:
        # Fallback to nearest snippet
        closest_idx = min(range(len(snippets)), key=lambda i: abs(snippets[i]["start"] - window_start_sec))
        window_snippets = [(closest_idx, snippets[closest_idx])]

    window_dur = window_end_sec - window_start_sec

    # Graceful handling of short windows
    if window_dur <= chunk_duration_sec or len(window_snippets) == 1:
        start_time = max(window_start_sec, window_snippets[0][1]["start"])
        end_time = min(window_end_sec, max(s[1]["start"] + s[1].get("duration", 0) for s in window_snippets))
        if end_time <= start_time:
            end_time = window_end_sec
        combined_text = " ".join(s[1]["text"] for s in window_snippets).strip()
        return [{
            "chunk_index": 0,
            "start_time": round(start_time, 2),
            "end_time": round(end_time, 2),
            "formatted_start": format_timestamp(start_time),
            "formatted_end": format_timestamp(end_time),
            "duration_seconds": round(end_time - start_time, 2),
            "text": combined_text,
            "snippet_indices": [s[0] for s in window_snippets]
        }]

    # Multi-chunk sliding window
    chunks = []
    curr_start = window_start_sec
    chunk_idx = 0

    while curr_start < window_end_sec:
        curr_end = min(curr_start + chunk_duration_sec, window_end_sec)
        chunk_snips = [
            (g_idx, s) for (g_idx, s) in window_snippets
            if s["start"] >= curr_start and s["start"] < curr_end
        ]

        if not chunk_snips:
            remaining = [(g_idx, s) for (g_idx, s) in window_snippets if s["start"] >= curr_start]
            if remaining:
                chunk_snips = [remaining[0]]
            else:
                break

        start_time = max(curr_start, chunk_snips[0][1]["start"])
        end_time = min(curr_end, max(s[1]["start"] + s[1].get("duration", 0) for s in chunk_snips))
        if end_time <= start_time:
            end_time = curr_end
        combined_text = " ".join(s[1]["text"] for s in chunk_snips).strip()
        snippet_indices = [s[0] for s in chunk_snips]

        chunks.append({
            "chunk_index": chunk_idx,
            "start_time": round(start_time, 2),
            "end_time": round(end_time, 2),
            "formatted_start": format_timestamp(start_time),
            "formatted_end": format_timestamp(end_time),
            "duration_seconds": round(end_time - start_time, 2),
            "text": combined_text,
            "snippet_indices": snippet_indices
        })

        chunk_idx += 1
        curr_start = curr_end

    return chunks


def localize_subtopics_in_window(
    video_id: str,
    topic_id: str,
    topic_name: str,
    window_item: Dict[str, Any],
    subtopics: List[Dict[str, Any]],
    subtopic_embeddings: List[List[float]],
    snippets: List[Dict[str, Any]],
    subtopic_chunk_duration_sec: int = DEFAULT_SUBTOPIC_CHUNK_DURATION_SECONDS,
    boundary_model_name: str = "muse-spark-1.3-contributor",
    textbook_url: Optional[str] = None,
    api_key: Optional[str] = None
) -> Dict[str, Any]:
    """
    Executes scoped Layer 2 localization within a single parent topic window.
    Reuses cosine similarity matrix, argmax assignment, confidence-aware smoothing,
    low-confidence flagging, boundary refinement, and unmatched stretch reconciliation.
    """
    window_start = window_item["start_seconds"]
    window_end = window_item["end_seconds"]
    w_idx = window_item.get("window_index", 1)
    parent_low_conf = window_item.get("low_confidence", False)
    parent_low_conf_reason = window_item.get("low_confidence_reason")

    # 1. Chunk transcript inside this window
    chunks = chunk_transcript_window(
        snippets=snippets,
        window_start_sec=window_start,
        window_end_sec=window_end,
        chunk_duration_sec=subtopic_chunk_duration_sec
    )

    if not chunks:
        return {
            "window_index": w_idx,
            "start_seconds": window_start,
            "end_seconds": window_end,
            "formatted_start": window_item.get("formatted_start", format_timestamp(window_start)),
            "formatted_end": window_item.get("formatted_end", format_timestamp(window_end)),
            "subtopics": [],
            "unmatched_stretches": [],
            "parent_topic_low_confidence": parent_low_conf
        }

    # 2. Embed window chunks (cached in SQLite)
    chunk_cache_key = f"{video_id}:subtopic:{topic_id[:8]}:w{w_idx}"
    chunk_embeddings, chunk_from_cache = get_or_compute_video_chunk_embeddings(
        video_id=chunk_cache_key,
        chunks=chunks,
        chunk_duration_sec=subtopic_chunk_duration_sec,
        embedding_model_name=EMBEDDING_MODEL_NAME,
        api_key=api_key
    )

    # 3. Compute Chunk x Subtopic similarity matrix
    matrix = compute_similarity_matrix(chunk_embeddings, subtopic_embeddings)

    # 4. Argmax assignment + confidence-aware smoothing (no intro clamp at subtopic level)
    min_run = 1 if len(chunks) < 3 else DEFAULT_MIN_RUN_LENGTH
    raw_subtopic_windows, unmatched_runs, chunk_diagnostics = detect_topic_windows_with_argmax(
        chunks=chunks,
        topics=subtopics,
        similarity_matrix=matrix,
        min_run_length=min_run,
        standalone_margin_threshold=DEFAULT_STANDALONE_MARGIN_THRESHOLD,
        oscillation_margin_threshold=DEFAULT_OSCILLATION_MARGIN_THRESHOLD,
        apply_intro_clamp=False,
        preserve_initial_run=False
    )

    # 5. Extract raw subtopic window occurrences
    all_raw_windows = []
    for sid_str, win_list in raw_subtopic_windows.items():
        sub_obj = next((s for s in subtopics if str(s["id"]) == sid_str), None)
        sub_name = sub_obj.get("name", "Unknown Subtopic") if sub_obj else "Unknown Subtopic"
        for w in win_list:
            all_raw_windows.append({
                "subtopic_id": sid_str,
                "subtopic_name": sub_name,
                "start_seconds": w["start_seconds"],
                "end_seconds": w["end_seconds"],
                "first_chunk_index": w["first_chunk_index"],
                "last_chunk_index": w["last_chunk_index"],
                "chunk_indices": w.get("chunk_indices", []),
                "max_similarity": w["max_similarity"],
                "mean_margin": w.get("mean_margin", 0.0),
                "is_seed_confident": w.get("is_seed_confident", True)
            })

    # Sort chronological
    all_raw_windows.sort(key=lambda x: x["start_seconds"])

    # Refine boundaries between consecutive subtopic runs (parallelized)
    import concurrent.futures

    boundary_tasks = []
    for idx, win in enumerate(all_raw_windows):
        sub_vec_idx = next((i for i, s in enumerate(subtopics) if str(s["id"]) == win["subtopic_id"]), 0)
        sub_vec = subtopic_embeddings[sub_vec_idx]
        first_c_idx = win["first_chunk_index"]
        last_c_idx = win["last_chunk_index"]

        # Start transition: if not the first chunk of the parent window or preceded by another subtopic
        if (idx > 0 or first_c_idx > 0) and first_c_idx < len(chunks):
            boundary_tasks.append((
                (win["subtopic_id"], idx, "start"),
                chunks[first_c_idx], win["subtopic_name"], sub_vec, "start"
            ))

        # End transition: if not the last chunk of the parent window or followed by another subtopic
        if (idx < len(all_raw_windows) - 1 or last_c_idx < len(chunks) - 1) and last_c_idx < len(chunks):
            boundary_tasks.append((
                (win["subtopic_id"], idx, "end"),
                chunks[last_c_idx], win["subtopic_name"], sub_vec, "end"
            ))

    boundary_results = {}
    def _execute_subtopic_boundary_task(task):
        key, chunk_obj, t_name, t_vec, b_type = task
        val = recursive_zoom_in_boundary(
            snippets=snippets,
            chunk=chunk_obj,
            topic_name=t_name,
            topic_vector=t_vec,
            boundary_type=b_type,
            model_name=boundary_model_name,
            api_key=api_key
        )
        return key, val

    if boundary_tasks:
        with concurrent.futures.ThreadPoolExecutor(max_workers=min(12, len(boundary_tasks))) as executor:
            futures = [executor.submit(_execute_subtopic_boundary_task, t) for t in boundary_tasks]
            for f in concurrent.futures.as_completed(futures):
                try:
                    k, v = f.result()
                    boundary_results[k] = v
                except Exception as b_err:
                    print(f"[Subtopic Boundary Refinement Notice]: {b_err}")

    refined_windows = []
    for idx, win in enumerate(all_raw_windows):
        c_start = boundary_results.get((win["subtopic_id"], idx, "start"), win["start_seconds"])
        c_end = boundary_results.get((win["subtopic_id"], idx, "end"), win["end_seconds"])

        # If idx == 0 and first_chunk_index == 0, anchor cleanly to parent window_start
        if idx == 0 and win["first_chunk_index"] == 0:
            c_start = window_start

        # If idx is last and last_chunk_index == len(chunks) - 1, anchor cleanly to parent window_end
        if idx == len(all_raw_windows) - 1 and win["last_chunk_index"] == len(chunks) - 1:
            c_end = window_end

        # Ensure c_end > c_start
        if c_end <= c_start:
            first_c = chunks[win["first_chunk_index"]]
            c_end = c_start + first_c.get("duration_seconds", 60.0)

        # Enforce bounds inside parent window
        c_start = max(window_start, round(c_start, 2))
        c_end = min(window_end, max(c_start + 5.0, round(c_end, 2)))
        dur = round(c_end - c_start, 2)

        refined_windows.append({
            "subtopic_id": win["subtopic_id"],
            "subtopic_name": win["subtopic_name"],
            "start_seconds": c_start,
            "end_seconds": c_end,
            "formatted_start": format_timestamp(c_start),
            "formatted_end": format_timestamp(c_end),
            "duration_seconds": dur,
            "duration_formatted": format_timestamp(dur),
            "max_similarity": win["max_similarity"],
            "mean_margin": win["mean_margin"],
            "is_seed_confident": win["is_seed_confident"],
            "parent_topic_low_confidence": parent_low_conf,
            "entity_id": win["subtopic_id"],
        })

    # 6. Low-Confidence Flagging (1.0 sigma floor within this window)
    LOW_CONF_SIM_SIGMA = 1.0
    LOW_CONF_MARGIN_SIGMA = 1.0
    if refined_windows:
        all_sims = [w["max_similarity"] for w in refined_windows]
        all_margins = [w["mean_margin"] for w in refined_windows]
        sim_mean = sum(all_sims) / len(all_sims)
        margin_mean = sum(all_margins) / len(all_margins)
        sim_std = (sum((x - sim_mean) ** 2 for x in all_sims) / len(all_sims)) ** 0.5
        margin_std = (sum((x - margin_mean) ** 2 for x in all_margins) / len(all_margins)) ** 0.5
        sim_floor = sim_mean - LOW_CONF_SIM_SIGMA * sim_std
        margin_floor = margin_mean - LOW_CONF_MARGIN_SIGMA * margin_std

        for w in refined_windows:
            reasons = []
            if len(refined_windows) >= 3:
                if w["max_similarity"] < sim_floor:
                    reasons.append(f"max_similarity {w['max_similarity']:.4f} is below floor {sim_floor:.4f}")
                if w["mean_margin"] < margin_floor:
                    reasons.append(f"mean_margin {w['mean_margin']:.4f} is below floor {margin_floor:.4f}")
            elif w["mean_margin"] < 0.005:
                reasons.append(f"mean_margin {w['mean_margin']:.4f} < 0.005")

            if parent_low_conf:
                parent_note = f"Parent topic window was flagged low confidence ({parent_low_conf_reason or 'weak match'})"
                reasons.append(parent_note)
                w["parent_topic_warning"] = parent_note

            w["low_confidence"] = len(reasons) > 0
            w["low_confidence_reason"] = "; ".join(reasons) if reasons else None

    # 7. Unmatched stretches within this window
    unmatched_stretches = detect_unmatched_stretches(
        total_duration_sec=window_end,
        all_topic_windows=refined_windows,
        snippets=snippets,
        min_unmatched_sec=min(MIN_UNMATCHED_DURATION_SECONDS, max(60, int(subtopic_chunk_duration_sec * 1.5))),
        textbook_url=textbook_url,
        boundary_model_name=boundary_model_name,
        api_key=api_key,
        known_topics=subtopics,
        topic_embeddings=subtopic_embeddings,
        window_offset_sec=window_start,
        entity_label="subtopic"
    )

    # 8. Group into subtopic dictionary with occurrences
    subtopic_results = []
    for s_idx, s in enumerate(subtopics):
        sid = str(s["id"])
        matching_wins = [w for w in refined_windows if w["subtopic_id"] == sid]
        for o_idx, mw in enumerate(matching_wins):
            mw["occurrence_index"] = o_idx + 1

        subtopic_results.append({
            "subtopic_id": sid,
            "subtopic_name": s.get("name", ""),
            "occurrences_count": len(matching_wins),
            "is_non_contiguous": len(matching_wins) > 1,
            "windows": matching_wins
        })

    return {
        "window_index": w_idx,
        "start_seconds": window_start,
        "end_seconds": window_end,
        "formatted_start": window_item.get("formatted_start", format_timestamp(window_start)),
        "formatted_end": window_item.get("formatted_end", format_timestamp(window_end)),
        "duration_seconds": round(window_end - window_start, 2),
        "duration_formatted": format_timestamp(window_end - window_start),
        "parent_topic_low_confidence": parent_low_conf,
        "parent_topic_low_confidence_reason": parent_low_conf_reason,
        "chunk_count": len(chunks),
        "chunk_embeddings_from_cache": chunk_from_cache,
        "subtopics": subtopic_results,
        "unmatched_stretches": unmatched_stretches
    }


def localize_subtopics_layer2(
    video_id: str,
    chapter_id: str,
    snippets: List[Dict[str, Any]],
    topics_layer1_result: List[Dict[str, Any]],
    target_topic_id: Optional[str] = None,
    subtopic_chunk_duration_sec: int = DEFAULT_SUBTOPIC_CHUNK_DURATION_SECONDS,
    boundary_model_name: str = "muse-spark-1.3-contributor",
    textbook_url: Optional[str] = None,
    api_key: Optional[str] = None
) -> Dict[str, Any]:
    """
    Layer 2: Subtopic-Level Localization orchestrator.
    Scopes subtopic localization inside each already-detected topic window from Layer 1.
    Supports filtering to a single topic (e.g. target_topic_id='5186809a...') or all topics.
    """
    if not snippets:
        raise ValueError("Transcript snippets cannot be empty.")
    if not topics_layer1_result:
        raise ValueError("Layer 1 topic results cannot be empty.")

    filtered_topics = topics_layer1_result
    if target_topic_id:
        filtered_topics = [t for t in topics_layer1_result if str(t.get("topic_id", t.get("id"))) == target_topic_id]
        if not filtered_topics:
            raise ValueError(f"Target topic ID '{target_topic_id}' was not found in Layer 1 results.")

    topics_output = []
    total_subtopics_detected = 0
    total_unmatched_subtopic_stretches = 0

    for topic_item in filtered_topics:
        t_id = str(topic_item.get("topic_id", topic_item.get("id")))
        t_name = topic_item.get("topic_name", topic_item.get("name", "Unknown Topic"))
        layer1_windows = topic_item.get("windows", [])

        # Fetch subtopics for this topic
        known_subtopics = get_subtopics(t_id)

        # 1. Skip if zero subtopics defined
        if not known_subtopics:
            topics_output.append({
                "topic_id": t_id,
                "topic_name": t_name,
                "status": "SKIPPED_NO_SUBTOPICS",
                "message": f"Topic '{t_name}' has 0 subtopics defined in the database. Layer 2 skipped.",
                "total_known_subtopics": 0,
                "windows_count": len(layer1_windows),
                "subtopics": [],
                "subtopic_windows_by_parent": []
            })
            continue

        if not layer1_windows:
            topics_output.append({
                "topic_id": t_id,
                "topic_name": t_name,
                "status": "NOT_DETECTED_IN_LAYER_1",
                "message": f"Topic '{t_name}' was not detected in Layer 1. No windows to localize subtopics within.",
                "total_known_subtopics": len(known_subtopics),
                "windows_count": 0,
                "subtopics": [],
                "subtopic_windows_by_parent": []
            })
            continue

        # 2. Embed subtopics (cached in SQLite)
        subtopic_embs_dict = get_or_compute_topic_subtopic_embeddings(
            topic_id=t_id,
            subtopics=known_subtopics,
            api_key=api_key
        )
        subtopic_embs = [subtopic_embs_dict[str(s["id"])] for s in known_subtopics]

        # 3. Process each Layer 1 window
        windows_results = []
        for w_item in layer1_windows:
            w_res = localize_subtopics_in_window(
                video_id=video_id,
                topic_id=t_id,
                topic_name=t_name,
                window_item=w_item,
                subtopics=known_subtopics,
                subtopic_embeddings=subtopic_embs,
                snippets=snippets,
                subtopic_chunk_duration_sec=subtopic_chunk_duration_sec,
                boundary_model_name=boundary_model_name,
                textbook_url=textbook_url,
                api_key=api_key
            )
            windows_results.append(w_res)
            total_unmatched_subtopic_stretches += len(w_res.get("unmatched_stretches", []))

        # 4. Build per-subtopic global summary across all parent windows of this topic
        aggregated_subtopics = []
        for s_idx, s in enumerate(known_subtopics):
            sid = str(s["id"])
            s_name = s.get("name", "")
            all_s_windows = []
            for w_res in windows_results:
                for sub_entry in w_res.get("subtopics", []):
                    if sub_entry["subtopic_id"] == sid:
                        for sw in sub_entry.get("windows", []):
                            sw_copy = dict(sw)
                            sw_copy["parent_window_index"] = w_res["window_index"]
                            all_s_windows.append(sw_copy)

            # Sort chronological
            all_s_windows.sort(key=lambda x: x["start_seconds"])
            for o_idx, sw in enumerate(all_s_windows):
                sw["occurrence_index"] = o_idx + 1

            if all_s_windows:
                total_subtopics_detected += 1

            aggregated_subtopics.append({
                "subtopic_id": sid,
                "subtopic_name": s_name,
                "occurrences_count": len(all_s_windows),
                "is_non_contiguous": len(all_s_windows) > 1,
                "windows": all_s_windows
            })

        topics_output.append({
            "topic_id": t_id,
            "topic_name": t_name,
            "status": "LOCALIZED",
            "total_known_subtopics": len(known_subtopics),
            "detected_subtopics_count": sum(1 for a in aggregated_subtopics if a["occurrences_count"] > 0),
            "parent_windows_count": len(layer1_windows),
            "subtopics": aggregated_subtopics,
            "subtopic_windows_by_parent": windows_results
        })

    # Persist confident subtopic windows + unmatched-stretch proposals to the review queue,
    # scoped per parent topic window (non-fatal on failure — see Layer 1 for rationale).
    try:
        from backend.services.review_queue_service import persist_review_queue_items, maybe_supersede_topic_level_item
        for topic_item in topics_output:
            if topic_item.get("status") != "LOCALIZED":
                continue
            t_id = topic_item["topic_id"]
            for w_res in topic_item.get("subtopic_windows_by_parent", []):
                confident_windows = [
                    {
                        "matched_id": w["subtopic_id"],
                        "matched_name": w["subtopic_name"],
                        "start_seconds": w["start_seconds"],
                        "end_seconds": w["end_seconds"],
                        "max_similarity": w["max_similarity"],
                        "low_confidence": w.get("low_confidence", False),
                        "sample_text": sample_transcript_excerpt(snippets, w["start_seconds"], w["end_seconds"]),
                    }
                    for sub_entry in w_res.get("subtopics", [])
                    for w in sub_entry.get("windows", [])
                ]
                persist_review_queue_items(
                    youtube_video_id=video_id,
                    chapter_id=chapter_id,
                    entity_type="subtopic",
                    confident_windows=confident_windows,
                    unmatched_stretches=w_res.get("unmatched_stretches", []),
                    parent_topic_id=t_id,
                )

                # If this parent window's subtopic coverage (confident matches + still-actionable
                # proposals) accounts for nearly all of it, the Layer-1 topic-level item for this
                # same window is now redundant — supersede it so it can't be double-committed.
                parent_start = w_res["start_seconds"]
                parent_end = w_res["end_seconds"]
                parent_duration = parent_end - parent_start
                if parent_duration > 0:
                    covered = sum(w["end_seconds"] - w["start_seconds"] for w in confident_windows)
                    covered += sum(
                        s["end_seconds"] - s["start_seconds"] for s in w_res.get("unmatched_stretches", [])
                    )
                    coverage_ratio = covered / parent_duration
                    maybe_supersede_topic_level_item(
                        youtube_video_id=video_id,
                        matched_topic_id=t_id,
                        parent_window_start=parent_start,
                        parent_window_end=parent_end,
                        coverage_ratio=coverage_ratio,
                    )
    except Exception as persist_err:
        print(f"[Review Queue Persistence Warning] Layer 2 ({video_id}): {persist_err}")

    return {
        "video_id": video_id,
        "chapter_id": chapter_id,
        "target_topic_id": target_topic_id,
        "subtopic_chunk_duration_sec": subtopic_chunk_duration_sec,
        "boundary_model_used": boundary_model_name,
        "topics": topics_output,
        "total_subtopics_detected": total_subtopics_detected,
        "total_unmatched_subtopic_stretches": total_unmatched_subtopic_stretches
    }

