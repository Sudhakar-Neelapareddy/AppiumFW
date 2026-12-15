from selenium.common.exceptions import TimeoutException
from selenium.webdriver.support.ui import WebDriverWait

from config.config_reader import config
from utils.exceptions import ApplicationLifecycleError
from utils.logger import get_logger

logger = get_logger("ApplicationManager")


class ApplicationStateTimeout(ApplicationLifecycleError):
    """The driver responded, but the expected application state was not reached."""


class ApplicationManager:
    NOT_INSTALLED = 0
    NOT_RUNNING = 1
    BACKGROUND_SUSPENDED = 2
    BACKGROUND = 3
    FOREGROUND = 4

    def __init__(self, driver):

        self.driver = driver

        self.app_package = config.get(
            "android",
            "app_package",
        )

        self.launch_timeout = config.get_int(
            "lifecycle",
            "launch_timeout",
        )

        self.termination_timeout = config.get_int(
            "lifecycle",
            "termination_timeout",
        )

        if self.launch_timeout <= 0:
            raise ValueError("Launch timeout must be greater than zero")

        if self.termination_timeout <= 0:
            raise ValueError("Termination timeout must be greater than zero")

    def is_app_installed(self):

        try:
            installed = self.driver.is_app_installed(self.app_package)

            logger.info(
                "Application installed: %s | Status: %s",
                self.app_package,
                installed,
            )

            return installed

        except Exception as error:
            logger.exception("Application installation check failed")

            raise ApplicationLifecycleError(
                message="Unable to check application installation",
                operation="is_app_installed",
            ) from error

    def get_app_state(self):

        try:
            state = self.driver.query_app_state(self.app_package)

            logger.debug(
                "Application state: %s",
                state,
            )

            return state

        except Exception as error:
            logger.exception("Unable to retrieve application state")

            raise ApplicationLifecycleError(
                message="Unable to retrieve application state",
                operation="get_app_state",
            ) from error

    def is_app_in_foreground(self):

        return self.get_app_state() == self.FOREGROUND

    def is_app_running(self):

        return self.get_app_state() in (
            self.BACKGROUND_SUSPENDED,
            self.BACKGROUND,
            self.FOREGROUND,
        )

    def wait_for_app_state(self, expected_state, timeout=None):

        if timeout is None:
            timeout = self.launch_timeout

        last_state = None

        def state_matches(_):
            nonlocal last_state

            last_state = self.get_app_state()

            logger.debug(
                "Expected state: %s | Current state: %s",
                expected_state,
                last_state,
            )

            return last_state == expected_state

        try:
            WebDriverWait(
                self.driver,
                timeout,
                poll_frequency=0.5,
            ).until(state_matches)

            logger.info(
                "Expected application state reached: %s",
                expected_state,
            )

            return True

        except TimeoutException as error:
            logger.exception(
                "Application state validation failed | Expected: %s | Last observed: %s",
                expected_state,
                last_state,
            )

            raise ApplicationStateTimeout(
                message=(
                    f"Application did not reach state {expected_state}. "
                    f"Last observed state: {last_state}"
                ),
                operation="wait_for_app_state",
            ) from error

    def launch_app(self):

        try:
            if not self.is_app_installed():
                raise ApplicationLifecycleError(
                    message="Application is not installed",
                    operation="launch_app",
                )

            logger.info(
                "Launching application: %s",
                self.app_package,
            )

            self.driver.activate_app(self.app_package)

            self.wait_for_app_state(
                self.FOREGROUND,
                timeout=self.launch_timeout,
            )

            logger.info("Application launched successfully")

            return True

        except ApplicationLifecycleError:
            raise

        except Exception as error:
            logger.exception("Application launch failed")

            raise ApplicationLifecycleError(
                message="Unable to launch application",
                operation="launch_app",
            ) from error

    def terminate_app(self):

        try:
            if not self.is_app_installed():
                raise ApplicationLifecycleError(
                    message="Application is not installed",
                    operation="terminate_app",
                )

            for attempt in range(1, 3):
                current_state = self.get_app_state()

                logger.info(
                    "Termination attempt: %s/2 | Package: %s | State: %s",
                    attempt,
                    self.app_package,
                    current_state,
                )

                if current_state == self.NOT_RUNNING:
                    logger.info("Application is already stopped")
                    return True

                if current_state == self.NOT_INSTALLED:
                    raise ApplicationLifecycleError(
                        message="Application is no longer installed",
                        operation="terminate_app",
                    )

                result = self.driver.terminate_app(self.app_package)

                logger.info(
                    "Application termination response: %s",
                    result,
                )

                try:
                    self.wait_for_app_state(
                        self.NOT_RUNNING,
                        timeout=self.termination_timeout,
                    )

                    logger.info("Application terminated successfully")

                    return True

                except ApplicationStateTimeout:
                    if attempt == 2:
                        raise

                    logger.warning("Application termination not confirmed. Retrying termination.")

        except ApplicationLifecycleError:
            raise

        except Exception as error:
            logger.exception("Application termination failed")

            raise ApplicationLifecycleError(
                message="Unable to terminate application",
                operation="terminate_app",
            ) from error

    def restart_app(self):

        logger.info(
            "Restarting application: %s",
            self.app_package,
        )

        self.terminate_app()

        self.launch_app()

        logger.info("Application restarted successfully")

        return True

    def background_app(self, seconds=5):

        if seconds <= 0:
            raise ValueError("Background duration must be greater than zero")

        try:
            logger.info(
                "Sending application to background for %s seconds",
                seconds,
            )

            self.driver.background_app(seconds)

            self.wait_for_app_state(
                self.FOREGROUND,
                timeout=self.launch_timeout,
            )

            logger.info("Application returned to foreground")

            return True

        except ApplicationLifecycleError:
            raise

        except Exception as error:
            logger.exception("Application background operation failed")

            raise ApplicationLifecycleError(
                message="Unable to background application",
                operation="background_app",
            ) from error

    def bring_to_foreground(self):

        if self.is_app_in_foreground():
            logger.info("Application is already in foreground")

            return True

        return self.launch_app()
