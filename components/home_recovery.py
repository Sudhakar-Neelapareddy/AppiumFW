from selenium.common.exceptions import (
    StaleElementReferenceException,
)

from config.config_reader import config
from driver.device_readiness import ensure_device_ready
from pages.home_page import HomePage
from pages.location_page import LocationPage
from pages.notification_page import NotificationPage
from pages.welcome_page import WelcomePage
from utils.application_manager import ApplicationManager
from utils.exceptions import ApplicationLifecycleError
from utils.logger import get_logger

logger = get_logger("HomeRecovery")


class HomeRecovery:
    def __init__(self, driver):

        self.driver = driver

        self.app_manager = ApplicationManager(driver)

        self.home_page = HomePage(driver)

        self.welcome_page = WelcomePage(driver)

        self.notification_page = NotificationPage(driver)

        self.location_page = LocationPage(driver)

        self.max_attempts = config.get_int(
            "lifecycle",
            "home_recovery_attempts",
        )

        if self.max_attempts <= 0:
            raise ValueError("Home recovery attempts must be greater than zero")

    def is_home_available(self):

        try:
            sell_elements = self.driver.find_elements(*self.home_page.SELL_TAB)

            profile_elements = self.driver.find_elements(*self.home_page.PROFILE_TAB)

            return any(element.is_displayed() for element in sell_elements) and any(
                element.is_displayed() for element in profile_elements
            )

        except StaleElementReferenceException:
            return False

    def handle_onboarding(self):

        logger.info("Checking application onboarding")

        self.notification_page.click_allow_if_present()

        self.welcome_page.click_later_if_present()

        self.welcome_page.click_skip_if_present()

        self.notification_page.click_allow_if_present()

        self.location_page.select_city()

        logger.info("Onboarding checks completed")

    def recover_home(self):

        logger.info("Starting HomePage recovery")

        for attempt in range(1, self.max_attempts + 1):
            logger.info(
                "Home recovery attempt: %s/%s",
                attempt,
                self.max_attempts,
            )

            if getattr(self.driver, "appiumfw_provider", None) == "local":
                ensure_device_ready(self.driver)

            self.app_manager.bring_to_foreground()

            if self.is_home_available():
                logger.info("Cashify HomePage already available")

                return True

            self.handle_onboarding()

            if self.home_page.is_home_page_displayed():
                logger.info("Cashify HomePage recovered successfully")

                return True

            if attempt < self.max_attempts:
                logger.warning("HomePage unavailable. Restarting application")

                self.app_manager.restart_app()

        raise ApplicationLifecycleError(
            message="Unable to recover Cashify HomePage",
            operation="recover_home",
        )
