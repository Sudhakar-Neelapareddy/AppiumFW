"""Explicit read-only hosted tracker operations. No automatic submission decisions."""

import base64
import json
import os
import re
from urllib.error import HTTPError, URLError
from urllib.parse import quote, urlencode
from urllib.request import Request, build_opener

from ai.enterprise import NoRedirect
from ai.provider import AIError
from defect_tracking.providers import extra_headers
from defect_tracking.receipts import ticket_url


def headers_for(provider):
    if provider not in {"jira", "azure"}:
        return extra_headers(provider)
    user = os.getenv("JIRA_EMAIL", "") if provider == "jira" else ""
    token = os.getenv("JIRA_API_TOKEN" if provider == "jira" else "AZURE_DEVOPS_PAT", "")
    if not token or (provider == "jira" and not user):
        raise AIError("Tracker credentials missing")
    auth = base64.b64encode(f"{user}:{token}".encode()).decode()
    return {"Authorization": f"Basic {auth}"}


def request_json(provider, url, payload=None):
    request = Request(
        url,
        data=None if payload is None else json.dumps(payload).encode(),
        headers={
            **headers_for(provider),
            "Accept": "application/json",
            "Content-Type": "application/json",
        },
        method="GET" if payload is None else "POST",
    )
    try:
        with build_opener(NoRedirect()).open(request, timeout=30) as response:
            raw = response.read(2_000_001)
        if len(raw) > 2_000_000:
            raise AIError("Remote response too large")
        result = json.loads(raw)
        if isinstance(result, dict) and result.get("errors"):
            raise AIError("Remote query rejected")
        return result
    except HTTPError as error:
        message = {
            401: "Tracker authentication failed",
            403: "Tracker permission denied",
            404: "Remote resource not found",
            429: "Tracker rate limit reached",
        }.get(error.code, "Remote read failed")
        raise AIError(message) from None
    except (URLError, TimeoutError, OSError, ValueError):
        raise AIError("Remote read failed") from None


def validate(config):
    if not config.enabled or config.provider not in {
        "jira",
        "azure",
        "linear",
        "github",
        "gitlab",
        "bugzilla",
    }:
        raise AIError("External tracker must be enabled")
    if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9-]{0,62}", config.site):
        raise AIError("Invalid site")
    if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9 ._-]{0,99}", config.project):
        raise AIError("Invalid project")
    if config.provider == "github" and (
        not re.fullmatch(r"[A-Za-z0-9_.-]+", config.project) or config.project in {".", ".."}
    ):
        raise AIError("Invalid repository")
    if config.provider == "gitlab" and not config.project.isdigit():
        raise AIError("Invalid project ID")


def status(config, identifier):
    validate(config)
    p, s, project = config.provider, config.site, config.project
    link = ticket_url(p, s, project, identifier)
    i = str(identifier)
    if p == "jira":
        data = request_json(
            p, f"https://{s}.atlassian.net/rest/api/3/issue/{i}?fields=status,project"
        )
        fields = data["fields"]
        if fields["project"]["key"].lower() != project.lower():
            raise AIError("Issue outside configured project")
        state = fields["status"]["name"]
    elif p == "azure":
        data = request_json(
            p,
            f"https://dev.azure.com/{s}/{quote(project, safe='')}/_apis/wit/workitems/{i}?api-version=7.1",
        )
        fields = data["fields"]
        if fields["System.TeamProject"].lower() != project.lower():
            raise AIError("Issue outside configured project")
        state = fields["System.State"]
    elif p == "linear":
        data = request_json(
            p,
            "https://api.linear.app/graphql",
            {
                "query": "query Status($id: String!) { issue(id: $id) { identifier state { name } team { id } } }",
                "variables": {"id": i},
            },
        )
        issue = data["data"]["issue"]
        if issue["team"]["id"].lower() != project.lower():
            raise AIError("Issue outside configured team")
        state = issue["state"]["name"]
    elif p == "github":
        data = request_json(p, f"https://api.github.com/repos/{s}/{project}/issues/{i}")
        if "pull_request" in data:
            raise AIError("Not an issue")
        state = data["state"]
    elif p == "gitlab":
        data = request_json(p, f"https://gitlab.com/api/v4/projects/{project}/issues/{i}")
        state = data["state"]
    else:
        data = request_json(
            p,
            f"https://bugzilla.mozilla.org/rest/bug/{i}?include_fields=id,status,product,component",
        )
        bug = data["bugs"][0]
        if bug["product"] != project or bug["component"] != s:
            raise AIError("Issue outside configured product/component")
        state = bug["status"]
    if not isinstance(state, str) or not state:
        raise AIError("Missing remote status")
    return {"provider": p, "id": i, "status": state, "url": link}


def search(config, title):
    """Bounded exact-title candidates, not authoritative duplicate detection."""
    validate(config)
    if not isinstance(title, str) or not title.strip() or len(title) > 180:
        raise AIError("Invalid search title")
    p, s, project = config.provider, config.site, config.project
    if p == "github":
        rows = request_json(
            p, f"https://api.github.com/repos/{s}/{project}/issues?state=all&per_page=100"
        )
        key, name = "number", "title"
    elif p == "gitlab":
        rows = request_json(
            p,
            f"https://gitlab.com/api/v4/projects/{project}/issues?"
            + urlencode({"search": title, "per_page": 100}),
        )
        key, name = "iid", "title"
    elif p == "jira":
        if not re.fullmatch(r"[A-Za-z][A-Za-z0-9_]*", project):
            raise AIError("Invalid project")
        data = request_json(
            p,
            f"https://{s}.atlassian.net/rest/api/3/search/jql",
            {"jql": f'project = "{project}"', "fields": ["summary"], "maxResults": 100},
        )
        rows = [{"key": row["key"], "title": row["fields"]["summary"]} for row in data["issues"]]
        key, name = "key", "title"
    elif p == "azure":
        base = f"https://dev.azure.com/{s}/{quote(project, safe='')}/_apis/wit"
        data = request_json(
            p,
            base + "/wiql?api-version=7.1&$top=100",
            {
                "query": "SELECT [System.Id] FROM WorkItems WHERE [System.TeamProject] = @project AND [System.WorkItemType] = 'Bug' ORDER BY [System.ChangedDate] DESC"
            },
        )
        ids = [str(row["id"]) for row in data["workItems"][:100]]
        if any(not re.fullmatch(r"[1-9][0-9]*", i) for i in ids):
            raise AIError("Invalid issue identifier")
        data = (
            request_json(
                p,
                base
                + "/workitems?"
                + urlencode(
                    {
                        "ids": ",".join(ids),
                        "fields": "System.Title,System.TeamProject",
                        "api-version": "7.1",
                    }
                ),
            )
            if ids
            else {"value": []}
        )
        rows = [
            {"id": row["id"], "title": row["fields"]["System.Title"]}
            for row in data["value"]
            if row["fields"]["System.TeamProject"].casefold() == project.casefold()
        ]
        key, name = "id", "title"
    elif p == "linear":
        data = request_json(
            p,
            "https://api.linear.app/graphql",
            {
                "query": "query Candidates($id: String!) { team(id: $id) { issues(first: 100) { nodes { identifier title } } } }",
                "variables": {"id": project},
            },
        )
        rows = data["data"]["team"]["issues"]["nodes"]
        key, name = "identifier", "title"
    else:
        data = request_json(
            p,
            "https://bugzilla.mozilla.org/rest/bug?"
            + urlencode(
                {"product": project, "component": s, "limit": 100, "include_fields": "id,summary"}
            ),
        )
        rows = data["bugs"]
        key, name = "id", "summary"
    if not isinstance(rows, list):
        raise AIError("Unexpected search response")
    matches = [
        {"id": str(row[key]), "url": ticket_url(p, s, project, row[key])}
        for row in rows
        if "pull_request" not in row
        and str(row.get(name, "")).strip().casefold() == title.strip().casefold()
    ]
    return {
        "provider": p,
        "candidates": matches,
        "complete": False,
        "automatic_submission_allowed": False,
    }
