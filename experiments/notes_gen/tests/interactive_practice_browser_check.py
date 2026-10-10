"""Offline DB-delivery contract checks using real prepared plans, never real writes."""
import json
import os
import sys
import unittest
from pathlib import Path
from urllib.parse import parse_qs, urlsplit
sys.path.insert(0, str(Path(__file__).resolve().parent))
import llm_case_browser_check as base


class DatabasePracticeBrowserChecks(unittest.TestCase):
    setUpClass = classmethod(base.LLMCaseBrowserChecks.setUpClass.__func__)
    tearDownClass = classmethod(base.LLMCaseBrowserChecks.tearDownClass.__func__)
    index = base.LLMCaseBrowserChecks.index
    step_through = base.LLMCaseBrowserChecks.step_through

    def setUp(self):
        self.page = self.browser.new_page()
        self.errors = []
        self.requests = []
        self.page.on('pageerror', lambda e: self.errors.append(str(e)))
        self.page.on('request', lambda r: self.requests.append((r.method, r.url)))
        self.page.add_init_script('Element.prototype.scrollIntoView=function(){};')
        self.page.route('**/*', lambda r: r.continue_() if r.request.url.startswith(self.base) else r.abort())
        kd = Path(os.environ['QB_KATEX_DIR']).resolve()
        def katex(route):
            p = (kd / route.request.url.split('/dist/', 1)[-1]).resolve()
            route.fulfill(path=str(p)) if p.is_relative_to(kd) and p.is_file() else route.abort()
        self.page.route('**/katex@*/dist/**', katex)
        self.rows = json.loads((Path(os.environ['QB_PRACTICE_READY']) / 'questions.json').read_text())
        self.mapping = json.loads((base.ROOT / 'experiments/qb/practice_store/chapter3-links.json').read_text())
        self.page.route('**/api/interactive-practice/**', self.api)
        self.url = self.base + '/notes/llm-case-pilot.html?source=db&preview=1'
        self.page.goto(self.url)
        self.page.wait_for_function('window.QXCasePilot && QXCasePilot.instances.length===124')

    def api(self, route):
        query = parse_qs(urlsplit(route.request.url).query)
        subtopic = query.get('subtopic_id', [None])[0]
        rows = [r for r in self.rows if not subtopic or r['subtopic_id'] == subtopic]
        used = {r['subtopic_id'] for r in self.rows}
        envelope = {'schema': 'qx-interactive-practice/v1', 'source': 'database', 'chapter_id': self.mapping['chapter_id'],
                    'preview': True, 'count': len(rows), 'questions': rows,
                    'subtopics': [{'id': s['id'], 'name': s['name']} for s in self.mapping['subtopics'] if s['id'] in used]}
        route.fulfill(status=200, content_type='application/json', body=json.dumps(envelope))

    def tearDown(self):
        self.page.close()
        self.assertEqual(self.errors, [])
        self.assertTrue(all(method == 'GET' for method, _ in self.requests))
        self.assertFalse(any('supabase.co' in url for _, url in self.requests))
        self.assertFalse(any(url.endswith('/bank.json') or url.endswith('/core-bank.json') for _, url in self.requests))

    def test_stored_plans_guided_wrong_hint_close_and_reopen(self):
        self.assertIn('Database · 124 questions', self.page.locator('#delivery').inner_text())
        self.assertTrue(self.page.evaluate('typeof QXMath==="undefined" && typeof QXSolve==="undefined"'))
        index = self.index('projectile', variant='range')
        record = self.step_through(index, wrong=True, hint=True, close=True)
        self.assertEqual(record['outcome'], 'completed_with_close')
        self.assertEqual(record['close_count'], 1)
        self.assertEqual(record['hints'], 1)
        self.assertEqual(record['delivery_source'], 'database')
        self.assertTrue(record['database_question_id'])
        self.assertTrue(record['subtopic_id'])
        before = self.page.evaluate('QXCasePilot.current.instance.flow')
        self.page.locator('[data-reopen="0"]').click()
        self.assertEqual(self.page.evaluate('QXCasePilot.current.instance.flow'), before)
        self.assertEqual(self.page.evaluate('QXCasePilot.current.instance.database_id'), record['database_question_id'])
        self.assertEqual(self.page.evaluate('QXCasePilot.records[0]'), record)

    def test_simple_variable_to_value_matching_without_answer_leaks(self):
        self.page.evaluate('(i)=>QXCasePilot.open(i,"guided")', self.index('projectile', variant='flight_time'))
        move = self.page.evaluate('QXCasePilot.current.display_flow.moves[0]')
        stored = self.page.evaluate('QXCasePilot.current.instance.flow.moves[0]')
        self.assertEqual(move['tag'], 'Match the values')
        self.assertNotEqual(move, stored)
        section = self.page.locator('#activity section[data-i="0"]')
        text = section.inner_text()
        for phrase in ['key events', 'What quantity', 'Identify the', 'Read it', 'And']:
            self.assertNotIn(phrase, text)
        self.assertIn('launch speed', text)
        self.assertIn('To find (?)', text)
        self.assertTrue(self.page.locator('#activity [data-next]').is_disabled())
        first = move['rows'][0]['ask']
        wrong = next(k for k in range(len(first['choices'])) if k != first['answer'])
        section.locator('.sv-ask[data-ask="0-0"] [data-value-match]').select_option(str(wrong))
        self.assertIn('Try another value.', section.inner_text())
        for j, row in enumerate(move['rows']):
            ask = row['ask']
            self.assertIn('=$', ask['prompt'])
            self.assertEqual(ask['choices'][ask['answer']], 'To find (?)' if row['target'] else row['value'])
            section.locator(f'.sv-ask[data-ask="0-{j}"] [data-value-match]').select_option(str(ask['answer']))
        self.assertFalse(self.page.locator('#activity [data-next]').is_disabled())
        self.assertEqual(self.page.evaluate('QXCasePilot.current.instance.flow.moves[0]'), stored)
        self.page.set_viewport_size({'width': 390, 'height': 844})
        self.assertTrue(self.page.evaluate('document.documentElement.scrollWidth<=innerWidth+2'))
        folder = Path(os.environ.get('QB_SCREENSHOT_DIR', '/tmp/practice-store-screenshots'))
        folder.mkdir(parents=True, exist_ok=True)
        self.page.locator('#activity').screenshot(path=str(folder / 'simple-variable-matching.png'))

    def test_independent_multiselect_neutral_retry_and_subtopic_record(self):
        self.page.evaluate('(i)=>QXCasePilot.open(i,"independent")', self.index('core_vector_reasoning', 'perpendicular'))
        item = self.page.evaluate('QXCasePilot.current.instance')
        choices = item['decisions'][0]['correct_indices']
        self.page.locator(f'[data-pick="{choices[0]}"]').click()
        self.page.locator('[data-decisions-check]').click()
        self.assertEqual(self.page.evaluate('QXCasePilot.records.length'), 0)
        self.assertNotIn('perpendicular vectors', self.page.locator('.sv-stage .sv-fb').inner_text())
        self.page.locator(f'[data-pick="{choices[1]}"]').click()
        self.page.locator('[data-decisions-check]').click()
        record = self.page.evaluate('QXCasePilot.records.at(-1)')
        self.assertEqual(record['responses'][0]['misses'], 1)
        self.assertEqual(record['delivery_source'], 'database')
        self.assertEqual(record['subtopic_id'], item['subtopic_id'])

    def test_subtopic_filter_and_phone_layout(self):
        subtopic = next(s for s in self.mapping['subtopics'] if s['key'] == 'range')['id']
        self.page.locator('#subtopic-filter').select_option(subtopic)
        self.page.wait_for_function('window.QXCasePilot && QXCasePilot.instances.length<124')
        self.assertTrue(self.page.evaluate('(id)=>QXCasePilot.instances.every(i=>i.subtopic_id===id)', subtopic))
        self.assertEqual(self.page.locator('#subtopic-filter option').count(), 19)
        self.page.set_viewport_size({'width': 390, 'height': 844})
        self.page.evaluate('QXCasePilot.open(0,"guided")')
        self.assertTrue(self.page.evaluate('document.documentElement.scrollWidth<=innerWidth+2'))
        folder = Path(os.environ.get('QB_SCREENSHOT_DIR', '/tmp/practice-store-screenshots'))
        folder.mkdir(parents=True, exist_ok=True)
        self.page.locator('#activity').screenshot(path=str(folder / 'database-practice-mobile.png'))

    def test_missing_migration_stays_visible_and_does_not_load_files(self):
        self.page.unroute('**/api/interactive-practice/**')
        self.page.route('**/api/interactive-practice/**', lambda r: r.fulfill(status=503, content_type='application/json', body=json.dumps({'detail': 'Practice table is not installed. Apply the migration.'})))
        self.page.reload()
        self.page.wait_for_function('document.getElementById("families").textContent.includes("not installed")')
        self.assertTrue(self.page.evaluate('typeof QXCasePilot==="undefined"'))


if __name__ == '__main__':
    unittest.main()
