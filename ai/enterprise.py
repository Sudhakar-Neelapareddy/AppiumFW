"""Explicit, review-gated defect submission to cloud trackers."""

import base64
import hashlib
import json
import os
import re
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.parse import quote
from urllib.request import HTTPRedirectHandler, Request, build_opener

from ai.advanced import read_json, save_draft
from ai.provider import AIError
from defect_tracking.details import description_for
from defect_tracking.providers import extra_headers, extra_identifier, prepare_extra
from defect_tracking.receipts import ticket_url
from defect_tracking.submission_details import enrich


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def prepare(tracker, draft, index, project, site, assignee=None):
    if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9 ._-]{0,99}", project or ""):
        raise AIError("Invalid project")
    if not re.fullmatch(r"[a-zA-Z0-9][a-zA-Z0-9-]{0,62}", site or ""):
        raise AIError("Invalid site or organization slug")
    items = draft.get("items", [])
    if draft.get("kind") != "defects" or not 0 <= index < len(items):
        raise AIError("Select an existing defect draft")
    item = items[index]
    if (
        item.get("failure_category") == "infrastructure"
        or item.get("FailureCategory") == "infrastructure"
    ):
        raise AIError("Infrastructure failures cannot be submitted as application defects")
    if item.get("diagnostic") is not False or item.get("flaky") is not False:
        raise AIError("Diagnostic or flaky drafts cannot be submitted")
    title = str(item.get("title", "Investigate failure"))[:180]
    description = description_for(item)
    if tracker == "jira":
        url = f"https://{site}.atlassian.net/rest/api/3/issue"
        fields = {
            "project": {"key": project},
            "issuetype": {"name": "Bug"},
            "summary": title,
            "description": {
                "type": "doc",
                "version": 1,
                "content": [
                    {"type": "paragraph", "content": [{"type": "text", "text": description}]}
                ],
            },
        }
        if assignee:
            fields["assignee"] = {"accountId": assignee}
        payload = {"fields": fields}
    elif tracker == "azure":
        url = f"https://dev.azure.com/{site}/{quote(project, safe='')}/_apis/wit/workitems/$Bug?api-version=7.1"
        payload = [
            {"op": "add", "path": "/fields/System.Title", "value": title},
            {"op": "add", "path": "/fields/System.Description", "value": description},
        ]
        if assignee:
            payload.append({"op": "add", "path": "/fields/System.AssignedTo", "value": assignee})
    else:
        url, payload = prepare_extra(tracker, site, project, title, description, assignee)
    return enrich({"tracker": tracker, "url": url, "payload": payload}, item)


def submit(
    tracker, draft_path, index, project, site, assignee, output, approval=None, execute=False
):
    draft = read_json(draft_path)
    plan = prepare(tracker, draft, index, project, site, assignee)
    if not execute:
        return save_draft(output, "submission_preview", plan)
    if approval is None:
        raise AIError("Approved preview required")
    # Approval binds the exact destination and payload, not merely the source draft.
    preview_path, review_path = approval
    preview = read_json(preview_path)
    decision = read_json(review_path)
    if (
        preview.get("kind") != "submission_preview"
        or any(preview.get(k) != v for k, v in plan.items())
        or decision.get("kind") != "review"
        or decision.get("decision") != "approved"
        or decision.get("sha256") != hashlib.sha256(preview_path.read_bytes()).hexdigest()
    ):
        raise AIError("Approval does not match submission preview")
    content_type = "application/json"
    if tracker in {"jira", "azure"}:
        if tracker == "jira":
            user, token = os.getenv("JIRA_EMAIL", ""), os.getenv("JIRA_API_TOKEN", "")
        else:
            user, token = "", os.getenv("AZURE_DEVOPS_PAT", "")
            content_type = "application/json-patch+json"
        if not token or (tracker == "jira" and not user):
            raise AIError("Tracker credentials missing")
        auth = base64.b64encode(f"{user}:{token}".encode()).decode()
        headers = {"Authorization": f"Basic {auth}"}
    else:
        headers = extra_headers(tracker)
    fingerprint = hashlib.sha256(json.dumps(plan, sort_keys=True).encode()).hexdigest()
    output.mkdir(parents=True, exist_ok=True)
    ledger = Path(output) / f"submission_{fingerprint}.json"
    try:
        with ledger.open("x", encoding="utf-8") as file:
            json.dump({"status": "attempted", "fingerprint": fingerprint}, file)
    except FileExistsError:
        raise AIError("Submission already attempted; reconcile tracker before retry") from None
    if plan.get("defect_fingerprint"):
        scope = hashlib.sha256(
            json.dumps([tracker, site, project, plan["defect_fingerprint"]]).encode()
        ).hexdigest()
        guard = Path(output) / f"defect_guard_{scope}.json"
        try:
            with guard.open("x", encoding="utf-8") as file:
                json.dump({"submission": ledger.name}, file)
        except FileExistsError:
            ledger.unlink()
            raise AIError(
                "Matching local defect already attempted; reconcile before retry"
            ) from None
    request = Request(
        plan["url"],
        data=json.dumps(plan["payload"]).encode(),
        headers={
            **headers,
            "Content-Type": content_type,
            "Accept": "application/json",
        },
        method="POST",
    )
    try:
        with build_opener(NoRedirect()).open(request, timeout=30) as response:
            result = json.loads(response.read(1_000_000))
        identifier = (
            result.get("key")
            if tracker == "jira"
            else result.get("id")
            if tracker == "azure"
            else extra_identifier(tracker, result)
        )
        if not identifier:
            raise AIError("Tracker response missing ID; reconcile manually")
        ledger.write_text(
            json.dumps(
                {
                    "status": "created",
                    "id": identifier,
                    "fingerprint": fingerprint,
                    "tracker": tracker,
                    "site": site,
                    "project": project,
                    "url": ticket_url(tracker, site, project, identifier),
                }
            ),
            encoding="utf-8",
        )
    except (HTTPError, URLError, TimeoutError, OSError, ValueError):
        raise AIError("Submission outcome uncertain; reconcile tracker before retry") from None
    return ledger
