from pathlib import Path

import pytest

from utils.application_selection import matches_application


@pytest.mark.parametrize(
    "path,app,expected",
    [
        ("tests/test_welcome_page.py", "cashify", True),
        ("tests/test_welcome_page.py", "proverbial", False),
        ("tests/proverbial/test_home.py", "cashify", False),
        ("tests/proverbial/test_home.py", "proverbial", True),
        ("diagnostics/test_cloud_session.py", "cashify", False),
        ("diagnostics/test_cloud_session.py", "proverbial", True),
        ("diagnostics/test_ai_live_recovery.py", "proverbial", False),
        ("diagnostics/test_ai_live_recovery.py", "cashify", True),
        ("diagnostics/test_ai_healing.py", "proverbial", True),
        ("tests/amazon/test_home.py", "amazon", True),
        ("tests/amazon/test_home.py", "cashify", False),
        ("tests/future_app/test_home.py", "future_app", True),
        ("unknown/test_home.py", "cashify", False),
    ],
)
def test_application_ownership(path, app, expected):
    assert matches_application(Path(path), app) is expected
