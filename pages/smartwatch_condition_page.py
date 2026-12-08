from appium.webdriver.common.appiumby import AppiumBy
from selenium.common.exceptions import TimeoutException

from pages.base_page import BasePage
from utils.artifact_manager import ArtifactManager


class SmartwatchConditionPage(BasePage):
    # ==============================
    # Page Validation Locators
    # ==============================

    DEVICE_DETAILS = (
        AppiumBy.ANDROID_UIAUTOMATOR,
        'new UiSelector().text("Does the watch Switch On ?")',
    )

    FUNCTIONAL_PROBLEMS = (
        AppiumBy.ANDROID_UIAUTOMATOR,
        'new UiSelector().text("Functional or Physical Problems")',
    )

    SCREEN_CONDITION = (AppiumBy.ANDROID_UIAUTOMATOR, 'new UiSelector().text("Screen Condition")')

    PHYSICAL_CONDITION = (
        AppiumBy.ANDROID_UIAUTOMATOR,
        'new UiSelector().text("Physical Condition")',
    )

    ACCESSORIES_PAGE = (
        AppiumBy.ANDROID_UIAUTOMATOR,
        'new UiSelector().text("Do you have the following?")',
    )

    AGE_PAGE = (
        AppiumBy.ANDROID_UIAUTOMATOR,
        'new UiSelector().text("What is your Smartwatch age?")',
    )

    # ==============================
    # Device Details
    # ==============================

    SWITCH_ON_YES = (AppiumBy.ACCESSIBILITY_ID, "Yes")

    SWITCH_ON_NO = (AppiumBy.ACCESSIBILITY_ID, "No")

    # ==============================
    # Screen Condition
    # ==============================

    SCREEN_FLAWLESS = (
        AppiumBy.XPATH,
        '//*[@resource-id="screenCondition-6098"]/ancestor::*[@clickable="true"][1]',
    )

    # ==============================
    # Physical Condition
    # ==============================

    PHYSICAL_FLAWLESS = (
        AppiumBy.XPATH,
        '//*[@resource-id="physicalCondition-3856"]/ancestor::*[@clickable="true"][1]',
    )

    # ==============================
    # Accessories
    # ==============================

    CHARGER = (AppiumBy.ACCESSIBILITY_ID, "Charger available")

    STRAP = (AppiumBy.ACCESSIBILITY_ID, "Strap Available")

    BOX = (AppiumBy.ACCESSIBILITY_ID, "Box available")

    GST_BILL = (AppiumBy.ACCESSIBILITY_ID, "Valid GST Bill Available")

    # ==============================
    # Continue
    # ==============================

    CONTINUE_BUTTON = (AppiumBy.ACCESSIBILITY_ID, "Continue")

    # ==============================
    # Page Validations
    # ==============================

    def is_device_details_displayed(self):

        return self.is_displayed(self.DEVICE_DETAILS)

    def is_functional_problems_displayed(self):

        return self.is_displayed(self.FUNCTIONAL_PROBLEMS)

    def is_screen_condition_displayed(self):

        return self.is_displayed(self.SCREEN_CONDITION)

    def is_physical_condition_displayed(self):

        return self.is_displayed(self.PHYSICAL_CONDITION)

    def is_accessories_page_displayed(self):

        return self.is_displayed(self.ACCESSORIES_PAGE)

    def is_age_page_displayed(self):

        return self.is_displayed(self.AGE_PAGE)

    # ==============================
    # Click with Failure Diagnostics
    # ==============================

    def click_option(self, locator, option_name):

        self.logger.debug(f"Finding: {option_name}")

        try:
            element = self.wait_for_clickable(locator, timeout=15)

            self.driver.execute_script("mobile: clickGesture", {"elementId": element.id})

            self.logger.info(f"Selected: {option_name}")

        except TimeoutException as error:
            ArtifactManager.capture_failure(self.driver, self.__class__.__name__, phase="page")

            raise AssertionError(f"Unable to locate: {option_name}. Locator: {locator}") from error

    # ==============================
    # Device Working Condition
    # ==============================

    def select_switch_on(self, answer="Yes"):

        if answer == "Yes":
            self.click_option(self.SWITCH_ON_YES, "Watch switches on: Yes")

        elif answer == "No":
            self.click_option(self.SWITCH_ON_NO, "Watch switches on: No")

        else:
            raise ValueError("Answer must be Yes or No")

    # ==============================
    # Functional Problems
    # ==============================

    def skip_functional_problems(self):

        self.logger.info("Skipping functional and physical problems")

        self.click_continue()

    # ==============================
    # Screen Condition
    # ==============================

    def select_screen_flawless(self):

        self.click_option(self.SCREEN_FLAWLESS, "Screen Condition: Flawless")

    # ==============================
    # Physical Condition
    # ==============================

    def select_physical_flawless(self):

        self.click_option(self.PHYSICAL_FLAWLESS, "Physical Condition: Flawless")

    # ==============================
    # Accessories
    # ==============================

    def select_accessories(self, charger=True, strap=True, box=True, gst_bill=True):

        accessories = [
            (charger, self.CHARGER, "Charger available"),
            (strap, self.STRAP, "Strap Available"),
            (box, self.BOX, "Box available"),
            (gst_bill, self.GST_BILL, "Valid GST Bill Available"),
        ]

        for required, locator, name in accessories:
            if required:
                self.click_option(locator, name)

        self.logger.info("All required accessories selected")

    # ==============================
    # Smartwatch Age
    # ==============================

    def select_watch_age(self, age):

        locator = (AppiumBy.ACCESSIBILITY_ID, age)

        self.click_option(locator, f"Smartwatch Age: {age}")

    # ==============================
    # Continue
    # ==============================

    def click_continue(self):

        self.click_option(self.CONTINUE_BUTTON, "Continue")
