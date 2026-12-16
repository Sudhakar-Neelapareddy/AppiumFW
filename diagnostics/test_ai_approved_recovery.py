from unittest.mock import Mock

import pytest

from ai.advanced import review, save_draft
from ai.approved_recovery import preview, recover
from ai.provider import AIError


@pytest.fixture
def setup(tmp_path):
    draft = save_draft(
        tmp_path, "runtime_healing", {"candidates": [{"strategy": "id", "value": "new"}]}
    )
    plan = preview(draft, 0, "app", ".Main", "Welcome", tmp_path)
    approval = review(plan, "approved", "QA", tmp_path)
    driver = Mock(current_package="app", current_activity=".Main")
    element = Mock(text="Welcome")
    element.is_displayed.return_value = True
    driver.find_elements.return_value = [element]
    return driver, element, draft, plan, approval, tmp_path


def test_recover(setup):
    driver, element, *args = setup
    assert recover(driver, *args) is element
    element.click.assert_not_called()
    assert list(args[-1].glob("recovery_audit_*.json"))


@pytest.mark.parametrize(
    "change", ["screen", "text", "duplicate", "hidden", "draft", "preview", "rejected"]
)
def test_reject(setup, change):
    driver, element, draft, plan, approval, output = setup
    if change == "screen":
        driver.current_activity = ".Other"
    elif change == "text":
        element.text = "Wrong"
    elif change == "duplicate":
        driver.find_elements.return_value = [element, element]
    elif change == "hidden":
        element.is_displayed.return_value = False
    elif change == "draft":
        draft.write_text(draft.read_text() + " ")
    elif change == "preview":
        plan.write_text(plan.read_text() + " ")
    else:
        approval = review(plan, "rejected", "QA", output)
    with pytest.raises(AIError):
        recover(driver, draft, plan, approval, output)
    element.click.assert_not_called()
