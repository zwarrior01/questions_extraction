"""Publication must restore every byte and reject damaged archive parts."""
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import dataset_archive as archive


class ArchiveTests(unittest.TestCase):
    def test_multi_part_round_trip_and_corruption_preserves_existing_csv(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder); csv = root / 'questions.csv'
            original = ('id,question\n1,आयाम\n2,測定\n' * 1000).encode('utf-8-sig')
            csv.write_bytes(original); manifest = root / 'archive.json'
            with patch.object(archive, 'PART_BYTES', 40), patch.object(archive, 'ROOT', root):
                spec = archive.pack(csv, manifest)
                self.assertGreater(len(spec['parts']), 1)
                output = root / 'restored.csv'
                archive.restore(manifest, output)
                self.assertEqual(output.read_bytes(), original)
                archive.restore(manifest, output, verify=True)
                part = root / spec['parts'][0]['file']
                part.write_bytes(b'damaged')
                with self.assertRaisesRegex(ValueError, 'checksum mismatch'):
                    archive.restore(manifest, output)
                self.assertEqual(output.read_bytes(), original)


if __name__ == '__main__':
    unittest.main()
