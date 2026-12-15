import json
from unittest.mock import MagicMock

import pytest

from ai.advanced import review
from ai.provider import AIError
from defect_tracking import reopen
from defect_tracking.configuration import TrackerConfig


@pytest.mark.parametrize(
    "provider,project,method,key,state",
    [
        ("github", "repo", "PATCH", "number", "open"),
        ("gitlab", "123", "PUT", "iid", "opened"),
    ],
)
def test_reopen(tmp_path, monkeypatch, provider, project, method, key, state):
    config = TrackerConfig(True, provider, "example", project)
    monkeypatch.setattr(reopen, "status", lambda *a: {"id": "42", "status": "closed"})
    monkeypatch.setattr(reopen, "headers_for", lambda *a: {})
    opener = MagicMock()
    opener.open.return_value.__enter__.return_value.read.return_value = json.dumps(
        {key: 42, "state": state}
    ).encode()
    monkeypatch.setattr(reopen, "build_opener", lambda *a: opener)
    preview = reopen.preview(config, "42", tmp_path)
    approval = review(preview, "approved", "QA", tmp_path)
    receipt = reopen.execute(config, "42", preview, approval, tmp_path)
    assert json.loads(receipt.read_text())["result"] == "reopened"
    assert opener.open.call_args.args[0].method == method
    with pytest.raises(AIError, match="already attempted"):
        reopen.execute(config, "42", preview, approval, tmp_path)
    assert opener.open.call_count == 1


def test_rejected_review(tmp_path, monkeypatch):
    config = TrackerConfig(True, "github", "example", "repo")
    monkeypatch.setattr(reopen, "status", lambda *a: {"id": "42", "status": "closed"})
    preview = reopen.preview(config, "42", tmp_path)
    approval = review(preview, "rejected", "QA", tmp_path)
    with pytest.raises(AIError, match="Approval"):
        reopen.execute(config, "42", preview, approval, tmp_path)


def test_unsupported_provider(tmp_path):
    with pytest.raises(AIError, match="not supported"):
        reopen.preview(TrackerConfig(True, "jira", "example", "QA"), "QA-1", tmp_path)
