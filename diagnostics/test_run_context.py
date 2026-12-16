import unittest
from pathlib import Path
from types import SimpleNamespace

from utils.run_context import failure_category, new_run_id, scoped_path, validate_run_id


class RunContextTests(unittest.TestCase):
    def test_unique_paths(self):
        a, b = new_run_id(), new_run_id()
        self.assertNotEqual(scoped_path("reports", a), scoped_path("reports", b))
        self.assertEqual(scoped_path("reports", a), Path("reports") / a)

    def test_invalid_id(self):
        with self.assertRaises(ValueError):
            validate_run_id("../escape")

    def test_failure_category(self):
        self.assertEqual(
            failure_category([SimpleNamespace(failed=True, infrastructure_error=True)]),
            "infrastructure",
        )
        self.assertEqual(failure_category([SimpleNamespace(failed=True)]), "unclassified")
        self.assertEqual(failure_category([SimpleNamespace(failed=False)]), "")
