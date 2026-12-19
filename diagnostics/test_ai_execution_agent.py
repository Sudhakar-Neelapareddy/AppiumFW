"""Offline tests for agent planning, approval, execution boundaries and reporting."""

import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import Mock, patch

from ai.agent_pytest import catalogue, pytest_collection_finish
from ai.execution_agent import (
    approve_plan,
    checked_report,
    child_environment,
    choose_tests,
    clean_revision,
    execute_plan,
    make_plan,
    pytest_command,
    result_status,
    run_process,
    validate_catalogue,
)
from ai.provider import AIError

REVISION = "a" * 40
RUN_ID = "b" * 32
NODE = "tests/amazon/test_home.py::test_amazon_home_page"
OTHER = "tests/amazon/test_other.py::test_other[private::parameter]"
ROWS = [
    {"nodeid": NODE, "test_case_id": "AMZ_TC001", "priority": "critical"},
    {"nodeid": OTHER, "test_case_id": "AMZ_TC002", "priority": "low"},
]


class AgentTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)
        profile = self.root / "config" / "applications" / "amazon.ini"
        profile.parent.mkdir(parents=True)
        profile.write_text("[android]\napp_package=example\n")
        revision = patch("ai.execution_agent.clean_revision", return_value=REVISION)
        discovery = patch("ai.execution_agent.discover", return_value=ROWS)
        self.revision = revision.start()
        self.discovery = discovery.start()
        self.addCleanup(revision.stop)
        self.addCleanup(discovery.stop)

    def make(self, **changes):
        args = {
            "app": "amazon",
            "environment": "qa",
            "device": "R58",
            "suite": "smoke",
            "goal": "Amazon home",
            "max_tests": 1,
            "timeout": 60,
            "memory": False,
            "ai_analysis": False,
            "planner": "local",
            "root": self.root,
        }
        args.update(changes)
        return make_plan(**args)

    def approved(self, **changes):
        path = self.make(**changes)
        approve_plan(path, "QA reviewer", self.root)
        return path

    def report(self, plan, status="PASSED", code=0):
        directory = self.root / "reports" / "amazon" / "json" / RUN_ID
        directory.mkdir(parents=True, exist_ok=True)
        rows = [
            {
                "NodeID": item["nodeid"],
                "TestCaseID": item["test_case_id"],
                "Device": "R58",
                "Provider": "local",
                "Status": status,
                "AttemptHistory": [],
                "Flaky": False,
                "FailureCategory": "",
            }
            for item in plan["selected"]
        ]
        report = {
            "application": "amazon",
            "environment": "qa",
            "run_id": RUN_ID,
            "suite": "smoke",
            "pytest_exit_status": code,
            "test_results": rows,
        }
        path = directory / "execution_results_fake.json"
        path.write_text(json.dumps(report))
        receipt = {"run_id": RUN_ID, "tests": plan["selected"]}
        return report, receipt, path

    def fake_run(self, path, status="PASSED", code=0):
        plan = json.loads(path.read_text())
        _, receipt, _ = self.report(plan, status, code)

        def process(command, root, env, log, timeout):
            self.assertEqual(command[-1], NODE)
            self.assertEqual(timeout, 60)
            self.assertEqual(env["AI_ENABLED"], "false")
            self.assertEqual(root, self.root)
            Path(env["APPIUMFW_AGENT_COLLECTION"]).write_text(json.dumps(receipt))
            Path(log).write_text("fake pytest")
            return code

        return process

    def test_local_plan_requires_approval_and_never_executes(self):
        with patch("ai.execution_agent.run_process") as run:
            path = self.make()
            run.assert_not_called()
        plan = json.loads(path.read_text())
        self.assertEqual(plan["selected"][0]["nodeid"], NODE)
        self.assertFalse((path.parent / "approval.json").exists())

    def test_missing_approval_refuses_execution(self):
        path = self.make()
        with patch("ai.execution_agent.run_process") as run:
            with self.assertRaises(AIError):
                execute_plan(path, self.root)
            run.assert_not_called()

    def test_tampered_plan_refuses_execution(self):
        path = self.approved()
        path.write_text(path.read_text() + " ")
        with patch("ai.execution_agent.run_process") as run:
            with self.assertRaises(AIError):
                execute_plan(path, self.root)
            run.assert_not_called()

    def test_changed_revision_requires_new_plan(self):
        path = self.approved()
        self.revision.return_value = "c" * 40
        with self.assertRaises(AIError):
            execute_plan(path, self.root)

    def test_changed_catalogue_refuses_execution(self):
        path = self.approved()
        self.discovery.return_value = ROWS[1:]
        with self.assertRaises(AIError):
            execute_plan(path, self.root)

    def test_successful_execution_and_one_use_approval(self):
        path = self.approved()
        with patch("ai.execution_agent.run_process", side_effect=self.fake_run(path)) as run:
            result_path, result = execute_plan(path, self.root)
            self.assertEqual(result["status"], "passed")
            self.assertEqual(result["run_id"], RUN_ID)
            self.assertEqual(json.loads(result_path.read_text()), result)
            with self.assertRaises(FileExistsError):
                execute_plan(path, self.root)
            self.assertEqual(run.call_count, 1)

    def test_failed_execution_not_masked(self):
        path = self.approved()
        with patch("ai.execution_agent.run_process", side_effect=self.fake_run(path, "FAILED", 1)):
            _, result = execute_plan(path, self.root)
        self.assertEqual(result["status"], "failed")
        self.assertEqual(result["pytest_exit_status"], 1)

    def test_skipped_execution_is_partial_not_passed(self):
        path = self.approved()
        with patch("ai.execution_agent.run_process", side_effect=self.fake_run(path, "SKIPPED", 0)):
            _, result = execute_plan(path, self.root)
        self.assertEqual(result["status"], "partial")

    def test_missing_report_even_with_zero_exit_is_incomplete(self):
        path = self.approved()
        with patch("ai.execution_agent.run_process", return_value=0):
            _, result = execute_plan(path, self.root)
        self.assertEqual(result["status"], "incomplete")

    def test_timeout_recorded(self):
        path = self.approved()
        with patch(
            "ai.execution_agent.run_process", side_effect=subprocess.TimeoutExpired("pytest", 60)
        ):
            _, result = execute_plan(path, self.root)
        self.assertEqual(result["status"], "timeout")

    def test_wrong_report_context_rejected(self):
        path = self.make()
        plan = json.loads(path.read_text())
        report, receipt, report_path = self.report(plan)
        for changes in (
            {"environment": "staging"},
            {"suite": "sanity"},
            {"run_id": "c" * 32},
            {"pytest_exit_status": 1},
        ):
            report_path.write_text(json.dumps({**report, **changes}))
            with self.assertRaises(AIError):
                checked_report(plan, receipt, 0, self.root)

    def test_wrong_device_and_extra_tests_rejected(self):
        plan = json.loads(self.make().read_text())
        report, receipt, report_path = self.report(plan)
        report["test_results"][0]["Device"] = "wrong_device"
        report_path.write_text(json.dumps(report))
        with self.assertRaises(AIError):
            checked_report(plan, receipt, 0, self.root)
        report["test_results"][0]["Device"] = "R58"
        report["test_results"].append(dict(report["test_results"][0]))
        report_path.write_text(json.dumps(report))
        with self.assertRaises(AIError):
            checked_report(plan, receipt, 0, self.root)

    def test_infrastructure_classifier(self):
        report = {"test_results": [{"Status": "FAILED", "FailureCategory": "infrastructure"}]}
        self.assertEqual(result_status(1, report), "infrastructure_failure")

    def test_ai_selection_only_known_indices_no_parameters_in_prompt(self):
        provider = Mock()
        provider.complete.return_value = '[{"case":2,"reason":"Relevant flow"}]'
        selected = choose_tests(ROWS, "home", 1, provider)
        self.assertEqual(selected[0]["nodeid"], OTHER)
        sent = provider.complete.call_args.args[1]
        self.assertNotIn("private::parameter", sent)
        self.assertNotIn("tests/amazon", sent)

    def test_invalid_ai_selections_rejected(self):
        provider = Mock()
        for value in (
            [{"case": 999, "reason": "Unknown"}],
            [{"case": True, "reason": "Not an index"}],
            [{"case": 1, "reason": "First", "command": "pwd"}],
            [{"case": 1, "reason": "First"}, {"case": 1, "reason": "Duplicate"}],
            [{"case": 1, "reason": ""}],
            [],
        ):
            provider.complete.return_value = json.dumps(value)
            with self.assertRaises(AIError):
                choose_tests(ROWS, "home", 2, provider)

    def test_ai_budget_rejected(self):
        provider = Mock()
        provider.complete.return_value = json.dumps(
            [{"case": 1, "reason": "One"}, {"case": 2, "reason": "Two"}]
        )
        with self.assertRaises(AIError):
            choose_tests(ROWS, "home", 1, provider)

    def test_scope_rejects_diagnostic_other_app_and_duplicates(self):
        for node in (
            "diagnostics/test_failure_retry.py::test_failure",
            "tests/flipkart/test_home.py::test_launch",
            "tests/amazon/../test_home.py::test_launch",
            NODE,
        ):
            with self.assertRaises(AIError):
                validate_catalogue([ROWS[0], {**ROWS[1], "nodeid": node}], "amazon")

    def test_ambient_execution_settings_are_not_inherited(self):
        with patch.dict(
            os.environ,
            {
                "AI_AUTO_RECOVERY_BUNDLE": "/unsafe",
                "AI_LIVE_MEMORY_PHASE": "reuse",
                "AI_RECOVERY_MEMORY_DB": "/unsafe",
                "LT_ACCESS_KEY": "key",
                "PYTEST_ADDOPTS": "--collect-only",
                "ANTHROPIC_API_KEY": "key",
                "PYTHONPATH": "/other",
                "DEFECT_TOKEN": "token",
            },
        ):
            env = child_environment(Path("/receipt"), Path("/expected"), True)
        for key in (
            "AI_AUTO_RECOVERY_BUNDLE",
            "AI_LIVE_MEMORY_PHASE",
            "AI_RECOVERY_MEMORY_DB",
            "LT_ACCESS_KEY",
            "PYTEST_ADDOPTS",
            "ANTHROPIC_API_KEY",
            "PYTHONPATH",
            "DEFECT_TOKEN",
        ):
            self.assertNotIn(key, env)
        self.assertEqual(env["AI_AUTO_RECOVERY_ENABLED"], "true")
        self.assertEqual(env["AI_ENABLED"], "false")

    def test_command_only_executes_approved_nodes_and_disables_retries(self):
        command = pytest_command("amazon", "qa", "R58", "smoke", nodes=[NODE])
        self.assertEqual(command[-2:], ["--", NODE])
        self.assertIn("--retry=false", command)
        self.assertIn("--provider=local", command)
        self.assertNotIn("diagnostics", command)

    def test_catalogue_bridge_rejects_framework_diagnostics(self):
        item = Mock(nodeid="diagnostics/test_failure_retry.py::test_failure")
        session = SimpleNamespace(items=[item], config=Mock())
        session.config.getoption.return_value = "smoke"
        with self.assertRaises(ValueError):
            catalogue(session)

    def test_bridge_exact_collection_guard(self):
        item = Mock(nodeid=NODE)
        item.get_closest_marker.side_effect = lambda name: {
            "mobile": True,
            "smoke": True,
            "critical": True,
            "test_case_id": SimpleNamespace(kwargs={"id": "AMZ_TC001"}, args=()),
        }.get(name)
        session = SimpleNamespace(items=[item], config=Mock())
        session.config.getoption.return_value = "smoke"
        session.config.option.collectonly = False
        session.config.appiumfw_run_id = RUN_ID
        expected = self.root / "expected.json"
        receipt = self.root / "receipt.json"
        expected.write_text(json.dumps([OTHER]))

        class UsageError(Exception):
            pass

        with (
            patch.dict(
                os.environ,
                {
                    "APPIUMFW_AGENT_COLLECTION": str(receipt),
                    "APPIUMFW_AGENT_EXPECTED": str(expected),
                },
            ),
            patch.dict(sys.modules, {"pytest": SimpleNamespace(UsageError=UsageError)}),
        ):
            with self.assertRaises(UsageError):
                pytest_collection_finish(session)
            self.assertFalse(receipt.exists())
            expected.write_text(json.dumps([NODE]))
            pytest_collection_finish(session)
            result = json.loads(receipt.read_text())
            self.assertEqual(result["run_id"], RUN_ID)
            self.assertEqual(result["tests"][0]["nodeid"], NODE)

    def test_provider_failure_does_not_change_test_result(self):
        with patch.dict(os.environ, {"AI_ENABLED": "true", "AI_PROVIDER": "claude"}):
            path = self.approved(ai_analysis=True)
            with (
                patch("ai.execution_agent.run_process", side_effect=self.fake_run(path)),
                patch("ai.report_analysis.analyze_report", side_effect=AIError("provider offline")),
            ):
                _, result = execute_plan(path, self.root)
        self.assertEqual(result["status"], "passed")
        self.assertEqual(result["analysis"], "unavailable")

    def test_actual_process_exit_and_local_log(self):
        log = self.root / "process.log"
        code = run_process(
            [sys.executable, "-c", "print('agent subprocess')"],
            self.root,
            os.environ.copy(),
            log,
            10,
        )
        self.assertEqual(code, 0)
        self.assertIn("agent subprocess", log.read_text())

    def test_invalid_budget_rejected_before_discovery(self):
        with self.assertRaises(AIError):
            self.make(max_tests=21)
        self.discovery.assert_not_called()

    def test_dirty_repository_guard(self):
        with patch("ai.execution_agent.subprocess.check_output", return_value=" M tracked.py"):
            with self.assertRaises(AIError):
                clean_revision(self.root)


if __name__ == "__main__":
    unittest.main()
