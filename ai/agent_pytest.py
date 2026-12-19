"""Internal pytest bridge: machine-readable collection and exact execution guard."""

import json
import os
import re
from pathlib import Path

from utils.suite_manager import matches_suite


def catalogue(session):
    suite = session.config.getoption("--suite")
    rows = []
    for item in session.items:
        if not item.nodeid.startswith("tests/") or not matches_suite(item, suite):
            raise ValueError("Agent collection includes a disallowed test")
        marker = item.get_closest_marker("test_case_id")
        identifier = (
            str(marker.kwargs.get("id", marker.args[0] if marker.args else "UNMAPPED"))
            if marker
            else "UNMAPPED"
        )
        if not marker:
            match = re.search(r"TC_\d+", item.nodeid, re.IGNORECASE)
            if match:
                identifier = match.group().upper()
        rows.append(
            {
                "nodeid": item.nodeid,
                "test_case_id": identifier,
                "priority": next(
                    (
                        rank
                        for rank in ("critical", "high", "medium", "low")
                        if item.get_closest_marker(rank)
                    ),
                    "unspecified",
                ),
            }
        )
    return rows


def pytest_collection_finish(session):
    import pytest

    path = os.getenv("APPIUMFW_AGENT_COLLECTION")
    if not path:
        raise pytest.UsageError("Agent collection receipt path required")
    try:
        rows = catalogue(session)
        expected = os.getenv("APPIUMFW_AGENT_EXPECTED")
        if not session.config.option.collectonly:
            if not expected:
                raise ValueError("Approved node list required")
            nodes = json.loads(Path(expected).read_text(encoding="utf-8"))
            actual = [row["nodeid"] for row in rows]
            if len(actual) != len(nodes) or set(actual) != set(nodes):
                raise ValueError("Collected tests differ from approved execution plan")
        Path(path).write_text(
            json.dumps(
                {
                    "tests": rows,
                    "run_id": getattr(session.config, "appiumfw_run_id", None),
                }
            ),
            encoding="utf-8",
        )
    except (ValueError, OSError, TypeError, KeyError) as error:
        raise pytest.UsageError(str(error)) from error
