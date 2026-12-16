import json
from unittest.mock import Mock

import pytest
from PIL import Image

from ai.evidence_analysis import analyze
from ai.provider import AIError


def test_metadata_only(tmp_path):
    log = tmp_path / "secret.log"
    log.write_text("password=secret NoSuchElementException")
    provider = Mock()
    provider.complete.return_value = json.dumps(
        {"category": "automation", "investigation": "Check locator"}
    )
    result = analyze(log=log, provider=provider)
    assert result["category"] == "automation"
    assert "secret" not in str(provider.complete.call_args)
    assert result["ai_suggestion"]["category"] == "automation"


def test_uniform_image(tmp_path):
    path = tmp_path / "screen.png"
    Image.new("RGB", (20, 30), "white").save(path)
    assert analyze(screenshot=path)["metadata"]["screenshot"] == {
        "width": 20,
        "height": 30,
        "uniform_color": True,
    }


def test_conflicting_signals(tmp_path):
    log = tmp_path / "test.log"
    log.write_text("NoSuchElementException ConnectionRefusedError")
    assert analyze(log=log)["category"] == "unknown"


def test_invalid_ai(tmp_path):
    log = tmp_path / "test.log"
    log.write_text("AssertionError")
    provider = Mock()
    provider.complete.return_value = '{"category":"confirmed"}'
    with pytest.raises(AIError):
        analyze(log=log, provider=provider)


def test_missing_evidence():
    with pytest.raises(AIError):
        analyze()
