from appium.webdriver.common.appiumby import AppiumBy

from components.sell_navigation import navigate_to_target
from pages.base_page import BasePage


class DSLRProductPage(BasePage):
    # ==============================
    # Home Page Navigation
    # ==============================

    MORE_BUTTON = (AppiumBy.ANDROID_UIAUTOMATOR, 'new UiSelector().text("Sell More")')

    SELL_DSLR = (AppiumBy.ANDROID_UIAUTOMATOR, 'new UiSelector().textContains("Sell DSLR")')

    # ==============================
    # Brand Selection
    # ==============================

    SELECT_BRAND = (AppiumBy.ANDROID_UIAUTOMATOR, 'new UiSelector().text("Select Brand")')

    SONY_BRAND = (AppiumBy.ANDROID_UIAUTOMATOR, 'new UiSelector().resourceId("brand-Sony")')

    # ==============================
    # Product Selection
    # ==============================

    SELECT_PRODUCT = (AppiumBy.ANDROID_UIAUTOMATOR, 'new UiSelector().text("Select Product")')

    PRODUCT_LIST = (
        AppiumBy.ANDROID_UIAUTOMATOR,
        'new UiSelector().resourceId("sell-brand-product")',
    )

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

    def click_sell_dslr(self):

        navigate_to_target(self.driver, self.SELL_DSLR, self.logger)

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

        self.logger.debug(f"Scrolling to find: {model_name}")

        locator = (
            AppiumBy.ANDROID_UIAUTOMATOR,
            "new UiScrollable("
            "new UiSelector()"
            '.resourceId("sell-brand-product")'
            ".scrollable(true))"
            ".setMaxSearchSwipes(30)"
            ".scrollIntoView("
            f'new UiSelector().text("{model_name}"))',
        )

        self.wait_for_clickable(locator, timeout=60)

        model_locator = (AppiumBy.XPATH, f'//*[@content-desc="{model_name}" and @clickable="true"]')

        self.click_option(model_locator, model_name)
