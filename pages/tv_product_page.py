from appium.webdriver.common.appiumby import AppiumBy
from selenium.common.exceptions import TimeoutException

from components.sell_navigation import navigate_to_target
from pages.base_page import BasePage
from utils.artifact_manager import ArtifactManager


class TVProductPage(BasePage):
    # ==============================
    # Home Page Navigation
    # ==============================

    MORE_BUTTON = (AppiumBy.ANDROID_UIAUTOMATOR, 'new UiSelector().text("Sell More")')

    SELL_TV = (AppiumBy.ANDROID_UIAUTOMATOR, 'new UiSelector().text("Sell TV")')

    # ==============================
    # Brand and Product Pages
    # ==============================

    SELECT_BRAND = (AppiumBy.ANDROID_UIAUTOMATOR, 'new UiSelector().text("Select Brand")')

    SONY_BRAND = (AppiumBy.ANDROID_UIAUTOMATOR, 'new UiSelector().resourceId("brand-Sony")')

    SELECT_PRODUCT = (AppiumBy.ANDROID_UIAUTOMATOR, 'new UiSelector().text("Select Product")')

    # ==============================
    # Failure Diagnostics
    # ==============================

    def capture_failure(self, name):

        return ArtifactManager.capture_failure(
            self.driver, f"{self.__class__.__name__}_{name}", phase="page"
        )

    # ==============================
    # Click Action
    # ==============================

    def click_option(self, locator, name):

        self.logger.debug(f"Finding: {name}")

        try:
            element = self.wait_for_clickable(locator, timeout=15)

            self.driver.execute_script("mobile: clickGesture", {"elementId": element.id})

            self.logger.info(f"Selected: {name}")

        except TimeoutException as error:
            self.capture_failure("product")

            raise AssertionError(f"Unable to locate: {name}. Locator: {locator}") from error

    # ==============================
    # Home Page Actions
    # ==============================

    def click_more(self):

        self.click_option(self.MORE_BUTTON, "More")

    def click_sell_tv(self):

        navigate_to_target(self.driver, self.SELL_TV, self.logger)

    # ==============================
    # Brand Selection
    # ==============================

    def is_brand_page_displayed(self):

        return self.is_displayed(self.SELECT_BRAND)

    def select_sony_brand(self):

        self.click_option(self.SONY_BRAND, "Sony")

    # ==============================
    # Model Selection
    # ==============================

    def is_product_page_displayed(self):

        return self.is_displayed(self.SELECT_PRODUCT)

    def select_model(self, model_name):

        locator = (
            AppiumBy.ANDROID_UIAUTOMATOR,
            f'new UiSelector().resourceId("model-{model_name}")',
        )

        self.click_option(locator, model_name)
