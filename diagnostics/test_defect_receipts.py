import pytest

from ai.provider import AIError
from defect_tracking.receipts import ticket_url


@pytest.mark.parametrize(
    ("tracker", "site", "project", "identifier", "expected"),
    [
        ("jira", "demo", "QA", "QA-1", "https://demo.atlassian.net/browse/QA-1"),
        (
            "azure",
            "demo",
            "QA Project",
            1,
            "https://dev.azure.com/demo/QA%20Project/_workitems/edit/1",
        ),
        ("linear", "demo", "team", "QA-1", "https://linear.app/demo/issue/QA-1"),
        ("github", "demo", "repo", 1, "https://github.com/demo/repo/issues/1"),
        ("gitlab", "default", "123", 1, "https://gitlab.com/api/v4/projects/123/issues/1"),
        ("bugzilla", "General", "Demo", 1, "https://bugzilla.mozilla.org/show_bug.cgi?id=1"),
    ],
)
def test_ticket_url(tracker, site, project, identifier, expected):
    assert ticket_url(tracker, site, project, identifier) == expected


def test_invalid_identifier():
    with pytest.raises(AIError):
        ticket_url("github", "demo", "repo", "../1")
    assert ticket_url("linear", "default", "team", "QA-1") is None
