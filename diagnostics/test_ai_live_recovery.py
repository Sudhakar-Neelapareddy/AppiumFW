
"""Opt-in controlled Cashify recovery; never clicks the recovered element."""

import json
import os

import pytest
from selenium.common.exceptions import TimeoutException

from ai.advanced import review
from ai.application_context import artifact_directory
from ai.approved_recovery import preview, recover
from ai.provider import AIError
from config.config_reader import config
from pages.base_page import BasePage
from pages.home_page import HomePage
from pages.sell_page import SellPage


@pytest.mark.framework
@pytest.mark.test_case_id("AI_LIVE_001")
@pytest.mark.skipif(
    os.getenv("AI_LIVE_RECOVERY") != "true",
    reason="Explicit demo opt-in required",
)
def test_live_recovery(cashify_home, monkeypatch):

    driver = cashify_home

    assert driver.current_package == "com.reglobe.cashify"

    HomePage(driver).click_sell()
    SellPage(driver).click_sell_phone()

    page = BasePage(driver)

    driver.update_settings(
        {"disableIdLocatorAutocompletion": True}
    )

    page.wait_for_visibility(("id", "brand-Apple"))

    output = artifact_directory(
        config.get("framework", "application"),
        "ai_healing",
        config.config.get(
            "framework",
            "run_id",
            fallback=None,
        ),
    )

    print(f"AI healing artifact directory: {output}")

    before = set(output.glob("runtime_healing_*.json"))

    monkeypatch.setenv("AI_HEALING_ENABLED", "true")

    with pytest.raises(TimeoutException):
        page.wait_for_presence(("id", "Apple"), timeout=3)

    drafts = set(
        output.glob("runtime_healing_*.json")
    ) - before

    assert len(drafts) == 1, (
        f"Expected one new runtime healing draft in {output}, "
        f"found {len(drafts)}"
    )

    draft = drafts.pop()

    data = json.loads(draft.read_text())

    assert data["original_failure_preserved"] is True

    index = next(
        i
        for i, c in enumerate(data["candidates"])
        if c["value"] == "brand-Apple"
        and c["strategy"] == "id"
    )

    package = driver.current_package
    activity = driver.current_activity

    # Synthetic approval for this explicitly opted-in diagnostic only.
    for mode in ("accessibility", "descendant_text"):

        plan = preview(
            draft,
            index,
            package,
            activity,
            "Apple",
            output,
            identity_mode=mode,
        )

        approval = review(
            plan,
            "approved",
            "Diagnostic fixture",
            output,
        )

        assert recover(
            driver,
            draft,
            plan,
            approval,
            output,
        ).is_displayed()

    plan = preview(
        draft,
        index,
        package,
        activity,
        "Not Apple",
        output,
        identity_mode="accessibility",
    )

    approval = review(
        plan,
        "approved",
        "Diagnostic fixture",
        output,
    )

    with pytest.raises(AIError):
        recover(
            driver,
            draft,
            plan,
            approval,
            output,
        )

    print(
        "LIVE RECOVERY PASSED: "
        "timeout preserved, both identity modes, rejection"
    )
