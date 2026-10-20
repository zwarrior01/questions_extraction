"""Source-backed metadata repair with deliberate missing/conflicting metadata."""
from copy import deepcopy
from pathlib import Path
import json
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import finalize_metadata
import scraper as s
from test_live_html import parse


class MetadataTests(unittest.TestCase):
    def translated(self):
        row = parse('hindi')[0][0]
        row['chapter'] = ''
        row['quality_flags_json'].append('missing_chapter')
        return row

    def test_exact_native_sibling_fills_only_metadata_and_is_idempotent(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder); store = s.Store(root / 'crawl.sqlite3')
            english = parse('question')[0][0]; hindi = self.translated()
            store.add(english); store.add(hindi); store.db.commit()
            dry = finalize_metadata.finalize(store, root)
            self.assertEqual(dry['enriched_records'], 1)
            self.assertEqual(json.loads(store.db.execute('SELECT payload FROM questions WHERE id=?', (hindi['record_id'],)).fetchone()[0])['chapter'], '')
            result = finalize_metadata.finalize(store, root, apply=True)
            self.assertEqual(result['enriched_records'], 1)
            updated = json.loads(store.db.execute('SELECT payload FROM questions WHERE id=?', (hindi['record_id'],)).fetchone()[0])
            self.assertEqual(updated['chapter'], english['chapter'])
            self.assertNotIn('missing_chapter', updated['quality_flags_json'])
            for field in ('record_id', 'question_html', 'question_text', 'options_json', 'answer_json', 'explanation_html', 'source_urls_json'):
                self.assertEqual(updated[field], hindi[field])
            self.assertEqual(finalize_metadata.finalize(store, root)['enriched_records'], 0)
            store.db.close()

    def test_other_exam_or_conflicting_siblings_cannot_supply_a_chapter(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder); store = s.Store(root / 'crawl.sqlite3')
            english = parse('question')[0][0]; hindi = self.translated()
            other = deepcopy(english); other['exam'] = 'deliberately-different-exam'
            other['record_id'] = s.sha(s.dumps([other['exam_group'], other['exam'], other['source_question_id'], other['language']]))
            store.add(other); store.add(hindi); store.db.commit()
            self.assertEqual(finalize_metadata.finalize(store, root)['enriched_records'], 0)
            conflict = deepcopy(english); conflict['language'] = 'test-conflict'; conflict['chapter'] = 'Deliberate conflicting source metadata'
            conflict['record_id'] = s.sha(s.dumps([conflict['exam_group'], conflict['exam'], conflict['source_question_id'], conflict['language']]))
            store.add(english); store.add(conflict); store.db.commit()
            self.assertEqual(finalize_metadata.finalize(store, root)['enriched_records'], 0)
            store.db.close()


if __name__ == '__main__':
    unittest.main()
