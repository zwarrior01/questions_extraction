"""Offline delivery, mapping and idempotent-import checks; no real database writes."""
import importlib.util
import json
import sys
import unittest
from pathlib import Path
from unittest.mock import patch
from uuid import uuid4
from fastapi import FastAPI
from fastapi.testclient import TestClient

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))
from backend.routers.interactive_practice import router
from backend.services import interactive_practice_store as store

spec = importlib.util.spec_from_file_location('practice_import', ROOT / 'experiments/qb/practice_store/import_questions.py')
imp = importlib.util.module_from_spec(spec)
spec.loader.exec_module(imp)


class PracticeStoreTests(unittest.TestCase):
    def setUp(self):
        app = FastAPI()
        app.include_router(router)
        self.app = app
        self.cid = str(uuid4())
        self.url = '/api/interactive-practice/chapters/' + self.cid + '/questions'

    def client(self, host='127.0.0.1', base='http://localhost'):
        return TestClient(self.app, base_url=base, client=(host, 12345))

    def test_public_route_never_uses_private_read(self):
        with patch.object(store, 'questions', return_value={'count': 0}) as get:
            self.assertEqual(self.client('203.0.113.1').get(self.url).status_code, 200)
            get.assert_called_once_with(self.cid, None, preview=False)

    def test_preview_is_opt_in_and_not_accessible_by_remote_host(self):
        with patch.dict('os.environ', {'QX_PRACTICE_PREVIEW': '0'}), patch.object(store, 'questions') as get:
            self.assertEqual(self.client().get(self.url + '?preview=1').status_code, 403)
            get.assert_not_called()
        self.app.state.practice_preview = True
        for host, base, headers in [
            ('203.0.113.1', 'http://localhost', {}),
            ('127.0.0.1', 'https://public.example', {}),
            ('127.0.0.1', 'http://localhost', {'Origin': 'https://other.example'}),
            ('127.0.0.1', 'http://localhost', {'Origin': 'null'}),
        ]:
            with self.subTest(host=host, base=base), patch.object(store, 'questions') as get:
                self.assertEqual(self.client(host, base).get(self.url + '?preview=1', headers=headers).status_code, 403)
                get.assert_not_called()

    def test_owner_preview_reads_review_rows_and_subtopic_filter(self):
        self.app.state.practice_preview = True
        uid = str(uuid4())
        with patch.object(store, 'questions', return_value={'count': 124}) as get:
            response = self.client().get(self.url + '?preview=1&subtopic_id=' + uid, headers={'Origin': 'http://localhost'})
            self.assertEqual(response.status_code, 200)
            get.assert_called_once_with(self.cid, uid, preview=True)

    def test_invalid_identifiers_and_missing_migration_have_useful_errors(self):
        with patch.object(store, 'questions') as get:
            self.assertEqual(self.client().get(self.url + '?subtopic_id=not-a-uuid').status_code, 422)
            get.assert_not_called()
        with patch.object(store, 'questions', side_effect=store.PracticeStoreUnavailable('Practice table is not installed')):
            r = self.client().get(self.url)
            self.assertEqual(r.status_code, 503)
            self.assertIn('not installed', r.json()['detail'])

    def test_store_uses_explicit_status_filters_and_keeps_whole_skill_list(self):
        cid, uid, topic = str(uuid4()), str(uuid4()), str(uuid4())
        calls = []
        def read(table, columns, **kw):
            calls.append((table, columns, kw))
            if table == 'topics':
                return [{'id': topic}]
            if table == 'subtopics':
                return [{'id': uid, 'name': 'Skill'}, {'id': 'other', 'name': 'Other'}]
            return [{'subtopic_id': uid}, {'subtopic_id': 'other'}] if columns == 'subtopic_id' else [{'subtopic_id': uid}]
        with patch.object(store, 'rows', side_effect=read):
            out = store.questions(cid, uid, preview=True)
        self.assertEqual(len(out['subtopics']), 2)
        self.assertEqual(calls[0][2]['filters']['status'], 'in.(in_review,approved)')
        self.assertTrue(calls[0][2]['service'])
        self.assertIn('schema_version', calls[0][1].split(','))
        with patch.object(store, 'rows', side_effect=read):
            store.questions(cid)
        self.assertEqual(calls[4][2]['filters']['status'], 'eq.approved')
        self.assertFalse(calls[4][2]['service'])

    def test_insert_is_idempotent_and_rejects_all_conflicts_before_writing(self):
        cid = str(uuid4())
        supplied = [{'id': 'a', 'chapter_id': cid, 'content_hash': 'a1', 'blueprint_id': 'test'}, {'id': 'b', 'chapter_id': cid, 'content_hash': 'b1', 'blueprint_id': 'test'}]
        db = {'a': {'id': 'a', 'content_hash': 'a1'}}
        writes = []
        def read(*args, **kwargs):
            return list(db.values())
        def write(table, **kw):
            writes.append(kw)
            for row in kw['body']:
                db.setdefault(row['id'], row)
        self.assertEqual(imp.insert_missing(supplied, read=read, write=write)['inserted'], 1)
        self.assertEqual(len(writes), 1)
        self.assertEqual(imp.insert_missing(supplied, read=read, write=write)['inserted'], 0)
        db['a']['content_hash'] = 'different'
        with self.assertRaisesRegex(ValueError, 'immutable'):
            imp.insert_missing(supplied + [{'id': 'c', 'chapter_id': cid, 'content_hash': 'c1'}], read=read, write=write)
        self.assertEqual(len(writes), 1)

    def test_dry_run_preparation_checks_mapping_and_reuses_existing_skill(self):
        chapter, topic, existing_id = str(uuid4()), str(uuid4()), str(uuid4())
        proposed = {'id': str(uuid4()), 'topic_id': topic, 'name': 'Relative velocity'}
        mapping = {'chapter_id': chapter, 'new_subtopics': [proposed], 'subtopics': [{'key': 'relative', **proposed}],
                   'families': {'river': {'default': 'relative', 'items': {}, 'variants': {}}}, 'extensions': ['river']}
        supplied = [{'instance': {'id': 'river:c1:drift', 'kind': 'numerical', 'problem': 'Original'},
                     'snapshot': {'family': {'id': 'river', 'version': 2, 'title': 'River', 'stage': 3}, 'case': {'id': 'c1'}, 'variant': 'drift', 'seed': 1}, 'source_file': 'bank.json'}]
        taxonomy = [{'id': existing_id, 'topic_id': topic, 'name': 'Relative velocity'}]
        rows, pending = imp.prepare(supplied, mapping, [{'id': topic, 'chapter_id': chapter}], taxonomy, [], {'bank.json': {'independent_check': {'errors': []}}})
        self.assertEqual(pending, [])
        self.assertEqual(rows[0]['subtopic_id'], existing_id)
        self.assertEqual(rows[0]['status'], 'in_review')
        self.assertEqual(rows[0]['source_chunk_ids'], [])
        self.assertEqual(rows[0]['content_hash'], imp.digest({k: v for k, v in rows[0].items() if k not in ['status', 'content_hash']}))
        with self.assertRaisesRegex(ValueError, 'mapping'):
            imp.prepare(supplied, mapping, [{'id': topic, 'chapter_id': str(uuid4())}], taxonomy, [], {'bank.json': {}})


if __name__ == '__main__':
    unittest.main()
