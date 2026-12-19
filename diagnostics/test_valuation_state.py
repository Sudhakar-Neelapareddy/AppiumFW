"""Offline validation of price verification and authentication-dependent outcomes."""

import unittest
from types import SimpleNamespace
from unittest.mock import Mock

from components.valuation_state import (
    AUTHENTICATION_BLOCKED_REASON,
    CASHIFY_PACKAGE,
    LOGIN_PROMPT,
    LOGIN_TITLE,
    MASKED_PRICE,
    PRICE,
    PRICE_HEADING,
    QUOTE,
    SELL_NOW,
    ValuationState,
    probe_valuation,
    text_locator,
)
from utils.excel_report_manager import ExcelReportManager
from utils.run_context import failure_category

PRODUCT = "Samsung Galaxy S26 Ultra (16 GB/1 TB)"


def element(text="", displayed=True):
    result = Mock(text=text)
    result.is_displayed.return_value = displayed
    return result


class TestValuationState(unittest.TestCase):
    def setUp(self):
        self.driver = Mock(current_package=CASHIFY_PACKAGE)
        self.matches = {text_locator(PRODUCT): [element(PRODUCT)]}
        self.driver.find_elements.side_effect = lambda *locator: self.matches.get(locator, [])

    def probe(self):
        return probe_valuation(self.driver, PRODUCT)

    def gate(self):
        self.matches.update(
            {
                LOGIN_TITLE: [element("Login/Signup")],
                LOGIN_PROMPT: [element("Login to unlock the best price")],
                MASKED_PRICE: [element("₹ XX,XXX")],
            }
        )

    def quote(self, text="₹ 12,345", displayed=True):
        self.matches.update(
            {
                QUOTE: [element()],
                PRICE_HEADING: [element("Selling Price")],
                SELL_NOW: [element("Sell Now")],
                PRICE: [element(text, displayed)],
            }
        )

    def test_confirmed_gate(self):
        self.gate()
        self.assertIs(self.probe(), ValuationState.AUTHENTICATION_REQUIRED)
        self.driver.execute_script.assert_not_called()

    def test_real_quote_verified(self):
        self.quote()
        self.assertIs(self.probe(), ValuationState.VERIFIED)

    def test_gate_takes_precedence_over_underlying_quote(self):
        self.quote()
        self.gate()
        self.assertIs(self.probe(), ValuationState.AUTHENTICATION_REQUIRED)

    def test_unrelated_login_cannot_skip_wrong_product(self):
        self.gate()
        self.matches.pop(text_locator(PRODUCT))
        self.matches[text_locator("Different product")] = [element("Different product")]
        self.assertIsNone(self.probe())

    def test_other_package_cannot_confirm_gate(self):
        self.gate()
        self.driver.current_package = "com.android.systemui"
        self.assertIsNone(self.probe())
        self.driver.find_elements.assert_not_called()

    def test_partial_gate_does_not_skip(self):
        for missing in (LOGIN_TITLE, LOGIN_PROMPT, MASKED_PRICE):
            with self.subTest(missing=missing):
                self.gate()
                self.matches.pop(missing)
                self.assertIsNone(self.probe())

    def test_hidden_gate_does_not_skip(self):
        self.gate()
        self.matches[LOGIN_PROMPT] = [element("Login to unlock the best price", False)]
        self.assertIsNone(self.probe())

    def test_invalid_price_never_verifies(self):
        for price in ("₹ XX,XXX", "₹ 0", "₹", "₹ -,", "₹ 1,", "Not available"):
            with self.subTest(price=price):
                self.quote(price)
                self.assertIsNone(self.probe())

    def test_hidden_positive_price_never_verifies(self):
        self.quote(displayed=False)
        self.assertIsNone(self.probe())

    def test_missing_sell_now_never_verifies(self):
        self.quote()
        self.matches.pop(SELL_NOW)
        self.assertIsNone(self.probe())

    def test_transient_incomplete_screen_remains_unverified(self):
        self.assertIsNone(self.probe())
        self.gate()
        self.assertIs(self.probe(), ValuationState.AUTHENTICATION_REQUIRED)

    def test_driver_error_is_not_a_skip(self):
        self.driver.find_elements.side_effect = RuntimeError("driver unavailable")
        with self.assertRaisesRegex(RuntimeError, "driver unavailable"):
            self.probe()

    def test_skip_reason_preserved_without_failure_classification(self):
        report = SimpleNamespace(
            failed=False, skipped=True, when="call", longreprtext=AUTHENTICATION_BLOCKED_REASON
        )
        self.assertEqual(ExcelReportManager.get_status([report]), "SKIPPED")
        self.assertEqual(
            ExcelReportManager.get_failure_details([report]), ("", AUTHENTICATION_BLOCKED_REASON)
        )
        self.assertEqual(failure_category([report]), "")

    def test_failure_takes_precedence_over_skip(self):
        reports = [
            SimpleNamespace(failed=False, skipped=True, when="call", longreprtext="skip"),
            SimpleNamespace(failed=True, skipped=False, when="teardown", longreprtext="error"),
        ]
        self.assertEqual(ExcelReportManager.get_status(reports), "FAILED")
        self.assertEqual(ExcelReportManager.get_failure_details(reports), ("teardown", "error"))
