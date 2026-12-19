"""Explicit, read-only recovery of a QA-approved element in a live session."""

import hashlib
import json
from pathlib import Path

from ai.advanced import save_draft
from ai.provider import AIError


def _load(path):
    with Path(path).open("rb") as stream:
        raw = stream.read(2_000_001)
    if len(raw) > 2_000_000:
        raise AIError("Approval artifact too large")
    return json.loads(raw), hashlib.sha256(raw).hexdigest()


IDENTITY_MODES = {"text", "accessibility", "descendant_text"}


def preview(draft, index, package, activity, expected_text, output, *, identity_mode="text"):
    if identity_mode not in IDENTITY_MODES:
        raise AIError("Unsupported identity mode")
    report, digest = _load(draft)
    if (
        report.get("kind") != "runtime_healing"
        or type(index) is not int
        or not 0 <= index < len(report["candidates"])
    ):
        raise AIError("Invalid runtime candidate selection")
    candidate = report["candidates"][index]
    if candidate["strategy"] not in {"id", "accessibility id"} or not candidate["value"]:
        raise AIError("Unsupported candidate")
    if not all(isinstance(v, str) and v.strip() for v in (package, activity, expected_text)):
        raise AIError("Explicit screen and expected element text required")
    return save_draft(
        output,
        "recovery_preview",
        {
            "draft_sha256": digest,
            "candidate": candidate,
            "package": package,
            "activity": activity,
            "expected_text": expected_text,
            "identity_mode": identity_mode,
        },
    )


def _identity_matches(element, mode, expected):
    if mode == "text":
        return element.text == expected
    if mode == "accessibility":
        return element.get_attribute("content-desc") == expected
    if mode == "descendant_text":
        matches = [
            child for child in element.find_elements("xpath", ".//*") if child.text == expected
        ]
        return len(matches) == 1 and matches[0].is_displayed()
    raise AIError("Unsupported identity mode")


def validate_approval(draft, preview_path, review_path):
    """Validate the immutable approval chain without a device."""
    plan, digest = _load(preview_path)
    review, _ = _load(review_path)
    report, source_digest = _load(draft)
    if (
        plan.get("kind") != "recovery_preview"
        or review.get("kind") != "review"
        or review.get("decision") != "approved"
        or review.get("sha256") != digest
        or plan.get("draft_sha256") != source_digest
        or report.get("kind") != "runtime_healing"
        or plan.get("candidate") not in report.get("candidates", [])
    ):
        raise AIError("Recovery approval mismatch")
    candidate = plan["candidate"]
    if candidate["strategy"] not in {"id", "accessibility id"} or not candidate["value"]:
        raise AIError("Unsupported candidate")
    if not all(
        isinstance(plan.get(k), str) and plan[k].strip()
        for k in ("package", "activity", "expected_text")
    ):
        raise AIError("Missing identity constraints")
    mode = plan.get("identity_mode", "text")
    if mode not in IDENTITY_MODES:
        raise AIError("Unsupported identity mode")
    return plan, digest, report


def recover(driver, draft, preview_path, review_path, output):
    """Return an element only; caller must explicitly decide how to use it."""
    plan, digest, _ = validate_approval(draft, preview_path, review_path)
    candidate = plan["candidate"]
    mode = plan.get("identity_mode", "text")
    audit = {"preview_sha256": digest, "result": "rejected", "original_failure_preserved": True}
    try:
        if driver.current_package != plan["package"] or driver.current_activity != plan["activity"]:
            raise AIError("Screen mismatch")
        matches = driver.find_elements(candidate["strategy"], candidate["value"])
        if (
            len(matches) != 1
            or not matches[0].is_displayed()
            or not _identity_matches(matches[0], mode, plan["expected_text"])
        ):
            raise AIError("Element identity checks failed")
        if driver.current_package != plan["package"] or driver.current_activity != plan["activity"]:
            raise AIError("Screen changed")
        audit["result"] = "candidate_returned"
    finally:
        save_draft(output, "recovery_audit", audit)
    return matches[0]
