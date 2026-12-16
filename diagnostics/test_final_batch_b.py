import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import Mock

from driver.device_health import DeviceUnavailable
from driver.device_readiness import ensure_device_ready
from scripts.build_dashboard import aggregate
from scripts.check_release import inspect_secret_files


class FinalBatchBTests(unittest.TestCase):
    def test_locked_device(self):
        driver = Mock()
        driver.is_locked.return_value = True
        with self.assertRaises(DeviceUnavailable):
            ensure_device_ready(driver)
        driver.back.assert_not_called()

    def test_overlay_dismissal(self):
        driver = Mock()
        driver.is_locked.return_value = False
        type(driver).current_package = unittest.mock.PropertyMock(
            side_effect=["com.android.systemui", "com.example.app"]
        )
        ensure_device_ready(driver)
        driver.back.assert_called_once()

    def test_persistent_overlay(self):
        driver = Mock()
        driver.is_locked.return_value = False
        driver.current_package = "com.android.systemui"
        with self.assertRaises(DeviceUnavailable):
            ensure_device_ready(driver)
        driver.back.assert_called_once()

    def test_invalid_dashboard_objects(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            folder = root / "amazon/json/run"
            folder.mkdir(parents=True)
            for index, value in enumerate(
                [[], None, {"framework": "AppiumFW", "run_id": [], "test_results": []}]
            ):
                (folder / f"execution_results_{index}.json").write_text(json.dumps(value))
            self.assertEqual(aggregate(root)[4], 3)

    def test_secret_file_detection(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / ".env").write_text("TOKEN=example")
            (root / "test.pem").write_text("-----BEGIN PRIVATE KEY-----")
            issues = inspect_secret_files(root)
            self.assertEqual(len(issues), 2)
            self.assertNotIn("example", str(issues))

    def test_local_provider_detection(self):
        with tempfile.TemporaryDirectory() as tmp:
            manifest = Path(tmp) / "jobs.json"
            manifest.write_text(json.dumps([{"app": "amazon", "device": "test"}]))
            result = subprocess.run(
                [sys.executable, "scripts/run_multi_app.py", str(manifest), "--providers-only"],
                capture_output=True,
                text=True,
                check=True,
            )
            self.assertEqual(result.stdout.strip(), "local")
