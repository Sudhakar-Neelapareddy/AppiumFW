from appium.webdriver.common.appiumby import AppiumBy
from selenium.common.exceptions import TimeoutException

from pages.base_page import BasePage


class ModelPage(BasePage):
    # Dynamic Model Locator

    def get_model_locator(self, model_name):

        return (
            AppiumBy.ANDROID_UIAUTOMATOR,
            f"new UiScrollable(new UiSelector().scrollable(true))"
            f'.scrollIntoView(new UiSelector().text("{model_name}"))',
        )

    # Actions

    def select_model(self, model_name):

        try:
            locator = self.get_model_locator(model_name)

            self.wait_for_clickable(locator, timeout=10).click()

            self.logger.info(f"Selected Model: {model_name}")

        except TimeoutException:
            self.logger.warning(f"Model not found: {model_name}")
            raise

    def select_series(self, series_name):
        self.click((AppiumBy.ID, f"series-{series_name}"))

    def select_series_model(self, model_name):
        self.scroll_and_click(
            (AppiumBy.ID, f"model-{model_name}"),
            name=model_name,
            container_locator=(AppiumBy.ID, "sell-brand-product"),
            max_scrolls=40,
            stop_at_end=True,
        )
