from appium.webdriver.common.appiumby import AppiumBy

from pages.base_page import BasePage
from utils.artifact_manager import ArtifactManager


class ACConditionPage(BasePage):
    # ==============================
    # Page Validation Locators
    # ==============================

    DEVICE_DETAILS = (AppiumBy.ANDROID_UIAUTOMATOR, 'new UiSelector().text("Device Details")')

    QUESTION_LIST = (
        AppiumBy.ANDROID_UIAUTOMATOR,
        'new UiSelector().resourceId("cal-question-list").scrollable(true)',
    )

    AC_AGE_PAGE = (
        AppiumBy.ANDROID_UIAUTOMATOR,
        'new UiSelector().text("How old is your air conditioner?")',
    )

    # ==============================
    # Question 1: Switch On AC
    # ==============================

    SWITCH_ON_YES = (
        AppiumBy.ANDROID_UIAUTOMATOR,
        'new UiSelector().resourceId("workingNonworking-Yes")',
    )

    # ==============================
    # Question 2: AC Capacity
    # ==============================

    CAPACITY_2_TON = (AppiumBy.ACCESSIBILITY_ID, "2 Ton")

    # ==============================
    # Question 3: Energy Rating
    # ==============================

    ENERGY_RATING_5_STAR = (AppiumBy.ACCESSIBILITY_ID, "5 Star")

    # ==============================
    # Question 4: Physical Defects
    # ==============================

    NO_PHYSICAL_DEFECTS = (
        AppiumBy.ANDROID_UIAUTOMATOR,
        'new UiSelector().resourceId("physicalCondition-No")',
    )

    # ==============================
    # Question 5: Functional Issues
    # ==============================

    NO_FUNCTIONAL_ISSUES = (
        AppiumBy.ANDROID_UIAUTOMATOR,
        'new UiSelector().resourceId("functionalProblems-No")',
    )

    # ==============================
    # Question 6: Cooling Function
    # ==============================

    COOLING_NORMAL = (AppiumBy.ACCESSIBILITY_ID, "Cooling normal")

    # ==============================
    # Continue Button
    # ==============================

    CONTINUE_BUTTON = (AppiumBy.ACCESSIBILITY_ID, "Continue")

    # ==============================
    # AC Age
    # ==============================

    AGE_BETWEEN_1_AND_3_YEARS = (AppiumBy.ACCESSIBILITY_ID, "Between 1 & 3 years")

    # ==============================
    # Page Validation Methods
    # ==============================

    def is_device_details_displayed(self):

        return self.is_displayed(self.DEVICE_DETAILS)

    def is_ac_age_page_displayed(self):

        return self.is_displayed(self.AC_AGE_PAGE)

    # ==============================
    # Failure Diagnostics
    # ==============================

    def capture_failure(self):

        return ArtifactManager.capture_failure(self.driver, self.__class__.__name__, phase="page")

    # ==============================
    # Device Details Questions
    # ==============================

    def select_switch_on_yes(self):

        self.scroll_and_click(self.SWITCH_ON_YES, "AC Switches On: Yes")

    def select_ac_capacity(self):

        self.scroll_and_click(self.CAPACITY_2_TON, "AC Capacity: 2 Ton")

    def select_energy_rating(self):

        self.scroll_and_click(self.ENERGY_RATING_5_STAR, "Energy Rating: 5 Star")

    def select_physical_defects(self):

        self.scroll_and_click(self.NO_PHYSICAL_DEFECTS, "Physical Defects: No")

    def select_functional_issues(self):

        self.scroll_and_click(self.NO_FUNCTIONAL_ISSUES, "Functional Issues: No")

    def select_cooling_condition(self):

        self.scroll_and_click(self.COOLING_NORMAL, "Cooling normal")

    # ==============================
    # Complete Device Details
    # ==============================

    def complete_device_details(self):

        self.select_switch_on_yes()

        self.select_ac_capacity()

        self.select_energy_rating()

        self.select_physical_defects()

        self.select_functional_issues()

        self.select_cooling_condition()

        self.logger.info("All six Device Details questions completed")

    # ==============================
    # Continue
    # ==============================

    def click_continue(self):

        self.click_option(self.CONTINUE_BUTTON, "Continue")

    # ==============================
    # AC Age Selection
    # ==============================

    def select_ac_age(self):

        self.click_option(self.AGE_BETWEEN_1_AND_3_YEARS, "AC Age: Between 1 & 3 years")
