"""Explicit approval-gated reopening for hosted GitHub and GitLab issues."""

import hashlib
import json
from urllib.error import HTTPError, URLError
from urllib.request import Request, build_opener

from ai.advanced import read_json, save_draft
from ai.enterprise import NoRedirect
from ai.provider import AIError
from defect_tracking.remote import headers_for, status, validate


def plan(config, identifier):
    validate(config)
    if config.provider not in {"github", "gitlab"}:
        raise AIError("Reopening is not supported for this provider")
    current = status(config, identifier)
    if current["status"] != "closed":
        raise AIError("Only closed issues can be reopened")
    return {
        "provider": config.provider,
        "site": config.site,
        "project": config.project,
        "issue_id": current["id"],
        "expected_status": "closed",
        "action": "reopen",
    }


def preview(config, identifier, output):
    return save_draft(output, "reopen_preview", plan(config, identifier))


def execute(config, identifier, preview_path, review_path, output):
    approved = read_json(preview_path)
    review = read_json(review_path)
    if (
        approved.get("kind") != "reopen_preview"
        or review.get("kind") != "review"
        or review.get("decision") != "approved"
        or review.get("sha256") != hashlib.sha256(preview_path.read_bytes()).hexdigest()
    ):
        raise AIError("Approval does not match reopening preview")
    current = plan(config, identifier)
    if any(approved.get(key) != value for key, value in current.items()):
        raise AIError("Approval does not match reopening target")
    p, s, project, i = config.provider, config.site, config.project, current["issue_id"]
    if p == "github":
        url = f"https://api.github.com/repos/{s}/{project}/issues/{i}"
        method, payload, expected = "PATCH", {"state": "open"}, "open"
    else:
        url = f"https://gitlab.com/api/v4/projects/{project}/issues/{i}"
        method, payload, expected = "PUT", {"state_event": "reopen"}, "opened"
    request = Request(
        url,
        data=json.dumps(payload).encode(),
        headers={**headers_for(p), "Content-Type": "application/json"},
        method=method,
    )
    output.mkdir(parents=True, exist_ok=True)
    ledger = output / ("reopen_" + review["sha256"] + ".json")
    try:
        with ledger.open("x", encoding="utf-8") as stream:
            json.dump({**current, "result": "attempted"}, stream)
    except FileExistsError:
        raise AIError("Reopening already attempted; reconcile remotely") from None
    try:
        with build_opener(NoRedirect()).open(request, timeout=30) as response:
            raw = response.read(2_000_001)
        if len(raw) > 2_000_000:
            raise ValueError("Response too large")
        result = json.loads(raw)
        key = "number" if p == "github" else "iid"
        if str(result.get(key)) != i or result.get("state") != expected:
            raise ValueError("Unexpected response")
    except (HTTPError, URLError, OSError, ValueError, AttributeError):
        raise AIError("Reopening outcome uncertain; reconcile remotely") from None
    ledger.write_text(json.dumps({**current, "result": "reopened"}), encoding="utf-8")
    return ledger
