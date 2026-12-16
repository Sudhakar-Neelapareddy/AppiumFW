"""Run identity shared by controller and workers."""

import re
from pathlib import Path
from uuid import uuid4


def new_run_id():
    return uuid4().hex


def validate_run_id(value):
    if not isinstance(value, str) or not re.fullmatch(r"[a-f0-9]{32}", value):
        raise ValueError("Invalid run ID")
    return value


def scoped_path(path, run_id=None):
    path = Path(path)
    return path / validate_run_id(run_id) if run_id else path


def configure_run(config, run_id):
    validate_run_id(run_id)
    config.config.set("framework", "run_id", run_id)
    for section, key in (
        ("excel", "report_directory"),
        ("json", "report_directory"),
        ("html", "report_directory"),
        ("allure", "results_directory"),
        ("allure", "report_directory"),
    ):
        config.config.set(section, key, str(scoped_path(config.get(section, key), run_id)))


def evidence_path(config, path):
    return scoped_path(path, config.config.get("framework", "run_id", fallback=None))


def failure_category(reports):
    failed = [r for r in reports if r.failed]
    if not failed:
        return ""
    if any(
        getattr(r, "infrastructure_error", False)
        or ("failure_category", "infrastructure") in getattr(r, "user_properties", [])
        for r in failed
    ):
        return "infrastructure"
    return "unclassified"
