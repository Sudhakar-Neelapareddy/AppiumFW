import pytest

from ai.enterprise import prepare
from ai.provider import AIError
from defect_tracking.details import defect_fingerprint, evidence_manifest


def test_details_in_all_previews():
    item = {
        "diagnostic": False,
        "flaky": False,
        "title": "Demo",
        "severity": "high",
        "steps": "Open demo",
    }
    draft = {"kind": "defects", "items": [item]}
    for tracker, site, project in [
        ("jira", "demo", "QA"),
        ("azure", "demo", "QA"),
        ("linear", "default", "12345678-1234-1234-1234-123456789abc"),
        ("github", "demo", "QA"),
        ("gitlab", "default", "123"),
        ("bugzilla", "General", "QA"),
    ]:
        payload = str(prepare(tracker, draft, 0, project, site)["payload"])
        assert "Severity: high" in payload
        assert "Steps: Open demo" in payload


def test_invalid_priority():
    with pytest.raises(AIError):
        prepare(
            "jira",
            {
                "kind": "defects",
                "items": [{"diagnostic": False, "flaky": False, "priority": "unknown"}],
            },
            0,
            "QA",
            "demo",
        )


def test_manifest(tmp_path):
    root = tmp_path / "evidence"
    root.mkdir()
    (root / "demo.log").write_text("synthetic")
    (tmp_path / "outside.log").write_text("outside")
    assert evidence_manifest(root, ["demo.log"])[0]["bytes"] == 9
    with pytest.raises(AIError):
        evidence_manifest(root, ["../outside.log"])


def test_fingerprint():
    item = {"application": "Demo", "environment": "QA", "test_case_id": "1", "title": "Failure"}
    assert defect_fingerprint(item) == defect_fingerprint({**item, "title": " failure "})
    assert defect_fingerprint(item) != defect_fingerprint({**item, "environment": "prod"})
