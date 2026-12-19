"""Conservative classification of known device and session transport failures."""

import re

from driver.device_health import DeviceUnavailable

_PROXY_MARKER = "could not proxy command to the remote server"
_PROXY_TIMEOUT = re.compile(r"\btimeout of \d+\s*ms exceeded\b")
_PROXY_DISCONNECTS = ("socket hang up", "econnreset", "econnrefused")


def infrastructure_reason(error, webdriver_error_type):
    """Return a fixed reason code, or None; never change the underlying result.

    The caller supplies the actual Selenium WebDriverException class. This
    keeps classification usable in offline diagnostics without Selenium.
    Follow explicit causes so framework lifecycle wrappers do not hide errors;
    unrelated implicit exception contexts are not classified.
    """
    seen = set()
    while isinstance(error, BaseException) and id(error) not in seen:
        seen.add(id(error))
        if isinstance(error, DeviceUnavailable):
            return "device_unavailable"

        message = str(error).lower()
        # Retain the existing ADB disconnect classification, but do not
        # reclassify assertion failures simply because their text mentions ADB.
        if isinstance(error, (RuntimeError, webdriver_error_type)):
            if "adb" in message and ("not found" in message or "offline" in message):
                return "adb_device_unavailable"

        if isinstance(error, webdriver_error_type) and _PROXY_MARKER in message:
            if _PROXY_TIMEOUT.search(message):
                return "appium_proxy_timeout"
            if any(marker in message for marker in _PROXY_DISCONNECTS):
                return "appium_proxy_disconnected"

        error = error.__cause__
    return None
