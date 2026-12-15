import json
from pathlib import Path
from unittest.mock import patch

import pytest
from openpyxl import load_workbook

from ai.provider import AIError
from defect_tracking.configuration import TrackerConfig
from defect_tracking.manager import dispatch, export_excel


def test_default_disabled(tmp_path):
    config = TrackerConfig.load(Path("config/defect_tracking.ini"))
    assert not config.enabled
    with patch("defect_tracking.manager.submit") as submit:
        with pytest.raises(AIError):
            dispatch(config, tmp_path / "draft.json", tmp_path)
        submit.assert_not_called()


def test_configured_dispatch(tmp_path):
    path = tmp_path / "config.ini"
    path.write_text(
        "[defect_tracking]\nenabled=true\nprovider=github\n[github]\nsite=example\nproject=demo\n"
    )
    config = TrackerConfig.load(path)
    source = tmp_path / "draft.json"
    with patch("defect_tracking.manager.submit") as submit:
        dispatch(config, source, tmp_path)
        submit.assert_called_once_with(
            "github", source, 0, "demo", "example", None, tmp_path, None, False
        )


def test_excel_formula_safe(tmp_path):
    source = tmp_path / "draft.json"
    source.write_text(json.dumps({"kind": "defects", "items": [{"title": "=1+1"}]}))
    path = export_excel(source, tmp_path)
    sheet = load_workbook(path).active
    assert sheet["B2"].value == "=1+1"
    assert sheet["B2"].data_type == "s"


def test_invalid_config(tmp_path):
    path = tmp_path / "config.ini"
    path.write_text("[defect_tracking]\nenabled=true\nprovider=jira\n")
    with pytest.raises(AIError):
        TrackerConfig.load(path)
