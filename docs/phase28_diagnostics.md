# Phase 28 failure and retry diagnostics

Run only on a local test device. These tests intentionally fail and are outside
`testpaths = tests`. They do not perform business transactions. Run from the
repository root, with the exact relative file argument shown below.

```bash
AI_ENABLED=false python -m pytest diagnostics/test_failure_retry.py --app=cashify --env=qa --provider=local --device=R58N6602SQD --parallel=false --workers=1 --retry=true --retry-count=1 --retry-delay=0 --recording=true --recording-retain=failed -v -s
```

Expected: assertion failure once, setup error once, transient recovery on attempt
2, persistent transient failure twice. Six attempts total if sessions initialize.
The command must return nonzero; fail_on_flaky is also enabled by default.
Inspect the JSON attempt history, failure phases, screenshot/XML paths and MP4s.
The tests use the real driver fixture but inject synthetic exceptions, not real
network faults. Driver initialization failures can invalidate the experiment.
Allure results may be replaced by this run; archive previous results if needed.
Do not run diagnostics in normal business or Jenkins suites.
