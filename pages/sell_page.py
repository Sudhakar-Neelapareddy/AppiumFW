from appium.webdriver.common.appiumby import AppiumBy

from pages.base_page import BasePage


class SellPage(BasePage):
    # Locators

    SELL_PHONE = (AppiumBy.ANDROID_UIAUTOMATOR, 'new UiSelector().text("Sell Phone")')

    SELL_LAPTOP = (AppiumBy.ANDROID_UIAUTOMATOR, 'new UiSelector().text("Sell Laptop")')

    SELL_TABLET = (AppiumBy.ANDROID_UIAUTOMATOR, 'new UiSelector().text("Sell Tablet")')

    SELL_SMARTWATCH = (AppiumBy.ANDROID_UIAUTOMATOR, 'new UiSelector().text("Sell Smartwatch")')

    SELL_TV = (AppiumBy.ANDROID_UIAUTOMATOR, 'new UiSelector().text("Sell TV")')

    SELL_EARBUDS = (AppiumBy.ANDROID_UIAUTOMATOR, 'new UiSelector().text("Sell Earbuds")')

    SELL_SPEAKERS = (AppiumBy.ANDROID_UIAUTOMATOR, 'new UiSelector().text("Sell Speakers")')

    # Actions

    def click_sell_phone(self):
        self.click(self.SELL_PHONE)

    def click_sell_laptop(self):
        self.click(self.SELL_LAPTOP)

    def click_sell_tablet(self):
        self.click(self.SELL_TABLET)

    def click_sell_smartwatch(self):
        self.click(self.SELL_SMARTWATCH)

    def click_sell_tv(self):
        self.click(self.SELL_TV)

    def click_sell_earbuds(self):
        self.click(self.SELL_EARBUDS)

    def click_sell_speakers(self):
        self.click(self.SELL_SPEAKERS)

    # Page Validation

    def is_sell_page_displayed(self):
        return self.validate_page("Sell Page", self.SELL_PHONE, self.SELL_LAPTOP)
