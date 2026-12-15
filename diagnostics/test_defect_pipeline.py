"""Offline end-to-end defect draft and workbook validation."""

import json
import subprocess
import sys

from openpyxl import load_workbook

from defect_tracking.ci import run


def test_populated_defect_pipeline(tmp_path):
    source = tmp_path / "execution.json"
    source.write_text(
        json.dumps(
            {
                "test_results": [
                    {"TestCaseID": "PASS", "Status": "PASSED"},
                    {"TestCaseID": "FAIL", "Status": "FAILED", "TestFile": "tests/test_demo.py"},
                    {
                        "TestCaseID": "DIAG",
                        "Status": "FAILED",
                        "TestFile": "diagnostics/test_failure_retry.py",
                    },
                ]
            }
        )
    )
    drafts = tmp_path / "drafts"
    subprocess.run(
        [sys.executable, "-m", "ai", "defects", "--report", str(source), "--output", str(drafts)],
        check=True,
    )
    output = tmp_path / "export"
    assert run(drafts, output) == 0
    workbook = load_workbook(next(output.glob("*.xlsx")), read_only=True)
    try:
        rows = list(workbook.active.values)
        assert len(rows) == 2
        assert rows[1][0] == "FAIL"
        assert rows[1][2] == "Unconfirmed"
    finally:
        workbook.close()
