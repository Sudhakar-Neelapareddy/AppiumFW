from selenium.common.exceptions import (
    ElementClickInterceptedException,
    ElementNotInteractableException,
    InvalidSelectorException,
    InvalidSessionIdException,
    NoSuchElementException,
    SessionNotCreatedException,
    StaleElementReferenceException,
    TimeoutException,
    WebDriverException,
)

from utils.exceptions import (
    DriverInitializationError,
    DriverSessionError,
    ElementInteractionError,
    ElementNotFoundError,
    FrameworkException,
    GestureExecutionError,
    WaitTimeoutError,
)


class ExceptionHandler:
    """Centralized exception handling for the automation framework."""

    @staticmethod
    def handle(error, operation, locator=None, is_gesture=False):

        if isinstance(error, FrameworkException):
            raise error

        if isinstance(error, InvalidSessionIdException):
            exception_class = DriverSessionError
            message = "Appium driver session is no longer valid"

        elif isinstance(error, SessionNotCreatedException):
            exception_class = DriverInitializationError
            message = "Unable to create Appium driver session"

        elif isinstance(error, InvalidSelectorException):
            exception_class = FrameworkException
            message = "Invalid element locator"

        elif isinstance(error, TimeoutException):
            exception_class = WaitTimeoutError
            message = "Required condition timed out"

        elif isinstance(error, NoSuchElementException):
            exception_class = ElementNotFoundError
            message = "Unable to locate element"

        elif isinstance(
            error,
            (
                StaleElementReferenceException,
                ElementNotInteractableException,
                ElementClickInterceptedException,
            ),
        ):
            exception_class = ElementInteractionError
            message = "Unable to interact with element"

        elif isinstance(error, WebDriverException):
            if is_gesture:
                exception_class = GestureExecutionError
                message = "Mobile gesture execution failed"

            else:
                exception_class = FrameworkException
                message = "WebDriver operation failed"

        else:
            raise error

        raise exception_class(
            message=message,
            operation=operation,
            locator=locator,
        ) from error
