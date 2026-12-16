import json
import tempfile
import unittest
from pathlib import Path

from scripts.build_dashboard import aggregate, recovery_statistics, render
from scripts.run_multi_app import build_jobs


class Batch5Tests(unittest.TestCase):
    def test_recovery_counts(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            folder = root / "amazon/ai_healing/run"
            folder.mkdir(parents=True)
            for i, item in enumerate(
                [
                    {"kind": "runtime_healing"},
                    {"kind": "recovery_audit", "result": "candidate_returned"},
                    {"kind": "recovery_audit", "result": "rejected"},
                ]
            ):
                (folder / f"{i}.json").write_text(json.dumps(item))
            counts = recovery_statistics(root)
            self.assertEqual(list(counts["amazon"].values()), [1, 1, 1])
            self.assertIn("Candidate returned", render(aggregate(root), counts))

    def test_unique_junit(self):
        jobs = build_jobs(
            [{"app": "cashify", "device": "one"}, {"app": "cashify", "device": "two"}]
        )
        paths = [next(a for a in j[3] if a.startswith("--junitxml=")) for j in jobs]
        self.assertNotEqual(*paths)

    def test_environment_validation(self):
        with self.assertRaises(ValueError):
            build_jobs([{"app": "cashify", "device": "one", "environment": "invalid"}])
