import unittest
from unittest.mock import patch, MagicMock

import health


class Checks(unittest.TestCase):
    def test_removal_and_recovery(self):
        apps = [{'downloadURL': 'a'}]
        def step(result, now, old):
            return health.update(apps, {'a': result}, old, now)
        visible, first = step('blocked', 0, {})
        self.assertEqual(visible, apps)
        self.assertEqual(step('limited', 86400, first)[0], apps)
        visible, hidden = step('blocked', 86400, first)
        self.assertFalse(visible)
        self.assertFalse(step('unknown', 90000, hidden)[0])
        self.assertEqual(step('ok', 92000, hidden), (apps, {}))
        self.assertFalse(step('missing', 0, {})[0])
        self.assertFalse(step('invalid', 86400, step('invalid', 0, {})[1])[0])

    @patch('health.public', return_value=True)
    @patch('health.workers')
    def test_probe(self, workers, public):
        r = MagicMock(is_redirect=False)
        workers.client.get.return_value.__enter__.return_value = r
        for code, expected in [(404,'missing'), (410,'missing'), (429,'limited'),
                               (403,'blocked'), (500,'unknown')]:
            r.status_code = code
            self.assertEqual(health.probe('https://example.org/app.ipa'), expected)
        for data, expected in [(b'PK\x03\x04','ok'), (b'<htm','invalid')]:
            r.status_code = 206
            r.iter_content.return_value = iter([data])
            self.assertEqual(health.probe('https://example.org/app.ipa'), expected)
