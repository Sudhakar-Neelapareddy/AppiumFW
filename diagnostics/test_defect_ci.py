import json

from openpyxl import load_workbook

from defect_tracking.ci import run


def test_ci_export(tmp_path):
    source = tmp_path / "drafts"
    source.mkdir()
    (source / "defects_demo.json").write_text(
        json.dumps({"kind": "defects", "items": [{"test_case_id": "DEMO", "title": "=1+1"}]})
    )
    output = tmp_path / "output"
    assert run(source, output) == 0
    sheet = load_workbook(next(output.glob("*.xlsx"))).active
    assert sheet["B2"].value == "=1+1"
    assert sheet["B2"].data_type == "s"


def test_ci_rejects_ambiguous_drafts(tmp_path):
    assert run(tmp_path, tmp_path / "output") == 1
    for name in ("a", "b"):
        (tmp_path / f"defects_{name}.json").write_text("{}")
    assert run(tmp_path, tmp_path / "output") == 1
