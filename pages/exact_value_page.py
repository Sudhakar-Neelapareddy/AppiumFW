from appium.webdriver.common.appiumby import AppiumBy
from selenium.common.exceptions import TimeoutException
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait

from pages.base_page import BasePage


class ExactValuePage(BasePage):
    # Locators

    YOUR_DEVICE = (AppiumBy.ANDROID_UIAUTOMATOR, 'new UiSelector().text("Your Device")')

    SELL_PRODUCT = (AppiumBy.ANDROID_UIAUTOMATOR, 'new UiSelector().resourceId("sell-product")')

    GET_EXACT_VALUE = (
        AppiumBy.XPATH,
        "//android.view.ViewGroup"
        '[@content-desc="Get Exact Value"]'
        '[@clickable="true"]'
        '[not(ancestor::*[@resource-id="sell-product"])]',
    )

    DEVICE_DETAILS = (AppiumBy.ANDROID_UIAUTOMATOR, 'new UiSelector().text("Device Details")')

    # Page Validation

    def is_exact_value_page_displayed(self):

        self.logger.debug("Checking Exact Value Page...")

        try:
            self.wait_for_visibility(self.SELL_PRODUCT, timeout=30)

            self.logger.info("Exact Value Page detected")

            return True

        except TimeoutException:
            self.logger.warning("Exact Value Page detection failed")

            return False

    # Click Get Exact Value

    def click_get_exact_value(self):

        self.logger.debug("Finding Get Exact Value button...")

        button = self.wait_for_clickable(self.GET_EXACT_VALUE, timeout=20)

        self.logger.info("Get Exact Value button found")

        self.driver.execute_script("mobile: clickGesture", {"elementId": button.id})

        self.logger.info("Get Exact Value button clicked")

        WebDriverWait(self.driver, 30).until(EC.visibility_of_element_located(self.DEVICE_DETAILS))

        self.logger.info("Device Details Page opened successfully")
