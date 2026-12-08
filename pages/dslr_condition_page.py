from appium.webdriver.common.appiumby import AppiumBy
from selenium.common.exceptions import TimeoutException

from pages.base_page import BasePage
from utils.artifact_manager import ArtifactManager


class DSLRConditionPage(BasePage):
    # ==============================
    # Page Validation
    # ==============================

    DEVICE_DETAILS = (AppiumBy.ANDROID_UIAUTOMATOR, 'new UiSelector().text("Device Details")')

    QUESTION_LIST = (
        AppiumBy.ANDROID_UIAUTOMATOR,
        'new UiSelector().resourceId("cal-question-list")',
    )

    # ==============================
    # Question 1
    # Does the Camera switch on?
    # ==============================

    CAMERA_SWITCH_ON_YES = (
        AppiumBy.XPATH,
        '//*[@resource-id="workingNonWorking-Yes"]/parent::*[@clickable="true"]',
    )

    # ==============================
    # Question 2
    # Are there any functional issues?
    # ==============================

    FUNCTIONAL_ISSUES_YES = (
        AppiumBy.XPATH,
        '//*[@resource-id="functionalProblems-Yes"]/parent::*[@clickable="true"]',
    )

    # ==============================
    # Question 3
    # Are there any body defects?
    # ==============================

    PHYSICAL_DAMAGE_YES = (
        AppiumBy.XPATH,
        '//*[@resource-id="physicalDamage-Yes"]/parent::*[@clickable="true"]',
    )

    # ==============================
    # Question 4
    # Do you have any additional lens?
    # ==============================

    ADDITIONAL_LENS_YES = (
        AppiumBy.ANDROID_UIAUTOMATOR,
        'new UiSelector().resourceId("additionLens-Yes")',
    )

    # ==============================
    # Continue Button
    # ==============================

    CONTINUE_BUTTON = (AppiumBy.ACCESSIBILITY_ID, "Continue")

    # ==============================
    # Page Validation
    # ==============================

    def is_device_details_displayed(self):

        return self.is_displayed(self.DEVICE_DETAILS)

    # ==============================
    # Failure Diagnostics
    # ==============================

    def capture_failure(self):

        return ArtifactManager.capture_failure(self.driver, self.__class__.__name__, phase="page")

    # ==============================
    # Scroll and Click
    # ==============================

    def scroll_and_click(self, locator, name, max_scrolls=12):

        try:
            return super().scroll_and_click(
                locator=locator, name=name, max_scrolls=max_scrolls, percent=0.60, native_click=True
            )

        except AssertionError:
            self.capture_failure()

            raise

    # ==============================
    # Device Details Questions
    # ==============================

    def select_camera_switch_on(self):

        self.scroll_and_click(self.CAMERA_SWITCH_ON_YES, "Camera switches on: Yes")

    def select_functional_issues(self):

        self.scroll_and_click(self.FUNCTIONAL_ISSUES_YES, "Functional issues: Yes")

    def select_physical_damage(self):

        self.scroll_and_click(self.PHYSICAL_DAMAGE_YES, "Physical damage: Yes")

    def select_additional_lens(self):

        self.scroll_and_click(self.ADDITIONAL_LENS_YES, "Additional lens available: Yes")

    # ==============================
    # Complete All Device Details
    # ==============================

    def complete_device_details(self):

        self.select_camera_switch_on()

        self.select_functional_issues()

        self.select_physical_damage()

        self.select_additional_lens()

        self.logger.info("All four Device Details questions completed")

    # ==============================
    # Continue
    # ==============================

    def click_continue(self):

        try:
            element = self.wait_for_clickable(self.CONTINUE_BUTTON, timeout=15)

            self.driver.execute_script("mobile: clickGesture", {"elementId": element.id})

            self.logger.info("Continue clicked successfully")

        except TimeoutException as error:
            self.capture_failure()

            raise AssertionError("Unable to click Continue") from error
