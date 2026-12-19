"""Opt-in pre-click recovery using an explicitly selected local approval bundle."""

import os
from pathlib import Path

from ai.advanced import save_draft
from ai.approved_recovery import _load, recover
from ai.provider import AIError


def recover_click(driver, locator, output):
    if os.getenv("AI_AUTO_RECOVERY_ENABLED") != "true":
        return None
    bundle_path = os.getenv("AI_AUTO_RECOVERY_BUNDLE")
    if not bundle_path:
        return None
    bundle, _ = _load(bundle_path)
    if bundle.get("action") != "click" or bundle.get("locator") != list(locator):
        return None
    paths = [Path(bundle[key]) for key in ("draft", "preview", "review")]
    draft, _ = _load(paths[0])
    if (draft.get("failed_strategy"), draft.get("target")) != tuple(locator):
        raise AIError("Original locator mismatch")
    plan, _ = _load(paths[1])
    # An independent screen anchor is required, even when activities are shared.
    anchor = bundle.get("screen_anchor")
    if (
        not isinstance(anchor, list)
        or len(anchor) != 2
        or anchor[0] not in {"id", "accessibility id"}
        or not isinstance(anchor[1], str)
        or not anchor[1].strip()
        or anchor == list(locator)
        or anchor == [plan["candidate"]["strategy"], plan["candidate"]["value"]]
    ):
        raise AIError("Independent screen anchor required")

    def check_anchor():
        matches = driver.find_elements(*anchor)
        if len(matches) != 1 or not matches[0].is_displayed():
            raise AIError("Screen anchor mismatch")

    check_anchor()
    element = recover(driver, *paths, output)
    check_anchor()
    if not element.is_displayed() or not element.is_enabled():
        raise AIError("Recovered element is not clickable")
    if driver.current_package != plan["package"] or driver.current_activity != plan["activity"]:
        raise AIError("Screen changed")
    save_draft(
        output,
        "automatic_recovery",
        {"result": "element_ready", "original_failure_preserved": True, "action": "click"},
    )
    return element
