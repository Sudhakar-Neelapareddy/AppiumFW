from appium.webdriver.common.appiumby import AppiumBy

from components.sell_navigation import navigate_to_target
from pages.base_page import BasePage


class ACProductPage(BasePage):
    # ==============================
    # Home Page Navigation
    # ==============================

    SELL_AC = (
        AppiumBy.ANDROID_UIAUTOMATOR,
        'new UiSelector().description("Sell AC").clickable(true)',
    )
    MORE_BUTTON = (AppiumBy.ANDROID_UIAUTOMATOR, 'new UiSelector().text("Sell More")')
    # ==============================
    # Brand Selection
    # ==============================

    SELECT_BRAND = (AppiumBy.ANDROID_UIAUTOMATOR, 'new UiSelector().text("Select Brand")')

    HITACHI_BRAND = (
        AppiumBy.ANDROID_UIAUTOMATOR,
        'new UiSelector().resourceId("brand-Hitachi").clickable(true)',
    )

    # ==============================
    # Product Selection
    # ==============================

    SELECT_PRODUCT = (AppiumBy.ANDROID_UIAUTOMATOR, 'new UiSelector().text("Select Product")')

    HITACHI_SPLIT = (
        AppiumBy.ANDROID_UIAUTOMATOR,
        'new UiSelector().resourceId("model-Hitachi Split").clickable(true)',
    )

    # ==============================
    # Home Page Actions
    # ==============================
    def click_more(self):
        self.click_option(self.MORE_BUTTON, "Sell More")

    def click_sell_ac(self):

        navigate_to_target(self.driver, self.SELL_AC, self.logger)

    # ==============================
    # Brand Page Actions
    # ==============================

    def is_brand_page_displayed(self):

        return self.is_displayed(self.SELECT_BRAND)

    def select_hitachi_brand(self):

        self.click_option(self.HITACHI_BRAND, "Hitachi")

    # ==============================
    # Product Page Actions
    # ==============================

    def is_product_page_displayed(self):

        return self.is_displayed(self.SELECT_PRODUCT)

    def select_hitachi_split(self):

        self.click_option(self.HITACHI_SPLIT, "Hitachi Split")
