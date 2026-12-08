from appium.webdriver.common.appiumby import AppiumBy
from selenium.common.exceptions import TimeoutException

from pages.base_page import BasePage


class WelcomePage(BasePage):
    # Locators

    BUY_BUTTON = (
        AppiumBy.ANDROID_UIAUTOMATOR,
        'new UiSelector().className("com.horcrux.svg.J").instance(2)',
    )

    SELL_BUTTON = (
        AppiumBy.ANDROID_UIAUTOMATOR,
        'new UiSelector().className("com.horcrux.svg.J").instance(3)',
    )

    REPAIR_BUTTON = (
        AppiumBy.ANDROID_UIAUTOMATOR,
        'new UiSelector().className("com.horcrux.svg.J").instance(4)',
    )

    SKIP_BUTTON = (AppiumBy.XPATH, '//android.widget.TextView[@text="SKIP"]')

    LATER_BUTTON = (AppiumBy.ANDROID_UIAUTOMATOR, 'new UiSelector().text("Later")')

    # Actions

    def click_buy(self):
        self.click(self.BUY_BUTTON)

    def click_sell(self):
        self.click(self.SELL_BUTTON)

    def click_repair(self):
        self.click(self.REPAIR_BUTTON)

    def click_skip_if_present(self):

        try:
            self.wait_for_clickable(self.SKIP_BUTTON, timeout=3).click()

        except TimeoutException:
            pass

    def click_later_if_present(self):

        try:
            self.wait_for_clickable(self.LATER_BUTTON, timeout=3).click()

        except TimeoutException:
            pass
