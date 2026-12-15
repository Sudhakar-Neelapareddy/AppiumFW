from appium.webdriver.common.appiumby import AppiumBy
from selenium.common.exceptions import TimeoutException

from pages.base_page import BasePage


class ModelPage(BasePage):
    PRODUCT_CONTAINER = (
        AppiumBy.ANDROID_UIAUTOMATOR,
        'new UiSelector().resourceId("sell-brand-product")',
    )

    # Dynamic Model Locator

    def get_model_locator(self, model_name):

        return (
            AppiumBy.ANDROID_UIAUTOMATOR,
            f"new UiScrollable(new UiSelector().scrollable(true))"
            f'.scrollIntoView(new UiSelector().text("{model_name}"))',
        )

    # Select Model

    def select_model(self, model_name):

        try:
            locator = self.get_model_locator(model_name)

            self.wait_for_clickable(
                locator,
                timeout=10,
            ).click()

            self.logger.info("Selected Model: %s", model_name)

        except TimeoutException:
            self.logger.warning("Model not found: %s", model_name)
            raise

    # Select Product Series

    def select_series(self, series_name):

        locator = (
            AppiumBy.ACCESSIBILITY_ID,
            series_name,
        )

        self.click(locator)

        self.logger.info("Selected Series: %s", series_name)

    # Select Model Within Series

    def select_series_model(self, model_name):

        locator = (
            AppiumBy.ANDROID_UIAUTOMATOR,
            f'new UiSelector().resourceId("model-{model_name}")',
        )

        self.scroll_and_click(
            locator,
            name=model_name,
            container_locator=self.PRODUCT_CONTAINER,
            max_scrolls=40,
            stop_at_end=True,
        )

        self.logger.info("Selected Series Model: %s", model_name)
