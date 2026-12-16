import logging
import tempfile
import unittest
from pathlib import Path

from scripts.onboard_application import onboard
from utils.secret_masking import RedactingFormatter, redact


class Batch6Tests(unittest.TestCase):
    def test_redaction(self):
        raw = "password=hunter2 Authorization: Bearer abcdef"
        result = redact(raw, {})
        self.assertNotIn("hunter2", result)
        self.assertNotIn("abcdef", result)
        self.assertNotIn(
            "privatevalue", redact("error privatevalue", {"LT_ACCESS_KEY": "privatevalue"})
        )
        self.assertNotIn("user:pass", redact("https://user:pass@example.com", {}))

    def test_exception_format(self):
        try:
            raise ValueError("token=abcdef")
        except ValueError:
            import sys

            record = logging.LogRecord("test", 40, "", 1, "failed", (), sys.exc_info())
        self.assertNotIn("abcdef", RedactingFormatter().format(record))

    def test_onboarding(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            profile = onboard(root, "demo", "com.example.demo", ".MainActivity")
            self.assertIn("reports/demo/json", profile.read_text())
            compile((root / "tests/demo/test_home.py").read_text(), "test_home.py", "exec")
            with self.assertRaises(ValueError):
                onboard(root, "demo", "com.example.demo", ".MainActivity")
            with self.assertRaises(ValueError):
                onboard(root, "../escape", "com.example.demo", "auto")


if __name__ == "__main__":
    unittest.main()
