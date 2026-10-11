import json
import tempfile
import unittest
from pathlib import Path

from experiments.qb.original_generation import generate, screen, verify


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]


class OriginalGenerationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.profile = json.loads((HERE / "chapter-profile.json").read_text())
        cls.bank = json.loads((HERE / "generated-items.json").read_text())

    def test_generation_stage_has_no_source_input_or_mapping(self):
        self.assertEqual(sum(map(len, generate.CATALOGUE.values())), 30)
        request = generate.generation_request(self.profile, generate.CATALOGUE["vector_projection"][:1])
        text = json.dumps(request).lower()
        self.assertNotIn("source_question", text)
        self.assertNotIn("closest_source", text)
        self.assertNotIn("official_answer", text)
        self.assertNotIn("explanation", text)

    def test_all_published_plans_use_existing_contract_and_bounds(self):
        self.assertEqual(len(self.bank["items"]), 29)
        self.assertTrue(all(x["status"] == "in_review" for x in self.bank["items"]))
        self.assertNotIn("source_id", json.dumps(self.bank))
        for item in self.bank["items"]:
            plan = item["plan"]
            generate.validate_app_plan(plan)
            self.assertEqual(plan["schema"], "qx-guided-plan/v2")
            self.assertLessEqual(len(plan["steps"]) + (plan["kind"] == "numerical"), 4)
            self.assertLessEqual(len(plan["givens"]) + len(plan["asked"]), 6)
            self.assertNotIn("chain", plan)

    def test_independent_reference_passes_every_retained_item(self):
        result = verify.verify(self.bank)
        self.assertEqual(result["summary"]["computational_passed"], 29)
        self.assertEqual(result["summary"]["computational_failed"], 0)
        self.assertEqual(result["summary"]["numerical"], 19)
        self.assertEqual(result["summary"]["decision"], 10)

    def test_five_complete_review_plans(self):
        review = json.loads((ROOT / "frontend/notes/data/original-generation/review.v1.json").read_text())
        self.assertEqual(review["schema"], "qx-original-review-preview/v1")
        self.assertEqual(review["status"], "in_review")
        self.assertEqual(len(review["plans"]), 5)
        self.assertTrue(all(p["steps"] and p["answer"] for p in review["plans"]))

    def test_similarity_stage_is_separate_and_keeps_ids_private(self):
        source = {"questions": [{"id": "private-source-1", "question_text": "A wholly unrelated sample", "options": []}]}
        result = screen.screen({"items": self.bank["items"][:1]}, source)
        self.assertEqual(result["items"][0]["closest"]["source_id"], "private-source-1")
        public = json.loads((HERE / "report.json").read_text())
        self.assertNotIn("private-source-1", json.dumps(public))
        self.assertNotIn("closest", json.dumps(public))

    def test_profile_is_collective_and_permission_is_not_inferred(self):
        source = self.profile["source_collection"]
        self.assertTrue(source["profile_is_collective"])
        self.assertFalse(source["individual_source_mapping_in_generation"])
        self.assertEqual(source["permission_status"], "pending")
        self.assertFalse(source["licence_recorded"])


if __name__ == "__main__":
    unittest.main()
