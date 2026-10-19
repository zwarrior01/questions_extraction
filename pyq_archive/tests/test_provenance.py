"""Cross-check every canonical record against the immutable original CSV snapshots."""
import csv
import pathlib
import sys
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import archive

class TestProvenance(unittest.TestCase):
    def test_bijection_to_original_research(self):
        original = {}
        for filename in ("SOURCES.csv", "SECONDARY_SOURCES.csv"):
            with (ROOT / filename).open(newline="", encoding="utf-8") as handle:
                for number, row in enumerate(csv.DictReader(handle), start=2):
                    original[(filename, number)] = row
        found = set()
        for exam, year, item in archive.records():
            p = item["provenance"]
            key = (p["file"], p["row"])
            self.assertIn(key, original)
            self.assertNotIn(key, found)
            found.add(key)
            raw = original[key]
            self.assertEqual(raw["exam"], exam)
            self.assertEqual(int(raw["year"]), year)
            if item["origin"] == "exam_authority":
                self.assertEqual(p["file"], "SOURCES.csv")
                self.assertEqual(raw["url"] or None, item["document_url"])
                self.assertEqual(raw["landing_url"] or None, item["index_url"])
                self.assertEqual(raw["kind"], item["role"])
            else:
                self.assertEqual(p["file"], "SECONDARY_SOURCES.csv")
                self.assertEqual(raw["url"], item["index_url"])
                self.assertEqual(raw["provider"], item["provider"])
                self.assertIsNone(item["document_url"])
        self.assertEqual(found, set(original))
        self.assertEqual(len(found), 214)

if __name__ == "__main__":
    unittest.main()
