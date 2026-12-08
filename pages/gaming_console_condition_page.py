from appium.webdriver.common.appiumby import AppiumBy

from pages.base_page import BasePage
from utils.artifact_manager import ArtifactManager


class GamingConsoleConditionPage(BasePage):
    # ==============================
    # Page Validation Locators
    # ==============================

    DEVICE_DETAILS = (AppiumBy.ANDROID_UIAUTOMATOR, 'new UiSelector().text("Device Details")')

    QUESTION_LIST = (
        AppiumBy.ANDROID_UIAUTOMATOR,
        'new UiSelector().resourceId("cal-question-list").scrollable(true)',
    )

    SWITCH_ON_QUESTION = (
        AppiumBy.ANDROID_UIAUTOMATOR,
        'new UiSelector().text("Does the Gaming Console switch on?")',
    )

    FUNCTIONAL_CONDITION = (
        AppiumBy.ANDROID_UIAUTOMATOR,
        'new UiSelector().text("Functional Condition")',
    )

    ACCESSORIES_PAGE = (
        AppiumBy.ANDROID_UIAUTOMATOR,
        'new UiSelector().text("Do you have the following?")',
    )

    CONSOLE_AGE_PAGE = (
        AppiumBy.ANDROID_UIAUTOMATOR,
        'new UiSelector().text("What is your Gaming Consoles age?")',
    )

    GAME_CDS_PAGE = (
        AppiumBy.ANDROID_UIAUTOMATOR,
        'new UiSelector().text("How many Game CDs do you have?")',
    )

    PHYSICAL_CONDITION_PAGE = (
        AppiumBy.ANDROID_UIAUTOMATOR,
        'new UiSelector().text("Physical Condition")',
    )

    # ==============================
    # Device Details
    # ==============================

    SWITCH_ON_YES = (AppiumBy.ACCESSIBILITY_ID, "Yes")

    # ==============================
    # Accessories
    # ==============================

    ORIGINAL_CONTROLLER = (
        AppiumBy.ANDROID_UIAUTOMATOR,
        'new UiSelector().resourceId("originalController-Original Controller").clickable(true)',
    )

    ORIGINAL_ADAPTER_CHARGER = (
        AppiumBy.ANDROID_UIAUTOMATOR,
        "new UiSelector()"
        '.resourceId("originalAdapterCharger-Original Adapter/Charger")'
        ".clickable(true)",
    )

    ORIGINAL_BOX = (
        AppiumBy.ANDROID_UIAUTOMATOR,
        'new UiSelector().resourceId("box-Box").clickable(true)',
    )

    ORIGINAL_BILL = (
        AppiumBy.ANDROID_UIAUTOMATOR,
        'new UiSelector().resourceId("bill-Bill").clickable(true)',
    )

    EXTRA_CONTROLLER = (
        AppiumBy.ANDROID_UIAUTOMATOR,
        'new UiSelector().resourceId("extraController-Extra Controller").clickable(true)',
    )

    # ==============================
    # Physical Condition
    # ==============================

    FLAWLESS = (AppiumBy.ACCESSIBILITY_ID, "Flawless, •, Looks like brand new, •, No imperfections")

    # ==============================
    # Continue Button
    # ==============================

    CONTINUE_BUTTON = (AppiumBy.ACCESSIBILITY_ID, "Continue")

    # ==============================
    # Page Validation Methods
    # ==============================

    def is_device_details_displayed(self):
        return self.validate_page(
            "Gaming Console Device Details Page", self.DEVICE_DETAILS, self.SWITCH_ON_QUESTION
        )

    def is_functional_condition_displayed(self):

        return self.is_displayed(self.FUNCTIONAL_CONDITION)

    def is_accessories_page_displayed(self):

        return self.is_displayed(self.ACCESSORIES_PAGE)

    def is_console_age_page_displayed(self):

        return self.is_displayed(self.CONSOLE_AGE_PAGE)

    def is_game_cds_page_displayed(self):

        return self.is_displayed(self.GAME_CDS_PAGE)

    def is_physical_condition_displayed(self):

        return self.is_displayed(self.PHYSICAL_CONDITION_PAGE)

    # ==============================
    # Failure Diagnostics
    # ==============================

    def capture_failure(self):

        return ArtifactManager.capture_failure(self.driver, self.__class__.__name__, phase="page")

    # ==============================
    # Console Switch On
    # ==============================

    def select_switch_on_yes(self):

        self.click_option(self.SWITCH_ON_YES, "Gaming Console Switches On: Yes")

    # ==============================
    # Accessories Selection
    # ==============================

    def select_original_controller(self):

        self.scroll_and_click(self.ORIGINAL_CONTROLLER, "Original Controller")

    def select_original_adapter_charger(self):

        self.scroll_and_click(self.ORIGINAL_ADAPTER_CHARGER, "Original Adapter/Charger")

    def select_original_box(self):

        self.scroll_and_click(self.ORIGINAL_BOX, "Box")

    def select_original_bill(self):

        self.scroll_and_click(self.ORIGINAL_BILL, "Bill")

    def select_extra_controller(self):

        self.scroll_and_click(self.EXTRA_CONTROLLER, "Extra Controller")

    def select_all_accessories(self):

        self.select_original_controller()

        self.select_original_adapter_charger()

        self.select_original_box()

        self.select_original_bill()

        self.select_extra_controller()

        self.logger.info("All five accessories selected")

    # ==============================
    # Console Age
    # ==============================

    def select_console_age(self, age):

        locator = (AppiumBy.ACCESSIBILITY_ID, age)

        self.click_option(locator, f"Gaming Console Age: {age}")

    # ==============================
    # Physical Condition
    # ==============================

    def select_flawless(self):

        self.scroll_and_click(self.FLAWLESS, "Physical Condition: Flawless")

    # ==============================
    # Continue
    # ==============================

    def click_continue(self):

        self.click_option(self.CONTINUE_BUTTON, "Continue")
