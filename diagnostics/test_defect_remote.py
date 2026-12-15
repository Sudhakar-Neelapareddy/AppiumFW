import pytest

from ai.provider import AIError
from defect_tracking import remote
from defect_tracking.configuration import TrackerConfig


@pytest.mark.parametrize(
    ("provider", "site", "project", "identifier", "response"),
    [
        (
            "jira",
            "demo",
            "QA",
            "QA-1",
            {"fields": {"project": {"key": "QA"}, "status": {"name": "Open"}}},
        ),
        (
            "azure",
            "demo",
            "QA",
            "1",
            {"fields": {"System.TeamProject": "QA", "System.State": "Open"}},
        ),
        (
            "linear",
            "demo",
            "team",
            "QA-1",
            {"data": {"issue": {"team": {"id": "team"}, "state": {"name": "Open"}}}},
        ),
        ("github", "demo", "repo", "1", {"state": "Open"}),
        ("gitlab", "default", "123", "1", {"state": "Open"}),
        (
            "bugzilla",
            "General",
            "Demo",
            "1",
            {"bugs": [{"product": "Demo", "component": "General", "status": "Open"}]},
        ),
    ],
)
def test_status(monkeypatch, provider, site, project, identifier, response):
    monkeypatch.setattr(remote, "request_json", lambda *args: response)
    assert (
        remote.status(TrackerConfig(True, provider, site, project), identifier)["status"] == "Open"
    )


@pytest.mark.parametrize(
    ("provider", "project", "key"), [("github", "repo", "number"), ("gitlab", "123", "iid")]
)
def test_search(monkeypatch, provider, project, key):
    monkeypatch.setattr(
        remote,
        "request_json",
        lambda *args: [{key: 1, "title": "Example"}, {key: 2, "title": "Other"}],
    )
    result = remote.search(TrackerConfig(True, provider, "demo", project), "example")
    assert len(result["candidates"]) == 1
    assert not result["complete"]


def test_disabled():
    with pytest.raises(AIError):
        remote.status(TrackerConfig(False, "github", "demo", "repo"), "1")


def test_wrong_project(monkeypatch):
    monkeypatch.setattr(
        remote,
        "request_json",
        lambda *args: {"fields": {"project": {"key": "OTHER"}, "status": {"name": "Open"}}},
    )
    with pytest.raises(AIError):
        remote.status(TrackerConfig(True, "jira", "demo", "QA"), "QA-1")
