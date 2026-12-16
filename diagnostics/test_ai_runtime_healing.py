import json
from unittest.mock import Mock

import pytest

from ai.runtime_healing import recommend


def test_disabled(monkeypatch, tmp_path):
    monkeypatch.delenv("AI_HEALING_ENABLED", raising=False)
    driver = Mock()
    assert recommend(driver, ("id", "old"), tmp_path) is None
    assert not list(tmp_path.iterdir())
    assert not driver.mock_calls


def test_local_recommendation(monkeypatch, tmp_path):
    monkeypatch.setenv("AI_HEALING_ENABLED", "true")
    driver = Mock(page_source='<root><node text="old" resource-id="new" /></root>')
    result = json.loads(recommend(driver, ("id", "old"), tmp_path).read_text())
    assert result["candidates"][0]["value"] == "new"
    assert result["original_failure_preserved"] is True
    assert result["review_status"] == "Pending QA review"
    assert not driver.mock_calls


def test_unsupported(monkeypatch, tmp_path):
    monkeypatch.setenv("AI_HEALING_ENABLED", "true")
    assert recommend(Mock(), ("xpath", "//node"), tmp_path) is None


def test_wait_preserves_failure(monkeypatch):
    selenium = pytest.importorskip("selenium.common.exceptions")
    from ai.runtime_healing import wait_with_recommendation

    failure = selenium.TimeoutException("original")
    wait = Mock()
    wait.until.side_effect = failure
    monkeypatch.setattr("ai.runtime_healing.recommend", Mock(side_effect=RuntimeError))
    with pytest.raises(selenium.TimeoutException) as caught:
        wait_with_recommendation(wait, Mock(), Mock(), ("id", "old"), Mock())
    assert caught.value is failure
