import json
from unittest.mock import MagicMock, patch

import pytest

from ai.advanced import review
from ai.enterprise import prepare, submit
from ai.provider import AIError


@pytest.mark.parametrize(
    "tracker,site,project,env,result,identifier",
    [
        (
            "linear",
            "default",
            "12345678-1234-1234-1234-123456789abc",
            "LINEAR_API_KEY",
            {"data": {"issueCreate": {"success": True, "issue": {"identifier": "QA-1"}}}},
            "QA-1",
        ),
        ("github", "example", "demo", "GITHUB_TOKEN", {"number": 1}, 1),
        ("gitlab", "default", "123", "GITLAB_TOKEN", {"iid": 2}, 2),
        ("bugzilla", "General", "Demo", "BUGZILLA_API_KEY", {"id": 3}, 3),
    ],
)
def test_provider(tracker, site, project, env, result, identifier, tmp_path, monkeypatch):
    draft = {
        "kind": "defects",
        "items": [{"diagnostic": False, "flaky": False, "title": "Synthetic"}],
    }
    source = tmp_path / "draft.json"
    source.write_text(json.dumps(draft))
    args = (tracker, source, 0, project, site, None, tmp_path)
    with patch("ai.enterprise.build_opener") as opener:
        preview = submit(*args)
        opener.assert_not_called()
        approval = review(preview, "approved", "QA", tmp_path)
        with pytest.raises(AIError):
            submit(*args, execute=True)
        monkeypatch.setenv(env, "fake-test-token")
        response = MagicMock()
        response.__enter__.return_value.read.return_value = json.dumps(result).encode()
        opener.return_value.open.return_value = response
        ledger = submit(*args, approval=(preview, approval), execute=True)
        assert json.loads(ledger.read_text())["id"] == identifier
        request = opener.return_value.open.call_args.args[0]
        assert request.full_url == prepare(tracker, draft, 0, project, site)["url"]
        with pytest.raises(AIError):
            submit(*args, approval=(preview, approval), execute=True)
        assert opener.call_count == 1
