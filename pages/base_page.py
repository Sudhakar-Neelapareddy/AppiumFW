from selenium.common.exceptions import (
    StaleElementReferenceException,
    TimeoutException,
    WebDriverException,
)
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait

from ai.runtime_healing import wait_with_recommendation
from config.config_reader import config
from utils.allure_step_manager import report_step
from utils.exception_handler import ExceptionHandler
from utils.logger import get_logger


class BasePage:
    def __init__(self, driver):

        self.driver = driver

        self.wait = self.get_wait()

        self.logger = get_logger(self.__class__.__name__)

        self.logger.debug("Page object initialized")

    # ==============================
    # Element Actions
    # ==============================

    def find_element(self, locator):

        self.logger.debug(
            "Finding element: %s",
            locator,
        )

        return wait_with_recommendation(
            self.wait, EC.presence_of_element_located(locator), self.driver, locator, self.logger
        )

    @report_step("Click")
    def click(self, locator):

        self.logger.info(
            "Clicking element: %s",
            locator,
        )

        wait_with_recommendation(
            self.wait,
            EC.element_to_be_clickable(locator),
            self.driver,
            locator,
            self.logger,
            allow_click_recovery=True,
        ).click()

        self.logger.debug(
            "Element clicked successfully: %s",
            locator,
        )

    @report_step("Send keys")
    def send_keys(self, locator, text):

        self.logger.debug(
            "Entering text into element: %s",
            locator,
        )

        element = wait_with_recommendation(
            self.wait, EC.visibility_of_element_located(locator), self.driver, locator, self.logger
        )

        element.clear()

        element.send_keys(text)

        self.logger.debug(
            "Text entered successfully",
        )

    @report_step("Get text")
    def get_text(self, locator):

        self.logger.debug(
            "Retrieving text from element: %s",
            locator,
        )

        return wait_with_recommendation(
            self.wait, EC.visibility_of_element_located(locator), self.driver, locator, self.logger
        ).text

    # ==============================
    # Element Validation
    # ==============================

    def is_displayed(self, locator):

        try:
            self.get_wait().until(EC.visibility_of_element_located(locator))

            self.logger.debug(
                "Element displayed successfully: %s",
                locator,
            )

            return True

        except TimeoutException:
            self.logger.debug(
                "Element not displayed: %s",
                locator,
            )

            return False

    # ==============================
    # Keyboard and Navigation
    # ==============================

    @report_step("Hide keyboard")
    def hide_keyboard(self):

        if self.driver.is_keyboard_shown():
            self.logger.debug("Hiding keyboard")

            self.driver.hide_keyboard()

    @report_step("Go back")
    def go_back(self):

        self.logger.info("Navigating back")

        self.driver.back()

    # ==============================
    # Scroll Actions
    # ==============================

    @report_step("Scroll")
    def scroll(self, direction="down", percent=0.75):

        self.logger.debug(
            "Scrolling | Direction: %s | Percent: %s",
            direction,
            percent,
        )

        size = self.driver.get_window_size()

        self.driver.execute_script(
            "mobile: scrollGesture",
            {
                "left": int(size["width"] * 0.1),
                "top": int(size["height"] * 0.1),
                "width": int(size["width"] * 0.8),
                "height": int(size["height"] * 0.8),
                "direction": direction,
                "percent": percent,
            },
        )

    # ==============================
    # Explicit Waits
    # ==============================

    @report_step("Wait for invisibility")
    def wait_for_invisibility(self, locator, timeout=None):

        return self.get_wait(timeout).until(EC.invisibility_of_element_located(locator))

    @report_step("Wait for clickable")
    def wait_for_clickable(self, locator, timeout=None):

        return wait_with_recommendation(
            self.get_wait(timeout),
            EC.element_to_be_clickable(locator),
            self.driver,
            locator,
            self.logger,
        )

    # ==============================
    # Common Native Click Action
    # ==============================

    @report_step("Click option")
    def click_option(self, locator, name, timeout=15):

        self.logger.info("Finding: %s", name)

        element = self.wait_for_clickable(
            locator,
            timeout=timeout,
        )

        self.driver.execute_script(
            "mobile: clickGesture",
            {
                "elementId": element.id,
            },
        )

        self.logger.info("Clicked: %s", name)

    # ==============================
    # Container Scroll Gesture
    # ==============================

    @report_step("Scroll container")
    def scroll_container(self, container_locator, direction="down", percent=0.60):

        container = self.find_element(container_locator)

        return self.driver.execute_script(
            "mobile: scrollGesture",
            {"elementId": container.id, "direction": direction, "percent": percent},
        )

    # ==============================
    # Common Scroll and Click
    # ==============================

    @report_step("Scroll and click")
    def scroll_and_click(
        self,
        locator,
        name=None,
        max_scrolls=12,
        container_locator=None,
        direction="down",
        percent=0.60,
        native_click=True,
        stop_at_end=False,
        check_all_elements=False,
        final_check_bounds=True,
    ):

        if container_locator is None:
            container_locator = self.QUESTION_LIST

        if name is None:
            name = str(locator)

        self.logger.debug(f"Finding: {name}")

        def try_click(check_bounds=True):

            try:
                if check_all_elements:
                    elements = self.driver.find_elements(*locator)

                else:
                    elements = [self.wait_for_clickable(locator, timeout=3)]

                for element in elements:
                    try:
                        if not element.is_displayed():
                            continue

                        if not element.is_enabled():
                            continue

                        if check_bounds:
                            container = self.find_element(container_locator)

                            area = container.rect
                            rect = element.rect

                            center_y = rect["y"] + rect["height"] / 2

                            if not (area["y"] <= center_y < area["y"] + area["height"]):
                                continue

                        if native_click:
                            self.driver.execute_script(
                                "mobile: clickGesture", {"elementId": element.id}
                            )

                        else:
                            element.click()

                        self.logger.info(f"Selected: {name}")

                        return True

                    except StaleElementReferenceException:
                        continue

            except (TimeoutException, StaleElementReferenceException):
                pass

            return False

        for attempt in range(max_scrolls + 1):
            if try_click():
                return

            if attempt == max_scrolls:
                break

            can_scroll_more = self.scroll_container(
                container_locator, direction=direction, percent=percent
            )

            if stop_at_end and can_scroll_more is False:
                if try_click(check_bounds=final_check_bounds):
                    return

                break

        raise AssertionError(f"Unable to locate and click: {name}. Locator: {locator}")

    # ==============================
    # Common Wait Builder
    # ==============================

    def get_wait(self, timeout=None, poll_frequency=0.5):

        if timeout is None:
            timeout = config.get_int("timeouts", "explicit_wait")

        return WebDriverWait(
            self.driver,
            timeout,
            poll_frequency=poll_frequency,
            ignored_exceptions=(StaleElementReferenceException,),
        )

    @report_step("Wait for presence")
    def wait_for_presence(self, locator, timeout=None):

        return wait_with_recommendation(
            self.get_wait(timeout),
            EC.presence_of_element_located(locator),
            self.driver,
            locator,
            self.logger,
        )

    @report_step("Wait for visibility")
    def wait_for_visibility(self, locator, timeout=None):

        return wait_with_recommendation(
            self.get_wait(timeout),
            EC.visibility_of_element_located(locator),
            self.driver,
            locator,
            self.logger,
        )

    @report_step("Wait for all elements")
    def wait_for_all_elements(self, locator, timeout=None):

        return self.get_wait(timeout).until(EC.presence_of_all_elements_located(locator))

    @report_step("Wait for text")
    def wait_for_text(self, locator, expected_text, timeout=None):

        return self.get_wait(timeout).until(
            EC.text_to_be_present_in_element(locator, expected_text)
        )

    @report_step("Wait for attribute")
    def wait_for_attribute(self, locator, attribute, expected_value, timeout=None):

        def attribute_matches(driver):

            element = driver.find_element(*locator)

            return element.get_attribute(attribute) == expected_value

        return self.get_wait(timeout).until(attribute_matches)

    @report_step("Wait for staleness")
    def wait_for_staleness(self, element, timeout=None):

        return self.get_wait(timeout).until(EC.staleness_of(element))

    @report_step("Wait for activity")
    def wait_for_activity(self, activity_name, timeout=None):

        return self.get_wait(timeout).until(lambda driver: driver.current_activity == activity_name)

    # ==============================
    # Common Page Validation
    # ==============================

    def validate_page(self, page_name, *locators):

        if not locators:
            raise ValueError("At least one page locator is required")

        self.logger.info(
            "Validating page: %s",
            page_name,
        )

        results = []

        for locator in locators:
            displayed = self.is_displayed(locator)

            self.logger.debug(
                "Locator: %s | Displayed: %s",
                locator,
                displayed,
            )

            results.append(displayed)

        if all(results):
            self.logger.info(
                "%s displayed successfully",
                page_name,
            )

            return True

        self.logger.warning(
            "%s validation failed",
            page_name,
        )

        return False

    # ==============================
    # Element Visibility Assertion
    # ==============================

    @report_step("Assert element visible")
    def assert_element_visible(self, locator, name, timeout=None):

        try:
            self.wait_for_visibility(locator, timeout=timeout)

        except TimeoutException as error:
            raise AssertionError(f"{name} is not visible. Locator: {locator}") from error

    # ==============================
    # Element Invisibility Assertion
    # ==============================

    @report_step("Assert element not visible")
    def assert_element_not_visible(self, locator, name, timeout=None):

        try:
            self.wait_for_invisibility(locator, timeout=timeout)

        except TimeoutException as error:
            raise AssertionError(f"{name} is still visible") from error

    # ==============================
    # Exact Text Assertion
    # ==============================

    @report_step("Assert text equals")
    def assert_text_equals(self, locator, expected_text, timeout=None):

        element = self.wait_for_visibility(locator, timeout=timeout)

        actual_text = element.text

        assert actual_text == expected_text, f"Expected: {expected_text}, Actual: {actual_text}"

    # ==============================
    # Partial Text Assertion
    # ==============================

    @report_step("Assert text contains")
    def assert_text_contains(self, locator, expected_text, timeout=None):

        try:
            self.wait_for_text(locator, expected_text, timeout=timeout)

        except TimeoutException as error:
            raise AssertionError(f"Expected text not found: {expected_text}") from error

    # ==============================
    # Element Enabled Assertion
    # ==============================

    @report_step("Assert element enabled")
    def assert_element_enabled(self, locator, name, timeout=None):

        try:
            self.wait_for_clickable(locator, timeout=timeout)

        except TimeoutException as error:
            raise AssertionError(f"{name} is not visible or enabled") from error

    # ==============================
    # Element Attribute Assertion
    # ==============================

    @report_step("Assert element attribute")
    def assert_element_attribute(self, locator, attribute, expected_value, timeout=None):

        try:
            self.wait_for_attribute(locator, attribute, expected_value, timeout=timeout)

        except TimeoutException as error:
            raise AssertionError(
                f"Attribute validation failed. Attribute: {attribute}, Expected: {expected_value}"
            ) from error

    @report_step("Tap")
    def tap(self, locator, timeout=None):

        element = self.wait_for_clickable(
            locator,
            timeout=timeout,
        )

        self.execute_gesture(
            command="mobile: clickGesture",
            parameters={
                "elementId": element.id,
            },
            operation="Native element tap",
            locator=locator,
        )

    @report_step("Tap coordinates")
    def tap_coordinates(self, x, y):

        size = self.driver.get_window_size()

        if not (0 <= x < size["width"] and 0 <= y < size["height"]):
            raise ValueError(f"Invalid tap coordinates: ({x}, {y})")

        self.driver.execute_script("mobile: clickGesture", {"x": x, "y": y})

    def tap_by_percentage(self, x_percent, y_percent):

        if not (0 <= x_percent < 1 and 0 <= y_percent < 1):
            raise ValueError("Percentage values must be between 0 and 1, excluding 1")

        size = self.driver.get_window_size()

        x = int(size["width"] * x_percent)
        y = int(size["height"] * y_percent)

        self.tap_coordinates(x, y)

    @report_step("Double tap")
    def double_tap(self, locator, timeout=None):

        element = self.wait_for_clickable(locator, timeout=timeout)

        self.driver.execute_script("mobile: doubleClickGesture", {"elementId": element.id})

    @report_step("Double tap coordinates")
    def double_tap_coordinates(self, x, y):

        size = self.driver.get_window_size()

        if not (0 <= x < size["width"] and 0 <= y < size["height"]):
            raise ValueError(f"Invalid double tap coordinates: ({x}, {y})")

        self.driver.execute_script("mobile: doubleClickGesture", {"x": x, "y": y})

    @report_step("Long press")
    def long_press(self, locator, duration=1000, timeout=None):

        if duration <= 0:
            raise ValueError("Long press duration must be greater than zero")

        element = self.wait_for_visibility(locator, timeout=timeout)

        self.driver.execute_script(
            "mobile: longClickGesture", {"elementId": element.id, "duration": duration}
        )

    @report_step("Long press coordinates")
    def long_press_coordinates(self, x, y, duration=1000):

        size = self.driver.get_window_size()

        if not (0 <= x < size["width"] and 0 <= y < size["height"]):
            raise ValueError(f"Invalid long press coordinates: ({x}, {y})")

        if duration <= 0:
            raise ValueError("Long press duration must be greater than zero")

        self.driver.execute_script(
            "mobile: longClickGesture", {"x": x, "y": y, "duration": duration}
        )

    @report_step("Swipe")
    def swipe(self, direction="up", percent=0.75, speed=None):

        direction = direction.lower()

        if direction not in ("up", "down", "left", "right"):
            raise ValueError(f"Invalid swipe direction: {direction}")

        if not 0 < percent <= 1:
            raise ValueError("Swipe percent must be between 0 and 1")

        if speed is not None and speed <= 0:
            raise ValueError("Swipe speed must be greater than zero")

        size = self.driver.get_window_size()

        gesture = {
            "left": int(size["width"] * 0.1),
            "top": int(size["height"] * 0.1),
            "width": int(size["width"] * 0.8),
            "height": int(size["height"] * 0.8),
            "direction": direction,
            "percent": percent,
        }

        if speed is not None:
            gesture["speed"] = speed

        self.driver.execute_script("mobile: swipeGesture", gesture)

    def swipe_up(self, percent=0.75):
        self.swipe(direction="up", percent=percent)

    def swipe_down(self, percent=0.75):
        self.swipe(direction="down", percent=percent)

    def swipe_left(self, percent=0.75):
        self.swipe(direction="left", percent=percent)

    def swipe_right(self, percent=0.75):
        self.swipe(direction="right", percent=percent)

    @report_step("Swipe element")
    def swipe_element(self, locator, direction="left", percent=0.75, timeout=None):

        direction = direction.lower()

        if direction not in ("up", "down", "left", "right"):
            raise ValueError(f"Invalid swipe direction: {direction}")

        if not 0 < percent <= 1:
            raise ValueError("Swipe percent must be between 0 and 1")

        element = self.wait_for_visibility(locator, timeout=timeout)

        self.driver.execute_script(
            "mobile: swipeGesture",
            {
                "elementId": element.id,
                "direction": direction,
                "percent": percent,
            },
        )

    def scroll_left(self, percent=0.60):
        return self.scroll(direction="left", percent=percent)

    def scroll_right(self, percent=0.60):
        return self.scroll(direction="right", percent=percent)

    @report_step("Drag and drop")
    def drag_and_drop(self, source_locator, target_locator, timeout=None):

        source = self.wait_for_visibility(source_locator, timeout=timeout)

        target = self.wait_for_visibility(target_locator, timeout=timeout)

        target_rect = target.rect

        end_x = int(target_rect["x"] + target_rect["width"] / 2)

        end_y = int(target_rect["y"] + target_rect["height"] / 2)

        self.driver.execute_script(
            "mobile: dragGesture",
            {
                "elementId": source.id,
                "endX": end_x,
                "endY": end_y,
            },
        )

    @report_step("Drag coordinates")
    def drag_coordinates(self, start_x, start_y, end_x, end_y, speed=None):

        size = self.driver.get_window_size()

        for x, y in ((start_x, start_y), (end_x, end_y)):
            if not (0 <= x < size["width"] and 0 <= y < size["height"]):
                raise ValueError(f"Invalid drag coordinates: ({x}, {y})")

        gesture = {
            "startX": start_x,
            "startY": start_y,
            "endX": end_x,
            "endY": end_y,
        }

        if speed is not None:
            if speed <= 0:
                raise ValueError("Drag speed must be greater than zero")

            gesture["speed"] = speed

        self.driver.execute_script("mobile: dragGesture", gesture)

    @report_step("Pinch")
    def pinch(self, direction="out", percent=0.75, locator=None, timeout=None):

        direction = direction.lower()

        if direction not in ("in", "out"):
            raise ValueError(f"Invalid pinch direction: {direction}")

        if not 0 < percent <= 1:
            raise ValueError("Pinch percent must be greater than 0 and less than or equal to 1")

        gesture = {"percent": percent}

        if locator is not None:
            element = self.wait_for_visibility(locator, timeout=timeout)

            gesture["elementId"] = element.id

        else:
            size = self.driver.get_window_size()

            gesture.update(
                {
                    "left": int(size["width"] * 0.1),
                    "top": int(size["height"] * 0.1),
                    "width": int(size["width"] * 0.8),
                    "height": int(size["height"] * 0.8),
                }
            )

        command = "mobile: pinchOpenGesture" if direction == "out" else "mobile: pinchCloseGesture"

        self.driver.execute_script(command, gesture)

    def zoom_in(self, locator=None, percent=0.75, timeout=None):

        self.pinch(direction="out", percent=percent, locator=locator, timeout=timeout)

    def zoom_out(self, locator=None, percent=0.75, timeout=None):

        self.pinch(direction="in", percent=percent, locator=locator, timeout=timeout)

    def get_screen_size(self):

        return self.driver.get_window_size()

    def get_screen_width(self):

        return self.get_screen_size()["width"]

    def get_screen_height(self):

        return self.get_screen_size()["height"]

    def get_screen_center(self):

        size = self.get_screen_size()

        return (size["width"] // 2, size["height"] // 2)

    def get_relative_coordinates(self, x_percent, y_percent):

        if not (0 <= x_percent < 1 and 0 <= y_percent < 1):
            raise ValueError("Coordinate percentages must be between 0 and 1, excluding 1")

        size = self.get_screen_size()

        return (int(size["width"] * x_percent), int(size["height"] * y_percent))

    def get_element_center(self, locator, timeout=None):

        element = self.wait_for_visibility(locator, timeout=timeout)

        rect = element.rect

        return (int(rect["x"] + rect["width"] / 2), int(rect["y"] + rect["height"] / 2))

    @report_step("Press android key")
    def press_android_key(self, keycode):

        self.driver.press_keycode(keycode)

    def press_home(self):

        self.press_android_key(3)

    def press_back(self):

        self.go_back()

    def press_recent_apps(self):

        self.press_android_key(187)

    def press_enter(self):

        self.press_android_key(66)

    def press_delete(self):

        self.press_android_key(67)

    def press_volume_up(self):

        self.press_android_key(24)

    def press_volume_down(self):

        self.press_android_key(25)

    @report_step("Open notifications")
    def open_notifications(self):

        self.driver.open_notifications()

    def is_keyboard_visible(self):

        return self.driver.is_keyboard_shown()

    @report_step("Wait for keyboard")
    def wait_for_keyboard(self, timeout=None):

        return self.get_wait(timeout).until(lambda driver: driver.is_keyboard_shown())

    @report_step("Wait for keyboard hidden")
    def wait_for_keyboard_hidden(self, timeout=None):

        return self.get_wait(timeout).until(lambda driver: not driver.is_keyboard_shown())

    @report_step("Clear text")
    def clear_text(self, locator, timeout=None):

        element = self.wait_for_visibility(locator, timeout=timeout)

        element.clear()

    @report_step("Append text")
    def append_text(self, locator, text, timeout=None):

        element = self.wait_for_visibility(locator, timeout=timeout)

        element.send_keys(text)

    @report_step("Type and submit")
    def type_and_submit(self, locator, text):

        self.send_keys(locator, text)

        self.press_enter()

    def execute_action(
        self,
        action,
        operation,
        locator=None,
        is_gesture=False,
    ):

        try:
            return action()

        except WebDriverException as error:
            ExceptionHandler.handle(
                error=error,
                operation=operation,
                locator=locator,
                is_gesture=is_gesture,
            )

    def execute_gesture(
        self,
        command,
        parameters,
        operation=None,
        locator=None,
    ):

        return self.execute_action(
            action=lambda: self.driver.execute_script(
                command,
                parameters,
            ),
            operation=operation or command,
            locator=locator,
            is_gesture=True,
        )
