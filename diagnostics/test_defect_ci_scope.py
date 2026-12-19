"""Offline checks for run-scoped Jenkins defect export."""

import json
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from openpyxl import load_workbook

from defect_tracking.ci import run_report


class TestScopedDefectExport(unittest.TestCase):
    def setUp(self):
        self.directory = TemporaryDirectory()
        self.addCleanup(self.directory.cleanup)
        self.root = Path(self.directory.name) / "reports"
        self.run_id = "a" * 32
        self.report = self.root / "cashify" / "json" / self.run_id / "execution_results_demo.json"
        self.write_report(application="cashify", run_id=self.run_id)

    def write_report(self, **data):
        self.report.parent.mkdir(parents=True, exist_ok=True)
        self.report.write_text(json.dumps(data), encoding="utf-8")

    def draft(self, app="cashify", run_id=None, filename="defects_demo.json", items=None):
        path = self.root / app / "ai_drafts" / (run_id or self.run_id) / filename
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(
            json.dumps({"kind": "defects", "items": [] if items is None else items}),
            encoding="utf-8",
        )

    def test_only_current_run_exported(self):
        self.draft(items=[{"test_case_id": "TC_004", "title": "=1+1"}])
        self.draft(app="amazon")
        self.draft(run_id="b" * 32)
        self.assertEqual(run_report(self.report, "cashify", self.root), 0)
        output = self.root / "cashify" / "defect_tracking" / self.run_id
        files = list(self.root.rglob("*.xlsx"))
        self.assertEqual(files, list(output.glob("*.xlsx")))
        self.assertEqual(len(files), 1)
        workbook = load_workbook(files[0])
        self.addCleanup(workbook.close)
        self.assertEqual(workbook.active["A2"].value, "TC_004")
        self.assertEqual(workbook.active["B2"].value, "=1+1")
        self.assertEqual(workbook.active["B2"].data_type, "s")

    def test_empty_draft_exports_header_only(self):
        self.draft()
        self.assertEqual(run_report(self.report, "cashify", self.root), 0)
        workbook = load_workbook(next(self.root.rglob("*.xlsx")))
        self.addCleanup(workbook.close)
        self.assertEqual(workbook.active.max_row, 1)

    def test_missing_current_draft_does_not_export_stale_drafts(self):
        self.draft(app="amazon")
        self.draft(run_id="b" * 32)
        self.assertEqual(run_report(self.report, "cashify", self.root), 1)
        self.assertFalse(list(self.root.rglob("*.xlsx")))

    def test_ambiguous_current_drafts_rejected(self):
        self.draft()
        self.draft(filename="defects_second.json")
        self.assertEqual(run_report(self.report, "cashify", self.root), 1)
        self.assertFalse(list(self.root.rglob("*.xlsx")))

    def test_invalid_report_scope_rejected(self):
        self.draft()
        for data in (
            {"application": "amazon", "run_id": self.run_id},
            {"application": "cashify"},
            {"application": "cashify", "run_id": "../other"},
            {"run_id": self.run_id},
        ):
            with self.subTest(data=data):
                self.write_report(**data)
                self.assertEqual(run_report(self.report, "cashify", self.root), 1)
        self.assertFalse(list(self.root.rglob("*.xlsx")))
