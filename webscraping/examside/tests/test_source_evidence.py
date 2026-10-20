"""Retained source evidence must remain exact, unambiguous and hash-checked."""
import gzip
import hashlib
import json
from pathlib import Path
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import audit_coverage
import scraper as s
from source_evidence import snapshots

FIXTURES = Path(__file__).parent / 'fixtures'


class SourceEvidenceTests(unittest.TestCase):
    def test_covered_reference_requires_unique_exact_record(self):
        with tempfile.TemporaryDirectory() as folder:
            store = s.Store(Path(folder) / 'crawl.sqlite3')
            url = json.loads((FIXTURES / 'manifest.json').read_text())['question']['url']
            row = s.parse_page(gzip.decompress((FIXTURES / 'question.html.gz').read_bytes()), url)[0][0]
            store.add(row)
            context = dict(exam=row['exam'], paper=row['paper'], _preview_hash=row['_preview_hash'], _listing_url='listing')
            store.enqueue(url, context)
            args = (store.db, url, row['exam'], row['_preview_hash'], row['paper'])
            self.assertEqual(audit_coverage.covered_identity(*args), row['source_question_id'])
            self.assertEqual(audit_coverage.covered_identity(store.db, url, 'another-exam', row['_preview_hash'], row['paper']), '')
            store.db.execute('INSERT INTO questions VALUES (?,?)', ('other', s.dumps(row)))
            store.db.execute('INSERT INTO extracted_ids VALUES (?,?,?,?,?,?)', ('other-source', 'en', 'other', row['exam'], s.clean(row['paper']).lower(), row['_preview_hash']))
            self.assertEqual(audit_coverage.covered_identity(*args), '')
            store.db.close()

    def prepare_snapshot(self, root):
        body = gzip.decompress((FIXTURES / 'bengali-fallback.html.gz').read_bytes())
        url = json.loads((FIXTURES / 'manifest.json').read_text())['bengali-fallback']['url']
        digest = hashlib.sha256(body).hexdigest()
        folder = root / 'source-snapshots'; folder.mkdir()
        path = folder / (digest + '.html.gz'); path.write_bytes(gzip.compress(body))
        s.atomic_json(folder / 'manifest.json', {'responses': [{'url': url, 'file': path.name, 'sha256': digest}]})
        return body, url, path

    def test_retained_snapshot_supports_actual_card_language_and_detects_missing_row(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder); store = s.Store(root / 'crawl.sqlite3')
            body, url, _ = self.prepare_snapshot(root)
            rows = s.parse_page(body, url)[0]
            known = {(r['exam'], r['source_question_id'], r['language']) for r in rows}
            result = audit_coverage.audit_translated_pages(store.db, root, known)
            self.assertEqual(result['supplemental_source_snapshots_checked'], 1)
            self.assertEqual(result['unsupported_translated_identities'], [])
            self.assertEqual(result['translated_cards_missing_records'], [])
            result = audit_coverage.audit_translated_pages(store.db, root, set())
            self.assertEqual(len(result['translated_cards_missing_records']), len(rows))
            store.db.close()

    def test_snapshot_corruption_is_rejected(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder); _, _, path = self.prepare_snapshot(root)
            path.write_bytes(gzip.compress(b'changed response'))
            with self.assertRaisesRegex(ValueError, 'hash mismatch'):
                list(snapshots(root))


if __name__ == '__main__':
    unittest.main()
