# Batch 4: reviewed submission details

Existing CLI commands remain unchanged. Optional draft item fields:
- `native_priority: true` enables priority mapping for Azure and Linear (critical/high/medium/low -> 1/2/3/4). Jira additionally requires `jira_priority_id` as a numeric string configured for the destination project. Other providers reject native priority requests.
- `evidence_paths`: list of up to 20 paths relative to `reports/defect_evidence`. Copy only reviewed evidence into this directory. Preview records file hashes and sizes locally; contents are not uploaded. Changed evidence invalidates approval. Do not commit evidence.
- application, environment, test_case_id and title enable a normalized fingerprint, scoped to tracker/site/project for a local submission guard. The guard is stored in the chosen output directory and retained on uncertain outcomes. Reconcile manually before retry. This is not remote duplicate detection or cross-workspace protection.

Existing approval and exact payload checks remain. Native severity, remote attachment upload, remote searches, status sync and Jenkins integration are not implemented here. No live calls were tested. Jira priority IDs and Azure process fields require destination validation.
