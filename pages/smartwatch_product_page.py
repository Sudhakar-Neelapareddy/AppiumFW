from appium.webdriver.common.appiumby import AppiumBy

from pages.base_page import BasePage


class SmartwatchProductPage(BasePage):
    SELECT_PRODUCT = (AppiumBy.ANDROID_UIAUTOMATOR, 'new UiSelector().text("Select Product")')

    SELECT_SERIES = (AppiumBy.ANDROID_UIAUTOMATOR, 'new UiSelector().text("Select Series")')

    APPLE_BRAND = (AppiumBy.ACCESSIBILITY_ID, "Apple")

    def is_brand_page_displayed(self):

        return self.is_displayed(self.APPLE_BRAND)

    def select_apple_brand(self):

        self.click(self.APPLE_BRAND)

        self.logger.info("Selected Brand: Apple")

    def is_product_page_displayed(self):

        return self.is_displayed(self.SELECT_PRODUCT)

    def is_series_displayed(self):

        return self.is_displayed(self.SELECT_SERIES)

    def select_series(self, series_name):

        locator = (
            AppiumBy.XPATH,
            f'//*[@resource-id="series-{series_name}" and @clickable="true"]',
        )

        self.click(locator)

        self.logger.info(f"Selected Watch Series: {series_name}")

    def select_model(self, model_name):

        locator = (AppiumBy.XPATH, f'//*[@resource-id="model-{model_name}" and @clickable="true"]')

        self.click(locator)

        self.logger.info(f"Selected Watch Model: {model_name}")
