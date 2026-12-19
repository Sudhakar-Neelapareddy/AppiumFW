"""Offline checks with real SQLite and a mock live device."""

import json
import os
import sqlite3
import subprocess
import sys
import tempfile
import unittest
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from unittest.mock import Mock, patch

from ai.advanced import review, save_draft
from ai.approved_recovery import preview
from ai.automatic_recovery import recover_click
from ai.provider import AIError
from ai.recovery_memory import RecoveryMemory, _scope

PACKAGE = "com.reglobe.cashify"
LOCATOR = ("id", "old")


class RecoveryMemoryTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)
        self.db = self.root / "memory.sqlite3"
        self.out = self.root / "audit"
        self.memory = RecoveryMemory(self.db)
        self.scope = _scope("cashify", "qa", PACKAGE, ".Main", LOCATOR)
        self.draft = save_draft(
            self.root,
            "runtime_healing",
            {
                "target": "old",
                "failed_strategy": "id",
                "candidates": [{"strategy": "id", "value": "new"}],
            },
        )
        self.plan = preview(self.draft, 0, PACKAGE, ".Main", "Apple", self.root)
        self.approval = review(self.plan, "approved", "QA reviewer", self.root)
        self.bundle = self.root / "bundle.json"
        self.bundle.write_text(
            json.dumps(
                {
                    "action": "click",
                    "locator": list(LOCATOR),
                    "screen_anchor": ["id", "heading"],
                    "draft": str(self.draft),
                    "preview": str(self.plan),
                    "review": str(self.approval),
                }
            )
        )
        self.element = Mock(text="Apple")
        self.anchor = Mock()
        self.element.is_displayed.return_value = True
        self.element.is_enabled.return_value = True
        self.anchor.is_displayed.return_value = True
        self.driver = Mock(current_package=PACKAGE, current_activity=".Main")
        self.driver.find_elements.side_effect = lambda strategy, value: {
            "heading": [self.anchor],
            "new": [self.element],
        }.get(value, [])
        env = patch.dict(
            os.environ,
            {
                "AI_AUTO_RECOVERY_ENABLED": "true",
                "AI_AUTO_RECOVERY_BUNDLE": "",
                "AI_RECOVERY_MEMORY_ENABLED": "true",
                "AI_RECOVERY_MEMORY_DB": str(self.db),
                "AI_LIVE_MEMORY_PHASE": "",
            },
        )
        env.start()
        self.addCleanup(env.stop)
        from config.config_reader import config

        previous = config.config
        config.load_configuration(application="cashify", environment="qa")
        self.addCleanup(setattr, config, "config", previous)

    def register(self, **kwargs):
        return self.memory.register(
            self.bundle, application="cashify", environment="qa", package=PACKAGE, **kwargs
        )

    def recover(self):
        return recover_click(self.driver, LOCATOR, self.out)

    def test_persistence_after_original_files_removed(self):
        entry = self.register()
        for file in (self.draft, self.plan, self.approval, self.bundle):
            file.unlink()
        self.assertIs(self.recover(), self.element)
        self.element.click.assert_not_called()
        row = RecoveryMemory(self.db).entries()[0]
        self.assertEqual(row["validations"], 1)
        self.assertEqual(row["id"], entry)
        audit = json.loads(next(self.out.glob("automatic_recovery_*.json")).read_text())
        self.assertEqual(audit["source"], "memory")
        self.assertEqual(audit["memory_id"], entry)

    def test_two_flags_required(self):
        self.register()
        for flag in ("AI_AUTO_RECOVERY_ENABLED", "AI_RECOVERY_MEMORY_ENABLED"):
            with patch.dict(os.environ, {flag: "false"}):
                self.assertIsNone(self.recover())
        self.driver.find_elements.assert_not_called()

    def test_no_database_created_by_disabled_recovery(self):
        with patch.dict(os.environ, {"AI_RECOVERY_MEMORY_ENABLED": "false"}):
            self.assertIsNone(self.recover())
        self.assertFalse(self.db.exists())

    def test_mismatched_scope(self):
        self.register()
        for app, env, package, activity, locator in (
            ("amazon", "qa", PACKAGE, ".Main", LOCATOR),
            ("cashify", "staging", PACKAGE, ".Main", LOCATOR),
            ("cashify", "qa", "another.package", ".Main", LOCATOR),
            ("cashify", "qa", PACKAGE, ".Other", LOCATOR),
            ("cashify", "qa", PACKAGE, ".Main", ("id", "different")),
        ):
            self.assertIsNone(self.memory.lookup(_scope(app, env, package, activity, locator)))

    def test_wrong_screen_is_miss(self):
        self.register()
        self.driver.current_activity = ".Other"
        self.assertIsNone(self.recover())

    def test_missing_anchor_is_miss(self):
        self.register()
        self.anchor.is_displayed.return_value = False
        self.assertIsNone(self.recover())
        self.assertEqual(self.memory.entries()[0]["rejections"], 0)

    def test_original_present_is_miss(self):
        self.register()
        self.driver.find_elements.side_effect = None
        self.driver.find_elements.return_value = [self.anchor]
        self.assertIsNone(self.recover())

    def test_quarantine_after_three_rejections(self):
        entry = self.register()
        self.element.text = "Wrong"
        for _ in range(3):
            with self.assertRaises(AIError):
                self.recover()
        self.element.text = "Apple"
        self.assertIsNone(self.recover())
        self.assertEqual(self.memory.entries()[0]["state"], "quarantined")
        self.assertEqual(self.memory.entries()[0]["rejections"], 3)
        self.assertEqual(self.memory.events(entry)[-1]["event"], "quarantined")

    def test_success_resets_consecutive_count(self):
        self.register()
        self.element.text = "Wrong"
        with self.assertRaises(AIError):
            self.recover()
        self.element.text = "Apple"
        self.assertIs(self.recover(), self.element)
        self.assertEqual(self.memory.entries()[0]["consecutive_rejections"], 0)

    def test_explicit_bundle_takes_precedence_without_fallback(self):
        self.register()
        with patch.dict(os.environ, {"AI_AUTO_RECOVERY_BUNDLE": str(self.root / "missing")}):
            with self.assertRaises(FileNotFoundError):
                self.recover()
        self.assertEqual(self.memory.entries()[0]["validations"], 0)

    def test_revocation_and_reapproval(self):
        entry = self.register()
        self.memory.revoke(entry)
        self.assertIsNone(self.recover())
        second = self.register()
        self.assertNotEqual(entry, second)
        self.assertIs(self.recover(), self.element)

    def test_active_duplicate_rejected(self):
        self.register()
        with self.assertRaises(AIError):
            self.register()

    def test_tampered_source_rejected_at_registration(self):
        self.plan.write_text(self.plan.read_text() + " ")
        with self.assertRaises(AIError):
            self.register()

    def test_tampered_database_rejected(self):
        entry = self.register()
        with sqlite3.connect(self.db) as db:
            db.execute("UPDATE approvals SET payload=? WHERE id=?", (b"{}", entry))
        with self.assertRaises(AIError):
            self.recover()

    def test_diagnostic_entries_not_used_in_normal_execution(self):
        self.register(diagnostic=True)
        self.assertIsNone(self.recover())
        with patch.dict(os.environ, {"AI_LIVE_MEMORY_PHASE": "reuse"}):
            self.assertIs(self.recover(), self.element)

    def test_new_candidate_duplicate_rejected(self):
        self.register()
        self.driver.find_elements.side_effect = lambda strategy, value: {
            "heading": [self.anchor],
            "new": [self.element, self.element],
        }.get(value, [])
        with self.assertRaises(AIError):
            self.recover()

    def test_disabled_candidate_rejected(self):
        self.register()
        self.element.is_enabled.return_value = False
        with self.assertRaises(AIError):
            self.recover()

    def test_infrastructure_exception_does_not_penalize(self):
        self.register()

        def find(strategy, value):
            if value == "new":
                raise ConnectionError("lost session")
            return [self.anchor] if value == "heading" else []

        self.driver.find_elements.side_effect = find
        with self.assertRaises(ConnectionError):
            self.recover()
        self.assertEqual(self.memory.entries()[0]["rejections"], 0)

    def test_rejected_review_not_enrolled(self):
        rejected = review(self.plan, "rejected", "QA", self.root)
        bundle = json.loads(self.bundle.read_text())
        bundle["review"] = str(rejected)
        self.bundle.write_text(json.dumps(bundle))
        with self.assertRaises(AIError):
            self.register()

    def test_diagnostic_reviewer_not_enrolled_in_normal_memory(self):
        demo = review(self.plan, "approved", "Explicit memory diagnostic only", self.root)
        bundle = json.loads(self.bundle.read_text())
        bundle["review"] = str(demo)
        self.bundle.write_text(json.dumps(bundle))
        with self.assertRaises(AIError):
            self.register()

    def test_cli_process_can_read_enrolled_approval(self):
        entry = self.register()
        result = subprocess.check_output(
            [sys.executable, "-m", "ai.recovery_memory", "--db", str(self.db), "list"],
            text=True,
        )
        self.assertEqual(json.loads(result)[0]["id"], entry)

    def test_explicit_bundle_compatibility(self):
        with patch.dict(os.environ, {"AI_AUTO_RECOVERY_BUNDLE": str(self.bundle)}):
            self.assertIs(self.recover(), self.element)
        self.assertFalse(self.db.exists())
        self.element.click.assert_not_called()

    def test_concurrent_outcome_updates(self):
        entry = self.register()

        def update(index):
            return RecoveryMemory(self.db).record(entry, validated=True, run_id=str(index))

        with ThreadPoolExecutor(max_workers=4) as pool:
            self.assertTrue(all(pool.map(update, range(20))))
        self.assertEqual(self.memory.entries()[0]["validations"], 20)
        self.assertEqual(len(self.memory.events(entry)), 21)


if __name__ == "__main__":
    unittest.main()
