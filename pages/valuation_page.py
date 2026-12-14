import re

from appium.webdriver.common.appiumby import AppiumBy

from pages.base_page import BasePage


class ValuationPage(BasePage):
    SELLING_PRICE = (AppiumBy.XPATH, '//*[@text="Selling price :"]')
    SELL_NOW = (AppiumBy.ACCESSIBILITY_ID, "Sell Now")
    PRICE = (AppiumBy.XPATH, '//*[starts-with(@text,"₹")]')

    def validate_valuation(self, model_name, storage_variant=None):
        expected = f"{model_name} ({storage_variant})" if storage_variant else model_name
        self.wait_for_visibility((AppiumBy.XPATH, f'//*[@text="{expected}"]'))
        self.wait_for_visibility((AppiumBy.XPATH, '//*[@resource-id="sell-quote"]'))
        self.wait_for_visibility(self.SELLING_PRICE)
        self.wait_for_visibility(self.SELL_NOW)
        self.wait_for_visibility(self.PRICE)
        prices = [element.text for element in self.driver.find_elements(*self.PRICE)]
        assert any(
            re.fullmatch(r"₹[\d,]+", price) and int(price[1:].replace(",", "")) > 0
            for price in prices
        ), "Expected a positive rupee valuation"
