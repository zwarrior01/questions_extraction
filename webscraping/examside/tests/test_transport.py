"""Transport regression for an actual bulk-crawl socket read timeout."""
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import MagicMock, patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import scraper as s


class TransportTests(unittest.TestCase):
    def test_read_timeouts_retry_and_stop_at_the_attempt_limit(self):
        with tempfile.TemporaryDirectory() as folder, patch.object(s.time, 'sleep'):
            fetcher = s.Fetcher(Path(folder), delay=0, attempts=2)
            response = MagicMock()
            response.__enter__.return_value = response
            fetcher.opener = MagicMock()
            fetcher.opener.open.return_value = response
            response.read.side_effect = [TimeoutError('The read operation timed out'), b'<html>Public page</html>']
            self.assertEqual(fetcher.raw(s.BASE + '/'), b'<html>Public page</html>')
            self.assertEqual(fetcher.opener.open.call_count, 2)
            fetcher.opener.reset_mock()
            response.read.side_effect = TimeoutError('The read operation timed out')
            with self.assertRaises(TimeoutError):
                fetcher.raw(s.BASE + '/')
            self.assertEqual(fetcher.opener.open.call_count, 2)


if __name__ == '__main__':
    unittest.main()
