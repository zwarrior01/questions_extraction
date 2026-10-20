"""Regression checks against unmodified HTTP bodies captured 20 October 2026.

These are offline replays of genuine live responses, not invented DOM fixtures.
Hashes, URLs and capture provenance accompany the compressed HTML fixtures.
"""
import gzip
import hashlib
import importlib.util
import json
from pathlib import Path
import tempfile
import unittest

SPEC = importlib.util.spec_from_file_location('live_examside', Path(__file__).resolve().parents[1] / 'scraper.py')
s = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(s)
FIXTURES = Path(__file__).parent / 'fixtures'
MANIFEST = json.loads((FIXTURES / 'manifest.json').read_text())


def load(name):
    body = gzip.decompress((FIXTURES / (name + '.html.gz')).read_bytes())
    assert hashlib.sha256(body).hexdigest() == MANIFEST[name]['sha256']
    return body, MANIFEST[name]['url']


def parse(name):
    body, url = load(name)
    return s.parse_page(body, url)


class LiveHTMLTests(unittest.TestCase):
    def test_all_four_adjacent_cards_and_table_stay_separate(self):
        rows, _, diagnostics = parse('question')
        self.assertEqual(diagnostics['parsed'], 4)
        self.assertEqual([r['source_question_id'] for r in rows], ['mnsik69o', 'mnsik6aj', 'mnsik84m', 'mnsik85s'])
        self.assertEqual([r['answer_json'] for r in rows], [['B'], ['A'], ['C'], ['C']])
        self.assertEqual(rows[0]['option_b'], '$400α$')
        self.assertIn('$α$', rows[0]['question_text'])
        self.assertIn('<table', rows[3]['question_html'])
        self.assertNotIn('Correct Your answer', rows[0]['question_text'])
        self.assertNotIn('Boltzmann', rows[0]['explanation_text'])

    def test_original_svg_and_all_referenced_glyph_definitions_are_preserved(self):
        for row in parse('question')[0]:
            joined = row['question_html'] + row['explanation_html'] + ''.join(o['html'] for o in row['options_json'])
            doc = s.html.fromstring('<div>' + joined + row['svg_definitions_html'] + '</div>')
            uses = {v.lstrip('#') for v in doc.xpath('.//*[local-name()="use"]/@*[name()="xlink:href"]')}
            definitions = set(doc.xpath('.//*[@id]/@id'))
            self.assertTrue(uses)
            self.assertFalse(uses - definitions)
            self.assertEqual(row['question_latex_json'], [])  # The source supplies SVG, not TeX.

    def test_numerical_answer_is_read_from_its_own_answer_section(self):
        rows, _, _ = parse('integer')
        self.assertEqual(len(rows), 4)
        self.assertEqual(rows[0]['answer_json'], '15')
        self.assertEqual(rows[0]['answer_source'], 'source Answer section')
        self.assertEqual(rows[0]['options_json'], [])
        self.assertNotIn('Your answer', rows[0]['question_text'])
        self.assertNotIn('Explanation', rows[0]['question_text'])

    def test_multiple_correct_does_not_use_generic_hidden_correct_badges(self):
        row = parse('mcqm')[0][0]
        self.assertEqual(len(row['options_json']), 4)
        self.assertIsNone(row['answer_json'])
        self.assertEqual(row['answer_status'], 'unresolved')

    def test_hindi_is_distinct_and_next_preserves_language(self):
        english = parse('question')[0][0]
        rows, links, _ = parse('hindi')
        hindi = rows[0]
        self.assertEqual(hindi['source_question_id'], english['source_question_id'])
        self.assertNotEqual(hindi['record_id'], english['record_id'])
        self.assertEqual(hindi['language'], 'hi')
        self.assertIn('लम्बाई', hindi['question_text'])
        self.assertEqual(hindi['answer_json'], ['B'])
        self.assertTrue(any('5tyso9t0kzo32yye?lang=hi' in u for u in links))

    def test_one_known_hindi_card_cannot_cover_its_four_card_page(self):
        hindi = parse('hindi')[0]
        english = parse('question')[0]
        self.assertEqual(len(hindi), 4)
        _, paper_links, _ = parse('paper-index')
        url, ctx = next((u, c) for u, c in paper_links.items() if c.get('_source_question_id') == hindi[0]['source_question_id'])
        with tempfile.TemporaryDirectory() as folder:
            store = s.Store(Path(folder) / 'db.sqlite')
            store.add(english[0]); store.add(hindi[0])
            translated = url + '?lang=hi'
            store.enqueue(translated, ctx)
            store.add(hindi[0])
            status = store.db.execute('SELECT status FROM pages WHERE url=?', (translated,)).fetchone()[0]
            self.assertEqual(status, 'pending')
            self.assertEqual(store.db.execute("SELECT count(*) FROM extracted_ids WHERE language='hi'").fetchone()[0], 1)
            store.db.close()

    def test_english_language_link_requires_all_advertised_native_counterparts(self):
        english = parse('question')[0]
        hindi, links, _ = parse('hindi')
        target = MANIFEST['question']['url']; context = links[target]
        self.assertEqual(len(context['_required_native_versions']), 4)
        with tempfile.TemporaryDirectory() as folder:
            store = s.Store(Path(folder) / 'db.sqlite')
            for url, ctx in parse('chapter-index')[1].items():
                store.enqueue(url, ctx)
            store.add(english[0])
            for row in hindi:
                store.add(row)
            self.assertEqual(store.db.execute('SELECT status FROM pages WHERE url=?', (target,)).fetchone()[0], 'covered')
            store.enqueue(target, context)
            self.assertEqual(store.db.execute('SELECT status FROM pages WHERE url=?', (target,)).fetchone()[0], 'pending')
            store.add(english[0])  # An unrelated coverage update cannot erase the obligation.
            self.assertEqual(store.db.execute('SELECT status FROM pages WHERE url=?', (target,)).fetchone()[0], 'pending')
            for row in english[1:]:
                store.add(row)
            store.enqueue(target, context)
            self.assertEqual(store.db.execute('SELECT status FROM pages WHERE url=?', (target,)).fetchone()[0], 'covered')
            store.db.close()

    def test_bengali_page_does_not_relabel_english_only_adjacent_card(self):
        rows, _, _ = parse('bengali-fallback')
        self.assertEqual([r['source_question_id'] for r in rows], ['1kwddm0n1', '1kvfc7aoo'])
        self.assertEqual([r['language'] for r in rows], ['bn', 'en'])
        self.assertIn('এবং', rows[0]['question_text'])
        self.assertIn('Amongst the following compounds', rows[1]['question_text'])
        self.assertTrue(any(c.get('requested_language') == 'bn' for c in rows[1]['contexts_json']))

    def test_unavailable_bengali_does_not_spread_to_next_english_hindi_only_page(self):
        body, url = load('unsupported-bengali')
        rows, links, _ = s.parse_page(body, url)
        self.assertEqual(len(rows), 4)
        self.assertEqual({r['language'] for r in rows}, {'en'})
        doc = s.html.fromstring(body)
        next_url = s.canonical(doc.xpath('//a[@rel="next"]/@href')[0], url)
        self.assertIn(next_url, links)
        self.assertNotIn(next_url + '?lang=bn', links)
        self.assertTrue(any(s.parse.urlsplit(u).query == 'lang=hi' for u in links))

    def test_subjective_answer_and_html_are_not_lost(self):
        row = parse('advanced-subjective')[0][0]
        self.assertEqual(row['question_type'], 'Subjective')
        self.assertEqual(row['options_json'], [])
        self.assertEqual(row['answer_json'], '2.66 gm/cm^(3)')
        self.assertIn('Correct answer is', row['answer_html'])

    def test_real_fill_in_blanks_preserves_answer_exponents(self):
        rows, _, _ = parse('fill-blanks')
        self.assertEqual(len(rows), 3)
        self.assertTrue(all(r['question_type'] == 'Fill in the Blanks' for r in rows))
        self.assertIn('^(5)', rows[0]['answer_json'])
        self.assertTrue(rows[0]['answer_html'])

    def test_real_neet_diagram_url_and_alt_text_are_preserved(self):
        row = parse('diagram')[0][0]
        self.assertTrue(row['image_urls_json'])
        self.assertIn('<img', row['question_html'])
        self.assertIn('[image:', row['question_text'])
        self.assertEqual(len(row['options_json']), 4)

    def test_genuine_image_only_stem_is_preserved_without_fabricating_text(self):
        rows, _, _ = parse('image-only')
        target = MANIFEST['image-only']['target_source_question_id']
        row = next(r for r in rows if r['source_question_id'] == target)
        self.assertIn('image_only_question', row['quality_flags_json'])
        self.assertNotIn('missing_question', row['quality_flags_json'])
        self.assertIn('<img', row['question_html'])
        self.assertTrue(row['image_urls_json'])
        self.assertTrue(row['question_text'].startswith('[image:'))

    def test_shared_comprehension_passage_and_its_figure_are_not_discarded(self):
        rows, _, _ = parse('shared-passage')
        row = next(r for r in rows if r['source_question_id'] == 'ViyjeMMBNTaX2V3n')
        self.assertIn('wave function', row['question_text'])
        self.assertIn('For hydrogen atom, the only CORRECT combination is', row['question_text'])
        self.assertIn('q-aside', row['question_html'])
        self.assertTrue(row['image_urls_json'])

    def test_decimal_result_is_not_mistaken_for_option_four(self):
        rows, _, _ = parse('decimal-answer')
        row = next(r for r in rows if r['source_question_id'] == 'mdq90vin')
        self.assertIn('Answer: 4.73 (Option A)', row['explanation_text'])
        self.assertEqual(row['answer_json'], ['A'])

    def test_coordinate_result_does_not_invent_option_three(self):
        rows, _, _ = parse('coordinate-answer')
        row = next(r for r in rows if r['source_question_id'] == 'mdq90hi8')
        self.assertIn('Answer: (3, 6)', row['explanation_text'])
        self.assertIsNone(row['answer_json'])
        self.assertEqual(row['answer_status'], 'unresolved')

    def test_explicit_option_after_colon_is_preserved(self):
        rows, _, _ = parse('colon-option-key')
        row = next(r for r in rows if r['source_question_id'] == 'mmz0zkii')
        self.assertIn('correct option is: Option A', row['explanation_text'])
        self.assertEqual(row['answer_json'], ['A'])

    def test_letter_option_label_followed_by_its_numeric_value_is_preserved(self):
        rows, _, _ = parse('option-label-value')
        row = next(r for r in rows if r['source_question_id'] == 'm9yaes06')
        self.assertIn('Option B: 33', row['explanation_text'])
        self.assertEqual(row['answer_json'], ['B'])

    def test_statement_letters_are_not_mistaken_for_an_option_key(self):
        rows, _, _ = parse('statement-list-answer')
        row = next(r for r in rows if r['source_question_id'] == '1lgq460xg')
        self.assertIn('A and C Only', row['explanation_text'])
        self.assertIsNone(row['answer_json'])

    def test_complete_paper_index_lists_75_actual_question_ids(self):
        _, links, _ = parse('paper-index')
        indexed = {c['_source_question_id'] for c in links.values() if c.get('_source_question_id')}
        self.assertEqual(len(indexed), 75)
        subjects = {c['subject'] for c in links.values() if c.get('_source_question_id')}
        self.assertEqual(subjects, {'Chemistry', 'Mathematics', 'Physics'})

    def test_chapter_and_paper_views_merge_by_actual_source_id(self):
        chapter = parse('question')[0][0]
        paper = parse('paper-question')[0][0]
        self.assertEqual(chapter['record_id'], paper['record_id'])
        self.assertEqual(chapter['content_sha256'], paper['content_sha256'])
        self.assertEqual(paper['subject'], 'Physics')
        with tempfile.TemporaryDirectory() as folder:
            store = s.Store(Path(folder) / 'db.sqlite')
            _, refs, _ = parse('chapter-index')
            for url, ctx in refs.items():
                store.enqueue(url, ctx)
            store.add(paper)
            store.add(chapter)
            self.assertEqual(store.db.execute('SELECT count(*) FROM questions').fetchone()[0], 1)
            row = json.loads(store.db.execute('SELECT payload FROM questions').fetchone()[0])
            self.assertEqual(len(row['source_urls_json']), 2)
            self.assertTrue(row['chapter'])
            self.assertTrue(any(c.get('listing_url') for c in row['contexts_json']))
            store.db.close()

    def test_incoming_chapter_does_not_leak_to_a_paper_practice_page(self):
        body, url = load('paper-question')
        rows, _, _ = s.parse_page(body, url, {'chapter': 'unrelated chapter', 'subject': 'wrong subject'})
        self.assertEqual(rows[0]['chapter'], '')
        self.assertEqual(rows[0]['subject'], 'Physics')

    def test_identical_stems_with_different_urls_are_fetched_instead_of_merged(self):
        row = parse('question')[0][0]
        _, links, _ = parse('chapter-index')
        source, context = next((u, c) for u, c in links.items() if c.get('_preview_hash') == row['_preview_hash'])
        with tempfile.TemporaryDirectory() as folder:
            store = s.Store(Path(folder) / 'db.sqlite')
            store.add(row)
            store.enqueue(source, context)
            self.assertEqual(store.status(), {'covered': 1})
            store.enqueue(source + '-another-source-id', context)
            self.assertEqual(store.status(), {'pending': 2})
            store.add(row)
            self.assertEqual(store.status(), {'pending': 2})
            store.db.close()


if __name__ == '__main__':
    unittest.main()
