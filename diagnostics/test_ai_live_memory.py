"""Two explicit device runs: enroll a demo approval, then reuse it independently."""

import json
import os
from pathlib import Path

import pytest
from selenium.common.exceptions import TimeoutException

from ai.advanced import review
from ai.application_context import artifact_directory
from ai.approved_recovery import preview
from ai.recovery_memory import DEFAULT_DB, RecoveryMemory
from config.config_reader import config
from pages.base_page import BasePage
from pages.home_page import HomePage
from pages.model_page import ModelPage
from pages.sell_page import SellPage

PHASE = os.getenv("AI_LIVE_MEMORY_PHASE")


@pytest.mark.framework
@pytest.mark.test_case_id("AI_LIVE_003")
@pytest.mark.skipif(PHASE not in ("seed", "reuse"), reason="Explicit memory diagnostic opt-in")
def test_live_memory(request, cashify_home, monkeypatch):
    assert request.config.appiumfw_provider == "local"
    assert not config.get_boolean("parallel", "enabled")
    assert config.get("framework", "application") == "cashify"
    db_setting = os.getenv("AI_RECOVERY_MEMORY_DB")
    assert db_setting, "Dedicated diagnostic database path required"
    db = Path(db_setting).resolve()
    assert db != DEFAULT_DB.resolve() and db.name == "diagnostic.sqlite3"
    assert db.exists() == (PHASE == "reuse"), "Seed must use a fresh diagnostic DB"
    memory = RecoveryMemory(db)
    monkeypatch.delenv("AI_AUTO_RECOVERY_BUNDLE", raising=False)
    monkeypatch.setenv("AI_AUTO_RECOVERY_ENABLED", "false")
    monkeypatch.setenv("AI_RECOVERY_MEMORY_ENABLED", "false")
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
    if PHASE == "seed":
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
        approval = review(plan, "approved", "Explicit memory diagnostic only", output)
        bundle = output / f"memory_demo_bundle_{draft.stem}.json"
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
    else:
        rows = memory.entries()
        assert len(rows) == 1 and rows[0]["state"] == "active"
        entry = rows[0]["id"]
        prior_validations = rows[0]["validations"]
        # No explicit approval bundle or newly generated approval in this run.
        monkeypatch.setenv("AI_RECOVERY_MEMORY_ENABLED", "true")
    monkeypatch.setenv("AI_AUTO_RECOVERY_ENABLED", "true")
    before = set(output.glob("automatic_recovery_*.json"))
    page.wait = page.get_wait(3)
    page.click(old)
    page.wait_for_visibility(ModelPage.PRODUCT_CONTAINER, timeout=20)
    assert driver.current_package == "com.reglobe.cashify"
    assert not any(element.is_displayed() for element in driver.find_elements(*anchor))
    audits = set(output.glob("automatic_recovery_*.json")) - before
    assert len(audits) == 1
    audit = json.loads(audits.pop().read_text())
    assert audit["result"] == "element_ready"
    if PHASE == "seed":
        assert audit["source"] == "explicit_bundle"
        entry = memory.register(
            bundle,
            application="cashify",
            environment=config.get("framework", "environment"),
            package="com.reglobe.cashify",
            diagnostic=True,
        )
        print(f"MEMORY SEED PASSED: approved navigation verified; saved entry {entry}")
    else:
        assert audit["source"] == "memory" and audit["memory_id"] == entry
        assert memory.entries()[0]["validations"] == prior_validations + 1
        print(f"MEMORY REUSE PASSED: entry {entry}; model screen verified without bundle")
