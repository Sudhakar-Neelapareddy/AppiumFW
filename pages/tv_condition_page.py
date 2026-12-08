from appium.webdriver.common.appiumby import AppiumBy
from selenium.common.exceptions import TimeoutException

from pages.base_page import BasePage
from utils.artifact_manager import ArtifactManager


class TVConditionPage(BasePage):
    # ==============================
    # Page Validation Locators
    # ==============================

    QUESTION_LIST = (
        AppiumBy.ANDROID_UIAUTOMATOR,
        'new UiSelector().resourceId("cal-question-list")',
    )

    DEVICE_DETAILS = (
        AppiumBy.ANDROID_UIAUTOMATOR,
        'new UiSelector().text("Does the Television switch on?")',
    )

    FUNCTIONAL_CONDITION = (
        AppiumBy.ANDROID_UIAUTOMATOR,
        'new UiSelector().text("Functional Condition")',
    )

    ACCESSORIES_PAGE = (
        AppiumBy.ANDROID_UIAUTOMATOR,
        'new UiSelector().text("Do you have the following?")',
    )

    AGE_PAGE = (
        AppiumBy.ANDROID_UIAUTOMATOR,
        'new UiSelector().text("What is your Television age?")',
    )

    # ==============================
    # Television Working Condition
    # ==============================

    SWITCH_ON_YES = (AppiumBy.ACCESSIBILITY_ID, "Yes")

    SWITCH_ON_NO = (AppiumBy.ACCESSIBILITY_ID, "No")

    # ==============================
    # Display Type
    # ==============================

    DISPLAY_OLED = (AppiumBy.ACCESSIBILITY_ID, "OLED")

    # ==============================
    # Smart Television
    # ==============================

    SMART_TV_ANDROID = (AppiumBy.ACCESSIBILITY_ID, "Yes-Android ")

    # ==============================
    # Television Resolution
    # ==============================

    ULTRA_HD_8K = (AppiumBy.ACCESSIBILITY_ID, "Ultra HD 8K")

    # ==============================
    # Screen Condition
    # ==============================

    SCREEN_FLAWLESS = (
        AppiumBy.XPATH,
        '//*[@resource-id="screenCondition-Flawless"]/parent::*[@clickable="true"]',
    )

    # ==============================
    # Physical Condition
    # ==============================

    PHYSICAL_FLAWLESS = (
        AppiumBy.XPATH,
        '//*[@resource-id="physicalCondition-Flawless"]/parent::*[@clickable="true"]',
    )

    # ==============================
    # Accessories
    # ==============================

    ORIGINAL_REMOTE = (AppiumBy.ACCESSIBILITY_ID, "Original Remote")

    POWER_CABLE = (AppiumBy.ACCESSIBILITY_ID, "Power Cable/Cord(s)")

    DEFAULT_STAND = (AppiumBy.ACCESSIBILITY_ID, "Default Stand")

    ORIGINAL_BOX = (AppiumBy.ACCESSIBILITY_ID, "Box (With Same Serial No)")

    VALID_BILL = (AppiumBy.ACCESSIBILITY_ID, "Bill (With Same Serial No)")

    # ==============================
    # Continue Button
    # ==============================

    CONTINUE_BUTTON = (AppiumBy.ACCESSIBILITY_ID, "Continue")

    # ==============================
    # Page Validations
    # ==============================

    def is_device_details_displayed(self):

        return self.is_displayed(self.DEVICE_DETAILS)

    def is_functional_condition_displayed(self):

        return self.is_displayed(self.FUNCTIONAL_CONDITION)

    def is_accessories_page_displayed(self):

        return self.is_displayed(self.ACCESSORIES_PAGE)

    def is_age_page_displayed(self):

        return self.is_displayed(self.AGE_PAGE)

    # ==============================
    # Failure Diagnostics
    # ==============================

    def capture_failure(self):

        return ArtifactManager.capture_failure(self.driver, self.__class__.__name__, phase="page")

    # ==============================
    # Direct Click Action
    # ==============================

    def click_option(self, locator, name):

        self.logger.debug(f"Finding: {name}")

        try:
            element = self.wait_for_clickable(locator, timeout=15)

            self.driver.execute_script("mobile: clickGesture", {"elementId": element.id})

            self.logger.info(f"Selected: {name}")

        except TimeoutException as error:
            self.capture_failure()

            raise AssertionError(f"Unable to locate: {name}. Locator: {locator}") from error

    # ==============================
    # Scroll and Click
    # ==============================

    def scroll_and_click(self, locator, name, max_scrolls=10):

        try:
            return super().scroll_and_click(
                locator=locator,
                name=name,
                max_scrolls=max_scrolls,
                percent=0.60,
                native_click=True,
                stop_at_end=True,
            )

        except AssertionError:
            self.capture_failure()

            raise

    # ==============================
    # Television Device Details
    # ==============================

    def select_switch_on(self, answer="Yes"):

        if answer == "Yes":
            locator = self.SWITCH_ON_YES

        elif answer == "No":
            locator = self.SWITCH_ON_NO

        else:
            raise ValueError("Answer must be Yes or No")

        self.scroll_and_click(locator, f"Television switches on: {answer}")

    def select_display_type(self):

        self.scroll_and_click(self.DISPLAY_OLED, "Display Type: OLED")

    def select_smart_television(self):

        self.scroll_and_click(self.SMART_TV_ANDROID, "Smart Television: Yes-Android")

    def select_resolution(self):

        self.scroll_and_click(self.ULTRA_HD_8K, "Resolution: Ultra HD 8K")

    def select_screen_condition(self):

        self.scroll_and_click(self.SCREEN_FLAWLESS, "Screen Condition: Flawless")

    def select_physical_condition(self):

        self.scroll_and_click(self.PHYSICAL_FLAWLESS, "Physical Condition: Flawless")

    # ==============================
    # Complete Device Details
    # ==============================

    def complete_device_details(self):

        self.select_switch_on("Yes")

        self.select_display_type()

        self.select_smart_television()

        self.select_resolution()

        self.select_screen_condition()

        self.select_physical_condition()

        self.logger.info("All Television Device Details completed")

    # ==============================
    # Functional Condition
    # ==============================

    def skip_functional_condition(self):

        self.logger.info("Skipping functional problems")

        self.click_continue()

    # ==============================
    # Accessories Selection
    # ==============================

    def select_accessories(
        self, remote=True, power_cable=True, default_stand=True, original_box=True, valid_bill=True
    ):

        accessories = [
            (remote, self.ORIGINAL_REMOTE, "Original Remote"),
            (power_cable, self.POWER_CABLE, "Power Cable/Cord(s)"),
            (default_stand, self.DEFAULT_STAND, "Default Stand"),
            (original_box, self.ORIGINAL_BOX, "Box (With Same Serial No)"),
            (valid_bill, self.VALID_BILL, "Bill (With Same Serial No)"),
        ]

        for required, locator, name in accessories:
            if required:
                self.scroll_and_click(locator, name)

        self.logger.info("All Television accessories selected")

    # ==============================
    # Television Age
    # ==============================

    def select_television_age(self, age):

        locator = (AppiumBy.ACCESSIBILITY_ID, age)

        self.click_option(locator, f"Television Age: {age}")

    # ==============================
    # Continue
    # ==============================

    def click_continue(self):

        self.click_option(self.CONTINUE_BUTTON, "Continue")
