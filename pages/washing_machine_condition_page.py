from appium.webdriver.common.appiumby import AppiumBy

from pages.base_page import BasePage
from utils.artifact_manager import ArtifactManager


class WashingMachineConditionPage(BasePage):
    # ==============================
    # Page Validation
    # ==============================

    DEVICE_DETAILS = (AppiumBy.ANDROID_UIAUTOMATOR, 'new UiSelector().text("Device Details")')

    QUESTION_LIST = (
        AppiumBy.ANDROID_UIAUTOMATOR,
        'new UiSelector().resourceId("cal-question-list")',
    )

    AGE_PAGE = (
        AppiumBy.ANDROID_UIAUTOMATOR,
        'new UiSelector().text("How old is your washing machine?")',
    )

    # ==============================
    # Question 1: Machine Turned On
    # ==============================

    MACHINE_SWITCH_ON_YES = (
        AppiumBy.ANDROID_UIAUTOMATOR,
        'new UiSelector().resourceId("workingNonworking-Yes")',
    )

    # ==============================
    # Question 2: Machine Type
    # ==============================

    FULLY_AUTOMATIC_FRONT_LOAD = (AppiumBy.ACCESSIBILITY_ID, "Fully Automatic Front Load")

    # ==============================
    # Question 3: Draining Water
    # ==============================

    DRAINING_WATER_YES = (
        AppiumBy.ANDROID_UIAUTOMATOR,
        'new UiSelector().resourceId("drainingWater-Yes")',
    )

    # ==============================
    # Question 4: Drum Noise
    # ==============================

    NO_DRUM_NOISE = (AppiumBy.ACCESSIBILITY_ID, "No, it is noise-free")

    # ==============================
    # Question 5: Water Leakage
    # ==============================

    NO_WATER_LEAKAGE = (
        AppiumBy.ANDROID_UIAUTOMATOR,
        'new UiSelector().resourceId("waterLeaking-No")',
    )

    # ==============================
    # Question 6: Spin and Wash
    # ==============================

    NO_SPIN_WASH_PROBLEMS = (
        AppiumBy.ANDROID_UIAUTOMATOR,
        'new UiSelector().resourceId("spineWash-No")',
    )

    # ==============================
    # Question 7: Rust Issues
    # ==============================

    NO_RUST_ISSUES = (AppiumBy.ACCESSIBILITY_ID, "No, there are no such issues")

    # ==============================
    # Continue
    # ==============================

    CONTINUE_BUTTON = (AppiumBy.ACCESSIBILITY_ID, "Continue")

    # ==============================
    # Page Validations
    # ==============================

    def is_device_details_displayed(self):

        return self.is_displayed(self.DEVICE_DETAILS)

    def is_age_page_displayed(self):

        return self.is_displayed(self.AGE_PAGE)

    # ==============================
    # Failure Diagnostics
    # ==============================

    def capture_failure(self):

        return ArtifactManager.capture_failure(self.driver, self.__class__.__name__, phase="page")

    # ==============================
    # Direct Click
    # ==============================

    def click_option(self, locator, name):

        self.logger.debug(f"Finding: {name}")

        element = self.wait_for_clickable(locator, timeout=15)

        self.driver.execute_script("mobile: clickGesture", {"elementId": element.id})

        self.logger.info(f"Selected: {name}")

    # ==============================
    # Device Details Questions
    # ==============================

    def select_machine_switch_on(self):

        self.scroll_and_click(self.MACHINE_SWITCH_ON_YES, "Washing Machine Turned On: Yes")

    def select_machine_type(self):

        self.scroll_and_click(self.FULLY_AUTOMATIC_FRONT_LOAD, "Fully Automatic Front Load")

    def select_draining_water(self):

        self.scroll_and_click(self.DRAINING_WATER_YES, "Draining Water Properly: Yes")

    def select_drum_noise(self):

        self.scroll_and_click(self.NO_DRUM_NOISE, "No, it is noise-free")

    def select_water_leakage(self):

        self.scroll_and_click(self.NO_WATER_LEAKAGE, "Water Leakage: No")

    def select_spin_wash_condition(self):

        self.scroll_and_click(self.NO_SPIN_WASH_PROBLEMS, "Spin and Wash Problems: No")

    def select_rust_condition(self):

        self.scroll_and_click(self.NO_RUST_ISSUES, "No, there are no such issues")

    # ==============================
    # Complete All Device Details
    # ==============================

    def complete_device_details(self):

        self.select_machine_switch_on()

        self.select_machine_type()

        self.select_draining_water()

        self.select_drum_noise()

        self.select_water_leakage()

        self.select_spin_wash_condition()

        self.select_rust_condition()

        self.logger.info("All seven Device Details questions completed")

    # ==============================
    # Continue
    # ==============================

    def click_continue(self):

        self.click_option(self.CONTINUE_BUTTON, "Continue")

    # ==============================
    # Washing Machine Age
    # ==============================

    def select_machine_age(self, age):

        locator = (AppiumBy.ACCESSIBILITY_ID, age)

        self.click_option(locator, f"Washing Machine Age: {age}")
