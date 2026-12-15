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
    if item.get("diagnostic") is not False or item.get("flaky") is not False:
        raise AIError("Diagnostic or flaky drafts cannot be submitted")
    title = str(item.get("title", "Investigate failure"))[:180]
    description = (
        "Unconfirmed automation failure. QA reproduction required.\nTest case: "
        + str(item.get("test_case_id", "unknown"))[:100]
    )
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
        raise AIError("Unsupported tracker")
    return {"tracker": tracker, "url": url, "payload": payload}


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
    if tracker == "jira":
        user, token = os.getenv("JIRA_EMAIL", ""), os.getenv("JIRA_API_TOKEN", "")
        content_type = "application/json"
    else:
        user, token = "", os.getenv("AZURE_DEVOPS_PAT", "")
        content_type = "application/json-patch+json"
    if not token or (tracker == "jira" and not user):
        raise AIError("Tracker credentials missing")
    fingerprint = hashlib.sha256(json.dumps(plan, sort_keys=True).encode()).hexdigest()
    output.mkdir(parents=True, exist_ok=True)
    ledger = Path(output) / f"submission_{fingerprint}.json"
    try:
        with ledger.open("x", encoding="utf-8") as file:
            json.dump({"status": "attempted", "fingerprint": fingerprint}, file)
    except FileExistsError:
        raise AIError("Submission already attempted; reconcile tracker before retry") from None
    auth = base64.b64encode(f"{user}:{token}".encode()).decode()
    request = Request(
        plan["url"],
        data=json.dumps(plan["payload"]).encode(),
        headers={
            "Authorization": f"Basic {auth}",
            "Content-Type": content_type,
            "Accept": "application/json",
        },
        method="POST",
    )
    try:
        with build_opener(NoRedirect()).open(request, timeout=30) as response:
            result = json.loads(response.read(1_000_000))
        identifier = result.get("key") if tracker == "jira" else result.get("id")
        if not identifier:
            raise AIError("Tracker response missing ID; reconcile manually")
        ledger.write_text(
            json.dumps({"status": "created", "id": identifier, "fingerprint": fingerprint}),
            encoding="utf-8",
        )
    except (HTTPError, URLError, TimeoutError, OSError, ValueError):
        raise AIError("Submission outcome uncertain; reconcile tracker before retry") from None
    return ledger
