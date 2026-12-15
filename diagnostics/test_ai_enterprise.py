import json

import pytest

from ai.enterprise import prepare, submit
from ai.provider import AIError


def draft():
    return {
        "kind": "defects",
        "items": [
            {
                "diagnostic": False,
                "flaky": False,
                "test_case_id": "DEMO-1",
                "title": "Synthetic failure",
            }
        ],
    }


def test_payloads():
    assert (
        prepare("jira", draft(), 0, "DEMO", "example")["payload"]["fields"]["project"]["key"]
        == "DEMO"
    )
    assert "$Bug" in prepare("azure", draft(), 0, "Demo Project", "example")["url"]


def test_preview_and_gate(tmp_path):
    source = tmp_path / "draft.json"
    source.write_text(json.dumps(draft()))
    args = ("jira", source, 0, "DEMO", "example", None, tmp_path)
    assert json.loads(submit(*args).read_text())["kind"] == "submission_preview"
    with pytest.raises(AIError):
        submit(*args, execute=True)


def test_exclusions():
    data = draft()
    data["items"][0]["diagnostic"] = True
    with pytest.raises(AIError):
        prepare("jira", data, 0, "DEMO", "example")
