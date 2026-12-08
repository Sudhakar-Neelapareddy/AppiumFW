from appium.webdriver.common.appiumby import AppiumBy

from pages.base_page import BasePage


class HomePage(BasePage):
    # Locators

    SELL_TAB = (AppiumBy.ANDROID_UIAUTOMATOR, 'new UiSelector().description("Sell").instance(1)')

    BUY_TAB = (AppiumBy.ANDROID_UIAUTOMATOR, 'new UiSelector().description("Buy").instance(1)')

    REPAIR_TAB = (
        AppiumBy.ANDROID_UIAUTOMATOR,
        'new UiSelector().description("Repair").instance(1)',
    )

    SERVICES_TAB = (AppiumBy.ANDROID_UIAUTOMATOR, 'new UiSelector().text("Services")')

    PROFILE_TAB = (AppiumBy.ANDROID_UIAUTOMATOR, 'new UiSelector().text("Profile")')

    # Actions

    def click_sell(self):
        self.click(self.SELL_TAB)

    def click_buy(self):
        self.click(self.BUY_TAB)

    def click_repair(self):
        self.click(self.REPAIR_TAB)

    def click_services(self):
        self.click(self.SERVICES_TAB)

    def click_profile(self):
        self.click(self.PROFILE_TAB)

    # Page Validation

    def is_home_page_displayed(self):
        return self.validate_page("Home Page", self.SELL_TAB, self.PROFILE_TAB)
