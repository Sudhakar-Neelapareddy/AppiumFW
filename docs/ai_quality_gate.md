# Review-only quality gate

Run `python -m ai validate-scripts --report PATH_TO_SCRIPTS_JSON` or
`python -m ai select-regression --report PATH_TO_EXECUTION_JSON --changed tests/test_example.py`.
Outputs are JSON drafts under reports/ai_drafts. No generated code is executed.
Static flags are incomplete and never authorize execution. Regression ranking uses
one execution report and exact test file matches, not application dependency analysis.
No tests are excluded. Full regression remains required. No external AI calls.
