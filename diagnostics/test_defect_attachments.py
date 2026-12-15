import json
from unittest.mock import MagicMock

import pytest

from ai.advanced import review
from ai.provider import AIError
from defect_tracking import attachments as a
from defect_tracking.configuration import TrackerConfig


@pytest.fixture
def setup(tmp_path, monkeypatch):
    root = tmp_path / "evidence"
    root.mkdir()
    (root / "test.log").write_text("synthetic")
    monkeypatch.setattr(a, "ROOT", root)
    monkeypatch.setattr(a, "status", lambda *args: {"id": "QA-1"})
    monkeypatch.setattr(a, "headers_for", lambda *args: {})
    opener = MagicMock()
    opener.open.return_value.__enter__.return_value.read.return_value = (
        b'[{"id":"123","filename":"test.log"}]'
    )
    monkeypatch.setattr(a, "build_opener", lambda *args: opener)
    return TrackerConfig(True, "jira", "example", "QA"), root, opener


def test_upload(tmp_path, setup):
    config, root, opener = setup
    preview = a.preview(config, "QA-1", "test.log", tmp_path)
    approval = review(preview, "approved", "QA", tmp_path)
    receipt = a.execute(config, "QA-1", "test.log", preview, approval, tmp_path)
    assert json.loads(receipt.read_text())["attachment_id"] == "123"
    assert b"synthetic" in opener.open.call_args.args[0].data
    with pytest.raises(AIError, match="already attempted"):
        a.execute(config, "QA-1", "test.log", preview, approval, tmp_path)
    assert opener.open.call_count == 1


def test_changed(tmp_path, setup):
    config, root, opener = setup
    preview = a.preview(config, "QA-1", "test.log", tmp_path)
    approval = review(preview, "approved", "QA", tmp_path)
    (root / "test.log").write_text("changed")
    with pytest.raises(AIError, match="changed"):
        a.execute(config, "QA-1", "test.log", preview, approval, tmp_path)
    opener.open.assert_not_called()


def test_rejected(tmp_path, setup):
    config, root, opener = setup
    preview = a.preview(config, "QA-1", "test.log", tmp_path)
    approval = review(preview, "rejected", "QA", tmp_path)
    with pytest.raises(AIError, match="approval"):
        a.execute(config, "QA-1", "test.log", preview, approval, tmp_path)
    opener.open.assert_not_called()


def test_outside(tmp_path, setup):
    config, root, opener = setup
    (tmp_path / "outside.log").write_text("synthetic")
    with pytest.raises(AIError, match="outside"):
        a.preview(config, "QA-1", "../outside.log", tmp_path)
    opener.open.assert_not_called()


def test_size(tmp_path, setup, monkeypatch):
    config, root, opener = setup
    monkeypatch.setattr(a, "LIMIT", 2)
    with pytest.raises(AIError, match="size"):
        a.preview(config, "QA-1", "test.log", tmp_path)
    opener.open.assert_not_called()
