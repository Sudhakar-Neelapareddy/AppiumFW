"""Build ticket links from trusted destinations, never response-supplied URLs."""

import re
from urllib.parse import quote

from ai.provider import AIError


def ticket_url(tracker, site, project, identifier):
    value = str(identifier)
    if tracker in {"jira", "linear"}:
        if not re.fullmatch(r"[A-Za-z][A-Za-z0-9_-]*-[0-9]+", value):
            raise AIError("Invalid issue identifier")
    elif not re.fullmatch(r"[1-9][0-9]*", value):
        raise AIError("Invalid issue identifier")
    if tracker == "jira":
        return f"https://{site}.atlassian.net/browse/{value}"
    if tracker == "azure":
        return f"https://dev.azure.com/{site}/{quote(project, safe='')}/_workitems/edit/{value}"
    if tracker == "linear":
        # Workspace slug is not required for the API; use a link only when supplied.
        return None if site == "default" else f"https://linear.app/{site}/issue/{value}"
    if tracker == "github":
        return f"https://github.com/{site}/{project}/issues/{value}"
    if tracker == "gitlab":
        return f"https://gitlab.com/api/v4/projects/{project}/issues/{value}"
    if tracker == "bugzilla":
        return f"https://bugzilla.mozilla.org/show_bug.cgi?id={value}"
    raise AIError("Unsupported tracker")
