# Jira Cloud evidence attachments

Optional explicit operation; never invoked by Jenkins. Use an enabled Jira configuration and authorized Jira credentials. Copy only reviewed, redacted evidence into `reports/defect_evidence/`. One file per preview, maximum 20 MiB, filename ASCII letters/digits/dot/underscore/hyphen, extensions png/jpg/jpeg/mp4/log/xml. Extension checks are not content scanning. Keep the directory trusted and prevent concurrent modifications by untrusted users.

1. `python -m defect_tracking attachment-preview --issue-id QA-1 --evidence test.log`
2. `python -m ai review --report <preview-path> --decision approved --reviewer QA`
3. `python -m defect_tracking attach --issue-id QA-1 --evidence test.log --preview <preview-path> --approval <review-path>`

Preview reads issue status but does not upload. Execution checks the approval hash, target and exact evidence bytes, then uploads those bytes using Jira multipart attachment API. Local receipt prevents repeated attempts for the same plan in the same output directory. On uncertain outcomes reconcile manually; do not delete receipts to retry blindly. Approval is a local record, not authenticated authorization. Other providers and live API verification are pending. Provider limits and permissions may be stricter. No automatic redaction or malware detection.
