"""
API Integration tests using FastAPI TestClient for YouTube Agent Ingest router.
"""

import os
import sys
import unittest

root_dir = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
if root_dir not in sys.path:
    sys.path.insert(0, root_dir)

from fastapi.testclient import TestClient
from backend.main import app

class TestVideoIngestAPI(unittest.TestCase):
    def setUp(self):
        self.client = TestClient(app)

    def test_health(self):
        resp = self.client.get("/health")
        self.assertEqual(resp.status_code, 200)
        self.assertEqual(resp.json(), {"status": "ok"})

    def test_get_prompt_endpoint(self):
        resp = self.client.get("/api/youtube/agent-ingest/prompt")
        self.assertEqual(resp.status_code, 200)
        data = resp.json()
        self.assertEqual(data["status"], "success")
        self.assertIn("topic_label", data["prompt_text"])

    def test_validate_endpoint_valid(self):
        payload = {
            "normalized_json": {
                "total_video_duration": "00:10:00",
                "topics": [
                    {
                        "topic_label": "Topic 1",
                        "start_timestamp": "00:00:00",
                        "end_timestamp": "00:10:00",
                        "concept_summary": "Intro",
                        "segments": [
                            {"label": "A", "type": "concept", "start_timestamp": "00:00:00", "end_timestamp": "00:10:00"}
                        ]
                    }
                ]
            }
        }
        resp = self.client.post("/api/youtube/agent-ingest/validate", json=payload)
        self.assertEqual(resp.status_code, 200)
        data = resp.json()
        self.assertEqual(data["status"], "success")
        self.assertTrue(data["data"]["valid"])
        self.assertEqual(len(data["data"]["gaps"]), 0)

    def test_validate_endpoint_gap(self):
        payload = {
            "normalized_json": {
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
        }
        resp = self.client.post("/api/youtube/agent-ingest/validate", json=payload)
        self.assertEqual(resp.status_code, 200)
        data = resp.json()
        self.assertFalse(data["data"]["valid"])
        self.assertEqual(len(data["data"]["gaps"]), 1)
        self.assertEqual(len(data["data"]["gap_prompts"]), 1)

    def test_merge_gaps_endpoint(self):
        payload = {
            "normalized_json": {
                "total_video_duration": "00:10:00",
                "topics": [
                    {
                        "topic_label": "Topic 1",
                        "start_timestamp": "00:02:00",
                        "end_timestamp": "00:10:00",
                        "segments": [
                            {"label": "A", "type": "concept", "start_timestamp": "00:02:00", "end_timestamp": "00:10:00"}
                        ]
                    }
                ]
            },
            "gap_responses": [
                {
                    "label": "Opening",
                    "type": "concept",
                    "start_timestamp": "00:00:00",
                    "end_timestamp": "00:02:00"
                }
            ]
        }
        resp = self.client.post("/api/youtube/agent-ingest/merge-gaps", json=payload)
        self.assertEqual(resp.status_code, 200)
        data = resp.json()
        self.assertTrue(data["data"]["valid"])

    def test_generate_questions_endpoint_not_found(self):
        payload = {
            "item_id": "non-existent-uuid",
            "num_questions": 5
        }
        resp = self.client.post("/api/youtube/review-queue/generate-questions", json=payload)
        self.assertEqual(resp.status_code, 404)

    def test_batch_generate_questions_endpoint_empty_ids(self):
        payload = {
            "item_ids": [],
            "total_questions": 100
        }
        resp = self.client.post("/api/youtube/review-queue/batch-generate-questions", json=payload)
        self.assertEqual(resp.status_code, 400)

    def test_batch_generate_questions_endpoint_not_found(self):
        payload = {
            "item_ids": ["00000000-0000-0000-0000-000000000000"],
            "total_questions": 100
        }
        resp = self.client.post("/api/youtube/review-queue/batch-generate-questions", json=payload)
        self.assertEqual(resp.status_code, 404)

    def test_meta_cache_manager_url_reuse(self):
        from unittest.mock import patch, MagicMock
        from backend.services.llm_generation_service import MetaCacheManager

        test_url = "https://example.com/biology_ncert.pdf"
        # Reset cache index for test
        MetaCacheManager._url_cache_index.clear()
        MetaCacheManager._cache_store.clear()

        mock_resp = MagicMock()
        mock_resp.read.return_value = b"Sample Biology NCERT Textbook Content"
        mock_resp.__enter__.return_value = mock_resp

        with patch("urllib.request.urlopen", return_value=mock_resp) as mock_urlopen:
            # First call should fetch and cache
            c1 = MetaCacheManager.upload_and_cache_source(url_or_path=test_url, source_type="textbook", title="Bio NCERT")
            self.assertTrue(c1.startswith("mcache_textbook_"))
            self.assertEqual(mock_urlopen.call_count, 1)

            # Second call with same URL should reuse cache without network fetch
            c2 = MetaCacheManager.upload_and_cache_source(url_or_path=test_url, source_type="textbook", title="Bio NCERT")
            self.assertEqual(c2, c1)
            self.assertEqual(mock_urlopen.call_count, 1)

    def test_subject_aware_prompt_system(self):
        from backend.services.llm_generation_service import build_generation_system_prompt

        prompt_bio = build_generation_system_prompt(subject="Biology")
        self.assertIn("Target Subject: Biology", prompt_bio)
        self.assertIn("SUBJECT-AWARE QUESTION TYPE & QUANTITATIVE GUIDANCE (BIOLOGY)", prompt_bio)
        self.assertIn("DO NOT force artificial numeric calculations", prompt_bio)

        prompt_phys = build_generation_system_prompt(subject="Physics")
        self.assertIn("Target Subject: Physics", prompt_phys)
        self.assertIn("SUBJECT-AWARE QUESTION TYPE & QUANTITATIVE GUIDANCE (PHYSICS)", prompt_phys)
        self.assertIn("numerical calculations, quantitative derivations", prompt_phys)

    def test_duplicate_staging_guard_409(self):
        from unittest.mock import patch, MagicMock
        
        mock_sb = MagicMock()
        def mock_table(name):
            t = MagicMock()
            if name == "video_resources":
                vr_exec = MagicMock()
                vr_exec.data = [{"id": "mock-vr-123"}]
                t.select.return_value.eq.return_value.limit.return_value.execute.return_value = vr_exec
            elif name == "subtopic_match_candidates":
                q = MagicMock()
                q.eq.return_value = q
                cand_exec = MagicMock()
                cand_exec.data = [{"id": "p1"}, {"id": "p2"}]
                q.execute.return_value = cand_exec
                t.select.return_value = q
            return t
        mock_sb.table.side_effect = mock_table

        payload = {
            "validated_json": {
                "total_video_duration": "00:10:00",
                "topics": [{"topic_label": "T1", "start_timestamp": "00:00:00", "end_timestamp": "00:10:00"}]
            },
            "chapter_id": "70e43fcc-4ea1-4294-8d81-b6a797b5ca8a",
            "youtube_url": "https://www.youtube.com/watch?v=dQw4w9WgXcQ",
        }

        with patch("backend.services.supabase_service.get_supabase_client", return_value=mock_sb), \
             patch("backend.routers.video_ingest.get_supabase_client", return_value=mock_sb):
            resp = self.client.post("/api/youtube/agent-ingest/match-and-stage", json=payload)
            self.assertEqual(resp.status_code, 409)
            data = resp.json()
            self.assertIn("already has 2 pending items awaiting review", data["detail"])

if __name__ == "__main__":
    unittest.main()


