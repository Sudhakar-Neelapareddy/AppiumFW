import unittest

from ai.advanced import summarize
from ai.enterprise import prepare
from ai.provider import AIError
from driver.device_health import wait_for_device


class Batch3FinalTests(unittest.TestCase):
    def test_infrastructure_not_drafted(self):
        row = {"Status": "FAILED", "AttemptHistory": [{"failure_category": "infrastructure"}]}
        self.assertEqual(summarize({"test_results": [row]})["findings"], [])

    def test_infrastructure_not_submitted(self):
        draft = {
            "kind": "defects",
            "items": [{"failure_category": "infrastructure", "diagnostic": False, "flaky": False}],
        }
        with self.assertRaisesRegex(AIError, "Infrastructure"):
            prepare("bugzilla", draft, 0, "QA", "example")

    def test_reconnection(self):
        states = iter([[], ["device"]])
        wait_for_device("device", lambda: next(states), timeout=1, interval=0)
