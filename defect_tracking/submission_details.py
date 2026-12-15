"""Opt-in evidence metadata and native priority fields for reviewed previews."""

from pathlib import Path

from ai.provider import AIError
from defect_tracking.details import defect_fingerprint, evidence_manifest


def enrich(plan, item):
    tracker = plan["tracker"]
    payload = plan["payload"]
    priority = item.get("priority")
    if priority and item.get("native_priority") is True:
        rank = {"critical": 1, "high": 2, "medium": 3, "low": 4}[priority.lower()]
        if tracker == "azure":
            payload.append(
                {"op": "add", "path": "/fields/Microsoft.VSTS.Common.Priority", "value": rank}
            )
        elif tracker == "linear":
            payload["variables"]["input"]["priority"] = rank
        elif tracker == "jira":
            priority_id = item.get("jira_priority_id")
            if not isinstance(priority_id, str) or not priority_id.isdigit():
                raise AIError("Explicit Jira priority ID required")
            payload["fields"]["priority"] = {"id": priority_id}
        else:
            raise AIError("Native priority not supported for this provider")
    paths = item.get("evidence_paths", [])
    if not isinstance(paths, list) or len(paths) > 20 or any(not isinstance(p, str) for p in paths):
        raise AIError("Invalid evidence paths")
    if paths:
        # Fixed local root; no file contents or absolute paths sent to tracker.
        root = Path("reports/defect_evidence")
        plan["local_evidence"] = evidence_manifest(root, paths)
    if all(item.get(k) for k in ("application", "environment", "test_case_id", "title")):
        plan["defect_fingerprint"] = defect_fingerprint(item)
    return plan
