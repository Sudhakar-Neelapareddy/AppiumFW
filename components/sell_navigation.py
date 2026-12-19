"""Bounded navigation for Cashify's optional expanded selling layout."""

from time import sleep

CASHIFY_PACKAGE = "com.reglobe.cashify"
SELL_SCREEN = ("-android uiautomator", 'new UiSelector().resourceId("sell-home-main")')
SELL_MORE = ("-android uiautomator", 'new UiSelector().text("Sell More")')
PRODUCT_LIST = ("-android uiautomator", 'new UiSelector().resourceId("sell-brand-product")')


def _require_cashify(driver):
    if driver.current_package != CASHIFY_PACKAGE:
        raise AssertionError("Cashify is not in the foreground; navigation stopped")


def _visible_element(driver, locator, *, interactive=True):
    matches = [
        element
        for element in driver.find_elements(*locator)
        if element.is_displayed() and (not interactive or element.is_enabled())
    ]
    if len(matches) <= 1:
        return matches[0] if matches else None
    # React Native may expose a label on both the container and its children.
    # Only disambiguate if exactly one of the displayed matches is clickable.
    if interactive:
        clickable = [
            element
            for element in matches
            if str(element.get_attribute("clickable")).lower() == "true"
        ]
        if len(clickable) == 1:
            return clickable[0]
    raise AssertionError(f"Ambiguous displayed elements: {locator}")


def _click(driver, element):
    _require_cashify(driver)
    # Do not retry a dispatched action on error.
    driver.execute_script("mobile: clickGesture", {"elementId": element.id})


def navigate_to_target(
    driver,
    target,
    logger,
    *,
    container=SELL_SCREEN,
    more=SELL_MORE,
    max_scrolls=8,
    poll_attempts=5,
):
    """Find the existing target, optionally expand once, or scroll a known container."""
    if type(max_scrolls) is not int or not 0 <= max_scrolls <= 12:
        raise ValueError("Navigation scroll budget must be between 0 and 12")
    if type(poll_attempts) is not int or not 1 <= poll_attempts <= 10:
        raise ValueError("Navigation poll budget must be between 1 and 10")

    expanded = False
    reached_end = False
    scrolls = 0
    used_more = more is not None
    while True:
        # Wait briefly for a layout or expansion to settle before scrolling.
        expanded_now = False
        for attempt in range(poll_attempts):
            _require_cashify(driver)
            element = _visible_element(driver, target)
            if element is not None:
                _click(driver, element)
                logger.info("Selected requested target: %s", target)
                return
            if used_more and not expanded:
                button = _visible_element(driver, more)
                if button is not None:
                    _click(driver, button)
                    expanded = True
                    expanded_now = True
                    reached_end = False
                    logger.info("Expanded optional Sell More layout")
                    break
            if attempt + 1 < poll_attempts:
                sleep(0.5)

        if expanded_now:
            # Another fresh lookup after expansion, without dispatching More twice.
            continue
        if reached_end or scrolls == max_scrolls:
            break
        _require_cashify(driver)
        area = _visible_element(driver, container, interactive=False)
        if area is None:
            logger.warning("Known navigation container not visible: %s", container)
            break
        can_scroll_more = driver.execute_script(
            "mobile: scrollGesture",
            {"elementId": area.id, "direction": "down", "percent": 0.65},
        )
        scrolls += 1
        logger.info("Searching for requested target: scroll %s/%s", scrolls, max_scrolls)
        # One more target lookup even if the gesture reached the end.
        reached_end = can_scroll_more is False

    raise AssertionError(
        f"Requested target not available after {scrolls} scrolls "
        f"(Sell More expanded: {expanded}): {target}"
    )
