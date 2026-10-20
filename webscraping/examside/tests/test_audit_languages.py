"""Detect missing advertised versions even when the source pages are done."""
import gzip
import json
from pathlib import Path
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import audit_languages
import scraper as s

FIXTURES = Path(__file__).parent / 'fixtures'


class LanguageAvailabilityTests(unittest.TestCase):
    def test_completed_urls_do_not_hide_a_missing_advertised_native_version(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder); (root / 'cache').mkdir()
            store = s.Store(root / 'crawl.sqlite3')
            manifest = json.loads((FIXTURES / 'manifest.json').read_text())
            bengali_id = None
            for name in ('bengali-fallback-english', 'bengali-fallback'):
                url = manifest[name]['url']; raw = (FIXTURES / (name + '.html.gz')).read_bytes()
                (root / 'cache' / (s.sha(url) + '.html.gz')).write_bytes(raw)
                store.enqueue(url, {})
                for row in s.parse_page(gzip.decompress(raw), url)[0]:
                    store.add(row)
                    if row['language'] == 'bn':
                        bengali_id = row['record_id']
                store.db.execute("UPDATE pages SET status='done' WHERE url=?", (url,))
            store.db.commit()
            result = audit_languages.audit(root)
            self.assertTrue(result['passed'])
            self.assertEqual(result['advertised_language_counts'], {'en': 2, 'bn': 1})
            self.assertIsNotNone(bengali_id)
            store.db.execute('DELETE FROM questions WHERE id=?', (bengali_id,))
            store.db.execute('DELETE FROM extracted_ids WHERE record_id=?', (bengali_id,))
            store.db.commit()
            result = audit_languages.audit(root)
            self.assertFalse(result['passed'])
            self.assertEqual(len(result['missing_advertised_versions']), 1)
            self.assertEqual(result['missing_advertised_versions'][0]['language'], 'bn')
            self.assertEqual(result['missing_advertised_versions'][0]['candidate_page_status'], 'done')
            store.db.close()


if __name__ == '__main__':
    unittest.main()
