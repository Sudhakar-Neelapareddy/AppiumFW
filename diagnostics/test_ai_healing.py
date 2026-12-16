import json
from unittest.mock import Mock

import pytest

from ai.healing import plan, validate_live
from ai.provider import AIError


@pytest.fixture
def snapshot(tmp_path):
    path = tmp_path / "ui.xml"
    path.write_text(
        '<hierarchy><node text="Secret target" resource-id="private:id/a" content-desc="Private label"/><node resource-id="duplicate"/><node resource-id="duplicate"/></hierarchy>'
    )
    return path


def test_local(snapshot):
    result = plan(snapshot, "Secret target")
    assert result["candidates"][0]["strategy"] == "id"
    assert len(result["candidates"]) == 2
    assert not plan(snapshot, "missing")["candidates"]


def test_ai_privacy(snapshot):
    provider = Mock()
    provider.complete.return_value = "[1,0]"
    result = plan(snapshot, "Secret target", provider)
    assert result["candidates"][0]["strategy"] == "accessibility id"
    sent = json.dumps(provider.complete.call_args.args)
    assert "Secret target" not in sent and "Private label" not in sent and "private:id" not in sent


@pytest.mark.parametrize("response", ["[0,0]", "[true,0]", "[0,2]", "{}"])
def test_invalid_ranking(snapshot, response):
    provider = Mock()
    provider.complete.return_value = response
    with pytest.raises(AIError):
        plan(snapshot, "Secret target", provider)


def test_live_read_only():
    driver = Mock()
    element = Mock()
    element.is_displayed.return_value = True
    driver.find_elements.return_value = [element]
    candidate = {"strategy": "id", "value": "sample"}
    assert validate_live(driver, candidate) == {
        "matches": 1,
        "unique_visible": True,
        "identity_verified": False,
    }
    driver.find_elements.return_value = [element, element]
    assert not validate_live(driver, candidate)["unique_visible"]
    element.click.assert_not_called()
