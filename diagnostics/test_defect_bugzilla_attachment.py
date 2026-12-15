import base64
import json
from unittest.mock import MagicMock

import pytest

from ai.advanced import review
from ai.provider import AIError
from defect_tracking import attachments as a
from defect_tracking.configuration import TrackerConfig


@pytest.mark.parametrize("response,success", [(b'{"ids":[123]}', True), (b'{"ids":[]}', False)])
def test_bugzilla_attachment(tmp_path, monkeypatch, response, success):
    root = tmp_path / "evidence"
    root.mkdir()
    (root / "test.log").write_bytes(b"synthetic")
    monkeypatch.setattr(a, "ROOT", root)
    monkeypatch.setattr(a, "status", lambda *args: {"id": "1"})
    monkeypatch.setattr(a, "headers_for", lambda *args: {})
    opener = MagicMock()
    opener.open.return_value.__enter__.return_value.read.return_value = response
    monkeypatch.setattr(a, "build_opener", lambda *args: opener)
    config = TrackerConfig(True, "bugzilla", "General", "Demo")
    preview = a.preview(config, "1", "test.log", tmp_path)
    approval = review(preview, "approved", "QA", tmp_path)
    if success:
        receipt = a.execute(config, "1", "test.log", preview, approval, tmp_path)
        assert json.loads(receipt.read_text())["attachment_id"] == "123"
    else:
        with pytest.raises(AIError, match="uncertain"):
            a.execute(config, "1", "test.log", preview, approval, tmp_path)
    request = opener.open.call_args.args[0]
    assert request.full_url == "https://bugzilla.mozilla.org/rest/bug/1/attachment"
    assert base64.b64decode(json.loads(request.data)["data"]) == b"synthetic"
    with pytest.raises(AIError, match="already attempted"):
        a.execute(config, "1", "test.log", preview, approval, tmp_path)
    assert opener.open.call_count == 1
