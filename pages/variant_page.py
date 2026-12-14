from appium.webdriver.common.appiumby import AppiumBy

from pages.base_page import BasePage


class VariantPage(BasePage):
    # Locators

    VARIANT_256GB = (AppiumBy.ANDROID_UIAUTOMATOR, 'new UiSelector().text("256 GB")')

    VARIANT_512GB = (AppiumBy.ANDROID_UIAUTOMATOR, 'new UiSelector().text("512 GB")')

    VARIANT_1TB = (AppiumBy.ANDROID_UIAUTOMATOR, 'new UiSelector().text("1 TB")')

    VARIANT_2TB = (AppiumBy.ANDROID_UIAUTOMATOR, 'new UiSelector().text("2 TB")')

    VARIANTS = {
        "16 GB/1 TB": (AppiumBy.ACCESSIBILITY_ID, "16 GB/1 TB"),
        "256 GB": VARIANT_256GB,
        "512 GB": VARIANT_512GB,
        "1 TB": VARIANT_1TB,
        "2 TB": VARIANT_2TB,
    }

    # Page Validation

    def is_variant_page_displayed(self, variant):

        if variant not in self.VARIANTS:
            raise ValueError(f"Invalid variant: {variant}")

        return self.is_displayed(self.VARIANTS[variant])

    # Actions

    def select_variant(self, variant):

        if variant not in self.VARIANTS:
            raise ValueError(f"Invalid variant: {variant}")

        self.click(self.VARIANTS[variant])

        self.logger.info(f"Selected Variant: {variant}")
