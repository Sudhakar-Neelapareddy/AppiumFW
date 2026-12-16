"""Validated application and run scopes for AI artifacts."""

import re
from pathlib import Path

from utils.run_context import validate_run_id


def application_name(value):
    if not isinstance(value, str) or not re.fullmatch(r"[a-z][a-z0-9_]{0,63}", value):
        raise ValueError("Invalid application name")
    return value


def artifact_directory(application, kind, run_id=None, root=Path("reports")):
    if kind not in {"ai_drafts", "ai_healing", "ai", "page_sources"}:
        raise ValueError("Invalid AI artifact kind")
    path = Path(root) / application_name(application) / kind
    return path / validate_run_id(run_id) if run_id else path


def report_scope(report):
    application = report.get("application")
    run_id = report.get("run_id")
    return (
        application_name(application) if application is not None else None,
        validate_run_id(run_id) if run_id is not None else None,
    )
