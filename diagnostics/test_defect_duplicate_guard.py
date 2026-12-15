import json
from unittest.mock import patch

import pytest

from ai.provider import AIError
from defect_tracking.configuration import TrackerConfig
from defect_tracking.manager import dispatch


@pytest.mark.parametrize(
    "result,blocked",
    [({"candidates": [{"id": "1"}]}, True), ({"candidates": []}, False), ({}, True)],
)
def test_remote_guard(tmp_path, result, blocked):
    config = TrackerConfig(True, "github", "example", "demo", remote_duplicate_check=True)
    source = tmp_path / "draft.json"
    source.write_text(json.dumps({"kind": "defects", "items": [{"title": "Failure"}]}))
    with (
        patch("defect_tracking.duplicate_guard.search", return_value=result),
        patch("defect_tracking.manager.submit") as submit,
    ):
        if blocked:
            with pytest.raises(AIError):
                dispatch(config, source, tmp_path, approval=(source, source), execute=True)
            submit.assert_not_called()
        else:
            dispatch(config, source, tmp_path, approval=(source, source), execute=True)
            submit.assert_called_once()


def test_preview_never_searches(tmp_path):
    config = TrackerConfig(True, "github", "example", "demo", remote_duplicate_check=True)
    with (
        patch("defect_tracking.duplicate_guard.search") as search,
        patch("defect_tracking.manager.submit"),
    ):
        dispatch(config, tmp_path / "draft.json", tmp_path)
        search.assert_not_called()
