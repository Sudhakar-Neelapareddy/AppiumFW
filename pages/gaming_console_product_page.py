from appium.webdriver.common.appiumby import AppiumBy

from components.sell_navigation import navigate_to_target
from pages.base_page import BasePage


class GamingConsoleProductPage(BasePage):
    # ==============================
    # Home Page Navigation
    # ==============================

    MORE_BUTTON = (AppiumBy.ANDROID_UIAUTOMATOR, 'new UiSelector().text("Sell More")')

    SELL_GAMING_CONSOLES = (
        AppiumBy.ANDROID_UIAUTOMATOR,
        'new UiSelector().descriptionContains("Sell Gaming").clickable(true)',
    )

    # ==============================
    # Brand Selection
    # ==============================

    SELECT_BRAND = (AppiumBy.ANDROID_UIAUTOMATOR, 'new UiSelector().text("Select Brand")')

    SONY_BRAND = (
        AppiumBy.ANDROID_UIAUTOMATOR,
        'new UiSelector().resourceId("brand-Sony").clickable(true)',
    )

    # ==============================
    # Product Selection
    # ==============================

    SELECT_PRODUCT = (AppiumBy.ANDROID_UIAUTOMATOR, 'new UiSelector().text("Select Product")')

    PRODUCT_LIST = (
        AppiumBy.ANDROID_UIAUTOMATOR,
        'new UiSelector().resourceId("sell-brand-product")',
    )

    # ==============================
    # Home Page Actions
    # ==============================

    def click_more(self):

        self.click_option(self.MORE_BUTTON, "Sell More")

    def click_sell_gaming_consoles(self):

        navigate_to_target(self.driver, self.SELL_GAMING_CONSOLES, self.logger)

    # ==============================
    # Brand Page Actions
    # ==============================

    def is_brand_page_displayed(self):

        return self.is_displayed(self.SELECT_BRAND)

    def select_sony_brand(self):

        self.click_option(self.SONY_BRAND, "Sony")

    # ==============================
    # Product Page Actions
    # ==============================

    def is_product_page_displayed(self):

        return self.is_displayed(self.SELECT_PRODUCT)

    def select_model(self, model_name):

        self.logger.debug(f"Scrolling to product: {model_name}")

        scroll_locator = (
            AppiumBy.ANDROID_UIAUTOMATOR,
            "new UiScrollable("
            "new UiSelector()"
            '.resourceId("sell-brand-product")'
            ".scrollable(true))"
            ".setMaxSearchSwipes(30)"
            ".scrollIntoView("
            f'new UiSelector().resourceId("model-{model_name}")'
            ")",
        )

        self.wait_for_clickable(scroll_locator, timeout=60)

        model_locator = (
            AppiumBy.ANDROID_UIAUTOMATOR,
            f'new UiSelector().resourceId("model-{model_name}").clickable(true)',
        )

        self.click_option(model_locator, model_name)
