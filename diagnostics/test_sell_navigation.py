"""Offline checks for the optional Sell More route and exact target search."""

import unittest
from unittest.mock import Mock, patch

from components.sell_navigation import (
    CASHIFY_PACKAGE,
    PRODUCT_LIST,
    SELL_MORE,
    SELL_SCREEN,
    navigate_to_target,
)

TARGET = ("id", "category")


def element(identifier, *, displayed=True, enabled=True, clickable=True):
    result = Mock(id=identifier)
    result.is_displayed.return_value = displayed
    result.is_enabled.return_value = enabled
    result.get_attribute.return_value = str(clickable).lower()
    return result


class SellNavigationTests(unittest.TestCase):
    def setUp(self):
        self.driver = Mock(current_package=CASHIFY_PACKAGE)
        self.logger = Mock()
        self.category = element("category")
        self.more = element("more")
        self.container = element("container")
        self.matches = {SELL_SCREEN: [self.container]}
        self.driver.find_elements.side_effect = lambda *locator: self.matches.get(locator, [])
        self.driver.execute_script.return_value = True
        delay = patch("components.sell_navigation.sleep")
        delay.start()
        self.addCleanup(delay.stop)

    def navigate(self, **kwargs):
        navigate_to_target(self.driver, TARGET, self.logger, poll_attempts=2, **kwargs)

    def test_direct_category_preferred_even_if_more_visible(self):
        self.matches.update({TARGET: [self.category], SELL_MORE: [self.more]})
        self.navigate()
        self.driver.execute_script.assert_called_once_with(
            "mobile: clickGesture", {"elementId": "category"}
        )

    def test_optional_more_clicked_once_then_requested_category(self):
        self.matches[SELL_MORE] = [self.more]

        def gesture(script, args):
            if args["elementId"] == "more":
                self.matches[TARGET] = [self.category]

        self.driver.execute_script.side_effect = gesture
        self.navigate()
        self.assertEqual(
            [call.args[1]["elementId"] for call in self.driver.execute_script.call_args_list],
            ["more", "category"],
        )

    def test_direct_category_found_after_scroll_without_more(self):
        def gesture(script, args):
            if script == "mobile: scrollGesture":
                self.matches[TARGET] = [self.category]
                return True

        self.driver.execute_script.side_effect = gesture
        self.navigate()
        self.assertEqual(
            [call.args[0] for call in self.driver.execute_script.call_args_list],
            ["mobile: scrollGesture", "mobile: clickGesture"],
        )

    def test_more_discovered_after_scroll(self):
        def gesture(script, args):
            if script == "mobile: scrollGesture":
                self.matches[SELL_MORE] = [self.more]
                return True
            if args["elementId"] == "more":
                self.matches[TARGET] = [self.category]

        self.driver.execute_script.side_effect = gesture
        self.navigate()
        self.assertEqual(
            [call.args[1]["elementId"] for call in self.driver.execute_script.call_args_list],
            ["container", "more", "category"],
        )

    def test_final_scroll_checked_even_when_no_more_scroll_possible(self):
        def gesture(script, args):
            if script == "mobile: scrollGesture":
                self.matches[TARGET] = [self.category]
                return False

        self.driver.execute_script.side_effect = gesture
        self.navigate()
        self.assertEqual(self.driver.execute_script.call_count, 2)

    def test_absent_category_fails_after_bounded_search(self):
        with self.assertRaisesRegex(AssertionError, "Requested target not available"):
            self.navigate(max_scrolls=2)
        self.assertEqual(self.driver.execute_script.call_count, 2)
        self.assertTrue(
            all(
                c.args[0] == "mobile: scrollGesture"
                for c in self.driver.execute_script.call_args_list
            )
        )

    def test_ambiguous_categories_are_not_clicked(self):
        self.matches[TARGET] = [self.category, element("duplicate")]
        with self.assertRaisesRegex(AssertionError, "Ambiguous"):
            self.navigate()
        self.driver.execute_script.assert_not_called()

    def test_single_clickable_container_disambiguates_duplicate_labels(self):
        self.matches[TARGET] = [self.category, element("label", clickable=False)]
        self.navigate()
        self.driver.execute_script.assert_called_once_with(
            "mobile: clickGesture", {"elementId": "category"}
        )

    def test_hidden_or_disabled_category_is_not_clicked(self):
        self.matches[TARGET] = [
            element("hidden", displayed=False),
            element("disabled", enabled=False),
        ]
        with self.assertRaises(AssertionError):
            self.navigate(max_scrolls=0)
        self.driver.execute_script.assert_not_called()

    def test_missing_container_does_not_scroll_arbitrary_screen(self):
        self.matches.clear()
        with self.assertRaises(AssertionError):
            self.navigate()
        self.driver.execute_script.assert_not_called()

    def test_wrong_application_stops_navigation(self):
        self.driver.current_package = "other.app"
        with self.assertRaisesRegex(AssertionError, "foreground"):
            self.navigate()
        self.driver.execute_script.assert_not_called()

    def test_dispatched_click_error_is_not_retried(self):
        self.matches[TARGET] = [self.category]
        self.driver.execute_script.side_effect = RuntimeError("session lost")
        with self.assertRaises(RuntimeError):
            self.navigate()
        self.assertEqual(self.driver.execute_script.call_count, 1)

    def test_tablet_search_never_expands_more(self):
        self.matches = {PRODUCT_LIST: [self.container], SELL_MORE: [self.more]}

        def gesture(script, args):
            if script == "mobile: scrollGesture":
                self.matches[TARGET] = [self.category]
                return True

        self.driver.execute_script.side_effect = gesture
        self.navigate(container=PRODUCT_LIST, more=None)
        self.assertNotIn(SELL_MORE, [c.args for c in self.driver.find_elements.call_args_list])
        self.assertEqual(
            [c.args[1]["elementId"] for c in self.driver.execute_script.call_args_list],
            ["container", "category"],
        )

    def test_invalid_scroll_budget_rejected(self):
        with self.assertRaises(ValueError):
            self.navigate(max_scrolls=13)
        self.driver.find_elements.assert_not_called()


if __name__ == "__main__":
    unittest.main()
