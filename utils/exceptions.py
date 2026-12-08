class FrameworkException(Exception):
    """Base exception for automation framework errors."""

    def __init__(self, message, operation=None, locator=None):
        self.operation = operation
        self.locator = locator

        details = [message]

        if operation is not None:
            details.append(f"Operation: {operation}")

        if locator is not None:
            details.append(f"Locator: {locator}")

        super().__init__(" | ".join(details))


class ElementNotFoundError(FrameworkException):
    """Raised when an element cannot be located."""

    pass


class ElementInteractionError(FrameworkException):
    """Raised when an element interaction fails."""

    pass


class WaitTimeoutError(FrameworkException):
    """Raised when a required wait condition times out."""

    pass


class PageValidationError(FrameworkException):
    """Raised when an expected page cannot be validated."""

    pass


class GestureExecutionError(FrameworkException):
    """Raised when a mobile gesture fails."""

    pass


class DriverInitializationError(FrameworkException):
    """Raised when an Appium driver cannot be initialized."""

    pass


class DriverSessionError(FrameworkException):
    """Raised when an Appium session becomes invalid."""

    pass


class ConfigurationError(FrameworkException):
    """Raised when framework configuration is invalid."""

    pass


class TestDataError(FrameworkException):
    """Raised when test data is invalid or unavailable."""

    pass


class ApplicationLifecycleError(FrameworkException):
    """Raised when application lifecycle operations fail."""

    pass
