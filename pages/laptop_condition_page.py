from appium.webdriver.common.appiumby import AppiumBy

from pages.base_page import BasePage


class LaptopConditionPage(BasePage):
    # Page Locators

    QUESTION_LIST = (
        AppiumBy.ANDROID_UIAUTOMATOR,
        'new UiSelector().resourceId("cal-question-list")',
    )

    SCREEN_CONDITION = (
        AppiumBy.ANDROID_UIAUTOMATOR,
        'new UiSelector().text("Select the screen condition of your device?")',
    )

    ACCESSORIES_PAGE = (
        AppiumBy.ANDROID_UIAUTOMATOR,
        'new UiSelector().text("Do you have the following?")',
    )

    AGE_PAGE = (AppiumBy.ANDROID_UIAUTOMATOR, 'new UiSelector().text("Age of your device")')

    PHYSICAL_CONDITION = (
        AppiumBy.XPATH,
        '//*[@resource-id="scratchBody-No Scratches" and @clickable="true"]',
    )

    CONTINUE_BUTTON = (
        AppiumBy.XPATH,
        '//*[@resource-id="cal-continue"]/parent::*[@clickable="true"]',
    )

    # Screen Condition Options

    NO_SCREEN_SCRATCHES = (
        AppiumBy.ANDROID_UIAUTOMATOR,
        'new UiSelector().textContains("No scratches on screen")',
    )

    NO_DISCOLOURATION = (
        AppiumBy.XPATH,
        '//*[@clickable="true" and normalize-space(@content-desc)="No Discolouration"]',
    )

    NO_SPOTS = (
        AppiumBy.XPATH,
        '//*[contains(@content-desc,"No spots") or contains(@text,"No spots")]',
    )

    NO_LINES = (AppiumBy.XPATH, '//*[@resource-id="lineScreen-No Lines" and @clickable="true"]')
    # Accessories

    ORIGINAL_BOX = (AppiumBy.XPATH, '//*[@resource-id="box-Original Box with same serial number"]')

    ORIGINAL_CHARGER = (AppiumBy.XPATH, '//*[@resource-id="charger-Original charger available"]')

    # Physical Condition Options

    NO_BODY_SCRATCHES = (AppiumBy.XPATH, '//*[@resource-id="scratchBody-No Scratches"]')

    NO_TOP_PANEL_DENTS = (AppiumBy.XPATH, '//*[@resource-id="dentTopPanel-No Dents on top panel"]')

    NO_BASE_PANEL_DENTS = (
        AppiumBy.XPATH,
        '//*[@resource-id="dentBasePanel-No Dents on base panel"]',
    )

    NO_LOOSE_HINGES = (AppiumBy.XPATH, '//*[@resource-id="looseHinges-No Loose Hinges"]')

    NO_CRACKED_PANEL = (
        AppiumBy.XPATH,
        '//*[@resource-id="crackedLoosePanel-No Cracked or Loose Panel"]',
    )

    # Page Validations

    def is_screen_condition_page_displayed(self):

        return self.is_displayed(self.SCREEN_CONDITION)

    def is_accessories_page_displayed(self):

        return self.is_displayed(self.ACCESSORIES_PAGE)

    def is_age_page_displayed(self):

        return self.is_displayed(self.AGE_PAGE)

    def is_physical_condition_page_displayed(self):

        return self.is_displayed(self.PHYSICAL_CONDITION)

    # Reusable Scroll and Click Method

    def scroll_and_click(self, locator, max_scrolls=12):

        return super().scroll_and_click(
            locator=locator,
            max_scrolls=max_scrolls,
            percent=0.65,
            native_click=False,
            stop_at_end=True,
            check_all_elements=True,
            final_check_bounds=False,
        )

    # Screen Conditions

    def select_screen_conditions(self):

        self.scroll_and_click(self.NO_SCREEN_SCRATCHES)
        self.logger.info("Selected: No scratches on screen")

        self.scroll_and_click(self.NO_DISCOLOURATION)
        self.logger.info("Selected: No Discolouration")

        self.scroll_and_click(self.NO_SPOTS)
        self.logger.info("Selected: No spots on screen")

        self.scroll_and_click(self.NO_LINES)
        self.logger.info("Selected: No lines")

        self.logger.info("All screen conditions selected successfully")

    # Accessories

    def select_accessories(self, original_box=True, original_charger=True):

        if original_box:
            self.scroll_and_click(self.ORIGINAL_BOX)

            self.logger.info("Selected: Original Box with same serial number")

        if original_charger:
            self.scroll_and_click(self.ORIGINAL_CHARGER)

            self.logger.info("Selected: Original charger available")

    # Device Age

    def select_device_age(self, age):

        locator = (AppiumBy.XPATH, f'//*[@content-desc="{age}" and @clickable="true"]')

        self.click(locator)

        self.logger.info(f"Selected Device Age: {age}")

    # Physical Conditions

    def select_physical_conditions(self):

        self.scroll_and_click(self.NO_BODY_SCRATCHES)
        self.logger.info("Selected: No Scratches")

        self.scroll_and_click(self.NO_TOP_PANEL_DENTS)
        self.logger.info("Selected: No Dents on top panel")

        self.scroll_and_click(self.NO_BASE_PANEL_DENTS)
        self.logger.info("Selected: No Dents on base panel")

        self.scroll_and_click(self.NO_LOOSE_HINGES)
        self.logger.info("Selected: No Loose Hinges")

        self.scroll_and_click(self.NO_CRACKED_PANEL)
        self.logger.info("Selected: No Cracked or Loose Panel")

        self.logger.info("All physical conditions selected successfully")

    # Continue

    def click_continue(self):

        self.click(self.CONTINUE_BUTTON)

        self.logger.info("Continue clicked")
