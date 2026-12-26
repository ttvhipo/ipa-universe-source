import unittest
from unittest.mock import patch, MagicMock

import health


class Checks(unittest.TestCase):
    def test_removal_and_recovery(self):
        apps = [{'downloadURL': 'a', 'versions': [{}]}]
        for status in ('limited', 'unknown', 'blocked', 'missing', 'invalid'):
            visible, failures = health.update(apps, {'a': status})
            self.assertFalse(visible)
            self.assertEqual(list(failures.values()), [status])
        visible, failures = health.update(apps, {'a': ('ok', 5000)})
        self.assertEqual(visible, apps)
        self.assertEqual(visible[0]['versions'][0]['size'], 5000)
        self.assertFalse(failures)

    @patch('health.public', return_value=True)
    @patch('health.workers')
    def test_probe(self, workers, public):
        r = MagicMock(is_redirect=False)
        workers.client.get.return_value.__enter__.return_value = r
        for code, expected in [(404,'missing'), (410,'missing'), (429,'limited'),
                               (403,'blocked'), (500,'unknown')]:
            r.status_code = code
            self.assertEqual(health.probe('https://example.org/app.ipa'), expected)
        for data, expected in [(b'PK\x03\x04',('ok', 5000)), (b'<htm','invalid')]:
            r.status_code = 200
            r.headers = {'Content-Length':'5000'}
            r.iter_content.return_value = iter([data])
            self.assertEqual(health.probe('https://example.org/app.ipa'), expected)
