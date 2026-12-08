from appium.webdriver.common.appiumby import AppiumBy
from selenium.common.exceptions import TimeoutException

from pages.base_page import BasePage
from utils.artifact_manager import ArtifactManager


class TabletConditionPage(BasePage):
    # ==============================
    # Page Locators
    # ==============================

    QUESTION_LIST = (AppiumBy.XPATH, '//*[@resource-id="cal-question-list"]')

    DEVICE_DETAILS = (AppiumBy.XPATH, '//*[@resource-id="workingNonworking-Yes"]')

    SCREEN_CONDITION = (AppiumBy.XPATH, '//*[@resource-id="touchCalibration-Yes"]')

    FUNCTIONAL_PROBLEMS = (AppiumBy.XPATH, '//*[@text="Functional or Physical Problems"]')

    BODY_CONDITION = (
        AppiumBy.XPATH,
        '//*[@resource-id="physicalConditionsScratches-No scratches"]',
    )

    ACCESSORIES_PAGE = (AppiumBy.XPATH, '//*[@text="Do you have the following?"]')

    AGE_PAGE = (AppiumBy.XPATH, '//*[@text="What is your tablet/iPad age?"]')

    CONTINUE_BUTTON = (
        AppiumBy.XPATH,
        '//*[@resource-id="cal-continue"]/parent::*[@clickable="true"]',
    )

    # ==============================
    # Device Details Questions
    # ==============================

    TABLET_SWITCH_ON = (
        AppiumBy.XPATH,
        '//*[@resource-id="workingNonworking-Yes"]/parent::*[@clickable="true"]',
    )

    VALID_BILL = (AppiumBy.XPATH, '//*[@resource-id="bill-Yes"]/parent::*[@clickable="true"]')

    TABLET_WARRANTY = (
        AppiumBy.XPATH,
        '//*[@resource-id="tabWarranty-Yes"]/parent::*[@clickable="true"]',
    )

    # ==============================
    # Screen Questions
    # ==============================

    TOUCH_SCREEN_WORKING = (
        AppiumBy.XPATH,
        '//*[@resource-id="touchCalibration-Yes"]/parent::*[@clickable="true"]',
    )

    ORIGINAL_SCREEN = (
        AppiumBy.XPATH,
        '//*[@resource-id="copyScreen-Yes"]/parent::*[@clickable="true"]',
    )

    # ==============================
    # Screen Conditions
    # ==============================

    NO_SCREEN_SCRATCHES = (
        AppiumBy.XPATH,
        '//*[@resource-id="screenPhysicalCondition-No scratches on screen" and @clickable="true"]',
    )

    NO_DISCOLORATION = (
        AppiumBy.XPATH,
        '//*[@resource-id="screenDiscoloration-No Discoloration" and @clickable="true"]',
    )

    NO_SCREEN_SPOTS = (
        AppiumBy.XPATH,
        '//*[@resource-id="screenDisplaySpot-No Spot On Screen" and @clickable="true"]',
    )

    # ==============================
    # Body Conditions
    # ==============================

    NO_BODY_SCRATCHES = (
        AppiumBy.XPATH,
        '//*[@resource-id="physicalConditionsScratches-No scratches" and @clickable="true"]',
    )

    NO_BODY_DENTS = (AppiumBy.XPATH, '//*[@resource-id="bodyDent-No dents" and @clickable="true"]')

    NO_BENT_SCREEN = (
        AppiumBy.XPATH,
        '//*[@resource-id="bentDevice-Not bent or loose screen" and @clickable="true"]',
    )

    NO_PANEL_DEFECT = (
        AppiumBy.XPATH,
        '//*[@resource-id="brokenPanel-No Defect in Panel" and @clickable="true"]',
    )

    # ==============================
    # Accessories
    # ==============================

    ORIGINAL_CHARGER = (AppiumBy.ACCESSIBILITY_ID, "Charger Available ")

    ORIGINAL_BOX = (AppiumBy.ACCESSIBILITY_ID, "Box with same IMEI")

    ORIGINAL_S_PEN = (AppiumBy.ACCESSIBILITY_ID, "Original S Pen Available")

    # ==============================
    # Page Validations
    # ==============================

    def is_device_details_displayed(self):

        return self.is_displayed(self.DEVICE_DETAILS)

    def is_screen_condition_displayed(self):

        return self.is_displayed(self.SCREEN_CONDITION)

    def is_functional_problems_displayed(self):

        return self.is_displayed(self.FUNCTIONAL_PROBLEMS)

    def is_body_condition_displayed(self):

        return self.is_displayed(self.BODY_CONDITION)

    def is_accessories_page_displayed(self):

        return self.is_displayed(self.ACCESSORIES_PAGE)

    def is_age_page_displayed(self):

        return self.is_displayed(self.AGE_PAGE)

    # ==============================
    # Scroll and Click
    # ==============================

    def scroll_and_click(self, locator, max_scrolls=12):

        return super().scroll_and_click(
            locator=locator,
            max_scrolls=max_scrolls,
            percent=0.65,
            native_click=False,
            stop_at_end=True,
            final_check_bounds=False,
        )

    # ==============================
    # Select Device Details
    # ==============================

    def select_device_details(self):

        self.scroll_and_click(self.TABLET_SWITCH_ON)
        self.logger.info("Tablet switches on: Yes")

        self.scroll_and_click(self.VALID_BILL)
        self.logger.info("GST valid bill: Yes")

        self.scroll_and_click(self.TABLET_WARRANTY)
        self.logger.info("Manufacturer warranty: Yes")

    # ==============================
    # Select Screen Conditions
    # ==============================

    def select_screen_conditions(self):

        self.scroll_and_click(self.TOUCH_SCREEN_WORKING)
        self.logger.info("Touch screen working: Yes")

        self.scroll_and_click(self.ORIGINAL_SCREEN)
        self.logger.info("Original screen: Yes")

        self.scroll_and_click(self.NO_SCREEN_SCRATCHES)
        self.logger.info("Selected: No scratches on screen")

        self.scroll_and_click(self.NO_DISCOLORATION)
        self.logger.info("Selected: No Discoloration")

        self.scroll_and_click(self.NO_SCREEN_SPOTS)
        self.logger.info("Selected: No Spot On Screen")

    # ==============================
    # Select Body Conditions
    # ==============================

    def select_body_conditions(self):

        self.scroll_and_click(self.NO_BODY_SCRATCHES)
        self.logger.info("Selected: No scratches")

        self.scroll_and_click(self.NO_BODY_DENTS)
        self.logger.info("Selected: No dents")

        self.scroll_and_click(self.NO_BENT_SCREEN)
        self.logger.info("Selected: Not bent or loose screen")

        self.scroll_and_click(self.NO_PANEL_DEFECT)
        self.logger.info("Selected: No Defect in Panel")

    # ==============================
    # Select Accessories
    # ==============================

    def select_accessories(self, original_charger=True, original_box=True, original_s_pen=True):

        accessories = [
            (original_charger, self.ORIGINAL_CHARGER, "Charger"),
            (original_box, self.ORIGINAL_BOX, "Original Box"),
            (original_s_pen, self.ORIGINAL_S_PEN, "Original S Pen"),
        ]

        for required, locator, name in accessories:
            if not required:
                continue

            self.logger.debug(f"Finding: {name}")

            try:
                element = self.wait_for_clickable(locator, timeout=10)

                self.driver.execute_script("mobile: clickGesture", {"elementId": element.id})

                self.logger.info(f"Selected: {name}")

            except TimeoutException:
                ArtifactManager.capture_failure(self.driver, self.__class__.__name__, phase="page")

                raise AssertionError(f"Failed to locate accessory: {name}")

        self.logger.info("All accessories selected successfully")

    # ==============================
    # Select Tablet Age
    # ==============================

    def select_tablet_age(self, age):

        locator = (
            AppiumBy.XPATH,
            f'//*[@clickable="true" and normalize-space(@content-desc)="{age}"]',
        )

        self.click(locator)

        self.logger.info(f"Selected Tablet Age: {age}")

    # ==============================
    # Continue
    # ==============================

    def click_continue(self):

        self.click(self.CONTINUE_BUTTON)

        self.logger.info("Continue clicked")
