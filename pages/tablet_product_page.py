from appium.webdriver.common.appiumby import AppiumBy

from components.sell_navigation import PRODUCT_LIST, navigate_to_target
from pages.base_page import BasePage


class TabletProductPage(BasePage):
    SELECT_PRODUCT = (AppiumBy.ANDROID_UIAUTOMATOR, 'new UiSelector().text("Select Product")')

    SELECT_SERIES = (AppiumBy.ANDROID_UIAUTOMATOR, 'new UiSelector().text("Select Series")')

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

        self.logger.info(f"Selected Tablet Series: {series_name}")

    def select_model(self, model_name):

        locator = (AppiumBy.XPATH, f'//*[@resource-id="model-{model_name}" and @clickable="true"]')

        navigate_to_target(self.driver, locator, self.logger, container=PRODUCT_LIST, more=None)

        self.logger.info(f"Selected Tablet Model: {model_name}")
