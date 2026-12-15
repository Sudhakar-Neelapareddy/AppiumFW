# Controlled reopening

GitHub and GitLab hosted issues only. Disabled configuration rejects remote operations.
Use `python -m defect_tracking reopen-preview --issue-id 42` to read current status and save a preview.
Use `python -m ai review --report PATH --decision approved --reviewer QA` to create a local review.
Use `python -m defect_tracking reopen --issue-id 42 --preview PATH --approval REVIEW_PATH` to execute.
The target and closed status are checked again; an exclusive local receipt prevents replay of the same preview in the same output directory. Uncertain outcomes require manual reconciliation. Local review is not authenticated authorization. Concurrent remote changes are possible. No attachments or other provider reopening is implemented here. Tests mock remote operations; live validation is required before use.
