from appium.webdriver.common.appiumby import AppiumBy

from components.sell_navigation import navigate_to_target
from pages.base_page import BasePage


class WashingMachineProductPage(BasePage):
    # ==============================
    # Home Page Navigation
    # ==============================

    MORE_BUTTON = (AppiumBy.ANDROID_UIAUTOMATOR, 'new UiSelector().text("Sell More")')

    SELL_WASHING_MACHINE = (
        AppiumBy.ANDROID_UIAUTOMATOR,
        'new UiSelector().description("Sell Washing Machine").clickable(true)',
    )

    # ==============================
    # Brand Selection
    # ==============================

    SELECT_BRAND = (AppiumBy.ANDROID_UIAUTOMATOR, 'new UiSelector().text("Select Brand")')

    BOSCH_BRAND = (AppiumBy.ANDROID_UIAUTOMATOR, 'new UiSelector().resourceId("brand-BOSCH")')

    # ==============================
    # Product Selection
    # ==============================

    SELECT_PRODUCT = (AppiumBy.ANDROID_UIAUTOMATOR, 'new UiSelector().text("Select Product")')

    # ==============================
    # Common Click Action
    # ==============================

    def click_option(self, locator, name):

        self.logger.debug(f"Finding: {name}")

        element = self.wait_for_clickable(locator, timeout=15)

        self.driver.execute_script("mobile: clickGesture", {"elementId": element.id})

        self.logger.info(f"Selected: {name}")

    # ==============================
    # Home Page Actions
    # ==============================

    def click_more(self):

        self.click_option(self.MORE_BUTTON, "Sell More")

    def click_sell_washing_machine(self):

        navigate_to_target(self.driver, self.SELL_WASHING_MACHINE, self.logger)

    # ==============================
    # Brand Page Actions
    # ==============================

    def is_brand_page_displayed(self):

        return self.is_displayed(self.SELECT_BRAND)

    def select_bosch_brand(self):

        self.click_option(self.BOSCH_BRAND, "BOSCH")

    # ==============================
    # Product Page Actions
    # ==============================

    def is_product_page_displayed(self):

        return self.is_displayed(self.SELECT_PRODUCT)

    def select_model(self, model_name):

        locator = (
            AppiumBy.ANDROID_UIAUTOMATOR,
            f'new UiSelector().resourceId("model-{model_name}")',
        )

        self.click_option(locator, model_name)
