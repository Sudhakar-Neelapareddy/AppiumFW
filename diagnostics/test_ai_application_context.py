import unittest
from pathlib import Path

from ai.application_context import artifact_directory, report_scope


class ApplicationContextTests(unittest.TestCase):
    def test_application_isolation(self):
        self.assertNotEqual(
            artifact_directory("cashify", "ai_healing"), artifact_directory("amazon", "ai_healing")
        )

    def test_run_isolation(self):
        self.assertEqual(
            artifact_directory("amazon", "ai_healing", "a" * 32),
            Path("reports/amazon/ai_healing") / ("a" * 32),
        )
        self.assertNotEqual(
            artifact_directory("amazon", "ai", "a" * 32),
            artifact_directory("amazon", "ai", "b" * 32),
        )

    def test_invalid_scope(self):
        for app in ("../other", "/tmp", ""):
            with self.assertRaises(ValueError):
                artifact_directory(app, "ai")
        with self.assertRaises(ValueError):
            report_scope({"application": "amazon", "run_id": "../bad"})

    def test_legacy_report(self):
        self.assertEqual(report_scope({}), (None, None))
