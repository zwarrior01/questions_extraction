"""No NCERT source required: synthetic PDF tests for offline prep."""
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import fitz

from chem11_ch5 import (block_data, chunk_pages, figure_candidates, locate_headings,
                       order_blocks, pages_from_pdf, CAP, HEAD)


def sample_pdf(path):
    doc = fitz.open()
    pg = doc.new_page(width=600, height=720)
    # Insert right column first in PDF content stream deliberately.
    pg.insert_text((330, 75), 'This is the right column of the textbook with NaCl.', fontsize=11)
    pg.insert_text((330, 97), 'Ionic bonding involves electron transfer.', fontsize=11)
    pg.insert_text((330, 45), '5.1.2 Covalent Bonds', fontsize=12)
    pg.insert_text((45, 60), '5.1 KOSSEL LEWIS APPROACH', fontsize=14)
    pg.insert_text((45, 100), 'Valence shell electrons form a chemical bond.', fontsize=11)
    pg.insert_text((45, 123), '5.1.1 Octet Rule', fontsize=12)
    pg.insert_text((45, 145), 'The octet rule describes valence shells.', fontsize=11)
    pg.draw_rect(fitz.Rect(60, 185, 175, 280))
    pg.insert_text((50, 300), 'Fig. 5.1 Model of a Lewis structure', fontsize=10)
    pg.insert_text((50, 365), 'Table 5.1 Bond lengths and shapes', fontsize=10)
    pg.insert_text((40, 385), 'H2 O2 N2', fontsize=10)
    pg2 = doc.new_page(width=600, height=720)
    pg2.insert_text((45, 60), '5.2 IONIC OR ELECTROVALENT BOND', fontsize=14)
    pg2.insert_text((45, 90), 'Electrons transfer; sodium forms a cation.', fontsize=11)
    pg2.insert_text((45, 120), 'Worked example: Na + Cl -> NaCl.', fontsize=11)
    doc.save(path)
    doc.close()


class SourceTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.base = Path(self.tmp.name)
        self.pdf = self.base / 'fixture.pdf'
        self.out = self.base / 'output'
        self.out.mkdir()
        sample_pdf(self.pdf)

    def test_reading_order_leaves_native_position_evidence(self):
        with fitz.open(self.pdf) as pdf:
            blocks = block_data(pdf[0])
            ordered, details = order_blocks(blocks, pdf[0].rect.width)
        text = ' '.join(line['text'] for b in ordered for line in b['lines'])
        self.assertTrue(details['two_columns_detected'])
        self.assertLess(text.find('KOSSEL LEWIS'), text.find('right column'))
        self.assertTrue(details['needs_reading_order_review'])

    def test_heading_detection_and_chunk_content_preserved(self):
        with fitz.open(self.pdf) as pdf:
            pages = pages_from_pdf(pdf, self.out)
        heads, missing = locate_headings(pages, ['5.1', '5.2'])
        self.assertFalse(missing)
        self.assertTrue(any(x['number'] == '5.1.1' for x in heads))
        self.assertLess([x['number'] for x in heads].index('5.1.1'),
                        [x['number'] for x in heads].index('5.1.2'))
        chunks = chunk_pages(pages, heads, max_chars=2500)
        self.assertIn('5.1', [x['section'] for x in chunks])
        self.assertIn('5.2', [x['section'] for x in chunks])
        text = '\n'.join(x['text'] for x in chunks)
        self.assertIn('Ionic bonding involves', text)
        self.assertIn('Valence shell electrons', text)
        self.assertTrue(all(x['verification'] == 'needs_source_review' for x in chunks))
        self.assertTrue(all(x['source_positions'] for x in chunks))

    def test_figures_tables_and_pages_are_created(self):
        with fitz.open(self.pdf) as pdf:
            pages = pages_from_pdf(pdf, self.out)
            found = figure_candidates(pdf, pages, self.out)
        labels = {x['label'] for x in found}
        self.assertIn('Fig. 5.1', labels)
        self.assertIn('Table 5.1', labels)
        self.assertTrue(all((self.out / x['candidate_png']).exists() for x in found))
        self.assertTrue(all(x['approved'] is False for x in found))
        self.assertTrue((self.out / 'previews/page_01.png').exists())

    def test_expected_missing_section_is_reported(self):
        with fitz.open(self.pdf) as pdf:
            pages = pages_from_pdf(pdf, self.out)
        _, missing = locate_headings(pages, ['5.1', '5.2', '5.3'])
        self.assertEqual(missing, ['5.3'])

    def test_heading_regex_rejects_example_number_continuations(self):
        self.assertIsNone(HEAD.match('5.2, for 1 mol of an ideal gas'))
        self.assertIsNotNone(HEAD.match('5.2.1\t Work'))
        self.assertIsNotNone(HEAD.match('5.2'))
        self.assertIsNotNone(HEAD.match('5.7 Gibbs energy change and equilibrium'))

    def test_caption_regex_does_not_accept_prose_prefix(self):
        self.assertIsNone(CAP.match('In Fig. 5.1 we see the atoms.'))

    def test_no_database_or_notes_pipeline_dependency(self):
        src = (Path(__file__).parent / 'chem11_ch5.py').read_text()
        self.assertNotIn('get_supabase_client(', src)
        self.assertNotIn('chapter_notes', src)
        self.assertNotIn('client.chat.completions', src)


if __name__ == '__main__':
    unittest.main()
