"""Explicit, approval-bound Jira Cloud and Mozilla Bugzilla evidence upload (one file per preview)."""

import base64
import hashlib
import json
import re
from pathlib import Path
from urllib.request import Request, build_opener
from uuid import uuid4

from ai.advanced import read_json, save_draft
from ai.enterprise import NoRedirect
from ai.provider import AIError
from defect_tracking.receipts import ticket_url
from defect_tracking.remote import headers_for, status, validate

ROOT = Path("reports/defect_evidence")
LIMIT = 20 * 1024 * 1024


def prepare(config, identifier, evidence):
    validate(config)
    if config.provider not in {"jira", "bugzilla"}:
        raise AIError("Attachment provider unsupported")
    ticket_url(config.provider, config.site, config.project, identifier)
    root = ROOT.resolve(strict=True)
    file = (root / evidence).resolve(strict=True)
    if not file.is_relative_to(root) or not file.is_file():
        raise AIError("Evidence outside approved directory")
    if not re.fullmatch(r"[A-Za-z0-9_.-]{1,150}", file.name) or file.suffix.lower() not in {
        ".png",
        ".jpg",
        ".jpeg",
        ".mp4",
        ".log",
        ".xml",
    }:
        raise AIError("Invalid evidence filename or type")
    with file.open("rb") as stream:
        data = stream.read(LIMIT + 1)
    if not data or len(data) > LIMIT:
        raise AIError("Evidence size outside allowed range")
    current = status(config, identifier)
    if current["id"] != str(identifier):
        raise AIError("Issue identity mismatch")
    return {
        "provider": config.provider,
        "site": config.site,
        "project": config.project,
        "issue_id": str(identifier),
        "path": str(file.relative_to(root)),
        "bytes": len(data),
        "sha256": hashlib.sha256(data).hexdigest(),
    }, data


def preview(config, identifier, evidence, output):
    plan, _ = prepare(config, identifier, evidence)
    return save_draft(output, "attachment_preview", plan)


def execute(config, identifier, evidence, preview_path, review_path, output):
    approved = read_json(preview_path)
    review = read_json(review_path)
    if (
        approved.get("kind") != "attachment_preview"
        or review.get("kind") != "review"
        or review.get("decision") != "approved"
        or review.get("sha256") != hashlib.sha256(preview_path.read_bytes()).hexdigest()
    ):
        raise AIError("Attachment approval mismatch")
    plan, data = prepare(config, identifier, evidence)
    if any(approved.get(k) != v for k, v in plan.items()):
        raise AIError("Attachment target or evidence changed")
    boundary = uuid4().hex
    name = Path(plan["path"]).name
    body = (
        f'--{boundary}\r\nContent-Disposition: form-data; name="file"; filename="{name}"\r\nContent-Type: application/octet-stream\r\n\r\n'.encode()
        + data
        + f"\r\n--{boundary}--\r\n".encode()
    )
    request = Request(
        f"https://{config.site}.atlassian.net/rest/api/3/issue/{identifier}/attachments",
        data=body,
        headers={
            **headers_for("jira"),
            "X-Atlassian-Token": "no-check",
            "Content-Type": f"multipart/form-data; boundary={boundary}",
        },
        method="POST",
    )
    if config.provider == "bugzilla":
        request = Request(
            f"https://bugzilla.mozilla.org/rest/bug/{identifier}/attachment",
            data=json.dumps(
                {
                    "ids": [int(identifier)],
                    "data": base64.b64encode(data).decode("ascii"),
                    "file_name": name,
                    "summary": name,
                    "content_type": "application/octet-stream",
                }
            ).encode(),
            headers={**headers_for("bugzilla"), "Content-Type": "application/json"},
            method="POST",
        )
    output.mkdir(parents=True, exist_ok=True)
    fingerprint = hashlib.sha256(json.dumps(plan, sort_keys=True).encode()).hexdigest()
    receipt = output / f"attachment_{fingerprint}.json"
    try:
        with receipt.open("x") as stream:
            json.dump({**plan, "result": "attempted"}, stream)
    except FileExistsError:
        raise AIError("Attachment already attempted; reconcile remotely") from None
    try:
        with build_opener(NoRedirect()).open(request, timeout=60) as response:
            raw = response.read(2_000_001)
        if len(raw) > 2_000_000:
            raise ValueError("Response too large")
        result = json.loads(raw)
        if config.provider == "bugzilla":
            ids = result.get("ids", [])
            if not isinstance(ids, list) or len(ids) != 1 or not str(ids[0]).isdigit():
                raise ValueError("Unexpected attachment response")
            attachment_id = str(ids[0])
        else:
            if (
                not isinstance(result, list)
                or len(result) != 1
                or not str(result[0].get("id", "")).isdigit()
                or result[0].get("filename") != name
            ):
                raise ValueError("Unexpected attachment response")
            attachment_id = str(result[0]["id"])
        receipt.write_text(
            json.dumps({**plan, "result": "uploaded", "attachment_id": attachment_id})
        )
    except (OSError, ValueError, TypeError, AttributeError, KeyError):
        raise AIError("Attachment outcome uncertain; reconcile remotely") from None
    return receipt
