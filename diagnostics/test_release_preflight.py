import tempfile
import unittest
from pathlib import Path

from scripts.check_release import inspect_config


class ReleasePreflightTests(unittest.TestCase):
    def check(self, content):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            (root / "config").mkdir()
            (root / "config/test.ini").write_text(content)
            return inspect_config(root)

    def test_literal_secret(self):
        issues = self.check("[auth]\naccess_key=private123\n")
        self.assertEqual(len(issues), 1)
        self.assertNotIn("private123", issues[0])

    def test_reference_and_nonsecret(self):
        self.assertEqual(
            self.check("[auth]\naccess_key=${LT_ACCESS_KEY}\nmax_output_tokens=100\n"), []
        )

    def test_url_credentials(self):
        issues = self.check("[server]\nurl=https://user:private123@example.com\n")
        self.assertEqual(len(issues), 1)
        self.assertNotIn("private123", issues[0])

    def test_invalid_ini(self):
        self.assertEqual(len(self.check("invalid")), 1)
