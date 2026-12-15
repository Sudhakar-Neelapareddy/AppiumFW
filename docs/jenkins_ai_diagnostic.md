# Jenkins Claude diagnostic

Select EXECUTION_MODE=ai_diagnostic, AI_ENABLED=true, EXECUTION_PROVIDER=local,
PARALLEL_ENABLED=false, WORKER_COUNT=1, DEVICE_IDS empty. Enable ARCHIVE_EVIDENCE
for synthetic HTML, Excel and JSON analysis. Other device parameters are unused.
Existing Secret text credential appiumfw-anthropic-api-key is required.
No device or Appium server is required. Two Claude completions plus model discovery
may incur API charges. Only synthetic data is used. A diagnostic failure fails this
standalone build, not business tests. Existing runtime AI behavior is unchanged.
Status JSON is archived even when evidence archiving is disabled, if generated.
Run Ruff format and lint before committing. Jenkins runtime must be verified live.
