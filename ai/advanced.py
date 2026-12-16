"""Review-only local analytics; no execution or external data transfer."""

import hashlib
import json
from collections import Counter
from uuid import uuid4

from ai.evidence import failed_evidence
from ai.provider import AIError
from ai.report_analysis import EXCEPTIONS


def read_json(path):
    if path.stat().st_size > 10_000_000:
        raise AIError("Report too large")
    return json.loads(path.read_text(encoding="utf-8"))


def save_draft(output, kind, data):
    output.mkdir(parents=True, exist_ok=True)
    path = output / f"{kind}_{uuid4().hex}.json"
    path.write_text(
        json.dumps({"kind": kind, "review_status": "Pending QA review", **data}, indent=2),
        encoding="utf-8",
    )
    return path


def summarize(report):
    rows = report["test_results"]
    findings = []
    for row in rows:
        if row.get("FailureCategory") == "infrastructure" or any(
            a.get("failure_category") == "infrastructure" for a in row.get("AttemptHistory", [])
        ):
            continue
        diagnostic = (
            str(row.get("TestFile", ""))
            .replace("\\", "/")
            .endswith("diagnostics/test_failure_retry.py")
        )
        flaky = row.get("Flaky") is True
        if row.get("Status") != "FAILED" and not flaky:
            continue
        exceptions = sorted(
            {
                name
                for a in row.get("AttemptHistory", [])
                for name in EXCEPTIONS
                if name in str(a.get("failure_reason", ""))
            }
        )
        findings.append(
            {
                "test_case_id": row.get("TestCaseID"),
                "diagnostic": diagnostic,
                "flaky": flaky,
                "exceptions": exceptions,
                "priority": "diagnostic"
                if diagnostic
                else "review first"
                if not flaky
                else "investigate instability",
                "recommendation": "Verify diagnostic behavior"
                if diagnostic
                else "Re-run in isolation; inspect evidence before classifying a defect",
                "failed_attempts": failed_evidence(row),
            }
        )
    return {
        "status_counts": dict(Counter(str(r.get("Status", "UNKNOWN")) for r in rows)),
        "pytest_exit_status": report.get("pytest_exit_status"),
        "findings": findings,
        "limitation": "Single-run heuristic; not historical risk prediction or confirmed defects.",
    }


def compare_images(baseline, actual):
    from PIL import Image, ImageChops

    for path in (baseline, actual):
        if path.stat().st_size > 20_000_000:
            raise AIError("Image too large")
    with Image.open(baseline) as a, Image.open(actual) as b:
        if max(a.width * a.height, b.width * b.height) > 10_000_000:
            raise AIError("Image dimensions too large")
        if a.size != b.size:
            return {
                "comparable": False,
                "reason": "Different dimensions",
                "baseline_size": a.size,
                "actual_size": b.size,
            }
        diff = ImageChops.difference(a.convert("RGB"), b.convert("RGB"))
        changed = sum(
            pixel != (0, 0, 0)
            for pixel in (
                diff.get_flattened_data() if hasattr(diff, "get_flattened_data") else diff.getdata()
            )
        )
        return {
            "comparable": True,
            "changed_pixels": changed,
            "total_pixels": a.width * a.height,
            "changed_percent": round(100 * changed / (a.width * a.height), 6),
            "limitation": "Exact RGB difference only; dynamic content and rendering can differ. QA review required.",
        }


def review(path, decision, reviewer, output):
    if decision not in {"approved", "rejected"} or not reviewer.strip():
        raise AIError("Decision and reviewer required")
    raw = path.read_bytes()
    if len(raw) > 10_000_000:
        raise AIError("Draft too large")
    json.loads(raw)
    return save_draft(
        output,
        "review",
        {
            "source": path.name,
            "sha256": hashlib.sha256(raw).hexdigest(),
            "decision": decision,
            "reviewer": reviewer,
            "limitation": "Local review record only; no code change or authenticated approval.",
        },
    )
