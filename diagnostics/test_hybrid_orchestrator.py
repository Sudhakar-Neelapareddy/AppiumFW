import unittest
from unittest.mock import Mock, patch

from scripts.run_multi_app import build_jobs, execute


class HybridTests(unittest.TestCase):
    def test_hybrid_plan(self):
        jobs = build_jobs(
            [
                {"app": "cashify", "device": "emulator-5554"},
                {
                    "app": "amazon",
                    "provider": "lambdatest",
                    "cloud_app_id": "lt://example",
                    "cloud_device": "Galaxy S24",
                    "platform_version": "14",
                },
            ]
        )
        self.assertIn("--provider=local", jobs[0][3])
        self.assertNotIn("--device-selection=manual", jobs[1][3])
        self.assertEqual(jobs[1][4]["LT_APP_ID"], "lt://example")

    def test_duplicate_device(self):
        with self.assertRaises(ValueError):
            build_jobs([{"app": "cashify", "device": "a"}, {"app": "amazon", "device": "a"}])

    def test_missing_cloud_id(self):
        with self.assertRaises(ValueError):
            build_jobs([{"app": "amazon", "provider": "lambdatest"}])

    @patch("scripts.run_multi_app.time.sleep")
    @patch("scripts.run_multi_app.subprocess.Popen")
    def test_cloud_limit_and_local_overlap(self, popen, sleep):
        jobs = build_jobs(
            [
                {
                    "app": "amazon",
                    "provider": "lambdatest",
                    "cloud_app_id": "lt://a",
                    "cloud_device": "a",
                    "platform_version": "14",
                },
                {
                    "app": "amazon",
                    "provider": "lambdatest",
                    "cloud_app_id": "lt://b",
                    "cloud_device": "b",
                    "platform_version": "14",
                },
                {"app": "cashify", "device": "a"},
            ]
        )
        first, local, second = Mock(), Mock(), Mock()
        first.poll.side_effect = [None, 0]
        local.poll.return_value = 0
        second.poll.return_value = 1
        popen.side_effect = [first, local, second]
        results = execute(jobs, 1)
        self.assertEqual([r["exit_code"] for r in results], [0, 1, 0])
        self.assertIn("--provider=local", popen.call_args_list[1].args[0])
