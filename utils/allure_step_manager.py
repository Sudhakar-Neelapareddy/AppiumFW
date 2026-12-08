from functools import wraps

import allure

from utils.allure_report_manager import AllureReportManager


def report_step(title):
    """Record a fixed, non-sensitive action title when Allure is enabled."""

    def decorate(method):
        @wraps(method)
        def wrapped(self, *args, **kwargs):
            if not AllureReportManager.is_enabled():
                return method(self, *args, **kwargs)

            with allure.step(f"{type(self).__name__}: {title}"):
                return method(self, *args, **kwargs)

        return wrapped

    return decorate
