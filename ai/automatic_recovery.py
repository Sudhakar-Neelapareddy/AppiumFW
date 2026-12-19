"""Opt-in pre-click recovery using explicit or remembered local approvals."""

import os
from pathlib import Path

from ai.advanced import save_draft
from ai.approved_recovery import _load, recover, validate_approval
from ai.provider import AIError


def recover_click(driver, locator, output):
    if os.getenv("AI_AUTO_RECOVERY_ENABLED") != "true":
        return None
    bundle_path = os.getenv("AI_AUTO_RECOVERY_BUNDLE")
    if bundle_path:
        bundle, _ = _load(bundle_path)
        if bundle.get("action") != "click" or bundle.get("locator") != list(locator):
            return None
        paths = [Path(bundle[key]) for key in ("draft", "preview", "review")]
        return recover_bundle(driver, locator, output, bundle, paths)
    if os.getenv("AI_RECOVERY_MEMORY_ENABLED") == "true":
        from ai.recovery_memory import recover_from_memory

        return recover_from_memory(driver, locator, output)
    return None


def validate_bundle(bundle, paths, locator):
    if bundle.get("action") != "click" or bundle.get("locator") != list(locator):
        raise AIError("Bundle action or locator mismatch")
    plan, _, draft = validate_approval(*paths)
    if (draft.get("failed_strategy"), draft.get("target")) != tuple(locator):
        raise AIError("Original locator mismatch")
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

    return plan, anchor


def recover_bundle(driver, locator, output, bundle, paths, *, memory_id=None):
    plan, anchor = validate_bundle(bundle, paths, locator)

    def check_anchor():
        matches = driver.find_elements(*anchor)
        if len(matches) != 1 or not matches[0].is_displayed():
            raise AIError("Screen anchor mismatch")

    check_anchor()
    element = recover(driver, *paths, output)
    if memory_id and driver.find_elements(*locator):
        raise AIError("Original locator reappeared during recovery")
    check_anchor()
    if not element.is_displayed() or not element.is_enabled():
        raise AIError("Recovered element is not clickable")
    if driver.current_package != plan["package"] or driver.current_activity != plan["activity"]:
        raise AIError("Screen changed")
    save_draft(
        output,
        "automatic_recovery",
        {
            "result": "element_ready",
            "original_failure_preserved": True,
            "action": "click",
            "source": "memory" if memory_id else "explicit_bundle",
            "memory_id": memory_id,
        },
    )
    return element
