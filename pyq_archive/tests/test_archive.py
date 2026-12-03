"""Tests requiring only Python stdlib and local source manifests."""
import pathlib
import sys
import tempfile
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "tools"))
import archive

class TestArchive(unittest.TestCase):
    def test_validation(self):
        errors, counts, unique = archive.check()
        self.assertEqual(errors, [])
        self.assertEqual(unique, 214)
        self.assertEqual(counts["exam_authority"], 75)
        self.assertEqual(counts["education_provider"], 139)

    def test_coverage(self):
        totals, _ = archive.statistics()
        self.assertEqual(totals["authority_pdf_candidate_urls"], 70)
        self.assertEqual(totals["authority_paper_url_entries"], 61)
        self.assertEqual(totals["authority_key_url_entries"], 9)
        self.assertEqual(totals["authority_missing_pdf_urls"], 5)
        self.assertEqual(len(list(archive.manifests())), 49)

    def test_no_papers_falsely_marked_acquired(self):
        for exam, year, rec in archive.records():
            self.assertFalse(rec["qa"]["downloaded"])
            self.assertIsNone(rec["qa"]["questions_extracted"])
            self.assertEqual(rec["qa"]["rights"], "review_required")
            if rec["origin"] == "education_provider":
                self.assertIsNone(rec["document_url"])
                self.assertTrue(rec["index_url"])

    def test_export_refuses_overwrite(self):
        with tempfile.TemporaryDirectory() as directory:
            out = pathlib.Path(directory) / "records.csv"
            self.assertEqual(archive.main(["export", "--output", str(out)]), 0)
            self.assertEqual(len(out.read_text(encoding="utf-8").splitlines()), 215)
            self.assertEqual(archive.main(["export", "--output", str(out)]), 1)

if __name__ == "__main__":
    unittest.main()
