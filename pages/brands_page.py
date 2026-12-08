from appium.webdriver.common.appiumby import AppiumBy

from pages.base_page import BasePage


class BrandsPage(BasePage):
    # Locators

    APPLE = (AppiumBy.ANDROID_UIAUTOMATOR, 'new UiSelector().text("Apple")')

    SAMSUNG = (AppiumBy.ANDROID_UIAUTOMATOR, 'new UiSelector().text("Samsung")')

    VIVO = (AppiumBy.ANDROID_UIAUTOMATOR, 'new UiSelector().text("Vivo")')

    GOOGLE = (AppiumBy.ANDROID_UIAUTOMATOR, 'new UiSelector().text("Google")')

    # Actions

    def click_apple(self):
        self.click(self.APPLE)
        self.logger.info("Clicked Apple")

    def click_samsung(self):
        self.click(self.SAMSUNG)
        self.logger.info("Clicked Samsung")

    def click_vivo(self):
        self.click(self.VIVO)
        self.logger.info("Clicked Vivo")

    def click_google(self):
        self.click(self.GOOGLE)
        self.logger.info("Clicked Google")

    # Page Validation

    def is_brands_page_displayed(self):
        return self.validate_page("Mobile Brands Page", self.APPLE, self.SAMSUNG)
