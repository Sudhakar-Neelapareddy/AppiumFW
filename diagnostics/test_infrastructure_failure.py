"""Offline verification of transport classification and downstream QA gates."""

import unittest
from types import SimpleNamespace

from ai.advanced import summarize
from ai.execution_agent import result_status
from ai.report_analysis import build_payload
from driver.device_health import DeviceUnavailable
from driver.infrastructure_failure import infrastructure_reason
from utils.run_context import failure_category


class DriverError(Exception):
    """Offline stand-in for the injected Selenium WebDriverException class."""


class InfrastructureFailureTests(unittest.TestCase):
    def reason(self, error):
        return infrastructure_reason(error, DriverError)

    def test_proxy_timeout(self):
        error = DriverError(
            "Could not proxy command to the remote server. "
            "Original error: timeout of 240000ms exceeded"
        )
        self.assertEqual(self.reason(error), "appium_proxy_timeout")

    def test_proxy_disconnects(self):
        for message in ("socket hang up", "ECONNRESET", "ECONNREFUSED"):
            with self.subTest(message=message):
                self.assertEqual(
                    self.reason(
                        DriverError(
                            "Could not proxy command to the remote server. Original error: "
                            + message
                        )
                    ),
                    "appium_proxy_disconnected",
                )

    def test_locator_timeout_is_not_transport_failure(self):
        self.assertIsNone(self.reason(DriverError("NoSuchElementError: locator timed out")))

    def test_generic_timeout_is_not_transport_failure(self):
        self.assertIsNone(self.reason(DriverError("timeout of 240000ms exceeded")))

    def test_assertion_message_is_not_transport_failure(self):
        self.assertIsNone(
            self.reason(
                AssertionError(
                    "Could not proxy command to the remote server. timeout of 240000ms exceeded"
                )
            )
        )

    def test_locked_device(self):
        self.assertEqual(
            self.reason(DeviceUnavailable("Android device is locked")),
            "device_unavailable",
        )

    def test_adb_missing_device(self):
        self.assertEqual(
            self.reason(RuntimeError("ADB command failed: adb: device 'emulator-5554' not found")),
            "adb_device_unavailable",
        )

    def test_adb_offline(self):
        self.assertEqual(
            self.reason(DriverError("adb: device offline")),
            "adb_device_unavailable",
        )

    def test_wrapped_explicit_transport_error(self):
        error = RuntimeError("Unable to recover HomePage")
        error.__cause__ = DriverError(
            "Could not proxy command to the remote server. Original error: socket hang up"
        )
        self.assertEqual(self.reason(error), "appium_proxy_disconnected")

    def test_unrelated_implicit_context_is_not_classified(self):
        error = AssertionError("Incorrect selling price")
        error.__context__ = DeviceUnavailable("Previous unrelated failure")
        self.assertIsNone(self.reason(error))

    def test_none_and_cyclic_cause(self):
        self.assertIsNone(self.reason(None))
        error = RuntimeError("Unexpected error")
        error.__cause__ = error
        self.assertIsNone(self.reason(error))

    def test_downstream_report_and_ai_gates_preserve_failed_result(self):
        classified = self.reason(
            DriverError(
                "Could not proxy command to the remote server. Original error: timeout of 240000ms exceeded"
            )
        )
        category = failure_category(
            [SimpleNamespace(failed=True, infrastructure_error=classified is not None)]
        )
        row = {
            "Status": "FAILED",
            "FailureCategory": category,
            "AttemptHistory": [],
            "Flaky": False,
        }
        report = {"test_results": [row], "pytest_exit_status": 1}
        self.assertEqual(category, "infrastructure")
        self.assertEqual(result_status(1, report), "infrastructure_failure")
        self.assertEqual(build_payload(report)["failures_or_flaky"], [])
        self.assertEqual(summarize(report)["findings"], [])
        self.assertEqual(summarize(report)["status_counts"], {"FAILED": 1})


if __name__ == "__main__":
    unittest.main()
