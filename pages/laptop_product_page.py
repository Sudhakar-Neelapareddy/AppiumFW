from appium.webdriver.common.appiumby import AppiumBy

from pages.base_page import BasePage


class LaptopProductPage(BasePage):
    # Locators

    SELECT_PRODUCT = (AppiumBy.ANDROID_UIAUTOMATOR, 'new UiSelector().text("Select Product")')

    SELECT_SERIES = (AppiumBy.ANDROID_UIAUTOMATOR, 'new UiSelector().text("Select Series")')

    # Page Validation

    def is_product_page_displayed(self):

        return self.is_displayed(self.SELECT_PRODUCT)

    def is_series_displayed(self):

        return self.is_displayed(self.SELECT_SERIES)

    # Select Laptop Series

    def select_series(self, series_name):

        locator = (
            AppiumBy.XPATH,
            f'//*[@resource-id="series-{series_name}" and @clickable="true"]',
        )

        self.click(locator)

        self.logger.info(f"Selected Laptop Series: {series_name}")

    # Select Laptop Model

    def select_model(self, model_name):

        locator = (AppiumBy.XPATH, f'//*[@resource-id="model-{model_name}" and @clickable="true"]')

        self.click(locator)

        self.logger.info(f"Selected Laptop Model: {model_name}")
