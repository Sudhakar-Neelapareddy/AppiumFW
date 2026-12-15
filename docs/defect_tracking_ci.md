# CI defect export

After pytest, Jenkins generates the existing local defect drafts and exports the single draft to Excel. No tracker credentials or external requests are used. Empty drafts produce a header-only workbook. Missing or ambiguous drafts are skipped with a warning. The pytest exit code is preserved. Excel is archived when ARCHIVE_EVIDENCE is enabled. The existing direct CLI remains approval-gated. This does not implement remote search, attachment upload, reopening, status synchronization or receipt injection into execution reports. Live Jenkins validation is required.

Run `python -m pytest --noconftest -c /dev/null diagnostics/test_ai_enterprise.py diagnostics/test_defect_*.py -q`.
