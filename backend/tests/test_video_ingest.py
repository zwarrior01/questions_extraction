"""
Unit tests for YouTube Agent Ingest Flow components:
- Timestamp conversions and normalizations
- Video ID extraction
- Deterministic coverage validation (Step 4)
- Gap prompt generation (Step 5)
- Gap fill merging (Step 5)
- ISO 8601 duration parsing (Step 2)
"""

import unittest
import os
import sys

# Ensure project root is in path
root_dir = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
if root_dir not in sys.path:
    sys.path.insert(0, root_dir)

from backend.services.video_ingest_service import (
    timestamp_to_seconds,
    seconds_to_timestamp,
    normalize_timestamp_str,
    extract_video_id,
    parse_iso8601_duration,
    validate_coverage,
    generate_gap_prompts,
    merge_gap_fills,
    get_ingest_prompt,
)


class TestTimestampHelpers(unittest.TestCase):
    def test_timestamp_to_seconds(self):
        self.assertEqual(timestamp_to_seconds("00:00:00"), 0)
        self.assertEqual(timestamp_to_seconds("00:01:30"), 90)
        self.assertEqual(timestamp_to_seconds("01:15:00"), 4500)
        self.assertEqual(timestamp_to_seconds("15:30"), 930)
        self.assertEqual(timestamp_to_seconds("45"), 45)
        self.assertEqual(timestamp_to_seconds(""), 0)
        self.assertEqual(timestamp_to_seconds(None), 0)

    def test_seconds_to_timestamp(self):
        self.assertEqual(seconds_to_timestamp(0), "00:00:00")
        self.assertEqual(seconds_to_timestamp(90), "00:01:30")
        self.assertEqual(seconds_to_timestamp(4500), "01:15:00")
        self.assertEqual(seconds_to_timestamp(3665), "01:01:05")

    def test_normalize_timestamp_str(self):
        self.assertEqual(normalize_timestamp_str("01:30"), "00:01:30")
        self.assertEqual(normalize_timestamp_str("01:05:20"), "01:05:20")
        self.assertEqual(normalize_timestamp_str("0"), "00:00:00")

    def test_parse_iso8601_duration(self):
        self.assertEqual(parse_iso8601_duration("PT1H23M45S"), "01:23:45")
        self.assertEqual(parse_iso8601_duration("PT45M12S"), "00:45:12")
        self.assertEqual(parse_iso8601_duration("PT30S"), "00:00:30")
        self.assertEqual(parse_iso8601_duration("PT2H"), "02:00:00")
        self.assertIsNone(parse_iso8601_duration(""))
        self.assertIsNone(parse_iso8601_duration("invalid"))


class TestVideoIdExtraction(unittest.TestCase):
    def test_standard_youtube_url(self):
        self.assertEqual(extract_video_id("https://www.youtube.com/watch?v=dQw4w9WgXcQ"), "dQw4w9WgXcQ")
        self.assertEqual(extract_video_id("https://www.youtube.com/watch?v=dQw4w9WgXcQ&t=10s"), "dQw4w9WgXcQ")

    def test_short_url(self):
        self.assertEqual(extract_video_id("https://youtu.be/dQw4w9WgXcQ"), "dQw4w9WgXcQ")

    def test_embed_and_shorts_url(self):
        self.assertEqual(extract_video_id("https://www.youtube.com/embed/dQw4w9WgXcQ"), "dQw4w9WgXcQ")
        self.assertEqual(extract_video_id("https://www.youtube.com/shorts/dQw4w9WgXcQ"), "dQw4w9WgXcQ")
        self.assertEqual(extract_video_id("https://www.youtube.com/live/dQw4w9WgXcQ"), "dQw4w9WgXcQ")

    def test_bare_video_id(self):
        self.assertEqual(extract_video_id("dQw4w9WgXcQ"), "dQw4w9WgXcQ")

    def test_invalid_urls(self):
        with self.assertRaises(ValueError):
            extract_video_id("")
        with self.assertRaises(ValueError):
            extract_video_id("https://example.com/not-youtube")


class TestCoverageValidation(unittest.TestCase):
    def test_valid_breakdown(self):
        sample = {
            "total_video_duration": "00:20:00",
            "topics": [
                {
                    "topic_label": "Topic 1",
                    "start_timestamp": "00:00:00",
                    "end_timestamp": "00:10:00",
                    "concept_summary": "Introduction",
                    "is_prerequisite": False,
                    "segments": [
                        {
                            "label": "Part A",
                            "type": "concept",
                            "question_types": [],
                            "start_timestamp": "00:00:00",
                            "end_timestamp": "00:05:00"
                        },
                        {
                            "label": "Part B",
                            "type": "practice_questions",
                            "question_types": ["mcq"],
                            "start_timestamp": "00:05:00",
                            "end_timestamp": "00:10:00"
                        }
                    ]
                },
                {
                    "topic_label": "Topic 2",
                    "start_timestamp": "00:10:00",
                    "end_timestamp": "00:20:00",
                    "concept_summary": "Advanced",
                    "is_prerequisite": False,
                    "segments": [
                        {
                            "label": "Part C",
                            "type": "concept",
                            "question_types": [],
                            "start_timestamp": "00:10:00",
                            "end_timestamp": "00:20:00"
                        }
                    ]
                }
            ]
        }
        res = validate_coverage(sample)
        self.assertTrue(res["valid"])
        self.assertEqual(len(res["gaps"]), 0)

    def test_gap_at_beginning(self):
        sample = {
            "total_video_duration": "00:10:00",
            "topics": [
                {
                    "topic_label": "Topic 1",
                    "start_timestamp": "00:02:00",
                    "end_timestamp": "00:10:00",
                    "concept_summary": "Intro",
                    "segments": [
                        {"label": "A", "type": "concept", "start_timestamp": "00:02:00", "end_timestamp": "00:10:00"}
                    ]
                }
            ]
        }
        res = validate_coverage(sample)
        self.assertFalse(res["valid"])
        self.assertEqual(res["gaps"][0]["missing_start"], "00:00:00")
        self.assertEqual(res["gaps"][0]["missing_end"], "00:02:00")

    def test_gap_between_topics(self):
        sample = {
            "total_video_duration": "00:20:00",
            "topics": [
                {
                    "topic_label": "Topic 1",
                    "start_timestamp": "00:00:00",
                    "end_timestamp": "00:08:00",
                    "segments": [
                        {"label": "A", "type": "concept", "start_timestamp": "00:00:00", "end_timestamp": "00:08:00"}
                    ]
                },
                {
                    "topic_label": "Topic 2",
                    "start_timestamp": "00:10:00",
                    "end_timestamp": "00:20:00",
                    "segments": [
                        {"label": "B", "type": "concept", "start_timestamp": "00:10:00", "end_timestamp": "00:20:00"}
                    ]
                }
            ]
        }
        res = validate_coverage(sample)
        self.assertFalse(res["valid"])
        gap = next(g for g in res["gaps"] if g["missing_start"] == "00:08:00")
        self.assertEqual(gap["missing_end"], "00:10:00")

    def test_gap_inside_topic_segments(self):
        sample = {
            "total_video_duration": "00:10:00",
            "topics": [
                {
                    "topic_label": "Topic 1",
                    "start_timestamp": "00:00:00",
                    "end_timestamp": "00:10:00",
                    "segments": [
                        {"label": "A", "type": "concept", "start_timestamp": "00:00:00", "end_timestamp": "00:04:00"},
                        {"label": "B", "type": "concept", "start_timestamp": "00:06:00", "end_timestamp": "00:10:00"}
                    ]
                }
            ]
        }
        res = validate_coverage(sample)
        self.assertFalse(res["valid"])
        gap = res["gaps"][0]
        self.assertEqual(gap["location"], "segment")
        self.assertEqual(gap["missing_start"], "00:04:00")
        self.assertEqual(gap["missing_end"], "00:06:00")


class TestGapHandlingAndMerging(unittest.TestCase):
    def test_generate_gap_prompts(self):
        val_result = {
            "valid": False,
            "gaps": [
                {
                    "location": "topic",
                    "after": "Topic 1",
                    "missing_start": "00:08:00",
                    "missing_end": "00:10:00",
                    "context": "Gap between Topic 1 and Topic 2"
                }
            ]
        }
        prompts = generate_gap_prompts(val_result)
        self.assertEqual(len(prompts), 1)
        self.assertIn("00:08:00 to 00:10:00", prompts[0]["prompt_text"])
        self.assertEqual(prompts[0]["missing_start"], "00:08:00")

    def test_merge_gap_fills(self):
        sample = {
            "total_video_duration": "00:10:00",
            "topics": [
                {
                    "topic_label": "Topic 1",
                    "start_timestamp": "00:00:00",
                    "end_timestamp": "00:10:00",
                    "segments": [
                        {"label": "A", "type": "concept", "start_timestamp": "00:00:00", "end_timestamp": "00:04:00"},
                        {"label": "B", "type": "concept", "start_timestamp": "00:06:00", "end_timestamp": "00:10:00"}
                    ]
                }
            ]
        }
        gap_fill = {
            "label": "Middle Section",
            "type": "concept",
            "start_timestamp": "00:04:00",
            "end_timestamp": "00:06:00"
        }
        merged = merge_gap_fills(sample, [gap_fill])
        self.assertEqual(len(merged["topics"][0]["segments"]), 3)
        self.assertEqual(merged["topics"][0]["segments"][1]["label"], "Middle Section")
        val = validate_coverage(merged)
        self.assertTrue(val["valid"])


class TestPromptRetrieval(unittest.TestCase):
    def test_get_ingest_prompt(self):
        prompt = get_ingest_prompt()
        self.assertTrue(len(prompt) > 20)
        self.assertIn("topic_label", prompt)
        self.assertIn("start_timestamp", prompt)


if __name__ == "__main__":
    unittest.main()
