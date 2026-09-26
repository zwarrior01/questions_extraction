"""
Video Ingestion Service for External AI Agent Outputs (YouTube Agent Ingest Flow).

Handles:
- Step 1: Serving the external agent prompt
- Step 2: Fetching oEmbed metadata, optional Data API duration check, teacher name parsing, content creator matching
- Step 3: LLM normalization of raw agent outputs into strict schema
- Step 4: Deterministic coverage validation (pure code, no LLM)
- Step 5: Gap handling and merging
- Step 6: Topic matching and key concepts summary generation
- Step 7: Staging candidates in subtopic_match_candidates for review
"""

import os
import re
import json
import logging
from typing import List, Dict, Any, Optional, Tuple
import httpx
import json_repair

from backend.services.supabase_service import get_supabase_client
from backend.services.extractor import get_llm_client
from backend.services.token_logger import log_token_usage
from backend.services.review_queue_service import find_or_create_video_resource
from backend.services.embedding_service import embed_texts_openai, cosine_similarity

logger = logging.getLogger("video_ingest_service")

# =========================================================================
# HELPER: TIMESTAMPS
# =========================================================================

def timestamp_to_seconds(ts: str) -> int:
    """
    Convert HH:MM:SS or MM:SS or raw seconds string to integer seconds.
    """
    if not ts or not isinstance(ts, str):
        return 0
    parts = ts.strip().split(":")
    try:
        if len(parts) == 3:
            h, m, s = parts
            return int(h) * 3600 + int(m) * 60 + int(float(s))
        elif len(parts) == 2:
            m, s = parts
            return int(m) * 60 + int(float(s))
        elif len(parts) == 1:
            return int(float(parts[0]))
    except (ValueError, TypeError):
        pass
    return 0


def seconds_to_timestamp(total_seconds: int) -> str:
    """
    Convert integer seconds into standardized HH:MM:SS format.
    """
    total_seconds = max(0, int(round(total_seconds)))
    h = total_seconds // 3600
    m = (total_seconds % 3600) // 60
    s = total_seconds % 60
    return f"{h:02d}:{m:02d}:{s:02d}"


def normalize_timestamp_str(ts: str) -> str:
    """
    Ensures a timestamp string is formatted as HH:MM:SS.
    """
    sec = timestamp_to_seconds(ts)
    return seconds_to_timestamp(sec)


def extract_video_id(url_or_id: str) -> str:
    """
    Extract 11-character YouTube video ID from various URL formats.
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


# =========================================================================
# STEP 1: PROMPT RETRIEVAL
# =========================================================================

def get_ingest_prompt() -> str:
    """
    Reads the video-watching agent prompt stored in prompt/youtube_prompt.md.txt
    (or prompt/youtube_prompt.md). Reads live at request time so edits to the
    file take immediate effect.
    """
    base_dir = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    candidate_paths = [
        os.path.join(base_dir, "prompt", "youtube_prompt.md.txt"),
        os.path.join(base_dir, "prompt", "youtube_prompt.md"),
        os.path.join(base_dir, "prompt", "youtube_prompt.txt"),
    ]

    for p in candidate_paths:
        if os.path.exists(p):
            with open(p, "r", encoding="utf-8") as f:
                return f.read()

    # Fallback default prompt if file not found
    return """Watch this full lecture video and break it into chronological segments based on genuine topic changes — not fixed time intervals.

Respond with ONLY a JSON array, no markdown, no headers, no preamble.
Each item must have exactly these fields:

[
  {
    "topic_label": "string",
    "start_timestamp": "HH:MM:SS",
    "end_timestamp": "HH:MM:SS",
    "concept_summary": "2-3 sentences: what this topic covers and how it connects to the broader lecture",
    "is_prerequisite": true or false,
    "segments": [
      {
        "label": "string",
        "type": "concept" or "practice_questions",
        "question_types": ["array of strings, empty array if type is concept"],
        "start_timestamp": "HH:MM:SS",
        "end_timestamp": "HH:MM:SS"
      }
    ]
  }
]
"""


# =========================================================================
# STEP 2: VIDEO METADATA & CREATOR MATCHING
# =========================================================================

def parse_iso8601_duration(duration_str: str) -> Optional[str]:
    """
    Parses an ISO 8601 duration string (e.g., 'PT1H23M45S', 'PT45M12S', 'PT30S')
    into standard 'HH:MM:SS'.
    """
    if not duration_str:
        return None
    match = re.match(r"PT(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?", duration_str)
    if not match:
        return None
    hours = int(match.group(1) or 0)
    minutes = int(match.group(2) or 0)
    seconds = int(match.group(3) or 0)
    total_sec = hours * 3600 + minutes * 60 + seconds
    return seconds_to_timestamp(total_sec)


def fetch_video_metadata(youtube_url: str) -> Dict[str, Any]:
    """
    Given a YouTube URL:
    1. Fetches title and channel/author name via YouTube's oEmbed endpoint (no OAuth needed).
    2. Checks if video duration can be obtained from the Data API using public API key
       (YOUTUBE_DATA_API_KEY env var) without OAuth. If key is missing/fails, gracefully returns None.
    3. Parses channel/title for a teacher's name using a lightweight LLM call.
    4. Matches channel against content_creators table.
    """
    video_id = extract_video_id(youtube_url)
    clean_url = f"https://www.youtube.com/watch?v=s{video_id}"

    # 1. oEmbed metadata fetch
    oembed_url = f"https://www.youtube.com/oembed?url=https://www.youtube.com/watch?v={video_id}&format=json"
    title = ""
    author_name = ""
    try:
        with httpx.Client(timeout=10.0) as client:
            resp = client.get(oembed_url)
            if resp.status_code == 200:
                data = resp.json()
                title = data.get("title", "")
                author_name = data.get("author_name", "")
            else:
                logger.warning(f"oEmbed fetch returned status {resp.status_code} for video {video_id}")
    except Exception as e:
        logger.warning(f"Failed to fetch oEmbed metadata for {youtube_url}: {e}")

    # 2. Duration check via YouTube Data API v3 (Public API Key, videos.list, contentDetails)
    # Note: Duration via Data API requires only a public API key (no OAuth).
    # If YOUTUBE_DATA_API_KEY is not configured or request fails, we skip this cross-check
    # and rely solely on the agent's self-reported total_video_duration in Step 4.
    duration_str: Optional[str] = None
    data_api_key = os.getenv("YOUTUBE_DATA_API_KEY", "").strip()
    if data_api_key:
        try:
            data_api_url = f"https://www.googleapis.com/youtube/v3/videos?part=contentDetails&id={video_id}&key={data_api_key}"
            with httpx.Client(timeout=8.0) as client:
                data_resp = client.get(data_api_url)
                if data_resp.status_code == 200:
                    items = data_resp.json().get("items", [])
                    if items:
                        iso_dur = items[0].get("contentDetails", {}).get("duration", "")
                        duration_str = parse_iso8601_duration(iso_dur)
        except Exception as e:
            logger.warning(f"YouTube Data API duration check failed for {video_id}: {e}")

    # 3. Teacher name parsing from title/channel (Meta LLM call with regex heuristic fallback)
    teacher_name = extract_teacher_name(title, author_name)

    # 4. Match against existing content_creators in Supabase
    creator_match = match_content_creator(author_name)

    return {
        "video_id": video_id,
        "youtube_url": clean_url,
        "title": title,
        "author_name": author_name,
        "duration": duration_str,
        "duration_source": "data_api" if duration_str else "self_reported_fallback",
        "teacher_name": teacher_name,
        "creator_match": creator_match,
    }


def extract_teacher_name(title: str, channel_name: str, api_key: Optional[str] = None) -> Optional[str]:
    """
    Extracts teacher's personal name from title and channel name using Meta LLM (or fallback heuristic).
    Low-stakes, single quick call.
    """
    if not title and not channel_name:
        return None

    # First check quick regex heuristics (e.g. "by Alakh Pandey", "Alakh Sir", "Prof. Verma")
    m = re.search(r"\b(?:by|sir|prof|dr\.?)\s+([A-Z][a-z]+(?:\s+[A-Z][a-z]+)?)\b", title, re.IGNORECASE)
    if m:
        return m.group(0).strip()

    # Try Meta LLM call
    try:
        provider, client_type, client = get_llm_client(api_key=api_key or os.getenv("META_API_KEY", ""), model_name="muse-spark-1.3-contributor")
        prompt = f"""Given this educational YouTube video title and channel name, extract the teacher or educator's personal name if mentioned.
Title: "{title}"
Channel: "{channel_name}"

Respond with ONLY the teacher's name (e.g. "Alakh Pandey", "Mohit Tyagi", "HC Verma"), or "null" if no individual educator name is found."""

        if provider == "meta" or provider == "deepseek":
            res = client.chat.completions.create(
                model="muse-spark-1.3-contributor",
                messages=[{"role": "user", "content": prompt}],
                temperature=0.0,
                max_tokens=30,
            )
            val = res.choices[0].message.content.strip().strip('"\'')
            if val and val.lower() != "null":
                return val
        elif provider == "gemini":
            from google.genai import types
            res = client.models.generate_content(
                model="gemini-2.0-flash-lite",
                contents=prompt,
            )
            val = (res.text or "").strip().strip('"\'')
            if val and val.lower() != "null":
                return val
    except Exception as e:
        logger.debug(f"LLM teacher extraction skipped: {e}")

    return None


def match_content_creator(channel_name: str) -> Dict[str, Any]:
    """
    Matches the YouTube channel name against existing rows in Supabase public.content_creators.
    
    NOTE ON COLUMN VERIFICATION:
    # Confirmed column is 'channel_name' via direct Supabase inspection (rows contain id, channel_name, youtube_channel_id, subject_focus).
    """
    if not channel_name:
        return {"exact_match": None, "fuzzy_candidates": []}

    try:
        sb = get_supabase_client()
        # Direct exact / case-insensitive check on channel_name
        res = sb.table("content_creators").select("*").ilike("channel_name", channel_name.strip()).execute()
        if res.data:
            return {"exact_match": res.data[0], "fuzzy_candidates": []}

        # Substring / fuzzy search
        all_creators = sb.table("content_creators").select("*").limit(100).execute().data or []
        target_lower = channel_name.lower().strip()
        candidates = []
        for c in all_creators:
            c_name = (c.get("channel_name") or "").lower().strip()
            if not c_name:
                continue
            if c_name in target_lower or target_lower in c_name:
                candidates.append(c)

        return {"exact_match": None, "fuzzy_candidates": candidates}
    except Exception as e:
        logger.warning(f"Failed to query content_creators table: {e}")
        return {"exact_match": None, "fuzzy_candidates": []}


# =========================================================================
# STEP 3: NORMALIZE AGENT OUTPUT (LLM CALL)
# =========================================================================

NORMALIZE_PROMPT_TEMPLATE = """You will receive a video content breakdown in some format — it may be JSON, markdown, or plain text, and the exact field names or structure may vary. Extract the information regardless of format.

Raw input:
{raw_agent_output}

Normalize it into exactly this JSON structure, no markdown, no preamble:

{{
  "total_video_duration": "HH:MM:SS",
  "topics": [
    {{
      "topic_label": "string",
      "start_timestamp": "HH:MM:SS",
      "end_timestamp": "HH:MM:SS",
      "concept_summary": "string",
      "is_prerequisite": true or false,
      "segments": [
        {{
          "label": "string",
          "type": "concept" or "practice_questions",
          "question_types": ["array of strings, empty if type is concept"],
          "start_timestamp": "HH:MM:SS",
          "end_timestamp": "HH:MM:SS"
        }}
      ]
    }}
  ]
}}

If a field is missing from the input, make your best reasonable inference from context rather than inventing unrelated content. Do not alter or "correct" any timestamps you find — pass them through exactly as given, even if they look inconsistent; consistency checking happens separately."""


def normalize_agent_output(raw_agent_output: str) -> Dict[str, Any]:
    """
    Calls Meta LLM (matching project default muse-spark-1.3-contributor with fallbacks)
    to normalize arbitrary raw agent output into the strict JSON schema.
    """
    if not raw_agent_output or not raw_agent_output.strip():
        raise ValueError("Raw agent output cannot be empty.")

    prompt = NORMALIZE_PROMPT_TEMPLATE.format(raw_agent_output=raw_agent_output.strip())

    meta_key = os.getenv("META_API_KEY")
    if not meta_key:
        raise ValueError("META_API_KEY is not configured in environment (.env).")
    meta_key = meta_key.strip("'\" ")
    provider, client_type, client = get_llm_client(api_key=meta_key, model_name="muse-spark-1.3-contributor")

    content_str = ""
    if provider == "meta" or provider == "deepseek":
        try:
            res = client.chat.completions.create(
                model="muse-spark-1.3-contributor",
                messages=[{"role": "user", "content": prompt}],
                temperature=0.1,
                max_tokens=4000,
            )
            content_str = res.choices[0].message.content or ""
            if hasattr(res, "usage") and res.usage:
                log_token_usage("normalize_agent_output", "muse-spark-1.3-contributor", 1, res.usage.prompt_tokens, res.usage.completion_tokens)
        except Exception as e:
            logger.warning(f"Primary Meta model failed, falling back to 1.2: {e}")
            res = client.chat.completions.create(
                model="muse-spark-1.3-contributor",
                messages=[{"role": "user", "content": prompt}],
                temperature=0.1,
                max_tokens=4000,
            )
            content_str = res.choices[0].message.content or ""
    elif provider == "gemini":
        res = client.models.generate_content(
            model="gemini-2.0-flash-lite",
            contents=prompt,
        )
        content_str = res.text or ""

    parsed = json_repair.loads(content_str)
    if not isinstance(parsed, dict) or "topics" not in parsed:
        raise ValueError("LLM failed to return a valid JSON structure with 'topics'.")

    # Basic field normalization
    if "total_video_duration" not in parsed or not parsed["total_video_duration"]:
        # Fallback to last topic end timestamp if present
        topics = parsed.get("topics", [])
        if topics:
            parsed["total_video_duration"] = topics[-1].get("end_timestamp", "00:00:00")
        else:
            parsed["total_video_duration"] = "00:00:00"

    parsed["total_video_duration"] = normalize_timestamp_str(parsed["total_video_duration"])

    for topic in parsed.get("topics", []):
        topic["start_timestamp"] = normalize_timestamp_str(topic.get("start_timestamp", "00:00:00"))
        topic["end_timestamp"] = normalize_timestamp_str(topic.get("end_timestamp", "00:00:00"))
        topic["is_prerequisite"] = bool(topic.get("is_prerequisite", False))
        topic["concept_summary"] = str(topic.get("concept_summary", ""))
        for seg in topic.get("segments", []):
            seg["start_timestamp"] = normalize_timestamp_str(seg.get("start_timestamp", "00:00:00"))
            seg["end_timestamp"] = normalize_timestamp_str(seg.get("end_timestamp", "00:00:00"))
            seg["type"] = "practice_questions" if seg.get("type") == "practice_questions" else "concept"
            if not isinstance(seg.get("question_types"), list):
                seg["question_types"] = [] if seg["type"] == "concept" else [str(seg.get("question_types", ""))]

    return parsed


# =========================================================================
# STEP 4: DETERMINISTIC COVERAGE VALIDATION (PLAIN CODE, NO LLM)
# =========================================================================

def validate_coverage(normalized: Dict[str, Any]) -> Dict[str, Any]:
    """
    Deterministic Python validator that checks, on the normalized JSON:
      a. topics[i].end_timestamp == topics[i+1].start_timestamp for all i
      b. topics[0].start_timestamp == '00:00:00'
      c. topics[-1].end_timestamp == total_video_duration
      d. within each topic: segments[i].end == segments[i+1].start for all i
      e. segments[0].start == topic.start, segments[-1].end == topic.end

    Returns structured result:
      {"valid": bool, "gaps": [{"location": "topic"|"segment", "after": "...", "missing_start": "HH:MM:SS", "missing_end": "HH:MM:SS", "context": "..."}]}
    """
    gaps: List[Dict[str, Any]] = []

    topics = normalized.get("topics", [])
    total_duration_str = normalize_timestamp_str(normalized.get("total_video_duration", "00:00:00"))
    total_duration_sec = timestamp_to_seconds(total_duration_str)

    if not topics:
        return {
            "valid": False,
            "gaps": [{
                "location": "topic",
                "after": "start_of_video",
                "missing_start": "00:00:00",
                "missing_end": total_duration_str,
                "context": "No topics found in the breakdown."
            }]
        }

    # b. Check first topic start == 00:00:00
    first_start_sec = timestamp_to_seconds(topics[0].get("start_timestamp", ""))
    if first_start_sec > 0:
        gaps.append({
            "location": "topic",
            "after": "video_start",
            "missing_start": "00:00:00",
            "missing_end": topics[0].get("start_timestamp", "00:00:00"),
            "context": f"Gap before first topic '{topics[0].get('topic_label', '')}'"
        })

    # a. Check consecutive topics
    for i in range(len(topics) - 1):
        curr_end_sec = timestamp_to_seconds(topics[i].get("end_timestamp", ""))
        next_start_sec = timestamp_to_seconds(topics[i+1].get("start_timestamp", ""))
        if curr_end_sec < next_start_sec:
            gaps.append({
                "location": "topic",
                "after": topics[i].get("topic_label", f"Topic {i+1}"),
                "missing_start": topics[i].get("end_timestamp", ""),
                "missing_end": topics[i+1].get("start_timestamp", ""),
                "context": f"Gap between '{topics[i].get('topic_label', '')}' and '{topics[i+1].get('topic_label', '')}'"
            })
        elif curr_end_sec > next_start_sec:
            gaps.append({
                "location": "topic",
                "after": topics[i].get("topic_label", f"Topic {i+1}"),
                "missing_start": topics[i+1].get("start_timestamp", ""),
                "missing_end": topics[i].get("end_timestamp", ""),
                "context": f"Overlap between '{topics[i].get('topic_label', '')}' and '{topics[i+1].get('topic_label', '')}'"
            })

    # c. Check last topic end == total_video_duration
    last_end_sec = timestamp_to_seconds(topics[-1].get("end_timestamp", ""))
    if total_duration_sec > 0 and last_end_sec < total_duration_sec:
        gaps.append({
            "location": "topic",
            "after": topics[-1].get("topic_label", f"Topic {len(topics)}"),
            "missing_start": topics[-1].get("end_timestamp", ""),
            "missing_end": total_duration_str,
            "context": f"Gap after final topic '{topics[-1].get('topic_label', '')}' to end of video"
        })

    # d & e. Check segments within each topic
    for t_idx, topic in enumerate(topics):
        t_label = topic.get("topic_label", f"Topic {t_idx+1}")
        t_start_sec = timestamp_to_seconds(topic.get("start_timestamp", ""))
        t_end_sec = timestamp_to_seconds(topic.get("end_timestamp", ""))
        segments = topic.get("segments", [])

        if not segments:
            gaps.append({
                "location": "segment",
                "after": f"{t_label} (topic start)",
                "missing_start": topic.get("start_timestamp", ""),
                "missing_end": topic.get("end_timestamp", ""),
                "context": f"Topic '{t_label}' has no segments defined."
            })
            continue

        # e (start). segments[0].start == topic.start
        s0_start_sec = timestamp_to_seconds(segments[0].get("start_timestamp", ""))
        if s0_start_sec > t_start_sec:
            gaps.append({
                "location": "segment",
                "after": f"{t_label} (start)",
                "missing_start": topic.get("start_timestamp", ""),
                "missing_end": segments[0].get("start_timestamp", ""),
                "context": f"Segment start gap inside topic '{t_label}' before '{segments[0].get('label', '')}'"
            })

        # d. segments[i].end == segments[i+1].start
        for s_idx in range(len(segments) - 1):
            s_curr_end = timestamp_to_seconds(segments[s_idx].get("end_timestamp", ""))
            s_next_start = timestamp_to_seconds(segments[s_idx+1].get("start_timestamp", ""))
            if s_curr_end < s_next_start:
                gaps.append({
                    "location": "segment",
                    "after": f"{t_label} -> {segments[s_idx].get('label', f'Segment {s_idx+1}')}",
                    "missing_start": segments[s_idx].get("end_timestamp", ""),
                    "missing_end": segments[s_idx+1].get("start_timestamp", ""),
                    "context": f"Gap between segment '{segments[s_idx].get('label', '')}' and '{segments[s_idx+1].get('label', '')}' in topic '{t_label}'"
                })

        # e (end). segments[-1].end == topic.end
        s_last_end_sec = timestamp_to_seconds(segments[-1].get("end_timestamp", ""))
        if s_last_end_sec < t_end_sec:
            gaps.append({
                "location": "segment",
                "after": f"{t_label} -> {segments[-1].get('label', f'Segment {len(segments)}')}",
                "missing_start": segments[-1].get("end_timestamp", ""),
                "missing_end": topic.get("end_timestamp", ""),
                "context": f"Segment end gap inside topic '{t_label}' after '{segments[-1].get('label', '')}'"
            })

    return {
        "valid": len(gaps) == 0,
        "gaps": gaps,
    }


# =========================================================================
# STEP 5: GAP HANDLING & MERGING
# =========================================================================

GAP_PROMPT_TEMPLATE = """The video breakdown you provided is missing coverage from {missing_start} to {missing_end}. Please re-watch just this window and describe what is covered, using the same format:

{{
  "label": "string",
  "type": "concept" or "practice_questions",
  "question_types": ["array, empty if concept"],
  "start_timestamp": "{missing_start}",
  "end_timestamp": "{missing_end}"
}}"""


def generate_gap_prompts(validation_result: Dict[str, Any]) -> List[Dict[str, Any]]:
    """
    Generates copy-able prompt text for each identified gap.
    """
    prompts = []
    for gap in validation_result.get("gaps", []):
        m_start = gap.get("missing_start", "00:00:00")
        m_end = gap.get("missing_end", "00:00:00")
        prompt_text = GAP_PROMPT_TEMPLATE.format(missing_start=m_start, missing_end=m_end)
        prompts.append({
            "prompt_text": prompt_text,
            "missing_start": m_start,
            "missing_end": m_end,
            "location": gap.get("location", "segment"),
            "context": gap.get("context", ""),
        })
    return prompts


def merge_gap_fills(normalized: Dict[str, Any], gap_responses: List[Any]) -> Dict[str, Any]:
    """
    Merges user-pasted gap fill responses into the normalized JSON by timestamp position.
    Gap responses can be raw JSON text or parsed dicts/lists.
    """
    import copy
    updated = copy.deepcopy(normalized)
    topics = updated.get("topics", [])

    new_segments = []
    for raw_item in gap_responses:
        if isinstance(raw_item, str):
            try:
                parsed_item = json_repair.loads(raw_item)
            except Exception:
                continue
        else:
            parsed_item = raw_item

        if isinstance(parsed_item, list):
            new_segments.extend(parsed_item)
        elif isinstance(parsed_item, dict):
            # Check if user pasted a topic wrapper or a single segment
            if "segments" in parsed_item and isinstance(parsed_item["segments"], list):
                new_segments.extend(parsed_item["segments"])
            else:
                new_segments.append(parsed_item)

    for seg in new_segments:
        s_start_sec = timestamp_to_seconds(seg.get("start_timestamp", ""))
        s_end_sec = timestamp_to_seconds(seg.get("end_timestamp", ""))
        if s_end_sec <= s_start_sec:
            continue

        clean_seg = {
            "label": seg.get("label") or "Gap Fill",
            "type": "practice_questions" if seg.get("type") == "practice_questions" else "concept",
            "question_types": seg.get("question_types") if isinstance(seg.get("question_types"), list) else [],
            "start_timestamp": normalize_timestamp_str(seg.get("start_timestamp", "")),
            "end_timestamp": normalize_timestamp_str(seg.get("end_timestamp", "")),
        }

        # Find which topic this segment belongs to by timestamp overlap
        placed = False
        for topic in topics:
            t_start_sec = timestamp_to_seconds(topic.get("start_timestamp", ""))
            t_end_sec = timestamp_to_seconds(topic.get("end_timestamp", ""))

            # If segment sits inside or extends topic
            if s_start_sec >= t_start_sec and s_end_sec <= t_end_sec:
                topic.setdefault("segments", []).append(clean_seg)
                topic["segments"].sort(key=lambda s: timestamp_to_seconds(s.get("start_timestamp", "")))
                placed = True
                break
            elif abs(s_start_sec - t_end_sec) <= 2:  # Sits right after topic
                topic.setdefault("segments", []).append(clean_seg)
                topic["end_timestamp"] = clean_seg["end_timestamp"]
                topic["segments"].sort(key=lambda s: timestamp_to_seconds(s.get("start_timestamp", "")))
                placed = True
                break
            elif abs(s_end_sec - t_start_sec) <= 2:  # Sits right before topic
                topic.setdefault("segments", []).append(clean_seg)
                topic["start_timestamp"] = clean_seg["start_timestamp"]
                topic["segments"].sort(key=lambda s: timestamp_to_seconds(s.get("start_timestamp", "")))
                placed = True
                break

        if not placed:
            # Create a standalone topic for this gap fill
            new_topic = {
                "topic_label": clean_seg["label"],
                "start_timestamp": clean_seg["start_timestamp"],
                "end_timestamp": clean_seg["end_timestamp"],
                "concept_summary": f"Coverage for {clean_seg['start_timestamp']} to {clean_seg['end_timestamp']}",
                "is_prerequisite": False,
                "segments": [clean_seg],
            }
            topics.append(new_topic)

    # Sort topics by start_timestamp
    topics.sort(key=lambda t: timestamp_to_seconds(t.get("start_timestamp", "")))
    updated["topics"] = topics
    return updated


# =========================================================================
# STEP 6: TOPIC & SUBTOPIC MATCHING (EMBEDDING RETRIEVAL + LLM CONFIRMATION)
# =========================================================================

def find_topic_subtopic_candidates(
    topic_label: Optional[str] = None,
    concept_summary: Optional[str] = None,
    chapter_id: Optional[str] = None,
    query_text: Optional[str] = None,
    top_k_topics: int = 5,
    top_k_subtopics: int = 5,
    api_key: Optional[str] = None
) -> Dict[str, Any]:
    """
    Given a video topic label + concept summary, OR a direct query_text (such as key_concepts_summary),
    generates an OpenAI embedding (text-embedding-3-small) and finds:
    1. Top-k candidate topics for the chapter with similarity scores.
    2. Candidate subtopics under each candidate topic with similarity scores.

    Returns:
    {
        "topic_candidates": [
            {
                "topic_id": "...",
                "name": "...",
                "similarity": 0.85,
                "subtopics": [
                    {"subtopic_id": "...", "name": "...", "similarity": 0.88},
                    ...
                ]
            },
            ...
        ]
    }
    """
    if not chapter_id:
        return {"topic_candidates": []}

    sb = get_supabase_client()

    # 1. Format query text and compute OpenAI embedding
    if not query_text or not query_text.strip():
        query_parts = [p.strip() for p in [topic_label, concept_summary] if p and p.strip()]
        resolved_query = ". ".join(query_parts) if query_parts else "Topic"
    else:
        resolved_query = query_text.strip()

    query_embs = embed_texts_openai([resolved_query], api_key=api_key)
    if not query_embs:
        return {"topic_candidates": []}
    query_vec = query_embs[0]

    # 2. Query all topic embeddings for this chapter
    topic_rows_query = sb.table("topic_subtopic_embeddings")\
        .select("id, topic_id, name, embedding")\
        .eq("chapter_id", chapter_id)\
        .not_.is_("topic_id", "null")
    topic_rows = topic_rows_query.execute().data or []

    # If no embeddings found for this chapter, trigger on-demand embedding backfill for the chapter
    if not topic_rows:
        try:
            from backend.services.embedding_service import embed_and_store_topic_subtopic_taxonomy
            embed_and_store_topic_subtopic_taxonomy(chapter_id=chapter_id, api_key=api_key)
            topic_rows = topic_rows_query.execute().data or []
        except Exception as e:
            logger.warning(f"On-demand chapter taxonomy embedding failed for chapter '{chapter_id}': {e}")

    # 3. Query textbook chunks for this chapter to blend textbook similarity into scoring
    tb_topic_embs: Dict[str, List[List[float]]] = {}
    tb_subtopic_embs: Dict[str, List[List[float]]] = {}
    try:
        tb_res = sb.table("textbook_chunks")\
            .select("id, topic_id, subtopic_id, embedding")\
            .eq("chapter_id", chapter_id)\
            .not_.is_("embedding", "null")\
            .execute()
        for row in (tb_res.data or []):
            raw_emb = row.get("embedding")
            if not raw_emb:
                continue
            if isinstance(raw_emb, str):
                raw_emb = json.loads(raw_emb)
            tid = row.get("topic_id")
            sid = row.get("subtopic_id")
            if tid:
                tb_topic_embs.setdefault(str(tid), []).append(raw_emb)
            if sid:
                tb_subtopic_embs.setdefault(str(sid), []).append(raw_emb)
    except Exception as tb_err:
        logger.warning(f"Failed to fetch textbook chunks for blending in chapter '{chapter_id}': {tb_err}")

    # 4. Compute similarity against topics (blended: 0.5 * taxonomy + 0.5 * best_textbook_chunk)
    scored_topics = []
    for r in topic_rows:
        tid = str(r.get("topic_id"))
        t_name = r.get("name")
        emb = r.get("embedding")
        if not tid or not emb:
            continue
        if isinstance(emb, str):
            emb = json.loads(emb)
        tax_sim = float(cosine_similarity(query_vec, emb))

        # Best textbook chunk score for this topic
        topic_chunk_embs = tb_topic_embs.get(tid, [])
        best_tb_score = max((float(cosine_similarity(query_vec, te)) for te in topic_chunk_embs), default=None)

        if best_tb_score is not None:
            blended_sim = 0.5 * tax_sim + 0.5 * best_tb_score
        else:
            blended_sim = tax_sim

        scored_topics.append({
            "topic_id": tid,
            "name": t_name,
            "similarity": round(blended_sim, 4),
            "taxonomy_similarity": round(tax_sim, 4),
            "textbook_similarity": round(best_tb_score, 4) if best_tb_score is not None else None
        })

    # Sort topics descending by blended similarity
    scored_topics.sort(key=lambda x: x["similarity"], reverse=True)
    top_topics = scored_topics[:top_k_topics]

    # 5. For candidate topics, fetch and score subtopics
    candidate_topic_ids = [t["topic_id"] for t in top_topics]

    subtopics_db = []
    if candidate_topic_ids:
        sub_meta_res = sb.table("subtopics")\
            .select("id, topic_id, name")\
            .in_("topic_id", candidate_topic_ids)\
            .execute()
        subtopics_db = sub_meta_res.data or []

    subtopic_ids = [s["id"] for s in subtopics_db]

    subtopic_embs_map = {}
    if subtopic_ids:
        sub_embs_res = sb.table("topic_subtopic_embeddings")\
            .select("subtopic_id, name, embedding")\
            .in_("subtopic_id", subtopic_ids)\
            .execute()
        for se in (sub_embs_res.data or []):
            sid = se.get("subtopic_id")
            s_emb = se.get("embedding")
            if sid and s_emb:
                if isinstance(s_emb, str):
                    s_emb = json.loads(s_emb)
                subtopic_embs_map[str(sid)] = s_emb

    # Group and score subtopics per candidate topic
    topic_candidates_result = []
    for t in top_topics:
        t_id = t["topic_id"]
        t_subs_meta = [s for s in subtopics_db if str(s.get("topic_id")) == t_id]

        scored_subs = []
        for sm in t_subs_meta:
            s_id = str(sm["id"])
            s_name = sm.get("name")
            s_emb = subtopic_embs_map.get(s_id)
            sub_tax_sim = float(cosine_similarity(query_vec, s_emb)) if s_emb else 0.0

            # Best textbook chunk score for this subtopic
            sub_chunk_embs = tb_subtopic_embs.get(s_id, [])
            best_sub_tb_score = max((float(cosine_similarity(query_vec, te)) for te in sub_chunk_embs), default=None)

            if best_sub_tb_score is not None:
                sub_blended_sim = 0.5 * sub_tax_sim + 0.5 * best_sub_tb_score
            else:
                sub_blended_sim = sub_tax_sim

            scored_subs.append({
                "subtopic_id": s_id,
                "name": s_name,
                "similarity": round(sub_blended_sim, 4),
                "taxonomy_similarity": round(sub_tax_sim, 4),
                "textbook_similarity": round(best_sub_tb_score, 4) if best_sub_tb_score is not None else None
            })

        scored_subs.sort(key=lambda x: x["similarity"], reverse=True)
        top_subs = scored_subs[:top_k_subtopics]

        topic_candidates_result.append({
            "topic_id": t["topic_id"],
            "name": t["name"],
            "similarity": t["similarity"],
            "taxonomy_similarity": t["taxonomy_similarity"],
            "textbook_similarity": t["textbook_similarity"],
            "subtopics": top_subs
        })

    return {
        "topic_candidates": topic_candidates_result
    }


TOPIC_MATCH_PROMPT_TEMPLATE = """Match this video topic to the correct curriculum topic and subtopic in the database, and synthesize an LLM-optimized concept summary.

Video topic label: "{topic_label}"
Video topic summary: "{concept_summary}"
Video segments (concept and practice sections with timestamps):
{segments_json}

Available candidate topics and subtopics in this chapter (pre-filtered and ranked by semantic relevance):
{candidate_curriculum_text}

Task:
1. Match the video topic label to the best curriculum topic and subtopic:
   - "matched_topic_id": UUID of the matching topic from the candidates above. Return null if no topic is a genuine conceptual match; do not guess.
   - "matched_subtopic_id": UUID of the matching subtopic under that topic. Return null if no candidate subtopic fits the specific lesson (meaning a new subtopic should be proposed under this topic), or if matched_topic_id is null.
2. "confidence": Number between 0.0 and 1.0 reflecting confidence in the match.
3. "key_concepts_summary": 3-5 sentences covering what this video topic teaches, how it connects to the broader chapter, and which specific sub-concepts and practice-question types it covers (pull from the segments' labels and question_types) — written for another LLM to later judge relevance to a specific missed question, not for a human reader.

Respond as JSON:
{{
  "matched_topic_id": "uuid or null",
  "matched_subtopic_id": "uuid or null",
  "confidence": number,
  "key_concepts_summary": "string"
}}"""


# Default completion budget for a topic-match call. Reasoning models (muse-spark-1.3-contributor
# in particular) sometimes burn nearly the entire budget on hidden reasoning tokens before ever
# emitting the JSON answer, returning empty content with finish_reason="length" -- observed live
# even on short prompts, not just long/complex ones. See TOPIC_MATCH_RETRY_MAX_TOKENS below.
TOPIC_MATCH_MAX_TOKENS = 4000

# Retry ceiling used once, only when the truncated-empty-content signature is detected. Picked from
# live replay evidence: failing calls exhausted ~3997/4000 tokens on reasoning alone, while every
# successful call observed (including on the same topics, same model) finished under ~2600 total
# completion tokens. 10000 gives >2.5x headroom over the observed failure point without being
# unbounded.
TOPIC_MATCH_RETRY_MAX_TOKENS = 10000

# A completion counts as "truncated with nothing to show for it" only when all three hold: no
# usable content came back, the API itself reported it stopped because of the length limit (not
# just an empty-but-intentional answer), and the reasoning tokens consumed were close to whatever
# max_tokens ceiling was actually used for that call -- i.e. reasoning alone ate the budget.
TRUNCATION_REASONING_TOKEN_FRACTION = 0.9


def _call_topic_match_llm(
    provider: str,
    client: Any,
    target_model: str,
    prompt: str,
    max_tokens: int,
) -> Tuple[str, Optional[str], Optional[int]]:
    """
    Makes one topic-match completion call. Returns (content_str, finish_reason, reasoning_tokens).
    finish_reason / reasoning_tokens are None when the provider doesn't expose them (e.g. Gemini).
    """
    if provider == "meta" or provider == "deepseek":
        res = client.chat.completions.create(
            model=target_model,
            messages=[{"role": "user", "content": prompt}],
            temperature=0.1,
            max_tokens=max_tokens,
        )
        choice = res.choices[0]
        content_str = choice.message.content or ""
        finish_reason = getattr(choice, "finish_reason", None)
        reasoning_tokens = None
        usage = getattr(res, "usage", None)
        if usage is not None:
            details = getattr(usage, "completion_tokens_details", None)
            if details is not None:
                reasoning_tokens = getattr(details, "reasoning_tokens", None)
        log_token_usage("match_topics_to_curriculum", target_model, 1, res)
        return content_str, finish_reason, reasoning_tokens

    if provider == "gemini":
        res = client.models.generate_content(
            model="gemini-2.0-flash-lite",
            contents=prompt,
        )
        log_token_usage("match_topics_to_curriculum", "gemini-2.0-flash-lite", 1, res)
        return (res.text or ""), None, None

    return "", None, None


def _is_truncated_empty(content_str: str, finish_reason: Optional[str], reasoning_tokens: Optional[int], max_tokens: int) -> bool:
    """True if this looks like the 'reasoning ate the whole budget, nothing emitted' failure mode."""
    if content_str.strip():
        return False
    if finish_reason != "length":
        return False
    if reasoning_tokens is None:
        return False
    return reasoning_tokens >= TRUNCATION_REASONING_TOKEN_FRACTION * max_tokens


def _format_candidate_curriculum_text(candidate_topics: List[Dict[str, Any]], fallback_db_topics: List[Dict[str, Any]]) -> str:
    """Formats candidate topics and their subtopics into a clean, structured prompt text."""
    if not candidate_topics:
        # Fallback to flat topic list if embedding search returned empty
        lines = []
        for t in fallback_db_topics:
            lines.append(f'- Topic ID: {t.get("id")}, Name: "{t.get("name")}"')
        return "\n".join(lines) if lines else "No topics registered for this chapter."

    lines = []
    for t in candidate_topics:
        sim_str = f" (relevance: {t['similarity']:.2f})" if "similarity" in t else ""
        lines.append(f'- Topic ID: {t.get("topic_id")}, Name: "{t.get("name")}"{sim_str}')
        subtopics = t.get("subtopics") or []
        if subtopics:
            for s in subtopics:
                s_sim_str = f" (relevance: {s['similarity']:.2f})" if "similarity" in s else ""
                lines.append(f'  * Subtopic ID: {s.get("subtopic_id")}, Name: "{s.get("name")}"{s_sim_str}')
        else:
            lines.append('  * (No registered subtopics under this topic)')
    return "\n".join(lines)


def match_topics_to_curriculum(
    validated_json: Dict[str, Any],
    db_topics: List[Dict[str, Any]],
    chapter_id: Optional[str] = None,
    model_name: str = "muse-spark-1.3-contributor"
) -> List[Dict[str, Any]]:
    """
    For each topic in the validated JSON:
    1. Uses OpenAI embeddings (text-embedding-3-small) to retrieve candidate topics + subtopics
       ranked by cosine similarity.
    2. Makes one LLM call to match the video topic to the best syllabus topic AND subtopic.
    3. Synthesizes an LLM-optimized key_concepts_summary.
    """
    topics = validated_json.get("topics", [])
    if not topics:
        return []

    # Derive chapter_id from db_topics if not explicitly provided
    resolved_chapter_id = chapter_id
    if not resolved_chapter_id and db_topics:
        resolved_chapter_id = db_topics[0].get("chapter_id")

    meta_key = os.getenv("META_API_KEY")
    if not meta_key:
        raise ValueError("META_API_KEY is not configured in environment (.env).")
    meta_key = meta_key.strip("'\" ")
    target_model = model_name or "muse-spark-1.3-contributor"
    provider, client_type, client = get_llm_client(api_key=meta_key, model_name=target_model)

    results = []
    for topic in topics:
        t_label = topic.get("topic_label", "")
        c_summary = topic.get("concept_summary", "")
        segments_json_str = json.dumps(topic.get("segments", []), indent=2)

        # 1. Embedding-based candidate retrieval
        candidate_hierarchy = []
        if resolved_chapter_id:
            try:
                candidates_res = find_topic_subtopic_candidates(
                    topic_label=t_label,
                    concept_summary=c_summary,
                    chapter_id=resolved_chapter_id,
                    top_k_topics=5,
                    top_k_subtopics=5
                )
                candidate_hierarchy = candidates_res.get("topic_candidates", [])
            except Exception as cand_err:
                logger.warning(f"Candidate retrieval error for '{t_label}': {cand_err}")

        candidate_curriculum_str = _format_candidate_curriculum_text(candidate_hierarchy, db_topics)

        prompt = TOPIC_MATCH_PROMPT_TEMPLATE.format(
            topic_label=t_label,
            concept_summary=c_summary,
            segments_json=segments_json_str,
            candidate_curriculum_text=candidate_curriculum_str,
        )

        content_str, finish_reason, reasoning_tokens = "", None, None
        call_failed = False
        try:
            content_str, finish_reason, reasoning_tokens = _call_topic_match_llm(
                provider, client, target_model, prompt, TOPIC_MATCH_MAX_TOKENS
            )
        except Exception as e:
            logger.warning(f"Topic matching LLM call failed for '{t_label}': {e}")
            call_failed = True

        retry_outcome = None
        if not call_failed and _is_truncated_empty(content_str, finish_reason, reasoning_tokens, TOPIC_MATCH_MAX_TOKENS):
            logger.warning(
                f"Truncation detected for '{t_label}' (model={target_model}): empty content, "
                f"finish_reason={finish_reason}, reasoning_tokens={reasoning_tokens}/{TOPIC_MATCH_MAX_TOKENS}. "
                f"Retrying once with max_tokens={TOPIC_MATCH_RETRY_MAX_TOKENS}."
            )
            try:
                content_str, finish_reason, reasoning_tokens = _call_topic_match_llm(
                    provider, client, target_model, prompt, TOPIC_MATCH_RETRY_MAX_TOKENS
                )
            except Exception as e:
                logger.warning(f"Retry call also failed for '{t_label}': {e}")
                content_str, finish_reason, reasoning_tokens = "", None, None

            if content_str.strip():
                retry_outcome = "retried-and-succeeded"
            else:
                retry_outcome = "retried-and-still-failed"
                logger.warning(
                    f"Retry for '{t_label}' (model={target_model}) still produced no usable content "
                    f"(finish_reason={finish_reason}, reasoning_tokens={reasoning_tokens}/{TOPIC_MATCH_RETRY_MAX_TOKENS}). "
                    f"Falling back to a genuine no-match."
                )

        if call_failed or not content_str.strip():
            content_str = "{}"

        parsed_match = json_repair.loads(content_str)
        if not isinstance(parsed_match, dict):
            parsed_match = {}

        matched_id = parsed_match.get("matched_topic_id")
        matched_subtopic_id = parsed_match.get("matched_subtopic_id")

        # Validate that matched_id actually belongs to the db_topics list
        valid_ids = {str(t["id"]) for t in db_topics if "id" in t}
        if matched_id and str(matched_id) not in valid_ids:
            matched_id = None

        # Validate that matched_subtopic_id belongs to that matched topic
        if matched_id:
            candidate_topic_entry = next((tc for tc in candidate_hierarchy if tc["topic_id"] == str(matched_id)), None)
            valid_sub_ids = {s["subtopic_id"] for s in (candidate_topic_entry.get("subtopics") or [])} if candidate_topic_entry else set()
            if matched_subtopic_id and valid_sub_ids and str(matched_subtopic_id) not in valid_sub_ids:
                matched_subtopic_id = None
        else:
            matched_subtopic_id = None

        confidence = float(parsed_match.get("confidence", 0.0) if parsed_match.get("confidence") is not None else 0.0)

        # Guard: a null match paired with non-zero confidence is a contradiction
        if matched_id is None:
            if confidence > 0.0:
                logger.warning(
                    f"Match guard: '{t_label}' returned matched_topic_id=null with confidence={confidence} "
                    f"(model={target_model}) -- treating as a failed match, forcing confidence to 0.0."
                )
                confidence = 0.0
            matched_subtopic_id = None

        key_concepts = parsed_match.get("key_concepts_summary") or c_summary or f"Topic covering {t_label}"

        if retry_outcome is not None:
            match_outcome = retry_outcome
        else:
            match_outcome = "genuine-no-match" if matched_id is None else "matched"

        logger.info(
            f"Match outcome for '{t_label}' (model={target_model}): {match_outcome} | "
            f"matched_topic_id={matched_id} matched_subtopic_id={matched_subtopic_id} confidence={confidence}"
        )

        results.append({
            "topic_label": t_label,
            "start_timestamp": topic.get("start_timestamp"),
            "end_timestamp": topic.get("end_timestamp"),
            "matched_topic_id": matched_id,
            "matched_subtopic_id": matched_subtopic_id,
            "confidence": confidence,
            "key_concepts_summary": key_concepts,
            "candidate_matches": candidate_hierarchy,
            "segments": topic.get("segments", []),
            "is_prerequisite": topic.get("is_prerequisite", False),
            "concept_summary": c_summary,
            "model_name": target_model,
        })

    return results


# =========================================================================
# STEP 6.5: RECONCILE UNMATCHED SEGMENTS (RULE A ABSORPTION / RULE B NEW-TOPIC GATE)
# =========================================================================

# Rule B hard duration gate: an unmatched, non-overlapping segment must exceed this duration to be
# flagged as a new-topic candidate. This is a fixed threshold, never an LLM judgment call -- the
# LLM's key_concepts_summary is still surfaced to the reviewer as context/rationale, but it never
# substitutes for or overrides this check.
NEW_TOPIC_MIN_DURATION_SECONDS = 30 * 60


def _windows_overlap(a_start: int, a_end: int, b_start: int, b_end: int) -> bool:
    return a_start < b_end and b_start < a_end


def reconcile_unmatched_segments(
    results: List[Dict[str, Any]],
    db_topics: List[Dict[str, Any]],
) -> List[Dict[str, Any]]:
    """
    Post-processing pass over match_topics_to_curriculum's finalized output -- runs strictly after
    that function returns, so it only ever sees results already resolved by step 2's null-match
    guard and step 3's truncation retry. This function is a pure, additional pass over those final
    values; it does not re-open or re-run any per-topic LLM call, so it cannot interact with or
    break the guard/retry logic.

    Rule A (timestamp-overlap absorption): an unmatched entry whose [start, end] window overlaps a
    *matched* entry's window in the same batch isn't an independent claim on the curriculum -- its
    segments are folded into the overlapping matched entry (each marked with an absorption note) and
    it is dropped from the returned list entirely; it never becomes its own staged row.

    Rule B (new-topic candidate): applies only to what Rule A didn't absorb. An unmatched entry
    whose window doesn't overlap anything matched is flagged `is_new_topic_candidate=True` only if
    its duration exceeds NEW_TOPIC_MIN_DURATION_SECONDS -- a hard gate on duration alone. Anything
    unmatched, non-overlapping, and under the gate remains a plain genuine no-match, unchanged.

    For flagged candidates, also computes `new_topic_suggestion`: a suggested topic name (the
    video-topic's own label), a suggested subtopic name (the sole segment's label when there is
    exactly one segment -- specific enough to name -- otherwise the topic name itself, per spec),
    the chronologically nearest matched neighbor as an advisory position anchor, and the existing
    key_concepts_summary as reviewer-facing rationale. All of this is derived from data already
    computed by match_topics_to_curriculum -- no additional LLM call is made for it.
    """
    topic_names_by_id = {str(t["id"]): t.get("name") for t in db_topics if "id" in t}

    matched: List[Dict[str, Any]] = []
    unmatched: List[Dict[str, Any]] = []
    for r in results:
        (matched if r.get("matched_topic_id") else unmatched).append(r)

    for m in matched:
        m["_start_sec"] = timestamp_to_seconds(m.get("start_timestamp", ""))
        m["_end_sec"] = timestamp_to_seconds(m.get("end_timestamp", ""))

    still_unmatched: List[Dict[str, Any]] = []
    for u in unmatched:
        u_start = timestamp_to_seconds(u.get("start_timestamp", ""))
        u_end = timestamp_to_seconds(u.get("end_timestamp", ""))

        overlap_target = next(
            (m for m in matched if _windows_overlap(u_start, u_end, m["_start_sec"], m["_end_sec"])),
            None,
        )
        if overlap_target is not None:
            absorbed_count = 0
            for seg in u.get("segments", []) or [{"label": u.get("topic_label", ""), "type": "concept", "question_types": [], "start_timestamp": u.get("start_timestamp"), "end_timestamp": u.get("end_timestamp")}]:
                absorbed_seg = dict(seg)
                absorbed_seg["absorbed_from_topic_label"] = u.get("topic_label")
                absorbed_seg["absorbed_note"] = (
                    f"Extra content sharing this timerange with '{overlap_target.get('topic_label')}' -- "
                    f"did not independently match a curriculum topic on its own."
                )
                overlap_target.setdefault("segments", []).append(absorbed_seg)
                absorbed_count += 1
            overlap_target["absorbed_segments_count"] = overlap_target.get("absorbed_segments_count", 0) + absorbed_count
            logger.info(
                f"Rule A: absorbed '{u.get('topic_label')}' ({u_start}-{u_end}s) into "
                f"'{overlap_target.get('topic_label')}' ({overlap_target['_start_sec']}-{overlap_target['_end_sec']}s) "
                f"-- overlapping timerange, no independent match."
            )
            continue

        duration = u_end - u_start
        if duration > NEW_TOPIC_MIN_DURATION_SECONDS:
            segments = u.get("segments", []) or []
            suggested_subtopic_name = segments[0].get("label") if len(segments) == 1 and segments[0].get("label") else u.get("topic_label", "Untitled Topic")

            # Advisory position: nearest chronological neighbor among this batch's matched entries.
            # Purely advisory text for the reviewer -- topics has no ordering column (out of scope
            # for this feature), so nothing here is ever written as a structural position.
            position_anchor_topic_id = None
            position_anchor_topic_name = None
            position_relation = None
            before_candidates = [m for m in matched if m["_end_sec"] <= u_start]
            after_candidates = [m for m in matched if m["_start_sec"] >= u_end]
            if before_candidates:
                anchor = max(before_candidates, key=lambda m: m["_end_sec"])
                position_anchor_topic_id = anchor.get("matched_topic_id")
                position_relation = "after"
            elif after_candidates:
                anchor = min(after_candidates, key=lambda m: m["_start_sec"])
                position_anchor_topic_id = anchor.get("matched_topic_id")
                position_relation = "before"
            if position_anchor_topic_id:
                position_anchor_topic_name = topic_names_by_id.get(str(position_anchor_topic_id))

            u["is_new_topic_candidate"] = True
            u["new_topic_suggestion"] = {
                "suggested_topic_name": u.get("topic_label", "Untitled Topic"),
                "suggested_subtopic_name": suggested_subtopic_name,
                "position_anchor_topic_id": position_anchor_topic_id,
                "position_anchor_topic_name": position_anchor_topic_name,
                "position_relation": position_relation,
                "rationale": u.get("key_concepts_summary", ""),
                "duration_minutes": round(duration / 60, 1),
            }
            logger.info(
                f"Rule B: '{u.get('topic_label')}' ({duration}s, {duration/60:.1f} min) flagged as a "
                f"new-topic candidate -- no match, no timestamp overlap, exceeds "
                f"{NEW_TOPIC_MIN_DURATION_SECONDS}s gate."
            )
        else:
            logger.info(
                f"'{u.get('topic_label')}' ({duration}s, {duration/60:.1f} min) is a genuine no-match "
                f"-- no overlap, under the {NEW_TOPIC_MIN_DURATION_SECONDS}s new-topic gate."
            )
        still_unmatched.append(u)

    for m in matched:
        m.pop("_start_sec", None)
        m.pop("_end_sec", None)

    return matched + still_unmatched


# =========================================================================
# STEP 7: STAGE CANDIDATES FOR REVIEW
# =========================================================================

def stage_for_review(
    youtube_url: str,
    chapter_id: str,
    validated_json: Dict[str, Any],
    topic_matches: List[Dict[str, Any]],
    title: Optional[str] = None,
    creator_id: Optional[str] = None,
) -> Dict[str, Any]:
    """
    Inserts one row per topic into subtopic_match_candidates:
      - entity_type = 'topic'
      - kind = 'agent_ingest'
      - new_subtopic_label = topic_label (repurposed for topic matching)
      - matched_topic_id = from Step 6
      - matched_subtopic_id = null (subtopics not matched in this flow)
      - confidence = from Step 6
      - source_video_id = video_resources row
      - status = 'pending'
      - agent_ingest_payload = JSON containing segments + key_concepts_summary
    """
    video_id = extract_video_id(youtube_url)
    sb = get_supabase_client()

    # 1. Create or retrieve video_resources row
    video_resource = find_or_create_video_resource(video_id, title)
    source_video_id = video_resource["id"]

    # Update title / creator_id on video_resources if newly provided
    upd_payload = {}
    if title and not video_resource.get("title"):
        upd_payload["title"] = title
    if creator_id and not video_resource.get("creator_id"):
        upd_payload["creator_id"] = creator_id
    if upd_payload:
        sb.table("video_resources").update(upd_payload).eq("id", source_video_id).execute()

    # 2. Duplicate Staging Guard: Check if pending candidate rows already exist for this video
    existing_pending = sb.table("subtopic_match_candidates")\
        .select("id")\
        .eq("source_video_id", source_video_id)\
        .eq("status", "pending")\
        .execute()
    pending_count = len(existing_pending.data or [])
    if pending_count > 0:
        raise ValueError(
            f"This video already has {pending_count} pending item{'s' if pending_count != 1 else ''} awaiting review in the review queue. "
            "Resolve those first (approve or reject) before staging again."
        )

    staged_rows: List[Dict[str, Any]] = []

    for match in topic_matches:
        start_sec = timestamp_to_seconds(match.get("start_timestamp", ""))
        end_sec = timestamp_to_seconds(match.get("end_timestamp", ""))
        conf = float(match.get("confidence", 0.0))
        is_new_topic_candidate = bool(match.get("is_new_topic_candidate"))

        agent_payload = {
            "youtube_url": youtube_url,
            "segments": match.get("segments", []),
            "key_concepts_summary": match.get("key_concepts_summary", ""),
            "concept_summary": match.get("concept_summary", ""),
            "is_prerequisite": match.get("is_prerequisite", False),
            "total_video_duration": validated_json.get("total_video_duration", ""),
        }
        if match.get("absorbed_segments_count"):
            agent_payload["absorbed_segments_count"] = match["absorbed_segments_count"]
        if match.get("candidate_matches"):
            agent_payload["candidate_matches"] = match["candidate_matches"]
        if is_new_topic_candidate or match.get("new_topic_suggestion"):
            agent_payload["new_topic_suggestion"] = match.get("new_topic_suggestion")
        if match.get("ranges"):
            agent_payload["ranges"] = match["ranges"]

        payload = {
            "entity_type": "topic",
            "kind": "agent_ingest",
            "chapter_id": chapter_id,
            "source_video_id": source_video_id,
            "start_seconds": start_sec,
            "end_seconds": end_sec,
            "confidence": conf,
            "low_confidence": bool(conf < 0.70),
            "new_subtopic_label": match.get("topic_label", "Untitled Topic"),
            "matched_topic_id": match.get("matched_topic_id"),
            "matched_subtopic_id": match.get("matched_subtopic_id"),
            "sample_text": match.get("key_concepts_summary", "")[:1000],
            "model_name": match.get("model_name"),
            "proposed_action": match.get("proposed_action") or ("new_topic_candidate" if is_new_topic_candidate else None),
            "status": "pending",
            "agent_ingest_payload": agent_payload,
        }
        staged_rows.append(payload)

    inserted_count = 0
    if staged_rows:
        try:
            res = sb.table("subtopic_match_candidates").insert(staged_rows).execute()
            inserted_count = len(res.data or [])
        except Exception as e:
            logger.warning(f"Batch insert with agent_ingest_payload failed, checking if column is absent: {e}")
            # If agent_ingest_payload column does not exist yet, fallback to inserting without it
            # and storing summary in sample_text / matched_concept
            fallback_rows = []
            for r in staged_rows:
                r_copy = dict(r)
                r_copy.pop("agent_ingest_payload", None)
                fallback_rows.append(r_copy)
            res = sb.table("subtopic_match_candidates").insert(fallback_rows).execute()
            inserted_count = len(res.data or [])

    return {
        "status": "success",
        "video_id": video_id,
        "source_video_id": source_video_id,
        "staged_count": inserted_count,
        "topic_matches": topic_matches,
    }


# Alias for explicit naming consistency
stage_agent_ingest_candidates = stage_for_review

