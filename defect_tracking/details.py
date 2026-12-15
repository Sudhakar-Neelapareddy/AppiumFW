"""Optional reviewed defect details; evidence stays local."""

import hashlib
import json
from pathlib import Path

from ai.provider import AIError


def description_for(item):
    description = (
        "Unconfirmed automation failure. QA reproduction required.\nTest case: "
        + str(item.get("test_case_id", "unknown"))[:100]
    )
    for field in (
        "application",
        "environment",
        "device",
        "steps",
        "expected",
        "actual",
        "severity",
        "priority",
    ):
        value = item.get(field)
        if value is not None and value != "":
            if not isinstance(value, str) or len(value) > 4000:
                raise AIError("Invalid defect detail")
            if field in {"severity", "priority"} and value.lower() not in {
                "critical",
                "high",
                "medium",
                "low",
            }:
                raise AIError("Invalid severity or priority")
            description += f"\n{field.title()}: {value}"
    return description


def evidence_manifest(root, paths):
    """Hash explicitly selected local evidence, without uploading file contents."""
    root = Path(root).resolve(strict=True)
    result = []
    for path in paths:
        file = (root / path).resolve(strict=True)
        if not file.is_relative_to(root) or not file.is_file():
            raise AIError("Evidence must be inside the approved directory")
        if file.suffix.lower() not in {".png", ".jpg", ".jpeg", ".mp4", ".xml", ".log"}:
            raise AIError("Unsupported evidence type")
        with file.open("rb") as stream:
            digest = hashlib.file_digest(stream, "sha256").hexdigest()
        result.append(
            {"path": str(file.relative_to(root)), "bytes": file.stat().st_size, "sha256": digest}
        )
    return result


def defect_fingerprint(item):
    """Local triage hint, not proof of a duplicate remote ticket."""
    fields = ("application", "environment", "test_case_id", "title", "actual")
    normalized = [" ".join(str(item.get(field, "")).lower().split()) for field in fields]
    if not all(normalized[:4]):
        raise AIError("Application, environment, case and title required")
    return hashlib.sha256(json.dumps(normalized).encode()).hexdigest()
