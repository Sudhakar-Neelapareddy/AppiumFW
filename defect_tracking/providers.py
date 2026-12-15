"""Hosted tracker creation adapters; no network activity during preview."""

import os
import re

from ai.provider import AIError

SUPPORTED = ("jira", "azure", "linear", "github", "gitlab", "bugzilla")


def prepare_extra(tracker, site, project, title, description, assignee):
    if tracker == "linear":
        if not re.fullmatch(r"[0-9a-fA-F-]{36}", project):
            raise AIError("Linear project argument must be the team UUID")
        issue = {"teamId": project, "title": title, "description": description}
        if assignee:
            issue["assigneeId"] = assignee
        return "https://api.linear.app/graphql", {
            "query": "mutation Create($input: IssueCreateInput!) { issueCreate(input: $input) { success issue { id identifier url } } }",
            "variables": {"input": issue},
        }
    if tracker == "github":
        if not re.fullmatch(r"[A-Za-z0-9_.-]+", project) or project in {".", ".."}:
            raise AIError("Invalid repository name")
        payload = {"title": title, "body": description}
        if assignee:
            payload["assignees"] = [assignee]
        return f"https://api.github.com/repos/{site}/{project}/issues", payload
    if tracker == "gitlab":
        if not project.isdigit():
            raise AIError("GitLab project must be a numeric ID")
        payload = {"title": title, "description": description}
        if assignee:
            if not assignee.isdigit():
                raise AIError("GitLab assignee must be a numeric ID")
            payload["assignee_ids"] = [int(assignee)]
        return f"https://gitlab.com/api/v4/projects/{project}/issues", payload
    if tracker == "bugzilla":
        payload = {
            "product": project,
            "component": site,
            "summary": title,
            "description": description,
            "version": "unspecified",
        }
        if assignee:
            payload["assigned_to"] = assignee
        return "https://bugzilla.mozilla.org/rest/bug", payload
    raise AIError("Unsupported tracker")


def extra_headers(tracker):
    env = {
        "linear": "LINEAR_API_KEY",
        "github": "GITHUB_TOKEN",
        "gitlab": "GITLAB_TOKEN",
        "bugzilla": "BUGZILLA_API_KEY",
    }[tracker]
    token = os.getenv(env, "").strip()
    if not token or "\n" in token or "\r" in token:
        raise AIError("Tracker credentials missing or invalid")
    if tracker == "linear":
        return {"Authorization": token}
    if tracker == "github":
        return {"Authorization": f"Bearer {token}", "X-GitHub-Api-Version": "2022-11-28"}
    if tracker == "gitlab":
        return {"PRIVATE-TOKEN": token}
    return {"X-BUGZILLA-API-KEY": token}


def extra_identifier(tracker, result):
    if tracker == "linear":
        if result.get("errors"):
            return None
        created = (result.get("data") or {}).get("issueCreate") or {}
        return (created.get("issue") or {}).get("identifier") if created.get("success") else None
    if tracker == "github":
        return result.get("number")
    if tracker == "gitlab":
        return result.get("iid")
    return result.get("id")
