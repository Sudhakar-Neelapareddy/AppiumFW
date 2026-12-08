from appium.webdriver.common.appiumby import AppiumBy
from selenium.common.exceptions import TimeoutException

from pages.base_page import BasePage


class LocationPage(BasePage):
    # Locators

    CITY = (AppiumBy.ANDROID_UIAUTOMATOR, 'new UiSelector().text("Bangalore")')

    # Actions

    def select_city(self):

        try:
            self.wait_for_clickable(self.CITY, timeout=5).click()

            self.logger.info("Bangalore city selected")

        except TimeoutException:
            self.logger.debug("Location selection not displayed")
