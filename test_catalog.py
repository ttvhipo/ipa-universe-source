import unittest
from unittest.mock import patch, MagicMock

from catalog import pages
from sizes import measure


class CatalogTests(unittest.TestCase):
    def test_growth(self):
        for count in (146, 147, 148, 201):
            batches = list(pages(lambda i: [i] if i <= count else []))
            self.assertEqual(batches, [[i] for i in range(1, count+1)])

    def test_gap(self):
        with self.assertRaises(RuntimeError):
            list(pages(lambda i: [] if i == 30 else [i]))

    @patch('sizes.public', return_value=True)
    @patch('sizes.requests.Session')
    def test_size(self, client, public):
        r = MagicMock(is_redirect=False, status_code=206)
        r.headers = {'Content-Range':'bytes 0-3/50000', 'Content-Length':'4'}
        client.return_value.__enter__.return_value.get.return_value.__enter__.return_value = r
        for data, expected in [(b'PK\x03\x04',50000), (b'html',None)]:
            r.iter_content.return_value = iter([data])
            self.assertEqual(measure('https://example.org/app.ipa'), expected)
