from appium.webdriver.common.appiumby import AppiumBy

from pages.base_page import BasePage


class LaptopConfigurationPage(BasePage):
    # Page Locators

    LAPTOP_SWITCH_ON = (
        AppiumBy.ANDROID_UIAUTOMATOR,
        'new UiSelector().text("Does the Laptop switch on?")',
    )

    SYSTEM_CONFIGURATION = (
        AppiumBy.ANDROID_UIAUTOMATOR,
        'new UiSelector().text("System Configuration Details")',
    )

    ADDITIONAL_FEATURES = (
        AppiumBy.ANDROID_UIAUTOMATOR,
        'new UiSelector().text("Select the additional features of your device?")',
    )

    DEVICE_FUNCTIONALITY = (
        AppiumBy.ANDROID_UIAUTOMATOR,
        'new UiSelector().text("Does your device function properly?")',
    )

    CONTINUE_BUTTON = (
        AppiumBy.XPATH,
        '//*[@resource-id="cal-continue"]/parent::*[@clickable="true"]',
    )

    # Page Validations

    def is_switch_on_page_displayed(self):

        return self.is_displayed(self.LAPTOP_SWITCH_ON)

    def is_configuration_page_displayed(self):

        return self.is_displayed(self.SYSTEM_CONFIGURATION)

    def is_additional_features_page_displayed(self):

        return self.is_displayed(self.ADDITIONAL_FEATURES)

    def is_functionality_page_displayed(self):

        return self.is_displayed(self.DEVICE_FUNCTIONALITY)

    # Laptop Working Condition

    def select_switch_on(self, answer):

        if answer not in ["Yes", "No"]:
            raise ValueError("Answer must be Yes or No")

        locator = (
            AppiumBy.XPATH,
            f'//*[@resource-id="workingNonworking-{answer}"]/parent::*[@clickable="true"]',
        )

        self.click(locator)

        self.logger.info(f"Laptop switches on: {answer}")

    # Validate System Configuration

    def validate_configuration(self, processor, ram, storage):

        configuration = {"processor": processor, "ram": ram, "hardDisk": storage}

        for field, value in configuration.items():
            locator = (AppiumBy.XPATH, f'//*[@resource-id="cal-q-req-{field}"]//*[@text="{value}"]')

            assert self.is_displayed(locator), f"Expected {field}: {value} is not displayed"

            self.logger.info(f"Verified {field}: {value}")

    # Screen Size

    def select_screen_size(self, screen_size):

        locator = (
            AppiumBy.XPATH,
            f'//*[@resource-id="screenSize-{screen_size}"]/parent::*[@clickable="true"]',
        )

        self.click(locator)

        self.logger.info(f"Selected Screen Size: {screen_size}")

    def select_graphics_card(self, option):
        if option not in (
            "Graphics Card available",
            "Graphics Card not available",
            "Graphics Card not working",
        ):
            raise ValueError("Unsupported graphics card option")
        locator = (
            AppiumBy.XPATH,
            f'//*[@resource-id="graphicsCards-{option}"]/parent::*[@clickable="true"]',
        )
        self.click(locator)
        self.logger.info(f"Selected graphics card: {option}")

    # Device Functionality

    def skip_functional_problems(self):

        self.logger.info("Skipping functional problem selection")

        self.click_continue()

    # Continue

    def click_continue(self):

        self.click(self.CONTINUE_BUTTON)

        self.logger.info("Continue clicked")
