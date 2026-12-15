import pytest

from defect_tracking import remote
from defect_tracking.configuration import TrackerConfig


@pytest.mark.parametrize(
    ("provider", "project", "responses"),
    [
        ("jira", "QA", [{"issues": [{"key": "QA-1", "fields": {"summary": "Example"}}]}]),
        (
            "azure",
            "QA",
            [
                {"workItems": [{"id": 1}]},
                {
                    "value": [
                        {"id": 1, "fields": {"System.Title": "Example", "System.TeamProject": "QA"}}
                    ]
                },
            ],
        ),
        (
            "linear",
            "team",
            [
                {
                    "data": {
                        "team": {"issues": {"nodes": [{"identifier": "QA-1", "title": "Example"}]}}
                    }
                }
            ],
        ),
        ("bugzilla", "QA", [{"bugs": [{"id": 1, "summary": "Example"}]}]),
    ],
)
def test_extended_search(monkeypatch, provider, project, responses):
    replies = iter(responses)
    monkeypatch.setattr(remote, "request_json", lambda *args: next(replies))
    result = remote.search(TrackerConfig(True, provider, "demo", project), "example")
    assert len(result["candidates"]) == 1
    assert not result["complete"]
    assert not result["automatic_submission_allowed"]


def test_disabled_message(capsys, monkeypatch, tmp_path):
    from defect_tracking.__main__ import main

    config = tmp_path / "tracker.ini"
    config.write_text(
        "[defect_tracking]\nenabled=false\nprovider=excel\nsubmission_mode=approval\n"
    )
    monkeypatch.setattr(
        "sys.argv", ["defect_tracking", "status", "--issue-id", "QA-1", "--config", str(config)]
    )
    assert main() == 1
    assert "Enable an external provider" in capsys.readouterr().out
