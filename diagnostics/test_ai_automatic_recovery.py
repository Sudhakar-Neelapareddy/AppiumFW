import json
from unittest.mock import Mock

import pytest

from ai.advanced import review, save_draft
from ai.approved_recovery import preview
from ai.automatic_recovery import recover_click
from ai.provider import AIError


@pytest.fixture
def bundle(monkeypatch, tmp_path):
    draft = save_draft(
        tmp_path,
        "runtime_healing",
        {
            "target": "old",
            "failed_strategy": "id",
            "candidates": [{"strategy": "id", "value": "new"}],
        },
    )
    plan = preview(draft, 0, "app", ".Main", "Apple", tmp_path)
    approval = review(plan, "approved", "QA", tmp_path)
    path = tmp_path / "bundle.json"
    path.write_text(
        json.dumps(
            {
                "action": "click",
                "locator": ["id", "old"],
                "screen_anchor": ["id", "heading"],
                "draft": str(draft),
                "preview": str(plan),
                "review": str(approval),
            }
        )
    )
    monkeypatch.setenv("AI_AUTO_RECOVERY_ENABLED", "true")
    monkeypatch.setenv("AI_AUTO_RECOVERY_BUNDLE", str(path))
    driver = Mock(current_package="app", current_activity=".Main")
    element = Mock(text="Apple")
    element.is_displayed.return_value = True
    element.is_enabled.return_value = True
    anchor = Mock()
    anchor.is_displayed.return_value = True
    driver.find_elements.side_effect = lambda strategy, value: (
        [anchor] if value == "heading" else [element]
    )
    return driver, element, anchor, tmp_path


def test_approved(bundle):
    driver, element, _, output = bundle
    assert recover_click(driver, ("id", "old"), output) is element
    element.click.assert_not_called()
    assert list(output.glob("automatic_recovery_*.json"))


def test_disabled(bundle, monkeypatch):
    driver, _, _, output = bundle
    monkeypatch.delenv("AI_AUTO_RECOVERY_ENABLED")
    assert recover_click(driver, ("id", "old"), output) is None
    assert not driver.mock_calls


@pytest.mark.parametrize("change", ["anchor", "identity", "disabled", "screen"])
def test_reject(bundle, change):
    driver, element, anchor, output = bundle
    if change == "anchor":
        anchor.is_displayed.return_value = False
    elif change == "identity":
        element.text = "Wrong"
    elif change == "disabled":
        element.is_enabled.return_value = False
    else:
        driver.current_activity = ".Other"
    with pytest.raises(AIError):
        recover_click(driver, ("id", "old"), output)
    element.click.assert_not_called()


def test_wrong_locator(bundle):
    driver, _, _, output = bundle
    assert recover_click(driver, ("id", "different"), output) is None
    assert not driver.mock_calls
