import sys
from backend.services.youtube_service import extract_video_id, format_timestamp, fetch_youtube_transcript
from backend.routers.youtube import YouTubeTranscriptRequest, YouTubeTranscriptResponse

def test_extract_video_id():
    test_cases = [
        ("https://www.youtube.com/watch?v=dQw4w9WgXcQ", "dQw4w9WgXcQ"),
        ("https://youtu.be/dQw4w9WgXcQ", "dQw4w9WgXcQ"),
        ("https://www.youtube.com/embed/dQw4w9WgXcQ", "dQw4w9WgXcQ"),
        ("https://www.youtube.com/shorts/dQw4w9WgXcQ", "dQw4w9WgXcQ"),
        ("https://www.youtube.com/live/dQw4w9WgXcQ", "dQw4w9WgXcQ"),
        ("dQw4w9WgXcQ", "dQw4w9WgXcQ"),
    ]
    for url, expected in test_cases:
        actual = extract_video_id(url)
        assert actual == expected, f"Failed for {url}: expected {expected}, got {actual}"
    print("[PASS] extract_video_id passed for all URL formats!")

def test_format_timestamp():
    assert format_timestamp(0) == "00:00"
    assert format_timestamp(65) == "01:05"
    assert format_timestamp(3665) == "01:01:05"
    print("[PASS] format_timestamp passed!")

def test_fetch_transcript():
    print("Fetching live test transcript...")
    result = fetch_youtube_transcript("dQw4w9WgXcQ")
    assert result["video_id"] == "dQw4w9WgXcQ"
    assert result["total_segments"] > 0
    assert len(result["snippets"]) == result["total_segments"]
    assert "start" in result["snippets"][0]
    assert "formatted_start" in result["snippets"][0]
    assert "text" in result["snippets"][0]
    print(f"[PASS] fetch_youtube_transcript passed! {result['total_segments']} segments, duration {result['total_duration_formatted']}")

if __name__ == "__main__":
    test_extract_video_id()
    test_format_timestamp()
    test_fetch_transcript()
    print("\n=== ALL TESTS PASSED SUCCESSFULLY ===")
