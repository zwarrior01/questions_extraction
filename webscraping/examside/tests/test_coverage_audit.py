"""Exercise independent listing-count audits with captured real index HTML."""
import gzip
import json
from copy import deepcopy
from pathlib import Path
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import audit_coverage
import repair_language_fallbacks
import scraper as s

FIXTURES = Path(__file__).parent / 'fixtures'
CHAPTER = s.BASE + '/past-years/jee/jee-main/physics/units-and-measurements'
PAPER = s.BASE + '/past-years/year-wise/jee/jee-main/jee-main-2026-online-8th-april-evening-shift'


class IndexAuditTests(unittest.TestCase):
    def prepare(self, root):
        store = s.Store(root / 'crawl.sqlite3')
        (root / 'cache').mkdir()
        for name, url in (('chapter-index', CHAPTER), ('paper-index', PAPER)):
            body = gzip.decompress((FIXTURES / (name + '.html.gz')).read_bytes())
            (root / 'cache' / (s.sha(url) + '.html.gz')).write_bytes(gzip.compress(body))
            store.enqueue(url, {})
            store.db.execute("UPDATE pages SET status='done' WHERE url=?", (url,))
            for target, context in s.parse_page(body, url)[1].items():
                store.enqueue(target, context)
        store.db.commit()
        return store

    def test_raw_counts_cover_all_310_previews_in_six_sections(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder); store = self.prepare(root)
            result = audit_coverage.audit_indexes(store.db, root, {CHAPTER: 'done', PAPER: 'done'})
            self.assertEqual(result['raw_index_sections_checked'], 6)
            self.assertEqual(result['raw_index_preview_cards'], 310)
            self.assertEqual(result['raw_index_count_mismatches'], [])
            self.assertEqual(result['raw_index_missing_references'], [])
            store.db.close()

    def test_false_translated_identity_repair_is_dry_run_safe_and_idempotent(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            fixture = FIXTURES / 'bengali-fallback.html.gz'
            url = json.loads((FIXTURES / 'manifest.json').read_text())['bengali-fallback']['url']
            (root / 'cache').mkdir()
            (root / 'cache' / (s.sha(url) + '.html.gz')).write_bytes(fixture.read_bytes())
            rows = s.parse_page(gzip.decompress(fixture.read_bytes()), url)[0]
            false = deepcopy(rows[1]); false['language'] = 'bn'
            false['record_id'] = s.sha(s.dumps([false['exam_group'], false['exam'], false['source_question_id'], 'bn']))
            store = s.Store(root / 'crawl.sqlite3')
            for row in rows + [false]:
                store.add(row)
            store.db.commit(); store.db.close()
            dry = repair_language_fallbacks.repair(root, root / 'questions.csv')
            self.assertEqual(dry['false_translated_records'], 1)
            store = s.Store(root / 'crawl.sqlite3')
            self.assertEqual(store.db.execute('SELECT count(*) FROM questions').fetchone()[0], 3)
            store.db.close()
            applied = repair_language_fallbacks.repair(root, root / 'questions.csv', apply=True)
            self.assertEqual(applied['false_translated_records'], 1)
            again = repair_language_fallbacks.repair(root, root / 'questions.csv')
            self.assertEqual(again['false_translated_records'], 0)
            store = s.Store(root / 'crawl.sqlite3')
            self.assertEqual(store.db.execute('SELECT count(*) FROM questions').fetchone()[0], 2)
            self.assertEqual(store.db.execute("SELECT count(*) FROM extracted_ids WHERE language='bn'").fetchone()[0], 1)
            store.db.close()

    def test_raw_language_audit_detects_a_false_translation_and_a_missing_card(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder); store = s.Store(root / 'crawl.sqlite3')
            url = json.loads((FIXTURES / 'manifest.json').read_text())['bengali-fallback']['url']
            (root / 'cache').mkdir()
            raw = (FIXTURES / 'bengali-fallback.html.gz').read_bytes()
            (root / 'cache' / (s.sha(url) + '.html.gz')).write_bytes(raw)
            store.enqueue(url, {})
            store.db.execute("UPDATE pages SET status='done' WHERE url=?", (url,))
            rows = s.parse_page(gzip.decompress(raw), url)[0]
            known = {(r['exam'], r['source_question_id'], r['language']) for r in rows}
            result = audit_coverage.audit_translated_pages(store.db, root, known)
            self.assertEqual(result['translated_response_cards_by_language'], {'bn': 1, 'en': 1})
            self.assertEqual(result['translated_cards_missing_records'], [])
            self.assertEqual(result['unsupported_translated_identities'], [])
            wrong = (rows[1]['exam'], rows[1]['source_question_id'], 'bn')
            missing = (rows[0]['exam'], rows[0]['source_question_id'], 'bn')
            result = audit_coverage.audit_translated_pages(store.db, root, (known | {wrong}) - {missing})
            self.assertEqual(len(result['unsupported_translated_identities']), 1)
            self.assertEqual(len(result['translated_cards_missing_records']), 1)
            store.db.close()

    def test_dropped_reference_is_detected_from_raw_index(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder); store = self.prepare(root)
            store.db.execute('DELETE FROM question_refs WHERE rowid=(SELECT min(rowid) FROM question_refs)')
            result = audit_coverage.audit_indexes(store.db, root, {})
            self.assertEqual(len(result['raw_index_missing_references']), 1)
            store.db.close()

    def test_count_disagreement_is_detected(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder); store = self.prepare(root)
            cache = root / 'cache' / (s.sha(CHAPTER) + '.html.gz')
            raw = gzip.decompress(cache.read_bytes())
            changed = raw.replace(b'215 questions', b'216 questions')
            self.assertNotEqual(raw, changed)
            cache.write_bytes(gzip.compress(changed))  # Deliberately corrupted test copy.
            result = audit_coverage.audit_indexes(store.db, root, {})
            self.assertEqual(len(result['raw_index_count_mismatches']), 1)
            store.db.close()


if __name__ == '__main__':
    unittest.main()
