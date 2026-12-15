import pytest

from ai.enterprise import prepare
from ai.provider import AIError


def draft(**fields):
    return {
        "kind": "defects",
        "items": [{"title": "Demo", "diagnostic": False, "flaky": False, **fields}],
    }


def test_native_priority():
    data = draft(priority="high", native_priority=True)
    assert prepare("azure", data, 0, "QA", "demo")["payload"][-1]["value"] == 2
    assert (
        prepare("linear", data, 0, "12345678-1234-1234-1234-123456789abc", "default")["payload"][
            "variables"
        ]["input"]["priority"]
        == 2
    )
    with pytest.raises(AIError):
        prepare("jira", data, 0, "QA", "demo")
    assert prepare(
        "jira", draft(priority="high", native_priority=True, jira_priority_id="2"), 0, "QA", "demo"
    )["payload"]["fields"]["priority"] == {"id": "2"}


def test_evidence_bound_to_preview(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    root = tmp_path / "reports/defect_evidence"
    root.mkdir(parents=True)
    file = root / "demo.log"
    file.write_text("synthetic")
    data = draft(
        evidence_paths=["demo.log"], application="Demo", environment="qa", test_case_id="1"
    )
    first = prepare("jira", data, 0, "QA", "demo")
    assert "synthetic" not in str(first)
    file.write_text("changed")
    second = prepare("jira", data, 0, "QA", "demo")
    assert first["local_evidence"] != second["local_evidence"]
    assert first["defect_fingerprint"] == second["defect_fingerprint"]
    with pytest.raises((AIError, OSError)):
        prepare("jira", draft(evidence_paths=["../outside.log"]), 0, "QA", "demo")
