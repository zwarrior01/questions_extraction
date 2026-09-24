#!/usr/bin/env python3
"""
Standalone test script — YouTube transcript fetch quality checker.

Part of Q-Extract AI: validates that we can reliably pull timestamped
transcripts from third-party educational YouTube videos before building
the topic/subtopic segmentation pipeline on top.

Uses `youtube-transcript-api` v1.x (pip install youtube-transcript-api)
which scrapes the same caption data the YouTube player uses — no OAuth or
API key required.

⚠️  CLOUD/DATACENTER IP NOTE:
    youtube-transcript-api makes requests that look like a browser fetching
    captions. YouTube may throttle or block these from known datacenter/cloud
    IPs (AWS, GCP, Azure, etc.) with HTTP 429 or captcha challenges.
    This is fine for local development but will need a proxy or fallback
    strategy if deployed server-side. See:
    https://github.com/jdepoix/youtube-transcript-api#warning

Usage:
    python test_transcript_fetch.py <VIDEO_URL_OR_ID>

Examples:
    python test_transcript_fetch.py https://www.youtube.com/watch?v=dQw4w9WgXcQ
    python test_transcript_fetch.py "https://youtu.be/dQw4w9WgXcQ"
    python test_transcript_fetch.py dQw4w9WgXcQ
"""

import sys
import re
import json
from youtube_transcript_api import YouTubeTranscriptApi


def extract_video_id(url_or_id: str) -> str:
    """Extract the 11-char video ID from a URL or pass through a bare ID."""
    patterns = [
        r"(?:youtube\.com/watch\?.*v=)([A-Za-z0-9_-]{11})",
        r"(?:youtu\.be/)([A-Za-z0-9_-]{11})",
        r"(?:youtube\.com/embed/)([A-Za-z0-9_-]{11})",
        r"(?:youtube\.com/shorts/)([A-Za-z0-9_-]{11})",
    ]
    for pattern in patterns:
        match = re.search(pattern, url_or_id)
        if match:
            return match.group(1)

    # Assume bare video ID if it looks like one
    stripped = url_or_id.strip()
    if re.fullmatch(r"[A-Za-z0-9_-]{11}", stripped):
        return stripped

    print(f"ERROR: Could not extract a video ID from: {url_or_id}", file=sys.stderr)
    sys.exit(1)


def format_timestamp(seconds: float) -> str:
    """Convert seconds to HH:MM:SS.s for readability."""
    h = int(seconds // 3600)
    m = int((seconds % 3600) // 60)
    s = seconds % 60
    if h > 0:
        return f"{h:02d}:{m:02d}:{s:05.1f}"
    return f"{m:02d}:{s:04.1f}"


def fetch_transcript(video_id: str) -> list:
    """
    Fetch the transcript for a YouTube video using youtube-transcript-api v1.x.

    Returns a FetchedTranscript (iterable of FetchedTranscriptSnippet objects,
    each with .text, .start, .duration attributes).

    Raises RuntimeError on failure (no captions, video unavailable, etc.).
    """
    try:
        api = YouTubeTranscriptApi()
        transcript = api.fetch(video_id)
        return transcript
    except Exception as e:
        raise RuntimeError(
            f"Failed to fetch transcript for video '{video_id}': {e}"
        ) from e


def main() -> None:
    # Ensure stdout can handle Unicode (Windows console defaults to cp1252)
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding="utf-8", errors="replace")

    if len(sys.argv) < 2:
        print("Usage: python test_transcript_fetch.py <VIDEO_URL_OR_ID>")
        sys.exit(1)

    video_id = extract_video_id(sys.argv[1])
    print(f"Video ID: {video_id}")
    print(f"URL:      https://www.youtube.com/watch?v={video_id}")
    print("-" * 60)

    try:
        transcript = fetch_transcript(video_id)
    except RuntimeError as e:
        print(f"\n❌ {e}", file=sys.stderr)
        print(
            "\nPossible reasons:\n"
            "  • Video has no captions / subtitles\n"
            "  • Video is private, age-restricted, or unavailable\n"
            "  • YouTube is blocking this IP (see datacenter IP note above)\n",
            file=sys.stderr,
        )
        sys.exit(1)

    # --- Print human-readable transcript ---
    segment_count = 0
    total_duration = 0.0

    for snippet in transcript:
        ts = format_timestamp(snippet.start)
        total_duration = max(total_duration, snippet.start + snippet.duration)
        segment_count += 1
        print(f"[{ts}]  {snippet.text}")

    if segment_count == 0:
        print("⚠️  Transcript fetched but contains zero segments.", file=sys.stderr)
        sys.exit(1)

    # --- Summary ---
    print("-" * 60)
    print(f"Total segments : {segment_count}")
    print(f"Approx duration: {format_timestamp(total_duration)}")

    # Also dump raw JSON to a file for deeper inspection
    # FetchedTranscript.to_raw_data() returns a list of dicts
    out_file = f"transcript_{video_id}.json"
    raw_data = transcript.to_raw_data()
    with open(out_file, "w", encoding="utf-8") as f:
        json.dump(raw_data, f, indent=2, ensure_ascii=False)
    print(f"Raw JSON saved : {out_file}")


if __name__ == "__main__":
    main()
