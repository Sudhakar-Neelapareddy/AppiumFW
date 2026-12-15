from appium.webdriver.common.appiumby import AppiumBy

from pages.base_page import BasePage


class DeviceDetailsPage(BasePage):
    # ==================== LOCATORS ====================

    DEVICE_DETAILS = (AppiumBy.ANDROID_UIAUTOMATOR, 'new UiSelector().text("Device Details")')

    QUESTION_LIST = (
        AppiumBy.ANDROID_UIAUTOMATOR,
        'new UiSelector().resourceId("cal-question-list")',
    )

    CONTINUE_BUTTON = (AppiumBy.ANDROID_UIAUTOMATOR, 'new UiSelector().text("Continue")')

    ORIGINAL_BOX = (
        AppiumBy.ANDROID_UIAUTOMATOR,
        'new UiSelector().text("Original Box with same IMEI")',
    )

    DAMAGES_PAGE = (
        AppiumBy.ANDROID_UIAUTOMATOR,
        'new UiSelector().text("Functional or Physical Problems")',
    )

    ACCESSORIES_PAGE = (
        AppiumBy.ANDROID_UIAUTOMATOR,
        'new UiSelector().text("Do you have the following?")',
    )

    MOBILE_AGE_PAGE = (
        AppiumBy.ANDROID_UIAUTOMATOR,
        'new UiSelector().text("What is your mobile age?")',
    )
    SCREEN_BODY_DEFECTS_PAGE = (
        AppiumBy.ANDROID_UIAUTOMATOR,
        'new UiSelector().textContains("Select screen/body defects")',
    )

    QUESTION_IDS = {
        0: "simWorking",
        1: "screenTouchCalibration",
        2: "manualCopyScreen",
        3: "mobileWarranty",
        4: "validBill",
    }

    # ==================== PAGE VALIDATION ====================

    def is_device_details_page_displayed(self):

        return self.is_displayed(self.DEVICE_DETAILS)

    def is_damages_page_displayed(self):

        return self.is_displayed(self.DAMAGES_PAGE)

    def is_original_box_page_displayed(self):

        return self.is_displayed(self.ACCESSORIES_PAGE)

    def is_mobile_age_page_displayed(self):

        return self.is_displayed(self.MOBILE_AGE_PAGE)

    def select_mobile_age(self, mobile_age):

        locator = (AppiumBy.ANDROID_UIAUTOMATOR, f'new UiSelector().text("{mobile_age}")')

        self.click(locator)

        self.logger.info(f"Selected Mobile Age: {mobile_age}")

    def is_screen_body_defects_page_displayed(self):

        return self.is_displayed(self.SCREEN_BODY_DEFECTS_PAGE)

    def click_continue_screen_body_defects(self):

        self.click(self.CONTINUE_BUTTON)

        self.logger.info("Screen/Body Defects: Continue clicked")

    # ==================== ANSWER SELECTION ====================

    def select_answer(self, answer, question_index):

        if answer not in ["Yes", "No"]:
            raise ValueError("Answer must be Yes or No")

        if question_index not in self.QUESTION_IDS:
            raise ValueError("Invalid question index")

        question_id = self.QUESTION_IDS[question_index]

        locator = (
            AppiumBy.XPATH,
            f'//*[@resource-id="{question_id}-{answer}"]/parent::*[@clickable="true"]',
        )

        self.wait_for_clickable(locator, timeout=10).click()

        self.logger.info(f"Selected {answer} for Question {question_index + 1}")

    # ==================== SCROLL TO BOTTOM ====================

    def scroll_to_bottom(self):

        self.logger.debug("Scrolling to bottom of Device Details")

        for _ in range(5):
            scroll_element = self.find_element(self.QUESTION_LIST)

            can_scroll_more = self.driver.execute_script(
                "mobile: scrollGesture",
                {"elementId": scroll_element.id, "direction": "down", "percent": 0.95},
            )

            if not can_scroll_more:
                self.logger.info("Scrolled to bottom successfully")
                return

        raise RuntimeError("Unable to reach bottom of Device Details")

    # ==================== COMPLETE DEVICE DETAILS ====================

    def complete_device_details(self, answers):

        self.logger.info("\nSelecting first three questions")

        for answer, question_index in answers[:3]:
            self.select_answer(answer, question_index)

        self.scroll_to_bottom()

        self.logger.info("\nSelecting remaining Yes/No questions")

        for answer, question_index in answers[3:]:
            self.select_answer(answer, question_index)

    # ==================== ESIM SELECTION ====================

    def select_esim(self, esim_type):

        if esim_type not in ["Single eSIM", "Dual eSIM"]:
            raise ValueError("Invalid eSIM option")

        locator = (
            AppiumBy.XPATH,
            f'//*[@resource-id="multipleeSIM-{esim_type}"]/parent::*[@clickable="true"]',
        )

        self.wait_for_clickable(locator, timeout=10).click()

        self.logger.info(f"Selected {esim_type} for Question 6")

    # ==================== FIRST CONTINUE ====================

    def click_continue_device_details(self):

        self.click(self.CONTINUE_BUTTON)

        self.logger.info("Device Details: First Continue clicked")

    # ==================== DEVICE DAMAGES ====================

    def select_device_damages(self, damages):

        if not damages:
            self.logger.info("Skipping damage selection")
            return

        for locator, damage_name in damages:
            self.click(locator)

            self.logger.info(f"Selected device damage: {damage_name}")

    # ==================== SECOND CONTINUE ====================

    def click_continue_damages(self):

        self.click(self.CONTINUE_BUTTON)

        self.logger.info("Device Damages: Second Continue clicked")

    # ==================== ORIGINAL BOX ====================

    def select_original_box(self, available):

        if available:
            self.click(self.ORIGINAL_BOX)

            self.logger.info("Selected Original Box with same IMEI")

        else:
            self.logger.info("Skipping Original Box selection")

    # ==================== FINAL CONTINUE ====================

    def click_continue(self):

        self.click(self.CONTINUE_BUTTON)

        self.logger.info("Final Continue clicked")

    def select_original_s_pen(self):
        self.click((AppiumBy.XPATH, '//*[starts-with(@resource-id,"sPen-Original S Pen")]'))

    def select_damage_option(self, resource_id):
        """Select a damage option using exact resource-ID matching."""

        locator = (
            AppiumBy.ANDROID_UIAUTOMATOR,
            f'new UiSelector().resourceId("{resource_id}").clickable(true)',
        )

        self.scroll_and_click(
            locator,
            name=resource_id,
            container_locator=self.QUESTION_LIST,
            max_scrolls=8,
        )

        self.logger.info("Selected damage option: %s", resource_id)

    def validate_damage_section(self, heading):
        self.wait_for_visibility(
            (AppiumBy.ANDROID_UIAUTOMATOR, f'new UiSelector().text("{heading}")')
        )
