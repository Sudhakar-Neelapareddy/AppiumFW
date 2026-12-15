# AI Batch 3 — evidence foundation
Preserves every failed attempt in JSON, Excel and HTML triage. Reads bounded local XML under the application's page_sources directory and sends only structural counts alongside existing metadata. Raw logs, XML, identifiers and evidence paths are not sent. Counts do not prove locator stability. Suggestions require QA review; no automatic healing. Actual failed-locator extraction, raw log sanitization and approval workflow remain future work.

Run offline checks: `python -m pytest --noconftest -c /dev/null diagnostics/test_ai_evidence.py -q`.
Run manual analysis on an existing diagnostic JSON report with AI enabled to verify exports. Existing reports are unchanged.
