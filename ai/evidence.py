"""Local-only evidence inspection. Never sends XML, paths or raw logs to AI."""

from collections import Counter
from pathlib import Path
from xml.etree import ElementTree


def failed_evidence(row):
    return [
        {
            key: attempt.get(key, "")
            for key in ("attempt", "failure_phase", "screenshot", "page_source", "recording")
        }
        for attempt in row.get("AttemptHistory", [])
        if attempt.get("status") == "FAILED"
    ]


def inspect_hierarchy(path, root):
    """Return structural counts only; refuse files outside the application report tree."""
    try:
        path = Path(path).resolve()
        if (
            not path.is_relative_to(root.resolve())
            or path.suffix != ".xml"
            or path.stat().st_size > 2_000_000
        ):
            return {"available": False}
        raw = path.read_bytes()
        if b"<!" in raw or b"\x00" in raw:
            return {"available": False}
        nodes = list(ElementTree.fromstring(raw).iter())
        ids = Counter(n.get("resource-id") for n in nodes if n.get("resource-id"))
        descriptions = Counter(n.get("content-desc") for n in nodes if n.get("content-desc"))
        return {
            "available": True,
            "nodes": len(nodes),
            "unique_resource_ids": sum(v == 1 for v in ids.values()),
            "unique_accessibility_labels": sum(v == 1 for v in descriptions.values()),
            "duplicate_resource_ids": sum(v > 1 for v in ids.values()),
        }
    except (OSError, ValueError, ElementTree.ParseError):
        return {"available": False}


def local_recommendations(row, root):
    evidence = failed_evidence(row)
    summaries = []
    for attempt in evidence:
        for path in str(attempt.get("page_source") or "").splitlines()[:3]:
            summaries.append({"attempt": attempt["attempt"], **inspect_hierarchy(path, root)})
    return {
        "failed_attempts": evidence,
        "hierarchy_summaries": summaries,
        "review_status": "Pending QA review",
    }
