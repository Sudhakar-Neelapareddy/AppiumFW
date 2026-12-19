"""Explicit live validation of approved pre-click recovery and navigation."""

import json
import os

import pytest
from selenium.common.exceptions import TimeoutException

from ai.advanced import review
from ai.application_context import artifact_directory
from ai.approved_recovery import preview
from config.config_reader import config
from pages.base_page import BasePage
from pages.home_page import HomePage
from pages.model_page import ModelPage
from pages.sell_page import SellPage


@pytest.mark.framework
@pytest.mark.test_case_id("AI_LIVE_002")
@pytest.mark.skipif(os.getenv("AI_LIVE_AUTO_RECOVERY") != "true", reason="Explicit opt-in required")
def test_live_automatic_recovery(cashify_home, monkeypatch):
    driver = cashify_home
    assert driver.current_package == "com.reglobe.cashify"
    HomePage(driver).click_sell()
    SellPage(driver).click_sell_phone()
    driver.update_settings({"disableIdLocatorAutocompletion": True})
    page = BasePage(driver)
    old = ("id", "Apple")
    anchor = ("id", "brand-Samsung")
    page.wait_for_visibility(("id", "brand-Apple"))
    page.wait_for_visibility(anchor)
    output = artifact_directory(
        config.get("framework", "application"),
        "ai_healing",
        config.config.get("framework", "run_id", fallback=None),
    )
    monkeypatch.setenv("AI_HEALING_ENABLED", "true")
    monkeypatch.setenv("AI_AUTO_RECOVERY_ENABLED", "false")
    before = set(output.glob("runtime_healing_*.json"))
    with pytest.raises(TimeoutException):
        page.wait_for_presence(old, timeout=3)
    drafts = set(output.glob("runtime_healing_*.json")) - before
    assert len(drafts) == 1
    draft = drafts.pop()
    data = json.loads(draft.read_text())
    index = next(
        i
        for i, candidate in enumerate(data["candidates"])
        if candidate["strategy"] == "id" and candidate["value"] == "brand-Apple"
    )
    plan = preview(
        draft,
        index,
        driver.current_package,
        driver.current_activity,
        "Apple",
        output,
        identity_mode="accessibility",
    )
    approval = review(plan, "approved", "Explicit live diagnostic only", output)
    bundle = output / f"diagnostic_bundle_{draft.stem}.json"
    bundle.write_text(
        json.dumps(
            {
                "action": "click",
                "locator": list(old),
                "screen_anchor": list(anchor),
                "draft": str(draft.resolve()),
                "preview": str(plan.resolve()),
                "review": str(approval.resolve()),
            }
        ),
        encoding="utf-8",
    )
    monkeypatch.setenv("AI_AUTO_RECOVERY_BUNDLE", str(bundle.resolve()))
    monkeypatch.setenv("AI_AUTO_RECOVERY_ENABLED", "true")
    before = set(output.glob("automatic_recovery_*.json"))
    page.wait = page.get_wait(3)
    page.click(old)
    page.wait_for_visibility(ModelPage.PRODUCT_CONTAINER, timeout=20)
    assert driver.current_package == "com.reglobe.cashify"
    assert not any(element.is_displayed() for element in driver.find_elements(*anchor))
    audits = set(output.glob("automatic_recovery_*.json")) - before
    assert len(audits) == 1
    assert json.loads(audits.pop().read_text())["result"] == "element_ready"
    print("LIVE AUTO RECOVERY PASSED: approved click and model screen verified")
