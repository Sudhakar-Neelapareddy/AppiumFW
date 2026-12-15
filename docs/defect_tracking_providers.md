# Optional defect tracker creation adapters

Existing `python -m ai submit` workflow supports six hosted providers. Preview is offline; live submission requires `--execute --preview PATH --approval PATH` and credentials. Review using `python -m ai review --report PATH --decision approved --reviewer NAME`. Review is a local record, not authenticated authorization. Use only an authorized sandbox project. Never use real credentials for mocked tests.

| Tracker | --site | --project | Credential environment variables |
|---|---|---|---|
| jira | Atlassian subdomain | project key | JIRA_EMAIL, JIRA_API_TOKEN |
| azure | organization | project name | AZURE_DEVOPS_PAT |
| linear | default (placeholder) | team UUID | LINEAR_API_KEY (personal API key) |
| github | owner | repository name | GITHUB_TOKEN (issues write) |
| gitlab | default (placeholder) | numeric project ID | GITLAB_TOKEN |
| bugzilla | component slug | product name | BUGZILLA_API_KEY |

Bugzilla is restricted to bugzilla.mozilla.org, GitLab to gitlab.com. Bugzilla version defaults to unspecified; mandatory fields may require adaptation. Do not create test bugs on public projects. Self-hosted installations are not supported in this batch. Existing site/project validation applies. Optional assignee is provider-specific (Linear UUID, GitHub login, GitLab numeric ID, Bugzilla email). No network calls are triggered by business tests or Jenkins. Example offline preview:

```bash
python -m ai submit --tracker github --site example --project demo --report reports/ai_drafts/demo_defect.json
```

Submission ledger blocks identical requests within the same output directory, including uncertain outcomes. Reconcile manually before retry. No remote duplicate search, attachments, status sync, auto reopening, Excel defect exporter, configuration-file routing or Jenkins submission stage yet. Provider APIs and required fields must be validated against authorized projects before production use. Only minimal title and test-case description are transmitted. No raw evidence or credentials stored in preview.
