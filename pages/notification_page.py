from appium.webdriver.common.appiumby import AppiumBy
from selenium.common.exceptions import TimeoutException

from pages.base_page import BasePage


class NotificationPage(BasePage):
    ALLOW_BUTTON = (AppiumBy.ID, "com.android.permissioncontroller:id/permission_allow_button")

    def click_allow_if_present(self):

        try:
            self.wait_for_clickable(self.ALLOW_BUTTON, timeout=5).click()

            self.logger.info("Notification permission granted")

        except TimeoutException:
            self.logger.debug("Notification popup not found")
