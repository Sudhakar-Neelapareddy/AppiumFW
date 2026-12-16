import json
import tempfile
import unittest
from pathlib import Path

from scripts.build_dashboard import aggregate, render


class DashboardTests(unittest.TestCase):
    def test_aggregate(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            folder = root / "amazon/json/run"
            folder.mkdir(parents=True)
            report = {
                "framework": "AppiumFW",
                "application": "amazon",
                "run_id": "one",
                "test_results": [
                    {"Status": "FAILED", "FailureCategory": "infrastructure", "Device": "<script>"}
                ],
            }
            for name in ("a", "b"):
                (folder / f"execution_results_{name}.json").write_text(json.dumps(report))
            data = aggregate(root)
            self.assertEqual(data[0]["amazon"]["FAILED"], 1)
            self.assertEqual(data[0]["amazon"]["INFRA"], 1)
            self.assertIn("&lt;script&gt;", render(data))
            self.assertNotIn("<script>", render(data))

    def test_invalid(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            folder = root / "cashify/json"
            folder.mkdir(parents=True)
            (folder / "execution_results_bad.json").write_text("{")
            self.assertEqual(aggregate(root)[4], 1)
