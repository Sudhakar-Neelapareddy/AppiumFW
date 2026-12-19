"""Read-only recognition of a verified Cashify quote or an authentication gate."""

import json
import re
from enum import Enum

CASHIFY_PACKAGE = "com.reglobe.cashify"
AUTHENTICATION_BLOCKED_REASON = (
    "BLOCKED_AUTHENTICATION: device assessment reached the requested product's "
    "masked selling price; login is required to validate the actual valuation"
)


class ValuationState(Enum):
    AUTHENTICATION_REQUIRED = "authentication_required"
    VERIFIED = "verified"


def text_locator(value):
    return (
        "-android uiautomator",
        f"new UiSelector().text({json.dumps(value, ensure_ascii=False)})",
    )


LOGIN_TITLE = text_locator("Login/Signup")
LOGIN_PROMPT = text_locator("Login to unlock the best price")
MASKED_PRICE = text_locator("₹ XX,XXX")
QUOTE = ("xpath", '//*[@resource-id="sell-quote"]')
PRICE_HEADING = ("xpath", '//*[@text="Selling price :" or @text="Selling Price"]')
SELL_NOW = ("accessibility id", "Sell Now")
PRICE = ("xpath", '//*[starts-with(@text,"₹")]')


def _visible(driver, locator):
    return [element for element in driver.find_elements(*locator) if element.is_displayed()]


def _positive_price(value):
    if not isinstance(value, str):
        return False
    return bool(
        re.fullmatch(r"₹\s*[0-9]+(?:,[0-9]+)*", value.strip())
        and int(value.replace("₹", "").replace(",", "").strip()) > 0
    )


def probe_valuation(driver, expected_product):
    """Return a terminal state only when the live screen supports that conclusion.

    A missing quote, unexpected product, partial login prompt, or unrelated
    screen is not grounds for skipping the test.
    """
    if driver.current_package != CASHIFY_PACKAGE:
        return None
    if not _visible(driver, text_locator(expected_product)):
        return None

    login_title = bool(_visible(driver, LOGIN_TITLE))
    login_prompt = bool(_visible(driver, LOGIN_PROMPT))
    masked_price = bool(_visible(driver, MASKED_PRICE))
    if login_title or login_prompt or masked_price:
        if login_title and login_prompt and masked_price:
            return ValuationState.AUTHENTICATION_REQUIRED
        return None

    if (
        _visible(driver, QUOTE)
        and _visible(driver, PRICE_HEADING)
        and _visible(driver, SELL_NOW)
        and any(_positive_price(element.text) for element in _visible(driver, PRICE))
    ):
        return ValuationState.VERIFIED
    return None
