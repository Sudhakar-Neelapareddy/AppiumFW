# Read-only remote operations

Enable the selected external provider in config/defect_tracking.ini and set its existing credential environment variables. Use an authorized test project.

    python -m defect_tracking status --issue-id QA-1
    python -m defect_tracking search --title 'Example failure'

Status supports all six hosted adapters; use numeric IDs for Azure, GitHub, GitLab (IID) and Bugzilla, and issue keys for Jira and Linear. Search currently supports GitHub and GitLab only, checks exact normalized titles on a bounded first page, and always marks results incomplete. An empty result is not proof of absence. No automatic submission gate is changed. No remote writes, attachment uploads, reopening or persistent synchronization are implemented. Status output is JSON on stdout. Existing hosted endpoint and project restrictions apply. Mock tests replace the HTTP function; live API schemas, authentication and transport remain unverified.
